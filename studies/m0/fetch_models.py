# ruff: noqa: E501
"""M0 stage D0b: fetch model set B by plain HTTPS at pinned revisions (ADR-0033 sections 4.1, 4.2, 5).

Standard library only. No hub client, no Xet, no credentials, no cookies, no pickle. Run with the locked
environment:

    uv run --locked python studies/m0/fetch_models.py --phase config --expect-plan-sha256 <sha> --deadline-seconds N

What it does and why is mapped sentence by sentence in studies/m0/FETCH_NOTES.md. Self-checked only: not an
independent review, not Astra validation, not human approval. Written 2026-11-30; not run against the real
hosts at the time of writing.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
import re
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TextIO

HERE = Path(__file__).resolve().parent
DEFAULT_PLAN = HERE / "fetch_plan_set_b.json"
DEFAULT_LEDGER = HERE / "DOWNLOAD_LEDGER_M0_models.jsonl"
DEFAULT_RECORD = HERE / "FETCH_RECORD_M0_models.jsonl"

# Numbers chosen by the implementer (rationale in FETCH_NOTES.md).
USER_AGENT = "range-fetch/1.0"
CHUNK_BYTES = 1 << 20  # 1 MiB per read
HASH_CHUNK_BYTES = 8 << 20
REQUEST_TIMEOUT_S = 60.0  # connect and every socket read
MAX_RETRIES = 6  # retries after a failure, per file, consecutive without progress
BACKOFF_BASE_S = 2.0  # delay = min(cap, base * 2**(n-1)): 2, 4, 8, 16, 32, 60
BACKOFF_CAP_S = 60.0
MAX_REDIRECTS = 5
LISTING_PAGE_MAX_BYTES = 2 << 20
LISTING_MAX_PAGES = 10
DEFAULT_MAX_PARALLEL = 2
PROGRESS_INTERVAL_S = 10.0

ALLOWED_NAMES = frozenset(
    {
        "model.safetensors.index.json",
        "config.json",
        "generation_config.json",
        "tokenizer.json",
        "tokenizer_config.json",
        "vocab.json",
        "merges.txt",
        "special_tokens_map.json",
        "chat_template.jinja",
        "LICENSE",
    }
)
CODE_CHECK_FILES = ("config.json", "tokenizer_config.json", "generation_config.json")

NOT_RUNNABLE = "REFERENCE NOT RUNNABLE LOCALLY (NEEDS REPOSITORY CODE)"
CONFIG_PASSED = "CONFIG_CHECK_PASSED"
PLAN_MISMATCH = "PLAN_MISMATCH"
CONFIG_HASH_MISMATCH = "CONFIG_HASH_MISMATCH"
CONFIG_INCOMPLETE = "CONFIG_FETCH_INCOMPLETE"
LISTING_UNAVAILABLE = "LISTING_UNAVAILABLE"
WEIGHTS_CHECKED = "WEIGHTS_FILES_HASH_CHECKED"
WEIGHTS_INCOMPLETE = "WEIGHTS_INCOMPLETE"

_SHA40 = re.compile(r"^[0-9a-f]{40}$")
_SHA64 = re.compile(r"^[0-9a-f]{64}$")
_CONTENT_RANGE = re.compile(r"^bytes (\d+)-(\d+)/(\d+|\*)$")


def is_allowlisted(path: str) -> bool:
    """ADR-0033 section 4.2: weights (.safetensors), the index, small configs, tokenizer files, template, LICENSE.

    Top-level names only: no directory part, nothing else (no .py, .bin, .pt, .pkl, .gguf, README)."""
    if not path or "/" in path or "\\" in path or path.startswith("."):
        return False
    return path.endswith(".safetensors") or path in ALLOWED_NAMES


def file_class(path: str) -> str:
    return "weights" if path.endswith(".safetensors") else "config"


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


# ----------------------------------------------------------------------------------------------- plan


@dataclass(frozen=True)
class FileSpec:
    repo: str
    revision: str
    path: str
    url: str
    dest: str
    size: int
    sha256: str | None
    git_oid_sha1: str | None
    lfs: bool
    klass: str

    @property
    def part(self) -> str:
        return self.dest + ".part"


@dataclass(frozen=True)
class ModelSpec:
    repo: str
    revision: str
    listing_url: str
    expected_model_type: str
    allowed_tokenizer_classes: tuple[str, ...]
    files: tuple[FileSpec, ...]

    @property
    def dest_dir(self) -> str:
        return str(Path(self.files[0].dest).parent) if self.files else ""


@dataclass(frozen=True)
class Plan:
    limit_bytes: int
    start_total: int
    start_components: dict[str, int]
    dataset_allowance_bytes: int
    ceiling_margin_bytes: int
    models_total_bytes: int
    ceiling_bytes: int
    dest_root: str
    allowed_hosts: tuple[str, ...]
    allowed_model_types: tuple[str, ...]
    models: tuple[ModelSpec, ...]


@dataclass(frozen=True)
class Policy:
    """Network policy. The command line always uses https and the plan's host list; tests build their own."""

    allowed_hosts: frozenset[str]
    allowed_schemes: tuple[str, ...] = ("https",)
    request_timeout: float = REQUEST_TIMEOUT_S
    max_retries: int = MAX_RETRIES
    backoff_base: float = BACKOFF_BASE_S
    backoff_cap: float = BACKOFF_CAP_S
    user_agent: str = USER_AGENT
    max_redirects: int = MAX_REDIRECTS


class PlanError(Exception):
    pass


