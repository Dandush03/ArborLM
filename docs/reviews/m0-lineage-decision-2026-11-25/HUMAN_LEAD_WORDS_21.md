# M0: the human lead approves ADR-0033 addendum 2 (precision), 2026-12-01

Recorded by the scientific lead (Claude Fable 5.2). The human lead's words are quoted exactly.

## What was put to the human lead

ADR-0033 addendum 2, draft 3 (`dd763298` on `claude/m0-spec`), after two independent checks (draft 3 itself applied the second check in the checker's wording and was not checked again), with eight decisions and the recommended option on each: (1) approve the addendum; (2) float16 never acceptable in M0, bfloat16 or float32 only; (3) the one exception, `model.rotary_emb.inv_freq` at float32, bit-for-bit as recomputed; (4) a pass criterion for the numerical check: sequences identical, or at the first difference the token within 2 bfloat16 steps of the reference's best, all 32 prompts, a failure returning to him; (5) memory and batch sizing at the 2,048-token cap; (6) the item-free parts of the load gate run first, the step that uses tuning items waits; (7) the memory numbers 34, 24 and 4 GiB confirmed; (8) the attention setting pinned explicitly and checked after loading. The lead named two for his attention: decision 4 sets a number where the ADR had none, unsupported by any measurement, so real models may fail it for benign rounding reasons and then return to him; decision 6 is a departure from the load gate as one stage. The lead stated what approval starts: loading the four models for the first time, the dtype reading, the numerical check on the 32 fixed prompts, the template check, and sizing on synthetic prompts; no evaluation item scored.

The question asked: "Do you approve the precision addendum with the recommended option on all eight decisions, or do you want to go through them one by one?"

## The human lead's words

> Approve all eight

## The lead's reading

- ADR-0033 addendum 2 is approved as draft 3, with the recommended option on each of the eight decisions. Among them ADR-0033 choice 10's memory numbers (34 GiB peak, 24 GiB in the batch rule, 4 GiB free) are confirmed; the other numbers of section 14 remain his until he confirms them.
- Authorised: writing the load-gate code and the 32 fixed prompts as the addendum defines them, and running the item-free load-gate steps on the four models of set B.
- Not authorised: the repeat-identity step or any step that scores an M0 item; any dataset fetch; any training. If bfloat16 fails for any model, or a model fails the numerical check's criterion, the work stops and returns to him.

Astra review: NOT_PERFORMED
