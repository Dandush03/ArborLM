# ruff: noqa: E501
"""M0 load gate: runs studies/m0/loadgate/selfcheck.py (tiny random Qwen2 and Glm4 models saved and
loaded by the real recipe) with the M0 package environment's python, on the CPU. Skipped when that
environment is absent. The self-check's MPS run is done by hand (NOTES.md). Self-checked tests only."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest

from studies.m0.loadgate import common


def m0_python() -> Path | None:
    override = os.environ.get("M0_PYTHON")
    if override and Path(override).exists():
        return Path(override)
    for parent in common.REPO_ROOT.parents:
        cand = parent / "experiments" / "m0_env_20261130_b" / "bin" / "python"
        if cand.exists():
            return cand
    return None


def test_selfcheck_on_cpu_passes_every_case(tmp_path: Path) -> None:
    py = m0_python()
    if py is None:
        pytest.skip("the M0 package environment is not on this machine")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
               TOKENIZERS_PARALLELISM="false")
    env.pop("PYTORCH_ENABLE_MPS_FALLBACK", None)
    proc = subprocess.run(
        [str(py), "-m", "studies.m0.loadgate.selfcheck", "--device", "cpu", "--scratch", str(tmp_path)],
        capture_output=True, text=True, timeout=580, env=env, cwd=str(common.REPO_ROOT),
    )
    lines = [ln for ln in proc.stdout.splitlines() if ln.startswith(("PASS", "FAIL"))]
    fails = [ln for ln in lines if ln.startswith("FAIL")]
    assert proc.returncode == 0 and not fails and len(lines) >= 80, (proc.returncode, fails[:3], proc.stderr[-500:])
