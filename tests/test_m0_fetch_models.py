# ruff: noqa: E501
"""M0 stage D0b: tests of studies/m0/fetch_models.py against a LOCAL HTTP server on 127.0.0.1 serving made-up
files. No request leaves the machine. Self-checked only: not independent review, not Astra validation."""

from __future__ import annotations

import hashlib
import io
import json
import random
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest

from studies.m0 import build_fetch_plan_set_b as bp
from studies.m0 import fetch_models as fm

REAL_PLAN = Path(__file__).resolve().parents[1] / "studies/m0/fetch_plan_set_b.json"
REAL_PLAN_SHA256 = "2962e8932dbf2e68e49fbdffee0d52a683627ad80fd9d4679c62310b958a71b7"

# ------------------------------------------------------------------------------------------ the server


class Behavior:
    def __init__(self) -> None:
        self.files: dict[str, bytes] = {}
        self.listings: dict[str, bytes] = {}
        self.listing_headers: dict[str, dict[str, str]] = {}
        self.redirect: dict[str, str] = {}
        self.truncate: dict[str, list[int]] = {}  # path -> bytes to send on successive requests (0 = all)
        self.fail_status: dict[str, list[int]] = {}
        self.ignore_range: set[str] = set()
        self.extra_headers: dict[str, str] = {}
        self.piece_delay = 0.0
        self.log: list[dict[str, Any]] = []
        self.on_request: Any = None
        self.lock = threading.Lock()


def make_handler(b: Behavior) -> type[BaseHTTPRequestHandler]:
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a: Any) -> None:
            pass

        def _send(self, code: int, headers: dict[str, str], body: bytes, cut: int | None = None) -> None:
            self.send_response(code)
            for k, v in {**b.extra_headers, **headers}.items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            out = body if not cut else body[:cut]
            try:
                for i in range(0, len(out), 262144):
                    self.wfile.write(out[i : i + 262144])
                    self.wfile.flush()
                    if b.piece_delay:
                        time.sleep(b.piece_delay)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_GET(self) -> None:  # noqa: N802
            path = self.path
            bare = path.split("?")[0]
            with b.lock:
                b.log.append({"path": bare, "full": path, "range": self.headers.get("Range"),
                              "host": self.headers.get("Host"), "headers": dict(self.headers)})
                fs = b.fail_status.get(bare)
                status = fs.pop(0) if fs else None
                tr = b.truncate.get(bare)
                cut = tr.pop(0) if tr else 0
            if b.on_request:
                b.on_request(bare)
            if status:
                self._send(status, {}, b"x")
                return
            if path in b.listings:
                self._send(200, {"Content-Type": "application/json", **b.listing_headers.get(path, {})}, b.listings[path])
                return
            if bare in b.redirect:
                self.send_response(302)
                self.send_header("Location", b.redirect[bare])
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            data = b.files.get(bare)
            if data is None:
                self._send(404, {}, b"nope")
                return
            rng = self.headers.get("Range")
            if rng and bare not in b.ignore_range:
                start = int(rng.split("=")[1].split("-")[0])
                body = data[start:]
                self._send(206, {"Content-Range": f"bytes {start}-{len(data) - 1}/{len(data)}"}, body, cut)
            else:
                self._send(200, {}, data, cut)

    return H


@pytest.fixture()
def server() -> Any:
    b = Behavior()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(b))
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    b.base = f"http://127.0.0.1:{srv.server_address[1]}"  # type: ignore[attr-defined]
    yield b
    srv.shutdown()
    srv.server_close()


# -------------------------------------------------------------------------------------------- helpers


def rev(i: int) -> str:
    return f"{i:040x}"


