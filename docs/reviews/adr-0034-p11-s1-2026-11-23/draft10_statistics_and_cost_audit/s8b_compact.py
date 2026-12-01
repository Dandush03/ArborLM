"""Compact tables for STATISTICAL_JUSTIFICATION.md from the part 2 and part 3 records (auditor's own code)."""
import glob
import json
import sys

D = sys.argv[1]
rows = [json.loads(x) for f in sorted(glob.glob(D + "/s3_main*.jsonl")) for x in open(f)]
ix = {(r["config"], r["dist"], r["tau"], r["dprof"], r["target"]): r for r in rows}
CONF = ["G3", "G4", "G5", "G6", "G8", "G13", "R1.A(4c/5l)", "R2.A(8c/9l)", "M1.A(8c/15l)", "C1.A(13c/17l)", "R2.B(6c,500)", "M1.B(6c/8l,500)", "C1.B(4c,500)", "G7", "G11", "G12"]
print("T2a | part | normal τ.05 | normal τ.10 | worst over 6 shapes & 3 d-profiles at τ.05 | worst at τ.10 | left-skew (sexp_neg) τ.05/.10 | one cluster carries the deficit τ.05/.10 | M0 single-cell rule: normal τ.05 | M0 worst τ.05 / τ.10 |")
for c in CONF:
    def g(d, t, dp="mid", k="p11_HOLDS", tg=-0.03):
        return ix[(c, d, t, dp, tg)][k]
    w05 = max(((g(d, 0.05, dp), d, dp) for d in ["normal", "sexp_pos", "sexp_neg", "t3", "twopoint_neg", "twopoint_pos"] for dp in ["mid", "low", "mixed"]))
    w10 = max(((g(d, 0.10, dp), d, dp) for d in ["normal", "sexp_pos", "sexp_neg", "t3", "twopoint_neg", "twopoint_pos"] for dp in ["mid", "low", "mixed"]))
    m05 = max(g(d, 0.05, dp, "m0_lower_above_minus_margin") for d in ["normal", "sexp_pos", "sexp_neg", "t3", "twopoint_neg", "twopoint_pos"] for dp in ["mid", "low", "mixed"])
    m10 = max(g(d, 0.10, dp, "m0_lower_above_minus_margin") for d in ["normal", "sexp_pos", "sexp_neg", "t3", "twopoint_neg", "twopoint_pos"] for dp in ["mid", "low", "mixed"])
    print(f"| {c} | {g('normal', 0.05):.3f} | {g('normal', 0.10):.3f} | {w05[0]:.3f} ({w05[1]}, {w05[2]}) | {w10[0]:.3f} ({w10[1]}, {w10[2]}) | {g('sexp_neg', 0.05):.3f} / {g('sexp_neg', 0.10):.3f} | {g('twopoint_neg', 0.05):.3f} / {g('twopoint_neg', 0.10):.3f} | {g('normal', 0.05, k='m0_lower_above_minus_margin'):.3f} | {m05:.3f} / {m10:.3f} |")
print()
print("T2b | part | AHEAD at true 0 (P11 rule) normal τ.05 | worst τ.05 | worst τ.10 | FAILS at true -0.03 normal τ.05 mid | FAILS worst τ.05 | FAILS worst τ.10 |")
for c in CONF:
    def h(k, tg, t, d=None, dp=None):
        if d:
            return ix[(c, d, t, dp, tg)][k]
        return max(((ix[(c, dd, t, pp, tg)][k], dd, pp) for dd in ["normal", "sexp_pos", "sexp_neg", "t3", "twopoint_neg", "twopoint_pos"] for pp in ["mid", "low", "mixed"]))
    a05, a10 = h("p11_AHEAD", 0.0, 0.05), h("p11_AHEAD", 0.0, 0.10)
    f05, f10 = h("p11_FAILS", -0.03, 0.05), h("p11_FAILS", -0.03, 0.10)
    print(f"| {c} | {h('p11_AHEAD', 0.0, 0.05, 'normal', 'mid'):.3f} | {a05[0]:.3f} ({a05[1]}, {a05[2]}) | {a10[0]:.3f} ({a10[1]}, {a10[2]}) | {h('p11_FAILS', -0.03, 0.05, 'normal', 'mid'):.3f} | {f05[0]:.3f} ({f05[1]}, {f05[2]}) | {f10[0]:.3f} ({f10[1]}, {f10[2]}) |")
print()
cr = [json.loads(x) for e in ["R1", "R2", "M1", "C1"] for x in open(f"{D}/s4_corr_{e}.jsonl")]
print("T3 | evaluation | structure | ρ: P11 HOLDS at τ.05 (τ.10) for ρ = 0, 0.1, 0.2, 0.3, 0.5, 0.8 | M0 rule same |")
for e in ["R1", "R2", "M1", "C1"]:
    for s in ["block", "diffusion", "power_rho^dist", "direct_links_only"]:
        cells, cm, ge = [], [], []
        for rho in [0.0, 0.1, 0.2, 0.3, 0.5, 0.8]:
            a = [r for r in cr if r["evaluation"] == e and r["structure"] == s and r["rho_linked"] == rho and r.get("target") == -0.03]
            if not a:
                cells.append("n.p.d.")
                cm.append("n.p.d.")
                continue
            t5 = [r for r in a if r["tau"] == 0.05][0]
            t10 = [r for r in a if r["tau"] == 0.10][0]
            cells.append(f"{t5['p11_HOLDS']:.3f} ({t10['p11_HOLDS']:.3f})")
            cm.append(f"{t5['m0_lower_above_minus_margin']:.3f} ({t10['m0_lower_above_minus_margin']:.3f})")
            ge.append(f"{t5['G_eff']:.1f}")
        print(f"| {e} | {s} | " + " · ".join(cells) + " | " + " · ".join(cm) + " | G_eff " + "/".join(ge) + " |")
print()
print("T3b superiority at 0 under correlation (P11 AHEAD, τ .05 (.10)), block and diffusion")
for e in ["R1", "R2", "M1", "C1"]:
    for s in ["block", "diffusion"]:
        cells = []
        for rho in [0.0, 0.1, 0.3, 0.5, 0.8]:
            a = [r for r in cr if r["evaluation"] == e and r["structure"] == s and r["rho_linked"] == rho and r.get("target") == 0.0]
            t5 = [r for r in a if r["tau"] == 0.05][0]
            t10 = [r for r in a if r["tau"] == 0.10][0]
            cells.append(f"{t5['p11_AHEAD']:.3f} ({t10['p11_AHEAD']:.3f}) / bound {t5['p11_bound_lower_above_0']:.3f}")
        print(f"| {e} | {s} | " + " · ".join(cells) + " |")
