"""Summarise part 2 (s3_main*.jsonl, s3_alt.jsonl, s3_sens.jsonl) into tables (auditor's own code; standard library)."""
import glob
import json
import math
import sys

D = sys.argv[1]
rows = [json.loads(x) for f in sorted(glob.glob(D + "/s3_main*.jsonl")) for x in open(f)]
print(f"cells: {len(rows)}; replicates per cell: {sorted(set(r['reps'] for r in rows))}")


def mcse(p, n):
    return math.sqrt(max(p * (1 - p), 1e-12) / n)


def flag(p, n):
    s = mcse(0.05, n)
    return "**" if p - 0.05 > 2 * s else ("*" if p - 0.05 > s else "")


CONF = ["G3", "G4", "G5", "G6", "G7", "G8", "G11", "G12", "G13", "R1.A(4c/5l)", "R2.A(8c/9l)", "M1.A(8c/15l)", "C1.A(13c/17l)", "R2.B(6c,500)", "M1.B(6c/8l,500)", "C1.B(4c,500)"]
DISTS = ["normal", "sexp_pos", "sexp_neg", "t3", "twopoint_neg", "twopoint_pos"]
idx = {}
for r in rows:
    idx[(r["config"], r["dist"], r["tau"], r["dprof"], r["target"])] = r

for title, tgt, key in [("A. Non-inferiority boundary (true difference = -0.03): rate of HOLDS (registered P11 rule: bound and every-cell)", -0.03, "p11_HOLDS"),
                        ("B. Non-inferiority boundary: M0's single-cell bound (CR1, t on G-1; also P11's arm R against arm 0)", -0.03, "m0_lower_above_minus_margin"),
                        ("C. Superiority at true difference 0: rate of AHEAD (registered P11 rule: bound, D-bar >= 0.03, every cell)", 0.0, "p11_AHEAD"),
                        ("D. Superiority at true difference 0: M0's single-cell lower bound above 0", 0.0, "m0_lower_above_0"),
                        ("E. False FAILS at the boundary (true -0.03): upper bound below -0.03 and every cell below 0 (P11)", -0.03, "p11_FAILS")]:
    print(f"\n### {title}\n")
    print("MCSE at 0.05 with 20,000 replicates: 0.0015. '*' exceeds 0.05 by more than one MCSE, '**' by more than two.\n")
    for dp in ["mid", "low", "mixed"]:
        print(f"\nd-profile {dp} (mid: d = 0.20 in every cluster; low: d = 0.06, floor or ceiling; mixed: clusters alternate 0.04 and 0.30)\n")
        print("| part | " + " | ".join(f"{d} τ={t}" for d in DISTS for t in (0.02, 0.05, 0.10)) + " |")
        print("|---|" + "---|" * (len(DISTS) * 3))
        for c in CONF:
            cells = []
            for d in DISTS:
                for t in (0.02, 0.05, 0.10):
                    r = idx.get((c, d, t, dp, tgt))
                    if r is None:
                        cells.append("–")
                        continue
                    p = r[key]
                    cells.append(f"{p:.3f}{flag(p, r['reps']) if key not in ('p11_FAILS',) else flag(p, r['reps'])}")
            print(f"| {c} | " + " | ".join(cells) + " |")

print("\n### F. Worst cells\n")
for key, tgt in [("p11_HOLDS", -0.03), ("p11_bound_lower_above_minus_margin", -0.03), ("m0_lower_above_minus_margin", -0.03), ("p11_AHEAD", 0.0), ("p11_bound_lower_above_0", 0.0), ("m0_lower_above_0", 0.0), ("p11_FAILS", -0.03)]:
    cand = sorted([r for r in rows if r["target"] == tgt], key=lambda r: -r[key])[:6]
    print(f"- {key} at {tgt}: " + "; ".join(f"{r['config']} {r['dist']} τ={r['tau']} {r['dprof']}: {r[key]:.4f} (MCSE {mcse(r[key], r['reps']):.4f})" for r in cand))

print("\n### G. Counts of flagged cells (rate > 0.05 + 1 MCSE / + 2 MCSE)\n")
for key, tgt in [("p11_HOLDS", -0.03), ("p11_bound_lower_above_minus_margin", -0.03), ("m0_lower_above_minus_margin", -0.03), ("p11_AHEAD", 0.0), ("p11_bound_lower_above_0", 0.0), ("m0_lower_above_0", 0.0), ("p11_FAILS", -0.03)]:
    sel = [r for r in rows if r["target"] == tgt]
    s = mcse(0.05, 20000)
    n1 = sum(1 for r in sel if r[key] - 0.05 > s)
    n2 = sum(1 for r in sel if r[key] - 0.05 > 2 * s)
    byd = {}
    for r in sel:
        if r[key] - 0.05 > 2 * s:
            byd[r["dist"]] = byd.get(r["dist"], 0) + 1
    print(f"- {key} at {tgt}: {n1} of {len(sel)} cells above 0.05 + 1 MCSE; {n2} above + 2 MCSE; by distribution (+2 MCSE): {byd}")

print("\n### H. Coverage of the one-sided 95 % bounds (P11 rule) at the boundary, normal and the worst shapes, mid d\n")
print("| part | dist | τ | P(lower bound above truth) | P(upper bound below truth) | M0: lower above | M0: upper below |")
print("|---|---|---|---|---|---|---|")
for c in CONF:
    for d in ("normal", "sexp_neg", "twopoint_neg", "twopoint_pos"):
        r = idx.get((c, d, 0.05, "mid", -0.03))
        if r:
            print(f"| {c} | {d} | 0.05 | {r['p11_lower_noncover']:.3f} | {r['p11_upper_noncover']:.3f} | {r['m0_lower_noncover']:.3f} | {r['m0_upper_noncover']:.3f} |")

alt = [json.loads(x) for x in open(D + "/s3_alt.jsonl")]
print("\n### I. Alternatives, for information only (G = 3 to 13, one lineage per cluster, τ = 0.05, d = 0.20, true -0.03; rate of a lower bound above the truth)\n")
print("| G | dist | registered P11 (HOLDS) | M0 CR1 t(G-1) | CR2 / Bell-McCaffrey t(G-1) | CR0, normal quantile | wild cluster restricted bootstrap, Webb weights | sign-flip randomisation (smallest attainable p) |")
print("|---|---|---|---|---|---|---|---|")
for r in alt:
    mp = r.get("alt_signflip_min_pvalue")
    print(f"| {r['G']} | {r['dist']} | {r['p11_HOLDS']:.3f} | {r['m0_lower_above_minus_margin']:.3f} | {r['alt_cr2_bm_lower_above_target']:.3f} | {r['alt_cr0_normal_lower_above_target']:.3f} | {r['alt_wcr_webb_reject']:.3f} | {r['alt_signflip_reject']:.3f} ({mp if mp is None else round(mp, 4)}) |")

sens = [json.loads(x) for x in open(D + "/s3_sens.jsonl")]
print("\n### J. Sensitivity (true -0.03, τ = 0.05, d = 0.20): item outcomes not shared across seeds (kappa 0), seed-by-cluster term, seed spread\n")
print("| G | dist | change | P11 HOLDS | P11 bound | M0 |")
print("|---|---|---|---|---|---|")
for r in sens:
    ch = ", ".join(f"{k} = {r[k]}" for k in ("kappa", "sigma_int", "sigma_seed") if k in r)
    print(f"| {r['G']} | {r['dist']} | {ch} | {r['p11_HOLDS']:.3f} | {r['p11_bound_lower_above_minus_margin']:.3f} | {r['m0_lower_above_minus_margin']:.3f} |")
