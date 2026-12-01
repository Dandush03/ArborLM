"""Auditor's own check of stop-candidate classes (b) uv cache entries and (c) environments.

~/.cache/uv is read for names, sizes, dates and symlink targets only (no file content). Committed package pins are collected from
every ref: uv.lock blobs, requirements/constraints files, and `--with <pkg>==<ver>` strings; M0's untracked requirement files are read
from the M0 worktree. Read-only.
Run: python3 -I audit_bc_packages.py <repo_root> <m0_worktree> <out_json>
Writes the full per-entry table to <out_json>; the printed summary names only packages tied to this repository.
"""
import datetime as dt
import json
import os
import re
import stat
import subprocess
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

REPO = Path(sys.argv[1])
M0WT = Path(sys.argv[2])
OUT = Path(sys.argv[3])
CACHE = Path.home() / ".cache/uv"
ARCH = CACHE / "archive-v0"
T15 = dt.datetime(2026, 11, 15, tzinfo=dt.timezone.utc).timestamp()
T16 = dt.datetime(2026, 11, 16, tzinfo=dt.timezone.utc).timestamp()


def side(t):
    return "before" if t < T15 else ("on" if t < T16 else "after")


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def norm(n):
    return re.sub(r"[-_.]+", "-", n).lower()


def git(*a):
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, timeout=300).stdout


def dist_of(dirname):
    m = re.match(r"^(.+?)-([^-]+)\.dist-info$", dirname)
    return (norm(m.group(1)), m.group(2)) if m else None


# ------------------------------------------------------------------ committed pins
refs = [r for r in git("for-each-ref", "--format=%(refname)").split() if r]
pins = defaultdict(set)  # (name, version) -> sources
names_only = defaultdict(set)
lock_blobs = {}
req_blobs = {}
for r in refs:
    for line in git("ls-tree", "-r", r).splitlines():
        meta, path = line.split("\t", 1)
        blob = meta.split()[2]
        base = path.rsplit("/", 1)[-1]
        if path == "uv.lock":
            lock_blobs.setdefault(blob, set()).add(r)
        elif re.match(r"^(requirements|constraints)[^/]*\.txt$", base):
            req_blobs.setdefault(blob, set()).add(f"{r}:{path}")
for blob, rs in lock_blobs.items():
    d = tomllib.loads(git("cat-file", "-p", blob))
    for p in d.get("package", []):
        pins[(norm(p["name"]), p.get("version", "?"))].add(f"uv.lock blob {blob[:10]}")
for blob, ps in req_blobs.items():
    for line in git("cat-file", "-p", blob).splitlines():
        m = re.match(r"^\s*([A-Za-z0-9_.\-]+)(\[[^\]]*\])?==([^\s;\\]+)", line)
        if m:
            pins[(norm(m.group(1)), m.group(3))].add(f"committed {sorted(ps)[0].split(':', 1)[1]} blob {blob[:10]}")
# --with strings across every ref (one git grep over all refs)
WITH = r"--with[ =]+['\"]?([A-Za-z0-9_.\-]+)(\[[^]]*\])?(==([0-9A-Za-z.+\-]+))?"
out = subprocess.run(["git", "-C", str(REPO), "grep", "-h", "-o", "-E", "--", r"--with[ =]+['\"]?[A-Za-z0-9_.-]+(\[[^]]*\])?(==[0-9A-Za-z.+-]+)?", *refs],
                     capture_output=True, text=True, timeout=600).stdout
with_strings = sorted(set(out.split("\n")) - {""})
for s in with_strings:
    m = re.match(WITH, s)
    if not m:
        continue
    n = norm(m.group(1))
    if n in ("locked", "frozen", "no-project", "python", "editable", "requirements", "extra"):
        continue
    if m.group(4):
        pins[(n, m.group(4))].add("committed --with string")
    else:
        names_only[n].add("committed --with string (no version)")
