"""Compare every P10-I-S6 data file hash named in the committed candidate plan (git 23cb9b21:studies/p10i_s6/freeze/plan.json)
and in the plan at the tip of claude/p10-i-s6-impl with the files on disk (hashes from out_a_data.json). Read-only.
Run: python3 -I audit_a_plan.py <repo_root> <out_a_data.json>
"""
import json
import subprocess
import sys

REPO, A = sys.argv[1], sys.argv[2]
disk = {"/".join([REPO, "data", f["rel"]]): f["sha256"] for f in json.load(open(A))["files"]}


def walk(o, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(k, str) and k.startswith(REPO + "/data/") and isinstance(v, str):
                acc.append((k, v))
            if isinstance(v, dict) and isinstance(v.get("path"), str) and isinstance(v.get("sha256"), str):
                acc.append((v["path"], v["sha256"]))
            walk(v, acc)
    elif isinstance(o, list):
        for v in o:
            walk(v, acc)
    return acc


for ref in ("23cb9b21", "claude/p10-i-s6-impl"):
    txt = subprocess.run(["git", "-C", REPO, "show", f"{ref}:studies/p10i_s6/freeze/plan.json"], capture_output=True, text=True, timeout=60).stdout
    plan = json.loads(txt)
    pairs = sorted(set(walk(plan, [])))
    print("== plan at", ref, "data-file hashes named:", len(pairs))
    for p, h in pairs:
        d = disk.get(p)
        print(" ", p.replace(REPO + "/", ""), h[:16], "disk:", "MATCH" if d == h else ("not a candidate file" if d is None else "DIFF " + d[:16]))
