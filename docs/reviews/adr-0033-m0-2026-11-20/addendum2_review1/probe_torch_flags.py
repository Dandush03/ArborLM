"""Probe of torch 2.8.0 flag APIs named by ADR-0033 addendum 2 section 3 (run-time checks).

Imports torch only (and inspects transformers source text by path, without importing it).
Loads no model, creates no model, no network. Allocates one 1-element tensor on mps to confirm the device exists.
"""
import inspect
import os
import torch

print("torch", torch.__version__, "| mps available", torch.backends.mps.is_available(), "| mps built", torch.backends.mps.is_built())
for dev in ("mps", "cpu"):
    print(f"torch.amp.is_autocast_available({dev!r}) =", torch.amp.is_autocast_available(dev))
    print(f"torch.is_autocast_enabled({dev!r}) =", torch.is_autocast_enabled(dev))
    print(f"torch.get_autocast_dtype({dev!r}) =", torch.get_autocast_dtype(dev))
print("torch.get_float32_matmul_precision() =", torch.get_float32_matmul_precision())
doc = inspect.getdoc(torch.set_float32_matmul_precision) or ""
print("set_float32_matmul_precision docstring says 'only affects one native device type: CUDA':",
      "This flag currently only affects one native device type: CUDA." in " ".join(doc.split()))
# A planted autocast context is visible to the query on mps and on cpu.
with torch.autocast(device_type="mps", dtype=torch.bfloat16):
    print("inside autocast(mps, bf16): is_autocast_enabled('mps') =", torch.is_autocast_enabled("mps"))
with torch.autocast(device_type="cpu", dtype=torch.bfloat16):
    print("inside autocast(cpu, bf16): is_autocast_enabled('cpu') =", torch.is_autocast_enabled("cpu"))
print("after contexts: mps", torch.is_autocast_enabled("mps"), "cpu", torch.is_autocast_enabled("cpu"))
print("torch.compiler.is_compiling() =", torch.compiler.is_compiling())
print("PYTORCH_ENABLE_MPS_FALLBACK in environ:", "PYTORCH_ENABLE_MPS_FALLBACK" in os.environ)
x = torch.zeros(1, dtype=torch.bfloat16, device="mps")
print("1-element bf16 tensor on mps:", x.dtype, x.device)
# Module.to(device) vs Module.to(dtype) on a float32 non-persistent buffer (the inv_freq pattern), with a toy module.
m = torch.nn.Module()
m.register_buffer("inv_freq", torch.arange(0, 8, 2, dtype=torch.int64).to(dtype=torch.float) / 8, persistent=False)
m.w = torch.nn.Parameter(torch.zeros(2, dtype=torch.bfloat16))
m.to("mps")
print("toy: after .to('mps'): buffer", m.inv_freq.dtype, m.inv_freq.device, "| param", m.w.dtype, m.w.device)
m.to(dtype=torch.bfloat16)
print("toy: after .to(dtype=bfloat16): buffer", m.inv_freq.dtype, "| named_buffers lists non-persistent:",
      [n for n, _ in m.named_buffers()], "| state_dict keys:", list(m.state_dict()))
