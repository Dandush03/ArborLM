"""ADR-0037 draft 2 (review findings R4, R8): the first-page sizing at the items per cluster that
the P11 run can score (50 and 100), beside draft 1's 300.

Five-seed rule of ADR-0034 draft 12 (not approved), simulated with the drafter's own function
sizing_sim.power (draft 1; its self-checks against the audited figures are in sizing_sim.out.txt).
Synthetic normal cluster effects, independent clusters; NOTHING IS MEASURED.
Discordance d (share of items on which the two systems differ): gain 0.30, lead 0.20,
retention 0.10 (retention also at 0.15, ADR-0034's private-part value).
Clusters needed are found by bisection on every integer from 2 to 4,000 (no grid), 20,000 draws
per point.  "none" = the target is above the power at G = 4,000 or at the limit.

Usage: python d2_sizing_items.py > d2_sizing_items.out.txt   (writes d2_sizing_items.json)
"""
from __future__ import annotations

import json
import math
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sizing_sim import cfg_seed, power  # noqa: E402

REPS = 20000
TAUS = (0.03, 0.05, 0.10)
MS = (50, 100, 300)
TARGETS = (0.80, 0.956)
GMAX = 4000
S2 = 0.015 / math.sqrt(2)

READINGS = [
    # name, reading, parameter, true value, d, seed spread of a cell
    ("acquired, gain 0.10", "acquired", 0.05, 0.10, 0.30, 0.015),
    ("acquired, gain 0.15", "acquired", 0.05, 0.15, 0.30, 0.015),
    ("acquired, gain 0.25", "acquired", 0.05, 0.25, 0.30, 0.015),
    ("ahead, lead 0.03", "ahead", 0.03, 0.03, 0.20, 0.015),
    ("ahead, lead 0.05", "ahead", 0.03, 0.05, 0.20, 0.015),
    ("ahead, lead 0.10", "ahead", 0.03, 0.10, 0.20, 0.015),
    ("ahead, lead 0.15", "ahead", 0.03, 0.15, 0.20, 0.015),
    ("level +/-0.05, no difference", "level", 0.05, 0.0, 0.20, 0.015),
    ("holds 0.03, no change, d 0.10", "holds", 0.03, 0.0, 0.10, 0.015),
    ("holds 0.03, no change, d 0.15", "holds", 0.03, 0.0, 0.15, 0.015),
    ("holds 0.05, no change, d 0.10", "holds", 0.05, 0.0, 0.10, 0.015),
    ("holds 0.05, no change, d 0.15", "holds", 0.05, 0.0, 0.15, 0.015),
    ("fails 0.03, drop 0.10", "fails", 0.03, -0.10, 0.10, 0.015),
    ("fails 0.03, drop 0.15", "fails", 0.03, -0.15, 0.10, 0.015),
    ("holds 0.03, no change, d 0.10, five seed-averaged cells of spread 0.0106 (b=2 at 0.015; b=4 at 0.0212)",
     "holds", 0.03, 0.0, 0.10, S2),
]
FIXED_G = (13, 20, 25, 30, 40)


def solve(job):
    name, reading, par, theta, d, sigma, tau, m = job
    cache: dict[int, float] = {}

    def pw(G: int) -> float:
        if G not in cache:
            cache[G] = power(reading, par, theta, tau, float(m), d, G, sigma, REPS, cfg_seed("d2", name, tau, m, G))
        return cache[G]

    cap = power(reading, par, theta, tau, float(m), d, None, sigma, REPS, cfg_seed("d2", name, tau, m, "inf"))
    need = {}
    for tg in TARGETS:
        if cap < tg or pw(GMAX) < tg:
            need[str(tg)] = None
            continue
        lo, hi = 1, GMAX
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if pw(mid) >= tg:
                hi = mid
            else:
                lo = mid
        need[str(tg)] = hi
    at = {str(G): power(reading, par, theta, tau, float(m), d, G, sigma, REPS, cfg_seed("d2-fixed", name, tau, m, G))
          for G in FIXED_G}
    return {"name": name, "tau": tau, "m": m, "cap": cap, "need": need, "power_at": at}


def main() -> None:
    jobs = [(n, r, p, th, d, s, tau, m) for (n, r, p, th, d, s) in READINGS for tau in TAUS for m in MS]
    with Pool(8) as pool:
        res = pool.map(solve, jobs, chunksize=1)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "d2_sizing_items.json"), "w") as f:
        json.dump({"reps": REPS, "results": res}, f, indent=1, sort_keys=True)
    idx = {(r["name"], r["tau"], r["m"]): r for r in res}
    w = sys.stdout.write
    w("ADR-0037 draft 2 -- d2_sizing_items.py -- simulation on synthetic data, nothing measured\n")
    w(f"reps per point {REPS}; Monte Carlo SE at 0.80 is {math.sqrt(0.16 / REPS):.4f}\n\n")
    w("== 1. Clusters needed per part, five-seed rule.  Cells: items per cluster 50 / 100 / 300 ==\n")
    for (n, *_rest) in READINGS:
        w(f"-- {n} --\n")
        for tau in TAUS:
            rs = [idx[(n, tau, m)] for m in MS]

            def c(r, tg):
                g = r["need"][str(tg)]
                return "none" if g is None else str(g)
            w(f"  tau {tau:.2f}: power 0.80: {'/'.join(c(r, 0.80) for r in rs):<16} power 0.956: {'/'.join(c(r, 0.956) for r in rs):<16}"
              f" limit {'/'.join(format(r['cap'], '.3f') for r in rs)}\n")
    w("\n== 2. Power at a fixed number of clusters per part.  Cells: tau 0.03 / 0.05 / 0.10 ==\n")
    for (n, *_rest) in READINGS:
        w(f"-- {n} --\n")
        for m in MS:
            row = f"  m {m:<4d}: "
            for G in FIXED_G:
                row += f"G={G}: " + "/".join(format(idx[(n, tau, m)]["power_at"][str(G)], ".2f") for tau in TAUS) + "   "
            w(row + "\n")


if __name__ == "__main__":
    main()
