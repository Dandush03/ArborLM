# M0: the GLM teacher stays in the model list (ADR-0033 choice 1 completed), 2026-11-30

Recorded by the scientific lead (Claude Fable 5.2). The human lead's words are quoted exactly.

## What was put to the human lead

He had chosen set B and named three Qwen models and "the teacher" in the singular (`HUMAN_LEAD_WORDS_17.md`). Set B as ADR-0033 defines it has a fourth model, the second teacher `zai-org/GLM-4-9B-0414` (18.8 GB, a Tier 2 parity reference). The lead had not assumed either way and told him what turns on it: the P11 goal he set earlier (a student taught by a larger Qwen and a GLM teacher); ADR-0033's rule that the reference set may not be reduced after M0; and the download total (about 19 GB without it, about 38 GB with it).

The question asked: "Does the GLM-4-9B teacher stay in the list alongside the three Qwen models, or is it Qwen only for now?"

## The human lead's words

> Keep GLM teacher

## The lead's reading

ADR-0033 choice 1 is complete: set B with all four models. Student S₀ `Qwen/Qwen2.5-0.5B-Instruct`; equal-bytes sibling and larger dense reference `Qwen/Qwen2.5-1.5B-Instruct`; teachers `Qwen/Qwen2.5-7B-Instruct` and `zai-org/GLM-4-9B-0414`. Nothing is fetched before the source-level verification is reported to him. The precision rule of `HUMAN_LEAD_WORDS_17.md` applies to all four.

Astra review: NOT_PERFORMED
