"""Follow-up on out_bc_packages.json: (1) entries named in M0 attempt-1 requirements but born before M0; (2) do untied entries share
their birth second with a cached tool environment (deps fetched while that environment was built); (3) symlink bytes inside entries
(to reconcile with the clerk's apparent-byte figure); (4) commit dates of M0's requirement files. Prints names only for entries tied to
this repository. Read-only.
Run: python3 -I audit_bc_followup.py <out_bc_packages.json> <repo_root>
"""
import datetime as dt
import json
import os
import stat
import subprocess
import sys
from pathlib import Path

d = json.load(open(sys.argv[1]))
REPO = sys.argv[2]
ARCH = Path.home() / ".cache/uv/archive-v0"


def t(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").timestamp()


post = [r for r in d["entries"] if r["side"] != "before"]
envs = [r for r in post if r.get("is_env")]
pins = d["pins"]
m0_att1 = {k for k, v in pins.items() if "M0 untracked requirements-m0.txt" in v}
m0_att2 = {k for k, v in pins.items() if "M0 untracked requirements-m0-v2.txt" in v}
print("== (1) M0-tied entries")
for r in post:
    if r.get("class", "").startswith("tied: M0"):
        names = [f"{a}=={b}" for a, b in r["dists"]]
        same = [e for e in envs if abs(t(e["birth_utc"]) - t(r["birth_utc"])) <= 2]
        inside = [e["birth_utc"] for e in same if any(f"{a}=={b}" in names for a, b in e["dists"])]
        n_untied = [sum(1 for a, b in e["dists"] if f"{a}=={b}" not in pins) for e in same]
        print(f"  {names} born {r['birth_utc']} in attempt-1 file {any(n in m0_att1 for n in names)}, attempt-2 file {any(n in m0_att2 for n in names)}; "
              f"cached environments born within 2 s: {len(same)} (contain it: {inside}; their packages not tied to this repo: {n_untied})")
print("== (2) untied entries vs cached-environment births")
untied = [r for r in post if r.get("class") == "not tied to this repository"]
for w in (2, 10, 60):
    hit = [r for r in untied if any(abs(t(e["birth_utc"]) - t(r["birth_utc"])) <= w for e in envs)]
    print(f"  within {w:2d} s of a cached-environment birth: {len(hit)} of {len(untied)} entries, {sum(r['bytes'] for r in hit):,d} of {sum(r['bytes'] for r in untied):,d} bytes")
inenv = [r for r in untied if any(tuple(x) in [tuple(y) for y in e["dists"]] for e in envs for x in r["dists"])]
print(f"  untied entries whose dist (name, version) is inside some cached environment born on/after 2026-11-15: {len(inenv)}, {sum(r['bytes'] for r in inenv):,d} bytes")
print("== (3) symlink and non-regular bytes inside on/after entries (lstat sizes)")
sl = 0
for r in post:
    for dp, dn, fn in os.walk(ARCH / r["entry"]):
        for n in fn + dn:
            s = os.lstat(Path(dp, n))
            if stat.S_ISLNK(s.st_mode):
                sl += s.st_size
print(f"  symlink lstat bytes: {sl:,d}; regular-file bytes (mine): on {sum(r['bytes'] for r in post if r['side'] == 'on'):,d}, after {sum(r['bytes'] for r in post if r['side'] == 'after'):,d}")
print("== (4) first commit of M0 requirement files")
for f in ("studies/m0/requirements-m0.txt", "studies/m0/requirements-m0-v2.txt", "studies/m0/constraints-m0-from-lock.txt"):
    out = subprocess.run(["git", "-C", REPO, "log", "--all", "--diff-filter=A", "--format=%h %ad", "--date=iso", "--", f], capture_output=True, text=True, timeout=120).stdout.split("\n")
    print(f"  {f}: {[o for o in out if o]}")
