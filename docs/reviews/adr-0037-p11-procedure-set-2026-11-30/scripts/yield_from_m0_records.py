"""ADR-0037 draft 1, Part I section 3: yield figures read from M0's committed records.

Reads (read-only) studies/m0/manifests/{map_of_record,registration_record,
partition_of_record,status_record_v1}.json of the M0 implementation worktree
given as argv[1].  Opens no item, no pool, no sealed value and no model record.
The count of "base names" is this script's own: a lineage id with a trailing
revision suffix (_rN, _fN, _traced, _traced_fN) removed.

Usage:  python yield_from_m0_records.py <m0 worktree> > yield_from_m0_records.out.txt
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import re
import sys

root = sys.argv[1]
M = os.path.join(root, "studies", "m0", "manifests")


def load(name):
    p = os.path.join(M, name)
    raw = open(p, "rb").read()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


mp, h_map = load("map_of_record.json")
reg, h_reg = load("registration_record.json")
part, h_part = load("partition_of_record.json")
st, h_st = load("status_record_v1.json")
print("inputs (SHA-256):")
for n, h in (("map_of_record.json", h_map), ("registration_record.json", h_reg), ("partition_of_record.json", h_part), ("status_record_v1.json", h_st)):
    print(f"  {n}: {h}")

SUF = re.compile(r"(_traced)?(_[rf]\d+)?$")


def base(i: str) -> str:
    return SUF.sub("", i)


cluster_of = {}
for c in mp["clusters"]:
    for mem in c["members"]:
        cluster_of[mem] = c["cluster_id"]
group_of = {}
for gi, g in enumerate(mp["groups"]):
    for c in g:
        group_of[c] = gi
registered = reg["registered_lineages"]
cpart = part["cluster_part"]

print("\nper evaluation:")
print("eval  written  base_names  clusters_in_map  registered_lineages  registered_clusters(A+B)  registered_base_names  "
      "registered_ids_without_revision_suffix  borderline_groups_holding_a_registered_cluster(A+B)")
tot = collections.Counter()
allgroups = set()
for e in ("R1", "R2", "M1", "C1"):
    ids = [i for i in mp["lineages"] if i.startswith(e + ".")]
    bn = {base(i) for i in ids}
    cl = {cluster_of[i] for i in ids}
    r = [i for i in registered if i.startswith(e + ".")]
    rc = {cluster_of[i] for i in r}
    rcA = {c for c in rc if cpart[c] == "A"}
    rcB = {c for c in rc if cpart[c] == "B"}
    rb = {base(i) for i in r}
    nosuf = [i for i in r if base(i) == i]
    gA = {group_of[c] for c in rcA}
    gB = {group_of[c] for c in rcB}
    allgroups |= {group_of[c] for c in rc}
    print(f"{e}    {len(ids):<8d} {len(bn):<11d} {len(cl):<16d} {len(r):<20d} {len(rc)} ({len(rcA)}+{len(rcB)}){'':<14} {len(rb):<22d} "
          f"{len(nosuf):<39d} {len(gA | gB)} ({len(gA)}+{len(gB)})")
    for k, v in (("written", len(ids)), ("base", len(bn)), ("reg", len(r)), ("regc", len(rc)), ("regb", len(rb))):
        tot[k] += v
    print(f"      yields: registered clusters / base names = {len(rc) / len(bn):.3f}; / written lineages = {len(rc) / len(ids):.3f}; "
          f"groups / base names = {len(gA | gB) / len(bn):.3f}; registered lineages / written = {len(r) / len(ids):.3f}")
gl = {cluster_of[i] for i in registered}
print(f"\nall four: written {tot['written']}, base names {tot['base']} (summed over evaluations), global clusters in the map {len(mp['clusters'])}, "
      f"registered lineages {len(registered)}, distinct registered global clusters {len(gl)} "
      f"(A {sum(1 for c in gl if cpart[c] == 'A')}, B {sum(1 for c in gl if cpart[c] == 'B')}), "
      f"borderline groups holding a registered cluster {len(allgroups)}")
print(f"  distinct registered global clusters / base names = {len(gl) / tot['base']:.3f}; groups / base names = {len(allgroups) / tot['base']:.3f}; "
      f"registered lineages / written = {len(registered) / tot['written']:.3f}")
print(f"  group sizes of the map (clusters per group): {sorted((len(g) for g in mp['groups']), reverse=True)[:6]} ... {len(mp['groups'])} groups")
print(f"  borderline pairs {len(mp['borderline_pairs'])}; links {len(mp['links'])}")
print("\nstatus record, counts by stage:")
print(json.dumps(st["counts"]["not_registered_by_stage_per_evaluation"], indent=1, sort_keys=True))
print(json.dumps(st["counts"]["total_by_status"], sort_keys=True))
