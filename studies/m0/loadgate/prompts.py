# ruff: noqa: E501
"""The fixed prompts file of addendum 2 section 7 (written by another context): its format and loader.

FORMAT (this module defines it; `studies/m0/gload_fixed_prompts.json` is being written elsewhere).
Either of two JSON shapes is accepted:

1. A list of exactly 32 objects:
       [{"id": "p01", "messages": [{"role": "user", "content": "..."}]}, ...]
2. An object (the form addendum 2 section 7 describes: prompts, template example, new tokens):
       {"schema": "m0-gload-fixed-prompts/1",
        "new_tokens": 64,               # must equal the configuration's value if present
        "batch_size": 1,                # must equal the configuration's value if present
        "prompts": [ ...as in 1, exactly 32... ],
        "template_example": {"id": "template_example", "messages": [...]},
        "sizing_passage": "..."}        # optional; see sizing.py
Each message is {"role": "system"|"user"|"assistant", "content": <non-empty string>}; ids are
non-empty strings, unique, and safe as file names ([A-Za-z0-9_.-]). The file's SHA-256 is given on the
command line and must equal the SHA-256 of its bytes. The messages are rendered with each model's
own chat template (template_check.render_ids); the file holds no template text.
Self-checked code only.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .common import GateRefusal, sha256_bytes

_ID_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
_ROLES = ("system", "user", "assistant")


def _check_example(obj: Any, where: str) -> dict[str, Any]:
    if not isinstance(obj, dict) or set(obj) - {"id", "messages", "note"}:
        raise GateRefusal("PROMPTS_FORMAT", f"{where}: an object with exactly id and messages is required")
    pid = obj.get("id")
    if not isinstance(pid, str) or not _ID_RE.match(pid):
        raise GateRefusal("PROMPTS_FORMAT", f"{where}: bad id {pid!r}")
    messages = obj.get("messages")
    if not isinstance(messages, list) or not messages:
        raise GateRefusal("PROMPTS_FORMAT", f"{where}: messages must be a non-empty list")
    for m in messages:
        if not isinstance(m, dict) or set(m) != {"role", "content"}:
            raise GateRefusal("PROMPTS_FORMAT", f"{where}: a message needs exactly role and content")
        if m["role"] not in _ROLES or not isinstance(m["content"], str) or not m["content"]:
            raise GateRefusal("PROMPTS_FORMAT", f"{where}: bad message {m!r}")
    return {"id": pid, "messages": [dict(m) for m in messages]}


def load_prompts_file(path: Path | str, expected_sha256: str, config: dict[str, Any]) -> dict[str, Any]:
    """Read the file, refuse unless its SHA-256 equals `expected_sha256`, validate its format."""
    data = Path(path).read_bytes()
    digest = sha256_bytes(data)
    if digest != expected_sha256:
        raise GateRefusal(
            "PROMPTS_HASH", "the prompts file's SHA-256 differs from the one given",
            {"actual": digest, "given": expected_sha256},
        )
    obj = json.loads(data.decode("utf-8"))
    nc = config["numerical_check"]
    template_example = None
    sizing_passage = None
    if isinstance(obj, list):
        prompts_raw = obj
    elif isinstance(obj, dict):
        extra = set(obj) - {"schema", "new_tokens", "batch_size", "prompts", "template_example", "sizing_passage", "note"}
        if extra:
            raise GateRefusal("PROMPTS_FORMAT", f"unknown keys {sorted(extra)}")
        prompts_raw = obj.get("prompts")
        if "new_tokens" in obj and obj["new_tokens"] != nc["new_tokens"]:
            raise GateRefusal("PROMPTS_FORMAT", "new_tokens differs from the configuration")
        if "batch_size" in obj and obj["batch_size"] != nc["batch_size"]:
            raise GateRefusal("PROMPTS_FORMAT", "batch_size differs from the configuration")
        if "template_example" in obj:
            template_example = _check_example(obj["template_example"], "template_example")
        sizing_passage = obj.get("sizing_passage")
        if sizing_passage is not None and (not isinstance(sizing_passage, str) or not sizing_passage.strip()):
            raise GateRefusal("PROMPTS_FORMAT", "sizing_passage must be a non-empty string")
    else:
        raise GateRefusal("PROMPTS_FORMAT", "the file must be a list or an object")
    if not isinstance(prompts_raw, list) or len(prompts_raw) != nc["n_prompts"]:
        raise GateRefusal("PROMPTS_FORMAT", f"exactly {nc['n_prompts']} prompts are required")
    prompts = [_check_example(p, f"prompt {i}") for i, p in enumerate(prompts_raw)]
    ids = [p["id"] for p in prompts]
    if len(set(ids)) != len(ids):
        raise GateRefusal("PROMPTS_FORMAT", "prompt ids are not unique")
    return {
        "sha256": digest,
        "prompts": prompts,
        "template_example": template_example,
        "sizing_passage": sizing_passage,
    }