def gitoid(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


def default_files(model_type: str = "qwen2", tok: str = "Qwen2Tokenizer", wbytes: int = 2_621_440, seed: int = 1,
                  weights: tuple[str, ...] = ("model.safetensors",)) -> dict[str, bytes]:
    files = {
        "LICENSE": b"Apache-2.0 made-up\n",
        "config.json": json.dumps({"model_type": model_type, "architectures": ["X"]}).encode(),
        "generation_config.json": json.dumps({"do_sample": False}).encode(),
        "tokenizer_config.json": json.dumps({"tokenizer_class": tok, "model_max_length": 10}).encode(),
    }
    for i, w in enumerate(weights):
        files[w] = random.Random(seed * 100 + i).randbytes(wbytes)
    return files


def setup(b: Behavior, tmp: Path, models: list[dict[str, Any]], *, start: int = 1000, limit: int = 10**12,
          allowance: int = 10**6, margin: int = 10**6, hosts: tuple[str, ...] = ("127.0.0.1",)) -> dict[str, Any]:
    """Register files and listings with the server; return the plan as a dict."""
    dest_root = tmp / "models"
    pm = []
    total = 0
    for i, m in enumerate(models, start=1):
        repo, r = m["repo"], rev(i)
        files: dict[str, bytes] = m["files"]
        tweak = m.get("tweak", {})
        entries = []
        pf = []
        for path, data in sorted(files.items()):
            b.files[f"/{repo}/resolve/{r}/{path}"] = data
            lfs = path.endswith(".safetensors")
            sha = hashlib.sha256(data).hexdigest()
            ent: dict[str, Any] = {"type": "file", "oid": gitoid(data) if not lfs else "f" * 40, "size": len(data), "path": path}
            if lfs:
                ent["lfs"] = {"oid": sha, "size": len(data), "pointerSize": 134}
            entries.append(ent)
            spec = {"path": path, "url": f"{b.base}/{repo}/resolve/{r}/{path}", "dest": str(dest_root / repo.replace("/", "__") / r / path),
                    "size": len(data), "sha256": sha, "git_oid_sha1": gitoid(data), "lfs": lfs, "class": fm.file_class(path)}
            spec.update(tweak.get(path, {}))
            pf.append(spec)
            total += spec["size"]
        entries += m.get("extra_listing", [])
        lurl = f"/api/models/{repo}/tree/{r}?recursive=true"
        b.listings[lurl] = json.dumps(m.get("listing", entries)).encode()
        pm.append({"repo": repo, "revision": r, "listing_url": b.base + lurl, "expected_model_type": m.get("model_type", "qwen2"),
                   "allowed_tokenizer_classes": m.get("tok", ["Qwen2Tokenizer"]), "files": pf})
    comps = {"start": start}
    return {"limit_bytes": limit, "start_cumulative": {"total": start, "components": comps},
            "dataset_allowance_bytes": allowance, "ceiling_margin_bytes": margin, "models_total_bytes": total,
            "m0_ceiling_bytes": start + total + allowance + margin, "dest_root": str(dest_root),
            "allowed_hosts": list(hosts), "allowed_model_types": ["qwen2", "glm4"], "models": pm}


POLICY = fm.Policy(allowed_hosts=frozenset({"127.0.0.1"}), allowed_schemes=("http",), request_timeout=5.0,
                   max_retries=3, backoff_base=0.0, backoff_cap=0.0)


def go(tmp: Path, d: dict[str, Any], phase: str = "all", *, policy: fm.Policy = POLICY, parallel: int = 1,
       deadline: float = 120.0, models: list[str] | None = None, tag: str = "") -> tuple[fm.Summary, str]:
    plan = fm.plan_from_dict(d)
    sha = hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()
    out = io.StringIO()
    s = fm.run_phases(plan, sha, phase=phase, models=models, ledger=tmp / "ledger.jsonl", record=tmp / "record.jsonl",
                      policy=policy, max_parallel=parallel, deadline_seconds=deadline, out=out, sleep=lambda x: None)
    return s, out.getvalue()


def ledger_rows(tmp: Path) -> list[dict[str, Any]]:
    return [r for r in (json.loads(x) for x in (tmp / "ledger.jsonl").read_text().splitlines()) if r["kind"] == "row"]


def statuses(tmp: Path, path: str) -> list[str]:
    return [r["status"] for r in ledger_rows(tmp) if r["path"] == path]


def one_model(b: Behavior, tmp: Path, **kw: Any) -> dict[str, Any]:
    files = kw.pop("files", None) or default_files()
    return setup(b, tmp, [{"repo": "org/m1", "files": files, **kw.pop("model", {})}], **kw)


def file_requests(b: Behavior) -> list[dict[str, Any]]:
    return [x for x in b.log if "/resolve/" in x["path"]]


# ------------------------------------------------------------------------------------------- the tests


def test_happy_path_rows_before_bytes_and_counts(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    seen: list[tuple[str, bool]] = []
    lp = tmp_path / "ledger.jsonl"

    def peek(path: str) -> None:
        name = path.rsplit("/", 1)[-1] if "/resolve/" in path else "(listing)"
        rows = [json.loads(x) for x in lp.read_text().splitlines()]
        seen.append((name, any(r.get("path") == name and r.get("status") == "started" for r in rows)))

    server.on_request = peek
    s, out = go(tmp_path, d)
    assert s.exit_code == 0, out
    assert seen and all(ok for _, ok in seen), seen  # a started row existed before every first request
    total = d["models_total_bytes"]
    rows = ledger_rows(tmp_path)
    listing = [r for r in rows if r["class"] == "listing" and r["status"] == "completed"][0]["bytes_counted"]
    assert listing > 0
    assert s.cumulative_after == 1000 + total + listing
    for name in d["models"][0]["files"]:
        p = name["path"]
        assert statuses(tmp_path, p) == ["started", "completed"]
        assert Path(name["dest"]).exists() and not Path(name["dest"] + ".part").exists()
    done = [r for r in rows if r["status"] == "completed" and r["class"] != "listing"]
    assert all(r["sha256"] and r["total_file_bytes"] == r["bytes_transferred_this_session"] for r in done)
    assert "success" not in out.lower()


def test_cumulative_never_decreases_across_rows(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    go(tmp_path, d)
    go(tmp_path, d, "weights")
    last = 0
    for r in ledger_rows(tmp_path):
        assert r.get("bytes_counted", 0) >= 0
        if "cumulative_after" in r:
            assert r["cumulative_after"] >= r["cumulative_before"]
            assert r["cumulative_after"] >= last
            last = r["cumulative_after"]


def test_request_headers_carry_no_credentials(server: Behavior, tmp_path: Path) -> None:
    go(tmp_path, one_model(server, tmp_path))
    assert server.log
    for x in server.log:
        keys = {k.lower() for k in x["headers"]}
        assert not keys & {"cookie", "authorization", "proxy-authorization"}
        assert x["headers"]["User-Agent"] == "range-fetch/1.0"
        assert x["headers"]["Accept-Encoding"] == "identity"
    assert all(x["range"] and x["range"].startswith("bytes=") for x in file_requests(server))


def test_redirect_on_allowed_host_is_followed(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    w = [f for f in d["models"][0]["files"] if f["path"] == "model.safetensors"][0]
    server.files["/cdn/blob"] = server.files[f"/org/m1/resolve/{rev(1)}/model.safetensors"]
    server.redirect[f"/org/m1/resolve/{rev(1)}/model.safetensors"] = f"{server.base}/cdn/blob"
    s, out = go(tmp_path, d)
    assert s.exit_code == 0, out
    assert Path(w["dest"]).exists()
    done = [r for r in ledger_rows(tmp_path) if r["path"] == "model.safetensors" and r["status"] == "completed"][0]
    assert done["final_host"] == "127.0.0.1"
    assert any(x["path"] == "/cdn/blob" and x["range"] for x in server.log)


def test_redirect_to_host_outside_allowlist_is_refused(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    port = server.base.rsplit(":", 1)[1]  # type: ignore[attr-defined]
    server.files["/cdn/blob"] = b"x" * 10
    server.redirect[f"/org/m1/resolve/{rev(1)}/model.safetensors"] = f"http://localhost:{port}/cdn/blob"
    s, out = go(tmp_path, d)
    assert s.exit_code == 1
    assert statuses(tmp_path, "model.safetensors")[-1] == "refused_host"
    assert not any((x["host"] or "").startswith("localhost") for x in server.log)  # never contacted


def test_truncated_response_resumes_from_disk_and_counts_once(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    p = f"/org/m1/resolve/{rev(1)}/model.safetensors"
    server.truncate[p] = [1_000_000]
    s, out = go(tmp_path, d)
    assert s.exit_code == 0, out
    reqs = [x for x in server.log if x["path"] == p]
    assert len(reqs) == 2 and reqs[1]["range"] == "bytes=1000000-"
    done = [r for r in ledger_rows(tmp_path) if r["path"] == "model.safetensors" and r["status"] == "completed"][0]
    assert done["bytes_counted"] == 2_621_440  # the truncated bytes are counted once, not twice
    assert "[retry]" in out


def test_http_503_is_retried_and_404_is_not(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    p = f"/org/m1/resolve/{rev(1)}/model.safetensors"
    server.fail_status[p] = [503, 503]
    s, _ = go(tmp_path, d)
    assert s.exit_code == 0 and len([x for x in server.log if x["path"] == p]) == 3
    # a fresh world for 404
    b2 = Behavior()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(b2))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    b2.base = f"http://127.0.0.1:{srv.server_address[1]}"  # type: ignore[attr-defined]
    try:
        t2 = tmp_path / "two"
        t2.mkdir()
        d2 = one_model(b2, t2)
        del b2.files[f"/org/m1/resolve/{rev(1)}/model.safetensors"]
        s2, _ = go(t2, d2)
        assert s2.exit_code == 1
        assert statuses(t2, "model.safetensors")[-1] == "failed_http_404"
        assert len([x for x in b2.log if x["path"].endswith("model.safetensors")]) == 1
    finally:
        srv.shutdown()
        srv.server_close()


def test_wrong_hash_kept_under_new_name_and_everything_stops(server: Behavior, tmp_path: Path) -> None:
    files = default_files(weights=("model-00001-of-00002.safetensors", "model-00002-of-00002.safetensors"))
    d = one_model(server, tmp_path, files=files)
    first = [f for f in d["models"][0]["files"] if f["path"] == "model-00001-of-00002.safetensors"][0]
    sp = f"/org/m1/resolve/{rev(1)}/model-00001-of-00002.safetensors"
    server.files[sp] = bytes(reversed(server.files[sp]))  # same size, different content than the pinned hash
    s, out = go(tmp_path, d, parallel=1)
    assert s.exit_code == 1
    assert statuses(tmp_path, "model-00001-of-00002.safetensors")[-1] == "failed_hash"
    dest = Path(first["dest"])
    assert not dest.exists() and not Path(first["dest"] + ".part").exists()
    kept = list(dest.parent.glob(dest.name + ".failed_hash.*"))
    assert len(kept) == 1 and kept[0].stat().st_size == len(files["model-00001-of-00002.safetensors"])
    assert not any(x["path"].endswith("00002-of-00002.safetensors") for x in server.log)  # stop: second never requested
    row = [r for r in ledger_rows(tmp_path) if r["path"] == "model-00001-of-00002.safetensors" and r["status"] == "failed_hash"][0]
    assert row["bytes_counted"] == len(files["model-00001-of-00002.safetensors"])  # transferred bytes stay counted


def test_wrong_git_blob_id_for_small_file_without_sha256(server: Behavior, tmp_path: Path) -> None:
    files = default_files()
    files["merges.txt"] = b"a b\nc d\n"
    d = one_model(server, tmp_path, files=files)
    m = [f for f in d["models"][0]["files"] if f["path"] == "merges.txt"][0]
    m["sha256"] = None
    server.files[f"/org/m1/resolve/{rev(1)}/merges.txt"] = b"a b\nc e\n"  # same size, other bytes than the listed blob id
    s, out = go(tmp_path, d)
    assert s.exit_code == 1
    assert statuses(tmp_path, "merges.txt")[-1] == "failed_hash"
    assert list(server.log) and not any(x["path"].endswith("model.safetensors") for x in file_requests(server))
    assert [v for v in s.results.values()] == [fm.CONFIG_HASH_MISMATCH]


def test_unknown_sha256_is_computed_and_recorded(server: Behavior, tmp_path: Path) -> None:
    files = default_files()
    files["merges.txt"] = b"a b\nc d\n"
    d = one_model(server, tmp_path, files=files)
    [f for f in d["models"][0]["files"] if f["path"] == "merges.txt"][0]["sha256"] = None
    s, out = go(tmp_path, d)
    assert s.exit_code == 0, out
    done = [r for r in ledger_rows(tmp_path) if r["path"] == "merges.txt" and r["status"] == "completed"][0]
    assert done["sha256"] == hashlib.sha256(files["merges.txt"]).hexdigest() and done["expected_sha256"] is None


def test_size_mismatch_between_plan_and_server(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    w = [f for f in d["models"][0]["files"] if f["path"] == "model.safetensors"][0]
    sp = f"/org/m1/resolve/{rev(1)}/model.safetensors"
    server.files[sp] = server.files[sp][:-100]  # the server holds fewer bytes than plan and listing say
    s, out = go(tmp_path, d)
    assert s.exit_code == 1
    assert statuses(tmp_path, "model.safetensors")[-1] == "failed_size_mismatch"
    assert not Path(w["dest"]).exists()
    assert sum(r.get("bytes_counted", 0) for r in ledger_rows(tmp_path) if r["path"] == "model.safetensors") == 0


@pytest.mark.parametrize("bad", ["auto_map_config", "auto_map_nested_tokenizer", "custom_tokenizer_class", "model_type_unknown",
                                 "model_type_wrong_family", "py_in_listing"])
def test_repository_code_check_blocks_weights(server: Behavior, tmp_path: Path, bad: str) -> None:
    files = default_files()
    kw: dict[str, Any] = {}
    if bad == "auto_map_config":
        files["config.json"] = json.dumps({"model_type": "qwen2", "auto_map": {"AutoModel": "m.M"}}).encode()
    elif bad == "auto_map_nested_tokenizer":
        files["tokenizer_config.json"] = json.dumps({"tokenizer_class": "Qwen2Tokenizer", "x": [{"auto_map": 1}]}).encode()
    elif bad == "custom_tokenizer_class":
        files["tokenizer_config.json"] = json.dumps({"tokenizer_class": "MyCustomTokenizer"}).encode()
    elif bad == "model_type_unknown":
        files["config.json"] = json.dumps({"model_type": "my_custom_arch"}).encode()
    elif bad == "model_type_wrong_family":
        files["config.json"] = json.dumps({"model_type": "glm4"}).encode()  # allowed family but not this model's
    else:
        kw["extra_listing"] = [{"type": "file", "oid": "e" * 40, "size": 12, "path": "modeling_custom.py"}]
    d = setup(server, tmp_path, [{"repo": "org/m1", "files": files, **kw}])
    s, out = go(tmp_path, d, "all")
    assert s.results["org/m1"] == fm.NOT_RUNNABLE, out
    assert fm.NOT_RUNNABLE == "REFERENCE NOT RUNNABLE LOCALLY (NEEDS REPOSITORY CODE)"
    assert s.exit_code == 1
    assert not any(x["path"].endswith("model.safetensors") for x in server.log)  # none of its weights fetched
    rec = [json.loads(x) for x in (tmp_path / "record.jsonl").read_text().splitlines()]
    assert rec[0]["status"] == fm.NOT_RUNNABLE and rec[0]["reasons"]


def test_failing_model_does_not_block_the_other(server: Behavior, tmp_path: Path) -> None:
    bad = default_files()
    bad["config.json"] = json.dumps({"model_type": "qwen2", "auto_map": {}}).encode()
    d = setup(server, tmp_path, [{"repo": "org/bad", "files": bad}, {"repo": "org/good", "files": default_files(seed=2)}])
    s, out = go(tmp_path, d)
    assert s.results["org/bad"] == fm.NOT_RUNNABLE and s.results["org/good"] == fm.WEIGHTS_CHECKED
    assert not any("/org/bad/" in x["path"] and x["path"].endswith("model.safetensors") for x in server.log)
    assert any("/org/good/" in x["path"] and x["path"].endswith("model.safetensors") for x in server.log)


def test_listing_size_mismatch_is_a_plan_mismatch(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    r = rev(1)
    lst = json.loads(server.listings[f"/api/models/org/m1/tree/{r}?recursive=true"])
    for e in lst:
        if e["path"] == "model.safetensors":
            e["lfs"]["size"] += 1
    server.listings[f"/api/models/org/m1/tree/{r}?recursive=true"] = json.dumps(lst).encode()
    s, out = go(tmp_path, d)
    assert s.results["org/m1"] == fm.PLAN_MISMATCH
    assert not any(x["path"].endswith("model.safetensors") for x in file_requests(server))


def test_listing_pages_are_followed(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    key = f"/api/models/org/m1/tree/{rev(1)}?recursive=true"
    allof = json.loads(server.listings[key])
    server.listings[key] = json.dumps(allof[:2]).encode()
    nxt = f"/api/models/org/m1/tree/{rev(1)}?recursive=true&cursor=2"
    server.listing_headers[key] = {"Link": f'<{server.base}{nxt}>; rel="next"'}
    server.listings[nxt] = json.dumps(allof[2:]).encode()
    s, out = go(tmp_path, d, "config")
    assert s.exit_code == 0, out
    assert s.results["org/m1"] == fm.CONFIG_PASSED


def test_x_repo_commit_must_match_pin(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    server.extra_headers["X-Repo-Commit"] = "b" * 40
    s, out = go(tmp_path, d, "config")
    assert s.exit_code == 1
    assert "failed_wrong_commit" in [r["status"] for r in ledger_rows(tmp_path)]


def test_restart_mid_file_continues_and_counts_only_new_bytes(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    p = f"/org/m1/resolve/{rev(1)}/model.safetensors"
    w = [f for f in d["models"][0]["files"] if f["path"] == "model.safetensors"][0]
    one_shot = fm.Policy(allowed_hosts=POLICY.allowed_hosts, allowed_schemes=("http",), request_timeout=5.0, max_retries=0,
                         backoff_base=0.0, backoff_cap=0.0)
    server.truncate[p] = [1_048_576]
    s1, _ = go(tmp_path, d, "all", policy=one_shot)
    assert s1.exit_code == 1 and statuses(tmp_path, "model.safetensors")[-1] == "failed_retries_exhausted"
    part = Path(w["dest"] + ".part")
    assert part.stat().st_size == 1_048_576
    c1 = s1.cumulative_after
    server.log.clear()
    s2, out = go(tmp_path, d, "all")  # a second invocation on the same ledger
    assert s2.exit_code == 0, out
    reqs = [x for x in server.log if x["path"] == p]
    assert [x["range"] for x in reqs] == ["bytes=1048576-"]
    assert s2.cumulative_after - c1 >= 2_621_440 - 1_048_576  # new bytes only (plus the small files and listing)
    total_file = sum(r.get("bytes_counted", 0) for r in ledger_rows(tmp_path) if r["path"] == "model.safetensors")
    assert total_file == 2_621_440  # across both sessions: counted once
    assert Path(w["dest"]).exists() and not part.exists()


def test_part_file_left_by_a_killed_process_is_counted(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    w = [f for f in d["models"][0]["files"] if f["path"] == "model.safetensors"][0]
    data = server.files[f"/org/m1/resolve/{rev(1)}/model.safetensors"]
    Path(w["dest"]).parent.mkdir(parents=True)
    Path(w["dest"] + ".part").write_bytes(data[:500_000])  # no ledger row exists for these bytes
    s, out = go(tmp_path, d)
    assert s.exit_code == 0, out
    assert "reconciled_unledgered_part_bytes" in statuses(tmp_path, "model.safetensors")
    assert sum(r.get("bytes_counted", 0) for r in ledger_rows(tmp_path) if r["path"] == "model.safetensors") == len(data)
    assert [x["range"] for x in server.log if x["path"].endswith("model.safetensors")] == ["bytes=500000-"]


def test_range_not_honoured_from_nonzero_offset_does_not_corrupt(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    p = f"/org/m1/resolve/{rev(1)}/model.safetensors"
    w = [f for f in d["models"][0]["files"] if f["path"] == "model.safetensors"][0]
    Path(w["dest"]).parent.mkdir(parents=True)
    Path(w["dest"] + ".part").write_bytes(server.files[p][:1000])
    server.ignore_range.add(p)
    s, _ = go(tmp_path, d)
    assert s.exit_code == 1 and statuses(tmp_path, "model.safetensors")[-1] == "failed_range_not_honoured"
    assert Path(w["dest"] + ".part").stat().st_size == 1000  # untouched


def test_server_that_ignores_range_at_offset_zero_is_accepted(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    server.ignore_range.add(f"/org/m1/resolve/{rev(1)}/model.safetensors")
    s, out = go(tmp_path, d)
    assert s.exit_code == 0, out


def test_limit_refusal_makes_no_request(server: Behavior, tmp_path: Path) -> None:
    files = default_files(wbytes=5 * 1024 * 1024)
    d = one_model(server, tmp_path, files=files, limit=1000 + 4 * 1024 * 1024)
    s, out = go(tmp_path, d)
    assert s.exit_code == 1
    assert statuses(tmp_path, "model.safetensors") == ["refused_limit"]
    assert not any(x["path"].endswith("model.safetensors") for x in server.log)


def test_ceiling_refusal_makes_no_request(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path, allowance=0, margin=0, wbytes=0) if False else one_model(server, tmp_path, allowance=0, margin=0)
    s, out = go(tmp_path, d)
    # the config phase's own bytes (small files and the listing) are already counted, so the weight file no longer fits
    assert s.exit_code == 1
    assert statuses(tmp_path, "model.safetensors") == ["refused_ceiling"]
    assert not any(x["path"].endswith("model.safetensors") for x in server.log)


def test_refusal_stops_everything_after_it(server: Behavior, tmp_path: Path) -> None:
    files = default_files(weights=("model-00001-of-00002.safetensors", "model-00002-of-00002.safetensors"), wbytes=2_621_440)
    d = one_model(server, tmp_path, files=files, limit=1000 + 4_500_000)
    s, out = go(tmp_path, d, parallel=1)
    assert s.exit_code == 1
    st1 = statuses(tmp_path, "model-00001-of-00002.safetensors")
    assert st1 == ["started", "completed"]
    assert statuses(tmp_path, "model-00002-of-00002.safetensors") == ["refused_limit"]


def test_already_complete_file_is_skipped_and_counts_zero(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    s1, _ = go(tmp_path, d)
    assert s1.exit_code == 0
    server.log.clear()
    s2, out = go(tmp_path, d, "weights")
    assert s2.exit_code == 0, out
    assert server.log == []  # not one request
    assert statuses(tmp_path, "model.safetensors") == ["started", "completed", "skipped_complete"]
    assert s2.cumulative_after == s1.cumulative_after
    assert s2.outcomes[0].bytes_counted == 0 and s2.outcomes[0].status == "skipped_complete"


def test_existing_final_file_with_wrong_content_is_not_overwritten(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    w = [f for f in d["models"][0]["files"] if f["path"] == "model.safetensors"][0]
    go(tmp_path, d, "config")
    Path(w["dest"]).write_bytes(b"x" * w["size"])
    s, out = go(tmp_path, d, "weights")
    assert s.exit_code == 1
    assert statuses(tmp_path, "model.safetensors") == ["refused_existing_final_mismatch"]
    assert Path(w["dest"]).read_bytes() == b"x" * w["size"] and not any(x["path"].endswith("model.safetensors") for x in server.log)


def test_weights_phase_needs_a_passing_config_record(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    s, out = go(tmp_path, d, "weights")
    assert s.exit_code == 1 and s.results["org/m1"] == "NO_CONFIG_RECORD"
    assert file_requests(server) == []


def test_parallel_two_files(server: Behavior, tmp_path: Path) -> None:
    files = default_files(weights=("model-00001-of-00002.safetensors", "model-00002-of-00002.safetensors"))
    d = one_model(server, tmp_path, files=files)
    s, out = go(tmp_path, d, parallel=2)
    assert s.exit_code == 0, out
    total = sum(f["size"] for f in d["models"][0]["files"])
    assert s.cumulative_after - 1000 - total > 0 and s.cumulative_after - 1000 - total < 10_000  # only the listing extra
    assert not list(Path(d["dest_root"]).rglob("*.part"))


def test_deadline_stops_cleanly_with_rows_written(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    go(tmp_path, d, "config")
    server.piece_delay = 0.4
    s, out = go(tmp_path, d, "weights", deadline=0.5)
    assert s.exit_code == 2, out
    assert statuses(tmp_path, "model.safetensors")[-2:] == ["started", "interrupted_deadline"]
    w = [f for f in d["models"][0]["files"] if f["path"] == "model.safetensors"][0]
    closing = ledger_rows(tmp_path)[-1]
    assert closing["part_bytes_end"] == Path(w["dest"] + ".part").stat().st_size > 0
    assert closing["bytes_counted"] == closing["part_bytes_end"]
    server.piece_delay = 0.0  # and a later run resumes it
    s2, out2 = go(tmp_path, d, "weights")
    assert s2.exit_code == 0, out2


def test_ledger_of_another_plan_is_refused(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    go(tmp_path, d, "config")
    d2 = json.loads(json.dumps(d))
    d2["limit_bytes"] += 1
    with pytest.raises(fm.PlanError):
        go(tmp_path, d2, "config")


@pytest.mark.parametrize("path", ["modeling_x.py", "pytorch_model.bin", "model.pt", "README.md", "sub/config.json", ".gitattributes",
                                  "model.gguf", "added_tokens.json", "../config.json", "tokenizer.model"])
def test_allowlist_rejects(path: str) -> None:
    assert not fm.is_allowlisted(path)


@pytest.mark.parametrize("path", ["model.safetensors", "model-00001-of-00004.safetensors", "model.safetensors.index.json", "config.json",
                                  "generation_config.json", "tokenizer.json", "tokenizer_config.json", "vocab.json", "merges.txt",
                                  "special_tokens_map.json", "chat_template.jinja", "LICENSE"])
def test_allowlist_accepts(path: str) -> None:
    assert fm.is_allowlisted(path)


def test_plan_with_a_non_allowlisted_file_is_invalid(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    f = dict(d["models"][0]["files"][0])
    f["path"] = "modeling_custom.py"
    f["url"] = f["url"].rsplit("/", 1)[0] + "/modeling_custom.py"
    f["dest"] = f["dest"].rsplit("/", 1)[0] + "/modeling_custom.py"
    f["class"] = "config"
    d["models"][0]["files"].append(f)
    d["models_total_bytes"] += f["size"]
    d["m0_ceiling_bytes"] += f["size"]
    with pytest.raises(fm.PlanError, match="allowlist"):
        fm.validate_plan(fm.plan_from_dict(d), POLICY)


def test_production_policy_refuses_http_and_foreign_hosts(server: Behavior, tmp_path: Path) -> None:
    d = one_model(server, tmp_path)
    prod = fm.Policy(allowed_hosts=frozenset({"huggingface.co", "us.aws.cdn.hf.co"}))
    with pytest.raises(fm.PlanError):
        fm.validate_plan(fm.plan_from_dict(d), prod)
    with pytest.raises(fm.HostRefused):
        fm.check_url("https://example.org/x", prod)
    with pytest.raises(fm.HostRefused):
        fm.check_url("http://huggingface.co/x", prod)
    fm.check_url("https://us.aws.cdn.hf.co/xet-bridge-us/abc", prod)


# --------------------------------------------------------------------------------- the real plan file


def test_real_plan_file_hash_totals_and_urls() -> None:
    raw = REAL_PLAN.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == REAL_PLAN_SHA256
    plan, sha = fm.load_plan(REAL_PLAN)
    assert sha == REAL_PLAN_SHA256
    fm.validate_plan(plan, fm.Policy(allowed_hosts=frozenset(plan.allowed_hosts)))
    assert plan.models_total_bytes == 38_162_000_477
    assert sum(f.size for m in plan.models for f in m.files) == 38_162_000_477
    assert sum(len(m.files) for m in plan.models) == 40
    assert plan.start_total == 1_814_219_880 and plan.limit_bytes == 50_000_000_000
    assert plan.ceiling_bytes == 1_814_219_880 + 38_162_000_477 + 2_000_000_000 == 41_976_220_357
    want = {"Qwen/Qwen2.5-0.5B-Instruct": "7ae557604adf67be50417f59c2c2f167def9a775",
            "Qwen/Qwen2.5-1.5B-Instruct": "989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
            "Qwen/Qwen2.5-7B-Instruct": "a09a35458c702b33eeacc393d103063234e8bc28",
            "zai-org/GLM-4-9B-0414": "645b8482494e31b6b752272bf7f7f273ef0f3caf"}
    assert {m.repo: m.revision for m in plan.models} == want
    per = {m.repo: sum(f.size for f in m.files) for m in plan.models}
    assert per == {"Qwen/Qwen2.5-0.5B-Instruct": 999_597_690, "Qwen/Qwen2.5-1.5B-Instruct": 3_098_967_011,
                   "Qwen/Qwen2.5-7B-Instruct": 15_242_799_511, "zai-org/GLM-4-9B-0414": 18_820_636_265}
    for m in plan.models:
        for f in m.files:
            assert f.url == f"https://huggingface.co/{m.repo}/resolve/{m.revision}/{f.path}"
            assert f.dest == f"/Users/daniellaloush/dandush03/ArborLM/data/m0/models/{m.repo.replace('/', '__')}/{m.revision}/{f.path}"
            assert (f.klass == "weights") == f.path.endswith(".safetensors")
            assert f.sha256 is not None or (f.git_oid_sha1 is not None and not f.lfs)
            if f.lfs:
                assert f.sha256 is not None


def test_plan_builder_refuses_to_overwrite_and_is_deterministic(tmp_path: Path) -> None:
    a = json.dumps(bp.build(), indent=1) + "\n"
    assert a.encode() == REAL_PLAN.read_bytes()
    out = tmp_path / "p.json"
    out.write_text("x")
    import sys
    argv = sys.argv
    sys.argv = ["x", "--out", str(out)]
    try:
        assert bp.main() == 3
    finally:
        sys.argv = argv
    assert out.read_text() == "x"


# ---------------------------------------------------------------------------------------------- the CLI


def test_cli_refuses_wrong_plan_hash_without_touching_ledger(tmp_path: Path) -> None:
    out = io.StringIO()
    led = tmp_path / "l.jsonl"
    rc = fm.main(["--plan", str(REAL_PLAN), "--expect-plan-sha256", "0" * 64, "--deadline-seconds", "5", "--ledger", str(led)], out)
    assert rc == 3 and "REFUSED" in out.getvalue() and not led.exists()


@pytest.mark.parametrize("extra", [[], ["--deadline-seconds", "0"], ["--deadline-seconds", "-3"]])
def test_cli_refuses_to_run_without_a_deadline(tmp_path: Path, extra: list[str]) -> None:
    out = io.StringIO()
    led = tmp_path / "l.jsonl"
    rc = fm.main(["--plan", str(REAL_PLAN), "--expect-plan-sha256", REAL_PLAN_SHA256, "--ledger", str(led), *extra], out)
    assert rc == 3 and "deadline" in out.getvalue() and not led.exists()


def test_cli_requires_expected_plan_hash(tmp_path: Path) -> None:
    out = io.StringIO()
    rc = fm.main(["--plan", str(REAL_PLAN), "--deadline-seconds", "5", "--ledger", str(tmp_path / "l.jsonl")], out)
    assert rc == 3 and "expect-plan-sha256" in out.getvalue()


def test_cli_dry_run_prints_arithmetic_and_makes_no_request(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*a: Any, **k: Any) -> None:
        raise AssertionError("a request or opener was created in a dry run")

    monkeypatch.setattr(fm, "build_opener", boom)
    out = io.StringIO()
    led = tmp_path / "l.jsonl"
    rc = fm.main(["--plan", str(REAL_PLAN), "--dry-run", "--ledger", str(led)], out)
    text = out.getvalue()
    assert rc == 0 and not led.exists()
    for needle in ["1,814,219,880", "38,162,000,477", "39,976,220,357", "41,976,220,357", "50,000,000,000", "40 files"]:
        assert needle in text
    assert "no request was made" in text
