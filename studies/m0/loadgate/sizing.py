# ruff: noqa: E501
"""Memory at batch size 1 and batch sizing on the synthetic prompts (ADR-0033 sections 7, 10.1, 14;
addendum 2 section 7).

* The prompt: one per tokenizer, EXACTLY `sizing.prompt_tokens` (2,048) tokens after the chat template,
  built from a fixed handwritten passage repeated and cut (then padded with the single-token filler
  " the" where the cut cannot land exactly), stored as ids and hashed. It is not an M0 item. The
  passage is `DEFAULT_PASSAGE` below unless the prompts file carries `sizing_passage`.
* A batch is that prompt repeated, so no padding reduces the load.
* Length is forced by `min_new_tokens = max_new_tokens` on a SEPARATE generation-config object
  (genconfig.build_sizing_config). No `suppress_tokens`. The setting is written in the record.
* MEMORY at batch size 1 (section 10.1): the worked-mode batch-1 run (2,048 prompt + 1,024 new). The
  reading is the process's `ri_lifetime_max_phys_footprint` (macOS `proc_pid_rusage`; memory.py); it
  includes Metal allocations and the load itself. It is compared with the 34 GiB cap.
* Batch rule (section 7): the largest power of two whose peak, read the same way, is at or under
  24 GiB, searched ascending in this process, separately for worked mode (1,024 new tokens) and
  direct mode (32 new tokens). The lifetime maximum includes the load and every earlier run, so the
  reading is the stricter one; the footprint after load and the step-wise current peak are recorded
  too. 4 GiB must be free between runs.
* Protective stops that are not outcomes: a run is not started if the peak extrapolated linearly from
  the earlier runs would exceed the 34 GiB cap; a run aborts at a step boundary if the footprint
  exceeds the cap.
Self-checked code only.
"""

from __future__ import annotations

import gc
import hashlib
import time
from typing import Any

from .common import Deadline, DeadlineExceeded, GateRefusal, sha256_bytes, sha256_json
from .genconfig import build_scored_config, build_sizing_config, fingerprint, full_hash
from .memory import GIB, free_memory, phys_footprint_current, phys_footprint_lifetime_max
from .template_check import render_ids

DEFAULT_PASSAGE = (
    "The old harbour town kept its records in a long wooden room above the fish market. "
    "Every morning the clerk opened the shutters, counted the lamps, and wrote the tide in a green book. "
    "Nobody remembered who had ruled the margins of its pages, but the lines were straight and the "
    "numbers were small and careful. Visitors climbed the narrow stairs, looked at the rows of shelves, "
    "thanked the clerk, and went down again to the water. The gulls argued on the roof, the boats "
    "creaked at their ropes, and the afternoon light moved slowly across the floor from one window to "
    "the next. In winter the stove was lit before dawn, and the room smelled of tar, paper and tea."
)
FILLER = " the"


def build_sizing_prompt(tokenizer: Any, passage: str, target_tokens: int) -> dict[str, Any]:
    """Token ids of exactly `target_tokens` tokens after the chat template, from `passage` repeated and cut."""
    words = passage.split()
    if not words:
        raise GateRefusal("SIZING_PASSAGE", "the passage has no words")

    def content(n: int, fill: int = 0) -> str:
        text = " ".join(words[i % len(words)] for i in range(n))
        return text + FILLER * fill

    def count(n: int, fill: int = 0) -> int:
        return len(render_ids(tokenizer, [{"role": "user", "content": content(n, fill)}]))

    lo, hi = 1, target_tokens  # each word is at least one token
    while lo < hi:  # the largest n with count(n) <= target
        mid = (lo + hi + 1) // 2
        if count(mid) <= target_tokens:
            lo = mid
        else:
            hi = mid - 1
    n_words = lo
    fill = 0
    while count(n_words, fill) < target_tokens and fill < 64:
        fill += 1
    ids = render_ids(tokenizer, [{"role": "user", "content": content(n_words, fill)}])
    if len(ids) != target_tokens:
        raise GateRefusal(
            "SIZING_PROMPT_LENGTH", f"could not build exactly {target_tokens} tokens (got {len(ids)})",
            {"n_words": n_words, "filler": fill},
        )
    return {
        "ids": ids,
        "ids_sha256": sha256_json(ids),
        "content_sha256": sha256_bytes(content(n_words, fill).encode("utf-8")),
        "passage_sha256": sha256_bytes(passage.encode("utf-8")),
        "n_words": n_words,
        "filler_tokens": fill,
        "token_count": len(ids),
    }


def _mps_info() -> dict[str, Any]:
    import torch

    info: dict[str, Any] = {}
    try:
        torch.mps.synchronize()
        info["driver_allocated_bytes"] = int(torch.mps.driver_allocated_memory())
        info["current_allocated_bytes"] = int(torch.mps.current_allocated_memory())
    except Exception as exc:  # information only
        info["error"] = repr(exc)
    return info


