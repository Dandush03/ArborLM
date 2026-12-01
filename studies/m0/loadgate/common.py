# ruff: noqa: E501
"""Shared helpers of the M0 load gate: hashing, closed records, configuration, deadline, headers.

Self-checked code only. No function here loads a model or a tokenizer.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import platform
import struct
import sys
import time
import tomllib
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG = REPO_ROOT / "configs" / "m0_load_gate.toml"
DEFAULT_FETCH_PLAN = REPO_ROOT / "studies" / "m0" / "fetch_plan_set_b.json"
DEFAULT_FETCH_RECORD = REPO_ROOT / "studies" / "m0" / "FETCH_RECORD_M0_models.jsonl"
PACKAGE_DIR = Path(__file__).resolve().parent

RECORD_SCHEMA = "m0-loadgate-record/1"

# Exit codes of run_load_gate.py (documented in NOTES.md). argparse itself exits 2 on a usage error.
EXIT_OK = 0
EXIT_USAGE = 2
EXIT_PRECONDITION = 10  # environment, files, hashes, configuration, prompts file
EXIT_DTYPE_GATE = 11  # G-DTYPE-M0 refused (ENGINEERING STOP (PRECISION GATE))
EXIT_NUMERICAL = 12  # numerical check: a prompt failed its criterion or a logit was non-finite
EXIT_MEMORY = 13  # sizing: MEMORY or a cap (section 10.1), or a precondition of the sizing step
EXIT_DEADLINE = 14  # deadline reached; units written so far are kept, the step can be continued
EXIT_LOAD_FAILURE = 15  # load or a forward/generation call failed on the device (section 2 stop)
EXIT_UNEXPECTED = 17  # any other exception: engineering stop, traceback in the record
EXIT_TEMPLATE = 18  # template check: token ids differ from the expected ids


class GateRefusal(Exception):
    """A check refused. `code` is a stable short name; `detail` is a JSON-able dict."""

    def __init__(self, code: str, message: str, detail: dict[str, Any] | None = None) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.detail = detail or {}


class DeadlineExceeded(Exception):
    """Raised when the step's deadline has passed."""


def utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path | str, chunk: int = 8 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def canonical_json(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_json(obj: Any) -> str:
    return sha256_bytes(canonical_json(obj))


# ----------------------------------------------------------------------------------- closed records


def write_record_exclusive(path: Path | str, obj: dict[str, Any]) -> str:
    """Write `obj` as JSON to a NEW file, flush, fsync and close it. Refuses to overwrite.

    Returns the SHA-256 of the bytes written. Raises FileExistsError if the file exists.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=False).encode("utf-8") + b"\n"
    with open(path, "xb") as fh:  # 'x': fail if it exists
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    return sha256_bytes(data)


def write_new_attempt_record(directory: Path | str, stem: str, obj: dict[str, Any]) -> tuple[Path, str]:
    """Write `<stem>.attemptNNN.json` with the first free NNN. Earlier attempts are never touched."""
    directory = Path(directory)
    for n in range(1, 10_000):
        path = directory / f"{stem}.attempt{n:03d}.json"
        if path.exists():
            continue
        try:
            body = dict(obj)
            body["attempt"] = n
            digest = write_record_exclusive(path, body)
        except FileExistsError:  # lost a race with another process: try the next number
            continue
        return path, digest
    raise RuntimeError("no free attempt number")


# --------------------------------------------------------------------------------------- deadline


class Deadline:
    """A wall-clock deadline in seconds from construction. `seconds` must be positive."""

    def __init__(self, seconds: float) -> None:
        if not seconds > 0:
            raise ValueError("deadline must be positive")
        self.seconds = float(seconds)
        self.start = time.monotonic()

    def remaining(self) -> float:
        return self.seconds - (time.monotonic() - self.start)

    def check(self) -> None:
        if self.remaining() <= 0:
            raise DeadlineExceeded(f"deadline of {self.seconds:.0f} s reached")


# ---------------------------------------------------------------------------- configuration, plan


def load_config(path: Path | str = DEFAULT_CONFIG) -> dict[str, Any]:
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def model_spec(config: dict[str, Any], key: str) -> dict[str, Any]:
    models = config["models"]
    if key not in models:
        raise GateRefusal("UNKNOWN_MODEL", f"{key!r} is not in the configuration", {"known": sorted(models)})
    return dict(models[key])


def load_fetch_plan_entry(repo: str, revision: str, plan_path: Path | str = DEFAULT_FETCH_PLAN) -> dict[str, Any]:
    with open(plan_path, encoding="utf-8") as fh:
        plan = json.load(fh)
    for entry in plan["models"]:
        if entry["repo"] == repo and entry["revision"] == revision:
            return dict(entry)
    raise GateRefusal("NOT_IN_FETCH_PLAN", f"{repo}@{revision} not in the fetch plan")


def load_fetch_record_hashes(path: Path | str = DEFAULT_FETCH_RECORD) -> dict[tuple[str, str], list[str]]:
    """(repo, file path) -> every SHA-256 recorded for it in the fetch record, in file order."""
    out: dict[tuple[str, str], list[str]] = {}
    p = Path(path)
    if not p.exists():
        return out
    with open(p, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if row.get("kind") != "model_record":
                continue
            for fname, info in row.get("files", {}).items():
                digest = info.get("sha256")
                if digest:
                    out.setdefault((row["repo"], fname), []).append(digest)
    return out


# --------------------------------------------------------------------------- safetensors headers


MAX_HEADER_BYTES = 100 * 1024 * 1024


def read_safetensors_header(path: Path | str) -> dict[str, dict[str, Any]]:
    """Read ONLY the 8-byte length and the JSON header of a safetensors file (never tensor data).

    Returns {tensor name: {"dtype": "BF16", "shape": [..]}} without the metadata entry.
    """
    with open(path, "rb") as fh:
        (n,) = struct.unpack("<Q", fh.read(8))
        if n <= 0 or n > MAX_HEADER_BYTES:
            raise GateRefusal("BAD_SAFETENSORS_HEADER", f"header length {n} in {path}")
        header = json.loads(fh.read(n).decode("utf-8"))
    out: dict[str, dict[str, Any]] = {}
    for name, info in header.items():
        if name == "__metadata__":
            continue
        out[name] = {"dtype": info["dtype"], "shape": list(info["shape"])}
    return out


def header_facts(directory: Path | str) -> dict[str, Any]:
    """Union of the tensor headers of every *.safetensors file in `directory`, read from disk."""
    directory = Path(directory)
    tensors: dict[str, dict[str, Any]] = {}
    files = sorted(p for p in directory.iterdir() if p.name.endswith(".safetensors"))
    for f in files:
        for name, info in read_safetensors_header(f).items():
            if name in tensors:
                raise GateRefusal("DUPLICATE_TENSOR_IN_HEADERS", f"{name} appears twice")
            tensors[name] = info
    index = directory / "model.safetensors.index.json"
    index_ok: bool | None = None
    if index.exists():
        with open(index, encoding="utf-8") as fh:
            weight_map = json.load(fh)["weight_map"]
        index_ok = set(weight_map) == set(tensors)
    listing = "\n".join(
        f"{n}\t{tensors[n]['dtype']}\t{','.join(str(d) for d in tensors[n]['shape'])}"
        for n in sorted(tensors)
    )
    count = 0
    for info in tensors.values():
        c = 1
        for d in info["shape"]:
            c *= d
        count += c
    return {
        "tensors": tensors,
        "tensor_count": len(tensors),
        "parameter_count": count,
        "dtype_counts": _count_values(info["dtype"] for info in tensors.values()),
        "listing_sha256": sha256_bytes(listing.encode("utf-8")),
        "index_matches_headers": index_ok,
        "files": [f.name for f in files],
    }


def _count_values(values: Any) -> dict[str, int]:
    out: dict[str, int] = {}
    for v in values:
        out[v] = out.get(v, 0) + 1
    return out


# ------------------------------------------------------------------------------------ environment


def _version(name: str) -> str | None:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def environment_info() -> dict[str, Any]:
    env_names = [
        "HF_HUB_OFFLINE",
        "TRANSFORMERS_OFFLINE",
        "PYTORCH_ENABLE_MPS_FALLBACK",
        "PYTHONDONTWRITEBYTECODE",
        "PYTHONHASHSEED",
        "TMPDIR",
    ]
    return {
        "python": sys.version,
        "executable": sys.executable,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "versions": {
            n: _version(n)
            for n in ("torch", "transformers", "tokenizers", "safetensors", "huggingface-hub", "numpy")
        },
        "environment_variables": {n: os.environ.get(n) for n in env_names},
    }


def code_hashes() -> dict[str, str]:
    """SHA-256 of every .py file of this package, so a record names the code that wrote it."""
    return {p.name: sha256_file(p) for p in sorted(PACKAGE_DIR.glob("*.py"))}


@dataclass
class StepContext:
    """What every step receives; keeps the record fields together."""

    model_key: str
    step: str
    out_dir: Path
    deadline: Deadline
    config_path: Path
    config: dict[str, Any]
    spec: dict[str, Any]
