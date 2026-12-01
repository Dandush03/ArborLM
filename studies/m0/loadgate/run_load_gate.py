# ruff: noqa: E501
"""Run one step of M0 stage G-load for one model in one fresh process (ADR-0033 section 13,
engineering requirements 1 to 8; addendum 2).

    PYTHONDONTWRITEBYTECODE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \\
        <m0 python> -m studies.m0.loadgate.run_load_gate \\
        --model qwen25_0p5b --step dtype --out <record dir> --deadline-seconds 1800

Steps: load | dtype | numerical | template | sizing. `--deadline-seconds` is required. The step's record
is written closed (flush, fsync, close) before anything is printed; it is never overwritten (a new
attempt number is taken, earlier attempts are kept). The only output is one line with the record's
path, SHA-256, status and exit code; no model output text is printed (token ids live in the record).

Exit codes: 0 completed with every check of the step passed; 2 usage error; 10 precondition refused
(environment, files, hashes, configuration, prompts); 11 G-DTYPE-M0 or a run-time check of addendum 2
section 3.3 refused; 12 numerical check failed a prompt (returns to the human lead); 13 sizing refused
(MEMORY / cap / precondition); 14 deadline reached (units kept; run again to continue); 15 load or
generation failed on the device (the stop of addendum 2 section 2); 17 unexpected error; 18 template
ids differ from the expected ids. Nothing here says "success": exit 0 means the step's checks passed.
Self-checked code only.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from pathlib import Path
from typing import Any

from . import common
from .common import (
    EXIT_DEADLINE,
    EXIT_DTYPE_GATE,
    EXIT_LOAD_FAILURE,
    EXIT_MEMORY,
    EXIT_NUMERICAL,
    EXIT_OK,
    EXIT_PRECONDITION,
    EXIT_TEMPLATE,
    EXIT_UNEXPECTED,
    Deadline,
    DeadlineExceeded,
    GateRefusal,
    sha256_file,
)

STEPS = ("load", "dtype", "numerical", "template", "sizing")

_REFUSAL_EXIT = {
    "AUTOCAST_ON": EXIT_DTYPE_GATE,
    "SCORED_CALL_GUARD": EXIT_DTYPE_GATE,
    "SIZING_CALL_GUARD": EXIT_DTYPE_GATE,
    "LOGITS_PROCESSORS": EXIT_DTYPE_GATE,
    "GUARD_NOT_REACHED": EXIT_DTYPE_GATE,
    "FIRST_BATCH_DTYPE": EXIT_DTYPE_GATE,
    "NUMERICAL_UNIT_CONSISTENCY": EXIT_DTYPE_GATE,
    "DTYPE_GATE": EXIT_DTYPE_GATE,
    "DTYPE_TABLE_CHANGED": EXIT_DTYPE_GATE,
    "MEMORY_HARD_CAP": EXIT_MEMORY,
    "SIZING_CONFIG": EXIT_MEMORY,
    "SIZING_PROMPT_LENGTH": EXIT_MEMORY,
    "SIZING_PASSAGE": EXIT_MEMORY,
    "MEMORY_NUMBERS_NOT_CONFIRMED": EXIT_MEMORY,
    "FREE_MEMORY": EXIT_MEMORY,
    "NO_MPS": EXIT_LOAD_FAILURE,
    "TEMPLATE_MISMATCH": EXIT_TEMPLATE,
}


class StepOutcome(Exception):
    """A step ended with a result that is a refusal or failure but whose result dict is kept."""

    def __init__(self, exit_code: int, status: str, result: dict[str, Any]) -> None:
        super().__init__(status)
        self.exit_code = exit_code
        self.status = status
        self.result = result


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--model", required=True, help="model key of configs/m0_load_gate.toml")
    p.add_argument("--step", required=True, choices=STEPS)
    p.add_argument("--out", required=True, help="record directory (inside the scratch or run directory)")
    p.add_argument("--deadline-seconds", required=True, type=float)
    p.add_argument("--config", default=str(common.DEFAULT_CONFIG))
    p.add_argument("--device", choices=("mps", "cpu"), default=None,
                   help="mps (system of record) or cpu (reference); required for numerical")
    p.add_argument("--rehash", action="store_true", help="recompute the SHA-256 of the weight files")
    p.add_argument("--prompts", help="fixed prompts file (numerical, template; optional for sizing)")
    p.add_argument("--prompts-sha256", help="SHA-256 of the prompts file (required with --prompts)")
    p.add_argument("--expected-ids", help="expected template ids file (template step; omit for print-only)")
    p.add_argument("--expected-ids-sha256", help="SHA-256 of the expected ids file")
    p.add_argument("--expect-table-sha256", help="refuse unless the dtype table's SHA-256 equals this")
    p.add_argument("--memory-confirmation-record",
                   help="file recording the human lead's confirmation of 34/24/4 GiB (sizing; required)")
    p.add_argument("--free-memory-reading", choices=("strict", "available"), default="strict")
    p.add_argument("--max-batch-size", type=int, default=None, help="optional operator cap on the batch search")
    return p


# ----------------------------------------------------------------------------------- step helpers


def _weights_bytes(plan_entry: dict[str, Any]) -> int:
    return sum(f["size"] for f in plan_entry["files"] if f["path"].endswith(".safetensors"))


def _inputs_common(args: argparse.Namespace, config_path: Path, spec: dict[str, Any]) -> dict[str, Any]:
    plan = Path(spec.get("fetch_plan_path", common.DEFAULT_FETCH_PLAN))
    rec = Path(spec.get("fetch_record_path", common.DEFAULT_FETCH_RECORD))
    inputs: dict[str, Any] = {
        "config_file": str(config_path),
        "config_sha256": sha256_file(config_path),
        "fetch_plan_sha256": sha256_file(plan),
        "fetch_record_sha256": sha256_file(rec) if rec.exists() else None,
    }
    if args.prompts:
        inputs["prompts_file"] = args.prompts
        inputs["prompts_sha256_given"] = args.prompts_sha256
    return inputs


def _device(args: argparse.Namespace, default: str = "mps") -> str:
    return args.device or default


def _phase(ctx: dict[str, Any], bundle: dict[str, Any], name: str) -> None:
    bundle["phase"] = name
    ctx["phase"] = name  # read by run() to tell a load or generation failure from an unexpected error


def prepare(
    args: argparse.Namespace, config: dict[str, Any], spec: dict[str, Any], deadline: Deadline,
    *, device_kind: str, need_model: bool, enforce_free_memory: bool, ctx: dict[str, Any],
) -> dict[str, Any]:
    """Environment, directory, repository-code check, free memory, load, G-DTYPE-M0. Returns a bundle."""
    from . import dtype_gate, genconfig, load, memory

    bundle: dict[str, Any] = {"phase": "preconditions"}
    ctx["phase"] = "preconditions"
    bundle["environment_flags"] = load.require_offline_environment(config)
    plan_entry = load.plan_entry_for(spec, spec.get("fetch_plan_path", common.DEFAULT_FETCH_PLAN))
    bundle["directory"] = load.verify_directory(
        spec["local_path"],
        plan_entry,
        common.load_fetch_record_hashes(spec.get("fetch_record_path", common.DEFAULT_FETCH_RECORD)),
        rehash=args.rehash,
    )
    bundle["repository_code_check"] = load.check_repository_code_free(spec["local_path"], spec["expected_model_type"])
    fm = memory.free_memory()
    bundle["free_memory_before_load"] = fm
    if enforce_free_memory:
        need = _weights_bytes(plan_entry)
        margin = int(config["memory"]["free_margin_gib"] * memory.GIB)
        have = fm["strict_bytes" if args.free_memory_reading == "strict" else "available_bytes"]
        bundle["free_memory_check"] = {"reading": args.free_memory_reading, "have_bytes": have,
                                       "model_need_bytes": need, "margin_bytes": margin}
        if have < need + margin:
            raise GateRefusal("FREE_MEMORY", "free memory is below the model's need plus the 4 GiB margin",
                              bundle["free_memory_check"])
    bundle["scored_config"] = genconfig.build_scored_config(spec, int(config["numerical_check"]["new_tokens"]))
    bundle["frozen_scored_sha256"] = genconfig.fingerprint(bundle["scored_config"], kind="scored")
    if bundle["frozen_scored_sha256"] != spec["scored_config_fingerprint_sha256"]:
        raise GateRefusal("DTYPE_GATE", "the scored configuration's fingerprint differs from the configuration file's",
                          {"computed": bundle["frozen_scored_sha256"], "file": spec["scored_config_fingerprint_sha256"]})
    sizing_probe = genconfig.build_sizing_config(spec, int(config["sizing"]["worked_new_tokens"]))
    _phase(ctx, bundle, "load")
    deadline.check()
    tok, tok_report = load.load_tokenizer(spec)
    bundle["tokenizer"] = tok
    bundle["tokenizer_report"] = tok_report
    if not need_model:
        _phase(ctx, bundle, "done")
        return bundle
    model, load_report = load.load_model(spec, config, device_kind=device_kind)
    bundle["model"] = model
    bundle["load_report"] = load_report
    bundle["footprint_after_load_bytes"] = memory.phys_footprint_current()
    bundle["lifetime_max_after_load_bytes"] = memory.phys_footprint_lifetime_max()
    _phase(ctx, bundle, "gate")
    gate = dtype_gate.run_dtype_gate(
        model, spec, config, device_kind=device_kind, model_dir=spec["local_path"],
        scored_config=bundle["scored_config"], sizing_config=sizing_probe,
    )
    bundle["gate"] = gate
    if not gate["passed"]:
        raise StepOutcome(EXIT_DTYPE_GATE, "REFUSED: G-DTYPE-M0 (ENGINEERING STOP (PRECISION GATE))",
                          {"dtype_gate": gate, "load": load_report})
    if args.expect_table_sha256 and args.expect_table_sha256 != gate["table_sha256"]:
        raise StepOutcome(EXIT_DTYPE_GATE, "REFUSED: dtype table hash differs from the expected one",
                          {"dtype_gate": gate, "expected_table_sha256": args.expect_table_sha256})
    _phase(ctx, bundle, "generate")
    return bundle


def gate_summary(gate: dict[str, Any], keep_table: bool = True) -> dict[str, Any]:
    out = dict(gate)
    if not keep_table:
        out.pop("table", None)
    return out


# --------------------------------------------------------------------------------------- the steps


def step_load(args: argparse.Namespace, ctx: dict[str, Any]) -> dict[str, Any]:
    """Files, repository-code check, load by the recipe, tokenizer. No gate and no generation."""
    from . import load, memory

    config, spec, deadline = ctx["config"], ctx["spec"], ctx["deadline"]
    device_kind = _device(args)
    b = prepare(args, config, spec, deadline, device_kind=device_kind, need_model=False, enforce_free_memory=False, ctx=ctx)
    ctx["phase"] = "load"
    model, report = load.load_model(spec, config, device_kind=device_kind)
    del model
    return {
        "directory": b["directory"], "repository_code_check": b["repository_code_check"],
        "environment_flags": b["environment_flags"], "free_memory_before_load": b["free_memory_before_load"],
        "tokenizer": b["tokenizer_report"], "load": report,
        "lifetime_max_after_load_bytes": memory.phys_footprint_lifetime_max(),
        "note": "this step runs no gate and no generation; run step 'dtype' next",
    }


def step_dtype(args: argparse.Namespace, ctx: dict[str, Any]) -> dict[str, Any]:
    config, spec, deadline = ctx["config"], ctx["spec"], ctx["deadline"]
    device_kind = _device(args)
    b = prepare(args, config, spec, deadline, device_kind=device_kind, need_model=True, enforce_free_memory=False, ctx=ctx)
    return {
        "directory": b["directory"], "repository_code_check": b["repository_code_check"],
        "environment_flags": b["environment_flags"], "free_memory_before_load": b["free_memory_before_load"],
        "tokenizer": b["tokenizer_report"], "load": b["load_report"],
        "footprint_after_load_bytes": b["footprint_after_load_bytes"],
        "lifetime_max_after_load_bytes": b["lifetime_max_after_load_bytes"],
        "dtype_gate": b["gate"], "frozen_scored_sha256": b["frozen_scored_sha256"],
    }


def step_numerical(args: argparse.Namespace, ctx: dict[str, Any]) -> dict[str, Any]:
    from . import numerical_check as nc
    from .prompts import load_prompts_file

    config, spec, deadline = ctx["config"], ctx["spec"], ctx["deadline"]
    if args.device is None:
        raise GateRefusal("ENVIRONMENT", "--device mps|cpu is required for the numerical step")
    if not args.prompts or not args.prompts_sha256:
        raise GateRefusal("PROMPTS_HASH", "--prompts and --prompts-sha256 are required")
    pf = load_prompts_file(args.prompts, args.prompts_sha256, config)
    device_kind = args.device
    b = prepare(args, config, spec, deadline, device_kind=device_kind, need_model=True, enforce_free_memory=False, ctx=ctx)
    out_dir = Path(args.out)
    done, resumed, skipped_for_deadline = [], [], []
    interrupted: str | None = None
    for prompt in pf["prompts"]:
        path = nc.unit_path(out_dir, ctx["model_key"], prompt["id"], device_kind)
        if path.exists():
            resumed.append(prompt["id"])
            continue
        if deadline.remaining() <= 0:
            skipped_for_deadline.append(prompt["id"])
            continue
        if device_kind == "cpu" and not nc.unit_path(out_dir, ctx["model_key"], prompt["id"], "mps").exists():
            raise GateRefusal("NO_MPS_UNIT", f"run the MPS unit of {prompt['id']} before its CPU unit")
        try:
            nc.run_unit(
                model=b["model"], tokenizer=b["tokenizer"], spec=spec, config=config,
                model_key=ctx["model_key"], prompt=prompt, device_kind=device_kind, out_dir=out_dir,
                prompts_sha256=pf["sha256"], table_sha256=b["gate"]["table_sha256"],
                scored_cfg=b["scored_config"], frozen_sha256=b["frozen_scored_sha256"], deadline=deadline,
            )
            done.append(prompt["id"])
        except DeadlineExceeded:
            interrupted = prompt["id"]
            skipped_for_deadline.append(prompt["id"])
    summary = nc.summarise(out_dir, ctx["model_key"], [p["id"] for p in pf["prompts"]])
    result: dict[str, Any] = {
        "device": device_kind, "prompts_file_sha256": pf["sha256"],
        "units_written_this_run": done, "units_already_present": resumed,
        "units_not_run_deadline": skipped_for_deadline, "interrupted_unit": interrupted,
        "dtype_gate_table_sha256": b["gate"]["table_sha256"], "dtype_gate_passed": b["gate"]["passed"],
        "dtype_gate": gate_summary(b["gate"], keep_table=True),
        "load": b["load_report"], "summary": summary,
        "criterion": dict(config["numerical_check"]),
    }
    if skipped_for_deadline:
        raise StepOutcome(EXIT_DEADLINE, "DEADLINE_REACHED (units kept; run again to continue)", result)
    if device_kind == "cpu" and summary["n_fail"] > 0:
        raise StepOutcome(EXIT_NUMERICAL, "NUMERICAL CHECK: at least one prompt failed (returns to the human lead)", result)
    return result


def step_template(args: argparse.Namespace, ctx: dict[str, Any]) -> dict[str, Any]:
    from . import template_check as tc
    from .prompts import load_prompts_file

    config, spec, deadline = ctx["config"], ctx["spec"], ctx["deadline"]
    if not args.prompts or not args.prompts_sha256:
        raise GateRefusal("PROMPTS_HASH", "--prompts and --prompts-sha256 are required")
    pf = load_prompts_file(args.prompts, args.prompts_sha256, config)
    if pf["template_example"] is None:
        raise GateRefusal("PROMPTS_FORMAT", "the prompts file has no template_example")
    expected = None
    if args.expected_ids:
        if not args.expected_ids_sha256:
            raise GateRefusal("EXPECTED_IDS_HASH", "--expected-ids-sha256 is required with --expected-ids")
        expected = tc.load_expected_ids(args.expected_ids, args.expected_ids_sha256)
    b = prepare(args, config, spec, deadline, device_kind="mps", need_model=False, enforce_free_memory=False, ctx=ctx)
    body = tc.run_template_check(b["tokenizer"], spec["local_path"], ctx["model_key"], spec,
                                 pf["template_example"], expected)
    body["directory"] = b["directory"]
    body["tokenizer"] = b["tokenizer_report"]
    body["prompts_file_sha256"] = pf["sha256"]
    if body["match"] is False:
        raise StepOutcome(EXIT_TEMPLATE, "TEMPLATE IDS DIFFER FROM THE EXPECTED IDS", body)
    ctx["print_extra"] = (
        f"rendered_text_sha256={body['rendered_text_sha256']} token_count={body['token_count']} mode={body['mode']}"
    )
    return body


def step_sizing(args: argparse.Namespace, ctx: dict[str, Any]) -> dict[str, Any]:
    from . import sizing
    from .prompts import load_prompts_file

    config, spec, deadline = ctx["config"], ctx["spec"], ctx["deadline"]
    if _device(args) != "mps":
        raise GateRefusal("ENVIRONMENT", "sizing runs on the system of record (mps) only")
    conf = args.memory_confirmation_record
    if not conf or not Path(conf).is_file():
        raise GateRefusal("MEMORY_NUMBERS_NOT_CONFIRMED",
                          "addendum 2 decision 7: the memory numbers (34, 24, 4 GiB) need the human lead's "
                          "recorded confirmation; pass --memory-confirmation-record <file>")
    ctx["inputs"]["memory_confirmation_record"] = {"path": conf, "sha256": sha256_file(conf)}
    passage = None
    if args.prompts:
        if not args.prompts_sha256:
            raise GateRefusal("PROMPTS_HASH", "--prompts-sha256 is required with --prompts")
        passage = load_prompts_file(args.prompts, args.prompts_sha256, config)["sizing_passage"]
    b = prepare(args, config, spec, deadline, device_kind="mps", need_model=True, enforce_free_memory=True, ctx=ctx)
    result = sizing.run_sizing(
        model=b["model"], tokenizer=b["tokenizer"], spec=spec, config=config, prompts_passage=passage,
        deadline=deadline, device_kind="mps", free_reading=args.free_memory_reading,
        max_batch_size=args.max_batch_size,
    )
    result.update(
        dtype_gate_table_sha256=b["gate"]["table_sha256"], dtype_gate_passed=b["gate"]["passed"],
        dtype_gate=gate_summary(b["gate"]), load=b["load_report"], free_memory_check=b.get("free_memory_check"),
        footprint_after_load_bytes=b["footprint_after_load_bytes"],
        lifetime_max_after_load_bytes=b["lifetime_max_after_load_bytes"],
    )
    mem = result["memory_at_batch_size_1"]
    if mem.get("exceeds_cap") or not result["chosen_batch_stays_under_cap"]:
        raise StepOutcome(EXIT_MEMORY, "MEMORY: peak above the cap (ADR-0033 section 10.1; returns to the lead)", result)
    if any(s["stopped_by"] == "deadline" for s in result["series"].values()):
        raise StepOutcome(EXIT_DEADLINE, "DEADLINE_REACHED (the batch search is incomplete)", result)
    return result


STEP_FUNCS = {
    "load": step_load, "dtype": step_dtype, "numerical": step_numerical,
    "template": step_template, "sizing": step_sizing,
}


# ---------------------------------------------------------------------------------------- the main


def run(argv: list[str] | None = None) -> tuple[int, Path | None, str | None, str, dict[str, Any]]:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.deadline_seconds <= 0:
        parser.error("--deadline-seconds must be positive")
    config_path = Path(args.config)
    started = common.utc_now()
    t0 = time.monotonic()
    record: dict[str, Any] = {
        "schema": common.RECORD_SCHEMA, "model": args.model, "step": args.step,
        "device": args.device, "argv": list(sys.argv if argv is None else argv),
        "started_utc": started, "deadline_seconds": args.deadline_seconds,
        "environment": common.environment_info(), "code_sha256": common.code_hashes(),
        "failures": [],
    }
    ctx: dict[str, Any] = {"model_key": args.model, "phase": "start", "inputs": {}}
    exit_code = EXIT_OK
    status = "COMPLETED: every check of the step passed"
    result: dict[str, Any] = {}
    try:
        config = common.load_config(config_path)
        spec = common.model_spec(config, args.model)
        ctx.update(config=config, spec=spec, deadline=Deadline(args.deadline_seconds))
        ctx["inputs"] = _inputs_common(args, config_path, spec)
        ctx["inputs"]["model_spec"] = {k: v for k, v in spec.items() if k != "census_allowed"}
        record["inputs"] = ctx["inputs"]
        result = STEP_FUNCS[args.step](args, ctx)
    except StepOutcome as out:
        exit_code, status, result = out.exit_code, out.status, out.result
    except GateRefusal as exc:
        exit_code = _REFUSAL_EXIT.get(exc.code, EXIT_PRECONDITION)
        status = f"REFUSED: {exc.code}"
        result = {"refusal": {"code": exc.code, "message": exc.message, "detail": exc.detail}}
        record["failures"].append(result["refusal"])
    except DeadlineExceeded as exc:
        exit_code, status = EXIT_DEADLINE, f"DEADLINE_REACHED: {exc}"
    except Exception as exc:
        phase = ctx.get("phase")
        exit_code = EXIT_LOAD_FAILURE if phase in ("load", "generate", "gate") else EXIT_UNEXPECTED
        status = f"FAILED ({phase}): {type(exc).__name__}"
        result = {"exception": {"type": type(exc).__name__, "message": str(exc)[:2000],
                                "traceback": traceback.format_exc()[-6000:], "phase": phase}}
        record["failures"].append(result["exception"])
    record["inputs"] = ctx.get("inputs", {})
    record["status"] = status
    record["exit_code"] = exit_code
    record["result"] = result
    record["timings"] = {"wall_seconds": time.monotonic() - t0}
    record["ended_utc"] = common.utc_now()
    out_dir = Path(args.out) / args.model
    stem = f"{args.step}" + (f".{args.device}" if args.device else "")
    path, digest = common.write_new_attempt_record(out_dir, stem, _json_safe(record))
    return exit_code, path, digest, status, ctx


def _json_safe(obj: Any) -> Any:
    return json.loads(json.dumps(obj, default=_default))


def _default(o: Any) -> Any:
    if isinstance(o, Path):
        return str(o)
    if isinstance(o, set | tuple):
        return list(o)
    return repr(o)


def main(argv: list[str] | None = None) -> int:
    code, path, digest, status, ctx = run(argv)
    # The record is closed and written; only now is anything printed (requirement 6).
    extra = ctx.get("print_extra")
    line = f"record={path} sha256={digest} status={status!r} exit_code={code}"
    print(line + (f" {extra}" if extra else ""))
    return code


if __name__ == "__main__":
    sys.exit(main())
