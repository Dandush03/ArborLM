# ruff: noqa: E501
"""The scored generation configuration and the separate sizing configuration (ADR-0033 section 7;
addendum 2 sections 3.3 and 7).

* The scored configuration is built from scratch for each call site: greedy, every sampling
  parameter neutralised explicitly (`temperature`, `top_p`, `top_k` unset, `repetition_penalty=1.0`),
  the model's own listed end-of-sequence ids, `disable_compile=True`. It is passed explicitly to
  `generate()` together with `use_model_defaults=False`, so the checkpoint's `generation_config.json`
  (Qwen's shipped defaults are `do_sample=True`, temperature 0.7, top_p 0.8, top_k 20 and
  repetition_penalty 1.1 or 1.05) is not merged in.
* The sizing configuration is a SEPARATE object, built from scratch by its own function and never by
  changing a scored object. It differs only in `min_new_tokens = max_new_tokens`.
* `fingerprint` is the hash that "the effective configuration equals the frozen scored configuration"
  refers to. It ignores only a closed list of keys that legitimately depend on the call or only
  observe: `max_length`, `max_new_tokens` (both checked separately), `output_logits`,
  `return_dict_in_generate`. For a sizing configuration `min_new_tokens` and `min_length` are first set
  to their scored values (None and 0); the real values are checked separately by the guard.

`transformers` is imported inside functions so this module imports in an environment without it.
Self-checked code only.
"""

from __future__ import annotations

from typing import Any

from .common import sha256_json

CALL_DEPENDENT_KEYS = ("max_length", "max_new_tokens", "output_logits", "return_dict_in_generate")
SIZING_ONLY_KEYS = ("min_new_tokens", "min_length")

# Fields that must be exactly these values in every effective configuration. A value outside the
# listed set is a refusal, whatever the hash says (defence in depth: the hash is of the same fields).
REQUIRED_NEUTRAL: dict[str, tuple[Any, ...]] = {
    "do_sample": (False,),
    "num_beams": (1,),
    "num_beam_groups": (1,),
    "num_return_sequences": (1,),
    "repetition_penalty": (1.0,),
    "encoder_repetition_penalty": (1.0,),
    "temperature": (None,),
    "top_k": (None,),
    "top_p": (None,),
    "min_p": (None,),
    "typical_p": (None, 1.0),
    "epsilon_cutoff": (None, 0.0),
    "eta_cutoff": (None, 0.0),
    "length_penalty": (1.0,),
    "no_repeat_ngram_size": (0,),
    "encoder_no_repeat_ngram_size": (0,),
    "bad_words_ids": (None,),
    "force_words_ids": (None,),
    "constraints": (None,),
    "sequence_bias": (None,),
    "suppress_tokens": (None,),
    "begin_suppress_tokens": (None,),
    "forced_bos_token_id": (None,),
    "forced_eos_token_id": (None,),
    "remove_invalid_values": (False,),
    "exponential_decay_length_penalty": (None,),
    "renormalize_logits": (False,),
    "guidance_scale": (None,),
    "watermarking_config": (None,),
    "token_healing": (False,),
    "diversity_penalty": (0.0,),
    "penalty_alpha": (None,),
    "dola_layers": (None,),
    "prompt_lookup_num_tokens": (None,),
    "assistant_early_exit": (None,),
    "stop_strings": (None,),
    "max_time": (None,),
    "cache_implementation": (None,),
    "use_cache": (True,),
    "disable_compile": (True,),
}

# Class names of the logits processors that the library's own preparation yields for each kind of
# call (verified against the pinned library in selfcheck.py, case "processors_expected").
EXPECTED_PROCESSORS = {
    "scored": [],
    "sizing": ["MinLengthLogitsProcessor", "MinNewTokensLengthLogitsProcessor"],
}


def config_to_dict(cfg: Any) -> dict[str, Any]:
    d = cfg.to_dict() if hasattr(cfg, "to_dict") else dict(cfg)
    return {k: v for k, v in d.items() if not k.startswith("_") and k != "transformers_version"}


def fingerprint(cfg: Any, *, kind: str) -> str:
    """SHA-256 of the configuration's fields without the closed list of ignored keys (see module)."""
    d = config_to_dict(cfg)
    ignored = set(CALL_DEPENDENT_KEYS)
    if kind == "sizing":
        # the two minimum-length keys are set to their scored values before hashing, so a sizing
        # configuration equals the frozen scored one if and only if nothing else differs
        d = {**d, "min_new_tokens": None, "min_length": 0}
    elif kind != "scored":
        raise ValueError(f"unknown kind {kind!r}")
    return sha256_json({k: v for k, v in sorted(d.items()) if k not in ignored})


def full_hash(cfg: Any) -> str:
    """SHA-256 of every public field. A sizing configuration never equals a scored one under it."""
    return sha256_json(config_to_dict(cfg))


def neutral_violations(cfg: Any) -> list[str]:
    d = config_to_dict(cfg)
    bad = []
    for key, allowed in REQUIRED_NEUTRAL.items():
        value = d.get(key, None)
        if not any(value is a or (type(value) is type(a) and value == a) for a in allowed):
            bad.append(f"{key}={value!r} (allowed {list(allowed)!r})")
    return bad


def _base_kwargs(spec: dict[str, Any], max_new_tokens: int) -> dict[str, Any]:
    kw: dict[str, Any] = {
        "do_sample": False,
        "num_beams": 1,
        "repetition_penalty": 1.0,
        "temperature": None,
        "top_p": None,
        "top_k": None,
        "max_new_tokens": int(max_new_tokens),
        "eos_token_id": [int(i) for i in spec["eos_token_ids"]],
        "disable_compile": True,
    }
    if "pad_token_id" in spec:
        kw["pad_token_id"] = int(spec["pad_token_id"])
    if "bos_token_id" in spec:
        kw["bos_token_id"] = int(spec["bos_token_id"])
    return kw


def build_scored_config(spec: dict[str, Any], max_new_tokens: int) -> Any:
    from transformers import GenerationConfig

    cfg = GenerationConfig(**_base_kwargs(spec, max_new_tokens))
    cfg.validate(strict=True)
    return cfg


def build_sizing_config(spec: dict[str, Any], max_new_tokens: int) -> Any:
    """A SEPARATE object: built from scratch, forced to full length by min_new_tokens alone."""
    from transformers import GenerationConfig

    kw = _base_kwargs(spec, max_new_tokens)
    kw["min_new_tokens"] = int(max_new_tokens)
    cfg = GenerationConfig(**kw)
    cfg.validate(strict=True)
    return cfg


def frozen_scored_fingerprint(spec: dict[str, Any]) -> str:
    """The fingerprint of the frozen scored configuration of a model (independent of max_new_tokens)."""
    return fingerprint(build_scored_config(spec, 1), kind="scored")
