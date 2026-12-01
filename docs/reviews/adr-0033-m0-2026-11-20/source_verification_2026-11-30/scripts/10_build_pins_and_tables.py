# Builds pins.json and tables_generated.md from the saved raw responses. Run with python3 -I.
import json, pathlib, hashlib
O = pathlib.Path("/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130")
api = json.loads((O/"raw/api/parsed_api.json").read_text())
trees = json.loads((O/"raw/api/parsed_trees.json").read_text())
hdr = json.loads((O/"raw/headers/parsed_headers.json").read_text())
log = json.loads((O/"raw/files/fetch_log_small_files_and_headers.json").read_text())
fetched = {(r["repo"], r["path"]): r for r in log if r["kind"] == "small_file"}
LIC = {"Qwen/Qwen2.5-0.5B-Instruct": ("Apache-2.0", "Copyright 2024 Alibaba Cloud"), "Qwen/Qwen2.5-1.5B-Instruct": ("Apache-2.0", "Copyright 2024 Alibaba Cloud"),
       "Qwen/Qwen2.5-7B-Instruct": ("Apache-2.0", "Copyright 2024 Alibaba Cloud"), "zai-org/GLM-4-9B-0414": ("MIT", "Copyright (c) 2025 Zhipu AI")}
pins = {"read_utc": "2026-11-30T21:21Z to 2026-11-30T21:35Z", "note": "Source-level reading only. No weight file fetched (JSON headers by range only). Nothing loaded. Not a success statement. Astra review: NOT_PERFORMED",
        "sha256_note": "LFS files: sha256 is the lfs.oid from the tree listing (not recomputed; the file was not fetched). Non-LFS files that were fetched: sha256 computed here from the bytes, and the git blob SHA-1 recomputed and compared with the listing. Non-LFS files not fetched: no SHA-256 exists at source; only the git blob SHA-1 (git_oid) is given, and sha256 is null until the file is fetched.",
        "models": {}}
