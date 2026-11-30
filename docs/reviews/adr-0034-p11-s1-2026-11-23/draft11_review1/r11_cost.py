"""Auditor's own recomputation of ADR-0034 draft 11 section 13 from the stated rates and formulas
(section 13.0 and 13.1). Standard library only. Hours are charged hours at W = 1."""
uF = {'H':0.4,'A':0.4,'D1':0.6,'D2':1.2}
uP = {'H':1.5,'A':1.5,'D1':2.25,'D2':4.5}
w, d, p32, pbig, pR, g = 1.0, 0.1, 1.75, 3.0, 1.5, 2.0
LIMIT = (132 - 13.2) / 2

def cells(X):
    return {('cell','P'):(4500+X, 6000), ('cell','F'):(3000+X, 7500), ('red','P'):(3000,6000), ('red','F'):(1500,7500), 'single':(3000+X, 6000)}

def project(tier, U, f=1.0, ftrain=None, wrate=None, comp=False, X=None, hout=False):
    """tier in {1,'1b',2,3,4}; returns (train_h, worked_h, direct_h, total) with variable rates times f."""
    ft = f if ftrain is None else ftrain
    ww = (w if wrate is None else wrate) * f
    dd = d * f
    if X is None:
        X = 0 if tier == 3 else 600
    if hout:  # draft 10: P-out 500 worked items added to X (except Tier 3)
        X = 0 if tier == 3 else 1100
    c = cells(X)
    orders = ['P','F'] if tier in (1,2) else ['P']
    trained = ['H','A','D1'] + (['D2'] if tier in (1,'1b') else [])
    reduced = tier in (2,3)
    tr = 0.0; wk = 0.0; dr = 0.0
    for o in orders:
        for a in trained:
            tr += 5*U*(uF[a]+uP[a])
        wk += sum(5*c[('cell',o)][0]*(1+1+p32) for _ in [0])
        dr += 5*c[('cell',o)][1]*(1+1+p32)
        wk += 5*1500*p32; dr += 5*1500*p32
        if hout and tier != 3: wk += 5*500*p32
        wk += c[('cell',o)][0]*pR; dr += c[('cell',o)][1]*pR
        if tier in (1,'1b'):
            wk += 5*c[('cell',o)][0]*pbig; dr += 5*c[('cell',o)][1]*pbig
        if tier == 1:
            wk += 4*c[('cell',o)][0]; dr += 4*c[('cell',o)][1]
            tr += U*(uP[o=='P' and 'H' or 'H'] if False else 0)
    if tier == 1:
        for o in orders:
            v = uF if o == 'P' else uP  # second step's rate
            tr += U*(v['H'] + 2*v['A'])
    if reduced:
        o = 'P'
        tr += 5*U*(uF['D2']+uP['D2'])
        wk += 5*c[('red',o)][0]*pbig; dr += 5*c[('red',o)][1]*pbig
    tr += U*uF['H']  # H-oracle
    dr += 1500
    single_w, single_d = c['single']
    wk += single_w*(1+p32); dr += single_d*(1+p32)
    if tier in (1,'1b'):
        wk += pbig*single_w; dr += pbig*single_d
    elif reduced:
        wk += pbig*1500; dr += pbig*6000
    else:
        wk += pbig*1500; dr += pbig*1500
    # composition block (procedure first: second-taught = facts)
    ctr = cwk = cdr = 0.0
    if comp:
        for o in orders:
            if o == 'P':
                ctr += 5*U*uF['H'] + U*uF['H']; cdr += 5*1500 + 6000; cwk += 3000
            else:
                ctr += 5*U*uP['H'] + U*uP['H']; cwk += 5*1500 + 3000; cdr += 1500 + 4500
    T = (tr+ctr)*ft/3600; Wk = (wk+cwk)*ww/3600; Dr = (dr+cdr)*dd/3600
    return T, Wk, Dr, T+Wk+Dr+g

def show(label, *a, **k):
    T,Wk,Dr,tot = project(*a, **k)
    print(f"{label:48s} train {T:6.2f}  worked {Wk:6.2f}  direct {Dr:6.2f}  total {tot:7.2f}  admissible {tot <= LIMIT + 1e-9}")
    return tot

print(f"Admissible projection at W=1: (132 - 13.2)/2 = {LIMIT:.2f} h")
print("\n[A] Table of 13.1 (draft 11 column and draft 10 column with the held-out part)")
for tier,U in [(4,500),(4,1000),(4,2000),(3,1000),(3,2000),('1b',2000),(2,2000),(1,2000)]:
    show(f"draft 11 Tier {tier}, U={U}", tier, U)
    show(f"  draft 10 Tier {tier}, U={U} (P-out)", tier, U, hout=True)