def plan_from_dict(d: dict[str, Any]) -> Plan:
    models = []
    for m in d["models"]:
        files = tuple(
            FileSpec(
                repo=m["repo"],
                revision=m["revision"],
                path=f["path"],
                url=f["url"],
                dest=f["dest"],
                size=int(f["size"]),
                sha256=f["sha256"],
                git_oid_sha1=f.get("git_oid_sha1"),
                lfs=bool(f["lfs"]),
                klass=f["class"],
            )
            for f in m["files"]
        )
        models.append(
            ModelSpec(
                repo=m["repo"],
                revision=m["revision"],
                listing_url=m["listing_url"],
                expected_model_type=m["expected_model_type"],
                allowed_tokenizer_classes=tuple(m["allowed_tokenizer_classes"]),
                files=files,
            )
        )
    start = d["start_cumulative"]
    return Plan(
        limit_bytes=int(d["limit_bytes"]),
        start_total=int(start["total"]),
        start_components={k: int(v) for k, v in start["components"].items()},
        dataset_allowance_bytes=int(d["dataset_allowance_bytes"]),
        ceiling_margin_bytes=int(d["ceiling_margin_bytes"]),
        models_total_bytes=int(d["models_total_bytes"]),
        ceiling_bytes=int(d["m0_ceiling_bytes"]),
        dest_root=d["dest_root"],
        allowed_hosts=tuple(d["allowed_hosts"]),
        allowed_model_types=tuple(d["allowed_model_types"]),
        models=tuple(models),
    )


def load_plan(path: Path) -> tuple[Plan, str]:
    raw = path.read_bytes()
    return plan_from_dict(json.loads(raw)), hashlib.sha256(raw).hexdigest()


def validate_plan(plan: Plan, policy: Policy) -> None:
    """Raise PlanError on anything the allowlist, the pins or the arithmetic do not permit."""
    problems: list[str] = []
    if sum(plan.start_components.values()) != plan.start_total:
        problems.append("start components do not sum to the start total")
    total = 0
    for m in plan.models:
        if not _SHA40.match(m.revision):
            problems.append(f"{m.repo}: revision is not a 40-character commit")
        if m.expected_model_type not in plan.allowed_model_types:
            problems.append(f"{m.repo}: expected model_type not in the allowed set")
        lu = urllib.parse.urlparse(m.listing_url)
        if lu.hostname not in policy.allowed_hosts or lu.scheme not in policy.allowed_schemes:
            problems.append(f"{m.repo}: listing URL scheme or host not allowed")
        seen: set[str] = set()
        for f in m.files:
            total += f.size
            where = f"{f.repo}/{f.path}"
            if f.repo != m.repo or f.revision != m.revision:
                problems.append(f"{where}: repo or revision differs from its model")
            if not is_allowlisted(f.path):
                problems.append(f"{where}: not on the allowlist")
            if f.path in seen:
                problems.append(f"{where}: listed twice")
            seen.add(f.path)
            if f.klass != file_class(f.path):
                problems.append(f"{where}: class {f.klass!r} wrong")
            if f.size <= 0:
                problems.append(f"{where}: size not positive")
            if f.sha256 is not None and not _SHA64.match(f.sha256):
                problems.append(f"{where}: sha256 malformed")
            if f.sha256 is None and not (f.git_oid_sha1 and not f.lfs):
                problems.append(f"{where}: no sha256 and no git blob id to check against")
            u = urllib.parse.urlparse(f.url)
            if u.scheme not in policy.allowed_schemes or u.hostname not in policy.allowed_hosts:
                problems.append(f"{where}: URL scheme or host not allowed")
            if not u.path.endswith(f"/{f.repo}/resolve/{f.revision}/{f.path}") or u.query:
                problems.append(f"{where}: URL is not the resolve URL at the pinned revision")
            want = Path(plan.dest_root) / f.repo.replace("/", "__") / f.revision / f.path
            if Path(f.dest) != want:
                problems.append(f"{where}: destination is not {want}")
    if total != plan.models_total_bytes:
        problems.append(f"files sum to {total}, plan says {plan.models_total_bytes}")
    ceiling = plan.start_total + plan.models_total_bytes + plan.dataset_allowance_bytes + plan.ceiling_margin_bytes
    if ceiling != plan.ceiling_bytes:
        problems.append(f"ceiling {plan.ceiling_bytes} is not start + models + allowances = {ceiling}")
    if problems:
        raise PlanError("; ".join(problems))


# --------------------------------------------------------------------------- ledger and the byte count


class BudgetRefused(Exception):
    def __init__(self, status: str, message: str) -> None:
        super().__init__(message)
        self.status = status


@dataclass
class Reservation:
    left: int


