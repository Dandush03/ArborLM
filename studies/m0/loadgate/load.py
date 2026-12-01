# ruff: noqa: E501
"""The load recipe of addendum 2 section 3.1, with the directory checks of ADR-0033 section 5.

The system of record:
    <class>.from_pretrained(<local path>, dtype=torch.bfloat16, trust_remote_code=False,
                            local_files_only=True, attn_implementation="sdpa")
    then model.to("mps") with NO dtype argument, then eval().
The CPU reference: the same call with dtype=torch.float32 (models up to 1.5B) or torch.bfloat16
(larger models), and NO move.

Never here: `.to(dtype=...)`, `.to(device, dtype=...)`, `.half()`, `.bfloat16()`, `.float()`, any other
cast of a module, `device_map=`. (Addendum 2 section 3.1.) The directory is refused before anything
is loaded if a file is missing, extra, of the wrong size or hash, or is a `.py`, pickle or
non-allowlisted file.

Self-checked code only. Calling load_model on a real model is the lead's act, not this module's.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from typing import Any

from .common import (
    DEFAULT_FETCH_PLAN,
    DEFAULT_FETCH_RECORD,
    GateRefusal,
    load_fetch_plan_entry,
    load_fetch_record_hashes,
    sha256_file,
)

# The recipe's constant arguments (addendum 2 section 3.1).
LOAD_KWARGS: dict[str, Any] = {
    "trust_remote_code": False,
    "local_files_only": True,
    "attn_implementation": "sdpa",
}

FORBIDDEN_SUFFIXES = (
    ".py",
    ".pyc",
    ".pkl",
    ".pickle",
    ".pt",
    ".pth",
    ".bin",
    ".ckpt",
    ".so",
    ".dylib",
    ".npy",
    ".npz",
    ".joblib",
)


def require_offline_environment(config: dict[str, Any]) -> dict[str, Any]:
    """ADR-0033 section 5: network off after D0b (HF_HUB_OFFLINE=1); addendum 2 section 3.3:
    PYTORCH_ENABLE_MPS_FALLBACK unset. TRANSFORMERS_OFFLINE=1 is required too (stricter)."""
    problems = []
    env = os.environ
    if env.get("HF_HUB_OFFLINE") != "1":
        problems.append("HF_HUB_OFFLINE is not 1")
    if env.get("TRANSFORMERS_OFFLINE") != "1":
        problems.append("TRANSFORMERS_OFFLINE is not 1")
    if "PYTORCH_ENABLE_MPS_FALLBACK" in env:
        problems.append("PYTORCH_ENABLE_MPS_FALLBACK is set")
    if problems:
        raise GateRefusal("ENVIRONMENT", "; ".join(problems), {"problems": problems})
    return {
        "HF_HUB_OFFLINE": env.get("HF_HUB_OFFLINE"),
        "TRANSFORMERS_OFFLINE": env.get("TRANSFORMERS_OFFLINE"),
        "PYTORCH_ENABLE_MPS_FALLBACK": env.get("PYTORCH_ENABLE_MPS_FALLBACK"),
    }


def plan_entry_for(spec: dict[str, Any], plan_path: Path | str = DEFAULT_FETCH_PLAN) -> dict[str, Any]:
    return load_fetch_plan_entry(spec["repo"], spec["revision"], plan_path)


def verify_directory(
    path: Path | str,
    plan_entry: dict[str, Any],
    recorded: dict[tuple[str, str], list[str]],
    *,
    rehash: bool,
) -> dict[str, Any]:
    """Refuse unless the directory holds exactly the plan's files with the plan's sizes and hashes.

    * Any `.py`, pickle or other forbidden suffix, any file not in the plan, any subdirectory,
      any missing file: refusal (every problem is listed).
    * Sizes: always compared with the plan.
    * Hashes: the expected SHA-256 of a file is the plan's, else the fetch record's. If both exist
      and differ, refusal. Files that are not weights (small) are always re-hashed. Weight files
      (`*.safetensors`) are re-hashed only with `rehash=True`; by default the hash recorded at
      fetch time is reused and only the size is compared (the stricter option is `--rehash`).
    """
    path = Path(path)
    repo = plan_entry["repo"]
    problems: list[dict[str, Any]] = []
    if not path.is_dir():
        raise GateRefusal("NO_DIRECTORY", f"{path} is not a directory")
    planned = {f["path"]: f for f in plan_entry["files"]}
    present = {p.name: p for p in path.iterdir()}
    for name, p in sorted(present.items()):
        lowered = name.lower()
        if p.is_dir():
            problems.append({"file": name, "problem": "SUBDIRECTORY"})
        elif lowered.endswith(FORBIDDEN_SUFFIXES):
            problems.append({"file": name, "problem": "FORBIDDEN_SUFFIX"})
        elif name not in planned:
            problems.append({"file": name, "problem": "NOT_ALLOWLISTED"})
    for name in sorted(planned):
        if name not in present:
            problems.append({"file": name, "problem": "MISSING"})
    files_report: dict[str, Any] = {}
    for name in sorted(planned):
        if name not in present or present[name].is_dir():
            continue
        entry = planned[name]
        p = present[name]
        size = p.stat().st_size
        row: dict[str, Any] = {"size": size, "expected_size": entry["size"]}
        if size != entry["size"]:
            problems.append({"file": name, "problem": "SIZE_MISMATCH", "size": size, "expected": entry["size"]})
        known = [h for h in [entry.get("sha256")] + recorded.get((repo, name), []) if h]
        if len(set(known)) > 1:
            problems.append({"file": name, "problem": "RECORDED_HASH_CONFLICT", "hashes": sorted(set(known))})
        expected_hash = known[0] if known else None
        row["expected_sha256"] = expected_hash
        row["expected_hash_sources"] = {
            "fetch_plan": bool(entry.get("sha256")),
            "fetch_record": bool(recorded.get((repo, name))),
        }
        if expected_hash is None:
            problems.append({"file": name, "problem": "NO_RECORDED_HASH"})
        is_weight = name.endswith(".safetensors")
        if is_weight and not rehash:
            row["sha256"] = None
            row["hash_checked"] = "reused recorded hash (size only compared on disk)"
        else:
            actual = sha256_file(p)
            row["sha256"] = actual
            row["hash_checked"] = "recomputed now"
            if expected_hash is not None and actual != expected_hash:
                problems.append({"file": name, "problem": "HASH_MISMATCH", "sha256": actual, "expected": expected_hash})
        files_report[name] = row
    if problems:
        raise GateRefusal("DIRECTORY", f"{len(problems)} problem(s) in {path}", {"problems": problems})
    return {
        "path": str(path),
        "repo": repo,
        "revision": plan_entry["revision"],
        "rehash_weights": rehash,
        "files": files_report,
    }


def check_repository_code_free(path: Path | str, expected_model_type: str) -> dict[str, Any]:
    """ADR-0033 section 5: no auto_map, no custom tokenizer class beyond the allowlist, no quantization
    config in the small configuration files. Read as text; nothing is loaded."""
    import json

    path = Path(path)
    out: dict[str, Any] = {}
    problems = []
    for name in ("config.json", "tokenizer_config.json", "generation_config.json"):
        f = path / name
        if not f.exists():
            continue
        text = f.read_text(encoding="utf-8")
        data = json.loads(text)
        if "auto_map" in text:
            problems.append(f"{name} contains auto_map")
        if name == "config.json":
            if data.get("model_type") != expected_model_type:
                problems.append(f"model_type {data.get('model_type')!r} != {expected_model_type!r}")
            if "quantization_config" in data:
                problems.append("config.json has quantization_config")
        out[name] = {"keys": sorted(data)[:60]}
    if problems:
        raise GateRefusal("REPOSITORY_CODE", "; ".join(problems), {"problems": problems})
    return out


def _dtype(name: str, config: dict[str, Any]) -> Any:
    import torch

    admitted = config["stack"]["admitted_dtypes"]
    if name not in admitted:
        raise GateRefusal("DTYPE_NOT_ADMITTED", f"{name} is not in {admitted}")
    return getattr(torch, name)


def model_class(spec: dict[str, Any]) -> Any:
    import transformers

    cls = getattr(transformers, spec["expected_class"], None)
    if cls is None:
        raise GateRefusal("NO_CLASS", f"transformers has no {spec['expected_class']}")
    return cls


def load_model(
    spec: dict[str, Any],
    config: dict[str, Any],
    *,
    device_kind: str,
    path: Path | str | None = None,
) -> tuple[Any, dict[str, Any]]:
    """The recipe of addendum 2 section 3.1. `device_kind` is 'mps' (system) or 'cpu' (reference).

    Returns (model, report). The caller has already verified the directory (verify_directory).
    """
    import torch

    if device_kind == "mps":
        dtype_name = spec["dtype_of_record"]
    elif device_kind == "cpu":
        dtype_name = spec["cpu_reference_dtype"]
    else:
        raise GateRefusal("BAD_DEVICE", f"device {device_kind!r}")
    dtype = _dtype(dtype_name, config)
    cls = model_class(spec)
    local = str(path if path is not None else spec["local_path"])
    t0 = time.monotonic()
    model = cls.from_pretrained(local, dtype=dtype, **LOAD_KWARGS)
    t_from_pretrained = time.monotonic() - t0
    t1 = time.monotonic()
    if device_kind == "mps":
        if not torch.backends.mps.is_available():
            raise GateRefusal("NO_MPS", "torch.backends.mps.is_available() is false")
        model = model.to("mps")  # NO dtype argument, ever (addendum 2 section 3.1)
    model.eval()
    t_move = time.monotonic() - t1
    if type(model).__name__ != spec["expected_class"]:
        raise GateRefusal("WRONG_CLASS", f"{type(model).__name__} != {spec['expected_class']}")
    report = {
        "recipe": {
            "class": spec["expected_class"],
            "path": local,
            "dtype": str(dtype),
            "device": device_kind,
            "kwargs": dict(LOAD_KWARGS),
            "moved_with_dtype_argument": False,
            "device_map": None,
        },
        "seconds_from_pretrained": t_from_pretrained,
        "seconds_move_and_eval": t_move,
    }
    return model, report


def load_tokenizer(spec: dict[str, Any], *, path: Path | str | None = None) -> tuple[Any, dict[str, Any]]:
    """The tokenizer, loaded the same way (no repository code, local files only), with padding_side
    set explicitly to 'left' (ADR-0033 section 7: left padding) and checked."""
    from transformers import AutoTokenizer

    local = str(path if path is not None else spec["local_path"])
    tok = AutoTokenizer.from_pretrained(
        local,
        trust_remote_code=False,
        local_files_only=True,
        padding_side="left",
    )
    if tok.padding_side != "left":
        raise GateRefusal("PADDING_SIDE", f"padding_side is {tok.padding_side!r}, not 'left'")
    if tok.pad_token_id is None:
        raise GateRefusal("NO_PAD_TOKEN", "the tokenizer has no pad token")
    chat_template = getattr(tok, "chat_template", None)
    if not isinstance(chat_template, str):
        raise GateRefusal("NO_CHAT_TEMPLATE", "the tokenizer has no single chat template string")
    from .common import sha256_bytes

    return tok, {
        "tokenizer_class": type(tok).__name__,
        "padding_side": tok.padding_side,
        "pad_token_id": tok.pad_token_id,
        "chat_template_sha256": sha256_bytes(chat_template.encode("utf-8")),
        "local_path": local,
    }


def recorded_hashes() -> dict[tuple[str, str], list[str]]:
    return load_fetch_record_hashes(DEFAULT_FETCH_RECORD)
