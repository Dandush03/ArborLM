"""ADR-0037 draft 1, Part I: exact cluster-count arithmetic (standard library only).

Nothing here is a measurement.  No item, model or record of any study is read.

Model (the registered inference of ADR-0033 addendum 1, section 9: clusters as
random effects, one stratum, CR1 standard error, t quantile on G - 1 degrees of
freedom, one-sided alpha 0.05):

  cluster mean of a paired difference  ~  Normal(theta, tau^2 + d / m)
     tau  between-cluster standard deviation of the paired difference
     d    share of items on which the two systems differ (variance of an item's
          paired difference is about d)
     m    items per cluster
  T = (mean - theta0) / (s / sqrt(G)),  s = sample SD of the cluster means
  reject when T > t(0.95, G - 1).

Under this model T is noncentral t with G - 1 degrees of freedom and
noncentrality  Delta * sqrt(G) / sqrt(tau^2 + d / m),  Delta = theta - theta0.
This is the "one cell" rule (M0's rule; in ADR-0034 the rule of every reading
with no training seed).  The five-seed rule of ADR-0034 section 9.1 is simulated
in sizing_sim.py.

Usage:  python sizing_exact.py > sizing_exact.out.txt
"""
from __future__ import annotations

import math
import sys

SQRT2 = math.sqrt(2.0)


def phi(x: float) -> float:
    return 0.5 * math.erfc(-x / SQRT2)


# ---------------------------------------------------------------- incomplete beta / t
def _betacf(a: float, b: float, x: float) -> float:
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, 10000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-15:
            return h
    raise RuntimeError("betacf did not converge")


