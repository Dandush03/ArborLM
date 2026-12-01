# ruff: noqa: E501
"""The numerical check of ADR-0033 section 7 with the pass criterion of addendum 2 section 8 (4)(d),
copied in the checker's words:

    For each model and each of the 32 fixed prompts, generate greedily 64 new tokens at batch size 1
    on the system (MPS, bfloat16) and on the CPU reference. If the two token sequences are identical,
    the prompt passes. Otherwise let k be the first position where they differ, t the token chosen on
    MPS, and r the CPU reference's raw logits at position k (the row of `outputs.logits` that produced
    its token k, before any logits processor, read as float32). The prompt passes if and only if
    max(r) - r[t] <= 2u, where u = 2^(floor(log2|max(r)|) - 7) is computed on the float32 value max(r)
    (u = 2^-133 if max(r) = 0). Positions after k are not compared. A non-finite logit on either side
    fails. A model passes only if all 32 prompts pass. For every prompt, record k, t, the reference's
    argmax, max(r) - r[t], u and the number of tokens compared. A failure returns to the human lead.

Units: one (model, prompt, device) is one unit with its own closed record
`<out>/<model>/numerical/<prompt id>.<device>.json`, written once and never overwritten, so a run can
be continued. The CPU unit reads the MPS unit's record of the same prompt (the MPS side runs first):
it needs the MPS token t at k. Positions are 0-based indices into the new tokens. Self-checked code only.
"""

from __future__ import annotations

import json
import math
import struct
from pathlib import Path
from typing import Any

from .common import (
    Deadline,
    DeadlineExceeded,
    GateRefusal,
    sha256_bytes,
    sha256_json,
    write_record_exclusive,
)

TWO_U_UNITS = 2  # the number is the human lead's (decision 4); the configuration holds it


def u_of(max_r: float) -> float:
    """u = 2^(floor(log2|max_r|) - 7); u = 2^-133 if max_r = 0. Exact: frexp, no logarithm."""
    if max_r == 0.0:
        return math.ldexp(1.0, -133)
    _mantissa, exponent = math.frexp(abs(max_r))  # abs = m * 2^e with 0.5 <= m < 1: floor(log2) = e - 1
    return math.ldexp(1.0, (exponent - 1) - 7)


def first_difference_verdict(r: list[float], t: int, units: int = TWO_U_UNITS) -> dict[str, Any]:
    """The criterion at the first differing position. `r` are the float32 values of the reference row,
    as Python floats (an exact widening); `t` is the token the system chose."""
    out: dict[str, Any] = {"t": t, "vocab": len(r)}
    if not 0 <= t < len(r):
        out.update(passed=False, reason="TOKEN_OUT_OF_RANGE")
        return out
    if not all(math.isfinite(x) for x in r):
        out.update(passed=False, reason="NONFINITE_REFERENCE_ROW")
        return out
    max_r = max(r)
    argmax = r.index(max_r)
    diff = max_r - r[t]
    u = u_of(max_r)
    out.update(
        reference_argmax=argmax,
        max_r=max_r,
        r_t=r[t],
        max_r_minus_r_t=diff,
        u=u,
        threshold=units * u,
        passed=bool(diff <= units * u),
        reason=None if diff <= units * u else "LOGIT_GAP_ABOVE_2U",
    )
    return out


def compare_prompt(
    mps_ids: list[int],
    cpu_ids: list[int],
    *,
    mps_nonfinite_steps: list[int],
    cpu_nonfinite_steps: list[int],
    cpu_row_at: Any,
    units: int = TWO_U_UNITS,
) -> dict[str, Any]:
    """The verdict for one prompt. `cpu_row_at(k)` returns the CPU reference's row at position k."""
    verdict: dict[str, Any] = {
        "mps_length": len(mps_ids),
        "cpu_length": len(cpu_ids),
        "mps_nonfinite_steps": list(mps_nonfinite_steps),
        "cpu_nonfinite_steps": list(cpu_nonfinite_steps),
    }
    n = min(len(mps_ids), len(cpu_ids))
    k = next((i for i in range(n) if mps_ids[i] != cpu_ids[i]), None)
    if k is None and len(mps_ids) != len(cpu_ids):
        verdict.update(identical=False, k=n, passed=False, reason="LENGTH_MISMATCH_WITHOUT_TOKEN_DIFFERENCE",
                       tokens_compared=n)
        return verdict
    if mps_nonfinite_steps or cpu_nonfinite_steps:
        verdict.update(identical=k is None, k=k, passed=False, reason="NONFINITE_LOGIT",
                       tokens_compared=len(mps_ids) if k is None else k + 1)
        return verdict
    if k is None:
        verdict.update(identical=True, k=None, passed=True, reason=None, tokens_compared=len(mps_ids))
        return verdict
    detail = first_difference_verdict(cpu_row_at(k), mps_ids[k], units)
    verdict.update(identical=False, k=k, tokens_compared=k + 1)
    verdict.update(detail)
    return verdict