def _free_reading(reading: str) -> tuple[int, dict[str, Any]]:
    fm = free_memory()
    return int(fm["strict_bytes" if reading == "strict" else "available_bytes"]), fm


def predict_peak(history: list[dict[str, Any]], base_bytes: int, batch_size: int) -> int | None:
    """Linear extrapolation of the lifetime-max peak to `batch_size` from earlier completed runs:
    base + b * max_i((peak_i - base) / b_i). None if there is no earlier completed run."""
    done = [h for h in history if h.get("completed")]
    if not done:
        return None
    inc = max((h["lifetime_max_after_bytes"] - base_bytes) / h["batch_size"] for h in done)
    return int(base_bytes + max(inc, 0.0) * batch_size)


def run_series(
    *,
    model: Any,
    spec: dict[str, Any],
    mode: str,
    prompt_ids: list[int],
    new_tokens: int,
    config: dict[str, Any],
    frozen_sha256: str,
    deadline: Deadline,
    device_kind: str,
    base_bytes: int,
    free_reading: str,
    max_batch_size: int | None,
) -> dict[str, Any]:
    from .generation import generate_guarded

    mem = config["memory"]
    peak_cap = int(mem["peak_gib"] * GIB)
    batch_cap = int(mem["batch_gib"] * GIB)
    margin = int(mem["free_margin_gib"] * GIB)
    gen_cfg = build_sizing_config(spec, new_tokens)  # a separate object, built from scratch
    runs: list[dict[str, Any]] = []
    stopped_by = "search_not_started"
    largest_ok = 0
    b = 1
    dtype_name = spec["dtype_of_record"]
    while True:
        if max_batch_size is not None and b > max_batch_size:
            stopped_by = "operator_max_batch_size"
            break
        if deadline.remaining() <= 0:
            stopped_by = "deadline"
            break
        free_bytes, fm = _free_reading(free_reading)
        if free_bytes < margin:
            stopped_by = "free_memory_below_margin"
            runs.append({"batch_size": b, "started": False, "free_memory": fm, "free_reading": free_reading,
                         "free_bytes": free_bytes, "required_free_bytes": margin})
            break
        predicted = predict_peak(runs, base_bytes, b)
        if predicted is not None and predicted > peak_cap:
            stopped_by = "predicted_peak_above_hard_cap_not_run"
            runs.append({"batch_size": b, "started": False, "predicted_peak_bytes": predicted,
                         "hard_cap_bytes": peak_cap})
            break
        gc.collect()
        try:
            import torch

            torch.mps.empty_cache()
        except Exception:
            pass
        run: dict[str, Any] = {
            "batch_size": b,
            "started": True,
            "mode": mode,
            "new_tokens": new_tokens,
            "prompt_tokens": len(prompt_ids),
            "free_bytes_before": free_bytes,
            "footprint_before_bytes": phys_footprint_current(),
            "predicted_peak_bytes": predicted,
            "min_new_tokens": new_tokens,
        }
        t0 = time.monotonic()
        try:
            res = generate_guarded(
                model, spec, gen_cfg, kind="sizing", prompt_ids=prompt_ids, batch_size=b,
                device_kind=device_kind, expected_logits_dtype=f"torch.{dtype_name}",
                max_new_tokens=new_tokens, frozen_sha256=frozen_sha256, keep_rows=False,
                deadline=deadline, footprint_cap_bytes=peak_cap,
            )
        except DeadlineExceeded:
            run.update(completed=False, aborted="deadline")
            runs.append(run)
            stopped_by = "deadline"
            break
        except GateRefusal as exc:
            if exc.code != "MEMORY_HARD_CAP":
                raise
            run.update(completed=False, aborted="MEMORY_HARD_CAP", detail=exc.detail,
                       lifetime_max_after_bytes=phys_footprint_lifetime_max())
            runs.append(run)
            stopped_by = "aborted_at_hard_cap"
            break
        except RuntimeError as exc:
            run.update(completed=False, aborted="RuntimeError", error=repr(exc)[:500],
                       lifetime_max_after_bytes=phys_footprint_lifetime_max())
            runs.append(run)
            stopped_by = "runtime_error_possible_out_of_memory"
            break
        run["seconds"] = time.monotonic() - t0
        new_ids = res["new_ids"]
        lengths = sorted({len(x) for x in new_ids})
        run["generated_lengths"] = lengths
        run["forced_length_reached"] = lengths == [new_tokens]
        run["generated_ids_sha256"] = hashlib.sha256(repr(new_ids).encode()).hexdigest()
        run["lifetime_max_after_bytes"] = phys_footprint_lifetime_max()
        run["footprint_after_bytes"] = phys_footprint_current()
        run["step_current_peak_bytes"] = res["watch"].get("current_peak_bytes")
        run["mps"] = _mps_info()
        run["guard"] = res["guard"]
        run["first_forward"] = res["first_forward"]
        run["completed"] = True
        within = run["lifetime_max_after_bytes"] <= batch_cap and run["forced_length_reached"]
        run["within_batch_rule_24gib"] = within
        runs.append(run)
        if not within:
            stopped_by = "rule_failed" if run["forced_length_reached"] else "forced_length_not_reached"
            break
        largest_ok = b
        b *= 2
    return {
        "mode": mode,
        "new_tokens": new_tokens,
        "runs": runs,
        "largest_power_of_two_within_rule": largest_ok or None,
        "stopped_by": stopped_by,
        "search_complete": stopped_by == "rule_failed",
    }


