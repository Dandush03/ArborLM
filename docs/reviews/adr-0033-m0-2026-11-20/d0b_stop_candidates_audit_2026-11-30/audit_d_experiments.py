"""Auditor's own check of stop-candidate class (d): files over 50,000,000 bytes under experiments/ (base and every worktree whose
experiments/ is a real directory), dated after 2026-11-15 (UTC date >= 2026-11-16).

Read-only. Directories whose name contains "seal" are not entered (names only). P10IS0 update logs are not hashed (35 GB, no record
names their hash); every other candidate is hashed and compared with the run's own records where one exists.
Run: python3 -I audit_d_experiments.py <repo_root> <out_json>
"""
import datetime as dt
import hashlib
import json
import os
import stat
import subprocess
import sys
import tarfile
from collections import defaultdict
from pathlib import Path

REPO = Path(sys.argv[1])
OUT = Path(sys.argv[2])
T16 = dt.datetime(2026, 11, 16, tzinfo=dt.timezone.utc).timestamp()
WT = REPO / ".claude/worktrees"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def git(*a, cwd=REPO):
    return subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, text=True, timeout=120)


bases = [REPO / "experiments"]
for n in sorted(os.listdir(WT)):
    p = WT / n / "experiments"
    if p.is_dir() and not p.is_symlink():
        bases.append(p)
skipped_sealed_dirs = []
big = []
for base in bases:
    for dp, dn, fn in os.walk(base, followlinks=False):
        keep = []
        for d in dn:
            if "seal" in d.lower():
                skipped_sealed_dirs.append(str(Path(dp, d)))
            else:
                keep.append(d)
        dn[:] = keep
        for n in fn:
            p = Path(dp, n)
            st = os.lstat(p)
            if stat.S_ISREG(st.st_mode) and st.st_size > 50_000_000 and st.st_mtime >= T16:
                rel = p.relative_to(base)
                parts = rel.parts
                grp = "/".join(parts[:2]) if parts[0] == "_scratch" else parts[0]
                where = "base" if base == REPO / "experiments" else base.parent.name
                big.append({"path": str(p), "base": where, "group": grp, "bytes": st.st_size, "ino": st.st_ino, "nlink": st.st_nlink,
                            "mtime_utc": dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
big.sort(key=lambda b: b["path"])


def find_hashes(o, acc, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            find_hashes(v, acc, f"{path}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            find_hashes(v, acc, f"{path}[{i}]")
    elif isinstance(o, str) and len(o) == 64 and all(c in "0123456789abcdef" for c in o):
        acc.append((path, o))
    return acc


bundle_student = sha256(REPO / "data/p10s2-pre-20261115/data/bundle/student.pt")
plain_s2 = sha256(REPO / "data/p10s2-pre-20261115/data/student_plain_fp32.pt")
for b in big:
    p = Path(b["path"])
    b["evidence"] = []
    if b["group"].startswith("P10IS0-run"):
        b["sha256"] = None
        continue
    b["sha256"] = sha256(p)
    # every JSON record in the run directory (not entering sealed-named dirs) that names this hash
    run_dir = p
    while run_dir.parent.name not in ("experiments", "_scratch"):
        run_dir = run_dir.parent
    if b["group"].startswith("P10IS2") or b["group"].startswith("P10S0"):
        for dp, dn, fn in os.walk(run_dir):
            dn[:] = [d for d in dn if "seal" not in d.lower()]
            for n in fn:
                if n.endswith(".json") and os.path.getsize(Path(dp, n)) < 50_000_000:
                    try:
                        j = json.loads(Path(dp, n).read_text())
                    except Exception:
                        continue
                    for kp, h in find_hashes(j, []):
                        if h == b["sha256"]:
                            b["evidence"].append(f"named by {Path(dp, n).relative_to(run_dir)} at {kp}")
    if b["sha256"] == bundle_student:
        b["evidence"].append("identical to data/p10s2-pre-20261115/data/bundle/student.pt (P10-S2 datagen output)")
    if b["sha256"] == plain_s2:
        b["evidence"].append("identical to data/p10s2-pre-20261115/data/student_plain_fp32.pt")
    if p.suffix == ".pack":
        gitdir = p.parents[2]
        head = (gitdir / "HEAD").read_text().strip()
        if head.startswith("ref: "):
            refp = gitdir / head[5:]
            sha = refp.read_text().strip() if refp.exists() else None
            if sha is None and (gitdir / "packed-refs").exists():
                for line in (gitdir / "packed-refs").read_text().splitlines():
                    if line.endswith(" " + head[5:]):
                        sha = line.split()[0]
        else:
            sha = head
        cfg = (gitdir / "config").read_text() if (gitdir / "config").exists() else ""
        urls = [ln.split("=", 1)[1].strip() for ln in cfg.splitlines() if ln.strip().startswith("url")]
        exists = git("cat-file", "-e", f"{sha}^{{commit}}").returncode == 0 if sha else False
        b["evidence"].append(f"git clone HEAD {sha} exists in this repository: {exists}; remote urls: {urls or 'none'}")
    if p.suffix == ".tar":
        with tarfile.open(p, "r:") as t:
            names = t.getnames()
        tops = sorted({n.split("/")[0] for n in names})
        sec = sorted({n.split("/")[1] for n in names if n.count("/") >= 1})[:40]
        exts = defaultdict(int)
        for n in names:
            exts[Path(n).suffix] += 1
        modelish = [n for n in names if Path(n).suffix in (".safetensors", ".bin", ".gguf", ".parquet", ".whl", ".pt", ".ckpt")]
        b["evidence"].append(f"tar of {len(names)} members; top-level {tops}; second level (first 40) {sec}; model/dataset/wheel-like members {len(modelish)}: {modelish[:10]}")

groups = defaultdict(lambda: {"files": 0, "bytes": 0})
for b in big:
    k = f"{b['base']} :: {b['group']}"
    groups[k]["files"] += 1
    groups[k]["bytes"] += b["bytes"]
res = {"count": len(big), "bytes": sum(b["bytes"] for b in big), "groups": groups, "files": big, "skipped_sealed_dirs": skipped_sealed_dirs,
       "bases": [str(x) for x in bases]}
OUT.write_text(json.dumps(res, indent=1))
print("COUNT", len(big), "BYTES", res["bytes"])
for k, v in sorted(groups.items(), key=lambda kv: -kv[1]["bytes"]):
    print(f"{k}\t{v['files']}\t{v['bytes']}")
for b in big:
    if not b["group"].startswith("P10IS0-run"):
        print(b["path"].replace(str(REPO) + "/", ""), b["bytes"], b["mtime_utc"], "ino", b["ino"], "nlink", b["nlink"], (b["sha256"] or "")[:16], "|", " || ".join(b["evidence"])[:900])
print("sealed-named directories not entered:", len(skipped_sealed_dirs))
