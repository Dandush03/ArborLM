# ruff: noqa: E501
"""G-DTYPE-M0 (addendum 2 section 3.2) and the run-time checks of section 3.3.

`run_dtype_gate` reads dtype, device and shape from the tensor objects (never from config.json, a
safetensors header, a `dtype` argument or `model.dtype`). It never raises on a refusal: it returns a
result with `passed` false and the list of failures; the caller decides the exit. Every refusal is
ENGINEERING STOP (PRECISION GATE) and its table is kept in the record.

`scored_call_guard` is the check every scored generation call must pass (section 3.3): the effective
generation configuration has `min_new_tokens` unset and `min_length == 0`, equals the frozen scored
configuration by hash, is greedy with every sampling parameter neutralised, and the logits processors
the library actually builds for the call are exactly those the scored configuration implies (none).
How that last point is verified: during the call the model's `_get_logits_processor` (the library's
own function, called once per `generate()` at transformers/generation/utils.py:2543 in 4.57.1) is
wrapped by a recorder that returns its result unchanged; the class names of the list it returned
and the exact configuration object it received are checked against the kind of call.

Self-checked code only. `transformers` is imported inside functions.
"""

from __future__ import annotations

import inspect
import os
import re
from collections import Counter
from pathlib import Path
from typing import Any

import torch

from .common import GateRefusal, header_facts, sha256_json
from .genconfig import (
    EXPECTED_PROCESSORS,
    config_to_dict,
    fingerprint,
    neutral_violations,
)

_FLOAT32_NAME = "torch.float32"


# --------------------------------------------------------------------------------------- the table


def build_table(model: Any) -> list[dict[str, Any]]:
    """One row per parameter and per buffer (named_buffers lists non-persistent buffers too)."""
    rows = []
    for name, p in model.named_parameters():
        rows.append(
            {
                "kind": "parameter",
                "name": name,
                "shape": list(p.shape),
                "dtype": str(p.dtype),
                "device": str(p.device),
            }
        )
    for name, b in model.named_buffers():
        rows.append(
            {
                "kind": "buffer",
                "name": name,
                "shape": list(b.shape),
                "dtype": str(b.dtype),
                "device": str(b.device),
            }
        )
    rows.sort(key=lambda r: (r["name"], r["kind"]))
    return rows


def table_sha256(rows: list[dict[str, Any]]) -> str:
    return sha256_json(rows)


# ------------------------------------------------------------------------ the inv_freq recomputation


def library_inv_freq_formula_location() -> dict[str, Any]:
    """file:line of the library's formula `inv_freq = 1.0 / (base ** ...)` (addendum: 124-131)."""
    from transformers import modeling_rope_utils as mru

    path = inspect.getsourcefile(mru._compute_default_rope_parameters) or ""
    start = inspect.getsourcelines(mru._compute_default_rope_parameters)[1]
    lines = inspect.getsourcelines(mru._compute_default_rope_parameters)[0]
    hit = None
    for i, line in enumerate(lines):
        if re.search(r"inv_freq\s*=\s*1\.0\s*/\s*\(base", line):
            hit = start + i
            break
    return {"file": path, "function_first_line": start, "formula_line": hit}


def recompute_inv_freq(config: Any) -> torch.Tensor:
    """The library's formula, transcribed from transformers/modeling_rope_utils.py:124-131 (4.57.1),
    evaluated ON CPU in float32. The result is cross-checked against the library's own function."""
    base = config.rope_theta
    partial_rotary_factor = getattr(config, "partial_rotary_factor", 1.0)
    head_dim = getattr(config, "head_dim", None) or config.hidden_size // config.num_attention_heads
    dim = int(head_dim * partial_rotary_factor)
    inv_freq = 1.0 / (
        base ** (torch.arange(0, dim, 2, dtype=torch.int64).to(device="cpu", dtype=torch.float) / dim)
    )
    return inv_freq


def library_inv_freq(config: Any) -> torch.Tensor:
    from transformers.modeling_rope_utils import ROPE_INIT_FUNCTIONS

    inv_freq, _attention_factor = ROPE_INIT_FUNCTIONS["default"](config, device=None)
    return inv_freq


def bits_equal(a: torch.Tensor, b: torch.Tensor) -> bool:
    """Bit-for-bit equality of two float32 CPU tensors of equal shape."""
    if a.dtype != torch.float32 or b.dtype != torch.float32 or a.shape != b.shape:
        return False
    return bool(torch.equal(a.contiguous().view(torch.int32), b.contiguous().view(torch.int32)))


