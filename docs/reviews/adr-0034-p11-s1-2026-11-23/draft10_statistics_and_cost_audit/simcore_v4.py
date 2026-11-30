"""Simulation core for parts 2 and 3 (auditor's own code; locked torch; imports nothing from the study).

Model (summary-level, exact binary counts):
  lineage l of cluster g has true paired difference D_gl = clip(delta0 + tau*u_g + nu_gl, -d_g + eps, d_g - eps),
  u_g standardised (mean 0, sd 1) from a named distribution (or correlated normal), nu_gl ~ N(0, tau_l^2).
  Items: m_gl per lineage by the builder (equal per cluster, then per lineage; largest remainder).
  Item outcomes: n_disc ~ Bin(m, d_g); n_plus ~ Bin(n_disc, (d_g + D)/(2 d_g)); item mean = (2 n_plus - n_disc)/m.
  kappa = 1: the item outcomes are shared by the five cells (the draft's own simulation assumption), and each cell adds
  a seed shift s_r ~ N(0, sigma_seed^2) and a seed-by-cluster term w_gr ~ N(0, sigma_int^2).
  kappa = 0: each cell draws its own item outcomes with D_glr = clip(D_gl + s_r + w_gr).
Procedures:
  P11: five cells; D_r = item mean of cell r; s_c^2 their variance; SE_items = sd of the cell-averaged cluster means / sqrt(G)
       (CR1 as ADR-0033 addendum section 9 item 4 words it); SE = sqrt(s_c^2/5 + SE_items^2); t on min(4, G-1).
  M0:  one cell, no seed; SE = SE_items; t on G - 1 (M0's own small-cluster rule, and P11's arm R against arm 0).
"""
import math

import torch

torch.set_num_threads(1)
DT = torch.float64


def allocate(size: int, k: int) -> list[int]:
    base, rem = divmod(size, k)
    return [base + (1 if i < rem else 0) for i in range(k)]


def builder(n_items: int, lineages_per_cluster: list[int]) -> list[list[int]]:
    q = allocate(n_items, len(lineages_per_cluster))
    return [allocate(q[i], k) for i, k in enumerate(lineages_per_cluster)]


_TQ: dict = {}


def tq95(df: float) -> float:
    key = round(float(df), 6)
    if key not in _TQ:
        # own quantile: bisection on a Simpson-integrated density (same method as aud_stats.py, inlined to keep this file standalone)
        def pdf(x):
            c = math.lgamma((df + 1) / 2) - math.lgamma(df / 2) - 0.5 * math.log(df * math.pi)
            return math.exp(c - (df + 1) / 2 * math.log1p(x * x / df))

        def cdf(x, n=2000):
            ua = math.atan(x)
            h = ua / n
            s = sum(pdf(math.tan(i * h)) / math.cos(i * h) ** 2 * (1 if i in (0, n) else (4 if i % 2 else 2)) for i in range(n + 1))
            return 0.5 + s * h / 3

        lo, hi = 0.0, 400.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if cdf(mid) < 0.95:
                lo = mid
            else:
                hi = mid
        _TQ[key] = 0.5 * (lo + hi)
    return _TQ[key]


def draw_u(dist: str, shape: tuple, gen: torch.Generator, G: int) -> torch.Tensor:
    """Standardised cluster effects (mean 0, sd 1)."""
    if dist == "normal":
        return torch.randn(shape, generator=gen, dtype=DT)
    if dist in ("sexp_pos", "sexp_neg"):
        e = -torch.log(torch.rand(shape, generator=gen, dtype=DT).clamp_min(1e-300)) - 1.0
        return e if dist == "sexp_pos" else -e
    if dist == "t3":
        zz = torch.randn(shape, generator=gen, dtype=DT)
        ch = sum(torch.randn(shape, generator=gen, dtype=DT) ** 2 for _ in range(3))
        return zz / torch.sqrt(ch / 3) / math.sqrt(3.0)
    if dist in ("twopoint_neg", "twopoint_pos"):
        q = 1.0 / G
        hit = torch.rand(shape, generator=gen, dtype=DT) < q
        s = math.sqrt(q * (1 - q))
        val = torch.where(hit, torch.full(shape, -(1 - q) / s, dtype=DT), torch.full(shape, q / s, dtype=DT))
        return val if dist == "twopoint_neg" else -val
    raise ValueError(dist)


def true_mean(delta0, tau, tau_l, dist, G, dvec, m_flat, cl_of_lin, seed=7, n=200000):
    """Superpopulation mean of the clipped lineage effects, item-weighted (the estimand), and the share of draws clipped."""
    gen = torch.Generator().manual_seed(seed)
    u = draw_u(dist, (n, G), gen, G)
    L = len(m_flat)
    nu = torch.randn((n, L), generator=gen, dtype=DT) * tau_l
    D0 = delta0 + tau * u[:, cl_of_lin] + nu
    dl = dvec[cl_of_lin]
    D = torch.maximum(torch.minimum(D0, dl - 1e-9), -dl + 1e-9)
    w = m_flat / m_flat.sum()
    return float((D * w).sum(1).mean()), float((D != D0).double().mean())