def run_sizing(
    *,
    model: Any,
    tokenizer: Any,
    spec: dict[str, Any],
    config: dict[str, Any],
    prompts_passage: str | None,
    deadline: Deadline,
    device_kind: str,
    free_reading: str = "strict",
    max_batch_size: int | None = None,
) -> dict[str, Any]:
    sz = config["sizing"]
    mem = config["memory"]
    peak_cap = int(mem["peak_gib"] * GIB)
    passage = prompts_passage if prompts_passage else DEFAULT_PASSAGE
    prompt = build_sizing_prompt(tokenizer, passage, int(sz["prompt_tokens"]))
    scored = build_scored_config(spec, 1)
    sizing_probe = build_sizing_config(spec, int(sz["worked_new_tokens"]))
    frozen = fingerprint(scored, kind="scored")
    sizing_fp = fingerprint(sizing_probe, kind="sizing")
    never_equal = full_hash(sizing_probe) != full_hash(build_scored_config(spec, int(sz["worked_new_tokens"])))
    if sizing_fp != frozen or not never_equal:
        raise GateRefusal("SIZING_CONFIG", "the sizing configuration is not the scored one plus min_new_tokens only")
    base = phys_footprint_current()
    out: dict[str, Any] = {
        "prompt": {k: v for k, v in prompt.items() if k != "ids"},
        "prompt_ids": prompt["ids"],
        "sizing_config": {
            "separate_object": True,
            "min_new_tokens_equals_max_new_tokens": True,
            "suppress_tokens": None,
            "full_hash_differs_from_scored_config_hash": never_equal,
            "fingerprint_equals_frozen_scored_fingerprint_without_min_keys": sizing_fp == frozen,
            "never_used_by_a_scored_call": "scored_call_guard(kind='scored') refuses min_new_tokens set",
        },
        "footprint_current_at_start_bytes": base,
        "lifetime_max_at_start_bytes": phys_footprint_lifetime_max(),
        "free_reading_enforced": free_reading,
        "series": {},
    }
    plan = [("worked", int(sz["worked_new_tokens"])), ("direct", int(sz["direct_new_tokens"]))]
    for mode, new_tokens in plan:
        out["series"][mode] = run_series(
            model=model, spec=spec, mode=mode, prompt_ids=prompt["ids"], new_tokens=new_tokens,
            config=config, frozen_sha256=frozen, deadline=deadline, device_kind=device_kind,
            base_bytes=base, free_reading=free_reading, max_batch_size=max_batch_size,
        )
    # MEMORY at batch size 1 (section 10.1): the worked-mode batch-1 run (2,048 + 1,024).
    worked_runs = out["series"]["worked"]["runs"]
    first = next((r for r in worked_runs if r.get("batch_size") == 1 and r.get("started")), None)
    memory_run: dict[str, Any] = {"run": "worked mode, batch size 1 (2,048 prompt tokens, 1,024 new)"}
    if first is None or "lifetime_max_after_bytes" not in first:
        memory_run.update(measured=False, memory_cause=None, reason="the batch-1 run did not complete")
    else:
        peak = first["lifetime_max_after_bytes"]
        memory_run.update(
            measured=True,
            completed=bool(first.get("completed")),
            lifetime_max_bytes=peak,
            lifetime_max_gib=peak / GIB,
            cap_gib=mem["peak_gib"],
            exceeds_cap=peak > peak_cap,
        )
        memory_run["memory_cause"] = "MEMORY (batch size 1 peak above the cap)" if peak > peak_cap else None
    out["memory_at_batch_size_1"] = memory_run
    batch_sizes = {m: out["series"][m]["largest_power_of_two_within_rule"] for m in out["series"]}
    out["registered_batch_size_candidates"] = batch_sizes
    chosen_peaks = {}
    for m in out["series"]:
        b = batch_sizes[m]
        chosen_peaks[m] = next((r["lifetime_max_after_bytes"] for r in out["series"][m]["runs"]
                                if r.get("batch_size") == b and r.get("completed")), None)
    out["chosen_batch_peak_bytes"] = chosen_peaks
    out["chosen_batch_stays_under_cap"] = all(
        (v is not None and v <= peak_cap) for v in chosen_peaks.values()
    )
    out["finished_utc_note"] = "see record timestamps"
    return out
