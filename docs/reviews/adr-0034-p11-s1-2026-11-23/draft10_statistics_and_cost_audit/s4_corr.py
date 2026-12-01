"""Part 3(b): the registered procedure when cluster effects are positively correlated along the borderline graph
(auditor's own code; locked torch). Usage: python s4_corr.py <m0_worktree> <evaluation or 'all'> <out.jsonl>"""
import collections
import json
import math
import sys
from pathlib import Path

import torch

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import simcore_v3 as sc  # noqa: E402

ROOT, EVAL, OUTP = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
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
table = collections.defaultdict(lambda: collections.defaultdict(list))
for k, v in st["lineages"].items():
    if v["status"] == "REGISTERED" and v["cluster_part"] == "A":
        table[v["evaluation"]][v["global_cluster"]].append(k)
group = sorted(max(mp["groups"], key=len))
idx = {g: i for i, g in enumerate(group)}
Ng = len(group)
A = torch.zeros((Ng, Ng), dtype=torch.float64)
for g in group:
    for h in adj[g]:
        if h in idx:
            A[idx[g], idx[h]] = 1.0
Lap = torch.diag(A.sum(1)) - A
linked = [(i, j) for i in range(Ng) for j in range(i + 1, Ng) if A[i, j] > 0]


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


def diffusion_corr(beta):
    K = torch.linalg.matrix_exp(-beta * Lap)
    dd = torch.sqrt(torch.diag(K))
    return K / dd.unsqueeze(0) / dd.unsqueeze(1)


def calib_beta(rho):
    if rho <= 0:
        return 0.0
    lo, hi = 1e-6, 1e4
    for _ in range(100):
        mid = math.sqrt(lo * hi)
        C = diffusion_corr(mid)
        m = float(torch.stack([C[i, j] for i, j in linked]).mean())
        if m < rho:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def tcdf(x, df, n=2000):
    def pdf(u):
        c = math.lgamma((df + 1) / 2) - math.lgamma(df / 2) - 0.5 * math.log(df * math.pi)
        return math.exp(c - (df + 1) / 2 * math.log1p(u * u / df))
    ua = math.atan(abs(x))
    h = ua / n
    s = sum(pdf(math.tan(i * h)) / math.cos(i * h) ** 2 * (1 if i in (0, n) else (4 if i % 2 else 2)) for i in range(n + 1))
    a = s * h / 3
    return 0.5 + a if x > 0 else 0.5 - a


evals = ["R1", "R2", "M1", "C1"] if EVAL == "all" else [EVAL]
RHOS = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8]
betas = {r: calib_beta(r) for r in RHOS}
out = open(OUTP, "w")
for e in evals:
    cl = sorted(table[e])
    G = len(cl)
    lpc = [len(table[e][g]) for g in cl]
    D = torch.tensor([[dist_from(a).get(b, 99) for b in cl] for a in cl], dtype=torch.float64)
    sub = torch.tensor([idx[g] for g in cl])
    Aown = torch.tensor([[1.0 if b in adj[a] else 0.0 for b in cl] for a in cl], dtype=torch.float64)
    for rho in RHOS:
        structs = {}
        structs["block"] = torch.full((G, G), rho, dtype=torch.float64) + (1 - rho) * torch.eye(G, dtype=torch.float64)
        P = torch.where(D == 0, torch.ones_like(D), rho ** D)
        structs["power_rho^dist"] = P
        Cd = diffusion_corr(betas[rho])[sub][:, sub] if rho > 0 else torch.eye(G, dtype=torch.float64)
        structs["diffusion"] = Cd
        structs["direct_links_only"] = torch.eye(G, dtype=torch.float64) + rho * Aown
        for sname, C in structs.items():
            ev = float(torch.linalg.eigvalsh(C).min())
            rec = {"evaluation": e, "G": G, "rho_linked": rho, "structure": sname, "min_eigenvalue": ev,
                   "mean_offdiag_corr": float((C.sum() - G) / (G * (G - 1))), "G_eff": float(G * G / C.sum())}
            if sname == "diffusion":
                rec["beta"] = betas[rho]
                rec["diffusion_corr_by_distance_in_part"] = {str(int(k)): float(C[D == k].mean()) for k in sorted(set(D[D > 0].tolist()))}
            if ev <= 1e-10:
                rec["skipped"] = "not positive definite"
                out.write(json.dumps(rec) + "\n")
                continue
            for tau in (0.05, 0.10):
                for tgt in (-0.03, 0.0):
                    r = sc.simulate(lpc=lpc, n_items=1500, dist="normal", tau=tau, tau_l=0.0, d_profile=(0.20,), target=tgt, reps=20000,
                                    seed=91 + int(rho * 100) * 7 + int(tau * 1000) + (0 if tgt else 3) + hash(sname) % 1, corr=C)
                    rr = dict(rec)
                    rr.update({"tau": tau, "target": tgt})
                    rr.update({k: v for k, v in r.items() if k.startswith("p11") or k.startswith("m0")})
                    if sname == "block":
                        # analytic check for the M0 procedure: total cluster-mean correlation rho*tau^2/(tau^2 + d G / n), t on G-1
                        sw2 = 0.2 * G / 1500
                        re = rho * tau**2 / (tau**2 + sw2)
                        tc = sc.tq95(G - 1)
                        rr["m0_analytic_typeI_block"] = 1 - tcdf(tc * math.sqrt((1 - re) / (1 + (G - 1) * re)), G - 1)
                    out.write(json.dumps(rr) + "\n")
                    out.flush()
print("done", evals)
