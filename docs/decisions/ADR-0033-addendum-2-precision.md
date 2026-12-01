# ADR-0033 addendum 2 — precision: bfloat16 or wider, no automatic float16 fallback, dtype verified from the loaded tensors

**Status: DRAFT 1 — NOT APPROVED. Not reviewed. Nothing in this document authorises a load, a run, a download or a decision. It becomes registered text for M0 only on the human lead's recorded approval, which is needed before stage G-load.**

- Date: 2026-11-30 (Panama time). Drafted by the `arbor-lead` subagent (Claude Fable 5.2, `claude-fable-5-2`) on the coordinating lead's brief. The drafter read records only: it loaded no model, ran no model, fetched nothing and edited no existing file.
- `SPEC: PENDING ASTRA REVIEW`. `Astra review: NOT_PERFORMED`. Claude review is not Astra review.
- ArborLM is unproven research. This document claims no result. No real model's loaded precision has been verified by anyone: the source verification read file headers only, and stage D0a ran tiny random models only.
- Marks: **[SV]** read in `docs/reviews/adr-0033-m0-2026-11-20/source_verification_2026-11-30/SOURCE_VERIFICATION.md` (safetensors headers and configuration files, on `claude/m0-impl`); **[D] UNVERIFIED** from the drafter's memory; **[E]** arithmetic, by `docs/reviews/adr-0033-m0-2026-11-20/addendum2_scripts/addendum2_float32_sizes.py` (output beside it).
- **Why.** The human lead's rule of 2026-11-30 (`HUMAN_LEAD_WORDS_17.md` on `claude/m0-impl`): "for M0 and P11-S1, all pretrained models and neural-memory weights must use a minimum of BF16 precision. training should remain FP32 initially, with any mixed precision separately validated. no 4-bit or 8-bit quantization in registered scientific comparisons. please explicitly freeze the precision and verify it from the actual loaded tensors, not just the model metadata." ADR-0033 section 5 as approved falls back to float16 by itself if bfloat16 fails the load gate. This addendum narrows that text to his rule.

## 1. The rule, as registered text for M0

