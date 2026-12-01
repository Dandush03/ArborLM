"""ADR-0037 draft 1, Part I: cluster counts under the FIVE-SEED rule of ADR-0034
section 9.1 (draft 12, not approved), by simulation.  Standard library only.

Nothing here is a measurement.  Synthetic normal cluster effects, independent
clusters, equal cluster sizes.

Rule simulated (ADR-0034 draft 12, sections 9.1, 9.3, 9.4):
  five cells r = 1..5 score the same items; D_r = theta + A + s_r
     A    mean over the G clusters of (tau * u_g + e_g), u_g ~ N(0,1), e_g ~ N(0, d/m)
          (item error shared by the five cells, as the draft's own simulation has it)
     s_r  seed shift, N(0, sigma^2), sigma = 0.015 unless stated (sigma_plan, unverified)
  D-bar = mean D_r;  s_c^2 = sample variance of D_r
  SE_items = sample SD of the cell-averaged cluster means / sqrt(G)      (CR1)
  SE = sqrt(s_c^2 / 5 + SE_items^2);  bounds D-bar -/+ t(0.95, min(4, G - 1)) * SE
Readings:
  acquired : lower bound > gamma (0.05) and every D_r > gamma / 2
  holds    : lower bound > -margin and every D_r > -margin
  fails    : upper bound < -margin and every D_r < 0
  ahead    : lower bound > 0 and D-bar >= mu (0.03) and every D_r > 0
  level    : lower bound > -0.05 and upper bound < 0.05

Sufficient statistics are drawn directly: A ~ N(0, v/G), S^2 = v * chi2(G-1)/(G-1),
v = tau^2 + d/m.  "inf" is the limit G -> infinity (A = 0, S^2 = 0, t on 4 df).

Usage:  python sizing_sim.py > sizing_sim.out.txt       (writes sizing_sim.json beside it)
"""
from __future__ import annotations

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
GRID = (list(range(2, 31)) + list(range(32, 61, 2)) + list(range(65, 101, 5)) + list(range(110, 201, 10))
        + list(range(225, 501, 25)) + list(range(550, 1001, 50)) + [1200, 1500, 2000, 3000, 5000, 10000])
TAUS = (0.03, 0.05, 0.10)
MS = (100, 300, 1000)
TARGETS = (0.80, 0.956)


def decide(reading: str, par: float, lo: float, hi: float, dbar: float, mn: float, mx: float) -> bool:
    if reading == "acquired":
        return lo > par and mn > par / 2.0
    if reading == "holds":
        return lo > -par and mn > -par
    if reading == "fails":
        return hi < -par and mx < 0.0
    if reading == "ahead":
        return lo > 0.0 and dbar >= par and mn > 0.0
    if reading == "level":
        return lo > -par and hi < par
    raise ValueError(reading)


def power(reading: str, par: float, theta: float, tau: float, m: float, d: float, G: int | None,
          sigma: float, reps: int, seed: int) -> float:
    rng = random.Random(seed)
    v = tau * tau + d / m
    if G is None:
        tq = t_ppf(0.95, 4)
        sdA = 0.0
        shape = 0.0
    else:
        tq = t_ppf(0.95, min(4, G - 1))
        sdA = math.sqrt(v / G)
        shape = (G - 1) / 2.0
    cnt = 0
    gauss = rng.gauss
    for _ in range(reps):
        if G is None:
            a = 0.0
            se_items2 = 0.0
        else:
            a = gauss(0.0, sdA)
            se_items2 = v * rng.gammavariate(shape, 2.0) / (G - 1) / G
        s = [gauss(0.0, sigma) for _ in range(5)]
        sbar = sum(s) / 5.0
        sc2 = sum((x - sbar) ** 2 for x in s) / 4.0
        dbar = theta + a + sbar
        se = math.sqrt(sc2 / 5.0 + se_items2)
        lo = dbar - tq * se
        hi = dbar + tq * se
        if decide(reading, par, lo, hi, dbar, theta + a + min(s), theta + a + max(s)):
            cnt += 1
    return cnt / reps


def cfg_seed(*parts) -> int:
    import hashlib
    h = hashlib.sha256(("|".join(str(p) for p in (SEED,) + parts)).encode()).digest()
    return int.from_bytes(h[:8], "big")


def solve(job):
    name, reading, par, theta, d, tau, m, sigma = job
    cache: dict[int, float] = {}

    def pw(i: int) -> float:
        if i not in cache:
            G = GRID[i]
            cache[i] = power(reading, par, theta, tau, m, d, G, sigma, REPS, cfg_seed(name, tau, m, sigma, G))
        return cache[i]

    cap = power(reading, par, theta, tau, m, d, None, sigma, REPS, cfg_seed(name, tau, m, sigma, "inf"))
    res = {}
    for tg in TARGETS:
        if cap < tg or pw(len(GRID) - 1) < tg:
            res[str(tg)] = None
            continue
        lo, hi = -1, len(GRID) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if pw(mid) >= tg:
                hi = mid
            else:
                lo = mid
        res[str(tg)] = GRID[hi]
    return {"name": name, "reading": reading, "par": par, "theta": theta, "d": d, "tau": tau, "m": m,
            "sigma": sigma, "cap_G_inf": cap, "need": res,
            "power_at": {str(GRID[i]): p for i, p in sorted(cache.items())}}


