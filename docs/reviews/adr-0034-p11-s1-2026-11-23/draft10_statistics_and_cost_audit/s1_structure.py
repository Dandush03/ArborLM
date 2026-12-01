"""P11-S1 statistics audit, part 3(a) and the registered counts used by parts 1 and 2.

Auditor's own code (standard library only). Reads M0's records of record read-only; imports nothing from the study.
Usage: uv run --locked python s1_structure.py <m0_worktree> <out.json>
"""

import collections
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])
MAN = ROOT / "studies/m0/manifests"
FILES = ["registration_record.json", "map_of_record.json", "partition_of_record.json", "status_record_v1.json", "g_gen_record.json"]
REASONS = ROOT / "docs/reviews/m0-fresh-run-2026-11-26/map_of_record_delivery/MAP_REASONS.md"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


out: dict = {"inputs_sha256": {f: sha(MAN / f) for f in FILES}}
out["inputs_sha256"]["MAP_REASONS.md"] = sha(REASONS)

reg = json.loads((MAN / "registration_record.json").read_text())
mp = json.loads((MAN / "map_of_record.json").read_text())
part = json.loads((MAN / "partition_of_record.json").read_text())
st = json.loads((MAN / "status_record_v1.json").read_text())

lin = st["lineages"]
registered = {k for k, v in lin.items() if v.get("status") == "REGISTERED"}
out["registered_count_status_record"] = len(registered)
out["registered_equal_registration_record"] = sorted(registered) == sorted(reg["registered_lineages"])
out["status_values"] = dict(collections.Counter(v.get("status") for v in lin.values()))

member_of = {}
for c in mp["clusters"]:
    for m in c["members"]:
        member_of[m] = c["cluster_id"]
out["status_cluster_equals_map"] = all(member_of[k] == v["global_cluster"] for k, v in lin.items())

table: dict = {}
for k in sorted(registered):
    v = lin[k]
    e, p, g = v["evaluation"], v["cluster_part"], v["global_cluster"]
    table.setdefault(e, {}).setdefault(p, {}).setdefault(g, []).append(k)
counts = {}
for e in sorted(table):
    for p in sorted(table[e]):
        cl = table[e][p]
        counts[f"{e}.{p}"] = {"G": len(cl), "lineages": sum(len(x) for x in cl.values()), "lineages_per_cluster": {g: len(x) for g, x in sorted(cl.items())}}
out["registered_counts"] = counts
out["registration_table_record"] = reg["registration_table_clusters_over_lineages"]

shared = collections.defaultdict(set)
for e in table:
    for p in table[e]:
        for g in table[e][p]:
            shared[(p, g)].add(e)
out["shared_clusters"] = {f"{p}:{g}": sorted(es) for (p, g), es in sorted(shared.items()) if len(es) > 1}
partA = sorted({g for (p, g) in shared if p == "A"})
partB = sorted({g for (p, g) in shared if p == "B"})
out["distinct_registered_clusters"] = {"A": len(partA), "B": len(partB)}

excl = {}
for P in ["R1", "R2", "M1", "C1"]:
    taught = set(table[P]["A"])
    excl[P] = {e: len(set(table[e]["A"]) - taught) for e in table if e != P}
out["retention_part_G_after_H12a"] = excl


def allocate(size: int, k: int) -> list[int]:
    base = size // k
    rem = size - base * k
    return [base + (1 if i < rem else 0) for i in range(k)]


builder = {}
for key, c in counts.items():
    gs = sorted(c["lineages_per_cluster"])
    for size in (1500, 500, 300):
        q = allocate(size, len(gs))
        builder.setdefault(key, {})[str(size)] = {g: {"items": q[i], "per_lineage": allocate(q[i], c["lineages_per_cluster"][g])} for i, g in enumerate(gs)}
out["builder_items"] = builder

cl_ids = [c["cluster_id"] for c in mp["clusters"]]
adj = {g: set() for g in cl_ids}
self_pairs = 0
pair_edges = collections.defaultdict(list)
for a, b in mp["borderline_pairs"]:
    ga, gb = member_of[a], member_of[b]
    if ga == gb:
        self_pairs += 1
        continue
    adj[ga].add(gb)
    adj[gb].add(ga)
    pair_edges[tuple(sorted((ga, gb)))].append((a, b))
out["borderline_pairs"] = len(mp["borderline_pairs"])
out["borderline_pairs_inside_one_cluster"] = self_pairs
out["cluster_edges"] = len(pair_edges)


