"""Part 1: reproduce every power / detectable-effect figure of ADR-0034 draft 10 (sections 9.5, 6A, box, 10A) by the
draft's stated method (normal approximation, SE^2 = sigma^2/5 + d/n + tau^2/G, t on min(4, G-1)), then give the
sensitivity and the per-evaluation/part tables the brief asks for. Auditor's own code; standard library only."""
import functools
import math
import random
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from aud_stats import phi, t_q, z  # noqa: E402

print = functools.partial(print, flush=True)  # noqa: A001

SIG, R, N = 0.015, 5, 1500
Z80, Z90 = z(0.8), z(0.9)


def df_of(G):
    return 4 if G is None else min(4, G - 1)


def se(d, n=N, tau=0.0, G=None, sig=SIG, r=R):
    v = sig**2 / r + d / n
    if G:
        v += tau**2 / G
    return math.sqrt(v)


_TQC = {}


def tq(G):
    k = df_of(G)
    if k not in _TQC:
        _TQC[k] = t_q(0.95, k)
    return _TQC[k]


print("t quantiles: df4 %.4f df3 %.4f" % (t_q(0.95, 4), t_q(0.95, 3)))
cols = [("item", None), ("G=13", 13), ("G=8", 8), ("G=4", 4)]
taus = [0.0, 0.02, 0.05, 0.10]

print("\n[9.5 row 1] half-width t*SE, d=0.20; draft: item 0.028 | 13: 0.028/0.031/0.041/0.066 | 8: 0.028/0.032/0.047/0.081 | 4: 0.031/0.039/0.067/0.122")
for name, G in cols:
    ts = [0.0] if G is None else taus
    print(name, [round(tq(G) * se(0.2, tau=t, G=G), 4) for t in ts])

print("\n[9.5 row 2] smallest lead read AHEAD with power 0.8, bound alone (t+z80)*SE; draft: 0.040 | 0.040/0.043/0.057/0.092 | 0.040/0.045/0.066/0.112 | 0.043/0.053/0.091/0.165")
print("   and with the D-bar >= mu = 0.03 condition: max(t*SE, mu) + z80*SE")
for name, G in cols:
    ts = [0.0] if G is None else taus
    a = [round((tq(G) + Z80) * se(0.2, tau=t, G=G), 4) for t in ts]
    b = [round(max(tq(G) * se(0.2, tau=t, G=G), 0.03) + Z80 * se(0.2, tau=t, G=G), 4) for t in ts]
    print(name, "bound alone", a, "| with mu", b)


def largest_tau(target_se2, G, d, n=N):
    rest = target_se2 - (SIG**2 / R + d / n)
    return math.sqrt(rest * G) if rest > 0 else float("nan")


print("\n[9.5 row 3] largest tau for LEVEL WITHIN +-0.05 with power 0.8 at no true difference; draft 0.037 | 0.029 | 0.016")
for name, G in cols[1:]:
    t = tq(G)
    one_sided = largest_tau((0.05 / (t + Z80)) ** 2, G, 0.2)
    two_sided = largest_tau((0.05 / (t + Z90)) ** 2, G, 0.2)
    print(name, "draft's apparent method (one bound, z80): %.4f" % one_sided, "| both bounds (2*Phi-1 >= 0.8, z90): %.4f" % two_sided)
# exact LEVEL power at no difference, item-unit part
s = se(0.2)
print("item part LEVEL power at 0 (both bounds):", round(2 * phi((0.05 - tq(None) * s) / s) - 1, 4))

print("\n[9.5 row 4] smallest gain read ACQUIRED (gamma_P = 0.05) power 0.8, d=0.30; draft 13: 0.10/0.11/0.15 | 8: 0.10/0.12/0.17 | 4: 0.11/0.14/0.22")
for name, G in cols[1:]:
    print(name, [round(0.05 + (tq(G) + Z80) * se(0.3, tau=t, G=G), 4) for t in (0.02, 0.05, 0.10)])

print("\n[9.5 row 5] retention HOLDS at delta=0.03, true change 0, public part (item unit): draft 0.76 (d=0.10), 0.94 (d=0.03); per-test target 1-0.2/5 = 0.96")
for d in (0.03, 0.05, 0.10, 0.15, 0.20):
    s = se(d)
    print("  d=%.2f power %.4f" % (d, phi((0.03 - tq(None) * s) / s)))
print("  private part, d=0.15, tau=0 (draft: conjunction power not reached even at tau=0):", {G: round(phi((0.03 - tq(G) * se(0.15, tau=0, G=G)) / se(0.15, tau=0, G=G)), 4) for G in (13, 8, 4)})
print("  private part, d=0.03, tau=0:", {G: round(phi((0.03 - tq(G) * se(0.03, tau=0, G=G)) / se(0.03, tau=0, G=G)), 4) for G in (13, 8, 4)})
print("  private part, d=0.03, tau=0.02:", {G: round(phi((0.03 - tq(G) * se(0.03, tau=0.02, G=G)) / se(0.03, tau=0.02, G=G)), 4) for G in (13, 8, 4)})

print("\n[9.5 row 6] at margin 0.05 (comparison only), d=0.15: largest tau with per-test 0.96; draft 0.016 | 0.013 | 0.004; public 0.97-0.99")
z96 = z(0.96)
for name, G in cols[1:]:
    print(name, round(largest_tau((0.05 / (tq(G) + z96)) ** 2, G, 0.15), 4))
for d in (0.10, 0.15):
    s = se(d)
    print("  public d=%.2f margin 0.05 power %.4f" % (d, phi((0.05 - tq(None) * s) / s)))

