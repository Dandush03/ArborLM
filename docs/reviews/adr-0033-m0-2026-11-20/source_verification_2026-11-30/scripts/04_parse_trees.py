# Classifies every file of each tree against ADR-0033 section 4.2's allowlist. Run with python3 -I.
import json, pathlib, re
O = pathlib.Path("/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130")
PINS = {"Qwen/Qwen2.5-0.5B-Instruct":"7ae557604adf67be50417f59c2c2f167def9a775","Qwen/Qwen2.5-1.5B-Instruct":"989aa7980e4cf806f80c7fef2b1adb7bc71aa306","Qwen/Qwen2.5-7B-Instruct":"a09a35458c702b33eeacc393d103063234e8bc28","zai-org/GLM-4-9B-0414":"645b8482494e31b6b752272bf7f7f273ef0f3caf"}
TOKENIZER = {"tokenizer.json","tokenizer_config.json","vocab.json","merges.txt","special_tokens_map.json","added_tokens.json","tokenizer.model","spiece.model"}
def klass(p):
    if p.endswith(".safetensors"): return "allow:weights"
    if p in ("model.safetensors.index.json","config.json","generation_config.json","chat_template.jinja","LICENSE"): return "allow:"+p
    if p in TOKENIZER: return "allow:tokenizer"
    return "NOT_ALLOWLISTED"
res = {}
for repo, sha in PINS.items():
    n = repo.replace("/","_")
    t = json.loads((O/"raw/api"/f"{n}.tree.{sha}.json").read_text())
    files = []
    for e in t:
        lfs = e.get("lfs")
        files.append({"path": e["path"], "type": e["type"], "size": e["size"], "git_oid": e.get("oid"),
                      "lfs_sha256": lfs["oid"] if lfs else None, "lfs_size": lfs["size"] if lfs else None,
                      "lfs_pointer_size": lfs.get("pointerSize") if lfs else None,
                      "xetHash": e.get("xetHash"), "class": klass(e["path"]) if e["type"]=="file" else "directory"})
    allow = [f for f in files if f["class"].startswith("allow")]
    res[repo] = {"revision": sha, "n_entries": len(files), "files": files,
                 "allowlisted_bytes": sum(f["size"] for f in allow),
                 "weights_bytes": sum(f["size"] for f in allow if f["class"]=="allow:weights"),
                 "non_weight_allowlisted_bytes": sum(f["size"] for f in allow if f["class"]!="allow:weights"),
                 "not_allowlisted": [f["path"] for f in files if f["class"]=="NOT_ALLOWLISTED"],
                 "not_allowlisted_bytes": sum(f["size"] for f in files if f["class"]=="NOT_ALLOWLISTED"),
                 "py_files": [f["path"] for f in files if f["path"].endswith(".py")],
                 "pickle_like": [f["path"] for f in files if re.search(r"\.(bin|pt|pth|pkl|pickle|ckpt|gguf|msgpack|h5|onnx|npz|npy)$", f["path"])],
                 "directories": [f["path"] for f in files if f["type"]!="file"],
                 "lfs_size_mismatch": [f["path"] for f in files if f["lfs_size"] is not None and f["lfs_size"]!=f["size"]]}
(O/"raw/api/parsed_trees.json").write_text(json.dumps(res, indent=1))
tot = 0; totw = 0
for repo, r in res.items():
    print("==", repo, r["revision"], "entries", r["n_entries"])
    for f in r["files"]:
        print(f'  {f["size"]:>14,}  {f["class"]:<34} {f["path"]:<36} lfs={f["lfs_sha256"]} git={f["git_oid"]}')
    print("  allowlisted", f'{r["allowlisted_bytes"]:,}', "weights", f'{r["weights_bytes"]:,}', "other allowlisted", f'{r["non_weight_allowlisted_bytes"]:,}')
    print("  NOT allowlisted:", r["not_allowlisted"], r["not_allowlisted_bytes"], "| .py:", r["py_files"], "| pickle-like:", r["pickle_like"], "| dirs:", r["directories"], "| lfs mismatch:", r["lfs_size_mismatch"])
    tot += r["allowlisted_bytes"]; totw += r["weights_bytes"]
print("TOTAL allowlisted all four", f"{tot:,}", "weights only", f"{totw:,}")