# ------------------------------------------------------------------------------------ run-time state


def autocast_state() -> dict[str, bool]:
    return {
        "mps": bool(torch.is_autocast_enabled("mps")),
        "cpu": bool(torch.is_autocast_enabled("cpu")),
    }


def assert_autocast_off(where: str) -> dict[str, bool]:
    state = autocast_state()
    if state["mps"] or state["cpu"]:
        raise GateRefusal("AUTOCAST_ON", f"autocast is enabled {where}: {state}", {"state": state})
    return state


def census(model: Any) -> dict[str, int]:
    return dict(sorted(Counter(type(m).__name__ for m in model.modules()).items()))


def _dtype_from_name(name: str) -> torch.dtype:
    return getattr(torch, name)


def run_dtype_gate(
    model: Any,
    spec: dict[str, Any],
    config: dict[str, Any],
    *,
    device_kind: str,
    model_dir: Path | str | None = None,
    scored_config: Any = None,
    sizing_config: Any = None,
) -> dict[str, Any]:
    """Run G-DTYPE-M0 on a loaded model. `device_kind` is 'mps' (system) or 'cpu' (reference).

    Returns {"passed": bool, "failures": [...], "table": [...], "table_sha256": ..., ...}.
    """
    failures: list[dict[str, Any]] = []

    def fail(code: str, message: str, **detail: Any) -> None:
        failures.append({"code": code, "message": message, "detail": detail})

    stack = config["stack"]
    admitted = stack["admitted_dtypes"]
    expected_dtype_name = spec["dtype_of_record"] if device_kind == "mps" else spec["cpu_reference_dtype"]
    if expected_dtype_name not in admitted:
        fail("DTYPE_NOT_ADMITTED", f"{expected_dtype_name} is not in the admitted set {admitted}")
    expected_dtype = _dtype_from_name(expected_dtype_name)
    expected_dtype_str = str(expected_dtype)
    device_key = "device_system" if device_kind == "mps" else "device_cpu_reference"

    # 1. Enumerate (tensor objects only).
    table = build_table(model)
    digest = table_sha256(table)
    dtype_counts = dict(sorted(Counter(r["dtype"] for r in table).items()))
    params = [r for r in table if r["kind"] == "parameter"]
    buffers = [r for r in table if r["kind"] == "buffer"]

    # 2. Parameters: exactly the expected dtype, on the device; none may be an exception.
    exception_names = {e["name"] for e in spec["allowed_dtype_exceptions"]}
    for r in params:
        if r["dtype"] != expected_dtype_str:
            fail("PARAM_DTYPE", f"{r['name']} is {r['dtype']}, not {expected_dtype_str}", row=r)
        if not r["device"].startswith(device_kind):
            fail("PARAM_DEVICE", f"{r['name']} is on {r['device']}, not {device_kind}", row=r)
        if r["name"] in exception_names:
            fail("PARAM_IS_EXCEPTION", f"{r['name']} is a parameter; no parameter may be an exception", row=r)

    # 3. The closed exception list: exact dtype, device, shape, and bits.
    exception_results = []
    listed = {e["name"]: e for e in spec["allowed_dtype_exceptions"]}
    for r in buffers:
        if r["name"] not in listed:
            fail("BUFFER_NOT_LISTED", f"buffer {r['name']} ({r['dtype']}) is not on the exception list", row=r)
    live_buffers = dict(model.named_buffers())
    location = library_inv_freq_formula_location()
    for name, e in listed.items():
        res: dict[str, Any] = {"name": name, "expected": dict(e)}
        buf = live_buffers.get(name)
        if buf is None:
            fail("LISTED_BUFFER_ABSENT", f"listed buffer {name} is absent")
            res["present"] = False
            exception_results.append(res)
            continue
        res["present"] = True
        ok_meta = True
        if str(buf.dtype) != e["dtype"]:
            fail("LISTED_DTYPE", f"{name} is {buf.dtype}, listed {e['dtype']}")
            ok_meta = False
        if buf.device.type != e[device_key]:
            fail("LISTED_DEVICE", f"{name} is on {buf.device}, listed {e[device_key]}")
            ok_meta = False
        if list(buf.shape) != list(e["shape"]):
            fail("LISTED_SHAPE", f"{name} has shape {list(buf.shape)}, listed {list(e['shape'])}")
            ok_meta = False
        res["dtype_device_shape_exact"] = ok_meta
        if ok_meta and name.endswith("rotary_emb.inv_freq"):
            cfg = model.config
            rope_scaling = getattr(cfg, "rope_scaling", None)
            rope_type = None
            if isinstance(rope_scaling, dict):
                rope_type = rope_scaling.get("rope_type", rope_scaling.get("type"))
            if rope_scaling is not None and rope_type not in (None, "default"):
                fail("ROPE_TYPE", f"rope_scaling type {rope_type!r} is not the default formula")
            expected = recompute_inv_freq(cfg)
            from_library = library_inv_freq(cfg)
            actual = buf.detach().to("cpu")  # a device move only; no dtype argument
            same_as_library = bits_equal(expected, from_library)
            equal = bits_equal(expected, actual)
            res["recomputed_on_cpu_in_float32"] = True
            res["transcription_equals_library_function_bit_for_bit"] = same_as_library
            res["equal_bit_for_bit_to_recomputation"] = equal
            res["formula_location"] = location
            if not same_as_library:
                fail(
                    "FORMULA_TRANSCRIPTION",
                    "the transcribed formula differs from the library's own function (gate defect)",
                )
            if not equal:
                diff = max(abs(a - b) for a, b in zip(actual.tolist(), expected.tolist(), strict=False))
                fail("INV_FREQ_VALUE", f"{name} is not bit-for-bit the float32 recomputation", max_abs_diff=diff)
        elif ok_meta:
            fail("NO_VALUE_TEST", f"no value test exists for listed buffer {name}")
        exception_results.append(res)

    # 4. Compare with the safetensors headers on disk and with the recorded facts.
    header_report: dict[str, Any] = {"compared": False}
    if model_dir is not None:
        facts = header_facts(model_dir)
        header_report = {
            "compared": True,
            "tensor_count": facts["tensor_count"],
            "parameter_count": facts["parameter_count"],
            "dtype_counts": facts["dtype_counts"],
            "listing_sha256": facts["listing_sha256"],
            "index_matches_headers": facts["index_matches_headers"],
        }
        if facts["parameter_count"] != spec["header_parameter_count"]:
            fail("HEADER_RECORDED_PARAMS", "header parameter count differs from the recorded one",
                 disk=facts["parameter_count"], recorded=spec["header_parameter_count"])
        if facts["tensor_count"] != spec["header_tensor_count"]:
            fail("HEADER_RECORDED_TENSORS", "header tensor count differs from the recorded one",
                 disk=facts["tensor_count"], recorded=spec["header_tensor_count"])
        if facts["listing_sha256"] != spec["header_listing_sha256"]:
            fail("HEADER_RECORDED_LISTING", "header listing hash differs from the recorded one",
                 disk=facts["listing_sha256"], recorded=spec["header_listing_sha256"])
        if facts["index_matches_headers"] is False:
            fail("HEADER_INDEX", "model.safetensors.index.json disagrees with the shard headers")
        if set(facts["dtype_counts"]) != {"BF16"}:
            fail("HEADER_NOT_BF16", "a stored tensor is not BF16", counts=facts["dtype_counts"])
        model_total = sum(_numel(r["shape"]) for r in params)
        header_report["model_parameter_total"] = model_total
        header_report["model_parameter_tensors"] = len(params)
        if model_total != facts["parameter_count"]:
            fail("PARAM_COUNT", "model parameter count differs from the headers",
                 model=model_total, headers=facts["parameter_count"])
        if len(params) != facts["tensor_count"]:
            fail("TENSOR_COUNT", "model parameter tensor count differs from the headers",
                 model=len(params), headers=facts["tensor_count"])
        model_names = {r["name"]: r["shape"] for r in params}
        for n, info in facts["tensors"].items():
            if n not in model_names:
                fail("HEADER_NAME_MISSING_IN_MODEL", f"{n} is in the headers and not in the model")
            elif model_names[n] != info["shape"]:
                fail("HEADER_SHAPE", f"{n}: model {model_names[n]} vs header {info['shape']}")
        for n in model_names:
            if n not in facts["tensors"]:
                fail("MODEL_NAME_MISSING_IN_HEADERS", f"{n} is in the model and not in the headers")
    else:
        fail("NO_HEADER_COMPARISON", "no model directory was given for the header comparison")

    # The tie, by identity.
    tied = model.lm_head.weight is model.model.embed_tokens.weight
    if tied != bool(spec["tied_output_head"]):
        fail("TIE", "tie by identity differs from the configuration", tied=tied, expected=spec["tied_output_head"])

    # 5. Library state at run time.
    state: dict[str, Any] = {}
    state["hf_quantizer_is_none"] = getattr(model, "hf_quantizer", None) is None
    if not state["hf_quantizer_is_none"]:
        fail("QUANTIZER", "model.hf_quantizer is not None")
    state["quantization_config_in_loaded_config"] = getattr(model.config, "quantization_config", None) is not None
    if state["quantization_config_in_loaded_config"]:
        fail("QUANTIZATION_CONFIG", "the loaded configuration has a quantization_config")
    state["attn_implementation"] = model.config._attn_implementation
    if state["attn_implementation"] != spec["attn_implementation"]:
        fail("ATTN_IMPLEMENTATION",
             f"{state['attn_implementation']!r} != {spec['attn_implementation']!r}")
    counts = census(model)
    allowed = set(spec["census_allowed"])
    state["census"] = counts
    for cls_name in counts:
        if cls_name not in allowed:
            fail("CENSUS", f"module class {cls_name} is not in the closed census list", count=counts[cls_name])
    layers = [n for n in counts if n.endswith("DecoderLayer")]
    if len(layers) != 1 or counts[layers[0]] != model.config.num_hidden_layers:
        fail("CENSUS_LAYERS", "decoder layer count differs from num_hidden_layers", counts=counts)
    # Autocast and flags.
    state["autocast"] = autocast_state()
    if state["autocast"]["mps"] or state["autocast"]["cpu"]:
        fail("AUTOCAST_ON", "autocast is enabled", state=state["autocast"])
    state["float32_matmul_precision"] = torch.get_float32_matmul_precision()
    state["float32_matmul_precision_note"] = (
        "recorded for completeness; NOT evidence on MPS or CPU (torch/__init__.py docstring: "
        "the flag only affects CUDA) and never applied to bfloat16 products"
    )
    if state["float32_matmul_precision"] != stack["float32_matmul_precision"]:
        fail("MATMUL_PRECISION", f"{state['float32_matmul_precision']} != {stack['float32_matmul_precision']}")
    state["torch_compiler_is_compiling"] = bool(torch.compiler.is_compiling())
    if state["torch_compiler_is_compiling"]:
        fail("COMPILING", "torch.compiler.is_compiling() is true")
    state["PYTORCH_ENABLE_MPS_FALLBACK"] = os.environ.get("PYTORCH_ENABLE_MPS_FALLBACK")
    if state["PYTORCH_ENABLE_MPS_FALLBACK"] is not None:
        fail("MPS_FALLBACK_ENV", "PYTORCH_ENABLE_MPS_FALLBACK is set")
    for label, cfg in (("scored", scored_config), ("sizing", sizing_config)):
        if cfg is not None:
            state[f"{label}_generation_config_disable_compile"] = cfg.disable_compile
            if cfg.disable_compile is not True:
                fail("DISABLE_COMPILE", f"the {label} generation configuration does not set disable_compile=True")
    state["model_dtype_property_info_only"] = str(model.dtype)
    state["model_training_flag"] = bool(model.training)

    return {
        "passed": not failures,
        "failures": failures,
        "device_kind": device_kind,
        "expected_parameter_dtype": expected_dtype_str,
        "table": table,
        "table_sha256": digest,
        "dtype_counts": dtype_counts,
        "parameter_tensor_count": len(params),
        "parameter_total": sum(_numel(r["shape"]) for r in params),
        "exception_results": exception_results,
        "headers": header_report,
        "library_state": state,
    }