print("\n[9.5 limits] seed spread 0.03 instead of 0.015 (draft: per-test power falls to about 0.80 to 0.85)")
for marg in (0.05, 0.03):
    for d in (0.10, 0.15):
        s = se(d, sig=0.03)
        print("  margin %.2f d=%.2f power %.4f" % (marg, d, phi((marg - tq(None) * s) / s)))

print("\n[9.5 sim] AHEAD with every-cell condition, item-unit part (draft: 0.76 at 0.04, 0.93 at 0.05, 0.011 at 0; independent run 0.759 / 0.925 / 0.011; fully independent item error 0.81)")


def sim_every_cell(lead, shared=True, draws=200000, seed=20261130):
    rng = random.Random(seed)
    tq4 = t_q(0.95, 4)
    sd_item = math.sqrt(0.2 / N)
    hit = 0
    for _ in range(draws):
        e = rng.gauss(0, sd_item)
        cells = [lead + (e if shared else rng.gauss(0, sd_item)) + rng.gauss(0, SIG) for _ in range(5)]
        m = sum(cells) / 5
        sc2 = sum((c - m) ** 2 for c in cells) / 4
        sev = math.sqrt(sc2 / 5 + 0.2 / N)
        if m - tq4 * sev > 0 and m >= 0.03 and min(cells) > 0:
            hit += 1
    p = hit / draws
    return p, math.sqrt(p * (1 - p) / draws)


for lead in (0.0, 0.04, 0.05):
    print("  lead %.2f shared item error: %.4f (MCSE %.4f)" % ((lead,) + sim_every_cell(lead)))
print("  lead 0.04 fully independent item error per cell: %.4f (MCSE %.4f)" % sim_every_cell(0.04, shared=False))

print("\n[9.5 several lines] family-wise false AHEAD, Tier 4: 6 parts x per-part rate; draft 0.07")
p0, _ = sim_every_cell(0.0)
print("  6 x %.4f = %.4f ; 8 x = %.4f" % (p0, 6 * p0, 8 * p0))

print("\n[Part 1 tables] per evaluation and part: smallest true difference read with power 0.8, and power at 0.03/0.05/0.10/0.15 (normal approximation as the draft; AHEAD includes the mu condition; no every-cell condition)")
parts = [("F-para / public (item unit)", None, 1500), ("P-in R1 part A", 4, 1500), ("P-in R2 part A", 8, 1500), ("P-in M1 part A", 8, 1500), ("P-in C1 part A", 13, 1500),
         ("P-out R2 part B", 6, 500), ("P-out M1 part B", 6, 500), ("P-out C1 part B", 4, 500), ("P-out R1 part B", 1, 500),
         ("RET private C1 (11-13 clusters)", 11, 1500), ("RET private R2/M1 (6-8)", 6, 1500), ("RET private R1 (4)", 4, 1500)]


def ahead_power(lead, d, n, tau, G):
    s = se(d, n=n, tau=tau, G=G)
    return phi((lead - max(tq(G) * s, 0.03)) / s)


def acq_power(gain, d, n, tau, G):
    s = se(d, n=n, tau=tau, G=G)
    return phi((gain - 0.05 - tq(G) * s) / s)


def fails_power(drop, d, n, tau, G, margin=0.03):
    s = se(d, n=n, tau=tau, G=G)
    return phi((drop - margin - tq(G) * s) / s)


def holds_power0(d, n, tau, G, margin=0.03):
    s = se(d, n=n, tau=tau, G=G)
    return phi((margin - tq(G) * s) / s)


def mde(fun, *args):
    lo, hi = 0.0, 2.0
    for _ in range(60):
        m = 0.5 * (lo + hi)
        if fun(m, *args) < 0.8:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


for label, G, n in parts:
    if G == 1:
        print(f"  {label}: one cluster, no standard error and no bound: no power figure exists (NOT EVALUABLE (ONE CLUSTER))")
        continue
    ts = [0.0] if G is None else [0.0, 0.02, 0.05, 0.10]
    for tau in ts:
        out = []
        for name, fun, d in (("AHEAD d=.20", ahead_power, 0.2), ("ACQUIRED(gain) d=.30", acq_power, 0.3), ("FAILS(drop) d=.10", fails_power, 0.1)):
            m = mde(fun, d, n, tau, G)
            pw = [fun(x + (0.0 if fun is not acq_power else 0.0), d, n, tau, G) for x in (0.03, 0.05, 0.10, 0.15)]
            out.append(f"{name}: mde {m:.3f}; pw " + "/".join(f"{p:.2f}" for p in pw))
        h = "/".join(f"{holds_power0(d, n, tau, G):.2f}" for d in (0.03, 0.10, 0.15))
        print(f"  {label} tau={tau:.2f} | " + " | ".join(out) + f" | HOLDS at true 0 (d=.03/.10/.15): {h}")

print("\n[sensitivity] smallest AHEAD lead (with mu), P-in G=8 and G=13, across sigma_seed and d and tau")
for G in (4, 8, 13):
    for sig in (0.01, 0.015, 0.02, 0.03):
        row = []
        for d in (0.1, 0.2, 0.3):
            for tau in (0.0, 0.05, 0.10):
                s = se(d, tau=tau, G=G, sig=sig)
                row.append(f"d{d:.1f}/tau{tau:.2f}:{max(tq(G) * s, 0.03) + Z80 * s:.3f}")
        print(f"  G={G} sigma={sig:.3f} " + " ".join(row))
print("\n[sensitivity] public retention HOLDS power at true 0, margin 0.03, across sigma_seed and d")
for sig in (0.0, 0.01, 0.015, 0.02, 0.03):
    print("  sigma=%.3f " % sig + " ".join("d%.2f:%.3f" % (d, phi((0.03 - tq(None) * se(d, sig=sig)) / se(d, sig=sig))) for d in (0.01, 0.03, 0.05, 0.10, 0.15, 0.20)))
