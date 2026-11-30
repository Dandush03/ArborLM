"""Independent recomputation of ADR-0034 draft 10, section 9.5 (power at M0's registered cluster counts).

Standard library only. No arborlm or studies import. Writes nothing; prints to stdout.
Run: uv run --locked python power_check.py   (from the m0 worktree; any cwd works)

Part 1 reproduces the draft's normal approximation (SE^2 = sigma^2/5 + d/n + tau^2/G; t on min(4, G-1)).
Part 2 simulates the registered estimator itself (the addendum section 6 method carried into
ADR-0034 section 9.1: CR1 standard error of G balanced cluster means, divisor G-1, over sqrt(G);
seed term s_c^2/5; t quantile on min(4, G-1); every-cell conditions; mu for AHEAD).

Assumptions (stated): n items split evenly over G clusters; true per-cluster paired difference
= effect + tau*z_g; per-cluster item noise N(0, d/m), m = n/G, shared by the five cells (same items);
seed noise s_r ~ N(0, sigma_plan^2) added to each cell; arm without seed on the other side.
Public/F-para: item is the unit, SE_items = sqrt(d/n) treated as known (as the draft's simulation does).
"""
import math
import random
from statistics import NormalDist

N = NormalDist()
SIG = 0.015
NSEED = 5
T95 = {1: 6.3138, 2: 2.9200, 3: 2.3534, 4: 2.1318, 5: 2.0150, 6: 1.9432, 7: 1.8946, 8: 1.8595, 9: 1.8331, 10: 1.8125, 11: 1.7959, 12: 1.7823}
Z80 = N.inv_cdf(0.8)   # 0.8416
Z90 = N.inv_cdf(0.9)   # 1.2816
Z96 = N.inv_cdf(0.96)
MU, EPS, GAMMA_P = 0.03, 0.05, 0.05

def tq(G):
    return T95[min(4, G - 1)] if G else T95[4]

def se_approx(d, n, tau, G):
    v = SIG**2 / NSEED + d / n + (tau**2 / G if G else 0.0)
    return math.sqrt(v)

print("== Part 1: the draft's normal approximation, reproduced")
cols = [("public", 0), ("G=13", 13), ("G=8", 8), ("G=4", 4)]
print("half-width t*SE, d=0.20, n=1500:")
for name, G in cols:
    taus = [0.0] if G == 0 else [0.0, 0.02, 0.05, 0.10]
    print(f"  {name}: " + " / ".join(f"{tq(G)*se_approx(0.20,1500,t,G):.3f}" for t in taus))
print("smallest lead for AHEAD, power 0.8, bound alone, (t+z0.8)*SE:")
for name, G in cols:
    taus = [0.0] if G == 0 else [0.0, 0.02, 0.05, 0.10]
    print(f"  {name}: " + " / ".join(f"{(tq(G)+Z80)*se_approx(0.20,1500,t,G):.3f}" for t in taus))
print("largest tau for LEVEL within +-0.05 at power 0.8, zero true difference, d=0.20:")
for name, G in cols[1:]:
    t = tq(G)
    base = SIG**2/NSEED + 0.20/1500
    out = []
    for z, lab in ((Z80, "draft's one-sided z0.8 (gives power 0.60)"), (Z90, "two-sided z0.9 (power 0.80)")):
        se = EPS / (t + z)
        rem = se**2 - base
        out.append(f"{lab}: {math.sqrt(rem*G) if rem > 0 else float('nan'):.4f}")
    print(f"  {name}: " + "; ".join(out))
print("  public, power of LEVEL at zero difference:", f"{2*N.cdf((EPS - tq(0)*se_approx(0.20,1500,0,0))/se_approx(0.20,1500,0,0))-1:.3f}")
print("smallest gain read ACQUIRED (gamma_P=0.05), power 0.8, d=0.30, gamma+(t+z0.8)*SE, tau 0.02/0.05/0.10:")
for name, G in cols[1:]:
    print(f"  {name}: " + " / ".join(f"{GAMMA_P+(tq(G)+Z80)*se_approx(0.30,1500,t,G):.3f}" for t in (0.02, 0.05, 0.10)))
print("retention HOLDS at delta=0.03, no true change, per-test power Phi(delta/SE - t):")
for d in (0.10, 0.03, 0.15):
    row = []
    for name, G in cols:
        taus = [0.0] if G == 0 else [0.0, 0.02, 0.05]
        row.append(f"{name}: " + "/".join(f"{N.cdf(0.03/se_approx(d,1500,t,G)-tq(G)):.3f}" for t in taus))
    print(f"  d={d}: " + "; ".join(row))
print("  per-test power needed for a five-test conjunction at 0.8: independence 0.8^(1/5) =", f"{0.8**0.2:.4f}", "; Boole 1-0.2/5 = 0.96")
print("largest tau for per-test power 0.96 at delta=0.05, d=0.15:")
for name, G in cols[1:]:
    se = 0.05 / (tq(G) + Z96)
    rem = se**2 - (SIG**2/NSEED + 0.15/1500)
    print(f"  {name}: {math.sqrt(rem*G) if rem > 0 else float('nan'):.4f}")
print("  public per-test power at 0.05, d=0.15:", f"{N.cdf(0.05/se_approx(0.15,1500,0,0)-tq(0)):.3f}", " d=0.10:", f"{N.cdf(0.05/se_approx(0.10,1500,0,0)-tq(0)):.3f}")

print("\n== Part 2: simulation of the registered estimator (CR1, t on min(4, G-1), seeds, every-cell)")
R = 40000
rng = random.Random(20261130)

