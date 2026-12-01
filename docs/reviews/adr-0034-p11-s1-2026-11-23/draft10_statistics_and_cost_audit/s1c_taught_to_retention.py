"""Part 3(a) addendum: graph distance from each untaught private retention part's clusters (after H12 (a)) to the nearest
cluster taught for P (auditor's own code; standard library). Usage: python s1c_taught_to_retention.py <m0_worktree>"""
import collections
import json
import sys
from pathlib import Path

MAN = Path(sys.argv[1]) / "studies/m0/manifests"
mp = json.loads((MAN / "map_of_record.json").read_text())
st = json.loads((MAN / "status_record_v1.json").read_text())
member_of = {m: c["cluster_id"] for c in mp["clusters"] for m in c["members"]}
adj = collections.defaultdict(set)
for a, b in mp["borderline_pairs"]:
    ga, gb = member_of[a], member_of[b]
    if ga != gb:
        adj[ga].add(gb)
        adj[gb].add(ga)
A = collections.defaultdict(set)
for k, v in st["lineages"].items():
    if v["status"] == "REGISTERED" and v["cluster_part"] == "A":
        A[v["evaluation"]].add(v["global_cluster"])


def dist(src):
    d = {src: 0}
    fr = [src]
    while fr:
        nx = []
        for x in fr:
            for y in adj[x]:
                if y not in d:
                    d[y] = d[x] + 1
                    nx.append(y)
        fr = nx
    return d


for P in ["R1", "R2", "M1", "C1"]:
    taught = A[P]
    for e in ["R1", "R2", "M1", "C1"]:
        if e == P:
            continue
        part = sorted(A[e] - taught)
        md = [min(dist(g).get(t, 99) for t in taught) for g in part]
        print(f"P={P} retention part {e}: {len(part)} clusters after H12 (a); distance to nearest taught cluster: {dict(sorted(collections.Counter(md).items()))}")
