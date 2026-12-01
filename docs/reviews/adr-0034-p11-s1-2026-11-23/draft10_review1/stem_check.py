"""Do registered part-A lineage ids share a name stem with any lineage of a part-B cluster or of a no-part cluster tied to a part-B group?
A crude check of 'derived from' by id only (standard library). Usage: python stem_check.py <m0 worktree>"""
import json, re, sys
st = json.load(open(sys.argv[1].rstrip("/") + "/studies/m0/manifests/status_record_v1.json"))["lineages"]
def stem(i):
    return re.sub(r"(_(f|r)\d+|_traced|_wide|_recursive|_shapes)+$", "", i)
banned = {k for k, v in st.items() if v["cluster_part"] == "B" or (v["cluster_part"] == "none" and v.get("group_part_beside_it") == "B")}
bstems = {stem(k): k for k in banned}
hits = []
for k, v in st.items():
    if v["status"] == "REGISTERED" and v["cluster_part"] == "A":
        s = stem(k)
        if s in bstems:
            hits.append((k, bstems[s]))
        # also: same name after the evaluation prefix
        tail = s.split(".", 1)[1]
        for b in banned:
            if stem(b).split(".", 1)[1] == tail:
                hits.append((k, b))
print("banned lineages:", len(banned))
print("registered part-A lineages sharing a stem with a banned lineage:", sorted(set(hits)))
