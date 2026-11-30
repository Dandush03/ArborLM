"""Independent recomputation (auditor's own code) of the planned power and false-positive
rate of every reading ADR-0034 draft 11 classes CONFIRMATORY (item-unit parts).
Standard library only. Model (as stated in draft 11 section 9.5, the shared-item model):
D_r = Delta + e + s_r, r = 1..5; e ~ N(0, d/n) shared by the 5 cells; s_r ~ N(0, sigma^2).
SE = sqrt(s_c^2/5 + d/n); one-sided 95 % bounds Dbar -/+ t(0.95,4)*SE.
Rules (draft 11 sections 9.1, 9.3, 9.4), first match for the relation:
 AHEAD: LB>0, Dbar>=mu, all D_r>0 ; BEHIND: UB<0, Dbar<=-mu, all D_r<0 ; LEVEL: LB>-eps and UB<eps.
 HOLDS(m): LB>-m and all D_r>-m ; FAILS(m): UB<-m and all D_r<0.
 ACQUIRED(g): LB>g and all D_r>g/2.
One-cell rule (arm R, no seed): bound with SE=sqrt(d/n) and normal 1.645.
"""
import math, random, sys

def t_pdf(x, k):
    return math.exp(math.lgamma((k+1)/2) - math.lgamma(k/2)) / math.sqrt(k*math.pi) * (1 + x*x/k) ** (-(k+1)/2)

def t_cdf(x, k, steps=20000):
    # Simpson from 0 to x, plus 0.5
    if x == 0: return 0.5
    a, b = 0.0, abs(x); h = (b - a) / steps; s = t_pdf(a, k) + t_pdf(b, k)
    for i in range(1, steps):
        s += (4 if i % 2 else 2) * t_pdf(a + i*h, k)
    v = s * h / 3
    return 0.5 + v if x > 0 else 0.5 - v

def t_quant(p, k):
    lo, hi = 0.0, 20.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if t_cdf(mid, k, 4000) < p: lo = mid
        else: hi = mid
    return (lo + hi) / 2

T4 = t_quant(0.95, 4)
MU, EPS, N = 0.03, 0.05, 1500

def sim(delta, d, sigma, rule, draws, seed, m=None, g=None):
    rng = random.Random(seed)
    se_items2 = d / N; sdi = math.sqrt(se_items2)
    hits = 0
    for _ in range(draws):
        e = rng.gauss(0.0, sdi)
        D = [delta + e + rng.gauss(0.0, sigma) for _ in range(5)]
        mean = sum(D) / 5
        sc2 = sum((x - mean) ** 2 for x in D) / 4
        se = math.sqrt(sc2 / 5 + se_items2)
        lb, ub = mean - T4 * se, mean + T4 * se
        if rule == 'AHEAD':
            ok = lb > 0 and mean >= MU and min(D) > 0
        elif rule == 'LEVEL':  # first match: not AHEAD, not BEHIND
            ah = lb > 0 and mean >= MU and min(D) > 0
            be = ub < 0 and mean <= -MU and max(D) < 0
            ok = (not ah) and (not be) and lb > -EPS and ub < EPS
        elif rule == 'BEHIND':
            ok = ub < 0 and mean <= -MU and max(D) < 0
        elif rule == 'HOLDS':
            ok = lb > -m and min(D) > -m
        elif rule == 'FAILS':
            ok = ub < -m and max(D) < 0
        elif rule == 'ACQUIRED':
            ok = lb > g and min(D) > g / 2
        hits += ok
    return hits / draws

def onecell(delta, d, rule, draws, seed, m=None, g=None):
    rng = random.Random(seed); se = math.sqrt(d / N); hits = 0
    for _ in range(draws):
        D = delta + rng.gauss(0.0, se)
        if rule == 'HOLDS': ok = D - 1.645 * se > -m
        elif rule == 'FAILS': ok = D + 1.645 * se < -m
        elif rule == 'ACQUIRED': ok = D - 1.645 * se > g
        hits += ok
    return hits / draws

