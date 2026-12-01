"""Size of the rotary-angle error if the float32 inv_freq buffer were cast to bfloat16 (e.g. by model.to(dtype=bfloat16)).

Reproduces modeling_rope_utils.py:131 (default rope) in float64 and float32, then rounds the float32 value to bfloat16.
Torch tensor arithmetic only; no model is built or loaded. Positions up to 2,048 + 1,024 = 3,072 (ADR-0033 section 7 caps).
"""
import torch

CASES = [  # (label, head_dim * partial_rotary_factor, rope_theta) from the four config.json files
    ("Qwen2.5-0.5B (head_dim 64, theta 1e6)", 64, 1_000_000.0),
    ("Qwen2.5-1.5B/7B (head_dim 128, theta 1e6)", 128, 1_000_000.0),
    ("GLM-4-9B-0414 (rotary dim 64 of 128, theta 1e4)", 64, 10_000.0),
]
pos = torch.arange(0, 3072, dtype=torch.float64)
for label, dim, base in CASES:
    inv32 = 1.0 / (base ** (torch.arange(0, dim, 2, dtype=torch.int64).to(dtype=torch.float) / dim))
    inv64 = inv32.double()
    invbf = inv32.to(torch.bfloat16).double()
    rel = ((invbf - inv64).abs() / inv64).max().item()
    ang = (pos[:, None] * (invbf - inv64)[None, :]).abs()
    print(f"{label}: inv_freq length {inv32.numel()}; max relative error of bf16 inv_freq {rel:.2e}; "
          f"max rotary angle error over positions < 3072: {ang.max().item():.3f} rad; at position 2047: "
          f"{ang[2047].max().item():.3f} rad")