1. Every reference model (set B, all four: `HUMAN_LEAD_WORDS_18.md`) is loaded and run at **bfloat16 or wider** in every registered comparison, rehearsals and gates included.
2. No quantised weights of any kind: no 4-bit, 8-bit, other integer or other reduced-bit representation, and no converted or re-exported checkpoint. The files loaded are the published safetensors files at the pinned revisions, by hash (ADR-0033 section 4.2).
3. One precision per system and the same precision for every system (ADR-0033's one-stack rule, sections 5 and 7). **The precision of record is bfloat16 on MPS.** It is what all four published checkpoints store: BF16 in 290, 338, 339 and 523 of their tensors [SV].
4. M0 holds no neural-memory weight; that half of his rule has no object in M0.

## 2. What replaces section 5's precision order

| Step | ADR-0033 section 5 as written | This addendum |
|---|---|---|
| (1) | bfloat16 on MPS | **Unchanged** |
| (2) | If any model fails the load gate in bfloat16, float16 on MPS for every system | **WITHDRAWN as an automatic fallback** |
| (3) | No further fallback: float32 does not fit a 9B model beside other work, and CPU is too slow | The lead takes no fallback. The options are the human lead's (below) |

**The stop.** If any model of the set fails the load gate in bfloat16 on MPS (an unsupported operator, a non-finite value, a load failure, or a refusal of G-DTYPE-M0 that is not an implementation error), the lead stops G-load for every model, records the facts (which model, which operator or tensor, the error text, the stage) and returns to the human lead. No model is run at another precision or on another device meanwhile, except the CPU reference that section 7's numerical check already specifies. Nothing is scored.

**The options then, his alone; the lead recommends at that time and chooses none now:**

| Option | What it is | Consequences |
|---|---|---|
| A. float16 on MPS for every system | Section 5's old step (2) | Two readings of "a minimum of BF16", and **the lead does not choose between them**. *Reading 1:* the rule sets a floor of 16 bits, so float16 meets it; float16 has more significand bits than bfloat16 (11 against 8). *Reading 2:* the rule names bfloat16 and wider formats (float32), so float16 does not meet it; float16 has a smaller exponent range (largest finite value 65,504), and overflow of Qwen-family activations in float16 is the hazard ADR-0033 names ([D] UNVERIFIED there). ADR-0034 draft 12 (not approved) writes reading 2 for P11-S1. The checkpoints would be cast from their stored bfloat16, which is exact for values within float16's range and overflows or loses subnormal values outside it |
| B. float32 on MPS | Wider than BF16; inside his rule | It cannot be one precision for every system on this machine. Weight bytes at float32 [E]: 0.5B 1.84 GiB; 1.5B 5.75 GiB; **7B 28.37 GiB**; **9B 35.02 GiB**. The 9B model's weights alone exceed the 34 GiB peak cap by 1.02 GiB: MEMORY by section 10.1. The 7B model's weights are 5.63 GiB under the peak cap before any activation, cache or framework byte, and 4.37 GiB above the 24 GiB of the batch-size rule, so no batch size, not even 1, meets that rule as written. Only the two small models fit with room. A mixed arrangement (float32 for some, bfloat16 for others) breaks the one-precision rule and is a different study design |
| C. REFERENCE NOT RUNNABLE LOCALLY (PRECISION) for the affected models | The registered outcome | The model stays in the reference set; its rows read NOT MEASURED and its comparisons NOT EVALUABLE LOCALLY (section 4.3). If the affected model is S₀, M0 has no student |
| D. CPU, bfloat16 or float32, for every system | A change of the stack of record | Section 5 calls CPU too slow; no rate has been measured here. It binds M1 to M5 to the same stack (section 5's condition), where a memory would be trained |

**Section 10.1, cause PRECISION.** As written: "Section 5's precision order ends without a finite run of the model." With step (2) withdrawn the order has one step, so the cause would apply as soon as bfloat16 on MPS fails. This addendum puts the stop first: on a bfloat16 failure the lead returns to the human lead, and PRECISION is assigned only by his ruling (option C), or after an option he chose (A, B or D) also ends without a finite run of the model. The cause's place in the order (after NEEDS REPOSITORY CODE, before MEMORY and COST) and "decided before Decision 2, from gates and timing only, never from a score" are unchanged.

## 3. Verification from the loaded tensors: gate G-DTYPE-M0 (new; part of G-load)

Run for each model, after it is loaded on the device and **before any generation**. It runs again after every later load of a model in every stage (R1, R2, R3, M, and each fresh process of the repeat identity gate), and must give the same table hash.

1. **Enumerate** every parameter (`named_parameters()`) and every buffer (`named_buffers()`, persistent or not). For each, read **from the tensor object**: name, shape, dtype, device. Nothing is taken from `config.json`, a safetensors header, a `torch_dtype` argument or the model's `.dtype` property.
2. **Require** every floating-point parameter to be exactly `torch.bfloat16` on `mps`. Any parameter of another dtype (float16, float32, float64, any integer, quantised or complex type) or on another device is a refusal.
3. **Exceptions are fixed beforehand, never found at the gate.** The configuration lists, per model, by name, each tensor that is legitimately another dtype, with its expected dtype, device and reason (integer buffers, position ids; a floating buffer the architecture's code creates and uses in float32, if any). The list is derived from the code of the pinned library's `Qwen2ForCausalLM` and `Glm4ForCausalLM` classes at stage I0-b, written into the configuration and committed **before** the gate first runs on a real model. A tensor that is neither bfloat16 on `mps` nor on the list with exactly its listed dtype is a refusal, and so is a listed tensor that is absent. An exception may only be an integer or boolean buffer or a floating buffer **wider** than bfloat16; no parameter may be an exception; no exception may be float16. Whether these classes have any such buffer on the real load path is [D] UNVERIFIED: D0a's tiny random models showed bfloat16 buffers only, but they were built and cast, not loaded from a checkpoint, and the two paths may treat a non-persistent buffer differently.
4. **Compare with the published files.** The parameter count and each parameter's shape must equal the safetensors headers recorded in the source verification: 494,032,768 / 1,543,714,304 / 7,615,616,512 / 9,400,279,040 parameters in 290 / 338 / 339 / 523 header tensors [SV], name by name. The comparison is on parameters counted once. The two small models tie the output head to the input embedding and store no `lm_head.weight`; the 7B and GLM models store a separate one [SV]. The gate records whether `lm_head.weight` shares storage with `model.embed_tokens.weight` and requires it to match the configuration's `tied_output_head` for that model. The headers on disk are re-read and must equal the recorded ones.
5. **Record.** The full table (one row per tensor, sorted by name) is written into the load-gate record with its SHA-256, the count of tensors per dtype and the parameter total.
6. **Refuse on any mismatch**: ENGINEERING STOP (PRECISION GATE), before any generation. A refusal caused by the implementation is fixed and the gate repeated, with the failed attempt kept. A refusal that shows the stack cannot hold the model at bfloat16 on MPS is the stop of section 2.
7. **The CPU reference of section 7's numerical check** passes the same enumeration with its own expected dtype (`torch.float32` or `torch.bfloat16` on `cpu`) before it generates.

**At run time, in every registered stage:**

- **Autocast off.** `torch.is_autocast_enabled` is false for the device type in use and for `cpu`, checked and recorded immediately before and after every registered forward or generation call. True is a refusal.
- **Float32 matmul precision.** `torch.get_float32_matmul_precision()` is recorded at process start and with each stage record, and must equal the configuration's value, `highest` (the library default; the value ADR-0034 draft 12 requires).
- **No `torch.compile`, no quantisation hook or wrapper, no `.half()`, no cast after the gate.** A static test over the import walk of every registered entry point refuses them. A test plants an open autocast context and requires a refusal.
- **`PYTORCH_ENABLE_MPS_FALLBACK` unset** (already ADR-0033 section 5), read from the process environment and recorded.
- **First batch of every stage, per model:** the dtype and device of the logits tensor from which the greedy choice is taken are recorded (expected bfloat16 on `mps`; a cast inside the library before the choice is recorded as found, not assumed), and the dtype of the generated ids.

**What this cannot see.** The gate reads the type of each stored tensor and the framework's flags. It does not see the arithmetic inside an operator on the device: a backend kernel may compute a product, a reduction or a normalisation at another internal precision or in another order, and nothing in the framework reports it. **The evidence for that remains section 7's numerical check** (greedy output in MPS bfloat16 against CPU float32 or CPU bfloat16 on 32 fixed prompts; a non-finite value fails the precision gate) and the repeat identity gate. That check is on 32 prompts, and ADR-0033 registers no threshold on its token-agreement rate; this addendum adds none.

## 4. The freeze

`configs/m0_reference_models.toml` gains, per model: `dtype_of_record = "bfloat16"`, `device_of_record = "mps"`, `tied_output_head`, the header parameter count and tensor count, the numerical check's reference dtype and device, and `allowed_dtype_exceptions` (a list of name, dtype, device, reason; possibly empty); and, for the stack: `autocast = false`, `float32_matmul_precision = "highest"`. They are hashed at F with the rest of the file (section 13). A test asserts that the configuration's dtype of record, exceptions and matmul value equal the load-gate record's, model by model, and the freeze refuses otherwise. A second test asserts that no key or code path names float16 or a quantised type.

## 5. The numerical check's reference precision

Unchanged. Section 7 compares against CPU float32 for models up to 1.5B and CPU bfloat16 for larger ones. Both are at or above BF16, so his rule is met by either. CPU float32 for the 7B and 9B models would need about 30 GB and 38 GB of weights (30.46 and 37.60 GB; 28.37 and 35.02 GiB [E]) and is not asked for. The limit this leaves is stated: for the two large models the reference shares the 16-bit format with the system under check, so the check compares devices, not precisions.

## 6. What this addendum does not change

Every threshold, margin, grid, cap, size and seed of ADR-0033 and addendum 1; the one-system rule; the decoding rule; the order of the stages; the memory numbers (34 GiB, 24 GiB, 4 GiB); the outcome rules other than the PRECISION cause's trigger; every choice of section 16. Training precision (float32; mixed precision only after separate validation) concerns P11 and is registered in P11's own specification. M0 trains nothing.

## 7. Which load-gate steps touch no M0 item

A separate rule holds any scoring of an M0 item until other decisions are recorded. "M0 item" here means any item of a generator, the tuning draw, a development or sealed pool, or a public set of section 6.7.

| G-load step (section 13) | Prompts it uses, by ADR-0033's text | M0 item? |
|---|---|---|
| Load without repository code | None | No |
| G-DTYPE-M0 (section 3) | None; before any generation | No |
| Precision (a finite run) and the numerical check | "32 fixed prompts" (section 7); their source is not stated | No, **if** the 32 are written for the gate, drawn from no generator, pool or public set, and hashed before the gate. This addendum requires that |
| Template rendering and token ids | "The fixed example", against a hand-checked sequence (section 7) | No, on the same condition |
| Memory at batch size 1 (section 10.1, MEMORY) | Not stated | No, on a synthetic prompt |
| Batch size per (model, mode) | "The longest admitted prompt plus the token limit" (section 7) | No, **if** sized on a synthetic prompt at the admission cap of 2,048 tokens generated to 1,024 new tokens. That is the upper bound of what the rule names, not the same quantity (section 9, row 6) |
| **Repeat identity** | **64 tuning items, twice** | **Yes. It waits.** It also needs the fixed batch size and a prompt format |

So loading, G-DTYPE-M0, the finite run and numerical check, the template check and the memory and batch sizing can run once this addendum is approved and section 13's other needs for G-load hold (I0-b; D0b, done for the models; G-gen's record of record; the memory numbers of choice 10). Repeat identity waits for the rule on M0 items to lift, and G-load is not complete until it has run. No output of any of these steps is scored against an answer.

## 8. Decisions that remain the human lead's

1. **Approval of this addendum.** (a) Approve as drafted; (b) approve with changes; (c) leave section 5 as written. Recommended: (a) after one independent check by `arbor-auditor`.
2. **Would float16 ever be acceptable in M0?** (a) Never: "a minimum of BF16" means bfloat16 or float32 (reading 2); (b) acceptable as a fallback he rules on if bfloat16 fails (reading 1); (c) decide only if the stop of section 2 happens. Recommended: (a), which agrees with ADR-0034 draft 12; the stop of section 2 holds under all three.
3. **The principle of the exceptions list.** (a) As section 3 point 3: fixed in the configuration from the architectures' code before the gate; integer or boolean buffers and floating buffers wider than bfloat16 only; no parameter, no float16; (b) no exception at all for a floating tensor, so a float32 buffer is a refusal and returns to him; (c) another rule. Recommended: (a).

## 9. Departures from ADR-0033 as written

| # | Text as written | What the addendum does | Whose call |
|---|---|---|---|
| 1 | Section 5: "the checkpoint's published half precision" | Names it: bfloat16 on MPS, or wider only by his ruling | Human lead (decision 1) |
| 2 | Section 5, step (2): float16 on MPS for every system if bfloat16 fails | Withdrawn as automatic; the lead stops and returns to him | Human lead (decisions 1, 2) |
| 3 | Section 5, step (3): "No further fallback" | Kept for the lead; the options are listed for him with their costs | Human lead |
| 4 | Section 10.1, PRECISION: "Section 5's precision order ends without a finite run" | Assigned only by his ruling after the stop, or after an option he chose also fails | Human lead (decision 1) |
| 5 | Section 13, G-load: "precision" with no dtype verification from tensors; frozen items name no dtype key | Adds gate G-DTYPE-M0, the run-time checks, the configuration keys and two tests | Human lead (decisions 1, 3) |
| 6 | Section 7: batch size at "the longest admitted prompt plus the token limit" | For the early steps, sized on a synthetic prompt at the 2,048-token cap. This can give a smaller batch size than the text as written | Human lead, on the lead's recommendation |
| 7 | Section 7: "32 fixed prompts", "the fixed example", source unstated | Required not to be M0 items, and hashed before the gate | Lead; disclosed to him |
| 8 | Section 13: G-load as one stage | Its steps that touch no M0 item may run first; repeat identity waits; G-load's record is complete only with it | Human lead |
| 9 | Section 7, numerical check: reference precisions | None; stated to be inside his rule | — |

## 10. What the drafter could not settle from ADR-0033's text

1. What the 32 fixed prompts and the fixed example are, and who writes them.
2. Which prompt "the longest admitted prompt" is at G-load: the development pools are generated at F, after G-load, so only the tuning draw or the 2,048-token cap is available then.
3. Whether the pinned library's classes hold any buffer at a dtype other than the parameters' on the real load path. Not read by the drafter; it is settled from the library's code at I0-b (section 3, point 3).
4. Whether the human lead has confirmed the memory numbers of choice 10, which G-load's memory steps need. Not found in the records read.
5. The numerical check has no registered threshold on agreement; a low agreement rate with finite values passes as written. Noted, not changed.
6. Whether bfloat16 on MPS runs these four models at all under `torch` 2.8.0. Not known; the gate decides.

Astra review: NOT_PERFORMED
