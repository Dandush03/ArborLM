# ruff: noqa: E501
"""Template rendering and token ids (ADR-0033 section 7; addendum 2 section 7: "the fixed template
example"; no M0 item is rendered).

Token ids come from the chat template's own tokenisation (`apply_chat_template(tokenize=True)`), never
from re-tokenising rendered text with special tokens added. No system message is supplied unless the
fixed example has one; no thinking switch is passed (neither Qwen2.5 nor GLM-4-0414 has one).

Which template text a tokenizer uses: for GLM-4-9B-0414 two template texts exist in the repository
(`tokenizer_config.json` "chat_template" and `chat_template.jinja`). The library's behaviour, read in
transformers/tokenization_utils_base.py:2168-2184 (4.57.1), is that an independent `chat_template.jinja`
takes priority over the entry in the tokenizer configuration. `template_sources` records both texts'
SHA-256, which one the loaded tokenizer holds, and whether the two render the fixed example to the same
ids. THE LEAD CONFIRMS THAT RULING (NOTES.md).

EXPECTED-IDS FILE FORMAT (written later by a separate auditor context):
    {"schema": "m0-gload-expected-template-ids/1",
     "template_example_id": "<id of the example in the prompts file>",
     "template_example_messages_sha256": "<sha256 of the canonical JSON of its messages>",
     "models": {"<model key>": {"repo": "...", "revision": "<40 hex>", "input_ids": [int, ...]}}}
Canonical JSON = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False) in UTF-8.
Its SHA-256 is given on the command line. Without the file, only the rendered text's SHA-256 and the
token count are printed (mode `print-only`).
Self-checked code only.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .common import GateRefusal, sha256_bytes, sha256_json

EXPECTED_SCHEMA = "m0-gload-expected-template-ids/1"


def render_text(tok: Any, messages: list[dict[str, str]], chat_template: str | None = None) -> str:
    kwargs: dict[str, Any] = {"tokenize": False, "add_generation_prompt": True}
    if chat_template is not None:
        kwargs["chat_template"] = chat_template
    out = tok.apply_chat_template(messages, **kwargs)
    if not isinstance(out, str):
        raise GateRefusal("TEMPLATE_RENDER", "apply_chat_template(tokenize=False) did not return text")
    return out


def render_ids(tok: Any, messages: list[dict[str, str]], chat_template: str | None = None) -> list[int]:
    kwargs: dict[str, Any] = {"tokenize": True, "add_generation_prompt": True, "return_dict": True}
    if chat_template is not None:
        kwargs["chat_template"] = chat_template
    enc = tok.apply_chat_template(messages, **kwargs)
    ids = enc["input_ids"]
    if ids and isinstance(ids[0], list):
        raise GateRefusal("TEMPLATE_RENDER", "apply_chat_template returned a batch, expected one sequence")
    return [int(i) for i in ids]


def template_sources(local_path: Path | str, tok: Any) -> dict[str, Any]:
    """Both template texts that may exist in the model directory and which one the tokenizer holds."""
    local = Path(local_path)
    cfg_text = None
    cfg_file = local / "tokenizer_config.json"
    if cfg_file.exists():
        value = json.loads(cfg_file.read_text(encoding="utf-8")).get("chat_template")
        if isinstance(value, str):
            cfg_text = value
    jinja_file = local / "chat_template.jinja"
    jinja_text = jinja_file.read_text(encoding="utf-8") if jinja_file.exists() else None
    held = tok.chat_template
    if jinja_text is not None and held == jinja_text:
        used = "chat_template.jinja"
    elif cfg_text is not None and held == cfg_text:
        used = "tokenizer_config.json"
    else:
        used = "neither file's text (unexpected)"
    return {
        "tokenizer_config_chat_template_sha256": sha256_bytes(cfg_text.encode("utf-8")) if cfg_text else None,
        "chat_template_jinja_sha256": sha256_bytes(jinja_text.encode("utf-8")) if jinja_text else None,
        "used_by_loaded_tokenizer": used,
        "used_sha256": sha256_bytes(held.encode("utf-8")),
        "both_exist": cfg_text is not None and jinja_text is not None,
        "texts_identical": (cfg_text == jinja_text) if (cfg_text is not None and jinja_text is not None) else None,
        "_cfg_text": cfg_text,
        "_jinja_text": jinja_text,
    }


def load_expected_ids(path: Path | str, expected_sha256: str) -> dict[str, Any]:
    data = Path(path).read_bytes()
    digest = sha256_bytes(data)
    if digest != expected_sha256:
        raise GateRefusal("EXPECTED_IDS_HASH", "the expected-ids file's SHA-256 differs from the one given",
                          {"actual": digest, "given": expected_sha256})
    obj = json.loads(data.decode("utf-8"))
    if obj.get("schema") != EXPECTED_SCHEMA or "models" not in obj:
        raise GateRefusal("EXPECTED_IDS_FORMAT", "wrong schema or no models key")
    obj["_sha256"] = digest
    return obj


def run_template_check(
    tok: Any,
    local_path: Path | str,
    model_key: str,
    spec: dict[str, Any],
    example: dict[str, Any],
    expected: dict[str, Any] | None,
) -> dict[str, Any]:
    """Render the fixed example. Returns the record body. Never generates."""
    messages = example["messages"]
    text = render_text(tok, messages)
    ids = render_ids(tok, messages)
    sources = template_sources(local_path, tok)
    variants: dict[str, Any] = {}
    for label, tmpl in (("tokenizer_config.json", sources["_cfg_text"]), ("chat_template.jinja", sources["_jinja_text"])):
        if tmpl is None:
            continue
        v_text = render_text(tok, messages, chat_template=tmpl)
        v_ids = render_ids(tok, messages, chat_template=tmpl)
        variants[label] = {
            "rendered_text_sha256": sha256_bytes(v_text.encode("utf-8")),
            "input_ids_sha256": sha256_json(v_ids),
            "token_count": len(v_ids),
            "same_ids_as_loaded_tokenizer": v_ids == ids,
        }
    del sources["_cfg_text"], sources["_jinja_text"]
    # Information only: the ids of re-tokenising the rendered text (the ADR forbids using these).
    retok = [int(i) for i in tok(text, add_special_tokens=False)["input_ids"]]
    body: dict[str, Any] = {
        "example_id": example["id"],
        "messages_sha256": sha256_json(messages),
        "rendered_text": text,
        "rendered_text_sha256": sha256_bytes(text.encode("utf-8")),
        "input_ids": ids,
        "input_ids_sha256": sha256_json(ids),
        "token_count": len(ids),
        "template_sources": sources,
        "variants": variants,
        "retokenised_without_special_tokens_equals_template_ids_INFO_ONLY": retok == ids,
        "mode": "compare" if expected is not None else "print-only",
    }
    if expected is None:
        body["match"] = None
        return body
    entry = expected["models"].get(model_key)
    problems = []
    if entry is None:
        problems.append("no entry for this model in the expected-ids file")
    else:
        if entry.get("repo") != spec["repo"] or entry.get("revision") != spec["revision"]:
            problems.append("the entry's repo or revision differs from the configuration")
        if expected.get("template_example_id") != example["id"]:
            problems.append("template_example_id differs")
        if expected.get("template_example_messages_sha256") != sha256_json(messages):
            problems.append("the expected file was written for other messages")
    first_diff = None
    if entry is not None and not problems:
        exp_ids = [int(i) for i in entry["input_ids"]]
        if exp_ids != ids:
            n = min(len(exp_ids), len(ids))
            first_diff = next((i for i in range(n) if exp_ids[i] != ids[i]), n)
            problems.append(f"input ids differ from the expected ids (first difference at index {first_diff})")
        body["expected_token_count"] = len(exp_ids)
    body["expected_ids_file_sha256"] = expected["_sha256"]
    body["first_difference_index"] = first_diff
    body["problems"] = problems
    body["match"] = not problems
    return body
