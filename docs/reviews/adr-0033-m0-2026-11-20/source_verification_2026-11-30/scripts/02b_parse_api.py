# Parses raw/api/*.json (data only). Run: python3 -I scripts/02b_parse_api.py (02 had wrong file names: tr maps '/' to one '_')
import json, pathlib
O = pathlib.Path("/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130")
out = {}
for n in ["Qwen_Qwen2.5-0.5B-Instruct","Qwen_Qwen2.5-1.5B-Instruct","Qwen_Qwen2.5-7B-Instruct","zai-org_GLM-4-9B-0414"]:
    m = json.loads((O/"raw/api"/f"{n}.model.json").read_text())
    c = json.loads((O/"raw/api"/f"{n}.commits.json").read_text())
    cd = m.get("cardData") or {}
    rec = {
        "id": m.get("id"), "sha": m.get("sha"), "sha_len": len(m.get("sha") or ""),
        "lastModified": m.get("lastModified"), "createdAt": m.get("createdAt"),
        "private": m.get("private"), "gated": m.get("gated"), "disabled": m.get("disabled"),
        "tags_license": [t for t in m.get("tags", []) if t.startswith("license:")],
        "card_license": cd.get("license"), "card_license_link": cd.get("license_link"), "card_license_name": cd.get("license_name"),
        "pipeline_tag": m.get("pipeline_tag"), "library_name": m.get("library_name"),
        "safetensors_api": m.get("safetensors"),
        "config_api": {k: v for k, v in (m.get("config") or {}).items() if k != "tokenizer_config"},
        "siblings": [s.get("rfilename") for s in m.get("siblings", [])],
        "commits_count_first_page": len(c),
        "commits": [{"id": x.get("id"), "date": x.get("date"), "title": x.get("title"), "message": x.get("message")} for x in c],
        "head_matches_first_commit": bool(c) and c[0].get("id") == m.get("sha"),
        "other_keys": sorted(m.keys()),
    }
    out[n] = rec
(O/"raw/api/parsed_api.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
