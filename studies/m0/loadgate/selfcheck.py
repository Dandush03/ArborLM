# ruff: noqa: E501
"""Self-check of the load-gate code on TINY RANDOM models that this script builds and saves itself.

    PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TMPDIR=<scratch> \\
        <m0 python> -m studies.m0.loadgate.selfcheck --device cpu|mps --scratch <scratch dir>

No real model and no file under data/m0/models/ is read as a model or tokenizer. The models are 2-layer
Qwen2 and Glm4 networks with hidden size 32, saved with save_pretrained (safetensors) in bfloat16 and
loaded back through the real recipe (load.load_model). Every case prints PASS or FAIL with its detail.
The self-check is not independent review, not Astra validation and not human approval, and it is not
evidence about any real model. Exit code 0 only if every case passed; the cases are listed in NOTES.md.

`--device cpu` exercises the CPU recipe (bfloat16, then float32) as the 'device under test' with
device kind 'cpu'; `--device mps` exercises the system recipe with `.to("mps")`.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import struct
import subprocess
import sys
import time
import traceback
from collections.abc import Callable
from pathlib import Path
from typing import Any

import torch

from . import common, dtype_gate, genconfig, load, memory, numerical_check, sizing, template_check
from .common import GateRefusal, sha256_file

RESULTS: list[tuple[str, str, str]] = []
STATE: dict[str, Any] = {}

WORDS = (
    "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau "
    "upsilon phi chi psi omega red green blue yellow orange purple black white grey brown one two three "
    "four five six seven eight nine ten what is the a of and to in how many why when where who which "
    "tell me about count list name colour number harbour lamp clerk tide book stairs gull boat water "
    "light window stove tar paper tea old town kept its records long wooden room above fish market "
    "every morning opened shutters counted lamps wrote green nobody remembered ruled margins pages but "
    "lines were straight numbers small careful visitors climbed narrow looked rows shelves thanked went "
    "down again argued roof creaked ropes afternoon moved slowly across floor from next winter lit before "
    "dawn smelled"
).split()


def case(name: str) -> Callable[[Callable[[], str | None]], Callable[[], str | None]]:
    def deco(fn: Callable[[], str | None]) -> Callable[[], str | None]:
        t0 = time.monotonic()
        try:
            detail = fn() or ""
            RESULTS.append((name, "PASS", f"{detail} [{time.monotonic() - t0:.2f}s]"))
        except Exception as exc:  # a failing case is reported, the run continues
            RESULTS.append((name, "FAIL", f"{type(exc).__name__}: {exc}\n{traceback.format_exc()[-600:]}"))
        return fn

    return deco


def expect_refusal(failures: list[dict[str, Any]], *codes: str) -> None:
    got = {f["code"] for f in failures}
    missing = [c for c in codes if c not in got]
    assert not missing, f"expected refusal codes {codes}, got {sorted(got)}"


# ---------------------------------------------------------------------------------------- builders


def build_tokenizer(kind: str, directory: Path) -> dict[str, int]:
    from tokenizers import Tokenizer, models, pre_tokenizers
    from transformers import PreTrainedTokenizerFast

    if kind == "qwen":
        specials = ["<|im_start|>", "<|im_end|>", "<|endoftext|>"]
        template = (
            "{%- for m in messages %}{{ '<|im_start|>' + m['role'] + '\n' + m['content'] + '<|im_end|>' + '\n' }}"
            "{%- endfor %}{%- if add_generation_prompt %}{{ '<|im_start|>assistant\n' }}{%- endif %}"
        )
        eos, pad = "<|im_end|>", "<|endoftext|>"
    else:
        specials = ["[gMASK]", "<sop>", "<|user|>", "<|assistant|>", "<|endoftext|>"]
        template = (
            "[gMASK]<sop>{%- for m in messages %}{%- if m['role'] == 'user' %}{{ '<|user|>\n' + m['content'] }}"
            "{%- endif %}{%- endfor %}{% if add_generation_prompt %}<|assistant|>{% endif %}"
        )
        eos, pad = "<|user|>", "<|endoftext|>"
    vocab = {"<unk>": 0}
    for s in specials:
        vocab[s] = len(vocab)
    for w in dict.fromkeys(WORDS):
        vocab.setdefault(w, len(vocab))
    tk = Tokenizer(models.WordLevel(vocab, unk_token="<unk>"))
    tk.pre_tokenizer = pre_tokenizers.Whitespace()
    tk.add_special_tokens(specials)
    fast = PreTrainedTokenizerFast(
        tokenizer_object=tk, unk_token="<unk>", eos_token=eos, pad_token=pad,
        additional_special_tokens=specials, chat_template=template, clean_up_tokenization_spaces=False,
    )
    fast.save_pretrained(str(directory))
    return vocab


def build_model_dir(kind: str, directory: Path, seed: int = 0) -> dict[str, Any]:
    """Build a tiny random model, cast to bfloat16 FOR SAVING ONLY, save it with its tokenizer."""
    import transformers

    directory.mkdir(parents=True)
    vocab = build_tokenizer(kind, directory)
    eos_main = vocab["<|im_end|>"] if kind == "qwen" else vocab["<|user|>"]
    pad = vocab["<|endoftext|>"]
    torch.manual_seed(seed)
    common_kw: dict[str, Any] = {
        "vocab_size": 192, "hidden_size": 32, "intermediate_size": 64, "num_hidden_layers": 2,
        "num_attention_heads": 4, "num_key_value_heads": 2, "max_position_embeddings": 512,
        "pad_token_id": pad, "eos_token_id": [eos_main, pad],
    }
    if kind == "qwen":
        cfg = transformers.Qwen2Config(rope_theta=1000000.0, tie_word_embeddings=True,
                                       bos_token_id=pad, **common_kw)
        model = transformers.Qwen2ForCausalLM(cfg)
        expected_shape, cls_name, family, tied = [4], "Qwen2ForCausalLM", "Qwen2", True
    else:
        cfg = transformers.Glm4Config(rope_theta=10000.0, head_dim=8, partial_rotary_factor=0.5,
                                      attention_bias=True, tie_word_embeddings=False, **common_kw)
        model = transformers.Glm4ForCausalLM(cfg)
        expected_shape, cls_name, family, tied = [2], "Glm4ForCausalLM", "Glm4", False
    model = model.to(torch.bfloat16)  # saving only: the cast the real recipe never makes
    model.save_pretrained(str(directory), safe_serialization=True)
    gen = json.loads((directory / "generation_config.json").read_text())
    eos = gen["eos_token_id"] if isinstance(gen["eos_token_id"], list) else [gen["eos_token_id"]]
    facts = common.header_facts(directory)
    spec: dict[str, Any] = {
        "repo": f"tiny/{kind}", "revision": "0" * 40, "local_path": str(directory),
        "expected_class": cls_name, "expected_model_type": cfg.model_type,
        "dtype_of_record": "bfloat16", "device_of_record": "mps", "attn_implementation": "sdpa",
        "tied_output_head": tied, "header_tensor_count": facts["tensor_count"],
        "header_parameter_count": facts["parameter_count"], "header_listing_sha256": facts["listing_sha256"],
        "cpu_reference_dtype": "float32", "cpu_reference_device": "cpu",
        "eos_token_ids": eos, "pad_token_id": pad,
        "census_allowed": [f"{family}ForCausalLM", f"{family}Model", f"{family}DecoderLayer",
                           f"{family}Attention", f"{family}MLP", f"{family}RMSNorm",
                           f"{family}RotaryEmbedding", "ModuleList", "Linear", "Embedding", "SiLUActivation"],
        "allowed_dtype_exceptions": [{
            "name": "model.rotary_emb.inv_freq", "kind": "buffer", "dtype": "torch.float32",
            "device_system": "mps", "device_cpu_reference": "cpu", "shape": expected_shape}],
    }
    if kind == "qwen":
        spec["bos_token_id"] = pad
    spec["scored_config_fingerprint_sha256"] = genconfig.frozen_scored_fingerprint(spec)
    return spec


def plan_entry_from_dir(spec: dict[str, Any]) -> tuple[dict[str, Any], dict[tuple[str, str], list[str]]]:
    d = Path(spec["local_path"])
    files = []
    for p in sorted(d.iterdir()):
        files.append({"path": p.name, "size": p.stat().st_size, "sha256": sha256_file(p),
                      "class": "weights" if p.name.endswith(".safetensors") else "config"})
    return {"repo": spec["repo"], "revision": spec["revision"], "files": files}, {}


def tiny_config(base: dict[str, Any], specs: dict[str, dict[str, Any]]) -> dict[str, Any]:
    cfg = copy.deepcopy(base)
    cfg["numerical_check"].update(n_prompts=3, new_tokens=8)
    cfg["sizing"].update(prompt_tokens=48, worked_new_tokens=8, memory_new_tokens=8, direct_new_tokens=4)
    cfg["memory"].update(peak_gib=34, batch_gib=24, free_margin_gib=0.01)
    cfg["models"] = specs
    return cfg


def prompts_obj() -> dict[str, Any]:
    prompts = [
        {"id": f"s{i}", "messages": [{"role": "user", "content": text}]}
        for i, text in enumerate(
            ["what is the colour of the harbour lamp", "count the boats and the gulls in the old town",
             "tell me about the clerk and the tide book"]
        )
    ]
    return {"schema": "m0-gload-fixed-prompts/1", "new_tokens": 8, "batch_size": 1, "prompts": prompts,
            "template_example": {"id": "template_example", "messages": [
                {"role": "user", "content": "name the colour of the window light"}]},
            "sizing_passage": "the old harbour town kept its records in a long wooden room above the fish market"}


def load_system(spec: dict[str, Any], config: dict[str, Any], device: str, *, ref_dtype: str | None = None) -> Any:
    s = dict(spec)
    if ref_dtype is not None:
        s["cpu_reference_dtype"] = ref_dtype
    model, _ = load.load_model(s, config, device_kind=device)
    return model


def gate(model: Any, spec: dict[str, Any], config: dict[str, Any], device: str, **kw: Any) -> dict[str, Any]:
    sc = genconfig.build_scored_config(spec, 8)
    sz = genconfig.build_sizing_config(spec, 8)
    return dtype_gate.run_dtype_gate(model, spec, config, device_kind=device, model_dir=spec["local_path"],
                                     scored_config=sc, sizing_config=sz, **kw)


# ------------------------------------------------------------------------------------------- cases


def f32(x: float) -> float:
    return float(torch.tensor(x, dtype=torch.float32).item())


def cases_pure() -> None:
    """Criterion, records, parsers, prompts format: no model."""
    nc = numerical_check

    @case("criterion: u at magnitudes [8,16), [16,32), [32,64), [1,2), 0, negative, powers of two")
    def _() -> str:
        table = {10.0: 2.0**-4, 15.99: 2.0**-4, 16.0: 2.0**-3, 20.0: 2.0**-3, f32(31.99): 2.0**-3,
                 32.0: 2.0**-2, 40.0: 2.0**-2, 63.9: 2.0**-2, 1.5: 2.0**-7, -3.0: 2.0**-6,
                 0.0: 2.0**-133, 8.0: 2.0**-4}
        for m, u in table.items():
            assert nc.u_of(m) == u, (m, nc.u_of(m), u)
        assert nc.u_of(-0.0) == 2.0**-133
        return f"{len(table)} values, exact"

    def verdict(r: list[float], t: int) -> dict[str, Any]:
        return nc.first_difference_verdict(r, t)

    @case("criterion: first difference within 2u passes (max 20.0, u 0.125, 2u 0.25)")
    def _() -> str:
        r = [20.0, 19.9, 19.8, 19.75, 5.0]
        assert verdict(r, 1)["passed"] and verdict(r, 2)["passed"]
        v = verdict(r, 3)  # diff exactly 0.25 = 2u: passes (<=)
        assert v["passed"] and v["max_r_minus_r_t"] == 0.25 and v["u"] == 0.125 and v["threshold"] == 0.25
        return "diff 0.1, 0.2, 0.25 pass; u=0.125"

    @case("criterion: just outside 2u fails")
    def _() -> str:
        r = [20.0, f32(19.75 - 2.0**-16), 0.0]
        v = verdict(r, 1)
        assert v["max_r_minus_r_t"] > 0.25 and not v["passed"] and v["reason"] == "LOGIT_GAP_ABOVE_2U"
        return f"diff {v['max_r_minus_r_t']} > 0.25"

    @case("criterion: token ranked far down fails unless within 2u (both directions shown)")
    def _() -> str:
        r_far = [10.0] + [9.0 - i * 1e-3 for i in range(500)]  # rank 400th: gap about 1.4 > 2u (0.125)
        far = verdict(r_far, 400)
        assert not far["passed"], far
        r_flat = [20.0] + [19.95 - i * 1e-6 for i in range(500)]  # rank ~500 but inside 2u (0.25)
        flat = verdict(r_flat, 499)
        assert flat["passed"] and flat["max_r_minus_r_t"] <= 0.25, flat
        return f"rank 400 gap {far['max_r_minus_r_t']:.3f} fails; rank 499 gap {flat['max_r_minus_r_t']:.4f} passes (criterion as worded)"

    @case("criterion: non-finite logits fail (nan, +inf, -inf in the reference row; either side via compare_prompt)")
    def _() -> str:
        for bad in (float("nan"), float("inf"), float("-inf")):
            v = verdict([1.0, bad, 0.5], 0)
            assert not v["passed"] and v["reason"] == "NONFINITE_REFERENCE_ROW"
        c = nc.compare_prompt([1, 2], [1, 2], mps_nonfinite_steps=[1], cpu_nonfinite_steps=[], cpu_row_at=lambda k: [0.0])
        assert not c["passed"] and c["reason"] == "NONFINITE_LOGIT"
        c = nc.compare_prompt([1, 2], [1, 2], mps_nonfinite_steps=[], cpu_nonfinite_steps=[0], cpu_row_at=lambda k: [0.0])
        assert not c["passed"]
        return "3 reference-row cases, 2 side flags"

    @case("criterion: max(r) = 0 uses u = 2^-133")
    def _() -> str:
        u = 2.0**-133
        assert verdict([0.0, -u, -2 * u, -4 * u], 1)["passed"]
        assert verdict([0.0, -u, -2 * u, -4 * u], 2)["passed"]  # exactly 2u
        assert not verdict([0.0, -u, -2 * u, -4 * u], 3)["passed"]
        assert verdict([0.0, -u, -2 * u, -4 * u], 3)["u"] == u
        return "diff u and 2u pass, 4u fails"

    @case("criterion: boundaries in [8,16), [16,32), [32,64) and just either side of a power of two")
    def _() -> str:
        for m, u in ((10.0, 2.0**-4), (20.0, 2.0**-3), (40.0, 2.0**-2), (f32(31.99), 2.0**-3), (32.0, 2.0**-2)):
            ok = verdict([m, m - 2 * u], 1)
            bad = verdict([m, f32(m - 2 * u - 2.0**-10)], 1)
            assert ok["passed"] and ok["u"] == u and ok["threshold"] == 2 * u, (m, ok)
            assert not bad["passed"], (m, bad)
        return "max 10, 20, 40, 31.99, 32: exactly 2u passes, 2u+2^-10 fails"

    @case("compare_prompt: identical passes; k and positions; later positions are not compared; lengths")
    def _() -> str:
        a = nc.compare_prompt([5, 6, 7], [5, 6, 7], mps_nonfinite_steps=[], cpu_nonfinite_steps=[], cpu_row_at=lambda k: [])
        assert a["passed"] and a["identical"] and a["k"] is None and a["tokens_compared"] == 3
        row = [0.0] * 10
        row[3] = 5.0
        row[4] = 4.9  # 5.0: u=2^-5 (4<=5<8 gives exponent 2 -> u = 2^-5), 2u = 2^-4 = 0.0625
        b = nc.compare_prompt([1, 4, 99], [1, 3, 0], mps_nonfinite_steps=[], cpu_nonfinite_steps=[],
                              cpu_row_at=lambda k: row if k == 1 else [])
        assert b["k"] == 1 and b["t"] == 4 and b["reference_argmax"] == 3 and b["tokens_compared"] == 2
        assert b["passed"] is False and abs(b["max_r_minus_r_t"] - 0.1) < 1e-6 and b["u"] == 2.0**-5
        c = nc.compare_prompt([1, 2], [1, 2, 3], mps_nonfinite_steps=[], cpu_nonfinite_steps=[], cpu_row_at=lambda k: [])
        assert not c["passed"] and c["reason"] == "LENGTH_MISMATCH_WITHOUT_TOKEN_DIFFERENCE"
        return "k=1, t=4, argmax=3, compared=2; length mismatch refused"

    @case("record writer refuses to overwrite; attempts are kept with new numbers")
    def _() -> str:
        d = Path(STATE["scratch"]) / "records"
        p = d / "r.json"
        common.write_record_exclusive(p, {"a": 1})
        try:
            common.write_record_exclusive(p, {"a": 2})
        except FileExistsError:
            pass
        else:
            raise AssertionError("overwrite was allowed")
        assert json.loads(p.read_text()) == {"a": 1}
        p1, _ = common.write_new_attempt_record(d, "step", {"x": 1})
        p2, _ = common.write_new_attempt_record(d, "step", {"x": 2})
        assert p1.name == "step.attempt001.json" and p2.name == "step.attempt002.json"
        assert json.loads(p1.read_text())["x"] == 1
        return "FileExistsError; attempt001 and attempt002 kept"

    @case("memory: lifetime max is a high-water mark and tracks an allocation; vm_stat parser")
    def _() -> str:
        before = memory.phys_footprint_lifetime_max()
        blob = bytearray(300 * 1024 * 1024)
        for i in range(0, len(blob), 4096):
            blob[i] = 1
        mid = memory.phys_footprint_lifetime_max()
        cur = memory.phys_footprint_current()
        del blob
        after = memory.phys_footprint_lifetime_max()
        assert mid - before > 200 * 1024 * 1024, (before, mid)
        assert after >= mid and cur <= after
        sample = ("Mach Virtual Memory Statistics: (page size of 16384 bytes)\nPages free: 1000.\n"
                  "Pages active: 5.\nPages inactive: 200.\nPages speculative: 30.\nPages purgeable: 7.\n")
        fm = memory.free_memory_from_vm_stat(sample)
        assert fm["strict_bytes"] == 1030 * 16384 and fm["available_bytes"] == 1237 * 16384
        live = memory.free_memory()
        assert live["strict_bytes"] > 0
        return f"+{(mid - before) / 2**20:.0f} MiB seen; live strict free {live['strict_bytes'] / 2**30:.1f} GiB"

    @case("prompts file: list and object forms load; wrong hash, count, role, id are refused")
    def _() -> str:
        d = Path(STATE["scratch"]) / "prompts"
        d.mkdir(parents=True, exist_ok=True)
        cfg = STATE["config"]
        obj = prompts_obj()
        data = json.dumps(obj).encode()
        p = d / "obj.json"
        p.write_bytes(data)
        pf = __import__("studies.m0.loadgate.prompts", fromlist=["x"]).load_prompts_file(p, common.sha256_bytes(data), cfg)
        assert len(pf["prompts"]) == 3 and pf["template_example"]["id"] == "template_example"
        lst = json.dumps(obj["prompts"]).encode()
        (d / "list.json").write_bytes(lst)
        from .prompts import load_prompts_file as lp

        assert len(lp(d / "list.json", common.sha256_bytes(lst), cfg)["prompts"]) == 3
        bad_cases = {
            "hash": (data, "0" * 64),
            "count": (json.dumps(obj["prompts"][:2]).encode(), None),
            "role": (json.dumps([{**obj["prompts"][0], "messages": [{"role": "bot", "content": "x"}]}] + obj["prompts"][1:]).encode(), None),
            "dup": (json.dumps([obj["prompts"][0]] * 3).encode(), None),
            "badid": (json.dumps([{**obj["prompts"][0], "id": "a/b"}] + obj["prompts"][1:]).encode(), None),
            "newtokens": (json.dumps({**obj, "new_tokens": 65}).encode(), None),
        }
        for name, (blob, given) in bad_cases.items():
            pth = d / f"bad_{name}.json"
            pth.write_bytes(blob)
            try:
                lp(pth, given or common.sha256_bytes(blob), cfg)
            except GateRefusal as exc:
                assert exc.code in ("PROMPTS_HASH", "PROMPTS_FORMAT"), exc.code
            else:
                raise AssertionError(f"{name} was accepted")
        return f"{len(bad_cases)} bad files refused"

    @case("predict_peak: linear extrapolation from completed runs only")
    def _() -> str:
        hist = [{"completed": True, "batch_size": 1, "lifetime_max_after_bytes": 12 * 2**30}]
        assert sizing.predict_peak([], 10 * 2**30, 1) is None
        assert sizing.predict_peak(hist, 10 * 2**30, 4) == 10 * 2**30 + 4 * 2 * 2**30
        assert sizing.predict_peak([{"completed": False, "batch_size": 1}], 0, 2) is None
        return "10 GiB base + 2 GiB per sequence: batch 4 -> 18 GiB"


def cases_directory(spec: dict[str, Any], kind: str) -> None:
    scratch = Path(STATE["scratch"])
    plan, recorded = plan_entry_from_dir(spec)
    base = Path(spec["local_path"])

    def variant(name: str, mutate: Callable[[Path], None], ignore: tuple[str, ...] = ()) -> Path:
        d = scratch / f"dir_{kind}_{name}"
        shutil.copytree(base, d, ignore=shutil.ignore_patterns(*ignore) if ignore else None)
        mutate(d)
        return d

    @case(f"[{kind}] directory: exact files, sizes and hashes verify; repository-code check passes")
    def _() -> str:
        rep = load.verify_directory(base, plan, recorded, rehash=True)
        load.check_repository_code_free(base, spec["expected_model_type"])
        return f"{len(rep['files'])} files, weights re-hashed"

    def must_refuse(d: Path, problem: str, rehash: bool = True) -> None:
        try:
            load.verify_directory(d, plan, recorded, rehash=rehash)
        except GateRefusal as exc:
            got = {p["problem"] for p in exc.detail["problems"]}
            assert problem in got, (problem, got)
        else:
            raise AssertionError(f"{problem} was not refused")

    @case(f"[{kind}] directory: a .py file, a pickle, a non-allowlisted file, a subdirectory are refused")
    def _() -> str:
        must_refuse(variant("py", lambda d: (d / "evil.py").write_text("print(1)\n")), "FORBIDDEN_SUFFIX")
        must_refuse(variant("pkl", lambda d: (d / "w.pkl").write_bytes(b"x")), "FORBIDDEN_SUFFIX")
        must_refuse(variant("bin", lambda d: (d / "pytorch_model.bin").write_bytes(b"x")), "FORBIDDEN_SUFFIX")
        must_refuse(variant("extra", lambda d: (d / "notes.txt").write_text("x")), "NOT_ALLOWLISTED")
        must_refuse(variant("sub", lambda d: (d / "sub").mkdir()), "SUBDIRECTORY")
        return "py, pkl, bin, txt, subdirectory"

    @case(f"[{kind}] directory: missing file, wrong size and (with --rehash) wrong hash are refused")
    def _() -> str:
        must_refuse(variant("missing", lambda d: None, ignore=("config.json",)), "MISSING")
        wf = next(f["path"] for f in plan["files"] if f["path"].endswith(".safetensors"))

        def grow(d: Path) -> None:
            with open(d / wf, "ab") as fh:
                fh.write(b"\0")

        must_refuse(variant("size", grow), "SIZE_MISMATCH", rehash=False)

        def flip(d: Path) -> None:
            raw = bytearray((d / wf).read_bytes())
            raw[-1] ^= 1
            (d / wf).write_bytes(bytes(raw))

        d = variant("hash", flip)
        must_refuse(d, "HASH_MISMATCH", rehash=True)
        # By default a weight file's recorded hash is reused and only its size is compared: stated, not hidden.
        rep = load.verify_directory(d, plan, recorded, rehash=False)
        assert rep["files"][wf]["hash_checked"].startswith("reused")
        # A small file is always re-hashed.
        def tamper_cfg(dd: Path) -> None:
            raw = bytearray((dd / "tokenizer_config.json").read_bytes())
            raw[-3] = ord("x") if raw[-3] != ord("x") else ord("y")
            (dd / "tokenizer_config.json").write_bytes(bytes(raw))

        must_refuse(variant("cfghash", tamper_cfg), "HASH_MISMATCH", rehash=False)
        return "missing, size, hash (rehash), small-file hash (always); default reuse stated in the report"

    @case(f"[{kind}] directory: the environment check refuses a set fallback variable and missing offline flags")
    def _() -> str:
        keep = {k: os.environ.get(k) for k in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE", "PYTORCH_ENABLE_MPS_FALLBACK")}
        try:
            load.require_offline_environment(STATE["config"])
            os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
            try:
                load.require_offline_environment(STATE["config"])
            except GateRefusal:
                pass
            else:
                raise AssertionError("fallback variable accepted")
            del os.environ["PYTORCH_ENABLE_MPS_FALLBACK"]
            os.environ["HF_HUB_OFFLINE"] = "0"
            try:
                load.require_offline_environment(STATE["config"])
            except GateRefusal:
                pass
            else:
                raise AssertionError("HF_HUB_OFFLINE=0 accepted")
        finally:
            for k, v in keep.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        return "refused PYTORCH_ENABLE_MPS_FALLBACK set and HF_HUB_OFFLINE=0"


def cases_gate(spec: dict[str, Any], kind: str, dev: str) -> None:
    config = STATE["config"]
    scratch = Path(STATE["scratch"])
    if dev == "cpu":
        spec = dict(spec, cpu_reference_dtype="bfloat16")
    base = Path(spec["local_path"])

    @case(f"[{kind}/{dev}] load by the recipe: parameters bfloat16, inv_freq float32 on the device, gate passes")
    def _() -> str:
        model = load_system(spec, config, dev)
        res = gate(model, spec, config, dev)
        assert res["passed"], res["failures"]
        counts = res["dtype_counts"]
        assert set(counts) == {"torch.bfloat16", "torch.float32"}, counts
        ex = res["exception_results"][0]
        assert ex["equal_bit_for_bit_to_recomputation"] and ex["transcription_equals_library_function_bit_for_bit"]
        assert res["library_state"]["attn_implementation"] == "sdpa"
        loc = ex["formula_location"]
        STATE[f"table_{kind}_{dev}"] = res["table_sha256"]
        rel = loc["file"].split("site-packages/")[-1]
        return (f"{res['parameter_tensor_count']} params {res['parameter_total']}, dtypes {counts}, "
                f"table {res['table_sha256'][:12]}, formula at {rel}:{loc['formula_line']}")

    @case(f"[{kind}/{dev}] a second load gives the same table hash (addendum 3.2: again after every load)")
    def _() -> str:
        model = load_system(spec, config, dev)
        res = gate(model, spec, config, dev)
        assert res["passed"] and res["table_sha256"] == STATE[f"table_{kind}_{dev}"]
        return res["table_sha256"][:12]

    def fresh() -> Any:
        return load_system(spec, config, dev)

    @case(f"[{kind}/{dev}] REFUSES after model.to(dtype=bfloat16) (inv_freq becomes bfloat16: the trap)")
    def _() -> str:
        model = fresh()
        model = model.to(dtype=torch.bfloat16)
        res = gate(model, spec, config, dev)
        assert not res["passed"]
        expect_refusal(res["failures"], "LISTED_DTYPE")
        return "codes " + ",".join(sorted({f["code"] for f in res["failures"]}))

    @case(f"[{kind}/{dev}] REFUSES when one parameter is float32 / when one is float16")
    def _() -> str:
        for dt, code in ((torch.float32, "PARAM_DTYPE"), (torch.float16, "PARAM_DTYPE")):
            model = fresh()
            p = model.model.layers[0].mlp.up_proj.weight if hasattr(model.model.layers[0].mlp, "up_proj") else \
                model.model.layers[0].mlp.gate_up_proj.weight
            p.data = p.data.to(dt)
            res = gate(model, spec, config, dev)
            assert not res["passed"]
            expect_refusal(res["failures"], code)
        return "float32 and float16 parameter each refused"

    @case(f"[{kind}/{dev}] REFUSES when autocast is on (cpu and mps planted); assert_autocast_off raises")
    def _() -> str:
        model = fresh()
        planted = []
        for dev_type, dt in (("cpu", torch.bfloat16), ("mps", torch.float16)):
            if dev_type == "mps" and not torch.backends.mps.is_available():
                continue
            with torch.autocast(device_type=dev_type, dtype=dt):
                res = gate(model, spec, config, dev)
                assert not res["passed"], dev_type
                expect_refusal(res["failures"], "AUTOCAST_ON")
                try:
                    dtype_gate.assert_autocast_off("test")
                except GateRefusal as exc:
                    assert exc.code == "AUTOCAST_ON"
                else:
                    raise AssertionError("assert_autocast_off did not raise")
            planted.append(dev_type)
        assert gate(model, spec, config, dev)["passed"]
        return f"planted for {planted}"

    @case(f"[{kind}/{dev}] REFUSES when attn_implementation is not sdpa (eager)")
    def _() -> str:
        cls = load.model_class(spec)
        dtype = torch.bfloat16
        model = cls.from_pretrained(str(base), dtype=dtype, trust_remote_code=False, local_files_only=True,
                                    attn_implementation="eager")
        if dev == "mps":
            model = model.to("mps")
        res = gate(model, spec, config, dev)
        assert not res["passed"]
        expect_refusal(res["failures"], "ATTN_IMPLEMENTATION")
        return res["library_state"]["attn_implementation"]

    @case(f"[{kind}/{dev}] inv_freq value test: correct passes bit for bit; bf16 round trip, one-ulp change refused")
    def _() -> str:
        model = fresh()
        buf = model.model.rotary_emb.inv_freq
        assert gate(model, spec, config, dev)["passed"]
        saved = buf.clone()
        rt = buf.to(torch.bfloat16).to(torch.float32)  # cast down and back up, dtype float32 again
        assert not torch.equal(rt.cpu(), saved.cpu()), "tiny shapes happened to survive bf16: test not informative"
        model.model.rotary_emb.inv_freq = rt.to(buf.device)
        res = gate(model, spec, config, dev)
        assert not res["passed"]
        expect_refusal(res["failures"], "INV_FREQ_VALUE")
        bumped = saved.clone().cpu()
        bumped.view(torch.int32)[0] += 1
        model.model.rotary_emb.inv_freq = bumped.to(buf.device)
        res = gate(model, spec, config, dev)
        expect_refusal(res["failures"], "INV_FREQ_VALUE")
        return "bf16 round trip and +1 ulp refused; recomputation is on CPU"

    @case(f"[{kind}/{dev}] exceptions: unlisted buffer, absent listed buffer, parameter named as exception")
    def _() -> str:
        model = fresh()
        model.register_buffer("junk", torch.zeros(2, dtype=torch.bfloat16, device=model.lm_head.weight.device))
        expect_refusal(gate(model, spec, config, dev)["failures"], "BUFFER_NOT_LISTED")
        model = fresh()
        del model.model.rotary_emb._buffers["inv_freq"]
        expect_refusal(gate(model, spec, config, dev)["failures"], "LISTED_BUFFER_ABSENT")
        model = fresh()
        bad = dict(spec, allowed_dtype_exceptions=[{**spec["allowed_dtype_exceptions"][0],
                   "name": "model.embed_tokens.weight"}])
        res = gate(model, bad, config, dev)
        expect_refusal(res["failures"], "PARAM_IS_EXCEPTION")
        return "BUFFER_NOT_LISTED, LISTED_BUFFER_ABSENT, PARAM_IS_EXCEPTION"

    @case(f"[{kind}/{dev}] exceptions: wrong listed device, dtype or shape in the list are refused")
    def _() -> str:
        model = fresh()
        e = spec["allowed_dtype_exceptions"][0]
        wrong_shape = dict(spec, allowed_dtype_exceptions=[{**e, "shape": [e["shape"][0] + 1]}])
        expect_refusal(gate(model, wrong_shape, config, dev)["failures"], "LISTED_SHAPE")
        wrong_dtype = dict(spec, allowed_dtype_exceptions=[{**e, "dtype": "torch.bfloat16"}])
        expect_refusal(gate(model, wrong_dtype, config, dev)["failures"], "LISTED_DTYPE")
        other = "cpu" if dev == "mps" else "mps"
        key = "device_system" if dev == "mps" else "device_cpu_reference"
        wrong_dev = dict(spec, allowed_dtype_exceptions=[{**e, key: other}])
        expect_refusal(gate(model, wrong_dev, config, dev)["failures"], "LISTED_DEVICE")
        return "shape, dtype, device"

    @case(f"[{kind}/{dev}] headers: recorded count, listing hash, a tampered shape and a tie flip are refused")
    def _() -> str:
        model = fresh()
        expect_refusal(gate(model, dict(spec, header_parameter_count=spec["header_parameter_count"] + 1),
                            config, dev)["failures"], "HEADER_RECORDED_PARAMS")
        expect_refusal(gate(model, dict(spec, header_listing_sha256="0" * 64), config, dev)["failures"],
                       "HEADER_RECORDED_LISTING")
        expect_refusal(gate(model, dict(spec, tied_output_head=not spec["tied_output_head"]), config, dev)["failures"],
                       "TIE")
        model.model.layers[0].self_attn.o_proj.weight.data = torch.zeros(5, 5, dtype=torch.bfloat16,
                                                                          device=model.lm_head.weight.device)
        expect_refusal(gate(model, spec, config, dev)["failures"], "HEADER_SHAPE", "PARAM_COUNT")
        return "counts, listing, tie, shape"

    @case(f"[{kind}/{dev}] library state: quantizer, quantization_config, census, matmul precision, fallback env")
    def _() -> str:
        model = fresh()
        model.hf_quantizer = object()
        expect_refusal(gate(model, spec, config, dev)["failures"], "QUANTIZER")
        model = fresh()
        model.config.quantization_config = {"quant_method": "bnb"}
        expect_refusal(gate(model, spec, config, dev)["failures"], "QUANTIZATION_CONFIG")
        model = fresh()
        model.model.layers[0].extra = torch.nn.Dropout(0.1)
        expect_refusal(gate(model, spec, config, dev)["failures"], "CENSUS")
        model = fresh()
        old = torch.get_float32_matmul_precision()
        torch.set_float32_matmul_precision("high")  # self-check only; never in registered code
        try:
            expect_refusal(gate(model, spec, config, dev)["failures"], "MATMUL_PRECISION")
        finally:
            torch.set_float32_matmul_precision(old)
        os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
        try:
            expect_refusal(gate(model, spec, config, dev)["failures"], "MPS_FALLBACK_ENV")
        finally:
            del os.environ["PYTORCH_ENABLE_MPS_FALLBACK"]
        res = gate(model, spec, config, dev)
        assert res["library_state"]["float32_matmul_precision"] == "highest"
        return "all five refused; matmul precision recorded as not evidence"

    if dev == "mps":

        @case(f"[{kind}/{dev}] REFUSES a model left on the cpu when mps is the device of record")
        def _() -> str:
            model = fresh().to("cpu")
            expect_refusal(gate(model, spec, config, dev)["failures"], "PARAM_DEVICE", "LISTED_DEVICE")
            return "PARAM_DEVICE, LISTED_DEVICE"
    else:

        @case(f"[{kind}/{dev}] CPU reference in float32: widening load passes the gate with float32 parameters")
        def _() -> str:
            s32 = dict(spec, cpu_reference_dtype="float32")
            model = load_system(s32, config, "cpu")
            res = gate(model, s32, config, "cpu")
            assert res["passed"], res["failures"]
            assert res["dtype_counts"] == {"torch.float32": res["parameter_tensor_count"] + 1}
            # the same model is refused if the gate expects bfloat16
            expect_refusal(gate(model, spec, config, "cpu")["failures"], "PARAM_DTYPE")
            return f"{res['parameter_tensor_count']} float32 parameters + float32 inv_freq"
    del scratch


def cases_generation(spec: dict[str, Any], kind: str, dev: str) -> None:
    config = STATE["config"]
    if dev == "cpu":
        spec = dict(spec, cpu_reference_dtype="bfloat16")
    dtype_str = "torch.bfloat16"
    ids_prompt = None
    from transformers import GenerationConfig, LogitsProcessorList, TemperatureLogitsWarper

    from . import generation

    tok, _ = load.load_tokenizer(spec)
    ids_prompt = template_check.render_ids(tok, [{"role": "user", "content": "what is the colour of the lamp"}])
    frozen = spec["scored_config_fingerprint_sha256"]

    def run(model: Any, cfg: Any, *, kind_: str = "scored", new: int = 8, batch: int = 1, rows: bool = True,
            frozen_: str | None = None) -> dict[str, Any]:
        return generation.generate_guarded(
            model, spec, cfg, kind=kind_, prompt_ids=ids_prompt, batch_size=batch, device_kind=dev,
            expected_logits_dtype=dtype_str, max_new_tokens=new, frozen_sha256=frozen_ or frozen,
            keep_rows=rows, deadline=common.Deadline(120),
        )

    def refuses(model: Any, cfg: Any, code: str, **kw: Any) -> str:
        try:
            run(model, cfg, **kw)
        except GateRefusal as exc:
            assert exc.code == code, (exc.code, exc.message)
            return exc.message[:120]
        raise AssertionError(f"no refusal ({code})")

    model = load_system(spec, config, dev)

    @case(f"[{kind}/{dev}] scored guard passes; no logits processors; logits bfloat16 on device; ids int64; cache dtype")
    def _() -> str:
        cfg = genconfig.build_scored_config(spec, 8)
        res = run(model, cfg)
        g = res["guard"]
        assert g["logits_processors"] == [] and g["pre_call"]["min_new_tokens"] is None and g["pre_call"]["min_length"] == 0
        assert g["in_call"]["min_length"] == 0 and g["in_call"]["fingerprint"] == frozen
        ff = res["first_forward"]
        assert ff["logits_dtype"] == dtype_str and ff["logits_device"].startswith(dev), ff
        assert ff["cache"]["keys_dtype"] == dtype_str, ff
        assert res["generated_dtype"] == "torch.int64"
        assert len(res["rows"]) == len(res["new_ids"][0]) and all(s["finite"] for s in res["steps"])
        return f"{len(res['new_ids'][0])} tokens; cache {ff['cache']['class']} {ff['cache']['keys_dtype']}; guard autocast {g['autocast_before']}"

    @case(f"[{kind}/{dev}] processors_expected: sizing call yields exactly the two minimum-length processors")
    def _() -> str:
        cfg = genconfig.build_sizing_config(spec, 8)
        res = run(model, cfg, kind_="sizing", rows=False)
        assert res["guard"]["logits_processors"] == genconfig.EXPECTED_PROCESSORS["sizing"], res["guard"]
        assert res["guard"]["in_call"]["min_length"] == 8 + len(ids_prompt)
        return str(res["guard"]["logits_processors"])

    @case(f"[{kind}/{dev}] scored guard REFUSES: min_new_tokens set, min_length set, do_sample, repetition_penalty, temperature, top_k, top_p")
    def _() -> str:
        outs = []
        base_kw = genconfig._base_kwargs(spec, 8)
        variants = {
            "min_new_tokens": dict(min_new_tokens=8),
            "min_length": dict(min_length=3),
            "do_sample": dict(do_sample=True),
            "repetition_penalty": dict(repetition_penalty=1.1),
            "temperature": dict(temperature=0.7),
            "top_k": dict(top_k=20),
            "top_p": dict(top_p=0.8),
            "num_beams": dict(num_beams=2, do_sample=False),
            "suppress_tokens": dict(suppress_tokens=[5]),
            "eos": dict(eos_token_id=[spec["eos_token_ids"][0]]),
        }
        for name, over in variants.items():
            cfg = GenerationConfig(**{**base_kw, **over})
            outs.append(f"{name}: " + refuses(model, cfg, "SCORED_CALL_GUARD")[:70])
        return f"{len(variants)} configs refused"

    @case(f"[{kind}/{dev}] sizing config is refused by the scored guard, and a scored config by the sizing guard")
    def _() -> str:
        refuses(model, genconfig.build_sizing_config(spec, 8), "SCORED_CALL_GUARD")
        refuses(model, genconfig.build_scored_config(spec, 8), "SIZING_CALL_GUARD", kind_="sizing")
        s, z = genconfig.build_scored_config(spec, 8), genconfig.build_sizing_config(spec, 8)
        assert genconfig.full_hash(s) != genconfig.full_hash(z)
        assert genconfig.fingerprint(z, kind="sizing") == genconfig.fingerprint(s, kind="scored") == frozen
        assert s is not z and z.min_new_tokens == 8 and s.min_new_tokens is None
        return "full hashes differ; fingerprints equal once min keys are ignored"

    @case(f"[{kind}/{dev}] a logits processor added behind the config's back is caught inside the call")
    def _() -> str:
        cfg = genconfig.build_scored_config(spec, 8)
        try:
            with dtype_gate.scored_call_guard(model, cfg, spec, max_new_tokens=8, frozen_sha256=frozen):
                ids = torch.tensor([ids_prompt], device=dev)
                model.generate(input_ids=ids, attention_mask=torch.ones_like(ids), generation_config=cfg,
                               use_model_defaults=False,
                               logits_processor=LogitsProcessorList([TemperatureLogitsWarper(0.5)]))
        except GateRefusal as exc:
            assert exc.code == "LOGITS_PROCESSORS", exc.code
            return exc.message[:100]
        raise AssertionError("an extra processor was not caught")

    @case(f"[{kind}/{dev}] Qwen-style shipped defaults in the model's own generation config do not leak (use_model_defaults=False)")
    def _() -> str:
        m = load_system(spec, config, dev)
        m.generation_config = GenerationConfig(
            do_sample=True, temperature=0.7, top_p=0.8, top_k=20, repetition_penalty=1.1,
            eos_token_id=spec["eos_token_ids"], pad_token_id=spec["pad_token_id"], transformers_version="4.57.1",
        )
        cfg = genconfig.build_scored_config(spec, 8)
        merged, _ = m._prepare_generation_config(cfg, use_model_defaults=None)  # the trap, shown
        assert merged.repetition_penalty == 1.1 and merged.do_sample is True, "the trap did not appear"
        res = run(m, cfg)
        assert res["guard"]["logits_processors"] == []
        return "with use_model_defaults=None the library merged rep.penalty 1.1 + do_sample; the guarded path did not"

    @case(f"[{kind}/{dev}] autocast open around a call is refused (before the call)")
    def _() -> str:
        cfg = genconfig.build_scored_config(spec, 8)
        with torch.autocast(device_type="cpu", dtype=torch.bfloat16):
            msg = refuses(model, cfg, "AUTOCAST_ON")
        return msg

    @case(f"[{kind}/{dev}] forced length: scored stops at EOS, sizing (min_new_tokens = max_new_tokens) reaches full length")
    def _() -> str:
        m = load_system(spec, config, dev)
        eos = spec["eos_token_ids"][0]
        with torch.no_grad():
            ids = torch.tensor([ids_prompt], device=dev)
            h = m.model(input_ids=ids).last_hidden_state[0, -1].float()
            head = m.lm_head.weight
            new = torch.zeros(head.shape, dtype=head.dtype, device=head.device)
            new[eos] = (50.0 * torch.sign(h)).to(head.dtype)
            m.lm_head.weight = torch.nn.Parameter(new)  # untied copy: this model is for this case only
        r1 = run(m, genconfig.build_scored_config(spec, 8))
        assert len(r1["new_ids"][0]) < 8 and r1["new_ids"][0][-1] in spec["eos_token_ids"], r1["new_ids"]
        r2 = run(m, genconfig.build_sizing_config(spec, 8), kind_="sizing", rows=False)
        assert len(r2["new_ids"][0]) == 8
        r3 = run(m, genconfig.build_sizing_config(spec, 8), kind_="sizing", rows=False, batch=3)
        assert [len(x) for x in r3["new_ids"]] == [8, 8, 8]
        return f"scored stopped after {len(r1['new_ids'][0])} token(s); sizing gave 8 (batch 1) and 8,8,8 (batch 3)"

    @case(f"[{kind}/{dev}] deadline stops generation; the footprint cap aborts at a step boundary")
    def _() -> str:
        cfg = genconfig.build_scored_config(spec, 8)
        try:
            generation.generate_guarded(
                model, spec, cfg, kind="scored", prompt_ids=ids_prompt, batch_size=1, device_kind=dev,
                expected_logits_dtype=dtype_str, max_new_tokens=8, frozen_sha256=frozen, keep_rows=False,
                deadline=common.Deadline(1e-9))
        except common.DeadlineExceeded:
            pass
        else:
            raise AssertionError("deadline ignored")
        try:
            generation.generate_guarded(
                model, spec, cfg, kind="scored", prompt_ids=ids_prompt, batch_size=1, device_kind=dev,
                expected_logits_dtype=dtype_str, max_new_tokens=8, frozen_sha256=frozen, keep_rows=False,
                deadline=common.Deadline(60), footprint_cap_bytes=1)
        except GateRefusal as exc:
            assert exc.code == "MEMORY_HARD_CAP"
        else:
            raise AssertionError("cap ignored")
        return "DeadlineExceeded and MEMORY_HARD_CAP raised"


def cases_numerical(spec: dict[str, Any], kind: str, dev: str) -> None:
    config = STATE["config"]
    scratch = Path(STATE["scratch"])
    out = scratch / f"num_{kind}_{dev}"
    prompts = prompts_obj()["prompts"]
    psha = "ab" * 32
    ref_spec = dict(spec, cpu_reference_dtype="float32")
    sys_spec = dict(spec, cpu_reference_dtype="bfloat16")
    tok, _ = load.load_tokenizer(spec)
    scored = genconfig.build_scored_config(spec, 8)
    frozen = spec["scored_config_fingerprint_sha256"]

    def unit(model: Any, s: dict[str, Any], device: str, prompt: dict[str, Any], out_dir: Path) -> dict[str, Any]:
        return numerical_check.run_unit(
            model=model, tokenizer=tok, spec=s, config=config, model_key=kind, prompt=prompt, device_kind=device,
            out_dir=out_dir, prompts_sha256=psha, table_sha256="t" * 64, scored_cfg=scored, frozen_sha256=frozen,
            deadline=common.Deadline(300))

    @case(f"[{kind}/{dev}] numerical units: system side, then CPU float32 reference; verdicts recomputed from the sidecar rows")
    def _() -> str:
        if dev == "mps":
            sysm = load_system(spec, config, "mps")
            for p in prompts:
                unit(sysm, spec, "mps", p, out)
        else:  # no MPS here: the system side is emulated by CPU bfloat16 and filed as the 'mps' unit
            sysm = load_system(sys_spec, config, "cpu")
            tmp = scratch / f"num_{kind}_{dev}_sys"
            for p in prompts:
                rec = numerical_check.run_unit(
                    model=sysm, tokenizer=tok, spec=sys_spec, config=config, model_key=kind, prompt=p,
                    device_kind="cpu", out_dir=tmp, prompts_sha256=psha, table_sha256="t" * 64,
                    scored_cfg=scored, frozen_sha256=frozen, deadline=common.Deadline(300), reference=False)
                rec["device"] = "mps (EMULATED on cpu bfloat16 in the self-check)"
                common.write_record_exclusive(numerical_check.unit_path(out, kind, p["id"], "mps"), rec)
        refm = load_system(ref_spec, config, "cpu")
        notes = []
        for p in prompts:
            rec = unit(refm, ref_spec, "cpu", p, out)
            v = rec["verdict"]
            assert rec["first_forward"]["logits_dtype"] == "torch.float32" and rec["n_generated"] >= 1
            if v["identical"]:
                assert v["passed"] and v["k"] is None
                notes.append("identical")
            else:
                side = Path(out / kind / "numerical" / rec["reference_row_at_k"]["file"])
                raw = side.read_bytes()
                assert common.sha256_bytes(raw) == rec["reference_row_at_k"]["sha256"]
                row = list(struct.unpack(f"<{len(raw) // 4}f", raw))
                again = numerical_check.first_difference_verdict(row, v["t"])
                assert again["passed"] == v["passed"] and again["max_r_minus_r_t"] == v["max_r_minus_r_t"]
                for key in ("k", "t", "reference_argmax", "max_r_minus_r_t", "u", "tokens_compared"):
                    assert key in v, key
                notes.append(f"k={v['k']} gap={v['max_r_minus_r_t']:.4f} u={v['u']} {'pass' if v['passed'] else 'FAIL'}")
        summ = numerical_check.summarise(out, kind, [p["id"] for p in prompts])
        assert summ["complete"] and summ["n_pass"] + summ["n_fail"] == len(prompts)
        return "; ".join(notes) + " (verdicts are on a random tiny model: not evidence about any real model)"

    @case(f"[{kind}/{dev}] numerical units: a reference that differs (perturbed head) gives k, t, argmax, gap, u and a verdict equal to the recomputation")
    def _() -> str:
        out2 = scratch / f"num_{kind}_{dev}_perturbed"
        n_diff = 0
        notes = []
        for seed in range(3):
            refm = load_system(ref_spec, config, "cpu")
            torch.manual_seed(100 + seed)
            head = refm.lm_head.weight
            new = head.detach().clone() + 0.4 * torch.randn_like(head)
            refm.lm_head.weight = torch.nn.Parameter(new)  # untied copy: reference for this case only
            out_s = out2 / f"seed{seed}"
            for p in prompts:
                src = numerical_check.unit_path(out, kind, p["id"], "mps")
                dst = numerical_check.unit_path(out_s, kind, p["id"], "mps")
                common.write_record_exclusive(dst, json.loads(src.read_text()))
                rec = unit(refm, ref_spec, "cpu", p, out_s)
                v = rec["verdict"]
                if v["identical"]:
                    continue
                n_diff += 1
                raw = (out_s / kind / "numerical" / rec["reference_row_at_k"]["file"]).read_bytes()
                row = list(struct.unpack(f"<{len(raw) // 4}f", raw))
                again = numerical_check.first_difference_verdict(row, v["t"])
                assert again == {k: v[k] for k in again}, (again, v)
                mps_ids = json.loads(dst.read_text())["generated_ids"]
                assert v["k"] == next(i for i in range(min(len(mps_ids), rec["n_generated"]))
                                      if mps_ids[i] != rec["generated_ids"][i])
                assert v["t"] == mps_ids[v["k"]] and v["tokens_compared"] == v["k"] + 1
                assert v["passed"] == (v["max_r_minus_r_t"] <= 2 * v["u"])
                notes.append(f"k={v['k']} t={v['t']} argmax={v['reference_argmax']} gap={v['max_r_minus_r_t']:.3f} "
                             f"u={v['u']} {'pass' if v['passed'] else 'fail'}")
        assert n_diff >= 1, "no differing sequence was produced: the test is not informative"
        return f"{n_diff} differing prompt(s): " + "; ".join(notes[:4])

    @case(f"[{kind}/{dev}] numerical units: an existing record is never overwritten (FileExistsError); CPU unit needs the system unit")
    def _() -> str:
        refm = load_system(ref_spec, config, "cpu")
        try:
            unit(refm, ref_spec, "cpu", prompts[0], out)
        except FileExistsError:
            pass
        else:
            raise AssertionError("overwrote a unit record")
        try:
            unit(refm, ref_spec, "cpu", {**prompts[0], "id": "no_system_unit"}, out)
        except GateRefusal as exc:
            assert exc.code == "NO_MPS_UNIT"
        else:
            raise AssertionError("CPU unit ran without the system unit")
        return "FileExistsError; NO_MPS_UNIT"


def cases_template(spec: dict[str, Any], kind: str) -> None:
    scratch = Path(STATE["scratch"])
    tok, _ = load.load_tokenizer(spec)
    example = prompts_obj()["template_example"]

    @case(f"[{kind}] template: print-only mode gives the text hash and token count; compare mode matches / differs")
    def _() -> str:
        body = template_check.run_template_check(tok, spec["local_path"], kind, spec, example, None)
        assert body["mode"] == "print-only" and body["match"] is None and body["token_count"] == len(body["input_ids"])
        exp = {"schema": template_check.EXPECTED_SCHEMA, "template_example_id": example["id"],
               "template_example_messages_sha256": common.sha256_json(example["messages"]),
               "models": {kind: {"repo": spec["repo"], "revision": spec["revision"], "input_ids": body["input_ids"]}}}
        p = scratch / f"expected_{kind}.json"
        data = json.dumps(exp).encode()
        p.write_bytes(data)
        loaded = template_check.load_expected_ids(p, common.sha256_bytes(data))
        ok = template_check.run_template_check(tok, spec["local_path"], kind, spec, example, loaded)
        assert ok["match"] is True, ok["problems"]
        bad = json.loads(data)
        bad["models"][kind]["input_ids"] = body["input_ids"][:-1] + [body["input_ids"][-1] + 1]
        p2 = scratch / f"expected_{kind}_bad.json"
        d2 = json.dumps(bad).encode()
        p2.write_bytes(d2)
        res = template_check.run_template_check(tok, spec["local_path"], kind, spec, example,
                                                template_check.load_expected_ids(p2, common.sha256_bytes(d2)))
        assert res["match"] is False and res["first_difference_index"] == len(body["input_ids"]) - 1
        bad["template_example_messages_sha256"] = "0" * 64
        d3 = json.dumps(bad).encode()
        p3 = scratch / f"expected_{kind}_bad2.json"
        p3.write_bytes(d3)
        res3 = template_check.run_template_check(tok, spec["local_path"], kind, spec, example,
                                                 template_check.load_expected_ids(p3, common.sha256_bytes(d3)))
        assert res3["match"] is False
        try:
            template_check.load_expected_ids(p, "0" * 64)
        except GateRefusal as exc:
            assert exc.code == "EXPECTED_IDS_HASH"
        else:
            raise AssertionError("expected-ids hash not checked")
        return f"{body['token_count']} tokens, text sha {body['rendered_text_sha256'][:10]}; match True / False(first diff idx) / hash refusal"

    if kind == "glm":

        @case("[glm] template: two template texts exist; the library uses chat_template.jinja; both are recorded")
        def _() -> str:
            d = scratch / "dir_glm_two_templates"
            shutil.copytree(spec["local_path"], d)
            cfg_file = d / "tokenizer_config.json"
            cfg = json.loads(cfg_file.read_text())
            jinja = (d / "chat_template.jinja").read_text()
            cfg["chat_template"] = jinja.replace("<|assistant|>", "<|assistant|> ")  # the config's text differs
            cfg_file.write_text(json.dumps(cfg))
            s2 = dict(spec, local_path=str(d))
            tok2, rep = load.load_tokenizer(s2)
            body = template_check.run_template_check(tok2, str(d), "glm", s2, example, None)
            src = body["template_sources"]
            assert src["both_exist"] and src["used_by_loaded_tokenizer"] == "chat_template.jinja", src
            assert src["texts_identical"] is False
            assert set(body["variants"]) == {"tokenizer_config.json", "chat_template.jinja"}
            assert body["variants"]["chat_template.jinja"]["same_ids_as_loaded_tokenizer"] is True
            return (f"used {src['used_by_loaded_tokenizer']}; config-text ids same as used: "
                    f"{body['variants']['tokenizer_config.json']['same_ids_as_loaded_tokenizer']}")

    @case(f"[{kind}] tokenizer: loaded without repository code, padding_side explicit left, pad token present")
    def _() -> str:
        t, rep = load.load_tokenizer(spec)
        assert rep["padding_side"] == "left" and t.pad_token_id is not None and t.padding_side == "left"
        return f"{rep['tokenizer_class']}, pad id {rep['pad_token_id']}"


def cases_sizing(spec: dict[str, Any], kind: str, dev: str) -> None:
    config = STATE["config"]
    if dev == "cpu":
        spec = dict(spec, cpu_reference_dtype="bfloat16")  # the system dtype of record, on the cpu here
    tok, _ = load.load_tokenizer(spec)
    model = load_system(spec, config, dev)

    @case(f"[{kind}] sizing prompt: exactly the target length after the chat template; stable; hashed")
    def _() -> str:
        for target in (48, 64, 200):
            a = sizing.build_sizing_prompt(tok, sizing.DEFAULT_PASSAGE, target)
            b = sizing.build_sizing_prompt(tok, sizing.DEFAULT_PASSAGE, target)
            assert a["token_count"] == len(a["ids"]) == target and a["ids_sha256"] == b["ids_sha256"]
            direct = template_check.render_ids(tok, [{"role": "user", "content": " ".join(
                [sizing.DEFAULT_PASSAGE.split()[i % len(sizing.DEFAULT_PASSAGE.split())]
                 for i in range(a["n_words"])]) + sizing.FILLER * a["filler_tokens"]}])
            assert direct == a["ids"]
        return "48, 64, 200 tokens exactly"

    def sized(**mem: float) -> dict[str, Any]:
        cfg = copy.deepcopy(config)
        cfg["memory"].update(mem)
        return sizing.run_sizing(model=model, tokenizer=tok, spec=spec, config=cfg, prompts_passage=None,
                                 deadline=common.Deadline(300), device_kind=dev, free_reading="available",
                                 max_batch_size=4)

    @case(f"[{kind}/{dev}] sizing: batch search ascending, forced length, MEMORY reading, rule against 24 GiB")
    def _() -> str:
        res = sized()
        for mode in ("worked", "direct"):
            s = res["series"][mode]
            assert s["largest_power_of_two_within_rule"] == 4 and s["stopped_by"] == "operator_max_batch_size", s["stopped_by"]
            assert all(r["forced_length_reached"] and r["generated_lengths"] == [s["new_tokens"]] for r in s["runs"])
            assert all(r["guard"]["logits_processors"] == genconfig.EXPECTED_PROCESSORS["sizing"] for r in s["runs"])
        m = res["memory_at_batch_size_1"]
        assert m["measured"] and not m["exceeds_cap"] and m["memory_cause"] is None
        assert res["prompt"]["token_count"] == 48 and res["sizing_config"]["full_hash_differs_from_scored_config_hash"]
        peaks = [r["lifetime_max_after_bytes"] for r in res["series"]["worked"]["runs"]]
        assert peaks == sorted(peaks)
        return f"batch 1,2,4 all within; MEMORY batch-1 reading {m['lifetime_max_gib']:.2f} GiB (lifetime max incl. load)"

    @case(f"[{kind}/{dev}] sizing: the rule fails when the batch rule number is tiny; the cap triggers MEMORY")
    def _() -> str:
        res = sized(batch_gib=0.001)
        for mode in ("worked", "direct"):
            s = res["series"][mode]
            assert s["largest_power_of_two_within_rule"] is None and s["stopped_by"] == "rule_failed" and s["search_complete"]
        res2 = sized(peak_gib=0.001)
        m = res2["memory_at_batch_size_1"]
        assert m["exceeds_cap"] and m["memory_cause"].startswith("MEMORY")
        assert res2["series"]["worked"]["stopped_by"] == "aborted_at_hard_cap"
        return "batch rule fail -> None (complete); cap 0.001 GiB -> MEMORY, aborted at a step boundary"

    @case(f"[{kind}/{dev}] sizing: free memory below the margin stops the search before a run")
    def _() -> str:
        res = sized(free_margin_gib=100000)
        s = res["series"]["worked"]
        assert s["stopped_by"] == "free_memory_below_margin" and not s["runs"][0]["started"]
        return "stopped_by free_memory_below_margin"


def _toml_value(v: Any) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int | float):
        return repr(v)
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, list):
        return "[" + ", ".join(_toml_value(x) for x in v) + "]"
    raise TypeError(type(v))


def emit_toml(name: str, table: dict[str, Any], lines: list[str], array: bool = False) -> None:
    lines.append(f"\n[[{name}]]" if array else f"\n[{name}]")
    subs = []
    for k, v in table.items():
        if isinstance(v, dict):
            subs.append((k, v, False))
        elif isinstance(v, list) and v and isinstance(v[0], dict):
            subs.extend((k, item, True) for item in v)
        else:
            lines.append(f"{k} = {_toml_value(v)}")
    for k, v, is_array in subs:
        emit_toml(f"{name}.{k}", v, lines, is_array)


def cases_cli(spec: dict[str, Any], kind: str, dev: str) -> None:
    scratch = Path(STATE["scratch"])
    config = STATE["config"]
    key = f"tiny_{kind}"
    plan, _ = plan_entry_from_dir(spec)
    plan_path = scratch / f"plan_{kind}.json"
    plan_path.write_text(json.dumps({"models": [plan]}))
    sp = dict(spec, fetch_plan_path=str(plan_path), fetch_record_path=str(scratch / "no_fetch_record.jsonl"))
    cfg = tiny_config(config, {key: sp})
    lines: list[str] = []
    for section in ("meta", "stack", "numerical_check", "memory", "sizing", "scored_generation_config"):
        emit_toml(section, {k: v for k, v in cfg[section].items()}, lines)
    emit_toml("models", {key: sp}, lines)
    cfg_path = scratch / f"tiny_{kind}.toml"
    cfg_path.write_text("\n".join(lines) + "\n")
    pdata = json.dumps(prompts_obj()).encode()
    pfile = scratch / "prompts_tiny.json"
    pfile.write_bytes(pdata)
    psha = common.sha256_bytes(pdata)
    out = scratch / f"cli_{kind}_{dev}"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
               TOKENIZERS_PARALLELISM="false")
    env.pop("PYTORCH_ENABLE_MPS_FALLBACK", None)

    def cli(*args: str) -> tuple[int, str, str]:
        cmd = [sys.executable, "-m", "studies.m0.loadgate.run_load_gate", "--model", key, "--config", str(cfg_path),
               "--out", str(out), *args]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=600, env=env, cwd=str(common.REPO_ROOT))
        return p.returncode, p.stdout, p.stderr

    def record_of(stdout: str) -> dict[str, Any]:
        line = stdout.strip().splitlines()[-1]
        path = line.split("record=")[1].split(" sha256=")[0]
        data = Path(path).read_bytes()
        assert common.sha256_bytes(data) == line.split("sha256=")[1].split(" ")[0], "printed hash differs from the file"
        rec: dict[str, Any] = json.loads(data)
        return rec

    @case(f"[{kind}/{dev}] CLI dtype step: closed record, one printed line, exit 0; a repeat gives attempt 2 with the same table hash")
    def _() -> str:
        code, so, se = cli("--step", "dtype", "--device", dev, "--deadline-seconds", "300")
        assert code == 0, (code, so, se[-500:])
        assert len(so.strip().splitlines()) == 1 and so.startswith("record=")
        r1 = record_of(so)
        assert r1["result"]["dtype_gate"]["passed"] and r1["attempt"] == 1 and r1["exit_code"] == 0
        assert r1["environment"]["versions"]["torch"] and r1["code_sha256"] and r1["inputs"]["config_sha256"]
        code, so2, _ = cli("--step", "dtype", "--device", dev, "--deadline-seconds", "300",
                           "--expect-table-sha256", r1["result"]["dtype_gate"]["table_sha256"])
        r2 = record_of(so2)
        assert code == 0 and r2["attempt"] == 2
        assert r2["result"]["dtype_gate"]["table_sha256"] == r1["result"]["dtype_gate"]["table_sha256"]
        code, so3, _ = cli("--step", "dtype", "--device", dev, "--deadline-seconds", "300", "--expect-table-sha256", "0" * 64)
        r3 = record_of(so3)
        assert code == 11 and r3["attempt"] == 3 and r3["result"]["dtype_gate"]["table"]
        return "exit 0, 0, then 11 for a wrong expected table hash; attempts 1-3 kept"

    @case(f"[{kind}/{dev}] CLI: missing --deadline-seconds is a usage error (2); a deadline already passed gives exit 14")
    def _() -> str:
        code, so, se = cli("--step", "dtype", "--device", dev)
        assert code == 2 and "deadline-seconds" in se
        code, so, se = cli("--step", "dtype", "--device", dev, "--deadline-seconds", "0.000001")
        assert code == 14, (code, so, se[-300:])
        assert record_of(so)["status"].startswith("DEADLINE_REACHED")
        return "exit 2 and 14"

    @case(f"[{kind}/{dev}] CLI: a load that fails on the device (weights that do not fit the configuration) exits 15 with the traceback kept")
    def _() -> str:
        bad_dir = scratch / f"dir_{kind}_badcfg"
        shutil.copytree(spec["local_path"], bad_dir)
        cfgj = json.loads((bad_dir / "config.json").read_text())
        cfgj["intermediate_size"] = cfgj["intermediate_size"] + 8  # shapes no longer match the weights
        (bad_dir / "config.json").write_text(json.dumps(cfgj))
        bspec = dict(spec, local_path=str(bad_dir))
        bplan, _ = plan_entry_from_dir(bspec)
        bplan_path = scratch / f"plan_{kind}_bad.json"
        bplan_path.write_text(json.dumps({"models": [bplan]}))
        bspec.update(fetch_plan_path=str(bplan_path), fetch_record_path=str(scratch / "no_fetch_record.jsonl"))
        bcfg = tiny_config(config, {key: bspec})
        blines: list[str] = []
        for section in ("meta", "stack", "numerical_check", "memory", "sizing", "scored_generation_config"):
            emit_toml(section, dict(bcfg[section].items()), blines)
        emit_toml("models", {key: bspec}, blines)
        bpath = scratch / f"tiny_{kind}_bad.toml"
        bpath.write_text("\n".join(blines) + "\n")
        cmd = [sys.executable, "-m", "studies.m0.loadgate.run_load_gate", "--model", key, "--config", str(bpath),
               "--out", str(out), "--step", "dtype", "--device", dev, "--deadline-seconds", "300"]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=300, env=env, cwd=str(common.REPO_ROOT))
        assert p.returncode == 15, (p.returncode, p.stdout, p.stderr[-400:])
        rec = record_of(p.stdout)
        assert rec["result"]["exception"]["phase"] == "load" and "Traceback" in rec["result"]["exception"]["traceback"]
        return "exit 15 (load); exception type " + rec["result"]["exception"]["type"]

    @case(f"[{kind}/{dev}] CLI load step and template step (print-only: hash and count only, no text printed)")
    def _() -> str:
        code, so, se = cli("--step", "load", "--device", dev, "--deadline-seconds", "300")
        assert code == 0, (code, so, se[-500:])
        code, so, se = cli("--step", "template", "--prompts", str(pfile), "--prompts-sha256", psha, "--deadline-seconds", "300")
        assert code == 0, (code, so, se[-500:])
        rec = record_of(so)
        assert "rendered_text_sha256=" in so and "token_count=" in so
        assert rec["result"]["rendered_text"] not in so and "colour" not in so
        code, so, _ = cli("--step", "template", "--prompts", str(pfile), "--prompts-sha256", "0" * 64, "--deadline-seconds", "300")
        assert code == 10
        return "load exit 0; template print-only exit 0; wrong prompts hash exit 10"

    @case(f"[{kind}/{dev}] CLI numerical step: units resume; a CPU unit before its system unit is refused; deadline keeps units")
    def _() -> str:
        args = ("--step", "numerical", "--prompts", str(pfile), "--prompts-sha256", psha)
        code, so, se = cli(*args, "--device", "cpu", "--deadline-seconds", "300")
        assert code == 10 and "NO_MPS_UNIT" in so, (code, so)
        code, so, _ = cli(*args, "--deadline-seconds", "300")
        assert code == 10  # --device is required
        if dev != "mps":
            return "cpu-before-system refused (10); device required (10); the mps/cpu units run only on the mps self-check"
        code, so, se = cli(*args, "--device", "mps", "--deadline-seconds", "300")
        assert code == 0, (code, so, se[-500:])
        first = record_of(so)["result"]
        assert len(first["units_written_this_run"]) == 3 and not first["units_already_present"]
        code, so, _ = cli(*args, "--device", "mps", "--deadline-seconds", "300")
        again = record_of(so)["result"]
        assert code == 0 and not again["units_written_this_run"] and len(again["units_already_present"]) == 3
        code, so, se = cli(*args, "--device", "cpu", "--deadline-seconds", "300")
        res = record_of(so)
        assert code in (0, 12) and res["result"]["summary"]["complete"], (code, res["status"])
        return f"mps units 3 written, then 3 resumed; cpu step exit {code} ({res['status'][:40]})"

    @case(f"[{kind}/{dev}] CLI sizing: refused without the human lead's memory confirmation record; runs with it")
    def _() -> str:
        code, so, se = cli("--step", "sizing", "--device", "mps", "--deadline-seconds", "300", "--free-memory-reading", "available")
        assert code == 13 and "MEMORY_NUMBERS_NOT_CONFIRMED" in so, (code, so)
        if dev != "mps":
            return "refused (13); sizing runs only on the mps self-check"
        conf = scratch / "confirmation_stub.txt"
        conf.write_text("stub: stands in for the human lead's record in this self-check only\n")
        code, so, se = cli("--step", "sizing", "--device", "mps", "--deadline-seconds", "600", "--free-memory-reading",
                           "available", "--memory-confirmation-record", str(conf), "--max-batch-size", "2")
        assert code == 0, (code, so, se[-800:])
        res = record_of(so)["result"]
        assert res["series"]["worked"]["largest_power_of_two_within_rule"] == 2
        assert res["memory_at_batch_size_1"]["measured"]
        return "exit 13 without; exit 0 with, batch 1-2 within the rule (tiny model)"


def static_scan() -> None:
    @case("static scan of the package's own code (not selfcheck): no autocast, torch.compile, quantisation, module casts")
    def _() -> str:
        import ast

        banned_attr = {"half", "bfloat16", "float", "double", "type_as"}
        findings: list[tuple[str, int, str, str]] = []

        def visit(node: ast.AST, fname: str, func: str) -> None:
            for child in ast.iter_child_nodes(node):
                inner = child.name if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef) else func
                if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute):
                    name = child.func.attr
                    owner = child.func.value
                    owner_name = owner.id if isinstance(owner, ast.Name) else None
                    if name in banned_attr and owner_name != "torch":
                        findings.append((fname, child.lineno, func, f".{name}()"))
                    if name == "to" and (
                        any(k.arg == "dtype" for k in child.keywords)
                        or any(isinstance(a, ast.Attribute) and isinstance(a.value, ast.Name)
                               and a.value.id == "torch" and a.attr.startswith(("float", "bfloat", "half"))
                               for a in child.args)
                    ):
                        findings.append((fname, child.lineno, func, ".to(<dtype>)"))
                    if (name == "compile" and owner_name == "torch") or name in (
                        "autocast", "set_float32_matmul_precision", "quantize_dynamic"
                    ):
                        findings.append((fname, child.lineno, func, name))
                visit(child, fname, inner)

        for p in sorted(Path(__file__).parent.glob("*.py")):
            if p.name != "selfcheck.py":
                visit(ast.parse(p.read_text()), p.name, "<module>")
        # Two places widen a tensor that is not a module or a weight: the hook's logits ROW (to float32
        # for the CPU copy) and the library's inv_freq formula transcribed verbatim (arange -> float32).
        allowed = {("generation.py", "_hook"), ("dtype_gate.py", "recompute_inv_freq")}
        bad = [f for f in findings if (f[0], f[2]) not in allowed]
        assert not bad, bad
        return f"{len(findings)} flagged, all allowlisted tensor widenings: {[(f[0], f[2], f[3]) for f in findings]}"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--device", required=True, choices=("cpu", "mps"))
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--only", choices=("qwen", "glm"), default=None)
    args = ap.parse_args(argv)
    if args.device == "mps" and not torch.backends.mps.is_available():
        print("MPS is not available")
        return 1
    scratch = Path(args.scratch) / f"selfcheck_{args.device}_{int(time.time())}"
    scratch.mkdir(parents=True)
    STATE["scratch"] = str(scratch)
    base = common.load_config()
    STATE["config"] = tiny_config(base, {})
    print(f"self-check on {args.device}; scratch {scratch}; torch {torch.__version__}")
    cases_pure()
    static_scan()
    specs = {}
    for kind in ("qwen", "glm"):
        if args.only and kind != args.only:
            continue
        specs[kind] = build_model_dir(kind, scratch / f"tiny_{kind}")
    for kind, spec in specs.items():
        STATE["config"] = tiny_config(base, {kind: spec})
        cases_directory(spec, kind)
        cases_gate(spec, kind, args.device)
        cases_generation(spec, kind, args.device)
        cases_template(spec, kind)
        cases_numerical(spec, kind, args.device)
        cases_sizing(spec, kind, args.device)
        cases_cli(spec, kind, args.device)
    width = max(len(n) for n, _, _ in RESULTS)
    n_fail = 0
    for name, status, detail in RESULTS:
        n_fail += status != "PASS"
        print(f"{status:4} {name:{width}}  {detail}")
    print(f"{len(RESULTS)} cases, {n_fail} failed (device {args.device})")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
