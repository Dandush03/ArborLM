"""Recheck probes for ADR-0033 addendum 2 draft 2. Auditor's own code.

No weights, no model, no network. Builds only the two rotary-embedding submodules from the saved config.json
files (no parameters), GenerationConfig objects, and small tensors.
Usage: python -I recheck_probe.py <source_verification raw/files dir>
"""
import json
import math
import sys
from pathlib import Path

import torch
from transformers import GenerationConfig, Glm4Config, Qwen2Config
from transformers.models.glm4.modeling_glm4 import Glm4RotaryEmbedding
from transformers.models.qwen2.modeling_qwen2 import Qwen2RotaryEmbedding

raw = Path(sys.argv[1])
MODELS = [("Qwen_Qwen2.5-0.5B-Instruct", Qwen2Config, Qwen2RotaryEmbedding),
          ("Qwen_Qwen2.5-1.5B-Instruct", Qwen2Config, Qwen2RotaryEmbedding),
          ("Qwen_Qwen2.5-7B-Instruct", Qwen2Config, Qwen2RotaryEmbedding),
          ("zai-org_GLM-4-9B-0414", Glm4Config, Glm4RotaryEmbedding)]


def formula(cfg, device):
    # The draft's specified recomputation: the library's formula, modeling_rope_utils.py:124-131.
    base = cfg.rope_theta
    prf = getattr(cfg, "partial_rotary_factor", 1.0)
    hd = getattr(cfg, "head_dim", None) or cfg.hidden_size // cfg.num_attention_heads
    dim = int(hd * prf)
    return 1.0 / (base ** (torch.arange(0, dim, 2, dtype=torch.int64).to(device=device, dtype=torch.float) / dim))


print("== 1. inv_freq: library construction vs the draft's recomputation")
for d, C, E in MODELS:
    cfg = C(**{k: v for k, v in json.loads((raw / d / "config.json").read_bytes()).items()})
    old = torch.get_default_dtype()
    torch.set_default_dtype(torch.bfloat16)  # as from_pretrained does during construction (modeling_utils.py:1287)
    try:
        emb = E(config=cfg)
    finally:
        torch.set_default_dtype(old)
    lib = emb.inv_freq
    names = [n for n, _ in emb.named_buffers()]
    cpu = formula(cfg, "cpu")
    mps = formula(cfg, "mps").cpu()
    moved = lib.to("mps").cpu()
    print(f"{d}: buffers {names}; dtype {lib.dtype}; device {lib.device}; shape {list(lib.shape)}; "
          f"bitwise == CPU recompute: {torch.equal(lib, cpu)}; after .to('mps') and back bitwise == CPU recompute: "
          f"{torch.equal(moved, cpu)}; MPS recompute bitwise == CPU recompute: {torch.equal(mps, cpu)} "
          f"(max abs diff {(mps - cpu).abs().max().item():.3e}); bf16 round trip bitwise == : "
          f"{torch.equal(lib.to(torch.bfloat16).float(), cpu)}")

print("== 2. bfloat16 spacing (ulp) by magnitude; ulp(x) = 2^(floor(log2|x|) - 7)")
for x in [1.0, 4.0, 8.0, 15.99, 16.0, 20.0, 31.99, 32.0, 50.0, 64.0]:
    t = torch.tensor(x, dtype=torch.bfloat16)
    nxt = torch.nextafter(t.float(), torch.tensor(1e9)).to(torch.bfloat16)  # not valid for bf16 spacing; use explicit
    e = math.floor(math.log2(abs(x)))
    ulp = 2.0 ** (e - 7)
    # measured spacing: smallest bf16 above t
    b = t.view(torch.int16) + 1
    up = b.view(torch.bfloat16).float().item()
    print(f"|x|={x}: bf16(x)={t.float().item()}, next bf16 up={up}, measured spacing={up - t.float().item()}, "
          f"formula ulp={ulp}, two ulp={2 * ulp}")

print("== 3. generation keywords in the installed GenerationConfig")
g = GenerationConfig(do_sample=False, num_beams=1, max_new_tokens=64, disable_compile=True)
print("scored-like config: disable_compile", g.disable_compile, "| min_new_tokens", g.min_new_tokens,
      "| min_length", g.min_length, "| suppress_tokens", g.suppress_tokens)
s = GenerationConfig(do_sample=False, num_beams=1, max_new_tokens=1024, min_new_tokens=1024, disable_compile=True,
                     eos_token_id=[151645, 151643])
print("sizing-like config: min_new_tokens", s.min_new_tokens, "max_new_tokens", s.max_new_tokens,
      "| scored-like config unchanged:", g.min_new_tokens is None)
