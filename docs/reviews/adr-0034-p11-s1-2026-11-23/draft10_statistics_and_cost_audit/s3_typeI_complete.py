"""Part 2 COMPLETION driver: same job list, seeds and model (simcore_v3) as s3_typeI.py; runs only the job indices missing
from the first attempt's file (argv[3]) and writes them to argv[2]; slice argv[4] of argv[5]. Part 2: type I error and coverage of the registered procedure at small G (auditor's own code).
Usage: python s3_typeI.py <shard> <out.jsonl>
  shards main0..main7: configurations x 6 distributions x 3 tau x 3 d-profiles x 2 nulls, 20,000 replicates per cell
  shard alt: informational alternatives (CR2/BM, CR0-normal, wild cluster restricted bootstrap with Webb weights, sign-flip)
  shard sens: kappa = 0, seed-by-cluster interaction, larger seed spread
"""
import json
import sys
import time

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import simcore_v3 as sc  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(1)

shard, outp = sys.argv[1], sys.argv[2]
FIRST = sys.argv[3]
NSLICE, SLICE = int(sys.argv[5]), int(sys.argv[4])
CONFIGS = [
    ("G3", [1] * 3, 1500, 0.0), ("G4", [1] * 4, 1500, 0.0), ("G5", [1] * 5, 1500, 0.0), ("G6", [1] * 6, 1500, 0.0),
    ("G8", [1] * 8, 1500, 0.0), ("G13", [1] * 13, 1500, 0.0), ("G7", [1] * 7, 1500, 0.0), ("G11", [1] * 11, 1500, 0.0),
    ("R1.A(4c/5l)", [2, 1, 1, 1], 1500, 0.03), ("R2.A(8c/9l)", [2, 1, 1, 1, 1, 1, 1, 1], 1500, 0.03),
    ("M1.A(8c/15l)", [5, 3, 2, 1, 1, 1, 1, 1], 1500, 0.03), ("C1.A(13c/17l)", [3, 2, 2] + [1] * 10, 1500, 0.03),
    ("R2.B(6c,500)", [1] * 6, 500, 0.03), ("M1.B(6c/8l,500)", [3, 1, 1, 1, 1, 1], 500, 0.03), ("C1.B(4c,500)", [1] * 4, 500, 0.03),
    ("G12", [1] * 12, 1500, 0.0),
]
DISTS = ["normal", "sexp_pos", "sexp_neg", "t3", "twopoint_neg", "twopoint_pos"]
TAUS = [0.02, 0.05, 0.10]
DPROF = {"mid": (0.20,), "low": (0.06,), "mixed": (0.04, 0.30)}
NULLS = [-0.03, 0.0]

jobs = []
if shard.startswith("main"):
    k = int(shard[4:])
    for ci, (name, lpc, n, taul) in enumerate(CONFIGS):
        if ci % 8 != k:
            continue
        for dist in DISTS:
            for tau in TAUS:
                for dp, prof in DPROF.items():
                    for tgt in NULLS:
                        jobs.append(dict(config=name, lpc=lpc, n_items=n, dist=dist, tau=tau, tau_l=taul, d_profile=prof, dprof=dp, target=tgt, reps=20000))
elif shard == "alt":
    for name, lpc, n, taul in CONFIGS[:6]:
        for dist in ["normal", "sexp_neg", "sexp_pos", "twopoint_neg"]:
            jobs.append(dict(config=name, lpc=lpc, n_items=n, dist=dist, tau=0.05, tau_l=taul, d_profile=(0.20,), dprof="mid", target=-0.03, reps=20000, alternatives=True))
elif shard == "sens":
    for name, lpc, n, taul in [CONFIGS[1], CONFIGS[4], CONFIGS[5]]:
        for dist in ["normal", "sexp_neg"]:
            for extra in [dict(kappa=0), dict(sigma_int=0.02), dict(sigma_seed=0.03), dict(sigma_seed=0.0)]:
                jobs.append(dict(config=name, lpc=lpc, n_items=n, dist=dist, tau=0.05, tau_l=taul, d_profile=(0.20,), dprof="mid", target=-0.03, reps=20000, **extra))
else:
    raise SystemExit("unknown shard")

t0 = time.time()
have = [json.loads(x) for x in open(FIRST)]
done_n = len(have)  # the first attempt wrote jobs in order 0..done_n-1
with open(outp, "w") as f:
    for i, j in enumerate(jobs):
        if i < done_n or (i - done_n) % NSLICE != SLICE:
            continue
        meta = {k: v for k, v in j.items() if k not in ("lpc",)}
        args = {k: v for k, v in j.items() if k not in ("config", "dprof")}
        args["seed"] = 20261130 + 7919 * i + 104729 * (hash(shard) % 1000 if False else sum(map(ord, shard)))
        r = sc.simulate(**args)
        meta.update(r)
        meta["seed"] = args["seed"]
        meta["lpc"] = j["lpc"]
        meta["job_index"] = i
        meta["shard"] = shard
        f.write(json.dumps(meta) + "\n")
        f.flush()
print(shard, len(jobs), "cells", round(time.time() - t0, 1), "s")