class Account:
    """The cumulative byte count and the append-only JSONL ledger. The count only ever goes up.

    cumulative = plan start total + every `bytes_counted` in the ledger (bytes transferred, including those of
    failed or interrupted attempts) + bytes counted live in this process. Reservations are the not yet fetched
    bytes of files in flight; a new file is admitted only if counted + reserved + its bytes stays under the
    limit and under M0's ceiling."""

    def __init__(self, path: Path, plan: Plan, plan_sha: str) -> None:
        self.path = path
        self.plan = plan
        self.plan_sha = plan_sha
        self.lock = threading.RLock()
        self.rows: list[dict[str, Any]] = []
        self.seq = 0
        if path.exists() and path.stat().st_size > 0:
            for line in path.read_text().splitlines():
                if line.strip():
                    self.rows.append(json.loads(line))
            head = self.rows[0] if self.rows else {}
            if head.get("kind") != "header" or head.get("plan_sha256") != plan_sha:
                raise PlanError(f"{path} belongs to a different plan; refusing to append to it")
            self.seq = max(int(r.get("seq", 0)) for r in self.rows)
        else:
            self._write(
                {
                    "kind": "header",
                    "plan_sha256": plan_sha,
                    "start_total": plan.start_total,
                    "start_components": plan.start_components,
                    "limit_bytes": plan.limit_bytes,
                    "m0_ceiling_bytes": plan.ceiling_bytes,
                    "note": "cumulative = start_total + sum of bytes_counted; it never goes down",
                }
            )
        self.counted = plan.start_total + sum(int(r.get("bytes_counted", 0)) for r in self.rows)
        self.reserved = 0

    @property
    def cap(self) -> int:
        return min(self.plan.limit_bytes, self.plan.ceiling_bytes)

    def _write(self, row: dict[str, Any]) -> dict[str, Any]:
        with self.lock:
            self.seq += 1
            row = {"seq": self.seq, "time": utc_now(), **row}
            line = json.dumps(row, sort_keys=False)
            with open(self.path, "a") as fh:
                fh.write(line + "\n")
                fh.flush()
                os.fsync(fh.fileno())
            self.rows.append(row)
            return row

    def row(self, **fields: Any) -> dict[str, Any]:
        return self._write({"kind": "row", **fields})

    def reserve(self, n: int) -> Reservation:
        with self.lock:
            projected = self.counted + self.reserved + n
            if projected > self.plan.limit_bytes:
                raise BudgetRefused("refused_limit", f"{projected} would exceed the limit {self.plan.limit_bytes}")
            if projected > self.plan.ceiling_bytes:
                raise BudgetRefused("refused_ceiling", f"{projected} would exceed M0's ceiling {self.plan.ceiling_bytes}")
            self.reserved += n
            return Reservation(left=n)

    def transfer(self, res: Reservation | None, k: int) -> None:
        with self.lock:
            self.counted += k
            if res is not None:
                take = min(k, res.left)
                res.left -= take
                self.reserved -= take
            if self.counted > self.cap:
                raise BudgetRefused("failed_budget_exceeded", f"count {self.counted} passed {self.cap}")

    def add_unledgered(self, k: int) -> None:
        with self.lock:
            self.counted += k

    def release(self, res: Reservation) -> None:
        with self.lock:
            self.reserved -= res.left
            res.left = 0

    def baseline_part_bytes(self, spec: FileSpec) -> int:
        """Bytes of the .part file the ledger already accounts for (0 if the ledger never saw it)."""
        with self.lock:
            for r in reversed(self.rows):
                if (r.get("repo"), r.get("revision"), r.get("path")) != (spec.repo, spec.revision, spec.path):
                    continue
                if "part_bytes_end" in r:
                    return int(r["part_bytes_end"])
                if r.get("status") == "started" and "resume_offset" in r:
                    return int(r["resume_offset"])
            return 0


# ------------------------------------------------------------------------------------------- network


class HostRefused(Exception):
    pass


class NonRetryable(Exception):
    def __init__(self, status: str, message: str) -> None:
        super().__init__(message)
        self.status = status


class Interrupted(Exception):
    def __init__(self, status: str) -> None:
        super().__init__(status)
        self.status = status


class _Redirects(urllib.request.HTTPRedirectHandler):
    def __init__(self, policy: Policy) -> None:
        self.policy = policy
        self.max_redirections = policy.max_redirects

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        check_url(newurl, self.policy)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def check_url(url: str, policy: Policy) -> None:
    u = urllib.parse.urlparse(url)
    if u.scheme not in policy.allowed_schemes:
        raise HostRefused(f"scheme {u.scheme!r} refused")
    if u.hostname not in policy.allowed_hosts:
        raise HostRefused(f"host {u.hostname!r} is not on the allowlist")


def build_opener(policy: Policy) -> urllib.request.OpenerDirector:
    """No proxy (direct connection), no cookie processor, no auth handler: there is nothing to send."""
    return urllib.request.build_opener(
        urllib.request.ProxyHandler({}),
        urllib.request.HTTPHandler(),
        urllib.request.HTTPSHandler(context=ssl.create_default_context()),
        _Redirects(policy),
    )


def classify(exc: BaseException) -> tuple[bool, str]:
    """(retryable, label) for an exception raised while talking to the server."""
    if isinstance(exc, HostRefused):
        return False, "refused_host"
    if isinstance(exc, ssl.SSLCertVerificationError):
        return False, "failed_tls_verification"
    if isinstance(exc, urllib.error.HTTPError):
        if exc.code == 429 or 500 <= exc.code <= 599:
            return True, f"http_{exc.code}"
        return False, f"failed_http_{exc.code}"
    if isinstance(exc, urllib.error.URLError):
        reason = exc.reason
        if isinstance(reason, HostRefused):
            return False, "refused_host"
        if isinstance(reason, ssl.SSLCertVerificationError):
            return False, "failed_tls_verification"
        return True, f"network_error:{type(reason).__name__}"
    if isinstance(exc, TimeoutError | ConnectionError | http.client.HTTPException | OSError):
        return True, f"network_error:{type(exc).__name__}"
    return False, f"failed_unexpected:{type(exc).__name__}"


@dataclass
class Run:
    plan: Plan
    plan_sha: str
    policy: Policy
    acct: Account
    deadline_at: float
    out: TextIO
    max_parallel: int
    sleep: Callable[[float], None] = time.sleep
    global_stop: threading.Event = field(default_factory=threading.Event)
    print_lock: threading.Lock = field(default_factory=threading.Lock)
    opener: urllib.request.OpenerDirector | None = None
    requests_made: int = 0

    def __post_init__(self) -> None:
        if self.opener is None:
            self.opener = build_opener(self.policy)

    def say(self, text: str) -> None:
        with self.print_lock:
            print(text, file=self.out, flush=True)

    def check_live(self, local_stop: threading.Event | None) -> None:
        if time.monotonic() > self.deadline_at:
            raise Interrupted("interrupted_deadline")
        if self.global_stop.is_set() or (local_stop is not None and local_stop.is_set()):
            raise Interrupted("interrupted_stop")

    def wait(self, seconds: float, local_stop: threading.Event | None) -> None:
        end = time.monotonic() + seconds
        while True:
            self.check_live(local_stop)
            left = end - time.monotonic()
            if left <= 0:
                return
            self.sleep(min(0.25, left))

    def open(self, url: str, headers: dict[str, str]) -> Any:
        check_url(url, self.policy)
        assert self.opener is not None
        h = {"User-Agent": self.policy.user_agent, "Accept": "*/*", "Accept-Encoding": "identity", **headers}
        req = urllib.request.Request(url, headers=h, method="GET")
        with self.print_lock:
            self.requests_made += 1
        return self.opener.open(req, timeout=self.policy.request_timeout)


