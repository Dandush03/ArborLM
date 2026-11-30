"""List, per evaluation, the direct borderline edges among its registered part-A clusters with the map's reasons (auditor's code)."""
import json
import sys

d = json.load(open(sys.argv[1]))
rows = d["map_reasons_borderline_rows_in_big_group"]
for e, v in d["part_A_graph_per_evaluation"].items():
    print(f"== {e}: {v['G_A']} clusters, {v['n_direct_edges']} direct edges")
    for a, b in v["direct_edges_within_evaluation"]:
        rs = [r for r in rows if {r["cluster_a"], r["cluster_b"]} == {a, b}]
        for r in rs:
            print(f"  {a} -- {b} [row {r['row']}: {r['a']} ~ {r['b']}] {r['reason'][:230]}")
kinds = {}
for r in rows:
    k = tuple(sorted((r["kind_a"], r["kind_b"])))
    kinds[k] = kinds.get(k, 0) + 1
print("borderline rows in the big group by node kinds:", kinds)