# --------------------------------------------------------------------------------------- the units


def unit_path(out_dir: Path, model_key: str, prompt_id: str, device_kind: str) -> Path:
    return Path(out_dir) / model_key / "numerical" / f"{prompt_id}.{device_kind}.json"


def _read_json(path: Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        data: dict[str, Any] = json.load(fh)
    return data


def run_unit(
    *,
    model: Any,
    tokenizer: Any,
    spec: dict[str, Any],
    config: dict[str, Any],
    model_key: str,
    prompt: dict[str, Any],
    device_kind: str,
    out_dir: Path,
    prompts_sha256: str,
    table_sha256: str,
    scored_cfg: Any,
    frozen_sha256: str,
    deadline: Deadline,
    reference: bool | None = None,
) -> dict[str, Any]:
    """Generate one prompt on one device, write its closed record, return it. Never overwrites.

    `reference` defaults to `device_kind == "cpu"`: the CPU unit is the reference side and carries the
    verdict. Only the self-check passes False, to file a CPU run as an emulated system side."""
    from .generation import generate_guarded
    from .template_check import render_ids

    nc = config["numerical_check"]
    new_tokens = int(nc["new_tokens"])
    path = unit_path(out_dir, model_key, prompt["id"], device_kind)
    if path.exists():
        raise FileExistsError(str(path))
    ids = render_ids(tokenizer, prompt["messages"])
    dtype_name = spec["dtype_of_record"] if device_kind == "mps" else spec["cpu_reference_dtype"]
    import time

    t0 = time.monotonic()
    res = generate_guarded(
        model, spec, scored_cfg, kind="scored", prompt_ids=ids, batch_size=1,
        device_kind=device_kind, expected_logits_dtype=f"torch.{dtype_name}",
        max_new_tokens=new_tokens, frozen_sha256=frozen_sha256, keep_rows=True, deadline=deadline,
    )
    seconds = time.monotonic() - t0
    new_ids: list[int] = res["new_ids"][0]
    rows = res["rows"]
    steps = res["steps"]
    problems: list[str] = []
    if len(rows) != len(new_ids):
        problems.append(f"{len(rows)} logits rows for {len(new_ids)} generated tokens")
    attains = []
    for i, (row, tok_id) in enumerate(zip(rows, new_ids, strict=False)):
        ok = bool(steps[i]["finite"]) and float(row[tok_id].item()) == float(row.max().item())
        attains.append(ok)
    # A step whose row is non-finite is handled by the criterion (NONFINITE_LOGIT), not here.
    bad_selection = [i for i, ok in enumerate(attains) if not ok and steps[i]["finite"]]
    if bad_selection:
        problems.append(f"the generated token is not a maximum of the float32 row at steps {bad_selection[:5]}")
    if problems:
        raise GateRefusal("NUMERICAL_UNIT_CONSISTENCY", "; ".join(problems), {"problems": problems})
    eos = set(int(i) for i in spec["eos_token_ids"])
    finish = "eos" if new_ids and new_ids[-1] in eos else "length"
    record: dict[str, Any] = {
        "schema": "m0-loadgate-numerical-unit/1",
        "model": model_key,
        "prompt_id": prompt["id"],
        "device": device_kind,
        "dtype": dtype_name,
        "prompts_file_sha256": prompts_sha256,
        "dtype_gate_table_sha256": table_sha256,
        "prompt_ids_sha256": sha256_json(ids),
        "input_length": len(ids),
        "new_tokens_requested": new_tokens,
        "generated_ids": new_ids,
        "generated_ids_sha256": sha256_json(new_ids),
        "n_generated": len(new_ids),
        "finish_reason": finish,
        "nonfinite_steps": [i for i, s in enumerate(steps) if not s["finite"]],
        "step_max_logit": [s["max"] for s in steps],
        "step_argmax": [s["argmax"] for s in steps],
        "generated_token_attains_row_max_every_finite_step": True,
        "first_forward": res["first_forward"],
        "generated_ids_dtype": res["generated_dtype"],
        "float32_selection_copy_note": (
            "generate() takes the greedy choice from a float32 copy of the last logits (library "
            "transformers/generation/utils.py:2800, 2831). It is not observable from outside; the unit "
            "checks that the generated token attains the maximum of the hook's float32 row at every step"
        ),
        "guard": res["guard"],
        "seconds": seconds,
    }
    if (device_kind == "cpu") if reference is None else reference:
        mps_file = unit_path(out_dir, model_key, prompt["id"], "mps")
        if not mps_file.exists():
            raise GateRefusal("NO_MPS_UNIT", f"the MPS unit {mps_file} must exist before the CPU unit")
        mps = _read_json(mps_file)
        if mps["prompts_file_sha256"] != prompts_sha256 or mps["prompt_ids_sha256"] != record["prompt_ids_sha256"]:
            raise GateRefusal("MPS_UNIT_MISMATCH", "the MPS unit was made from other prompt ids or another file")
        verdict = compare_prompt(
            mps["generated_ids"], new_ids,
            mps_nonfinite_steps=mps["nonfinite_steps"], cpu_nonfinite_steps=record["nonfinite_steps"],
            cpu_row_at=lambda k: rows[k].tolist(), units=int(nc["tolerance_units"]),
        )
        verdict["mps_unit_record_sha256"] = sha256_bytes(mps_file.read_bytes())
        record["verdict"] = verdict
        if verdict.get("k") is not None and verdict["k"] < len(rows):
            raw = struct.pack(f"<{len(rows[verdict['k']])}f", *rows[verdict["k"]].tolist())
            sidecar = path.with_suffix(".row_at_k.f32")
            with open(sidecar, "xb") as fh:
                fh.write(raw)
            record["reference_row_at_k"] = {"file": sidecar.name, "sha256": sha256_bytes(raw), "dtype": "<f4"}
    write_record_exclusive(path, record)
    return record


def summarise(out_dir: Path, model_key: str, prompt_ids: list[str]) -> dict[str, Any]:
    """Collect the unit records of a model into the per-model summary (which units exist, verdicts)."""
    per_prompt: dict[str, Any] = {}
    n_pass = 0
    n_missing = 0
    for pid in prompt_ids:
        mps_p = unit_path(out_dir, model_key, pid, "mps")
        cpu_p = unit_path(out_dir, model_key, pid, "cpu")
        row: dict[str, Any] = {"mps_unit": mps_p.exists(), "cpu_unit": cpu_p.exists()}
        if cpu_p.exists():
            v = _read_json(cpu_p)["verdict"]
            row["verdict"] = {
                key: v.get(key)
                for key in ("passed", "identical", "k", "t", "reference_argmax", "max_r_minus_r_t",
                            "u", "tokens_compared", "reason")
            }
            n_pass += 1 if v.get("passed") else 0
        else:
            n_missing += 1
        per_prompt[pid] = row
    n_fail = sum(1 for r in per_prompt.values() if "verdict" in r and not r["verdict"]["passed"])
    complete = n_missing == 0
    return {
        "n_prompts": len(prompt_ids),
        "n_pass": n_pass,
        "n_fail": n_fail,
        "n_without_cpu_unit": n_missing,
        "complete": complete,
        "model_passes_all_prompts": complete and n_fail == 0,
        "per_prompt": per_prompt,
    }


__all__ = ["DeadlineExceeded", "compare_prompt", "first_difference_verdict", "run_unit", "summarise", "u_of"]