# M0's untracked requirement files
m0_files = sorted((M0WT / "studies/m0").glob("requirements-m0*.txt")) + sorted((M0WT / "studies/m0").glob("constraints-m0*.txt"))
for f in m0_files:
    for line in f.read_text().splitlines():
        m = re.match(r"^\s*([A-Za-z0-9_.\-]+)(\[[^\]]*\])?==([^\s;\\]+)", line)
        if m:
            pins[(norm(m.group(1)), m.group(3))].add(f"M0 untracked {f.name}")
# P10-S2 datagen pins (ledger rows 30-31) and M0 ledger rows
datagen = {k for k, v in pins.items() if any("requirements-datagen" in s for s in v)}
m0pins = {k for k, v in pins.items() if any(s.startswith("M0 untracked requirements") for s in v)}
lock_pins = {k for k, v in pins.items() if any(s.startswith("uv.lock") for s in v)}

# ------------------------------------------------------------------ cache back-links (symlink targets only)
links = defaultdict(list)
for top in ("wheels-v6", "sdists-v9"):
    for dp, dn, fn in os.walk(CACHE / top):
        for n in dn + fn:
            p = Path(dp, n)
            if p.is_symlink():
                t = os.readlink(p)
                if "archive-v0/" in t:
                    links[t.rsplit("/", 1)[-1]].append({"link": str(p.relative_to(CACHE)), "link_mtime": iso(os.lstat(p).st_mtime)})

# ------------------------------------------------------------------ archive entries
entries = []
for e in sorted(os.listdir(ARCH)):
    p = ARCH / e
    st = os.lstat(p)
    if not stat.S_ISDIR(st.st_mode):
        continue
    birth = st.st_birthtime
    rec = {"entry": e, "birth_utc": iso(birth), "side": side(birth), "links": links.get(e, [])}
    if rec["side"] == "before":
        entries.append(rec)  # size not walked for pre-ledger entries (information only: the clerk's figure is used)
        continue
    total, nfiles = 0, 0
    for dp, dn, fn in os.walk(p):
        for n in fn:
            s = os.lstat(Path(dp, n))
            if stat.S_ISREG(s.st_mode):
                total += s.st_size
                nfiles += 1
    tops = os.listdir(p)
    dists = [d for d in (dist_of(t) for t in tops) if d]
    venv = "pyvenv.cfg" in tops
    if venv:  # a cached environment: list its site-packages dist-infos
        for sp in p.glob("lib/python*/site-packages"):
            dists += [d for d in (dist_of(t) for t in os.listdir(sp)) if d]
    rec.update({"bytes": total, "files": nfiles, "dists": dists, "is_env": venv})
    entries.append(rec)


def classify(rec):
    ds = rec["dists"]
    srcs = [l["link"].split("/")[0] + "/" + l["link"].split("/")[1] for l in rec["links"]]
    if rec["is_env"]:
        return "cached environment (venv built from cached wheels; not a download in itself)"
    if any(d[0] == "arborlm" for d in ds) or any(s.startswith("sdists-v9/editable") for s in srcs):
        return "local build of this repository (arborlm editable/source build): not a fetch"
    if not ds:
        return "no dist-info: unknown"
    tied = [d for d in ds if d in pins]
    if tied:
        if all(d in datagen for d in tied):
            return "tied: P10-S2 requirements-datagen (ledger rows 30-31)"
        if all(d in m0pins for d in tied):
            return "tied: M0 requirements (M0 ledger, uncommitted)"
        return "tied: committed pin (" + "; ".join(sorted({s for d in tied for s in pins[d]}))[:200] + ")"
    if any(d[0] in names_only for d in ds):
        return "tied by name only: committed --with without version"
    return "not tied to this repository"


summary = defaultdict(lambda: defaultdict(lambda: [0, 0]))
for r in entries:
    if r["side"] == "before":
        continue
    r["class"] = classify(r)
    summary[r["side"]][r["class"]][0] += 1
    summary[r["side"]][r["class"]][1] += r["bytes"]