READINGS = [
    # name, reading, parameter, true value, discordance d
    ("acquired gain 0.10 (gamma 0.05)", "acquired", 0.05, 0.10, 0.30),
    ("acquired gain 0.15 (gamma 0.05)", "acquired", 0.05, 0.15, 0.30),
    ("acquired gain 0.25 (gamma 0.05)", "acquired", 0.05, 0.25, 0.30),
    ("holds margin 0.03, true change 0, d 0.10", "holds", 0.03, 0.0, 0.10),
    ("holds margin 0.03, true change 0, d 0.03", "holds", 0.03, 0.0, 0.03),
    ("holds margin 0.05 (ADR-0034 rho), true change 0, d 0.10", "holds", 0.05, 0.0, 0.10),
    ("fails margin 0.03, true drop 0.05", "fails", 0.03, -0.05, 0.10),
    ("fails margin 0.03, true drop 0.10", "fails", 0.03, -0.10, 0.10),
    ("fails margin 0.03, true drop 0.15", "fails", 0.03, -0.15, 0.10),
    ("fails margin 0.03, true drop 0.25", "fails", 0.03, -0.25, 0.10),
    ("ahead lead 0.03 (mu 0.03)", "ahead", 0.03, 0.03, 0.20),
    ("ahead lead 0.05", "ahead", 0.03, 0.05, 0.20),
    ("ahead lead 0.10", "ahead", 0.03, 0.10, 0.20),
    ("ahead lead 0.15", "ahead", 0.03, 0.15, 0.20),
    ("ahead lead 0.25", "ahead", 0.03, 0.25, 0.20),
    ("level +/-0.05, true difference 0", "level", 0.05, 0.0, 0.20),
]