_CAL: dict = {}


def calibrate_delta0(target, tau, tau_l, dist, G, dvec, m_flat, cl_of_lin):
    """delta0 such that the estimand equals target (cached). If under 1e-4 of draws are clipped the estimand is target to
    within about 1e-5 and delta0 = target is used."""
    key = (target, tau, tau_l, dist, G, tuple(dvec.tolist()), tuple(m_flat.tolist()))
    if key in _CAL:
        return _CAL[key]
    _, clipped = true_mean(target, tau, tau_l, dist, G, dvec, m_flat, cl_of_lin, n=100000)
    if clipped < 1e-4:
        _CAL[key] = target
        return target
    lo, hi = target - 0.5, target + 0.5
    for _ in range(32):
        mid = 0.5 * (lo + hi)
        if true_mean(mid, tau, tau_l, dist, G, dvec, m_flat, cl_of_lin, n=100000)[0] < target:
            lo = mid
        else:
            hi = mid
    _CAL[key] = 0.5 * (lo + hi)
    return _CAL[key]


def simulate(*, lpc, n_items, dist, tau, tau_l=0.0, d_profile=(0.2,), target=-0.03, sigma_seed=0.015, sigma_int=0.0, kappa=1,
             reps=40000, seed=1, corr=None, margin=0.03, mu=0.03, alternatives=False):
    """Returns a dict of rejection rates for both procedures at the given true (target) mean difference."""
    G = len(lpc)
    gen = torch.Generator().manual_seed(seed)
    alloc = builder(n_items, lpc)
    m_flat = torch.tensor([m for cl in alloc for m in cl], dtype=DT)
    cl_of_lin = torch.tensor([g for g, cl in enumerate(alloc) for _ in cl], dtype=torch.long)
    m_cl = torch.tensor([sum(cl) for cl in alloc], dtype=DT)
    dvec = torch.tensor([d_profile[g % len(d_profile)] for g in range(G)], dtype=DT)
    delta0 = calibrate_delta0(target, tau, tau_l, dist, G, dvec, m_flat, cl_of_lin)
    L = len(m_flat)
    if corr is None:
        u = draw_u(dist, (reps, G), gen, G)
    else:
        Lc = torch.linalg.cholesky(corr)
        u = torch.randn((reps, G), generator=gen, dtype=DT) @ Lc.T
    nu = torch.randn((reps, L), generator=gen, dtype=DT) * tau_l
    dl = dvec[cl_of_lin]
    Dgl = torch.maximum(torch.minimum(delta0 + tau * u[:, cl_of_lin] + nu, dl - 1e-9), -dl + 1e-9)
    s = torch.randn((reps, 5), generator=gen, dtype=DT) * sigma_seed
    w = torch.randn((reps, G, 5), generator=gen, dtype=DT) * sigma_int
    mm = m_flat.expand(reps, L)

    def item_means(Dx):
        p_plus = ((dl + Dx) / (2 * dl)).clamp(0, 1)
        nd = torch.binomial(mm, dl.expand_as(mm), generator=gen)
        npl = torch.binomial(nd, p_plus, generator=gen)
        return (2 * npl - nd) / mm

    # cluster sums matrix (L -> G)
    S = torch.zeros((L, G), dtype=DT)
    S[torch.arange(L), cl_of_lin] = 1.0
    x0 = item_means(Dgl)  # (reps, L): item outcomes with no seed shift
    ycl0 = (x0 * m_flat) @ S / m_cl  # (reps, G)
    if kappa == 1:
        ycell = ycl0.unsqueeze(2) + s.unsqueeze(1) + w  # (reps, G, 5)
    else:
        cells = []
        for r in range(5):
            Dr = torch.maximum(torch.minimum(Dgl + s[:, r:r + 1] + w[:, cl_of_lin, r], dl - 1e-9), -dl + 1e-9)
            x = item_means(Dr)
            cells.append((x * m_flat) @ S / m_cl)
        ycell = torch.stack(cells, 2)
    n = float(m_cl.sum())
    Dr = (ycell * m_cl.view(1, G, 1)).sum(1) / n  # (reps, 5) item means per cell
    Dbar = Dr.mean(1)
    sc2 = Dr.var(1, unbiased=True)
    ybar_g = ycell.mean(2)  # (reps, G)
    se_items = ybar_g.std(1, unbiased=True) / math.sqrt(G)
    se = torch.sqrt(sc2 / 5 + se_items**2)
    df = min(4, G - 1)
    t = tq95(df)
    lower, upper = Dbar - t * se, Dbar + t * se
    allup = (Dr > -margin).all(1)
    out = {"delta0": delta0, "true": target, "G": G, "df_p11": df, "t_p11": t}
    out["p11_bound_lower_above_minus_margin"] = float((lower > -margin).double().mean())
    out["p11_HOLDS"] = float(((lower > -margin) & allup).double().mean())
    out["p11_AHEAD"] = float(((lower > 0) & (Dbar >= mu) & (Dr > 0).all(1)).double().mean())
    out["p11_bound_lower_above_0"] = float((lower > 0).double().mean())
    out["p11_FAILS"] = float(((upper < -margin) & (Dr < 0).all(1)).double().mean())
    out["p11_bound_upper_below_minus_margin"] = float((upper < -margin).double().mean())
    out["p11_lower_noncover"] = float((lower > target).double().mean())
    out["p11_upper_noncover"] = float((upper < target).double().mean())
    # M0 procedure: one cell (cell 0), no seed term in the bound; t on G-1
    y1 = ycl0  # v3: no seed term for the unseeded comparison
    D1 = (y1 * m_cl).sum(1) / n
    se1 = y1.std(1, unbiased=True) / math.sqrt(G)
    t1 = tq95(G - 1)
    lo1, up1 = D1 - t1 * se1, D1 + t1 * se1
    out["m0_lower_above_minus_margin"] = float((lo1 > -margin).double().mean())
    out["m0_lower_above_0"] = float((lo1 > 0).double().mean())
    out["m0_lower_noncover"] = float((lo1 > target).double().mean())
    out["m0_upper_noncover"] = float((up1 < target).double().mean())
    if alternatives:
        # CR2 (Bell-McCaffrey) for an intercept-only item-level regression with clusters: V = sum_g (sum e_g)^2 / (1 - m_g/n) / n^2
        e_sum = (y1 - D1.unsqueeze(1)) * m_cl
        v_cr2 = ((e_sum**2) / (1 - m_cl / n)).sum(1) / n**2
        lo2 = D1 - t1 * torch.sqrt(v_cr2)
        out["alt_cr2_bm_lower_above_target"] = float((lo2 > target).double().mean())
        # CR0 with normal quantile (what a naive analysis would do)
        v_cr0 = (e_sum**2).sum(1) / n**2
        out["alt_cr0_normal_lower_above_target"] = float((D1 - 1.6448536 * torch.sqrt(v_cr0) > target).double().mean())
        # wild cluster restricted bootstrap, Webb six-point weights, studentised (CR1), B = 399
        B = 399
        webb = torch.tensor([-math.sqrt(1.5), -1.0, -math.sqrt(0.5), math.sqrt(0.5), 1.0, math.sqrt(1.5)], dtype=DT)
        tobs = (D1 - target) / se1
        res = y1 - target  # restricted residuals under H0: mean = target
        cnt = torch.zeros(reps, dtype=DT)
        for b0 in range(0, B, 50):
            bb = min(50, B - b0)
            idx = torch.randint(0, 6, (reps, bb, G), generator=gen)
            ystar = target + webb[idx] * res.unsqueeze(1)
            mstar = (ystar * m_cl).sum(2) / n
            sstar = ystar.std(2, unbiased=True) / math.sqrt(G)
            tstar = (mstar - target) / sstar.clamp_min(1e-15)
            cnt += (tstar >= tobs.unsqueeze(1)).double().sum(1)
        pval = (cnt + 1) / (B + 1)
        out["alt_wcr_webb_reject"] = float((pval <= 0.05).double().mean())
        # sign-flip randomisation of the centred cluster means (exact if G <= 10, else 1,999 random flips); statistic: mean
        dev = (y1 - target)
        if G <= 10:
            grid = torch.tensor([[1.0 if (k >> j) & 1 else -1.0 for j in range(G)] for k in range(2**G)], dtype=DT)
        else:
            grid = torch.where(torch.rand((1999, G), generator=gen) < 0.5, -1.0, 1.0).to(DT)
            grid = torch.cat([torch.ones((1, G), dtype=DT), grid])
        stat_obs = (dev * m_cl).sum(1)
        cntr = torch.zeros(reps, dtype=DT)
        for c0 in range(0, grid.shape[0], 256):
            gg = grid[c0:c0 + 256]
            st = (dev.unsqueeze(1) * gg.unsqueeze(0) * m_cl).sum(2)
            cntr += (st >= stat_obs.unsqueeze(1) - 1e-12).double().sum(1)
        out["alt_signflip_reject"] = float((cntr / grid.shape[0] <= 0.05).double().mean())
        out["alt_signflip_min_pvalue"] = 1.0 / grid.shape[0] if G <= 10 else None
    out["reps"] = reps
    return out
