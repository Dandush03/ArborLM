"""Auditor's own check of stop-candidate class (a): non-package files under data/ dated after 2026-11-15 (UTC) with no ledger row.

Independent of the clerk's scripts: walks data/ itself, hashes every candidate, and compares against
records written by the study code that produced them (manifests on disk and records committed to git).
Read-only. Run: python3 -I audit_a_data.py <repo_root> <out_json>
Torch-dependent checks (parents .pt internal digests) are done by audit_a_parents.py with the repo's venv python.
"""
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
OUT = Path(sys.argv[2])
DATA = REPO / "data"
CUTOFF_END = dt.datetime(2026, 11, 16, tzinfo=dt.timezone.utc).timestamp()  # "after 2026-11-15" = UTC date >= 2026-11-16
LEDGER_ROW_FILES = {"p10i-s6/wikitext103-train/train-00000-of-00002.parquet", "p10i-s6/wikitext103-train/train-00001-of-00002.parquet"}
DATAGEN_COMMIT = "c3731a76"  # P10-S2 data-generation record (results/p10s2-datagen-2026-11-16/)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(*a: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, timeout=120).stdout


cands = []
for root, dirs, files in os.walk(DATA):
    rel_root = Path(root).relative_to(DATA)
    if rel_root.parts[:1] == ("datagen-packages",):
        continue
    for fn in files:
        p = Path(root) / fn
        rel = str(p.relative_to(DATA))
        st = p.stat()
        if st.st_mtime >= CUTOFF_END and rel not in LEDGER_ROW_FILES:
            cands.append({"rel": rel, "bytes": st.st_size, "mtime_utc": dt.datetime.fromtimestamp(st.st_mtime, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
cands.sort(key=lambda c: c["rel"])
for c in cands:
    c["sha256"] = sha256(DATA / c["rel"])
    c["evidence"] = []

by = {c["rel"]: c for c in cands}

# --- P10-I-S6 D0 manifest
d0 = json.loads((DATA / "p10i-s6/d0/d0_manifest.json").read_text())
for name, dig in d0["files"].items():
    r = f"p10i-s6/d0/{name}"
    if r in by:
        by[r]["evidence"].append(("d0_manifest.json files[] sha256", dig == by[r]["sha256"]))
la = d0["panels"].get("ledger_append", {})
pl = "p10i-shared/panel_ledger.json"
if pl in by and "sha256_after" in la:
    by[pl]["evidence"].append(("d0_manifest panels.ledger_append.sha256_after == panel_ledger.json sha256", la["sha256_after"] == by[pl]["sha256"]))
bk = "p10i-shared/panel_ledger.json.before-p10is2-20261118T105652Z"
if bk in by and "sha256_before" in la:
    by[bk]["evidence"].append(("d0_manifest panels.ledger_append.sha256_before == backup sha256 (NOT expected equal if another append intervened)", la["sha256_before"] == by[bk]["sha256"]))
d0_info = {"ledger_append_keys": sorted(la.keys()), "sha256_before": la.get("sha256_before"), "sha256_after": la.get("sha256_after"),
           "envelope": {k: d0.get(k) for k in ("kind", "git_commit", "commit", "code_commit", "config_sha256", "created_utc", "code") if k in d0},
           "table": {k: v for k, v in d0.get("table", {}).items() if k in ("name", "rows", "sha256", "registered_rows", "calibration_rows")}}

# --- P10-I-S6 parents: the JSON records agree with each other (file digests checked by audit_a_parents.py)
pr = json.loads((DATA / "p10i-s6/parents/parents_record.json").read_text())
for grp in ("registered", "calibration"):
    sub = json.loads((DATA / f"p10i-s6/parents/{grp}_parents.json").read_text())
    by[f"p10i-s6/parents/{grp}_parents.json"]["evidence"].append((f"{grp}_parents.json equals parents_record.json['{grp}']", sub == pr.get(grp)))

# --- P10-S2 bundle manifest
bm = json.loads((DATA / "p10s2-pre-20261115/data/bundle/manifest.json").read_text())
for name, d in bm["files"].items():
    r = f"p10s2-pre-20261115/data/bundle/{name}"
    if r in by:
        by[r]["evidence"].append(("bundle/manifest.json sha256", d["digest"] == by[r]["sha256"]))
pf = json.loads((DATA / "p10s2-pre-20261115/data/prefreeze_record.json").read_text())


def find_key(o, key, path=""):
    out = []
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key:
                out.append((path + "/" + k, v))
            out += find_key(v, key, path + "/" + k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            out += find_key(v, key, path + f"[{i}]")
    return out


SP = "p10s2-pre-20261115/data/student_plain_fp32.pt"
for p_, v in find_key(pf, "student_plain_sha256"):
    by[SP]["evidence"].append((f"prefreeze_record.json {p_}", v == by[SP]["sha256"]))
for p_, v in find_key(pf, "bundle_manifest_sha256"):
    by["p10s2-pre-20261115/data/bundle/manifest.json"]["evidence"].append((f"prefreeze_record.json {p_}", v == by["p10s2-pre-20261115/data/bundle/manifest.json"]["sha256"]))
pf_code = [(p_, v) for key in ("code_commit", "git_commit", "commit", "head") for p_, v in find_key(pf, key) if isinstance(v, str)]

# --- committed SHA256SUMS of the P10-S2 data-generation record (commit c3731a76)
sums = {}
for line in git("show", f"{DATAGEN_COMMIT}:results/p10s2-datagen-2026-11-16/SHA256SUMS").splitlines():
    h, n = line.split(None, 1)
    sums[n.strip().removeprefix("./")] = h
mapping = {
    "p10s2-pre-20261115/data/prefreeze_record.json": "prefreeze_record.json",
    "p10s2-pre-20261115/data/bundle/manifest.json": "bundle_manifest.json",
    "p10s2-pre-20261115/data/datagen_attempts/lead_release.json": "datagen_attempts/lead_release.json",
    "p10s2-pre-20261115/data/lead_release.json": "datagen_attempts/lead_release.json",
}
for i in range(1, 8):
    mapping[f"p10s2-pre-20261115/data/datagen_attempts/attempt-00{i}.json"] = f"datagen_attempts/attempt-00{i}.json"
for r, n in mapping.items():
    if r in by and n in sums:
        by[r]["evidence"].append((f"git {DATAGEN_COMMIT}:results/p10s2-datagen-2026-11-16/SHA256SUMS {n}", sums[n] == by[r]["sha256"]))

res = {"count": len(cands), "bytes": sum(c["bytes"] for c in cands), "files": cands, "d0_manifest_info": d0_info,
       "prefreeze_code_fields": pf_code, "datagen_record_sums": sums}
OUT.write_text(json.dumps(res, indent=1, default=str))
for c in cands:
    ev = "; ".join(f"{n}={'MATCH' if ok else 'DIFF'}" for n, ok in c["evidence"]) or "(no record hash)"
    print(f"{c['rel']}\t{c['bytes']}\t{c['mtime_utc']}\t{c['sha256'][:16]}\t{ev}")
print("COUNT", len(cands), "BYTES", sum(c["bytes"] for c in cands))
print("D0", json.dumps(d0_info))
print("PREFREEZE code fields", json.dumps(pf_code)[:800])
