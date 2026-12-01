"""ADR-0037 draft 1, Part I: the robustness requirement -- the cluster count at
which the registered bound keeps its error rate near 0.05 when the effect is
concentrated in one cluster.  Standard library only; synthetic data; nothing
measured.

Shapes of the standardised cluster effect u_g (mean 0, variance 1), as in the
statistics audit of ADR-0034 draft 10 (simcore_v3.py, re-implemented here from
its description, not copied):
  normal        N(0, 1)
  left_skew     -(Exp(1) - 1)
  one_cluster   each cluster independently "hit" with probability q = 1/G;
                hit: -(1 - q)/s, not hit: +q/s, s = sqrt(q (1 - q))
                (on average one cluster carries the whole deficit)
Cluster mean = theta + tau * u_g + e_g, e_g ~ N(0, d/m); d = 0.20, m = 300.
Simplifications against the audit's model, stated: equal clusters, one lineage per
cluster, no clipping at +/-d, normal item error.

Rules:
  five_seed  ADR-0034 section 9.1: SE = sqrt(s_c^2/5 + CR1^2), t on min(4, G-1), every-cell condition,
             seed spread 0.015
  one_cell   M0's rule: CR1, t on G - 1, no seed term
Nulls (true value exactly at the boundary; any rejection is an error):
  holds   theta = -0.03, reads HOLDS at margin 0.03
  ahead   theta = 0, reads AHEAD (five_seed: with D-bar >= 0.03; one_cell: bound above 0 only)

Usage:  python robustness_sim.py > robustness_sim.out.txt   (writes robustness_sim.json)
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sizing_exact import t_ppf  # noqa: E402

REPS = 20000
SEED = 20261130
GS = (3, 4, 5, 6, 8, 10, 13, 16, 20, 25, 30, 40, 50, 60, 80, 100, 150)
TAUS = (0.03, 0.05, 0.10)
SHAPES = ("normal", "left_skew", "one_cluster")
D, M, SIGMA = 0.20, 300.0, 0.015


def job_seed(*parts) -> int:
    h = hashlib.sha256(("|".join(str(p) for p in (SEED,) + parts)).encode()).digest()
    return int.from_bytes(h[:8], "big")


def run(job):
    shape, tau, G = job
    rng = random.Random(job_seed(shape, tau, G))
    gauss, rnd, expo = rng.gauss, rng.random, rng.expovariate
    sd_e = math.sqrt(D / M)
    q = 1.0 / G
    s = math.sqrt(q * (1 - q))
    hit_v, miss_v = -(1 - q) / s, q / s
    t5 = t_ppf(0.95, min(4, G - 1))
    t1 = t_ppf(0.95, G - 1)
    c = {"five_seed_holds": 0, "five_seed_ahead": 0, "one_cell_holds": 0, "one_cell_ahead": 0}
    for _ in range(REPS):
        if shape == "normal":
            x = [tau * gauss(0.0, 1.0) + gauss(0.0, sd_e) for _ in range(G)]
        elif shape == "left_skew":
            x = [tau * (1.0 - expo(1.0)) + gauss(0.0, sd_e) for _ in range(G)]
        else:
            x = [tau * (hit_v if rnd() < q else miss_v) + gauss(0.0, sd_e) for _ in range(G)]
        mean = sum(x) / G
        var = sum((v - mean) ** 2 for v in x) / (G - 1)
        se_items2 = var / G
        seeds = [gauss(0.0, SIGMA) for _ in range(5)]
        sbar = sum(seeds) / 5.0
        sc2 = sum((v - sbar) ** 2 for v in seeds) / 4.0
        se5 = math.sqrt(sc2 / 5.0 + se_items2)
        mn = mean + min(seeds)
        # null "holds": theta = -0.03, margin 0.03 -> statistic relative to the boundary is `mean`
        if (mean + sbar) - t5 * se5 > 0.0 and mn > 0.0:
            c["five_seed_holds"] += 1
        # null "ahead": theta = 0 -> bound above 0, D-bar >= 0.03, every cell above 0
        if (mean + sbar) - t5 * se5 > 0.0 and (mean + sbar) >= 0.03 and mn > 0.0:
            c["five_seed_ahead"] += 1
        if mean - t1 * math.sqrt(se_items2) > 0.0:
            c["one_cell_holds"] += 1
            c["one_cell_ahead"] += 1
    return {"shape": shape, "tau": tau, "G": G, **{k: v / REPS for k, v in c.items()}}


def main() -> None:
    out = sys.stdout.write
    jobs = [(sh, tau, G) for sh in SHAPES for tau in TAUS for G in GS]
    jobs.sort(key=lambda j: -j[2])
    with Pool(8) as pool:
        res = pool.map(run, jobs, chunksize=1)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "robustness_sim.json"), "w") as f:
        json.dump({"reps": REPS, "seed": SEED, "d": D, "m": M, "sigma": SIGMA, "results": sorted(res, key=lambda r: (r["shape"], r["tau"], r["G"]))}, f, indent=1, sort_keys=True)
    idx = {(r["shape"], r["tau"], r["G"]): r for r in res}
    out("ADR-0037 draft 1 -- robustness_sim.py -- synthetic data, nothing measured\n")
    out(f"reps {REPS}; Monte Carlo SE at 0.05 is {math.sqrt(0.05 * 0.95 / REPS):.4f}; d = {D}, m = {M:.0f}, seed spread {SIGMA}\n")
    out("Audit figures for comparison (one cluster carries the deficit, five-seed rule, false HOLDS, tau 0.05 / 0.10):\n")
    out("  G=3 0.144/0.277; G=4 0.149/0.298; G=5 0.143/0.272; G=6 0.121/0.222; G=8 0.091/0.134; G=13 0.059/0.057\n")
    out("  one-cell rule, worst shape: G=4 0.193/0.308; G=8 0.147/0.277; G=13 0.115/0.152\n\n")
    for key, title in (("five_seed_holds", "False HOLDS at the boundary (true change exactly -0.03), FIVE-SEED rule"),
                       ("five_seed_ahead", "False AHEAD at no true difference, FIVE-SEED rule (with D-bar >= 0.03)"),
                       ("one_cell_holds", "False rejection at the boundary, ONE-CELL rule (t on G - 1, no seed term)")):
        out(f"== {title} ==\n")
        out("shape        tau   " + "".join(f"G={G:<5d}" for G in GS) + "\n")
        for sh in SHAPES:
            for tau in TAUS:
                out(f"{sh:<12} {tau:<5.2f} " + "".join(f"{idx[(sh, tau, G)][key]:<7.3f}" for G in GS) + "\n")
        out("\n")
    out("== Smallest G on the grid from which the rate stays at or under a level for every larger G on the grid ==\n")
    for key in ("five_seed_holds", "five_seed_ahead", "one_cell_holds"):
        for sh in ("left_skew", "one_cluster"):
            for tau in TAUS:
                row = f"{key:<16} {sh:<12} tau {tau:.2f}: "
                for lvl in (0.055, 0.06, 0.075):
                    g_ok = None
                    for G in reversed(GS):
                        if idx[(sh, tau, G)][key] <= lvl:
                            g_ok = G
                        else:
                            break
                    row += f"<= {lvl}: {'none on grid' if g_ok is None else g_ok}   "
                out(row + "\n")


if __name__ == "__main__":
    main()