# ---------------------------------------------------------------------------------------- file fetch


@dataclass
class FileOutcome:
    spec: FileSpec
    status: str
    bytes_counted: int = 0
    sha256: str | None = None
    message: str = ""

    @property
    def ok(self) -> bool:
        return self.status in ("completed", "skipped_complete")


def hash_file(path: str, with_git: bool, size: int) -> tuple[str, str | None]:
    sha = hashlib.sha256()
    git = hashlib.sha1(usedforsecurity=False) if with_git else None
    if git is not None:
        git.update(f"blob {size}\0".encode())
    with open(path, "rb") as fh:
        while True:
            b = fh.read(HASH_CHUNK_BYTES)
            if not b:
                break
            sha.update(b)
            if git is not None:
                git.update(b)
    return sha.hexdigest(), git.hexdigest() if git is not None else None


def verify_file(path: str, spec: FileSpec) -> tuple[bool, str, str]:
    """(ok, sha256, reason). Checks size, SHA-256 where known, and the git blob id for non-LFS files."""
    actual = os.path.getsize(path)
    if actual != spec.size:
        return False, "", f"size {actual} != expected {spec.size}"
    sha, git = hash_file(path, with_git=not spec.lfs and spec.git_oid_sha1 is not None, size=actual)
    if spec.sha256 is not None and sha != spec.sha256:
        return False, sha, f"sha256 {sha} != expected {spec.sha256}"
    if git is not None and git != spec.git_oid_sha1:
        return False, sha, f"git blob sha1 {git} != listing oid {spec.git_oid_sha1}"
    return True, sha, ""


def quarantine(src: str, dest: str, tag: str) -> str:
    """Keep a bad file under a new name <dest>.<tag>.<time> (never deleted). os.replace inside our own directory."""
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    new = f"{dest}.{tag}.{stamp}"
    os.replace(src, new)
    return new


def _base_row(spec: FileSpec) -> dict[str, Any]:
    return {
        "repo": spec.repo,
        "revision": spec.revision,
        "path": spec.path,
        "url": spec.url,
        "class": spec.klass,
        "expected_bytes": spec.size,
        "expected_sha256": spec.sha256,
        "git_oid_sha1": spec.git_oid_sha1,
    }


class _Progress:
    def __init__(self, run: Run, spec: FileSpec, start: int) -> None:
        self.run, self.spec, self.start, self.t0 = run, spec, start, time.monotonic()
        self.last = self.t0

    def tick(self, done: int, force: bool = False) -> None:
        now = time.monotonic()
        if not force and now - self.last < PROGRESS_INTERVAL_S:
            return
        self.last = now
        rate = (done - self.start) / max(now - self.t0, 1e-9) / 1e6
        self.run.say(
            f"[progress] {self.spec.repo}/{self.spec.path} {done}/{self.spec.size} bytes "
            f"({100.0 * done / self.spec.size:.1f}%) {rate:.1f} MB/s"
        )


def _one_request(
    run: Run, spec: FileSpec, part: str, offset: int, res: Reservation, prog: _Progress,
    local_stop: threading.Event | None,
) -> tuple[int, int, str]:
    """One ranged GET appending to the .part file. Returns (bytes written, new offset, final host)."""
    resp = run.open(spec.url, {"Range": f"bytes={offset}-"})
    written = 0
    try:
        final_host = urllib.parse.urlparse(resp.geturl()).hostname or ""
        commit = resp.headers.get("X-Repo-Commit")
        if commit is not None and commit != spec.revision:
            raise NonRetryable("failed_wrong_commit", f"x-repo-commit {commit} != pinned {spec.revision}")
        remaining = spec.size - offset
        if resp.status == 206:
            m = _CONTENT_RANGE.match(resp.headers.get("Content-Range", ""))
            if m is None:
                raise NonRetryable("failed_range_not_honoured", "206 without a usable Content-Range")
            if int(m.group(1)) != offset:
                raise NonRetryable("failed_range_not_honoured", f"range starts at {m.group(1)}, asked {offset}")
            if m.group(3) != "*" and int(m.group(3)) != spec.size:
                raise NonRetryable("failed_size_mismatch", f"server size {m.group(3)} != plan {spec.size}")
        elif resp.status == 200:
            if offset > 0:
                raise NonRetryable("failed_range_not_honoured", "200 to a range request from a non-zero offset")
        else:
            raise NonRetryable(f"failed_http_{resp.status}", f"unexpected status {resp.status}")
        clen = resp.headers.get("Content-Length")
        if clen is not None and int(clen) != remaining:
            raise NonRetryable("failed_size_mismatch", f"Content-Length {clen} != {remaining} expected")
        with open(part, "ab") as fh:
            while remaining > 0:
                run.check_live(local_stop)
                data = resp.read(min(CHUNK_BYTES, remaining))
                if not data:
                    break
                fh.write(data)
                fh.flush()
                written += len(data)
                remaining -= len(data)
                run.acct.transfer(res, len(data))
                prog.tick(offset + written)
            os.fsync(fh.fileno())
        return written, offset + written, final_host
    finally:
        resp.close()