# ------------------------------------------------------------------ environments (c)
envs = []
cands = [REPO / ".venv"] + [WTp / ".venv" for WTp in sorted((REPO / ".claude/worktrees").iterdir()) if (WTp / ".venv").is_dir() and not (WTp / ".venv").is_symlink()]
cands += [REPO / "experiments/m0_env_20261130", REPO / "experiments/m0_env_20261130_b"]
for v in cands:
    if not v.is_dir():
        continue
    sps = list(v.glob("lib/python*/site-packages"))
    if not sps:
        continue
    dl = []
    for t in os.listdir(sps[0]):
        d = dist_of(t)
        if d:
            inst = sps[0] / t / "INSTALLER"
            when = os.lstat(inst).st_mtime if inst.exists() else os.lstat(sps[0] / t).st_mtime
            dl.append({"dist": d, "installed_utc": iso(when), "side": side(when), "in_lock": d in lock_pins, "in_m0": d in m0pins, "in_datagen": d in datagen})
    envs.append({"env": str(v.relative_to(REPO)), "n": len(dl), "after": sum(x["side"] == "after" for x in dl),
                 "not_in_lock_or_m0": sorted(f"{x['dist'][0]}=={x['dist'][1]}" for x in dl if not (x["in_lock"] or x["in_m0"] or x["dist"][0] == "arborlm")),
                 "dists": dl})

# map each lock package to the birth of the archive entry that holds it (via wheels-v6 links), to date its fetch
birth_by_dist = defaultdict(list)
for r in entries:
    for l in r["links"]:
        parts = l["link"].split("/")
        if len(parts) >= 4 and parts[0] == "wheels-v6":
            birth_by_dist[(norm(parts[-2]), parts[-1].split("-")[0])].append(r["birth_utc"])

res = {"refs": len(refs), "lock_blobs": {k: sorted(v)[:3] for k, v in lock_blobs.items()}, "req_files": {k: sorted(v)[:3] for k, v in req_blobs.items()},
       "with_strings": with_strings, "m0_files": [str(f) for f in m0_files], "pins": {f"{k[0]}=={k[1]}": sorted(v) for k, v in pins.items()},
       "names_only": {k: sorted(v) for k, v in names_only.items()}, "entries": entries, "summary": summary, "envs": envs,
       "birth_by_dist": {f"{k[0]}=={k[1]}": v for k, v in birth_by_dist.items()}}
OUT.write_text(json.dumps(res, indent=1, default=list))

print("refs", len(refs), "uv.lock blobs", len(lock_blobs), "requirement/constraint files", len(req_blobs), "--with strings", len(with_strings))
print("M0 files", [f.name for f in m0_files])
for s in ("on", "after"):
    tot = [sum(v[0] for v in summary[s].values()), sum(v[1] for v in summary[s].values())]
    print(f"== entries born {s} 2026-11-15: {tot[0]} entries, {tot[1]} bytes")
    for k, v in sorted(summary[s].items(), key=lambda kv: -kv[1][1]):
        print(f"   {v[0]:4d} {v[1]:>14,d}  {k}")
print("pre-ledger entries (count only):", sum(r["side"] == "before" for r in entries))
print("== tied entries (on/after 2026-11-15), names given only for tied ones")
for r in entries:
    if r["side"] != "before" and r["class"].startswith("tied"):
        print(f"   {r['birth_utc']} {r['bytes']:>12,d} {','.join(f'{a}=={b}' for a, b in r['dists'])} | {r['class'][:120]} | links {[l['link'] for l in r['links']][:2]}")
print("== environments")
for e in envs:
    print(f"   {e['env']}: {e['n']} dists, {e['after']} installed after 2026-11-15; not in any uv.lock or M0 file: {e['not_in_lock_or_m0']}")
