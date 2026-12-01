# ruff: noqa: E501
"""Build studies/m0/fetch_plan_set_b.json from the source verification's pins.json (M0 stage D0b).

Deterministic: same pins.json gives the same bytes. Refuses to overwrite an existing file and stops if the
allowlisted bytes do not equal 38,162,000,477. Standard library only.

    uv run --locked python studies/m0/build_fetch_plan_set_b.py --out studies/m0/fetch_plan_set_b.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

if __package__ in (None, ""):  # run as a script: put the repository root on the path, not studies/m0
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from studies.m0.fetch_models import file_class, is_allowlisted  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PINS = ROOT / "docs/reviews/adr-0033-m0-2026-11-20/source_verification_2026-11-30/pins.json"
DATA_ROOT = "/Users/daniellaloush/dandush03/ArborLM/data/m0/models"

EXPECTED = {
    "Qwen/Qwen2.5-0.5B-Instruct": "7ae557604adf67be50417f59c2c2f167def9a775",
    "Qwen/Qwen2.5-1.5B-Instruct": "989aa7980e4cf806f80c7fef2b1adb7bc71aa306",
    "Qwen/Qwen2.5-7B-Instruct": "a09a35458c702b33eeacc393d103063234e8bc28",
    "zai-org/GLM-4-9B-0414": "645b8482494e31b6b752272bf7f7f273ef0f3caf",
}
MODEL_TYPE = {"Qwen/Qwen2.5-0.5B-Instruct": "qwen2", "Qwen/Qwen2.5-1.5B-Instruct": "qwen2",
              "Qwen/Qwen2.5-7B-Instruct": "qwen2", "zai-org/GLM-4-9B-0414": "glm4"}
# From SOURCE_VERIFICATION.md section 1-4 (read in the repositories' tokenizer_config.json): the Qwen
# repositories name Qwen2Tokenizer, GLM names PreTrainedTokenizer; both are classes of the pinned library.
TOKENIZER_CLASSES = {"Qwen/Qwen2.5-0.5B-Instruct": ["Qwen2Tokenizer"], "Qwen/Qwen2.5-1.5B-Instruct": ["Qwen2Tokenizer"],
                     "Qwen/Qwen2.5-7B-Instruct": ["Qwen2Tokenizer"], "zai-org/GLM-4-9B-0414": ["PreTrainedTokenizer"]}
EXPECTED_TOTAL = 38_162_000_477

START_COMPONENTS = {
    "ledger of record (larger of main and claude/p10-i-s6-impl aa41a62)": 1_502_260_446,
    "M0 package rows (attempt 2 file of record, 14 wheels at full size)": 25_958_573,
    "attempt 1's regex 2026.11.30 wheel (really transferred)": 297_802,
    "WikiText-2 (ADR-0033 choice 14)": 7_030_741,
    "53 unowned uv-cache entries (owner unresolved)": 252_068_063,
    "package-index metadata (owner unresolved)": 26_368_440,
    "pre-fetch reads of the model repositories (source verification)": 235_815,
}


def build() -> dict:
    pins = json.loads(PINS.read_text())
    models = []
    for repo, rev in EXPECTED.items():
        m = pins["models"][repo]
        if m["revision"] != rev or m["repo"] != repo:
            raise SystemExit(f"pins.json revision for {repo} is {m['revision']}, expected {rev}")
        files = []
        for f in sorted(m["allowlisted_files"], key=lambda x: x["path"]):
            if not is_allowlisted(f["path"]):
                raise SystemExit(f"{repo}/{f['path']} is not on the allowlist")
            files.append({
                "path": f["path"],
                "url": f"https://huggingface.co/{repo}/resolve/{rev}/{f['path']}",
                "dest": f"{DATA_ROOT}/{repo.replace('/', '__')}/{rev}/{f['path']}",
                "size": f["size"],
                "sha256": f["sha256"],
                "sha256_source": f["sha256_source"] if f["sha256"] is not None else "to be computed at fetch and recorded in the ledger",
                "git_oid_sha1": f["git_oid_sha1"],
                "lfs": f["lfs"],
                "class": file_class(f["path"]),
            })
        models.append({
            "repo": repo,
            "revision": rev,
            "listing_url": f"https://huggingface.co/api/models/{repo}/tree/{rev}?recursive=true",
            "expected_model_type": MODEL_TYPE[repo],
            "allowed_tokenizer_classes": TOKENIZER_CLASSES[repo],
            "total_bytes": sum(x["size"] for x in files),
            "files": files,
        })
    total = sum(m["total_bytes"] for m in models)
    if total != EXPECTED_TOTAL:
        raise SystemExit(f"STOP: plan total {total} != {EXPECTED_TOTAL}")
    start = sum(START_COMPONENTS.values())
    return {
        "schema": "m0-fetch-plan-set-b/1",
        "note": "Built by studies/m0/build_fetch_plan_set_b.py from pins.json. Not a success statement. Astra review: NOT_PERFORMED",
        "pins_json": str(PINS.relative_to(ROOT)),
        "pins_json_sha256": hashlib.sha256(PINS.read_bytes()).hexdigest(),
        "limit_bytes": 50_000_000_000,
        "start_cumulative": {"total": start, "components": START_COMPONENTS},
        "dataset_allowance_bytes": 1_000_000_000,
        "ceiling_margin_bytes": 1_000_000_000,
        "models_total_bytes": total,
        "m0_ceiling_bytes": start + total + 1_000_000_000 + 1_000_000_000,
        "ceiling_rule": "start + models + dataset allowance + 1 GB margin (the lead's reading of ADR-0033 section 4.1 rule 2)",
        "dest_root": DATA_ROOT,
        "allowed_hosts": ["huggingface.co", "us.aws.cdn.hf.co"],
        "allowed_hosts_note": "huggingface.co: resolve URLs and API (307 on the same host); us.aws.cdn.hf.co: the weight redirect target seen in SOURCE_VERIFICATION.md section 5. Any other host is refused.",
        "allowed_model_types": ["qwen2", "glm4"],
        "file_count": sum(len(m["files"]) for m in models),
        "models": models,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.out.exists():
        print(f"REFUSED: {a.out} exists; new work goes in new files", file=sys.stderr)
        return 3
    text = json.dumps(build(), indent=1, sort_keys=False) + "\n"
    a.out.write_text(text)
    print(f"wrote {a.out}; sha256 {hashlib.sha256(text.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