def main():
    draws = int(sys.argv[1]) if len(sys.argv) > 1 else 200000
    print(f"t(0.95,4) own integration = {T4:.5f}; draws per cell = {draws}; seed base 20261130")
    s = 20261130
    sig_list = [0.015, 0.015 * math.sqrt(2), 0.03]
    print("\n[1] F-para, hybrid against an alternative, d = 0.20 (sigma = seed spread of the PAIRED DIFFERENCE)")
    for sg in sig_list:
        row = []
        for L in [0.0, 0.03, 0.04, 0.05, 0.06]:
            row.append(f"AHEAD@{L:.2f}={sim(L,0.20,sg,'AHEAD',draws,s):.4f}"); s += 1
        row.append(f"LEVEL@0={sim(0.0,0.20,sg,'LEVEL',draws,s):.4f}"); s += 1
        row.append(f"falseLEVEL@+0.05={sim(0.05,0.20,sg,'LEVEL',draws,s):.4f}"); s += 1
        row.append(f"falseLEVEL@-0.05={sim(-0.05,0.20,sg,'LEVEL',draws,s):.4f}"); s += 1
        print(f" sigma={sg:.4f}: " + "; ".join(row))
    print("\n[2] ACQUIRED on facts (gamma_F = 0.20; every cell > 0.10), seeded arm against untouched reference")
    for sg in [0.015, 0.03]:
        for d in [0.30, 0.50]:
            row = []
            for G in [0.20, 0.22, 0.24, 0.25, 0.27, 0.30]:
                row.append(f"{G:.2f}:{sim(G,d,sg,'ACQUIRED',draws//2,s,g=0.20):.4f}"); s += 1
            print(f" sigma={sg}, d={d}: " + "; ".join(row) + "   (0.20 = false-positive rate at the boundary)")
    row = []
    for G in [0.20, 0.22, 0.25]:
        row.append(f"{G:.2f}:{onecell(G,0.30,'ACQUIRED',draws//2,s,g=0.20):.4f}"); s += 1
    print(" arm R one cell, d=0.30, normal 1.645: " + "; ".join(row))
    print("\n[3] RET-SEQ on facts taught first, margin rho = 0.05")
    for sg in [0.015, 0.03]:
        for d in [0.03, 0.10, 0.15, 0.20, 0.30]:
            p0 = sim(0.0, d, sg, 'HOLDS', draws, s, m=0.05); s += 1
            fb = sim(-0.05, d, sg, 'HOLDS', draws, s, m=0.05); s += 1
            ff = sim(-0.05, d, sg, 'FAILS', draws, s, m=0.05); s += 1
            print(f" sigma={sg}, d={d:.2f}: HOLDS at true 0 = {p0:.4f}; false HOLDS at true -0.05 = {fb:.4f}; false FAILS at true -0.05 = {ff:.4f}")
    print("\n[4] RET-BASE on L1, K1, K2, margin delta_e = 0.03 (item unit)")
    for sg in [0.015, 0.03]:
        for d in [0.01, 0.03, 0.10, 0.15]:
            p0 = sim(0.0, d, sg, 'HOLDS', draws, s, m=0.03); s += 1
            fb = sim(-0.03, d, sg, 'HOLDS', draws, s, m=0.03); s += 1
            ff = sim(-0.03, d, sg, 'FAILS', draws, s, m=0.03); s += 1
            pf = sim(-0.06, d, sg, 'FAILS', draws, s, m=0.03); s += 1
            print(f" sigma={sg}, d={d:.2f}: HOLDS at 0 = {p0:.4f}; false HOLDS at -0.03 = {fb:.4f}; false FAILS at -0.03 = {ff:.4f}; FAILS power at -0.06 = {pf:.4f}")
    for d in [0.01, 0.03]:
        print(f" arm R one cell, d={d}: HOLDS at 0 = {onecell(0.0,d,'HOLDS',draws,s,m=0.03):.4f}; false HOLDS at -0.03 = {onecell(-0.03,d,'HOLDS',draws,s+1,m=0.03):.4f}"); s += 2
    print("\n[5] every-cell cap on HOLDS at delta_e=0.03 as d -> 0: P(all 5 s_r > -0.03)")
    for sg in [0.015, 0.03]:
        z = 0.03 / sg; p = 0.5 * (1 + math.erf(z / math.sqrt(2)))
        print(f" sigma={sg}: per-cell {p:.4f}; five cells {p**5:.4f}")
main()