def fetch_file(run: Run, spec: FileSpec, local_stop: threading.Event | None = None) -> FileOutcome:
    """Fetch one file into <dest>.part, verify, rename. Every exit writes its ledger row."""
    acct = run.acct
    dest, part = spec.dest, spec.part
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    base = _base_row(spec)

    if os.path.exists(dest):
        ok, sha, why = verify_file(dest, spec)
        if ok:
            acct.row(**base, status="skipped_complete", cumulative_before=acct.counted, bytes_counted=0,
                     total_file_bytes=spec.size, sha256=sha, cumulative_after=acct.counted)
            run.say(f"[skip] {spec.repo}/{spec.path} already complete, hash matches; 0 bytes counted")
            return FileOutcome(spec, "skipped_complete", 0, sha)
        acct.row(**base, status="refused_existing_final_mismatch", cumulative_before=acct.counted,
                 bytes_counted=0, reason=why, cumulative_after=acct.counted)
        return FileOutcome(spec, "refused_existing_final_mismatch", 0, None, why)

    # A .part left by a process that died before writing its closing row: count the unledgered bytes.
    offset = os.path.getsize(part) if os.path.exists(part) else 0
    known = acct.baseline_part_bytes(spec)
    if offset > known:
        extra = offset - known
        acct.add_unledgered(extra)
        acct.row(**base, status="reconciled_unledgered_part_bytes", cumulative_before=acct.counted - extra,
                 bytes_counted=extra, part_bytes_end=offset, cumulative_after=acct.counted)
    if offset > spec.size:
        bad = quarantine(part, dest, "oversize_part")
        acct.row(**base, status="failed_oversize_part", cumulative_before=acct.counted, bytes_counted=0,
                 part_bytes_end=0, kept_as=bad, cumulative_after=acct.counted)
        return FileOutcome(spec, "failed_oversize_part", 0, None, f"kept as {bad}")

    try:
        res = acct.reserve(spec.size - offset)
    except BudgetRefused as e:
        acct.row(**base, status=e.status, cumulative_before=acct.counted, bytes_counted=0, reason=str(e),
                 cumulative_after=acct.counted)
        run.global_stop.set()
        run.say(f"[{e.status}] {spec.repo}/{spec.path}: {e}")
        return FileOutcome(spec, e.status, 0, None, str(e))

    before = acct.counted
    acct.row(**base, status="started", cumulative_before=before, resume_offset=offset,
             projected_total_after=before + acct.reserved)
    run.say(f"[start] {spec.repo}/{spec.path} {spec.size} bytes, resuming at {offset}")
    status, message, final_host, sha = "failed_unexpected", "", "", None
    prog = _Progress(run, spec, offset)
    try:
        failures = 0
        while offset < spec.size:
            run.check_live(local_stop)
            prev = offset
            try:
                _n, offset, final_host = _one_request(run, spec, part, offset, res, prog, local_stop)
                if offset < spec.size:
                    raise ConnectionError(f"response ended early at {offset} of {spec.size}")
                failures = 0
            except (Interrupted, BudgetRefused, NonRetryable):
                raise
            except Exception as e:
                retry, label = classify(e)
                if not retry:
                    raise NonRetryable(label, f"{type(e).__name__}: {e}") from e
                disk = os.path.getsize(part) if os.path.exists(part) else 0
                failures = 1 if disk > prev else failures + 1
                offset = disk
                if failures > run.policy.max_retries:
                    raise NonRetryable("failed_retries_exhausted", f"{label} after {failures - 1} retries") from e
                delay = min(run.policy.backoff_cap, run.policy.backoff_base * 2 ** (failures - 1))
                run.say(f"[retry] {spec.repo}/{spec.path}: {label}; retry {failures}/{run.policy.max_retries} in {delay:.0f}s")
                run.wait(delay, local_stop)
        prog.tick(offset, force=True)
        ok, sha, why = verify_file(part, spec)
        if ok:
            os.replace(part, dest)  # atomic rename inside our own destination directory
            status = "completed"
        else:
            sha = sha or None
            status = "failed_size" if why.startswith("size") else "failed_hash"
            message = f"{why}; kept as {quarantine(part, dest, status)}"
    except Interrupted as e:
        status = e.status
        if e.status == "interrupted_deadline":
            run.global_stop.set()
    except BudgetRefused as e:
        status, message = e.status, str(e)
        run.global_stop.set()
    except NonRetryable as e:
        status, message = e.status, str(e)
    except KeyboardInterrupt:
        status = "interrupted_signal"
        run.global_stop.set()
        raise
    except Exception as e:
        status, message = f"failed_unexpected:{type(e).__name__}", str(e)
    finally:
        acct.release(res)
        transferred = acct.counted - before
        part_end = os.path.getsize(part) if os.path.exists(part) else 0
        acct.row(**base, status=status, cumulative_before=before, bytes_counted=transferred,
                 bytes_transferred_this_session=transferred, part_bytes_end=part_end,
                 total_file_bytes=spec.size if status == "completed" else None, sha256=sha,
                 final_host=final_host or None, reason=message or None, cumulative_after=acct.counted)
    run.say(f"[{status}] {spec.repo}/{spec.path} transferred {transferred} bytes this session"
            + (f" ({message})" if message else ""))
    return FileOutcome(spec, status, transferred, sha, message)


def fetch_files(run: Run, specs: Iterable[FileSpec], local_stop: threading.Event) -> list[FileOutcome]:
    """Fetch files with at most max_parallel at once. After a failure the rest of the group is not started."""
    specs = list(specs)
    outcomes: dict[int, FileOutcome] = {}

    def work(i: int) -> None:
        if local_stop.is_set() or run.global_stop.is_set():
            return
        o = fetch_file(run, specs[i], local_stop)
        outcomes[i] = o
        if not o.ok:
            local_stop.set()

    with ThreadPoolExecutor(max_workers=max(1, run.max_parallel)) as ex:
        try:
            list(ex.map(work, range(len(specs))))
        except KeyboardInterrupt:
            run.global_stop.set()
            local_stop.set()
            raise
    return [outcomes[i] for i in sorted(outcomes)]


# --------------------------------------------------------------------------- listing and code check


def _get_small(run: Run, url: str) -> tuple[bytes, str | None]:
    failures = 0
    while True:
        run.check_live(None)
        try:
            resp = run.open(url, {})
            try:
                if resp.status != 200:
                    raise NonRetryable(f"failed_http_{resp.status}", f"listing status {resp.status}")
                data = resp.read(LISTING_PAGE_MAX_BYTES + 1)
                run.acct.transfer(None, len(data))
                if len(data) > LISTING_PAGE_MAX_BYTES:
                    raise NonRetryable("failed_listing_format", "listing page too large")
                nxt = None
                m = re.search(r'<([^>]+)>\s*;\s*rel="next"', resp.headers.get("Link", ""))
                if m:
                    nxt = urllib.parse.urljoin(url, m.group(1))
                return data, nxt
            finally:
                resp.close()
        except (Interrupted, NonRetryable, BudgetRefused):
            raise
        except Exception as e:
            retry, label = classify(e)
            failures += 1
            if not retry:
                raise NonRetryable(label, f"{type(e).__name__}: {e}") from e
            if failures > run.policy.max_retries:
                raise NonRetryable("failed_retries_exhausted", f"{label}: {e}") from e
            run.wait(min(run.policy.backoff_cap, run.policy.backoff_base * 2 ** (failures - 1)), None)


