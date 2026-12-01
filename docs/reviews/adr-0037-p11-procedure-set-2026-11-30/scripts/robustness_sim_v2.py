"""ADR-0037 draft 1, Part I: the robustness requirement (version 2).

Version 1 (robustness_sim.py, kept with its outputs as a failed attempt) did not
clip a cluster's paired difference at +/-d.  A cluster mean of a paired
difference cannot lie outside [-d, d] when only a share d of the items differ,
and without the clip the "one cluster carries the effect" shape grows without
bound as G grows (the hit value is -tau * sqrt(G - 1)), which is not a possible
data set and made the one-cell rate rise with G.  Version 2 clips as the
statistics audit of ADR-0034 draft 10 does and re-centres so that the true mean
is exactly the null.

Shapes of the standardised cluster effect u_g (mean 0, variance 1):
  normal        N(0, 1)
  left_skew     -(Exp(1) - 1)
  one_cluster   each cluster independently "hit" with probability q = 1/G;
                hit: -(1 - q)/s, not hit: +q/s, s = sqrt(q (1 - q))
Cluster true difference  D_g = clip(delta0 + tau * u_g, -d, +d);  delta0 is solved so
that E[D_g] equals the null value exactly.  Observed cluster mean = D_g + e_g,
e_g ~ N(0, d/m);  d = 0.20, m = 300.
Simplifications against the audit's model, stated: equal clusters, one lineage per
cluster (no lineage-level noise), normal item error, one discordance profile.

Rules and nulls as in version 1:
  five_seed  ADR-0034 section 9.1 (t on min(4, G-1), seed spread 0.015, every-cell condition)
  one_cell   M0's rule (CR1, t on G - 1, no seed term)
  holds: true change exactly -0.03, reads HOLDS at margin 0.03
  ahead: true difference 0, reads AHEAD (five_seed: with D-bar >= 0.03)

Usage:  python robustness_sim_v2.py > robustness_sim_v2.out.txt   (writes robustness_sim_v2.json)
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


def clip(x: float) -> float:
    return -D if x < -D else (D if x > D else x)


def draw_u(shape: str, rng: random.Random, G: int) -> float:
    if shape == "normal":
        return rng.gauss(0.0, 1.0)
    if shape == "left_skew":
        return 1.0 - rng.expovariate(1.0)
    q = 1.0 / G
    s = math.sqrt(q * (1 - q))
    return -(1 - q) / s if rng.random() < q else q / s


def calibrate(shape: str, tau: float, G: int, null: float) -> tuple[float, float]:
    """delta0 with E[clip(delta0 + tau u)] = null, and the SD of the clipped effect."""
    if shape == "one_cluster":
        q = 1.0 / G
        s = math.sqrt(q * (1 - q))
        hv, mv = -(1 - q) / s, q / s

        def mean(d0: float) -> float:
            return q * clip(d0 + tau * hv) + (1 - q) * clip(d0 + tau * mv)

        sample = None
    else:
        rng = random.Random(job_seed("calib", shape, G))
        sample = [draw_u(shape, rng, G) for _ in range(200000)]

        def mean(d0: float) -> float:
            return sum(clip(d0 + tau * u) for u in sample) / len(sample)

    lo, hi = -D, D
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if mean(mid) < null:
            lo = mid
        else:
            hi = mid
    d0 = 0.5 * (lo + hi)
    if sample is None:
        q = 1.0 / G
        s = math.sqrt(q * (1 - q))
        a, b = clip(d0 - tau * (1 - q) / s), clip(d0 + tau * q / s)
        sd = math.sqrt(q * (a - null) ** 2 + (1 - q) * (b - null) ** 2)
    else:
        sd = math.sqrt(sum((clip(d0 + tau * u) - null) ** 2 for u in sample) / len(sample))
    return d0, sd


def run(job):
    shape, tau, G = job
    out = {"shape": shape, "tau": tau, "G": G}
    sd_e = math.sqrt(D / M)
    t5 = t_ppf(0.95, min(4, G - 1))
    t1 = t_ppf(0.95, G - 1)
    for null_name, null, margin in (("holds", -0.03, 0.03), ("ahead", 0.0, 0.0)):
        d0, sd_eff = calibrate(shape, tau, G, null)
        rng = random.Random(job_seed(shape, tau, G, null_name))
        gauss = rng.gauss
        c5 = c1 = 0
        for _ in range(REPS):
            x = [clip(d0 + tau * draw_u(shape, rng, G)) + gauss(0.0, sd_e) for _ in range(G)]
            mean = sum(x) / G
            var = sum((v - mean) ** 2 for v in x) / (G - 1)
            se_items2 = var / G
            seeds = [gauss(0.0, SIGMA) for _ in range(5)]
            sbar = sum(seeds) / 5.0
            sc2 = sum((v - sbar) ** 2 for v in seeds) / 4.0
            se5 = math.sqrt(sc2 / 5.0 + se_items2)
            dbar = mean + sbar
            ok5 = dbar - t5 * se5 > -margin and mean + min(seeds) > -margin
            if null_name == "ahead":
                ok5 = ok5 and dbar >= 0.03
            if ok5:
                c5 += 1
            if mean - t1 * math.sqrt(se_items2) > -margin:
                c1 += 1
        out[f"five_seed_{null_name}"] = c5 / REPS
        out[f"one_cell_{null_name}"] = c1 / REPS
        out[f"sd_effective_{null_name}"] = sd_eff
    return out


def main() -> None:
    w = sys.stdout.write
    jobs = [(sh, tau, G) for sh in SHAPES for tau in TAUS for G in GS]
    jobs.sort(key=lambda j: -j[2])
    with Pool(8) as pool:
        res = pool.map(run, jobs, chunksize=1)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "robustness_sim_v2.json"), "w") as f:
        json.dump({"reps": REPS, "seed": SEED, "d": D, "m": M, "sigma": SIGMA,
                   "results": sorted(res, key=lambda r: (r["shape"], r["tau"], r["G"]))}, f, indent=1, sort_keys=True)
    idx = {(r["shape"], r["tau"], r["G"]): r for r in res}
    w("ADR-0037 draft 1 -- robustness_sim_v2.py -- synthetic data, nothing measured\n")
    w(f"reps {REPS}; Monte Carlo SE at 0.05 is {math.sqrt(0.05 * 0.95 / REPS):.4f}; d = {D}, m = {M:.0f}, seed spread {SIGMA}\n")
    w("Audit figures for comparison (one cluster carries the deficit, five-seed rule, false HOLDS, tau 0.05 / 0.10, its 'mid' profile or worst):\n")
    w("  G=3 0.144/0.277; G=4 0.149/0.298; G=5 0.143/0.272; G=6 0.121/0.222; G=8 0.091/0.134; G=13 0.059/0.057\n")
    w("  one-cell rule, worst shape and profile: G=4 0.193/0.308; G=8 0.147/0.277; G=13 0.115/0.152\n\n")
    for key, title in (("five_seed_holds", "False HOLDS at the boundary (true change exactly -0.03), FIVE-SEED rule"),
                       ("five_seed_ahead", "False AHEAD at no true difference, FIVE-SEED rule (with D-bar >= 0.03)"),
                       ("one_cell_holds", "False rejection at the non-inferiority boundary, ONE-CELL rule (t on G - 1, no seed term)"),
                       ("one_cell_ahead", "False rejection at zero, ONE-CELL rule"),
                       ("sd_effective_holds", "Effective between-cluster SD after the clip (holds null)")):
        w(f"== {title} ==\n")
        w("shape        tau   " + "".join(f"G={G:<5d}" for G in GS) + "\n")
        for sh in SHAPES:
            for tau in TAUS:
                w(f"{sh:<12} {tau:<5.2f} " + "".join(f"{idx[(sh, tau, G)][key]:<7.3f}" for G in GS) + "\n")
        w("\n")
    w("== Smallest G on the grid from which the rate stays at or under a level for every larger G on the grid ==\n")
    for key in ("five_seed_holds", "five_seed_ahead", "one_cell_holds", "one_cell_ahead"):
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
                w(row + "\n")


if __name__ == "__main__":
    main()
