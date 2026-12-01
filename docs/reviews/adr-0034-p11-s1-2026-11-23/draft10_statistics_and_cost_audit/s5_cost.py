"""Part 5: recompute ADR-0034 draft 10's cost projection from section 13.1's formulas (auditor's own implementation;
standard library only; imports nothing from studies/p11s1/plan.py)."""
import itertools

H = 3600.0
CENTRAL = dict(uF={"H": 0.4, "A": 0.4, "D1": 0.6, "D2": 1.2}, uP={"H": 1.5, "A": 1.5, "D1": 2.25, "D2": 4.5}, w=1.0, d=0.1, f32=1.75, big=3.0, fR=1.5, g=2.0)


def project(tier, U, r, X=None, compo=False, compo_order="P_first"):
    two = tier in (1, 2)
    d2 = {1: "full", "1b": "full", 2: "reduced", 3: "reduced", 4: "none"}[tier]
    if X is None:
        X = 0 if tier == 3 else 1100
    orders = ["F_first", "P_first"] if two else ["P_first"]
    arms = ["H", "A", "D1"]
    tr = sum(5 * U * (r["uF"][a] + r["uP"][a]) for _ in orders for a in arms)
    d2_orders = (orders if d2 == "full" else ["P_first"]) if d2 != "none" else []
    tr += len(d2_orders) * 5 * U * (r["uF"]["D2"] + r["uP"]["D2"])
    tr += U * r["uF"]["H"]  # H-oracle
    if tier == 1:
        for o in orders:
            v = r["uP"] if o == "F_first" else r["uF"]
            tr += U * (v["H"] + 2 * v["A"])

    def cell(o):
        return (4500 + X, 6000) if o == "P_first" else (3000 + X, 7500)

    W = Dd = 0.0
    for o in orders:
        cw, cd = cell(o)
        W += 5 * cw * (2 + r["f32"]); Dd += 5 * cd * (2 + r["f32"])
        W += 5 * (1500 + (500 if X >= 1100 else 0)) * r["f32"]; Dd += 5 * 1500 * r["f32"]
        W += cw * r["fR"]; Dd += cd * r["fR"]
        if tier == 1:
            W += 4 * cw; Dd += 4 * cd
    for o in d2_orders:
        cw, cd = cell(o) if d2 == "full" else ((3000, 6000) if o == "P_first" else (1500, 7500))
        W += 5 * cw * r["big"]; Dd += 5 * cd * r["big"]
    W += (3000 + X) * (1 + r["f32"]); Dd += 6000 * (1 + r["f32"])
    if d2 == "full":
        W += r["big"] * (3000 + X); Dd += r["big"] * 6000
    else:
        W += r["big"] * 1500; Dd += r["big"] * (6000 if d2 == "reduced" else 1500)
    Dd += 1500  # H-oracle
    out = {"train": tr / H, "worked": r["w"] * W / H, "direct": r["d"] * Dd / H, "fixed": r["g"]}
    if compo:
        # section 4A: S-train five seeds (second-taught capability) + K one seed; procedure first => second taught = facts
        if compo_order == "P_first":
            s_tr = 5 * U * r["uF"]["H"] / H + 5 * 1500 * r["d"] / H
            k_tr = U * r["uF"]["H"] / H + (3000 * r["w"] + 600 * 10 * r["d"]) / H
        else:
            s_tr = 5 * U * r["uP"]["H"] / H + 5 * 1500 * r["w"] / H
            k_tr = U * r["uP"]["H"] / H + (3000 * r["w"] + 600 * 10 * r["d"]) / H
        out["compo_S_train_5seeds"] = s_tr
        out["compo_K_1seed"] = k_tr
    out["total"] = sum(v for k, v in out.items() if k in ("train", "worked", "direct", "fixed", "compo_S_train_5seeds", "compo_K_1seed"))
    return out


def days(P):
    return (2 * P / 0.9 + 12) / 24


ADM = (132 - 0.1 * 132) / 2
print("admissible projection (132 - 13.2)/2 =", ADM)
print("\n[13.1 table] draft: T4/500 4.7 40.7 4.4 2 51.8 | T4/1000 9.3 .. 56.5 | T4/2000 18.7 .. 65.8 | T3/1000 17.3 45.0 7.2 71.5 | T3/2000 34.5 .. 88.8 | 1b/2000 34.5 66.2 7.2 110.0 | T2/2000 53.0 81.2 11.8 148.0 | T1/2000 72.0 122.0 16.4 212.5")
for tier, U in [(4, 500), (4, 1000), (4, 2000), (3, 1000), (3, 2000), ("1b", 2000), (2, 2000), (1, 2000)]:
    p = project(tier, U, CENTRAL)
    print(f"  Tier {tier} U={U}: train {p['train']:.2f} worked {p['worked']:.2f} direct {p['direct']:.2f} fixed {p['fixed']:.1f} total {p['total']:.2f}  bound days {days(p['total']):.2f}  admissible {p['total'] <= ADM}")

