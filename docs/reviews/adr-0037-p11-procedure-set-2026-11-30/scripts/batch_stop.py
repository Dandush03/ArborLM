"""ADR-0037 draft 1: what a batch-and-stop rule does at a given true yield.
Exact binomial arithmetic; standard library only; nothing measured.
A batch of n procedures registers X ~ Binomial(n, y) clusters (procedures
independent, one cluster each: an idealisation).  The rule stops when X < s.
Usage: python batch_stop.py > batch_stop.out.txt
"""
from math import comb


def cdf(k: int, n: int, p: float) -> float:
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))


YS = (0.05, 0.08, 0.12, 0.20, 0.26, 0.30, 0.40)
print("P(stop after one batch) = P(X < s); columns are the true yield y")
print("n   s   " + "".join(f"y={y:<6.2f}" for y in YS))
for n, s in ((12, 3), (12, 2), (24, 3), (24, 4), (24, 5), (36, 5), (36, 6)):
    print(f"{n:<3d} {s:<3d} " + "".join(f"{cdf(s - 1, n, y):<8.3f}" for y in YS))
print("\nExpected procedures written to register 40 clusters, = 40 / y:")
print("    " + "".join(f"y={y:<6.2f}" for y in YS))
print("    " + "".join(f"{40 / y:<8.0f}" for y in YS))
print("\nCeiling rule: with W_max procedures in all, P(at least 40 register) = P(Binomial(W_max, y) >= 40):")
print("W_max " + "".join(f"y={y:<6.2f}" for y in YS))
for w in (120, 168, 192, 240, 288, 360, 480):
    print(f"{w:<5d} " + "".join(f"{1 - cdf(39, w, y):<8.3f}" for y in YS))
