"""Part 5, v2: the scenario table of s5_cost.py searched only Tier 4 (the auditor's own omission). Here the rule's full
precedence (configs/p11s1_caps.toml / p11s1_hybrid.toml as read: (1,2000) ... (4,500)), with the composition block tried
first and dropped before anything else (section 4A.3 item 9). Also the facts-first run cost and H14 (b). Standard library."""
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from s5_cost import ADM, CENTRAL, days, project  # noqa: E402

PREC = [(1, 2000), (1, 1000), (2, 2000), (2, 1000), (3, 2000), (3, 1000), (4, 2000), (4, 1000), (4, 500)]


def rates(m=1.0, train=1.0, w=1.0, fp32all=False):
    r = {k: (dict(v) if isinstance(v, dict) else v) for k, v in CENTRAL.items()}
    for a in r["uF"]:
        r["uF"][a] *= m * train
        r["uP"][a] *= m * train
    r["w"] *= m * w
    r["d"] *= m
    if fp32all:
        r["w"] *= 1.75
        r["d"] *= 1.75
        r["f32"] = 1.0
    return r


def choose(r, X=None):
    for t, u in PREC:
        for compo in (True, False):
            p = project(t, u, r, compo=compo, X=X)
            if p["total"] <= ADM:
                return t, u, compo, round(p["total"], 1), round(days(p["total"]), 2)
    return None


print("\n=== full precedence; composition tried first per candidate ===")
for name, kw in [("low x0.5", dict(m=0.5)), ("x0.75", dict(m=0.75)), ("central", {}), ("x1.05", dict(m=1.05)), ("x1.10", dict(m=1.10)), ("x1.153", dict(m=1.153)), ("x1.16", dict(m=1.16)),
                 ("train +45 %", dict(train=1.45)), ("train +57 %", dict(train=1.57)), ("w x1.5", dict(w=1.5)), ("fp32 scoring everywhere", dict(fp32all=True)), ("high x2.5", dict(m=2.5))]:
    r = rates(**kw)
    c = choose(r)
    c600 = choose(r, X=600)
    t4 = project(4, 1000, r, compo=True)["total"]
    print(f"  {name}: chosen {c if c else 'NONE: NOT RUN (PROJECTED COST ABOVE THE BOUND)'} | with H14 (b) {c600 if c600 else 'NONE'} | Tier 4 U=1000 + composition would be {t4:.1f} h ({days(t4):.2f} d)")

print("\n=== facts-first draw (cheaper than costed), central, Tier 4 U=1000 ===")


def project_ff(U=1000):
    # one order, facts first, trained cell (3000 + X, 7500); the rest as Tier 4
    r = CENTRAL
    X = 1100
    tr = 5 * U * sum(r["uF"][a] + r["uP"][a] for a in ("H", "A", "D1")) + U * r["uF"]["H"]
    cw, cd = 3000 + X, 7500
    W = 5 * cw * (2 + r["f32"]) + 5 * 2000 * r["f32"] + cw * r["fR"] + (3000 + X) * (1 + r["f32"]) + r["big"] * 1500
    Dd = 5 * cd * (2 + r["f32"]) + 5 * 1500 * r["f32"] + cd * r["fR"] + 6000 * (1 + r["f32"]) + r["big"] * 1500 + 1500
    return tr / 3600 + r["w"] * W / 3600 + r["d"] * Dd / 3600 + r["g"]


ff = project_ff()
pf = project(4, 1000, CENTRAL)["total"]
print(f"  facts first {ff:.2f} h vs procedure first {pf:.2f} h: cheaper by {pf - ff:.2f} h (draft: about 7.6 h)")