print("\n[B] Composition block, Tier 4 U=1000")
t0 = project(4,1000)[3]; t1 = project(4,1000,comp=True)[3]
print(f" without {t0:.3f}  with {t1:.3f}  block {t1-t0:.3f} h")
print(f" saving of the held-out part: {project(4,1000,hout=True)[3]-t0:.3f} h (= {(project(4,1000,hout=True)[3]-t0)*3600:.0f} s)")
print("\n[C] Knife edge: f <= (LIMIT - 2) / variable hours")
for U,cp in [(1000,True),(1000,False),(500,True),(500,False)]:
    v = project(4,U,comp=cp)[3]-g; v10 = project(4,U,comp=cp,hout=True)[3]-g
    print(f" Tier 4 U={U} comp={cp}: variable {v:.2f} h -> +{((LIMIT-2)/v-1)*100:.1f} %   (draft 10: {v10:.2f} h -> +{((LIMIT-2)/v10-1)*100:.1f} %)")
print("\n[D] Precedence of requirement 4 at uniform factor f (with composition first, then without)")
prec = [(1,2000),(1,1000),(2,2000),(2,1000),(3,2000),(3,1000),(4,2000),(4,1000),(4,500)]
def choose(f, ftrain=None, wrate=None):
    for tier,U in prec:
        for cp in (True, False):
            tot = project(tier,U,f=f,comp=cp,ftrain=ftrain,wrate=wrate)[3]
            if tot <= LIMIT + 1e-9: return (tier,U,cp,round(tot,2))
    return 'NOT RUN'
for f in [0.5,0.517,0.52,0.6,0.75,0.80,0.82,0.83,0.9,0.927,0.93,0.96,0.97,1.0,1.05,1.10,1.11,1.15,1.2,1.22,1.23,1.26,1.27,1.5,2.5]:
    print(f" f={f:5.3f}: {choose(f)}")
print("\n[E] Single causes")
print(f" training x1.45, comp: {project(4,1000,comp=True,ftrain=1.45)[3]:.2f}")
print(f" training x1.57, no comp: {project(4,1000,ftrain=1.57)[3]:.2f}; comp: {project(4,1000,comp=True,ftrain=1.57)[3]:.2f}")
for wr in [1.15,1.20,1.33,1.5]:
    print(f" w={wr}: U1000 comp {project(4,1000,comp=True,wrate=wr)[3]:.2f}, U1000 {project(4,1000,wrate=wr)[3]:.2f}, U500 {project(4,500,wrate=wr)[3]:.2f}")
print("\n[F] Bound needed in days, (2*proj/0.9+12)/24, and with +45 % training")
for tier,U in [(4,500),(4,1000),(4,2000),(3,1000),(3,2000),('1b',2000),(2,2000),(1,2000)]:
    p = project(tier,U)[3]; ps = project(tier,U,ftrain=1.45)[3]
    print(f" Tier {tier} U={U}: {p:.1f} h -> {(2*p/0.9+12)/24:.1f} d; slow-down {ps:.1f} h -> {(2*ps/0.9+12)/24:.1f} d")
print("\n[G] Facts-first draw against procedure-first costing, Tier 4 U=1000")
# facts-first: recompute with order F
def project_order(o, comp):
    import copy
    T=Wk=Dr=0
    return None
c = cells(600)
pf = project(4,1000)[3]
wk_diff = (5*(c[('cell','F')][0]-c[('cell','P')][0])*(2+p32) + (c[('cell','F')][0]-c[('cell','P')][0])*pR)*w
dr_diff = (5*(c[('cell','F')][1]-c[('cell','P')][1])*(2+p32) + (c[('cell','F')][1]-c[('cell','P')][1])*pR)*d
print(f" run difference facts-first minus procedure-first: {(wk_diff+dr_diff)/3600:.2f} h")
comp_P = (5*1000*0.4+1000*0.4 + (7500+6000)*d + 3000*w)/3600
comp_F = (5*1000*1.5+1000*1.5 + (7500+3000)*w + (1500+4500)*d)/3600
print(f" composition block procedure-first {comp_P:.2f} h; facts-first {comp_F:.2f} h; cap at 2x the procedure-first projection = {2*comp_P:.2f} h")
print("\n[H] Before the freeze: central 6+4+14+13 =", 6+4+14+13, "; with D2", 6+4+20+13, "; range", 3+2+7+6, "to", 14+8+40+30)