print("\n[13.2] slow-down +45 % on training, Tier 4 U=1000 (draft 60.7 h, 6.1 days):")
p = project(4, 1000, CENTRAL)
print("  ", round(p["total"] + 0.45 * p["train"], 2), "h", round(days(p["total"] + 0.45 * p["train"]), 2), "days")

print("\n[4A] composition (draft: S-train 0.8 / 4.2 h; K 1.1 / 1.4 h; with both 58.3 h, 5.9 days)")
for o in ("P_first", "F_first"):
    p = project(4, 1000, CENTRAL, compo=True, compo_order=o)
    print(f"  {o}: S-train {p['compo_S_train_5seeds']:.2f} K {p['compo_K_1seed']:.2f} total {p['total']:.2f} days {days(p['total']):.2f} room under 59.4: {ADM - p['total']:.2f} h")
pc = project(4, 1000, CENTRAL, compo=True)

print("\n[pre-freeze] draft: 6 + 4 + 14 (20 with D2) + 13 = 37 (43); 'about 38 h; about 44 h with D2'; range 20-100 (sum of ranges 3-14, 2-8, 7-40, 6-30 = 18-92)")
print("  central", 6 + 4 + 14 + 13, "with D2", 6 + 4 + 20 + 13, "| range low", 3 + 2 + 7 + 6, "high", 14 + 8 + 40 + 30)

print("\n[H14 (b)] P-out not scored (X = 600, the monitored parts only):")
for compo in (False, True):
    p = project(4, 1000, CENTRAL, X=600, compo=compo)
    q = project(4, 1000, CENTRAL, compo=compo)
    print(f"  compo={compo}: {p['total']:.2f} h vs {q['total']:.2f} (saves {q['total'] - p['total']:.2f} h); room {ADM - p['total']:.2f} h")

print("\n[break-even] uniform multiplier m on every variable rate (fixed 2 h unchanged) at which the plan stops being admissible")
for tier, U, compo, X in [(4, 1000, True, None), (4, 1000, False, None), (4, 500, False, None), (4, 1000, True, 600), (4, 500, False, 600)]:
    p = project(tier, U, CENTRAL, compo=compo, X=X)
    var = p["total"] - p["fixed"]
    print(f"  Tier {tier} U={U} compo={compo} X={X}: variable {var:.2f} h; m* = {(ADM - p['fixed']) / var:.3f}")
print("  worked-item rate w alone (others central): ")
for tier, U, compo in [(4, 1000, True), (4, 1000, False), (4, 500, False)]:
    p = project(tier, U, CENTRAL, compo=compo)
    print(f"   Tier {tier} U={U} compo={compo}: worked share {p['worked'] / p['total']:.2f}; w* = {1 + (ADM - p['total']) / p['worked']:.3f} s per worked item")

print("\n[scenarios] Tier 4 U=1000 with composition, and the rule's fallbacks")
SC = {
    "low (all variable rates x0.5)": dict(m=0.5),
    "central": dict(m=1.0),
    "training +45 % (Part T between rehearsals)": dict(train=1.45),
    "training +57 % (Part T: 99.02 h train against ~63 h projected at the counting rehearsal)": dict(train=1.57),
    "worked items 1.5 s (x1.5)": dict(w=1.5),
    "no bf16 on MPS: every half-precision scoring in float32 (w,d x1.75; f32 factor then 1.0 relative)": dict(fp32all=True),
    "high (all variable rates x2.5, the draft's range)": dict(m=2.5),
}
for name, s in SC.items():
    r = {k: (dict(v) if isinstance(v, dict) else v) for k, v in CENTRAL.items()}
    m = s.get("m", 1.0)
    for a in r["uF"]:
        r["uF"][a] *= m * s.get("train", 1.0)
        r["uP"][a] *= m * s.get("train", 1.0)
    r["w"] *= m * s.get("w", 1.0)
    r["d"] *= m
    if s.get("fp32all"):
        r["w"] *= 1.75; r["d"] *= 1.75; r["f32"] = 1.0
    res = []
    for tier, U, compo in [(4, 2000, True), (4, 2000, False), (4, 1000, True), (4, 1000, False), (4, 500, True), (4, 500, False)]:
        p = project(tier, U, r, compo=compo)
        res.append((tier, U, compo, p["total"]))
    first = next(((t, u, c, v) for t, u, c, v in res if v <= ADM), None)
    pt = project(4, 1000, r, compo=True)["total"]
    print(f"  {name}: Tier 4 U=1000 with composition {pt:.1f} h ({days(pt):.2f} days); first admissible in the rule's order: {first if first else 'NONE -> NOT RUN (PROJECTED COST ABOVE THE BOUND)'}")

print("\n[whole study] pre-freeze + run, central: 38 + 58.3 =", round(38 + pc["total"], 1), "; 44 + 58.3 =", round(44 + pc["total"], 1), "; draft says 95 to 115 central")