md = []
tot4 = 0; tot3 = 0
for repo, t in trees.items():
    n = repo.replace("/", "_"); a = api[n]; h = hdr[repo]
    files = []
    for f in t["files"]:
        if not f["class"].startswith("allow"): continue
        fr = fetched.get((repo, f["path"]))
        files.append({"path": f["path"], "size": f["size"], "lfs": f["lfs_sha256"] is not None,
                      "sha256": f["lfs_sha256"] or (fr["sha256"] if fr else None),
                      "sha256_source": "lfs.oid (listing)" if f["lfs_sha256"] else ("computed from fetched bytes" if fr else "NOT AVAILABLE before fetch"),
                      "git_oid_sha1": f["git_oid"], "git_oid_recomputed_matches": (fr["git_oid_matches_tree"] if fr else None), "class": f["class"]})
    lic = fetched[(repo, "LICENSE")]
    pins["models"][repo] = {
        "repo": repo, "revision": t["revision"], "revision_date": a["commits"][0]["date"], "revision_title": a["commits"][0]["title"],
        "lastModified": a["lastModified"], "private": a["private"], "gated": a["gated"],
        "inclusion": "TO BE CONFIRMED BY THE HUMAN LEAD (not named in his words of 2026-11-30)" if repo.startswith("zai-org") else "named by the human lead (set B)",
        "allowlisted_files": files, "allowlisted_bytes": t["allowlisted_bytes"], "weights_bytes": t["weights_bytes"],
        "not_allowlisted_files": t["not_allowlisted"], "py_files": t["py_files"],
        "licence_name_from_file_text": LIC[repo][0], "licence_copyright_line": LIC[repo][1], "licence_sha256": lic["sha256"], "licence_bytes": lic["bytes_on_disk"],
        "licence_tag_card": a["card_license"], "licence_tag_and_file_agree": a["card_license"] == LIC[repo][0].lower(),
        "safetensors_dtypes_tensor_counts": h["dtype_tensor_counts"], "safetensors_dtypes_param_counts": h["dtype_param_counts"],
        "safetensors_total_tensors": h["total_tensors"], "parameters_from_header_shapes": h["total_params_from_shapes"],
        "safetensors_header_sha256": {f["file"]: next(r["sha256"] for r in log if r["kind"]=="safetensors_header" and r["repo"]==repo and r["path"]==f["file"]) for f in h["files"]},
        "architectures": a["config_api"]["architectures"], "model_type": a["config_api"]["model_type"]}
    tot4 += t["allowlisted_bytes"]
    if not repo.startswith("zai-org"): tot3 += t["allowlisted_bytes"]
    md.append(f"\n#### File list at `{t['revision']}` — {repo}\n\n| Path | Bytes | Class | SHA-256 (LFS oid, or computed if fetched) | git blob SHA-1 |\n|---|---:|---|---|---|")
    for f in t["files"]:
        fr = fetched.get((repo, f["path"]))
        s = f["lfs_sha256"] + " (LFS)" if f["lfs_sha256"] else (fr["sha256"] + " (computed)" if fr else "— (not fetched; none at source)")
        md.append(f"| `{f['path']}` | {f['size']:,} | {f['class'].replace('allow:','allowlisted: ') if f['class'].startswith('allow') else '**NOT on allowlist; not fetched, not loaded**'} | `{s}` | `{f['git_oid']}` |")
    md.append(f"\nAllowlisted bytes: **{t['allowlisted_bytes']:,}** (weights {t['weights_bytes']:,}; other allowlisted files {t['non_weight_allowlisted_bytes']:,}). Not on the allowlist: {', '.join('`'+x+'`' for x in t['not_allowlisted'])} ({t['not_allowlisted_bytes']:,} bytes). `.py` files: {len(t['py_files'])}. Pickle-like files (.bin/.pt/.pth/.pkl/.ckpt/.gguf/.msgpack/.h5/.onnx): {len(t['pickle_like'])}. Directories: {len(t['directories'])}.")
    md.append(f"\n#### Safetensors headers — {repo}\n\n| File | Header bytes N | Tensors | Dtypes (tensor count) | Parameters from shapes | 8 + N + data = listed size |\n|---|---:|---:|---|---:|---|")
    for f in h["files"]:
        md.append(f"| `{f['file']}` | {f['header_len']:,} | {f['tensors']} | {f['dtype_tensor_counts']} | {sum(f['dtype_param_counts'].values()):,} | {f['size_check_8_plus_N_plus_data']:,} = {f['file_size_tree']:,}: {f['size_consistent']} |")
    md.append(f"\nAll files: {h['total_tensors']} tensors, dtypes {h['dtype_tensor_counts']}; parameters from shapes **{h['total_params_from_shapes']:,}** (API record: {h['api_safetensors_total']:,}; equal: {h['params_match_api']}). Embedding and head tensors: {json.dumps(h['embedding_and_head_tensors'])}.")
pins["totals"] = {"allowlisted_bytes_four_models": tot4, "allowlisted_bytes_three_qwen_models": tot3,
                  "weights_bytes_four_models": sum(t["weights_bytes"] for t in trees.values())}
# ledger arithmetic
ALREADY = 1_502_260_446; LIMIT = 50_000_000_000; PKG = 150_000_000; DATA = 1_000_000_000; WT2 = 7_030_741
pre = [r for r in log]
pre_bytes = sum(r["size_download"] for r in pre)
pre_glm = sum(r["size_download"] for r in pre if r["repo"].startswith("zai-org"))
ar = {}
for label, models in (("with_GLM_four_models", tot4), ("without_GLM_three_models", tot3)):
    planned = ALREADY + models + PKG + DATA
    ar[label] = {"already_downloaded": ALREADY, "models_allowlisted_bytes": models, "packages_ADR_allowance": PKG, "datasets_ADR_ceiling": DATA,
                 "planned_cumulative_total": planned, "m0_ceiling_planned_plus_1GB": planned + 1_000_000_000, "under_50GB_limit": planned <= LIMIT,
                 "left_under_limit_after_planned": LIMIT - planned, "left_under_limit_at_m0_ceiling": LIMIT - planned - 1_000_000_000,
                 "planned_if_prefetch_reads_count": planned + (pre_bytes if "with_GLM" in label else pre_bytes - pre_glm),
                 "planned_if_prefetch_reads_and_wikitext2_count": planned + (pre_bytes if "with_GLM" in label else pre_bytes - pre_glm) + WT2}