def _numel(shape: list[int]) -> int:
    n = 1
    for d in shape:
        n *= d
    return n


# ----------------------------------------------------------------------------- the scored-call guard


class ScoredCallGuard:
    """Context manager around one generation call. See the module docstring.

    kind 'scored': min_new_tokens None, min_length 0, fingerprint == frozen, greedy, no processors.
    kind 'sizing': min_new_tokens == max_new_tokens, same fingerprint without the min keys, and the
    processors are exactly the two minimum-length processors. A sizing configuration passed with
    kind 'scored' is refused, and the reverse.
    """

    def __init__(
        self,
        model: Any,
        gen_cfg: Any,
        spec: dict[str, Any],
        *,
        kind: str,
        max_new_tokens: int,
        frozen_sha256: str,
    ) -> None:
        if kind not in EXPECTED_PROCESSORS:
            raise ValueError(f"unknown kind {kind!r}")
        self.model = model
        self.gen_cfg = gen_cfg
        self.spec = spec
        self.kind = kind
        self.max_new_tokens = int(max_new_tokens)
        self.frozen_sha256 = frozen_sha256
        self.observed: dict[str, Any] = {"kind": kind, "spy_calls": 0}
        self._installed = False

    # -- the checks on a configuration object
    def check_config(self, cfg: Any, *, input_length: int | None, stage: str) -> dict[str, Any]:
        d = config_to_dict(cfg)
        problems: list[str] = []
        if self.kind == "scored":
            if d.get("min_new_tokens") is not None:
                problems.append(f"min_new_tokens is {d.get('min_new_tokens')!r}, not unset")
            if d.get("min_length") != 0:
                problems.append(f"min_length is {d.get('min_length')!r}, not 0")
        else:
            if d.get("min_new_tokens") != self.max_new_tokens:
                problems.append("sizing: min_new_tokens is not equal to max_new_tokens")
            if input_length is not None and d.get("min_length") != self.max_new_tokens + input_length:
                problems.append("sizing: min_length is not min_new_tokens + input length")
        fp = fingerprint(cfg, kind=self.kind)
        if fp != self.frozen_sha256:
            problems.append(f"fingerprint {fp} differs from the frozen {self.frozen_sha256}")
        problems.extend(f"not neutral: {v}" for v in neutral_violations(cfg))
        if d.get("max_new_tokens") != self.max_new_tokens:
            problems.append(f"max_new_tokens {d.get('max_new_tokens')!r} != {self.max_new_tokens}")
        if input_length is not None and d.get("max_length") != self.max_new_tokens + input_length:
            problems.append("max_length is not max_new_tokens + input length")
        if d.get("eos_token_id") != [int(i) for i in self.spec["eos_token_ids"]]:
            problems.append(f"eos_token_id {d.get('eos_token_id')!r} is not the model's listed ids")
        if "pad_token_id" in self.spec and d.get("pad_token_id") != int(self.spec["pad_token_id"]):
            problems.append("pad_token_id differs from the model's listed id")
        if "bos_token_id" in self.spec and d.get("bos_token_id") != int(self.spec["bos_token_id"]):
            problems.append("bos_token_id differs from the model's listed id")
        if problems:
            raise GateRefusal(
                "SCORED_CALL_GUARD" if self.kind == "scored" else "SIZING_CALL_GUARD",
                f"{stage}: " + "; ".join(problems),
                {"problems": problems, "kind": self.kind},
            )
        return {"fingerprint": fp, "min_new_tokens": d.get("min_new_tokens"), "min_length": d.get("min_length")}

    def __enter__(self) -> ScoredCallGuard:
        self.observed["autocast_before"] = assert_autocast_off("before the call")
        self.observed["torch_compiler_is_compiling"] = bool(torch.compiler.is_compiling())
        effective, _ = self.model._prepare_generation_config(self.gen_cfg, use_model_defaults=False)
        self.observed["pre_call"] = self.check_config(effective, input_length=None, stage="effective (pre-call)")
        guard = self
        original = self.model._get_logits_processor

        def spy(*args: Any, **kwargs: Any) -> Any:
            result = original(*args, **kwargs)
            cfg = kwargs.get("generation_config", args[0] if args else None)
            input_length = kwargs.get("input_ids_seq_length")
            guard.observed["spy_calls"] += 1
            guard.observed["in_call"] = guard.check_config(cfg, input_length=input_length, stage="in call")
            names = [type(p).__name__ for p in result]
            guard.observed["logits_processors"] = names
            if names != EXPECTED_PROCESSORS[guard.kind]:
                raise GateRefusal(
                    "LOGITS_PROCESSORS",
                    f"processors {names} differ from the expected {EXPECTED_PROCESSORS[guard.kind]}",
                    {"processors": names},
                )
            return result

        self.model.__dict__["_get_logits_processor"] = spy
        self._installed = True
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self._installed:
            self.model.__dict__.pop("_get_logits_processor", None)
            self._installed = False
        if exc_type is None:
            self.observed["autocast_after"] = assert_autocast_off("after the call")
            if self.observed["spy_calls"] < 1:
                raise GateRefusal("GUARD_NOT_REACHED", "the library never built its logits processors")


def scored_call_guard(
    model: Any,
    gen_cfg: Any,
    spec: dict[str, Any],
    *,
    max_new_tokens: int,
    frozen_sha256: str,
    kind: str = "scored",
) -> ScoredCallGuard:
    """The check every scored generation call must pass. Use as `with scored_call_guard(...) as g:`
    around the `generate()` call, passing `generation_config=gen_cfg, use_model_defaults=False`."""
    return ScoredCallGuard(
        model, gen_cfg, spec, kind=kind, max_new_tokens=max_new_tokens, frozen_sha256=frozen_sha256
    )
