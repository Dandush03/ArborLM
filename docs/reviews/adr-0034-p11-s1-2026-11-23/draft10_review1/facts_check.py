"""Independent fact check of ADR-0034 draft 10, sections 6A/6B counts, against M0's records.

Standard library only. Reads (read-only) the M0 manifests from the worktree given as argv[1].
Run: uv run --locked python <this file> <m0 worktree>  (cwd = the m0 worktree)
Imports no arborlm or studies module.
"""
import hashlib
import json
import sys
from collections import defaultdict

root = sys.argv[1].rstrip("/") + "/studies/m0/manifests/"
names = ["g_gen_record", "registration_record", "status_record_v1", "partition_of_record", "map_of_record", "domain_list"]
recs = {}
print("== SHA-256 of the records")
for n in names:
    b = open(root + n + ".json", "rb").read()
    print(f"{n}: {hashlib.sha256(b).hexdigest()}")
    recs[n] = json.loads(b)

st = recs["status_record_v1"]["lineages"]
part = recs["partition_of_record"]["cluster_part"]
groups_p = recs["partition_of_record"]["cluster_groups"]
mp = recs["map_of_record"]
reg_list = set(recs["registration_record"]["registered_lineages"])

print("\n== Lineage totals")
print("written lineages:", len(st), "map lineages:", len(mp["lineages"]))
regd = {k for k, v in st.items() if v["status"] == "REGISTERED"}
print("REGISTERED (status record):", len(regd), " registration list:", len(reg_list), " equal:", regd == reg_list)
print("NOT REGISTERED:", sum(1 for v in st.values() if v["status"] == "NOT REGISTERED"))
print("other statuses:", sorted({v["status"] for v in st.values()}))

bad = [k for k, v in st.items() if v["cluster_part"] != part.get(v["global_cluster"], "none")]
print("status cluster_part != partition cluster_part:", len(bad), bad[:5])

mem = {}
for c in mp["clusters"]:
    for m in c["members"]:
        mem[m] = c["cluster_id"]
bad2 = [k for k, v in st.items() if mem.get(k) != v["global_cluster"]]
print("status global_cluster != map membership:", len(bad2), bad2[:5])

print("\n== Per evaluation, per part: registered clusters / lineages / families")
fam_reg = recs["registration_record"]["evaluations"]
for e in ["R1", "R2", "M1", "C1"]:
    for p in ["A", "B"]:
        ls = sorted(k for k in regd if st[k]["evaluation"] == e and st[k]["cluster_part"] == p)
        cl = sorted({st[k]["global_cluster"] for k in ls})
        fams = fam_reg[e]["parts"][p].get("n_families")
        print(f"{e} part {p}: clusters {len(cl)} / lineages {len(ls)} / families {fams} ; G-1 = {len(cl)-1}")
        print("     clusters:", cl)

print("\n== Clusters with registered lineages of more than one evaluation (shared across evaluations)")
by_cluster = defaultdict(lambda: defaultdict(list))
for k in regd:
    by_cluster[st[k]["global_cluster"]][st[k]["evaluation"]].append(k)
for c in sorted(by_cluster):
    if len(by_cluster[c]) > 1:
        print(f"  {c} part {part.get(c)}: " + "; ".join(f"{e}: {sorted(v)}" for e, v in sorted(by_cluster[c].items())))

print("\n== Distinct clusters with a registered lineage, per part; groups")
for p in ["A", "B"]:
    cl = {c for c in by_cluster if part.get(c) == p}
    gr = {groups_p[c] for c in cl}
    print(f"part {p}: distinct clusters {len(cl)}, distinct partition groups {len(gr)}")

lin2c = {k: v["global_cluster"] for k, v in st.items()}
parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb
for c in mp["clusters"]:
    find(c["cluster_id"])
for a, b in mp["borderline_pairs"]:
    union(lin2c.get(a, mem.get(a, a)), lin2c.get(b, mem.get(b, b)))
comp_A = {find(c) for c in by_cluster if part.get(c) == "A"}
comp_B = {find(c) for c in by_cluster if part.get(c) == "B"}
print("borderline components holding a part-A registered cluster:", len(comp_A))
print("borderline components holding a part-B registered cluster:", len(comp_B))
print("components shared between A and B:", len(comp_A & comp_B))
comp_members = defaultdict(set)
for c in mp["clusters"]:
    comp_members[find(c["cluster_id"])].add(c["cluster_id"])
for r in comp_A:
    m = comp_members[r]
    print(f"  part-A component: {len(m)} clusters in all; with a registered part-A lineage: {len([c for c in m if c in by_cluster and part.get(c)=='A'])}")