def main() -> None:
    out = sys.stdout.write
    out("ADR-0037 draft 1 -- sizing_sim.py -- simulation on synthetic data, nothing measured\n")
    out(f"reps per point {REPS}; Monte Carlo SE at 0.80 is {math.sqrt(0.8 * 0.2 / REPS):.4f}, at 0.956 {math.sqrt(0.956 * 0.044 / REPS):.4f}\n\n")

    out("== 0. Checks against the audited figures of ADR-0034 (STATISTICAL_JUSTIFICATION.md) ==\n")
    chk = [
        ("AHEAD, item unit (tau 0, n 1500), lead 0.04: audit 0.758", "ahead", 0.03, 0.04, 0.0, 1500.0, 0.20, None, 0.015),
        ("AHEAD, item unit, lead 0.05: audit 0.9255", "ahead", 0.03, 0.05, 0.0, 1500.0, 0.20, None, 0.015),
        ("AHEAD, item unit, lead 0: audit 0.0118", "ahead", 0.03, 0.0, 0.0, 1500.0, 0.20, None, 0.015),
        ("AHEAD, G 13, tau 0.05, lead 0.057, n 1500: audit 0.793", "ahead", 0.03, 0.057, 0.05, 1500.0 / 13, 0.20, 13, 0.015),
        ("AHEAD, G 8, tau 0.05, lead 0.066: audit 0.797", "ahead", 0.03, 0.066, 0.05, 1500.0 / 8, 0.20, 8, 0.015),
        ("AHEAD, G 4, tau 0.05, lead 0.091: audit 0.788", "ahead", 0.03, 0.091, 0.05, 1500.0 / 4, 0.20, 4, 0.015),
        ("HOLDS 0.03, item unit, d 0.03, true 0: audit 0.860", "holds", 0.03, 0.0, 0.0, 1500.0, 0.03, None, 0.015),
        ("HOLDS 0.03, item unit, d 0.10, true 0: audit 0.737", "holds", 0.03, 0.0, 0.0, 1500.0, 0.10, None, 0.015),
    ]
    for label, reading, par, theta, tau, m, d, G, sigma in chk:
        if G is None and tau == 0.0:
            # item unit: one "cluster term" of variance d/n and no between-cluster term; emulate with a huge-G chi2
            p = power_item_unit(reading, par, theta, d, m, sigma)
        else:
            p = power(reading, par, theta, tau, m, d, G, sigma, 100000, cfg_seed("check", label))
        out(f"{label}: mine {p:.4f}\n")

    jobs = []
    for name, reading, par, theta, d in READINGS:
        for tau in TAUS:
            for m in MS:
                jobs.append((name, reading, par, theta, d, tau, float(m), 0.015))
    # sensitivity of the retention reading to the seed spread
    for sigma in (0.0, 0.0212, 0.03):
        for tau in TAUS:
            jobs.append(("holds margin 0.03, true change 0, d 0.10", "holds", 0.03, 0.0, 0.10, tau, 300.0, sigma))
            jobs.append(("ahead lead 0.05", "ahead", 0.03, 0.05, 0.20, tau, 300.0, sigma))
    with Pool(8) as pool:
        results = pool.map(solve, jobs, chunksize=1)
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "sizing_sim.json"), "w") as f:
        json.dump({"reps": REPS, "seed": SEED, "grid": GRID, "results": results}, f, indent=1, sort_keys=True)

    def cell(r, tg):
        g = r["need"][str(tg)]
        return "none" if g is None else str(g)

    out("\n== 1. Clusters needed under the five-seed rule, sigma = 0.015 ==\n")
    out("Each cell: items per cluster m = 100 / 300 / 1000.  'none' = the power target is not reached at any G\n")
    out("(either the limit G -> infinity is under the target, or G = 10,000 is).  cap = power as G -> infinity.\n")
    out("G is searched on a grid (steps of 1 to 30, 2 to 60, 5 to 100, 10 to 200, 25 to 500, 50 to 1000).\n\n")
    idx = {(r["name"], r["tau"], r["m"], r["sigma"]): r for r in results}
    for name, reading, par, theta, d in READINGS:
        out(f"-- {name}  [d = {d}] --\n")
        for tau in TAUS:
            rs = [idx[(name, tau, float(m), 0.015)] for m in MS]
            caps = "/".join(f"{r['cap_G_inf']:.3f}" for r in rs)
            out(f"  tau {tau:.2f}: power 0.80: {'/'.join(cell(r, 0.80) for r in rs):<18} power 0.956: {'/'.join(cell(r, 0.956) for r in rs):<18} cap {caps}\n")
        out("\n")

    out("== 2. Sensitivity to the seed spread (m = 300) ==\n")
    for nm in ("holds margin 0.03, true change 0, d 0.10", "ahead lead 0.05"):
        out(f"-- {nm} --\n")
        for sigma in (0.0, 0.015, 0.0212, 0.03):
            row = f"  sigma {sigma:<6}: "
            for tau in TAUS:
                r = idx[(nm, tau, 300.0, sigma)]
                row += f"tau {tau:.2f}: 0.80 -> {cell(r, 0.80):<6} 0.956 -> {cell(r, 0.956):<6} cap {r['cap_G_inf']:.3f} | "
            out(row + "\n")

    out("\n== 3. Power at fixed G for the retention reading (holds, margin 0.03, true change 0, d 0.10, m 300, sigma 0.015) ==\n")
    for tau in TAUS:
        row = f"  tau {tau:.2f}: "
        for G in (8, 13, 20, 30, 40, 60, 100, 200):
            p = power("holds", 0.03, 0.0, tau, 300.0, 0.10, G, 0.015, REPS, cfg_seed("fixedG", tau, G))
            row += f"G={G}: {p:.3f}  "
        out(row + "\n")
    out("\n== 4. Power at fixed G for AHEAD (lead 0.05 and 0.10, d 0.20, m 300, sigma 0.015) ==\n")
    for lead in (0.05, 0.10):
        for tau in TAUS:
            row = f"  lead {lead:.2f} tau {tau:.2f}: "
            for G in (8, 13, 20, 30, 40, 60, 100):
                p = power("ahead", 0.03, lead, tau, 300.0, 0.20, G, 0.015, REPS, cfg_seed("fixedG-ahead", lead, tau, G))
                row += f"G={G}: {p:.3f}  "
            out(row + "\n")


def power_item_unit(reading: str, par: float, theta: float, d: float, n: float, sigma: float,
                    reps: int = 200000) -> float:
    """The item-unit rule of ADR-0034 section 9.5's stated simulation: SE = sqrt(s_c^2/5 + d/n), t on 4 df."""
    rng = random.Random(cfg_seed("item-unit", reading, par, theta, d, n, sigma))
    tq = t_ppf(0.95, 4)
    cnt = 0
    for _ in range(reps):
        e = rng.gauss(0.0, math.sqrt(d / n))
        s = [rng.gauss(0.0, sigma) for _ in range(5)]
        sbar = sum(s) / 5.0
        sc2 = sum((x - sbar) ** 2 for x in s) / 4.0
        dbar = theta + e + sbar
        se = math.sqrt(sc2 / 5.0 + d / n)
        if decide(reading, par, dbar - tq * se, dbar + tq * se, dbar, theta + e + min(s), theta + e + max(s)):
            cnt += 1
    return cnt / reps


if __name__ == "__main__":
    main()
