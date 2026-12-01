# ruff: noqa: E501
"""M0 load gate: configs/m0_load_gate.toml against the addendum 2 text, the fetch plan and (when the files
are on disk) the safetensors headers. Reads headers only; loads nothing. Self-checked tests only."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from studies.m0.loadgate import common

CONFIG = common.load_config()
PLAN = json.loads(common.DEFAULT_FETCH_PLAN.read_text())
# Addendum 2 section 3.2 point 4 and the exception table of point 3.
EXPECTED = {
    "qwen25_0p5b": ("Qwen/Qwen2.5-0.5B-Instruct", 494_032_768, 290, True, [32], "float32"),
    "qwen25_1p5b": ("Qwen/Qwen2.5-1.5B-Instruct", 1_543_714_304, 338, True, [64], "float32"),
    "qwen25_7b": ("Qwen/Qwen2.5-7B-Instruct", 7_615_616_512, 339, False, [64], "bfloat16"),
    "glm4_9b": ("zai-org/GLM-4-9B-0414", 9_400_279_040, 523, False, [32], "bfloat16"),
}


def test_stack_keys_are_the_registered_ones() -> None:
    s = CONFIG["stack"]
    assert s["admitted_dtypes"] == ["bfloat16", "float32"]
    assert s["attn_implementation"] == "sdpa" and s["autocast"] is False
    assert s["float32_matmul_precision"] == "highest" and s["disable_compile"] is True
    assert s["trust_remote_code"] is False and s["local_files_only"] is True


def test_numbers_of_the_numerical_check_sizing_and_memory() -> None:
    nc, sz, mem = CONFIG["numerical_check"], CONFIG["sizing"], CONFIG["memory"]
    assert (nc["n_prompts"], nc["new_tokens"], nc["batch_size"], nc["tolerance_units"]) == (32, 64, 1, 2)
    assert (sz["prompt_tokens"], sz["memory_new_tokens"], sz["worked_new_tokens"], sz["direct_new_tokens"]) == (
        2048, 1024, 1024, 32)
    assert (mem["peak_gib"], mem["batch_gib"], mem["free_margin_gib"]) == (34, 24, 4)


@pytest.mark.parametrize("key", sorted(EXPECTED))
def test_model_entries_match_the_addendum_and_the_fetch_plan(key: str) -> None:
    repo, params, tensors, tied, shape, ref = EXPECTED[key]
    spec = common.model_spec(CONFIG, key)
    entry = next(m for m in PLAN["models"] if m["repo"] == repo)
    assert spec["repo"] == repo and spec["revision"] == entry["revision"] and len(spec["revision"]) == 40
    assert spec["local_path"].endswith(f"{repo.replace('/', '__')}/{entry['revision']}")
    assert (spec["header_parameter_count"], spec["header_tensor_count"], spec["tied_output_head"]) == (
        params, tensors, tied)
    assert spec["dtype_of_record"] == "bfloat16" and spec["device_of_record"] == "mps"
    assert spec["attn_implementation"] == "sdpa" and spec["cpu_reference_dtype"] == ref
    (exc,) = spec["allowed_dtype_exceptions"]
    assert exc == {"name": "model.rotary_emb.inv_freq", "kind": "buffer", "dtype": "torch.float32",
                   "device_system": "mps", "device_cpu_reference": "cpu", "shape": shape}
    assert spec["expected_class"] in spec["census_allowed"]
    assert {"ModuleList", "Linear", "Embedding", "SiLUActivation"} <= set(spec["census_allowed"])


@pytest.mark.parametrize("key", sorted(EXPECTED))
def test_header_facts_equal_the_headers_on_disk(key: str) -> None:
    spec = common.model_spec(CONFIG, key)
    path = Path(spec["local_path"])
    if not path.is_dir():
        pytest.skip("model files are not on this machine")
    facts = common.header_facts(path)
    assert facts["parameter_count"] == spec["header_parameter_count"]
    assert facts["tensor_count"] == spec["header_tensor_count"]
    assert facts["listing_sha256"] == spec["header_listing_sha256"]
    assert set(facts["dtype_counts"]) == {"BF16"}


def test_scored_config_fingerprints_equal_the_computed_ones() -> None:
    pytest.importorskip("transformers")
    from studies.m0.loadgate import genconfig

    for key in EXPECTED:
        spec = common.model_spec(CONFIG, key)
        assert genconfig.frozen_scored_fingerprint(spec) == spec["scored_config_fingerprint_sha256"], key
        cfg = genconfig.build_scored_config(spec, 64)
        assert cfg.do_sample is False and cfg.repetition_penalty == 1.0 and cfg.min_new_tokens is None
        assert cfg.temperature is None and cfg.top_p is None and cfg.top_k is None and cfg.disable_compile is True


def test_generation_config_fields_equal_the_files_on_disk() -> None:
    for key in EXPECTED:
        spec = common.model_spec(CONFIG, key)
        gc = Path(spec["local_path"]) / "generation_config.json"
        if not gc.exists():
            pytest.skip("model files are not on this machine")
        assert common.sha256_file(gc) == spec["generation_config_json_sha256"]
        data = json.loads(gc.read_text())
        eos = data["eos_token_id"] if isinstance(data["eos_token_id"], list) else [data["eos_token_id"]]
        assert spec["eos_token_ids"] == eos and spec["pad_token_id"] == data["pad_token_id"]
        assert spec.get("bos_token_id") == data.get("bos_token_id")


def test_package_code_names_no_dtype_outside_the_admitted_set() -> None:
    """Addendum 2 section 4, test 2 (for this package): no floating-point, complex or quantised dtype
    outside bfloat16 and float32. `torch.float` is float32; int64 and int32 (bit view) are ids and bits."""
    allowed = {"bfloat16", "float32", "float", "int64", "int32", "bool", "uint8"}
    pat = re.compile(r"torch\.(float\w*|half|double|complex\w*|int\d+|uint\d+|qint\d+|quint\d+|bool)\b")
    for p in sorted(common.PACKAGE_DIR.glob("*.py")):
        if p.name == "selfcheck.py":
            continue
        for m in pat.finditer(p.read_text()):
            assert m.group(1) in allowed, f"{p.name}: {m.group(0)}"
        assert not re.search(r"\b(float16|int8|int4|fp8|bitsandbytes)\b", p.read_text()), p.name


def test_header_counts_equal_the_source_verification_pins() -> None:
    pins_path = common.REPO_ROOT / "docs/reviews/adr-0033-m0-2026-11-20/source_verification_2026-11-30/pins.json"
    if not pins_path.exists():
        pytest.skip("pins.json is not in this checkout")
    pins = json.loads(pins_path.read_text())["models"]
    for key, (repo, params, tensors, _tied, _shape, _ref) in EXPECTED.items():
        assert pins[repo]["parameters_from_header_shapes"] == params == common.model_spec(CONFIG, key)["header_parameter_count"]
        assert pins[repo]["safetensors_total_tensors"] == tensors
