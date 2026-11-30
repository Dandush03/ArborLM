"""Extra checks (standard library): public retention HOLDS at delta=0.03 as d -> 0 (seed spread only),
and the Boole family-wise bound on false AHEAD in Tier 4 using the per-part rates of power_check.py."""
import math, random
SIG, R, T4 = 0.015, 100000, 2.1318
rng = random.Random(7)
for d in (0.0, 0.01, 0.03):
    k = 0
    for _ in range(R):
        e = math.sqrt(d / 1500) * rng.gauss(0, 1)
        cells = [e + SIG * rng.gauss(0, 1) for _ in range(5)]
        db = sum(cells) / 5
        sc2 = sum((x - db) ** 2 for x in cells) / 4
        se = math.sqrt(sc2 / 5 + d / 1500)
        if db - T4 * se > -0.03 and min(cells) > -0.03:
            k += 1
    print(f"public retention HOLDS per-test power at no true change, delta=0.03, d={d}: {k/R:.3f} (needed for the conjunction: 0.956)")
print("every-cell factor alone, P(all five seed draws > -0.03) with sd 0.015:", f"{(0.5*(1+math.erf(2/math.sqrt(2))))**5:.3f}")
# Boole bound, Tier 4: three lines (A, D1, R), two gain parts each (F-para, P-in), no true difference anywhere.
for label, p_in in (("draft's 0.012 per part", 0.012), ("P-in G=8 tau=0.05 (0.028)", 0.0283), ("P-in G=8 tau=0.10 (0.033)", 0.0331), ("P-in G=4 tau=0.10 (0.047)", 0.0473)):
    print(f"Tier 4 family-wise false AHEAD (Boole), {label}: {3*(0.012+p_in):.3f}")
