"""ADR-0037 draft 2 (review finding R4, R9): what the P11 run would cost on this set.

The drafter's own arithmetic from ADR-0034 draft 12 (not approved), section 13.1, Tier 4
(one order, procedure first, arms H, A, D1, R, H-oracle, D2 untrained), central ASSUMED rates
of its section 13.0.  Nothing is measured: no model of set B has been run.  Standard library.

The procedure parts of ADR-0034 (P-in, 1,500 items, scored after step 1 and after step 2) are
replaced by this set's teaching part, nP = G_teach x m items, and a held-out part of
nH = G_held x m items scored once per cell is added.

Two treatments of the held-out part:
  A  as the reviewer costed it: the held-out part is in every cell and single pass, not in the
     hybrid's float32 pass;
  B  as ADR-0034 draft 10 costed its own held-out part (section 13.1: "draft 10 added 500 for
     P-out"; the saving list of draft 11): also in the hybrid's float32 pass.  B is dearer and is
     the one this draft plans with.
Checks before use: nP 1,500, nH 0 gives 52.05 h at U 1,000 and 47.4 at U 500 (section 13.1 table);
treatment B with nH 500 gives draft 10's 56.5 h; the composition block adds 1.875 h (53.92).

Usage: python d2_run_cost.py > d2_run_cost.out.txt
"""
from math import erf, sqrt

UF = {"H": 0.4, "A": 0.4, "D1": 0.6}
UP = {"H": 1.5, "A": 1.5, "D1": 2.25}
W, DD, F32, FBIG, FR, FIXED = 1.0, 0.1, 1.75, 3.0, 1.5, 2.0
NPRIV, X = 1500, 600
ADMISSIBLE = 59.4  # (2 x 59.4 / 0.9 + 12) / 24 = 6 days


def hours(K: int, U: int, nP: int, nH: int, treatment: str = "B", composition: bool = False) -> dict:
    train = sum(K * U * (UF[a] + UP[a]) for a in UF) + U * UF["H"]
    cell = 2 * nP + nH + NPRIV + X
    single = nP + nH + NPRIV + X
    fp32_items = nP + (nH if treatment == "B" else 0)
    worked = W * (K * cell * (1 + 1 + F32) + K * fp32_items * F32 + cell * FR
                  + single * (1 + F32) + FBIG * nP)
    direct = DD * (K * 6000 * (1 + 1 + F32) + K * 1500 * F32 + 6000 * FR + 6000 * (1 + F32)
                   + FBIG * 1500 + 1500)
    comp = 0.0
    if composition:
        comp = K * U * UF["H"] + U * UF["H"] + DD * (K * 1500 + 6000) + W * 3000
    tot = (train + worked + direct + comp) / 3600 + FIXED
    return {"train": train / 3600, "worked": worked / 3600, "direct": direct / 3600, "total": tot,
            "bound_days": (2 * tot / 0.9 + 12) / 24, "fits": tot <= ADMISSIBLE}


def phi(x: float) -> float:
    return 0.5 * (1 + erf(x / sqrt(2)))


