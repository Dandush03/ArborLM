# Step 6b: a hand resolution from PyPI JSON metadata only (no resolver tool, no install, no package file fetched).
# For each candidate transformers version: take the highest final release of every dependency that satisfies
# the declared specifiers, has requires_python admitting 3.12 and has a wheel usable on CPython 3.12 / macOS arm64;
# packages already in uv.lock are held at the lock's version. Then list wheel names, sizes, SHA-256.
# This is NOT `uv pip compile`; the real hash-pinned file must be produced by the resolver at stage D0a.
# Run with python3 -I.
import json, re, subprocess, pathlib, sys, hashlib
O = pathlib.Path("/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130")
P = O/"raw/pypi"
LOCK = {"filelock":"4.2.10","packaging":"26.3","fsspec":"2026.9.0","typing-extensions":"4.16.0","jinja2":"3.1.6","markupsafe":"3.0.4",
        "torch":"2.8.0","sympy":"1.14.0","networkx":"3.7","mpmath":"1.3.0","setuptools":"84.2.1","psutil":"7.0.0","pyarrow":"21.0.0"}
def norm(n): return re.sub(r"[-_.]+","-",n).lower()
def vt(v):
    m = re.fullmatch(r"(\d+(?:\.\d+)*)(?:\.post(\d+))?", v)
    if not m: return None
    return tuple(int(x) for x in m.group(1).split("."))
def cmpv(a, b):
    n = max(len(a), len(b)); a = a+(0,)*(n-len(a)); b = b+(0,)*(n-len(b))
    return (a>b)-(a<b)
def sat(v, spec):
    a = vt(v)
    for s in [x.strip() for x in spec.split(",") if x.strip()]:
        m = re.fullmatch(r"(>=|<=|==|!=|<|>|~=)\s*([\w.*]+)", s)
        op, b = m.group(1), m.group(2)
        if b.endswith(".*"):
            pre = vt(b[:-2]); eq = a[:len(pre)] == pre
            if (op=="==" and not eq) or (op=="!=" and eq): return False
            continue
        bt = vt(b)
        if bt is None: raise ValueError(s)
        c = cmpv(a, bt)
        if op==">=" and c<0: return False
        if op=="<=" and c>0: return False
        if op=="==" and c!=0: return False
        if op=="!=" and c==0: return False
        if op=="<" and c>=0: return False
        if op==">" and c<=0: return False
        if op=="~=":
            if c<0 or a[:len(bt)-1]!=bt[:-1]: return False
    return True
def fetch(name, url):
    f = P/name
    if not f.exists():
        r = subprocess.run(["/usr/bin/curl","-sS","--max-time","120","-o",str(f),"-w","%{http_code}\t%{size_download}",url],capture_output=True,text=True,timeout=150)
        with open(P/"fetch_log_versions.tsv","a") as lg: lg.write(f"{url}\t{r.stdout}\t{hashlib.sha256(f.read_bytes()).hexdigest()}\n")
    return json.loads(f.read_text())
def wheel_ok(fn):
    if not fn.endswith(".whl"): return False
    parts = fn[:-4].split("-"); py, abi, plat = parts[-3], parts[-2], parts[-1]
    pys = py.split("."); plats = plat.split(".")
    if plat == "any": return any(p in ("py3","py2.py3","py312") or p.startswith("py3") for p in pys) and abi=="none"
    okplat = any(re.fullmatch(r"macosx_(\d+)_(\d+)_(arm64|universal2)", p) for p in plats)
    if not okplat: return False
    if abi == "cp312" and "cp312" in pys: return True
    if abi == "abi3": return any(re.fullmatch(r"cp3(\d+)", p) and int(p[3:])<=12 for p in pys)
    if abi == "none": return any(p in ("py3","cp312") for p in pys)
    return False
def pyok(rp):
    if not rp: return True
    try: return sat("3.12.14", rp)
    except Exception: return None
def best(pkg, spec):
    idx = json.loads((P/f"{pkg}.index.json").read_text())
    cands = []
    for v, files in idx["releases"].items():
        t = vt(v)
        if t is None or not files: continue
        if all(f.get("yanked") for f in files): continue
        if spec and not sat(v, spec): continue
        ws = [f for f in files if wheel_ok(f["filename"]) and not f.get("yanked")]
        if not ws: continue
        if pyok(ws[0].get("requires_python")) is False: continue
        cands.append((t, v))
    cands.sort()
    return cands[-1][1] if cands else None
def marker_true(m):
    m = m.strip()
    if not m: return True, ""
    env = {"platform_machine":"arm64","sys_platform":"darwin","platform_system":"Darwin","python_version":"3.12","python_full_version":"3.12.14","os_name":"posix","implementation_name":"cpython","platform_python_implementation":"CPython"}
    if "extra" in m: return False, m
    expr = m
    def vcmp(mo):
        var, op, val = mo.group(1), mo.group(2), mo.group(3)
        if var in ("python_version","python_full_version"):
            return str(sat(env[var], op+val))
        return str({"==": env[var]==val, "!=": env[var]!=val}[op])
    expr = re.sub(r"(\w+)\s*(==|!=|>=|<=|<|>)\s*[\"']([^\"']*)[\"']", vcmp, expr)
    expr = re.sub(r"[\"']([^\"']*)[\"']\s+not in\s+(\w+)", lambda mo: str(mo.group(1) not in env[mo.group(2)]), expr)
    expr = re.sub(r"[\"']([^\"']*)[\"']\s+in\s+(\w+)", lambda mo: str(mo.group(1) in env[mo.group(2)]), expr)
    if not re.fullmatch(r"[\sTrueFalsandornt()]+", expr): return None, m
    return eval(expr), m
