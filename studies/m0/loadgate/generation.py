# ruff: noqa: E501
"""One guarded greedy generation at batch size B, with the observations addendum 2 section 3.3 requires.

* The forward hook on the model observes `outputs.logits` (generate() never hands it to the caller):
  its dtype and device, which must be the model's dtype of record on the model's device; the dtype of
  the key-value cache tensors; and, optionally, each step's last-position row as float32 on the CPU
  (a bfloat16 to float32 widening is exact, so this is the row `generate()` takes its greedy choice from
  and the "raw logits before any processor" of the numerical check).
* The generated ids must be torch.int64.
* The call runs under `scored_call_guard` (dtype_gate.py) with an explicit configuration and
  `use_model_defaults=False`.
* A stopping criterion raises when the step's deadline passes (it never stops generation otherwise)
  and, for sizing, when the process footprint exceeds the hard cap.
Self-checked code only. No text is decoded here.
"""

from __future__ import annotations

from typing import Any

import torch

from .common import Deadline, DeadlineExceeded, GateRefusal
from .dtype_gate import scored_call_guard


def cache_dtype_info(cache: Any) -> dict[str, Any]:
    """dtype of the key-value cache tensors (4.57.1: DynamicCache.layers[i].keys / values)."""
    info: dict[str, Any] = {"class": type(cache).__name__ if cache is not None else None}
    try:
        layers = getattr(cache, "layers", None)
        if layers:
            info["keys_dtype"] = str(layers[0].keys.dtype)
            info["values_dtype"] = str(layers[0].values.dtype)
            info["source"] = "cache.layers[0]"
            return info
        kc = getattr(cache, "key_cache", None)
        if kc:
            info["keys_dtype"] = str(kc[0].dtype)
            info["values_dtype"] = str(cache.value_cache[0].dtype)
            info["source"] = "cache.key_cache[0]"
            return info
    except Exception as exc:  # recorded, and the caller refuses on a missing dtype
        info["error"] = repr(exc)
    info.setdefault("keys_dtype", None)
    return info


class LogitsRecorder:
    """Forward hook on the model. `keep_rows` keeps every step's last-position row (float32, CPU)."""

    def __init__(self, *, keep_rows: bool) -> None:
        self.keep_rows = keep_rows
        self.rows: list[torch.Tensor] = []
        self.steps: list[dict[str, Any]] = []
        self.first: dict[str, Any] | None = None
        self._handle: Any = None

    def _hook(self, module: Any, args: Any, output: Any) -> None:
        logits = output.logits
        if self.first is None:
            self.first = {
                "logits_dtype": str(logits.dtype),
                "logits_device": str(logits.device),
                "logits_shape": list(logits.shape),
                "cache": cache_dtype_info(getattr(output, "past_key_values", None)),
            }
        if self.keep_rows:
            row = logits[0, -1].detach().to("cpu", torch.float32)
            finite = bool(torch.isfinite(row).all().item())
            self.rows.append(row)
            self.steps.append(
                {
                    "finite": finite,
                    "max": float(row.max().item()) if finite else None,
                    "argmax": int(row.argmax().item()) if finite else None,
                }
            )

    def __enter__(self) -> LogitsRecorder:
        return self

    def attach(self, model: Any) -> LogitsRecorder:
        self._handle = model.register_forward_hook(self._hook)
        return self

    def detach(self) -> None:
        if self._handle is not None:
            self._handle.remove()
            self._handle = None

    def __exit__(self, *exc: Any) -> None:
        self.detach()


def deadline_criteria(deadline: Deadline | None, footprint_cap_bytes: int | None, watch: dict[str, Any]) -> Any:
    """A StoppingCriteria that never stops generation: it raises DeadlineExceeded at the deadline and
    GateRefusal(MEMORY_HARD_CAP) if the footprint now exceeds the cap; `watch` collects the step-wise peak."""
    from transformers import StoppingCriteria

    from .memory import phys_footprint_current

    class _Watch(StoppingCriteria):  # type: ignore[misc]
        def __call__(self, input_ids: Any, scores: Any, **kwargs: Any) -> Any:
            if deadline is not None:
                deadline.check()
            if footprint_cap_bytes is not None:
                now = phys_footprint_current()
                watch["steps"] = watch.get("steps", 0) + 1
                watch["current_peak_bytes"] = max(watch.get("current_peak_bytes", 0), now)
                if now > footprint_cap_bytes:
                    raise GateRefusal(
                        "MEMORY_HARD_CAP", "the process footprint exceeded the cap during generation",
                        {"footprint_bytes": now, "cap_bytes": footprint_cap_bytes},
                    )
            return torch.zeros(input_ids.shape[0], dtype=torch.bool, device=input_ids.device)

    from transformers import StoppingCriteriaList

    return StoppingCriteriaList([_Watch()])


def generate_guarded(
    model: Any,
    spec: dict[str, Any],
    gen_cfg: Any,
    *,
    kind: str,
    prompt_ids: list[int],
    batch_size: int,
    device_kind: str,
    expected_logits_dtype: str,
    max_new_tokens: int,
    frozen_sha256: str,
    keep_rows: bool,
    deadline: Deadline | None,
    footprint_cap_bytes: int | None = None,
) -> dict[str, Any]:
    """Run one generation (batch of identical prompts, no padding). Returns observations and ids.

    Raises GateRefusal on a guard failure or a dtype finding; DeadlineExceeded at the deadline.
    """
    input_ids = torch.tensor([prompt_ids] * batch_size, dtype=torch.int64, device=device_kind)
    attention_mask = torch.ones_like(input_ids)
    watch: dict[str, Any] = {}
    criteria = deadline_criteria(deadline, footprint_cap_bytes, watch)
    recorder = LogitsRecorder(keep_rows=keep_rows)
    with recorder.attach(model), torch.no_grad():
        with scored_call_guard(
            model, gen_cfg, spec, max_new_tokens=max_new_tokens, frozen_sha256=frozen_sha256, kind=kind
        ) as guard:
            out = model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                generation_config=gen_cfg,
                use_model_defaults=False,
                stopping_criteria=criteria,
            )
    findings = []
    first = recorder.first or {}
    if first.get("logits_dtype") != expected_logits_dtype:
        findings.append(f"outputs.logits dtype {first.get('logits_dtype')} != {expected_logits_dtype}")
    if not str(first.get("logits_device", "")).startswith(device_kind):
        findings.append(f"outputs.logits device {first.get('logits_device')} is not {device_kind}")
    cache_keys_dtype = first.get("cache", {}).get("keys_dtype")
    if cache_keys_dtype != expected_logits_dtype:
        findings.append(f"key-value cache dtype {cache_keys_dtype} != {expected_logits_dtype} (expected the model dtype)")
    if out.dtype != torch.int64:
        findings.append(f"generated ids dtype {out.dtype} is not torch.int64")
    if findings:
        raise GateRefusal("FIRST_BATCH_DTYPE", "; ".join(findings), {"findings": findings, "first": first})
    new_ids = out[:, input_ids.shape[1]:].cpu().tolist()
    return {
        "new_ids": new_ids,
        "first_forward": first,
        "guard": guard.observed,
        "generated_dtype": str(out.dtype),
        "rows": recorder.rows,
        "steps": recorder.steps,
        "watch": watch,
        "n_forward_hook_calls": len(recorder.rows) if keep_rows else None,
    }


__all__ = ["DeadlineExceeded", "generate_guarded", "LogitsRecorder", "cache_dtype_info", "deadline_criteria"]
