# Reads the saved safetensors JSON headers and the saved config files (data only). Run with python3 -I.
import json, pathlib, collections, math, hashlib
O = pathlib.Path("/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130")
trees = json.loads((O/"raw/api/parsed_trees.json").read_text())
api = json.loads((O/"raw/api/parsed_api.json").read_text())
BYTES = {"BF16":2,"F16":2,"F32":4,"F64":8,"I64":8,"I32":4,"I16":2,"I8":1,"U8":1,"BOOL":1}
res = {}
for repo, t in trees.items():
    n = repo.replace("/","_")
    per_file = []; dt_count = collections.Counter(); dt_params = collections.Counter(); names = {}
    for f in t["files"]:
        if not f["path"].endswith(".safetensors"): continue
        raw = (O/"raw/headers"/n/(f["path"]+".header.json")).read_bytes()
        N = len(raw); h = json.loads(raw)
        meta = h.pop("__metadata__", None)
        c = collections.Counter(); p = collections.Counter(); maxend = 0; data_bytes = 0
        for k, v in h.items():
            cnt = math.prod(v["shape"]) if v["shape"] else 1
            c[v["dtype"]] += 1; p[v["dtype"]] += cnt
            s, e = v["data_offsets"]; maxend = max(maxend, e); data_bytes += e - s
            assert e - s == cnt * BYTES[v["dtype"]], (k, v)
            assert k not in names, k
            names[k] = (f["path"], v["dtype"], v["shape"])
        per_file.append({"file": f["path"], "header_len": N, "tensors": len(h), "dtype_tensor_counts": dict(c), "dtype_param_counts": dict(p),
                         "metadata": meta, "data_bytes": data_bytes, "max_data_end": maxend,
                         "file_size_tree": f["size"], "size_check_8_plus_N_plus_data": 8 + N + maxend, "size_consistent": 8 + N + maxend == f["size"]})
        dt_count.update(c); dt_params.update(p)
    emb = {k: v for k, v in names.items() if "embed" in k or "lm_head" in k}
    res[repo] = {"files": per_file, "dtype_tensor_counts": dict(dt_count), "dtype_param_counts": dict(dt_params),
                 "total_tensors": sum(dt_count.values()), "total_params_from_shapes": sum(dt_params.values()),
                 "api_safetensors_total": api[n]["safetensors_api"]["total"],
                 "params_match_api": sum(dt_params.values()) == api[n]["safetensors_api"]["total"],
                 "embedding_and_head_tensors": {k: {"file": v[0], "dtype": v[1], "shape": v[2]} for k, v in emb.items()},
                 "has_lm_head_tensor": any("lm_head" in k for k in names),
                 "first_names": sorted(names)[:4]}
(O/"raw/headers/parsed_headers.json").write_text(json.dumps(res, indent=1))
for repo, r in res.items():
    print("==", repo); 
    for f in r["files"]: print("  ", json.dumps(f))
    print("  ", {k: r[k] for k in ["dtype_tensor_counts","dtype_param_counts","total_tensors","total_params_from_shapes","api_safetensors_total","params_match_api","embedding_and_head_tensors","has_lm_head_tensor","first_names"]})
print()
for repo in trees:
    n = repo.replace("/","_"); d = O/"raw/files"/n
    for p in ["config.json","generation_config.json"]:
        print("==", repo, p); print((d/p).read_text())
