# ruff: noqa: E501
"""M0 load gate: the numerical check's pass criterion (addendum 2 section 8, decision 4(d)), the closed
records, the memory readers and the prompts-file format. Pure Python: no model, no transformers.
Self-checked tests only: not independent review, not Astra validation."""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from studies.m0.loadgate import common, memory, numerical_check, prompts

CONFIG = {"numerical_check": {"n_prompts": 3, "new_tokens": 64, "batch_size": 1}}


def f32(x: float) -> float:
    import struct

    return struct.unpack("<f", struct.pack("<f", x))[0]


@pytest.mark.parametrize(
    ("max_r", "u"),
    [(10.0, 2.0**-4), (15.99, 2.0**-4), (16.0, 2.0**-3), (20.0, 2.0**-3), (f32(31.99), 2.0**-3),
     (32.0, 2.0**-2), (40.0, 2.0**-2), (63.9, 2.0**-2), (1.5, 2.0**-7), (-3.0, 2.0**-6),
     (0.0, 2.0**-133), (-0.0, 2.0**-133)],
)
def test_u_is_one_bfloat16_unit_at_the_magnitude_of_max_r(max_r: float, u: float) -> None:
    assert numerical_check.u_of(max_r) == u


def verdict(r: list[float], t: int) -> dict:
    return numerical_check.first_difference_verdict(r, t)


def test_gap_of_exactly_2u_passes_and_just_above_fails() -> None:
    assert verdict([20.0, 19.75, 0.0], 1)["passed"]  # 2u = 0.25 at u = 0.125
    assert not verdict([20.0, f32(19.75 - 2.0**-16), 0.0], 1)["passed"]


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_non_finite_reference_row_fails(bad: float) -> None:
    out = verdict([1.0, bad, 0.5], 0)
    assert not out["passed"] and out["reason"] == "NONFINITE_REFERENCE_ROW"


def test_far_ranked_token_fails_unless_within_2u() -> None:
    far = [10.0] + [9.0 - i * 1e-3 for i in range(500)]
    assert not verdict(far, 400)["passed"]
    flat = [20.0] + [19.95 - i * 1e-6 for i in range(500)]
    assert verdict(flat, 499)["passed"]


def test_zero_maximum_uses_the_smallest_unit() -> None:
    u = 2.0**-133
    assert verdict([0.0, -2 * u, -4 * u], 1)["passed"]
    assert not verdict([0.0, -2 * u, -4 * u], 2)["passed"]


def test_compare_prompt_identical_first_difference_and_non_finite() -> None:
    nc = numerical_check
    same = nc.compare_prompt([5, 6], [5, 6], mps_nonfinite_steps=[], cpu_nonfinite_steps=[], cpu_row_at=lambda k: [])
    assert same["passed"] and same["k"] is None and same["tokens_compared"] == 2
    row = [0.0] * 8
    row[3], row[4] = 5.0, 4.9
    diff = nc.compare_prompt([1, 4, 9], [1, 3, 0], mps_nonfinite_steps=[], cpu_nonfinite_steps=[],
                             cpu_row_at=lambda k: row)
    assert (diff["k"], diff["t"], diff["reference_argmax"], diff["tokens_compared"]) == (1, 4, 3, 2)
    assert diff["u"] == 2.0**-5 and not diff["passed"] and math.isclose(diff["max_r_minus_r_t"], 0.1, abs_tol=1e-6)
    nf = nc.compare_prompt([1], [1], mps_nonfinite_steps=[0], cpu_nonfinite_steps=[], cpu_row_at=lambda k: [])
    assert not nf["passed"] and nf["reason"] == "NONFINITE_LOGIT"


def test_record_is_never_overwritten_and_attempts_are_kept(tmp_path: Path) -> None:
    p = tmp_path / "r.json"
    common.write_record_exclusive(p, {"a": 1})
    with pytest.raises(FileExistsError):
        common.write_record_exclusive(p, {"a": 2})
    assert json.loads(p.read_text()) == {"a": 1}
    a, _ = common.write_new_attempt_record(tmp_path, "step", {"x": 1})
    b, _ = common.write_new_attempt_record(tmp_path, "step", {"x": 2})
    assert (a.name, b.name) == ("step.attempt001.json", "step.attempt002.json")


def test_deadline_must_be_positive_and_expires() -> None:
    with pytest.raises(ValueError):
        common.Deadline(0)
    with pytest.raises(common.DeadlineExceeded):
        common.Deadline(1e-9).check()


def test_vm_stat_parser_and_free_memory_readings() -> None:
    sample = ("Mach Virtual Memory Statistics: (page size of 16384 bytes)\nPages free: 1000.\n"
              "Pages inactive: 200.\nPages speculative: 30.\nPages purgeable: 7.\n")
    fm = memory.free_memory_from_vm_stat(sample)
    assert fm["strict_bytes"] == 1030 * 16384 and fm["available_bytes"] == 1237 * 16384


def test_prompts_file_format(tmp_path: Path) -> None:
    prompts_list = [{"id": f"p{i}", "messages": [{"role": "user", "content": f"q{i}"}]} for i in range(3)]
    obj = {"schema": "m0-gload-fixed-prompts/1", "new_tokens": 64, "batch_size": 1, "prompts": prompts_list,
           "template_example": {"id": "ex", "messages": [{"role": "user", "content": "hi"}]}}
    data = json.dumps(obj).encode()
    p = tmp_path / "f.json"
    p.write_bytes(data)
    pf = prompts.load_prompts_file(p, common.sha256_bytes(data), CONFIG)
    assert len(pf["prompts"]) == 3 and pf["template_example"]["id"] == "ex"
    with pytest.raises(common.GateRefusal):
        prompts.load_prompts_file(p, "0" * 64, CONFIG)
    short = json.dumps(prompts_list[:2]).encode()
    q = tmp_path / "short.json"
    q.write_bytes(short)
    with pytest.raises(common.GateRefusal):
        prompts.load_prompts_file(q, common.sha256_bytes(short), CONFIG)
    wrong = json.dumps({**obj, "new_tokens": 65}).encode()
    w = tmp_path / "wrong.json"
    w.write_bytes(wrong)
    with pytest.raises(common.GateRefusal):
        prompts.load_prompts_file(w, common.sha256_bytes(wrong), CONFIG)