def resolve(root_pins, label):
    pins = dict(root_pins); order = list(pins); specs = {}; why = {}; i = 0; notes = []
    while i < len(order):
        pkg = order[i]; i += 1; v = pins[pkg]
        d = fetch(f"{pkg}-{v}.json", f"https://pypi.org/pypi/{pkg}/{v}/json")
        for r in d["info"].get("requires_dist") or []:
            req, _, mk = r.partition(";")
            ok, mtxt = marker_true(mk)
            if ok is None: notes.append(f"UNPARSED marker on {pkg} {v}: {r}"); continue
            if not ok: continue
            m = re.match(r"\s*([A-Za-z0-9_.\-]+)\s*(?:\[[^\]]*\])?\s*\(?([^)]*)\)?\s*$", req)
            dep, spec = norm(m.group(1)), m.group(2).strip()
            specs.setdefault(dep, []).append((f"{pkg}=={v}", spec, mtxt))
            if dep in pins: continue
            if dep in LOCK: pins[dep] = LOCK[dep]; why[dep] = "held at uv.lock version"
            else:
                if not (P/f"{dep}.index.json").exists(): fetch(f"{dep}.index.json", f"https://pypi.org/pypi/{dep}/json")
                allspec = ",".join(s for _, s, _ in specs[dep] if s)
                pins[dep] = best(dep, allspec); why[dep] = f"highest final release satisfying [{allspec}] with a cp312 macOS arm64 or pure wheel"
            order.append(dep)
    # verify every recorded specifier against final pins
    viol = []
    for dep, lst in specs.items():
        for src, spec, mk in lst:
            if spec and not sat(pins[dep], spec): viol.append(f"{dep}=={pins[dep]} violates '{spec}' required by {src}")
    rows = []; total = 0
    for pkg in order:
        v = pins[pkg]; d = fetch(f"{pkg}-{v}.json", f"https://pypi.org/pypi/{pkg}/{v}/json")
        ws = [u for u in d["urls"] if wheel_ok(u["filename"])]
        rp = d["info"].get("requires_python")
        in_lock = pkg in LOCK
        rows.append({"package": pkg, "version": v, "in_uv_lock": in_lock, "why": why.get(pkg, "root pin"), "requires_python": rp, "requires_python_admits_3_12": pyok(rp),
                     "required_by": specs.get(pkg, []), "wheels_cp312_macos_arm64": [{"filename": u["filename"], "size": u["size"], "sha256": u["digests"]["sha256"], "upload_time": u["upload_time_iso_8601"], "yanked": u.get("yanked")} for u in ws],
                     "all_requires_dist_no_extra": [r for r in (d["info"].get("requires_dist") or []) if "extra ==" not in r]})
    new_bytes = sum(min(w["size"] for w in r["wheels_cp312_macos_arm64"]) for r in rows if not r["in_uv_lock"] and r["wheels_cp312_macos_arm64"])
    all_bytes = sum(min(w["size"] for w in r["wheels_cp312_macos_arm64"]) for r in rows if r["wheels_cp312_macos_arm64"])
    out = {"label": label, "rows": rows, "violations": viol, "notes": notes, "bytes_wheels_not_in_lock": new_bytes, "bytes_wheels_all_listed": all_bytes}
    (O/f"raw/pypi/resolution_{label}.json").write_text(json.dumps(out, indent=1))
    print("=====", label)
    for r in rows:
        w = r["wheels_cp312_macos_arm64"]
        print(f' {r["package"]}=={r["version"]}  lock={r["in_uv_lock"]}  py:{r["requires_python"]} ok={r["requires_python_admits_3_12"]}  [{r["why"]}]')
        for x in w: print(f'     {x["filename"]}  {x["size"]:,}  sha256={x["sha256"]}')
        if not w: print("     NO USABLE WHEEL FOUND")
        print("     requires:", r["all_requires_dist_no_extra"])
    print(" violations:", viol); print(" notes:", notes)
    print(f" wheel bytes, packages not in uv.lock: {new_bytes:,}; every listed package: {all_bytes:,}")
if __name__ == "__main__":
    resolve({"transformers":"4.51.3"}, "A_transformers-4.51.3_highest")
    resolve({"transformers":"4.57.1","tokenizers":"0.22.1","safetensors":"0.6.2","huggingface-hub":"0.35.3","numpy":"2.3.3"}, "B_transformers-4.57.1_ADR_pins")
    resolve({"transformers":"4.57.6"}, "C_transformers-4.57.6_highest")
    resolve({"transformers":"4.51.3","tokenizers":"0.22.1","safetensors":"0.6.2","huggingface-hub":"0.35.3","numpy":"2.3.3"}, "D_transformers-4.51.3_with_ADR_pins_CHECK")
