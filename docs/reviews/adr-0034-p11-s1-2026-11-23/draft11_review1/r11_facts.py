"""Recount, from M0's committed item-side records, the facts draft 11 states in sections 6A, 6B and 9.7.
Auditor's own code; standard library; reads JSON records only (no item, no score)."""
import json, sys, hashlib, collections
root = sys.argv[1] + '/studies/m0/manifests/'
def load(n):
    b = open(root + n, 'rb').read(); return json.loads(b), hashlib.sha256(b).hexdigest()
st, h1 = load('status_record_v1.json'); pa, h2 = load('partition_of_record.json'); mp, h3 = load('map_of_record.json')
print('sha256 status', h1); print('sha256 partition', h2); print('sha256 map', h3)
L = st['lineages']
reg = {k: v for k, v in L.items() if v['status'] == 'REGISTERED'}
print('written', len(L), 'registered', len(reg), 'not registered', len(L) - len(reg))
cl = lambda v: v['global_cluster']
for part in 'AB':
    for e in ['R1', 'R2', 'M1', 'C1']:
        lin = [k for k, v in reg.items() if v['evaluation'] == e and v['cluster_part'] == part]
        clus = {cl(reg[k]) for k in lin}
        print(f' part {part} {e}: clusters {len(clus)} lineages {len(lin)}')
regA = {cl(v) for v in reg.values() if v['cluster_part'] == 'A'}
regB = {cl(v) for v in reg.values() if v['cluster_part'] == 'B'}
print('distinct registered part-A clusters', len(regA), '; part-B', len(regB))
grpB = {L[k]['group'] for k, v in reg.items() if v['cluster_part'] == 'B'}
print('part-B registered clusters fall in', len(grpB), 'groups')
partB_all = [c for c, p in pa['cluster_part'].items() if p == 'B']
print('partition clusters with part B:', len(partB_all), '; without a registered lineage:', sorted(set(partB_all) - regB))
groups = mp['groups']; big = max(groups, key=len)
print('largest map group size', len(big), '; registered part-A clusters in it', len(regA & set(big)), '; registered part-B in it', len(regB & set(big)))
linB = [k for k, v in L.items() if v['cluster_part'] == 'B']
print('lineages of part-B clusters', len(linB), '(registered', sum(L[k]['status'] == 'REGISTERED' for k in linB), ')')
linN = [k for k, v in L.items() if v['cluster_part'] == 'none']
print('lineages of clusters with no part', len(linN), '; tied to a part-B group', sum(L[k].get('group_part_beside_it') == 'B' for k in linN))
# cluster graph from borderline pairs
lin2cl = {k: v['global_cluster'] for k, v in L.items()}
edges = set()
for a, b in mp['borderline_pairs']:
    ca, cb = lin2cl[a], lin2cl[b]
    if ca != cb: edges.add(tuple(sorted((ca, cb))))
print('borderline pairs', len(mp['borderline_pairs']), '; edges between clusters', len(edges), '; clusters', len(mp['clusters']), '; groups', len(groups))
inA = [e for e in edges if e[0] in regA and e[1] in regA]
print('direct edges among registered part-A clusters', len(inA))
par = {c: c for c in regA}
def f(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for a, b in inA: par[f(a)] = f(b)
comp = collections.Counter(f(c) for c in regA)
print('components among them', sorted(comp.values(), reverse=True))
for e in ['R1', 'R2', 'M1', 'C1']:
    cs = {cl(v) for v in reg.values() if v['evaluation'] == e and v['cluster_part'] == 'A'}
    k = sum(1 for x in inA if x[0] in cs and x[1] in cs); n = len(cs)
    print(f' {e}: direct links among its own part-A clusters {k} of {n*(n-1)//2}')