def fetch_listing(run: Run, model: ModelSpec) -> tuple[list[dict[str, Any]] | None, str]:
    """Re-read the repository listing at the pinned revision from the API. Counted and ledgered."""
    acct = run.acct
    row = {"repo": model.repo, "revision": model.revision, "path": "(listing)", "url": model.listing_url,
           "class": "listing", "expected_bytes": None, "expected_sha256": None}
    try:
        res = acct.reserve(LISTING_PAGE_MAX_BYTES)
    except BudgetRefused as e:
        acct.row(**row, status=e.status, cumulative_before=acct.counted, bytes_counted=0, reason=str(e),
                 cumulative_after=acct.counted)
        run.global_stop.set()
        return None, str(e)
    before = acct.counted
    acct.row(**row, status="started", cumulative_before=before)
    entries: list[dict[str, Any]] = []
    status, msg = "completed", ""
    try:
        url = model.listing_url
        for _page in range(LISTING_MAX_PAGES):
            data, link = _get_small(run, url)
            page = json.loads(data)
            if not isinstance(page, list):
                raise NonRetryable("failed_listing_format", "listing is not a JSON array")
            entries.extend(page)
            if link is None:
                break
            url = link
        else:
            raise NonRetryable("failed_listing_format", "too many listing pages")
    except Interrupted as e:
        status = e.status
        if e.status == "interrupted_deadline":
            run.global_stop.set()
    except BudgetRefused as e:
        status, msg = e.status, str(e)
        run.global_stop.set()
    except NonRetryable as e:
        status, msg = e.status, str(e)
    except ValueError as e:
        status, msg = "failed_listing_format", str(e)
    finally:
        acct.release(res)
        acct.row(**row, status=status, cumulative_before=before, bytes_counted=acct.counted - before,
                 bytes_transferred_this_session=acct.counted - before, reason=msg or None,
                 cumulative_after=acct.counted)
    return (entries if status == "completed" else None), msg or status


def check_listing(model: ModelSpec, entries: list[dict[str, Any]]) -> tuple[list[str], list[str]]:
    """(code problems, plan problems): .py files in the listing; missing files, sizes, hashes that differ."""
    code: list[str] = []
    plan: list[str] = []
    by_path: dict[str, dict[str, Any]] = {}
    for e in entries:
        p = str(e.get("path", ""))
        if e.get("type") == "file":
            by_path[p] = e
        if p.lower().endswith(".py"):
            code.append(f"listing contains a Python file: {p}")
    for f in model.files:
        e = by_path.get(f.path)
        if e is None:
            plan.append(f"{f.path}: not in the listing")
            continue
        lfs = e.get("lfs")
        size = lfs.get("size") if isinstance(lfs, dict) else e.get("size")
        if size != f.size:
            plan.append(f"{f.path}: listing size {size} != plan {f.size}")
        if f.lfs:
            oid = lfs.get("oid") if isinstance(lfs, dict) else None
            if oid != f.sha256:
                plan.append(f"{f.path}: listing LFS oid {oid} != plan sha256 {f.sha256}")
        else:
            if isinstance(lfs, dict):
                plan.append(f"{f.path}: plan says not LFS, listing says LFS")
            if f.git_oid_sha1 is not None and e.get("oid") != f.git_oid_sha1:
                plan.append(f"{f.path}: listing git oid {e.get('oid')} != plan {f.git_oid_sha1}")
    return code, plan


def _find_key(obj: Any, key: str) -> bool:
    if isinstance(obj, dict):
        return key in obj or any(_find_key(v, key) for v in obj.values())
    if isinstance(obj, list):
        return any(_find_key(v, key) for v in obj)
    return False


def check_repository_code(model: ModelSpec, plan: Plan) -> list[str]:
    """ADR-0033 section 5, repository-code paragraph, on the fetched files. Returns the problems found."""
    problems: list[str] = []
    dest = Path(model.dest_dir)
    docs: dict[str, Any] = {}
    for name in CODE_CHECK_FILES:
        if not any(f.path == name for f in model.files):
            continue
        try:
            docs[name] = json.loads((dest / name).read_text())
        except (OSError, ValueError) as e:
            problems.append(f"{name}: cannot be read as JSON ({type(e).__name__})")
            continue
        if _find_key(docs[name], "auto_map"):
            problems.append(f"{name}: contains an auto_map key")
    cfg = docs.get("config.json")
    if isinstance(cfg, dict):
        mt = cfg.get("model_type")
        if mt not in plan.allowed_model_types:
            problems.append(f"config.json: model_type {mt!r} not in {list(plan.allowed_model_types)}")
        elif mt != model.expected_model_type:
            problems.append(f"config.json: model_type {mt!r} != expected {model.expected_model_type!r}")
    tok = docs.get("tokenizer_config.json")
    if isinstance(tok, dict) and "tokenizer_class" in tok and tok["tokenizer_class"] not in model.allowed_tokenizer_classes:
        problems.append(
            f"tokenizer_config.json: tokenizer_class {tok['tokenizer_class']!r} not in "
            f"{list(model.allowed_tokenizer_classes)}"
        )
    return problems


# -------------------------------------------------------------------------------------------- phases


