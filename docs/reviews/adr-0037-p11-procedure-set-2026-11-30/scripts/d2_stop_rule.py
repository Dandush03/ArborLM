"""ADR-0037 draft 2 (review finding R5): the batch-and-stop rule, counted in GROUPS, exactly.

Exact dynamic programme (no simulation); standard library; nothing measured.
Model (an idealisation, stated): each written procedure independently becomes one new
registered unrelated GROUP with probability y.  A constant y is favourable to reaching the
target: the supply of unrelated procedures falls as groups accumulate.

Rule: batches of 24; target 40 groups; ceiling 240 written.  Stop after batch 1 if it yields
fewer than 4 groups.  After any batch stop if groups so far + f x (procedures left under the
ceiling) < 40, with f one of:
   fixed 0.40   draft 1's number (the top of an unverified range; no basis in M0's records)
   fixed 0.20   no M0 evaluation reached 0.20 groups per procedure written, even with repairs
   cp90         the one-sided 90 % Clopper-Pearson upper bound of the yield measured so far
   none         no futility test (first-batch stop and ceiling only)
Also printed: P(Binomial(240, y) >= 40), which is what draft 1 printed as the chance of
reaching the target (it ignores the rule's own stops).

Usage: python d2_stop_rule.py > d2_stop_rule.out.txt
"""
from math import comb

N, TARGET, CEIL, FIRST_MIN = 24, 40, 240, 4


def pmf(n: int, p: float) -> list[float]:
    return [comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]


def cdf(k: int, n: int, p: float) -> float:
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))


_cp: dict[tuple[int, int], float] = {}


def cp_upper(x: int, n: int, conf: float = 0.90) -> float:
    if (x, n) in _cp:
        return _cp[(x, n)]
    if x >= n:
        r = 1.0
    else:
        lo, hi = x / n, 1.0
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if cdf(x, n, mid) > 1 - conf:
                lo = mid
            else:
                hi = mid
        r = 0.5 * (lo + hi)
    _cp[(x, n)] = r
    return r


def run(y: float, fut: str) -> dict:
    p = pmf(N, y)
    state = {0: 1.0}
    out = {"target": 0.0, "stop1": 0.0, "futility": 0.0, "ceiling": 0.0, "written": 0.0}
    for b in range(1, CEIL // N + 1):
        written = b * N
        new: dict[int, float] = {}
        for c, pr in state.items():
            for x, px in enumerate(p):
                q = pr * px
                if q == 0.0:
                    continue
                tot = c + x
                if tot >= TARGET:
                    out["target"] += q
                    out["written"] += q * written
                elif b == 1 and x < FIRST_MIN:
                    out["stop1"] += q
                    out["written"] += q * written
                elif written == CEIL:
                    out["ceiling"] += q
                    out["written"] += q * written
                else:
                    left = CEIL - written
                    if fut == "none":
                        stop = False
                    elif fut == "cp90":
                        stop = tot + cp_upper(tot, written) * left < TARGET
                    else:
                        stop = tot + float(fut) * left < TARGET
                    if stop:
                        out["futility"] += q
                        out["written"] += q * written
                    else:
                        new[tot] = new.get(tot, 0.0) + q
        state = new
    return out


def main() -> None:
    ys = (0.03, 0.05, 0.08, 0.12, 0.15, 0.20, 0.25, 0.30, 0.40)
    print("ADR-0037 draft 2 -- d2_stop_rule.py -- exact arithmetic under a stated idealisation; nothing measured\n")
    print("P(first batch of 24 yields fewer than 4 groups):")
    print("  " + "  ".join(f"y={y}: {cdf(3, 24, y):.3f}" for y in ys))
    print("\nDraft 1's printed figure, P(Binomial(240, y) >= 40), which ignores the rule's own stops:")
    print("  " + "  ".join(f"y={y}: {1 - cdf(39, 240, y):.3f}" for y in ys))
    for fut in ("0.40", "0.20", "cp90", "none"):
        print(f"\n== futility factor: {fut} ==")
        print("yield | P(40 groups reached) | P(stop after batch 1) | P(futility stop) | P(ceiling, short) | expected procedures written")
        for y in ys:
            r = run(y, fut)
            s = r["target"] + r["stop1"] + r["futility"] + r["ceiling"]
            assert abs(s - 1) < 1e-9
            print(f"{y:<5} | {r['target']:.3f} | {r['stop1']:.3f} | {r['futility']:.3f} | {r['ceiling']:.3f} | {r['written']:.0f}")
    print("\nProcedures to write for 40 groups in expectation, 40 / y:")
    print("  " + "  ".join(f"y={y}: {40 / y:.0f}" for y in ys))
    print("\nSupply test, section 0: the survivors needed for 40 registered groups if a share q of accepted")
    print("descriptions later passes every gate (q is unknown; 67/82 = 0.817 is M0's fresh-run pass, an upper bound):")
    from math import ceil
    print("  " + "  ".join(f"q={q}: {ceil(40 / q - 1e-9)}" for q in (1.0, 0.817, 0.65, 0.5, 0.4)))


if __name__ == "__main__":
    main()