def main() -> None:
    print("ADR-0037 draft 2 -- d2_run_cost.py -- arithmetic on ASSUMED rates; nothing measured\n")
    print("== 0. Checks against ADR-0034 draft 12 section 13.1 ==")
    a = hours(5, 1000, 1500, 0)
    b = hours(5, 500, 1500, 0)
    c = hours(5, 1000, 1500, 500, "B")
    e = hours(5, 1000, 1500, 0, composition=True)
    print(f"Tier 4, U 1,000: training {a['train']:.2f} worked {a['worked']:.2f} direct {a['direct']:.2f} total {a['total']:.2f}  (ADR-0034: 9.3, 36.3, 4.4, 52.0)")
    print(f"Tier 4, U 500: total {b['total']:.2f}  (ADR-0034: 47.4)")
    print(f"Tier 4, U 1,000, held-out 500 scored, treatment B: {c['total']:.2f}  (draft 10: 56.5)")
    print(f"Tier 4, U 1,000, with the composition block: {e['total']:.2f}  (ADR-0034: 53.9)")
    assert abs(a["total"] - 52.05) < 0.02 and abs(b["total"] - 47.4) < 0.05
    assert abs(c["total"] - 56.5) < 0.06 and abs(e["total"] - 53.92) < 0.02
    print("all four reproduce\n")

    print("== 1. The run on this set: hours (bound in days) [fits 59.4 h = 6 days?] ==")
    print("K seeds | teach+held clusters | items/cluster | U | treatment A | treatment B")
    for K in (5, 10, 20):
        for ga, gb in ((20, 20), (20, 0)):
            for m in (50, 75, 100, 300):
                for U in (1000, 500):
                    ra = hours(K, U, ga * m, gb * m, "A")
                    rb = hours(K, U, ga * m, gb * m, "B")
                    print(f"{K:<3d} {ga:>3d}+{gb:<3d} m {m:<4d} U {U:<5d} A {ra['total']:6.1f} h ({ra['bound_days']:5.2f} d) {'fits' if ra['fits'] else 'NO  '}"
                          f" | B {rb['total']:6.1f} h ({rb['bound_days']:5.2f} d) {'fits' if rb['fits'] else 'NO'}")
    print()
    print("== 2. Largest items per cluster that fits 59.4 h, five seeds, treatment B (A in brackets) ==")
    for ga, gb in ((20, 20), (20, 0), (13, 13), (30, 30), (40, 40)):
        for U in (1000, 500):
            for comp in (False, True):
                best = {}
                for tr in ("B", "A"):
                    mm = 0
                    for m in range(1, 2000):
                        if hours(5, U, ga * m, gb * m, tr, comp)["fits"]:
                            mm = m
                        else:
                            break
                    best[tr] = mm
                print(f"{ga}+{gb} clusters, U {U}, composition block {'yes' if comp else 'no '}: {best['B']} ({best['A']})")
    print()
    print("== 3. Rate sensitivity at 20+20, 50 items per cluster, U 1,000, treatment B: every variable rate x f ==")
    r = hours(5, 1000, 1000, 1000, "B")
    var = r["total"] - FIXED
    for f in (0.5, 0.75, 1.0, 1.1, 1.25, 1.5, 2.5):
        t = FIXED + f * var
        print(f"f {f:<5}: {t:6.1f} h {'fits' if t <= ADMISSIBLE else 'NO'}")
    print(f"admissible up to f = {(ADMISSIBLE - FIXED) / var:.3f}")
    r5 = hours(5, 500, 1000, 1000, "B")
    print(f"at U 500: {r5['total']:.1f} h; admissible up to f = {(ADMISSIBLE - FIXED) / (r5['total'] - FIXED):.3f}")
    print()
    print("== 4. The seed levers on this set (retention at 0.03): hours at the taught counts the reviewer gives ==")
    print("lever | K runs per arm | taught + held-out | m | U | treatment B hours (days)")
    for label, K, ga in (("seed-averaged cells b=2 (sigma 0.015), tau 0.03", 10, 38),
                         ("seed-averaged cells b=2 (sigma 0.015), tau 0.05", 10, 88),
                         ("seed-averaged cells b=4 (sigma 0.0212), tau 0.03", 20, 40),
                         ("seed-averaged cells b=4 (sigma 0.0212), tau 0.05", 20, 90),
                         ("bound alone, 10 seeds (sigma 0.015), tau 0.03", 10, 29),
                         ("bound alone, 10 seeds (sigma 0.015), tau 0.05", 10, 62)):
        for gb in (0, 20):
            for m in (50, 300):
                for U in (1000, 500):
                    r = hours(K, U, ga * m, gb * m, "B")
                    print(f"{label:<50} K {K:<3d} {ga:>3d}+{gb:<3d} m {m:<4d} U {U:<5d} {r['total']:7.1f} h ({r['bound_days']:5.1f} d) {'fits' if r['fits'] else 'NO'}")
    print("seed-averaged cells b=2 at the drafter's own counts for 50 and 100 items per cluster (d2_sizing_items.py), taught part only and with 20 held-out:")
    for m, counts in ((50, (91, 141)), (100, (60, 110)), (300, (39, 87))):
        for ga in counts:
            for gb in (0, 20):
                r = hours(10, 1000, ga * m, gb * m, "B")
                r5 = hours(10, 500, ga * m, gb * m, "B")
                print(f"  K 10 {ga:>3d}+{gb:<3d} m {m:<4d}: U 1,000 {r['total']:7.1f} h ({r['bound_days']:5.1f} d), U 500 {r5['total']:7.1f} h ({r5['bound_days']:5.1f} d)")
    print("retention at margin 0.05 at the translated 0.956, five seeds, the drafter's counts (tau 0.03 / 0.05), taught + 20 held-out and taught + as many held-out:")
    for m, counts in ((50, (25, 40)), (100, (17, 30))):
        for ga in counts:
            for gb in (0, 20, ga):
                r = hours(5, 1000, ga * m, gb * m, "B")
                r5 = hours(5, 500, ga * m, gb * m, "B")
                print(f"  K 5 {ga:>3d}+{gb:<3d} m {m:<4d}: U 1,000 {r['total']:6.1f} h {'fits' if r['fits'] else 'NO  '}, U 500 {r5['total']:6.1f} h {'fits' if r5['fits'] else 'NO'}")
    print("on ADR-0034's own 1,500-item part, no held-out part (the reviewer's column):")
    for K in (5, 6, 7, 10, 15, 20):
        print(f"  K {K:<3d}: U 1,000 {hours(K, 1000, 1500, 0)['total']:6.1f} h, U 500 {hours(K, 500, 1500, 0)['total']:6.1f} h")
    print()
    print("== 5. The every-cell ceiling, exact: P(all K cells above -0.03 | no change, unlimited clusters and items) = Phi(0.03/sigma)^K ==")
    for sigma in (0.015, 0.0212):
        print(f"sigma {sigma}: " + "  ".join(f"K={K}: {phi(0.03 / sigma) ** K:.3f}" for K in (5, 7, 10, 15, 20)))
    print("margin 0.05, sigma 0.015, K 5:", round(phi(0.05 / 0.015) ** 5, 4), "; sigma 0.0212:", round(phi(0.05 / 0.0212) ** 5, 4))
    print("five seed-averaged cells, cell spread sigma/sqrt(b): " + "  ".join(
        f"sigma {s} b={b}: {phi(0.03 / (s / sqrt(b))) ** 5:.3f}" for s in (0.015, 0.0212) for b in (2, 3, 4)))


if __name__ == "__main__":
    main()