def betai(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(ln) * _betacf(a, b, x) / a
    return 1.0 - math.exp(ln) * _betacf(b, a, 1.0 - x) / b


def t_cdf(t: float, nu: float) -> float:
    p = 0.5 * betai(nu / 2.0, 0.5, nu / (nu + t * t))
    return 1.0 - p if t > 0 else p


_TQ: dict[tuple[float, int], float] = {}


def t_ppf(p: float, nu: int) -> float:
    key = (p, nu)
    if key not in _TQ:
        lo, hi = 0.0, 1e4
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if t_cdf(mid, nu) < p:
                lo = mid
            else:
                hi = mid
        _TQ[key] = 0.5 * (lo + hi)
    return _TQ[key]


# ---------------------------------------------------------------- chi-square
def _gser(a: float, x: float) -> float:
    s = 1.0 / a
    term = s
    ap = a
    for _ in range(100000):
        ap += 1.0
        term *= x / ap
        s += term
        if abs(term) < abs(s) * 1e-16:
            break
    return s * math.exp(-x + a * math.log(x) - math.lgamma(a))


def _gcf(a: float, x: float) -> float:
    tiny = 1e-300
    b = x + 1.0 - a
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 100000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-16:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


def chi2_cdf(x: float, nu: float) -> float:
    if x <= 0:
        return 0.0
    a = nu / 2.0
    xx = x / 2.0
    if xx < a + 1.0:
        return _gser(a, xx)
    return 1.0 - _gcf(a, xx)


def chi2_ppf(p: float, nu: float) -> float:
    lo, hi = 0.0, nu + 20.0 * math.sqrt(2.0 * nu) + 50.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if chi2_cdf(mid, nu) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------- noncentral t
def nct_sf(c: float, nu: int, ncp: float, n: int = 2000) -> float:
    """P(T > c), T = (Z + ncp) / sqrt(X / nu), X ~ chi-square(nu).  Simpson's rule
    over y = sqrt(X) (the chi distribution, finite at 0 for every nu >= 1)."""
    lo = max(0.0, math.sqrt(nu) - 10.0)
    hi = math.sqrt(nu) + 10.0
    h = (hi - lo) / n
    lognorm = math.log(2.0) - (nu / 2.0) * math.log(2.0) - math.lgamma(nu / 2.0)
    rt = math.sqrt(nu)
    total = 0.0
    for i in range(n + 1):
        y = lo + i * h
        if y <= 0.0:
            dens = math.exp(lognorm) if nu == 1 else 0.0
        else:
            dens = math.exp(lognorm + (nu - 1.0) * math.log(y) - 0.5 * y * y)
        w = 1.0 if i in (0, n) else (4.0 if i % 2 else 2.0)
        total += w * dens * phi(ncp - c * y / rt)
    return total * h / 3.0


def power_one_cell(G: int, delta: float, tau: float, d: float, m: float) -> float:
    if G < 2:
        return 0.0
    v = tau * tau + d / m
    if v <= 0.0:
        return 1.0 if delta > 0 else 0.05
    return nct_sf(t_ppf(0.95, G - 1), G - 1, delta * math.sqrt(G) / math.sqrt(v))


def need_G(target: float, powf, cap: int = 200000) -> int | None:
    """Smallest G >= 2 with powf(G) >= target (powf increasing in G)."""
    if powf(2) >= target:
        return 2
    lo, hi = 2, 4
    while powf(hi) < target:
        lo, hi = hi, hi * 2
        if hi > cap:
            return None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if powf(mid) >= target:
            hi = mid
        else:
            lo = mid
    return hi


def fmt(g: int | None) -> str:
    return "none" if g is None else str(g)


TAUS = (0.03, 0.05, 0.10)
MS = (100, 300, 1000)
DELTAS = (0.03, 0.05, 0.10, 0.15, 0.20, 0.25)
TARGETS = (0.80, 0.956, 0.96)


def main() -> None:
    out = sys.stdout.write
    out("ADR-0037 draft 1 -- sizing_exact.py -- arithmetic only, nothing measured\n\n")

    out("== 0. Self-checks against figures printed in approved or audited texts ==\n")
    out(f"t(0.95, 4)  = {t_ppf(0.95, 4):.4f}   (audit: 2.1318)\n")
    out(f"t(0.95, 3)  = {t_ppf(0.95, 3):.4f}   (audit: 2.3534)\n")
    out(f"t(0.95, 1)  = {t_ppf(0.95, 1):.3f}    (addendum 1 section 6: 6.314)\n")
    out(f"t(0.95, 12) = {t_ppf(0.95, 12):.4f}\n")
    tgt55 = 1.0 - 0.2 / 55.0
    for G, dl, tau in ((13, 0.03, 0.0189), (5, 0.03, 0.0088), (19, 0.05, 0.0453), (8, 0.02, 0.0040)):
        p = power_one_cell(G, dl, tau, 0.3, 20000.0 / G)
        out(f"addendum table (b) check: G={G} delta={dl} tau={tau}: power {p:.4f} (target {tgt55:.4f}; should sit at the target)\n")
    p = power_one_cell(5, 0.02, 0.0, 0.3, 20000.0 / 5)
    out(f"addendum check: G=5 delta=0.02 tau=0: power {p:.4f} (addendum: 0.9935)\n")
    out(f"chi2 check: P(chi2_12 <= 5.226) = {chi2_cdf(5.226, 12):.4f} (should be 0.05)\n\n")

    out("== 1. Clusters needed, ONE-CELL rule (t on G - 1, CR1), one-sided alpha 0.05 ==\n")
    out("Delta = distance between the true value and the test's threshold.\n")
    out("Entry: smallest G with power >= target.  Each cell: items per cluster m = 100 / 300 / 1000.\n")
    for d in (0.10, 0.20, 0.30):
        out(f"\n-- discordance d = {d:.2f} --\n")
        out("target  tau    " + "".join(f"Delta={dl:<13.2f}" for dl in DELTAS) + "\n")
        for tg in TARGETS:
            for tau in TAUS:
                row = f"{tg:<6.3f}  {tau:<5.2f}  "
                for dl in DELTAS:
                    cells = [fmt(need_G(tg, lambda G, dl=dl, tau=tau, d=d, m=m: power_one_cell(G, dl, tau, d, m))) for m in MS]
                    row += f"{'/'.join(cells):<19}"
                out(row + "\n")

    out("\n== 2. The same with no item noise (m -> infinity): the floor set by tau alone ==\n")
    out("target  tau    " + "".join(f"Delta={dl:<6.2f}" for dl in DELTAS) + "\n")
    for tg in TARGETS:
        for tau in TAUS:
            row = f"{tg:<6.3f}  {tau:<5.2f}  "
            for dl in DELTAS:
                row += f"{fmt(need_G(tg, lambda G, dl=dl, tau=tau: power_one_cell(G, dl, tau, 0.0, 1.0))):<12}"
            out(row + "\n")

    out("\n== 3. M0's own reachability rule (ADR-0033 section 9.4 / addendum 1 section 6 (b)) ==\n")
    out("Per-test target 1 - 0.2/55 = 0.99636; d = 0.3.\n")
    out("(i) Sealed pool fixed at 20,000 and spread over G clusters (m = 20,000 / G). Power at each G:\n")
    for dl in (0.03,):
        for tau in TAUS:
            row = f"margin {dl:.2f} tau {tau:.2f}: "
            best = None
            for G in (5, 13, 19, 25, 30, 40, 50, 60, 80, 100, 150, 200, 250, 300, 400, 500, 800):
                p = power_one_cell(G, dl, tau, 0.3, 20000.0 / G)
                if best is None and p >= tgt55:
                    best = G
                row += f"G={G}:{p:.4f} "
            out(row + "\n")
    out("Smallest G at which the margin is truly reachable inside the fixed 20,000 pool (true tau known):\n")
    out("margin  " + "".join(f"tau={t:<8.3f}" for t in (0.0, 0.01, 0.02) + TAUS) + "\n")
    for dl in (0.02, 0.03, 0.05):
        row = f"{dl:<6.2f}  "
        for tau in (0.0, 0.01, 0.02) + TAUS:
            g = None
            for G in range(2, 3001):
                if power_one_cell(G, dl, tau, 0.3, 20000.0 / G) >= tgt55:
                    g = G
                    break
            row += f"{fmt(g):<12}"
        out(row + "\n")
    out("('none': not reachable at any G from 2 to 3,000 with the pool fixed at 20,000.)\n")

    out("\n(ii) The same with a pool that grows with G (m fixed per cluster):\n")
    out("margin  m      " + "".join(f"tau={t:<8.3f}" for t in TAUS) + "\n")
    for dl in (0.02, 0.03, 0.05):
        for m in MS:
            row = f"{dl:<6.2f}  {m:<5d}  "
            for tau in TAUS:
                row += f"{fmt(need_G(tgt55, lambda G, dl=dl, tau=tau, m=m: power_one_cell(G, dl, tau, 0.3, m))):<12}"
            out(row + "\n")

    out("\n== 4. Choice 18 (b): share of M0 draws in which a part READS reachable (margin 0.03) ==\n")
    out("tau_up^2 = max(0, V (G-1) / chi2(0.05, G-1) - w),  w = d / m0,  d = 0.3; the part reads reachable when\n")
    out("the power at tau_up meets 0.99636 with m_pool items per cluster in the sealed pool.\n")

    def tau_max(G: int, dl: float, m_pool: float) -> float:
        if power_one_cell(G, dl, 0.0, 0.3, m_pool) < tgt55:
            return -1.0
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if power_one_cell(G, dl, mid, 0.3, m_pool) >= tgt55:
                lo = mid
            else:
                hi = mid
        return lo

    def reads(G: int, dl: float, tau: float, m0: float, m_pool: float) -> float:
        tm = tau_max(G, dl, m_pool)
        if tm < 0:
            return 0.0
        w = 0.3 / m0
        x = chi2_ppf(0.05, G - 1) * (tm * tm + w) / (tau * tau + w)
        return chi2_cdf(x, G - 1)

    out(f"check, G = 13, M0 draw 1,500, pool 20,000, true tau 0: {reads(13, 0.03, 0.0, 1500.0 / 13, 20000.0 / 13):.3f} (addendum: 0.081);  "
        f"margin 0.05: {reads(13, 0.05, 0.0, 1500.0 / 13, 20000.0 / 13):.3f} (addendum: 0.208)\n")
    out("\nM0 draw of 300 items per cluster and 1,000 pool items per cluster (both grow with G):\n")
    out("G       tau_max(0.03)  " + "".join(f"true tau={t:<6.2f}" for t in (0.0, 0.01, 0.02, 0.03, 0.05)) + "\n")
    for G in (13, 20, 30, 40, 60, 80, 100, 150, 200, 300, 500, 800):
        tm = tau_max(G, 0.03, 1000.0)
        row = f"{G:<7d} {tm:<14.4f} "
        for tau in (0.0, 0.01, 0.02, 0.03, 0.05):
            row += f"{reads(G, 0.03, tau, 300.0, 1000.0):<15.3f}"
        out(row + "\n")

    out("\n== 5. A component common to every cluster of the set (equicorrelation rho), one-cell rule ==\n")
    out("Exact rate of a false rejection at the boundary for normal cluster effects, no item noise:\n")
    out("P(t_{G-1} > t(0.95, G-1) * sqrt((1 - rho) / (1 + (G - 1) rho))).  It RISES with G.\n")
    out("G       " + "".join(f"rho={r:<8.2f}" for r in (0.0, 0.01, 0.02, 0.05, 0.10, 0.30)) + "\n")
    for G in (5, 8, 13, 20, 30, 40, 60, 100, 200):
        row = f"{G:<7d} "
        for rho in (0.0, 0.01, 0.02, 0.05, 0.10, 0.30):
            c = t_ppf(0.95, G - 1) * math.sqrt((1 - rho) / (1 + (G - 1) * rho))
            row += f"{1.0 - t_cdf(c, G - 1):<12.3f}"
        out(row + "\n")

    out("\n== 6. Half-width of the one-sided 95 % bound, one-cell rule: t(0.95, G-1) * sqrt((tau^2 + d/m) / G), d = 0.20, m = 300 ==\n")
    out("G       " + "".join(f"tau={t:<8.2f}" for t in TAUS) + "\n")
    for G in (5, 8, 13, 20, 30, 40, 60, 80, 100, 150, 200, 300):
        row = f"{G:<7d} "
        for tau in TAUS:
            row += f"{t_ppf(0.95, G - 1) * math.sqrt((tau * tau + 0.20 / 300) / G):<12.4f}"
        out(row + "\n")


if __name__ == "__main__":
    main()