def components(nodes, adjx):
    seen, comps = set(), []
    for n in nodes:
        if n in seen:
            continue
        stack, comp = [n], []
        seen.add(n)
        while stack:
            x = stack.pop()
            comp.append(x)
            for y in adjx[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        comps.append(sorted(comp))
    return comps


comps = components(cl_ids, adj)
out["component_sizes"] = sorted((len(c) for c in comps), reverse=True)
big = max(comps, key=len)
bigset = set(big)
out["big_group_size"] = len(big)
out["big_group_equals_map_group"] = sorted(big) == sorted(max(mp["groups"], key=len))
out["partA_registered_all_in_big_group"] = all(g in bigset for g in partA)
out["partB_registered_in_big_group"] = [g for g in partB if g in bigset]

reg_clusters = set(partA) | set(partB)
cand = set(part["cluster_part"])
kind = {}
for g in big:
    if g in reg_clusters:
        kind[g] = "registered_A" if g in partA else "registered_B"
    elif g in cand:
        kind[g] = f"candidate_cluster_without_registered_lineage_part_{part['cluster_part'][g]}"
    else:
        kind[g] = "no_candidate_lineage"
out["big_group_node_kinds"] = dict(collections.Counter(kind.values()))


def bfs(src, allowed):
    dist = {src: 0}
    frontier = [src]
    while frontier:
        nxt = []
        for x in frontier:
            for y in adj[x]:
                if y in allowed and y not in dist:
                    dist[y] = dist[x] + 1
                    nxt.append(y)
        frontier = nxt
    return dist


allnodes = set(cl_ids)
per_eval = {}
for e in ["R1", "R2", "M1", "C1"]:
    nodes = sorted(table[e]["A"])
    ns = set(nodes)
    direct = sorted({tuple(sorted((a, b))) for a in nodes for b in adj[a] if b in ns})
    d_full = {g: bfs(g, allnodes) for g in nodes}
    d_regA = {g: bfs(g, set(partA)) for g in nodes}
    d_own = {g: bfs(g, ns) for g in nodes}
    pairs = [(a, b) for i, a in enumerate(nodes) for b in nodes[i + 1:]]
    per_eval[e] = {
        "G_A": len(nodes),
        "clusters": nodes,
        "direct_edges_within_evaluation": [list(x) for x in direct],
        "n_direct_edges": len(direct),
        "n_pairs": len(pairs),
        "degree_within_evaluation": {g: sum(1 for b in adj[g] if b in ns) for g in nodes},
        "degree_full_graph": {g: len(adj[g]) for g in nodes},
        "distance_hist_full_graph": {str(k): v for k, v in sorted(collections.Counter(d_full[a].get(b, -1) for a, b in pairs).items())},
        "distance_hist_through_registered_A_only": {str(k): v for k, v in sorted(collections.Counter(d_regA[a].get(b, -1) for a, b in pairs).items())},
        "distance_hist_within_evaluation_only": {str(k): v for k, v in sorted(collections.Counter(d_own[a].get(b, -1) for a, b in pairs).items())},
        "components_within_evaluation_only": [len(c) for c in components(nodes, {g: adj[g] & ns for g in nodes})],
        "distance_matrix_full_graph": {a: {b: d_full[a].get(b, -1) for b in nodes} for a in nodes},
        "lineages_per_cluster": counts[f"{e}.A"]["lineages_per_cluster"],
    }
out["part_A_graph_per_evaluation"] = per_eval

nsA = set(partA)
directA = sorted({tuple(sorted((a, b))) for a in partA for b in adj[a] if b in nsA})
out["partA_all_registered"] = {
    "n": len(partA),
    "direct_edges": len(directA),
    "components_using_registered_A_nodes_only": [len(c) for c in components(partA, {g: adj[g] & nsA for g in partA})],
    "distance_hist_full_graph": {str(k): v for k, v in sorted(collections.Counter(bfs(a, allnodes).get(b, -1) for i, a in enumerate(partA) for b in partA[i + 1:]).items())},
}

rows = []
for line in REASONS.read_text().splitlines():
    m = re.match(r"\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]*?)\s*\|\s*([A-Z]+)\s*\|\s*([^|]*?)\s*\|\s*(.*)\|\s*$", line)
    if not m:
        continue
    num, a, b, earlier, mine, change, reason = m.groups()
    if mine != "BORDERLINE":
        continue
    ga, gb = member_of.get(a), member_of.get(b)
    rows.append({"row": int(num), "a": a, "b": b, "cluster_a": ga, "cluster_b": gb, "kind_a": kind.get(ga, "outside"), "kind_b": kind.get(gb, "outside"), "reason": reason.split(" A: ")[0].strip()})
out["map_reasons_borderline_rows"] = len(rows)
out["map_reasons_borderline_rows_in_big_group"] = [r for r in rows if r["cluster_a"] in bigset and r["cluster_b"] in bigset]

OUT.write_text(json.dumps(out, indent=1, sort_keys=True))
summary_keys = ["registered_count_status_record", "registered_equal_registration_record", "status_cluster_equals_map", "distinct_registered_clusters", "shared_clusters", "retention_part_G_after_H12a", "borderline_pairs", "borderline_pairs_inside_one_cluster", "cluster_edges", "component_sizes", "big_group_size", "big_group_equals_map_group", "partA_registered_all_in_big_group", "partB_registered_in_big_group", "big_group_node_kinds", "partA_all_registered", "map_reasons_borderline_rows"]
print(json.dumps({k: out[k] for k in summary_keys}, indent=1))
print("borderline rows in big group:", len(out["map_reasons_borderline_rows_in_big_group"]))
for e, v in per_eval.items():
    print(e, "G_A", v["G_A"], "direct edges", v["n_direct_edges"], "of", v["n_pairs"], "pairs; within-eval degrees", sorted(v["degree_within_evaluation"].values()), "| dist full graph", v["distance_hist_full_graph"], "| via registered-A only", v["distance_hist_through_registered_A_only"], "| within eval only", v["distance_hist_within_evaluation_only"], "| within-eval components", v["components_within_evaluation_only"])
for k, c in counts.items():
    print(k, "G", c["G"], "lineages", c["lineages"], "per cluster", sorted(c["lineages_per_cluster"].values(), reverse=True))