def append_jsonl(path: Path, obj: dict[str, Any]) -> None:
    with open(path, "a") as fh:
        fh.write(json.dumps({"time": utc_now(), **obj}) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def run_config_model(run: Run, model: ModelSpec, record: Path) -> dict[str, Any]:
    reasons: list[str] = []
    counted0 = run.acct.counted
    entries, why = fetch_listing(run, model)
    code_problems: list[str] = []
    plan_problems: list[str] = []
    if entries is None:
        reasons.append(f"listing not read: {why}")
    else:
        code_problems, plan_problems = check_listing(model, entries)
    listing_bytes = run.acct.counted - counted0
    files: dict[str, Any] = {}
    outcomes: list[FileOutcome] = []
    specs = [f for f in model.files if f.klass == "config"]
    if entries is not None and not run.global_stop.is_set():
        outcomes = fetch_files(run, specs, threading.Event())
        for o in outcomes:
            files[o.spec.path] = {"status": o.status, "size": o.spec.size, "sha256": o.sha256}
        done = {o.spec.path for o in outcomes}
        reasons += [f"{f.path}: not fetched" for f in specs if f.path not in done]
        reasons += [f"{o.spec.path}: {o.status} {o.message}".strip() for o in outcomes if not o.ok]
    fetch_ok = len(outcomes) == len(specs) and all(o.ok for o in outcomes)
    if entries is not None and fetch_ok:
        code_problems += check_repository_code(model, run.plan)
    reasons += code_problems + plan_problems
    if code_problems:
        status = NOT_RUNNABLE
    elif entries is None:
        status = LISTING_UNAVAILABLE
    elif plan_problems:
        status = PLAN_MISMATCH
    elif any(o.status == "failed_hash" for o in outcomes):
        status = CONFIG_HASH_MISMATCH
    elif not fetch_ok:
        status = CONFIG_INCOMPLETE
    else:
        status = CONFIG_PASSED
    rec = {"kind": "model_record", "phase": "config", "plan_sha256": run.plan_sha, "repo": model.repo,
           "revision": model.revision, "status": status, "reasons": reasons,
           "listing_bytes_counted": listing_bytes, "files": files}
    append_jsonl(record, rec)
    run.say(f"[config] {model.repo}: {status}" + "".join(f"\n    - {r}" for r in reasons))
    return rec


def latest_config_status(record: Path, plan_sha: str, repo: str) -> str | None:
    if not record.exists():
        return None
    last = None
    for line in record.read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if (r.get("kind"), r.get("phase"), r.get("plan_sha256"), r.get("repo")) == (
            "model_record", "config", plan_sha, repo):
            last = r["status"]
    return last


@dataclass
class Summary:
    results: dict[str, str] = field(default_factory=dict)  # repo -> status
    outcomes: list[FileOutcome] = field(default_factory=list)
    not_started: list[str] = field(default_factory=list)
    exit_code: int = 0
    cumulative_after: int = 0


def run_phases(
    plan: Plan, plan_sha: str, *, phase: str, models: list[str] | None, ledger: Path, record: Path,
    policy: Policy, max_parallel: int, deadline_seconds: float, out: TextIO = sys.stdout,
    sleep: Callable[[float], None] = time.sleep,
) -> Summary:
    validate_plan(plan, policy)
    unknown = set(models or []) - {m.repo for m in plan.models}
    if unknown:
        raise PlanError(f"unknown models: {sorted(unknown)}")
    selected = [m for m in plan.models if models is None or m.repo in models]
    acct = Account(ledger, plan, plan_sha)
    run = Run(plan=plan, plan_sha=plan_sha, policy=policy, acct=acct,
              deadline_at=time.monotonic() + deadline_seconds, out=out, max_parallel=max_parallel, sleep=sleep)
    summ = Summary()
    start_count = acct.counted
    run.say(f"[begin] plan {plan_sha}; cumulative before this invocation {start_count}; limit {plan.limit_bytes}; "
            f"M0 ceiling {plan.ceiling_bytes}; deadline {deadline_seconds:.0f}s")

    if phase in ("config", "all"):
        for m in selected:
            if run.global_stop.is_set():
                summ.not_started.append(f"config:{m.repo}")
                continue
            summ.results[m.repo] = run_config_model(run, m, record)["status"]

    if phase in ("weights", "all"):
        eligible: list[ModelSpec] = []
        for m in selected:
            st = latest_config_status(record, plan_sha, m.repo)
            if st == CONFIG_PASSED:
                eligible.append(m)
            else:
                summ.results[m.repo] = st or "NO_CONFIG_RECORD"
                run.say(f"[weights] {m.repo}: not fetched (config status: {st or 'no record for this plan'})")
        specs = [f for m in eligible for f in m.files if f.klass == "weights"]
        if run.global_stop.is_set():
            specs = []
        outcomes = fetch_files(run, specs, threading.Event())
        summ.outcomes += outcomes
        got = {(o.spec.repo, o.spec.path) for o in outcomes}
        summ.not_started += [f"{f.repo}/{f.path}" for f in specs if (f.repo, f.path) not in got]
        for m in eligible:
            ws = [f for f in m.files if f.klass == "weights"]
            mo = [o for o in outcomes if o.spec.repo == m.repo]
            st = WEIGHTS_CHECKED if len(mo) == len(ws) and all(o.ok for o in mo) else WEIGHTS_INCOMPLETE
            summ.results[m.repo] = st
            append_jsonl(record, {
                "kind": "model_record", "phase": "weights", "plan_sha256": plan_sha, "repo": m.repo,
                "revision": m.revision, "status": st,
                "files": {o.spec.path: {"status": o.status, "sha256": o.sha256} for o in mo},
                "not_started": [f.path for f in ws if (f.repo, f.path) not in got]})

    want = CONFIG_PASSED if phase == "config" else WEIGHTS_CHECKED
    all_ok = bool(summ.results) and not summ.not_started and all(v == want for v in summ.results.values())
    failed = [o for o in summ.outcomes if not o.ok]
    deadline_hit = any(o.status == "interrupted_deadline" for o in summ.outcomes) or (
        run.global_stop.is_set() and time.monotonic() > run.deadline_at)
    summ.exit_code = 0 if (all_ok and not failed) else (2 if deadline_hit else 1)
    summ.cumulative_after = acct.counted
    print_summary(run, summ, start_count)
    return summ


def print_summary(run: Run, s: Summary, start_count: int) -> None:
    a = run.acct
    run.say("[summary] ---------------------------------------------------------------")
    for repo, st in s.results.items():
        run.say(f"[summary] {repo}: {st}")
    for o in s.outcomes:
        run.say(f"[summary]   {o.spec.repo}/{o.spec.path}: {o.status}, {o.bytes_counted} bytes this session")
    if s.not_started:
        run.say(f"[summary] not started: {', '.join(s.not_started)}")
    run.say(f"[summary] bytes counted this invocation {a.counted - start_count}; cumulative now {a.counted}; "
            f"headroom under limit {run.plan.limit_bytes - a.counted}; under M0 ceiling "
            f"{run.plan.ceiling_bytes - a.counted}; requests made {run.requests_made}")
    run.say(f"[summary] exit code {s.exit_code} (0 only if everything requested is present and checked; "
            "this is a transfer record, not a scientific result)")


# ------------------------------------------------------------------------------------------ dry run


def dry_run(plan: Plan, plan_sha: str, ledger: Path, out: TextIO = sys.stdout) -> None:
    def p(s: str = "") -> None:
        print(s, file=out)

    p(f"plan sha256: {plan_sha}")
    p(f"destination root: {plan.dest_root}")
    p(f"allowed hosts: {', '.join(plan.allowed_hosts)} (https only)")
    n_files = 0
    for m in plan.models:
        cfg = sum(f.size for f in m.files if f.klass == "config")
        wt = sum(f.size for f in m.files if f.klass == "weights")
        n_files += len(m.files)
        p(f"model {m.repo} @ {m.revision}: {len(m.files)} files, config-class {cfg} B, weights {wt} B, "
          f"total {cfg + wt} B; expected model_type {m.expected_model_type}; "
          f"tokenizer classes {list(m.allowed_tokenizer_classes)}")
        for f in m.files:
            p(f"    {f.klass:8s} {f.size:>14d}  sha256 {'known' if f.sha256 else 'to compute'}  {f.path}")
    if ledger.exists() and ledger.stat().st_size > 0:
        rows = [json.loads(line) for line in ledger.read_text().splitlines() if line.strip()]
        counted = plan.start_total + sum(int(r.get("bytes_counted", 0)) for r in rows)
        p(f"existing ledger {ledger}: {len(rows)} rows; counted so far {counted}")
    p("ledger arithmetic (bytes):")
    for k, v in plan.start_components.items():
        p(f"    {k:62s} {v:>16,d}")
    p(f"    {'start total':62s} {plan.start_total:>16,d}")
    p(f"    {'models (' + str(n_files) + ' files)':62s} {plan.models_total_bytes:>16,d}")
    after = plan.start_total + plan.models_total_bytes
    p(f"    {'start + models':62s} {after:>16,d}")
    p(f"    {'+ dataset allowance':62s} {plan.dataset_allowance_bytes:>16,d}")
    p(f"    {'+ margin':62s} {plan.ceiling_margin_bytes:>16,d}")
    p(f"    {'M0 ceiling':62s} {plan.ceiling_bytes:>16,d}")
    p(f"    {'limit':62s} {plan.limit_bytes:>16,d}")
    p(f"start + models under limit: {after <= plan.limit_bytes}; under M0 ceiling: {after <= plan.ceiling_bytes}")
    p(f"headroom after the models: under limit {plan.limit_bytes - after}, under ceiling {plan.ceiling_bytes - after}")
    p("dry run: no request was made, no file or ledger row was written")


# --------------------------------------------------------------------------------------------- CLI


def main(argv: list[str] | None = None, out: TextIO = sys.stdout) -> int:
    ap = argparse.ArgumentParser(description="Fetch M0 model set B by plain HTTPS (ADR-0033 D0b).")
    ap.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    ap.add_argument("--expect-plan-sha256", help="SHA-256 of the plan file; required unless --dry-run")
    ap.add_argument("--phase", choices=["config", "weights", "all"], default="config")
    ap.add_argument("--models", nargs="+", help="subset of repository ids; default all four")
    ap.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    ap.add_argument("--record", type=Path, default=DEFAULT_RECORD)
    ap.add_argument("--max-parallel", type=int, default=DEFAULT_MAX_PARALLEL)
    ap.add_argument("--deadline-seconds", type=float, help="required unless --dry-run; stops cleanly after it")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)

    plan, sha = load_plan(a.plan)
    if a.expect_plan_sha256 is not None and a.expect_plan_sha256 != sha:
        print(f"REFUSED: plan sha256 is {sha}, expected {a.expect_plan_sha256}", file=out)
        return 3
    policy = Policy(allowed_hosts=frozenset(plan.allowed_hosts))
    try:
        validate_plan(plan, policy)
    except PlanError as e:
        print(f"REFUSED: plan invalid: {e}", file=out)
        return 3
    if a.dry_run:
        dry_run(plan, sha, a.ledger, out)
        return 0
    if a.expect_plan_sha256 is None:
        print("REFUSED: --expect-plan-sha256 is required", file=out)
        return 3
    if a.deadline_seconds is None or a.deadline_seconds <= 0:
        print("REFUSED: --deadline-seconds is required (> 0): no invocation runs without a deadline", file=out)
        return 3
    if a.max_parallel < 1:
        print("REFUSED: --max-parallel must be at least 1", file=out)
        return 3
    try:
        s = run_phases(plan, sha, phase=a.phase, models=a.models, ledger=a.ledger, record=a.record,
                       policy=policy, max_parallel=a.max_parallel, deadline_seconds=a.deadline_seconds, out=out)
    except PlanError as e:
        print(f"REFUSED: {e}", file=out)
        return 3
    return s.exit_code


if __name__ == "__main__":
    sys.exit(main())
