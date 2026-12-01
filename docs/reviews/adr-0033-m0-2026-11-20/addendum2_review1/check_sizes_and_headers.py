"""Independent recomputation for the check of ADR-0033 addendum 2 (precision), draft 1.

Auditor's own code. Standard library only. Reads the raw safetensors header JSON files and config.json
files saved by the source verification (read-only); loads no weight, runs no model, no network.

Usage: python3 -I check_sizes_and_headers.py <source_verification_raw_dir>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

GIB = 1024**3
GB = 1000**3
PEAK, BATCH = 34, 24

MODELS = {
    "Qwen/Qwen2.5-0.5B-Instruct": "Qwen_Qwen2.5-0.5B-Instruct",
    "Qwen/Qwen2.5-1.5B-Instruct": "Qwen_Qwen2.5-1.5B-Instruct",
    "Qwen/Qwen2.5-7B-Instruct": "Qwen_Qwen2.5-7B-Instruct",
    "zai-org/GLM-4-9B-0414": "zai-org_GLM-4-9B-0414",
}
# Figures as printed in the addendum (section 2 option B, section 3 point 4, section 5).
ADDENDUM = {
    "params": [494_032_768, 1_543_714_304, 7_615_616_512, 9_400_279_040],
    "tensors": [290, 338, 339, 523],
    "f32_gib": [1.84, 5.75, 28.37, 35.02],
    "7B_under_peak": 5.63,
    "7B_over_batch": 4.37,
    "9B_over_peak": 1.02,
    "f32_gb_7_9": [30.46, 37.60],
}


def header_tensors(model_dir: Path) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for f in sorted(model_dir.glob("*.header.json")):
        h = json.loads(f.read_bytes())
        for k, v in h.items():
            if k == "__metadata__":
                continue
            assert k not in out, k
            out[k] = v
    return out


def config_param_count(cfg: dict) -> tuple[int, int, int]:
    """Parameters and tensors expected from config, counted once (a tied head is not stored)."""
    h, inter, L, V = cfg["hidden_size"], cfg["intermediate_size"], cfg["num_hidden_layers"], cfg["vocab_size"]
    nh, nkv = cfg["num_attention_heads"], cfg["num_key_value_heads"]
    hd = cfg.get("head_dim", h // nh)
    glm = cfg["model_type"] == "glm4"
    bias = cfg.get("attention_bias", True) if glm else True  # Qwen2Attention: bias=True on q,k,v
    per = h * nh * hd + 2 * h * nkv * hd + nh * hd * h  # q,k,v,o weights
    t = 4
    if bias:
        per += nh * hd + 2 * nkv * hd
        t += 3
    if glm:
        per += h * 2 * inter + inter * h  # gate_up_proj, down_proj
        t += 2
        per += 4 * h  # four RMSNorms per layer
        t += 4
    else:
        per += 3 * h * inter
        t += 3
        per += 2 * h
        t += 2
    total = L * per + V * h + h  # embedding + final norm
    tensors = L * t + 2
    if not cfg["tie_word_embeddings"]:
        total += V * h
        tensors += 1
    rope_dim = int(hd * cfg.get("partial_rotary_factor", 1.0))
    return total, tensors, rope_dim // 2


def main() -> None:
    raw = Path(sys.argv[1])
    fails = 0
    for i, (name, d) in enumerate(MODELS.items()):
        t = header_tensors(raw / "headers" / d)
        dtypes: dict[str, int] = {}
        n = 0
        for v in t.values():
            dtypes[v["dtype"]] = dtypes.get(v["dtype"], 0) + 1
            p = 1
            for s in v["shape"]:
                p *= s
            n += p
        cfg = json.loads((raw / "files" / d / "config.json").read_bytes())
        cp, ct, inv = config_param_count(cfg)
        lm = "lm_head.weight" in t
        print(f"{name}: header tensors {len(t)}; dtypes {dtypes}; header params {n:,}; config-derived params {cp:,}; "
              f"config-derived tensors {ct}; lm_head.weight stored {lm}; tie_word_embeddings {cfg['tie_word_embeddings']}; "
              f"inv_freq length {inv}")
        ok = (
            n == ADDENDUM["params"][i] == cp
            and len(t) == ADDENDUM["tensors"][i] == ct
            and dtypes == {"BF16": len(t)}
            and lm == (not cfg["tie_word_embeddings"])
            and "quantization_config" not in cfg
        )
        print(f"  agrees with addendum and config: {ok}; quantization_config in config.json: "
              f"{'quantization_config' in cfg}; rope_scaling: {cfg.get('rope_scaling')}")
        fails += not ok
        b32 = 4 * n
        f32g = round(b32 / GIB, 2)
        print(f"  float32 weights {b32:,} B = {b32 / GB:.2f} GB = {b32 / GIB:.4f} GiB (addendum {ADDENDUM['f32_gib'][i]}): "
              f"{f32g == ADDENDUM['f32_gib'][i]}")
        fails += f32g != ADDENDUM["f32_gib"][i]
        print(f"  {PEAK} GiB peak cap minus float32 weights: {PEAK - b32 / GIB:+.4f} GiB; "
              f"{BATCH} GiB batch rule minus float32 weights: {BATCH - b32 / GIB:+.4f} GiB")
        print(f"  bfloat16 weights {2 * n / GIB:.4f} GiB; float32 CPU copy + MPS copy coexisting "
              f"(a possible load transient, not measured): {2 * b32 / GIB:.2f} GiB")
    n7, n9 = ADDENDUM["params"][2], ADDENDUM["params"][3]
    checks = [
        ("7B float32 under peak (GiB)", round(PEAK - 4 * n7 / GIB, 2), ADDENDUM["7B_under_peak"]),
        ("7B float32 over batch rule (GiB)", round(4 * n7 / GIB - BATCH, 2), ADDENDUM["7B_over_batch"]),
        ("9B float32 over peak (GiB)", round(4 * n9 / GIB - PEAK, 2), ADDENDUM["9B_over_peak"]),
        ("7B float32 (GB)", round(4 * n7 / GB, 2), ADDENDUM["f32_gb_7_9"][0]),
        ("9B float32 (GB)", round(4 * n9 / GB, 2), ADDENDUM["f32_gb_7_9"][1]),
    ]
    for label, mine, theirs in checks:
        print(f"{label}: auditor {mine} / addendum {theirs}: {mine == theirs}")
        fails += mine != theirs
    print(f"FAILURES: {fails}")


if __name__ == "__main__":
    main()