def draws(G):
    """Standardised draws reused across tau and d (common random numbers)."""
    out = []
    for _ in range(R):
        z = [rng.gauss(0, 1) for _ in range(G)] if G else []
        e = [rng.gauss(0, 1) for _ in range(G)] if G else [rng.gauss(0, 1)]
        s = [rng.gauss(0, 1) for _ in range(NSEED)]
        out.append((z, e, s))
    return out

def stats_for(dr, G, tau, d, n=1500):
    """Return (noise mean, SE, min over cells of the noise) for one draw at effect 0."""
    z, e, s = dr
    if G:
        m = n / G
        c = [tau * zg + math.sqrt(d / m) * eg for zg, eg in zip(z, e)]
        cm = sum(c) / G
        sd = math.sqrt(sum((x - cm) ** 2 for x in c) / (G - 1))
        se_items = sd / math.sqrt(G)
    else:
        cm = math.sqrt(d / n) * e[0]
        se_items = math.sqrt(d / n)
    cells = [cm + SIG * sr for sr in s]
    dbar = sum(cells) / NSEED
    sc2 = sum((x - dbar) ** 2 for x in cells) / (NSEED - 1)
    se = math.sqrt(sc2 / NSEED + se_items ** 2)
    return dbar, se, min(cells)

def quantile(xs, q):
    xs = sorted(xs)
    k = q * (len(xs) - 1)
    f = math.floor(k)
    return xs[f] + (xs[min(f + 1, len(xs) - 1)] - xs[f]) * (k - f)

cache = {}
def D(G):
    if G not in cache:
        cache[G] = draws(G)
    return cache[G]

Gs = [("public/F-para", 0), ("G=13", 13), ("G=12", 12), ("G=11", 11), ("G=8", 8), ("G=7", 7), ("G=6", 6), ("G=4", 4)]
print("AHEAD on a gain part, d=0.20: smallest lead with power 0.8 [bound alone | with mu=0.03 and every cell > 0]; false AHEAD at lead 0 (full rule)")
for name, G in Gs:
    taus = [0.0] if G == 0 else [0.0, 0.02, 0.05, 0.10]
    parts = []
    for tau in taus:
        t = tq(G)
        T0, T1, fa = [], [], 0
        for dr in D(G):
            dbar, se, mn = stats_for(dr, G, tau, 0.20)
            a = dbar - t * se
            T0.append(-a)
            thr = max(-a, MU - dbar, -mn)
            T1.append(thr)
            if thr < 0:
                fa += 1
        parts.append(f"tau {tau}: {quantile(T0,0.8):.3f} | {quantile(T1,0.8):.3f}; false {fa/R:.4f}")
    print(f"  {name}: " + "; ".join(parts))

print("ACQUIRED (gamma_P=0.05; bound > gamma and every cell > gamma/2), d=0.30: smallest gain with power 0.8")
for name, G in Gs[1:]:
    parts = []
    for tau in (0.02, 0.05, 0.10):
        t = tq(G)
        T = []
        for dr in D(G):
            dbar, se, mn = stats_for(dr, G, tau, 0.30)
            T.append(max(GAMMA_P - (dbar - t * se), GAMMA_P / 2 - mn))
        parts.append(f"tau {tau}: {quantile(T,0.8):.3f}")
    print(f"  {name}: " + "; ".join(parts))

def level_power(G, tau, d=0.20):
    t = tq(G)
    k = 0
    for dr in D(G):
        dbar, se, _ = stats_for(dr, G, tau, d)
        if abs(dbar) + t * se < EPS:
            k += 1
    return k / R

print("LEVEL WITHIN +-0.05 at zero true difference, d=0.20: power at tau=0, and the largest tau with power >= 0.8 (bisection)")
for name, G in Gs:
    p0 = level_power(G, 0.0)
    if G == 0:
        print(f"  {name}: power {p0:.3f}")
        continue
    if p0 < 0.8:
        print(f"  {name}: power at tau 0 = {p0:.3f}; 0.8 not reached at any tau")
        continue
    lo, hi = 0.0, 0.08
    for _ in range(22):
        mid = (lo + hi) / 2
        if level_power(G, mid) >= 0.8:
            lo = mid
        else:
            hi = mid
    print(f"  {name}: power at tau 0 = {p0:.3f}; largest tau = {lo:.4f}")

print("Retention HOLDS (lower bound > -delta and every cell > -delta), delta=0.03, no true change: per-test power")
for d in (0.10, 0.03, 0.15):
    row = []
    for name, G in Gs:
        taus = [0.0] if G == 0 else [0.0, 0.02, 0.05]
        t = tq(G)
        ps = []
        for tau in taus:
            k = 0
            for dr in D(G):
                dbar, se, mn = stats_for(dr, G, tau, d)
                if dbar - t * se > -0.03 and mn > -0.03:
                    k += 1
            ps.append(f"{k/R:.3f}")
        row.append(f"{name} " + "/".join(ps))
    print(f"  d={d}: " + "; ".join(row))

print("False HOLDS when the true change is exactly -delta (-0.03), d=0.15 (should be <= 0.05):")
row = []
for name, G in Gs:
    for tau in ([0.0] if G == 0 else [0.0, 0.05, 0.10]):
        t = tq(G)
        k = 0
        for dr in D(G):
            dbar, se, mn = stats_for(dr, G, tau, 0.15)
            if dbar - 0.03 - t * se > -0.03 and mn - 0.03 > -0.03:
                k += 1
        row.append(f"{name} tau {tau}: {k/R:.4f}")
print("  " + "; ".join(row))
print("Monte Carlo draws per configuration:", R, "; seed 20261130")