pins["ledger_arithmetic"] = ar
pins["prefetch_reads_total_bytes"] = pre_bytes; pins["prefetch_reads_glm_bytes"] = pre_glm
(O/"pins.json").write_text(json.dumps(pins, indent=1))
md.append("\n#### Pre-fetch reads (bytes of model-repository files transferred in this verification)\n\n| # | URL | Range | Bytes | SHA-256 of the bytes received |\n|---:|---|---|---:|---|")
for i, r in enumerate(pre, 1):
    md.append(f"| {i} | `{r['url']}` | {r.get('range','whole file')} | {r['size_download']:,} | `{r['sha256']}` |")
md.append(f"\nTotal pre-fetch reads: **{pre_bytes:,} bytes** in {len(pre)} requests (of which `zai-org/GLM-4-9B-0414`: {pre_glm:,}; the three Qwen repositories: {pre_bytes-pre_glm:,}). Response bodies only; HTTP headers and redirect bodies are not counted.")
md.append("\n#### API and metadata JSON responses (not files of a model repository)\n\n| Source log | Requests | Body bytes |\n|---|---:|---:|")
def tsv(p, col):
    rows = [l.split("\t") for l in (O/p).read_text().splitlines() if l.strip()]
    return len(rows), sum(int(r[col]) for r in rows if r[col].isdigit())
for p, col in (("raw/api/fetch_log.tsv", 3), ("raw/api/fetch_log_trees.tsv", 3), ("raw/pypi/fetch_log.tsv", 3), ("raw/github/fetch_log.tsv", 3)):
    n_, b_ = tsv(p, col); md.append(f"| `{p}` | {n_} | {b_:,} |")
n_ = len((O/"raw/pypi/fetch_log_versions.tsv").read_text().splitlines())
b_ = sum(int(l.split("\t")[2]) for l in (O/"raw/pypi/fetch_log_versions.tsv").read_text().splitlines())
md.append(f"| `raw/pypi/fetch_log_versions.tsv` (per-version PyPI JSON) | {n_} | {b_:,} |")
md.append("| `raw/reference/apache_LICENSE-2.0.txt` (canonical licence text from apache.org, for comparison) | 1 | 11,358 |")
md.append("| `raw/github/fetch_log_extra.tsv` (one raw source file) | 1 | 17,248 |")
md.append("\n#### Ledger arithmetic (bytes)\n\n| | With GLM (four models) | Without GLM (three Qwen models) |\n|---|---:|---:|")
keys = [("already_downloaded","Already downloaded (ADR-0033 section 4.1)"),("models_allowlisted_bytes","Models, allowlisted files, from the listings read here"),("packages_ADR_allowance","Python packages (ADR allowance 0.15 GB)"),("datasets_ADR_ceiling","Datasets (ADR ceiling 1.00 GB)"),("planned_cumulative_total","**Planned cumulative total after M0**"),("m0_ceiling_planned_plus_1GB","**M0 ceiling = planned total + 1,000,000,000**"),("left_under_limit_after_planned","Left under 50,000,000,000 after the planned total"),("left_under_limit_at_m0_ceiling","Left under the limit if M0 reaches its ceiling"),("planned_if_prefetch_reads_count","Planned total if the pre-fetch reads are ruled to count"),("planned_if_prefetch_reads_and_wikitext2_count","Planned total if pre-fetch reads and WikiText-2 (7,030,741; choice 14) both count")]
for k, lab in keys:
    md.append(f"| {lab} | {ar['with_GLM_four_models'][k]:,} | {ar['without_GLM_three_models'][k]:,} |")
(O/"tables_generated.md").write_text("\n".join(md) + "\n")
print(json.dumps(pins["totals"]), json.dumps(ar, indent=1), pre_bytes, pre_glm)
for lab in ["A_transformers-4.51.3_highest","B_transformers-4.57.1_ADR_pins","C_transformers-4.57.6_highest"]:
    r = json.loads((O/f"raw/pypi/resolution_{lab}.json").read_text()); print(lab, r["bytes_wheels_not_in_lock"], r["bytes_wheels_all_listed"], len(r["rows"]))
