"""Rewrite out_bc_packages.json so that it names no package unrelated to this repository: dist names not pinned by the repository are
replaced by "<unrelated>", and wheel-link paths of such entries are dropped. Counts, sizes and dates are kept. Also prints group sums
used in the report. Run: python3 -I redact_bc.py out_bc_packages.json out_a_data.json out_d_experiments.json
"""
import json
import sys

p = sys.argv[1]
d = json.load(open(p))
pins = set(d["pins"])
red = 0
for r in d["entries"]:
    keep = []
    for a, b in r.get("dists", []):
        if f"{a}=={b}" in pins or a == "arborlm":
            keep.append([a, b])
        else:
            keep.append(["<unrelated>", ""])
            red += 1
    if "dists" in r:
        r["dists"] = keep
    if r.get("class", "").startswith("not tied") or r.get("is_env") or (r["side"] == "before" and not any(
            f"{l['link'].split('/')[-2]}=={l['link'].split('/')[-1].split('-')[0]}" in pins for l in r["links"] if l["link"].startswith("wheels-v6"))):
        r["links"] = [{"link": "<redacted>", "link_mtime": l["link_mtime"]} for l in r["links"]]
d["birth_by_dist"] = {k: v for k, v in d["birth_by_dist"].items() if k in pins}
open(p, "w").write(json.dumps(d, indent=1))
print("redacted dist names:", red)

a = json.load(open(sys.argv[2]))
grp = {}
for f in a["files"]:
    k = f["rel"].split("/")
    key = "/".join(k[:2]) if k[0] != "p10s2-pre-20261115" else ("bundle" if "bundle" in k else ("student_plain" if k[-1].startswith("student_plain") else "records"))
    grp.setdefault(key, [0, 0])
    grp[key][0] += 1
    grp[key][1] += f["bytes"]
print("class (a) groups:", grp)
e = json.load(open(sys.argv[3]))
g2 = {}
for f in e["files"]:
    n = f["path"]
    key = ("P10IS0" if "P10IS0-run" in n else "IS2Q-plain" if n.endswith("student_plain.pt") else "IS2Q-student" if "P10IS2-Q" in n and n.endswith("student.pt")
           else "IS2Q-bank" if n.endswith("bank.json") else "P10S0" if "P10S0" in n else "ckpt" if n.endswith(".ckpt") else "tar" if n.endswith(".tar")
           else "pack" if n.endswith(".pack") else "other")
    g2.setdefault(key, [0, 0])
    g2[key][0] += 1
    g2[key][1] += f["bytes"]
print("class (d) groups:", g2)
