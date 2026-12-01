"""Auditor's own distribution helpers (standard library only; written independently of studies/p11s1/stats.py)."""
import math

SQ2 = math.sqrt(2.0)


def phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / SQ2))


def z(p: float) -> float:
    lo, hi = -40.0, 40.0
    for _ in range(200):
        m = 0.5 * (lo + hi)
        if phi(m) < p:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


def t_pdf(x: float, df: float) -> float:
    c = math.lgamma((df + 1) / 2) - math.lgamma(df / 2) - 0.5 * math.log(df * math.pi)
    return math.exp(c - (df + 1) / 2 * math.log1p(x * x / df))


def t_cdf(x: float, df: float, n: int = 4000) -> float:
    """Simpson's rule on the density from 0 to |x| after the substitution x = tan(u) for |x| large (finite range)."""
    if x == 0:
        return 0.5
    a = abs(x)
    ua = math.atan(a)
    h = ua / n
    s = 0.0
    for i in range(n + 1):
        u = i * h
        f = t_pdf(math.tan(u), df) / math.cos(u) ** 2
        s += f * (1 if i in (0, n) else (4 if i % 2 else 2))
    area = s * h / 3
    return 0.5 + area if x > 0 else 0.5 - area


def t_q(p: float, df: float) -> float:
    if df == math.inf:
        return z(p)
    lo, hi = 0.0, 400.0
    for _ in range(80):
        m = 0.5 * (lo + hi)
        if t_cdf(m, df) < p:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


if __name__ == "__main__":
    for df in (1, 2, 3, 4, 5, 7, 12):
        print(df, round(t_q(0.95, df), 4))
