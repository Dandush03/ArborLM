"""Part 3(c): power of a pre-scoring diagnostic of between-cluster dependence computed on M0's reference-model development
records for part A (a PROPOSAL; nothing is scored here; synthetic data only). Auditor's own code; locked torch.

Data model per evaluation part A: accuracy of reference model m on cluster g = a_m + b_g + c_mg + e_mg, where c_mg is the
model-by-cluster interaction (what makes paired differences between models vary by cluster), with correlation C across
clusters (diffusion kernel on the borderline graph calibrated to mean correlation rho over linked pairs, as in s4), sd tau_c;
e_mg is binomial noise on the M0 draw (1,500 items balanced over G clusters, accuracy 0.5, independent between models).
Statistic: double-centred residuals r_mg; for each cluster pair the cross-product s_ij = mean_m r_mi r_mj;
  T_link = mean s_ij over directly linked pairs - mean over the other pairs (needs at least one linked pair);
  T_mantel = -Pearson correlation of s_ij with the graph distance d_ij over all pairs (works for R1, which has no direct link).
Reference distribution: 999 relabellings of the clusters (the same permutation for every model). One-sided, alpha 0.05.
Usage: python s6_diag.py <m0_worktree> <out.jsonl>"""
import collections
import json
import math
import sys
from pathlib import Path

import torch

torch.set_num_threads(1)
ROOT, OUTP = Path(sys.argv[1]), sys.argv[2]
MAN = ROOT / "studies/m0/manifests"
mp = json.loads((MAN / "map_of_record.json").read_text())
st = json.loads((MAN / "status_record_v1.json").read_text())
member_of = {m: c["cluster_id"] for c in mp["clusters"] for m in c["members"]}
adj = collections.defaultdict(set)
for a, b in mp["borderline_pairs"]:
    ga, gb = member_of[a], member_of[b]
    if ga != gb:
        adj[ga].add(gb)
        adj[gb].add(ga)
table = collections.defaultdict(set)
for k, v in st["lineages"].items():
    if v["status"] == "REGISTERED" and v["cluster_part"] == "A":
        table[v["evaluation"]].add(v["global_cluster"])
group = sorted(max(mp["groups"], key=len))
idx = {g: i for i, g in enumerate(group)}
A = torch.zeros((len(group), len(group)), dtype=torch.float64)
for g in group:
    for h in adj[g]:
        A[idx[g], idx[h]] = 1.0
Lap = torch.diag(A.sum(1)) - A
linked_all = [(i, j) for i in range(len(group)) for j in range(i + 1, len(group)) if A[i, j] > 0]


def dcorr(beta):
    K = torch.linalg.matrix_exp(-beta * Lap)
    dd = torch.sqrt(torch.diag(K))
    return K / dd.unsqueeze(0) / dd.unsqueeze(1)


def beta_for(rho):
    lo, hi = 1e-6, 1e4
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        C = dcorr(mid)
        if float(torch.stack([C[i, j] for i, j in linked_all]).mean()) < rho:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def dist_from(src):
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


gen = torch.Generator().manual_seed(4100123)
out = open(OUTP, "w")
NREP, NPERM = 2000, 999
for e in ["R1", "R2", "M1", "C1"]:
    cl = sorted(table[e])
    G = len(cl)
    sub = torch.tensor([idx[g] for g in cl])
    Dm = torch.tensor([[float(dist_from(a)[b]) for b in cl] for a in cl], dtype=torch.float64)
    iu = torch.triu_indices(G, G, 1)
    dvec = Dm[iu[0], iu[1]]
    linkmask = dvec == 1
    perms = torch.stack([torch.randperm(G, generator=gen) for _ in range(NPERM)])
    m_g = 1500 // G
    for M in (3, 4):
        for tau_c in (0.05, 0.10):
            for rho in (0.0, 0.3, 0.5, 0.8):
                C = dcorr(beta_for(rho))[sub][:, sub] if rho > 0 else torch.eye(G, dtype=torch.float64)
                Lc = torch.linalg.cholesky(C + 1e-12 * torch.eye(G, dtype=torch.float64))
                c = (torch.randn((NREP, M, G), generator=gen, dtype=torch.float64) @ Lc.T) * tau_c
                p = (0.5 + c).clamp(0.01, 0.99)
                acc = torch.binomial(torch.full_like(p, float(m_g)), p, generator=gen) / m_g
                r = acc - acc.mean(2, keepdim=True) - acc.mean(1, keepdim=True) + acc.mean((1, 2), keepdim=True)

                def stats(rr):
                    s = torch.einsum("nmi,nmj->nij", rr, rr) / rr.shape[1]
                    sv = s[:, iu[0], iu[1]]
                    if linkmask.any() and (~linkmask).any():
                        tl = sv[:, linkmask].mean(1) - sv[:, ~linkmask].mean(1)
                    else:
                        tl = torch.full((rr.shape[0],), float("nan"), dtype=torch.float64)
                    sc = sv - sv.mean(1, keepdim=True)
                    dc = dvec - dvec.mean()
                    tm = -(sc * dc).sum(1) / torch.sqrt((sc**2).sum(1) * (dc**2).sum() + 1e-30)
                    return tl, tm

                tl0, tm0 = stats(r)
                ge_l = torch.zeros(NREP, dtype=torch.float64)
                ge_m = torch.zeros(NREP, dtype=torch.float64)
                for k in range(NPERM):
                    tl, tm = stats(r[:, :, perms[k]])
                    ge_l += (tl >= tl0 - 1e-15).double()
                    ge_m += (tm >= tm0 - 1e-15).double()
                pl = (ge_l + 1) / (NPERM + 1)
                pm = (ge_m + 1) / (NPERM + 1)
                rec = {"evaluation": e, "G": G, "linked_pairs": int(linkmask.sum()), "pairs": int(len(dvec)), "models": M, "tau_c": tau_c,
                       "rho_linked": rho, "reps": NREP, "perms": NPERM,
                       "power_link_stat": float((pl <= 0.05).double().mean()) if linkmask.any() else None,
                       "power_mantel": float((pm <= 0.05).double().mean())}
                out.write(json.dumps(rec) + "\n")
                out.flush()
                print(rec, flush=True)