print("map groups field count:", len(mp["groups"]), " largest map group size:", max(len(g) for g in mp["groups"]))
pa = [c for c, v in part.items() if v == "A"]
pb = [c for c, v in part.items() if v == "B"]
print("partition clusters with part A:", len(pa), " part B:", len(pb), " clusters with candidate:", recs["partition_of_record"]["n_clusters_with_candidate"])

print("\n== Teaching-ban populations (B1)")
inB = [k for k, v in st.items() if v["cluster_part"] == "B"]
print("lineages of part-B clusters:", len(inB), " registered:", sum(1 for k in inB if k in regd), " NOT REGISTERED:", sum(1 for k in inB if k not in regd))
none = [k for k, v in st.items() if v["cluster_part"] == "none"]
print("lineages of clusters with no part:", len(none))
gpb = defaultdict(int)
for k in none:
    gpb[(st[k].get("group_part_beside_it"), st[k].get("tied_by_borderline_pair"))] += 1
print("  (group_part_beside_it, tied_by_borderline_pair) counts:", dict(gpb))
tied_B = sorted(k for k in none if st[k].get("group_part_beside_it") == "B")
print("  no-part lineages whose group is B:", len(tied_B), tied_B)
noneclB = sorted({st[k]["global_cluster"] for k in tied_B})
print("  their clusters:", len(noneclB), noneclB)
inA = [k for k, v in st.items() if v["cluster_part"] == "A"]
print("lineages of part-A clusters:", len(inA), " registered:", sum(1 for k in inA if k in regd), " NOT REGISTERED:", sum(1 for k in inA if k not in regd))

cross = []
for a, b in mp["borderline_pairs"]:
    ca, cb = lin2c.get(a, a), lin2c.get(b, b)
    if {part.get(ca, "none"), part.get(cb, "none")} == {"A", "B"}:
        cross.append((a, b))
print("borderline pairs with ends in a part-A and a part-B cluster:", len(cross), cross[:5])
compA_all = {find(c) for c in pa}
compB_all = {find(c) for c in pb}
print("borderline components (all clusters) containing both a part-A and a part-B cluster:", len(compA_all & compB_all))
xl = []
for a, b in mp["links"]:
    ca, cb = lin2c.get(a, a), lin2c.get(b, b)
    if {part.get(ca, "none"), part.get(cb, "none")} == {"A", "B"}:
        xl.append((a, b))
print("same-procedure links crossing parts A/B:", len(xl), xl[:5])

print("\n== R1 part B")
r1b = {st[k]["global_cluster"] for k in regd if st[k]["evaluation"] == "R1" and st[k]["cluster_part"] == "B"}
for k, v in sorted(st.items()):
    if v["global_cluster"] in r1b:
        print("   ", k, v["evaluation"], v["status"], v["global_cluster"])

print("\n== Clusters per untaught evaluation's part A after H12 exclusion, for each candidate P")
def reg_clusters(e, p):
    return {st[k]["global_cluster"] for k in regd if st[k]["evaluation"] == e and st[k]["cluster_part"] == p}
for P in ["R1", "R2", "M1", "C1"]:
    taught = reg_clusters(P, "A")
    row = []
    for e in ["R1", "R2", "M1", "C1"]:
        if e != P:
            a = reg_clusters(e, "A")
            row.append(f"{e}: {len(a)} -> {len(a - taught)}")
    print(f"P={P}: " + "; ".join(row))
print("taught-in-A clusters that also hold NOT REGISTERED lineages of other evaluations (relevant to H12 'no lineage in the teaching material'):")
for P in ["R1", "R2", "M1", "C1"]:
    taught = reg_clusters(P, "A")
    for e in ["R1", "R2", "M1", "C1"]:
        if e == P:
            continue
        nr = sorted({c for c in taught if any(v["global_cluster"] == c and v["evaluation"] == e for v in st.values())})
        print(f"  P={P}: clusters of P's teaching that contain any lineage (any status) of {e}: {nr}")

print("\n== M1.ages lineages (registered)")
print(sorted(k for k in regd if st[k]["global_cluster"] == "M1.ages"))
print("\n== K0 in the map?", any(k.startswith("K0") for k in st), [c["cluster_id"] for c in mp["clusters"] if c["cluster_id"].startswith("K0")])
print("\n== registration_record clusters/lineages table:", json.dumps(recs["registration_record"]["registration_table_clusters_over_lineages"]))
print("registration_record N_e:", recs["registration_record"]["N_e"])
