# ADR-0033 addendum 2 — precision: bfloat16 or float32, no automatic float16 fallback, dtype verified from the loaded tensors

**Status: APPROVED by the human lead on 2026-12-01 as draft 3, with the recommended option on each of its eight decisions (his words: "Approve all eight"; record: `docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_21.md` on `claude/m0-impl`; approval record: `docs/reviews/adr-0033-m0-2026-11-20/ADDENDUM2_APPROVAL.md`). The text below is draft 3 unchanged but for this line (SHA-256 of draft 3 as he approved it: `fa5c27e58d6bebd9a752c24df5665ab4118c9c7dc9ec6a0dc4a8591ee0bc625c`). Drafts 1 and 2 were each checked independently; draft 3 applied the second check's five findings in the checker's wording and was not checked again. From this commit on the file is immutable like every approved ADR. Earlier status, kept: DRAFT 3 — NOT APPROVED. Draft 1 (commit `a096d326` on local `claude/m0-spec`; the same content as `0fed9a8f` on the pushed branch) was checked once, independently (`docs/reviews/adr-0033-m0-2026-11-20/addendum2_review1/REVIEW.md`, SHA-256 `fcd6f824…293f`: approvable after required changes, 0 blocking, 7 required, 8 notes). Draft 2 (commit `485a4ba8` on local `claude/m0-spec`; the same content as `45a15711` on the pushed branch) applied that check and was rechecked once (`docs/reviews/adr-0033-m0-2026-11-20/addendum2_review2/REVIEW_RECHECK.md`, SHA-256 `6ed1d0c8…d217`: approvable after required changes, 0 blocking, 5 required, 4 notes; of check 1's seven required findings, six fixed and R1 partly). This draft is a narrow revision that applies the recheck (section 12) and has not been checked again. Nothing in this document authorises a load, a run, a download or a decision. It becomes registered text for M0 only on the human lead's recorded approval, which is needed before stage G-load.**

- Date: 2026-11-30 (Panama time). Drafts 1 to 3 by the `arbor-lead` subagent (Claude Fable 5.2, `claude-fable-5-2`) on the coordinating lead's briefs. Check 1 and the recheck by the `arbor-auditor` role (Claude Opus 5.5, `claude-opus-5-5`, as their records state). The drafter read records only: it loaded no model, ran no model and fetched nothing.
- `SPEC: PENDING ASTRA REVIEW`. `Astra review: NOT_PERFORMED`. Claude review is not Astra review.
- ArborLM is unproven research. This document claims no result. No real model's loaded precision has been verified by anyone: the source verification read file headers, stage D0a ran tiny random models, and the two checks read library source, built the parameter-free rotary submodules and ran tensor arithmetic on no model.
- Marks: **[SV]** read in `docs/reviews/adr-0033-m0-2026-11-20/source_verification_2026-11-30/SOURCE_VERIFICATION.md` (on `claude/m0-impl`); **[C1]** found by check 1, from the source of the installed `transformers` 4.57.1 and `torch` 2.8.0 or from its own scripts, not re-read by the drafter; **[C2]** found by the recheck in the same way; **[D] UNVERIFIED** from the drafter's memory; **[E]** arithmetic, by `docs/reviews/adr-0033-m0-2026-11-20/addendum2_scripts/addendum2_float32_sizes.py` (recomputed by check 1, 0 mismatches). Library paths are relative to `experiments/m0_env_20261130_b/lib/python3.12/site-packages/`.

## 1. The rule, as registered text for M0

**His words (2026-11-30, `HUMAN_LEAD_WORDS_17.md` on `claude/m0-impl`):** "for M0 and P11-S1, all pretrained models and neural-memory weights must use a minimum of BF16 precision. training should remain FP32 initially, with any mixed precision separately validated. no 4-bit or 8-bit quantization in registered scientific comparisons. please explicitly freeze the precision and verify it from the actual loaded tensors, not just the model metadata."

1. **The admitted set.** In every registered comparison, rehearsals and gates included, every weight of every reference model (set B, all four: `HUMAN_LEAD_WORDS_18.md`) is held at a dtype of the set **{`torch.bfloat16`, `torch.float32`}**. "Or wider" in this document means float32 and nothing else. Whether float16, which has the same 16 bits as bfloat16, also meets "a minimum of BF16" is **his decision 2 (section 8) and is not decided by this text**: float16 is outside the admitted set because nothing here specifies a float16 run, and it could enter only by an amendment of its own (section 8, decision 2).
2. No quantised weights of any kind: no 4-bit, 8-bit, other integer or other reduced-bit representation, and no converted or re-exported checkpoint. The files loaded are the published safetensors files at the pinned revisions, by hash (ADR-0033 section 4.2).
3. One precision per system and the same for every system (ADR-0033's one-stack rule). **The precision of record is bfloat16 on MPS**, which is what all four published checkpoints store: BF16 in 290, 338, 339 and 523 of their tensors [SV].
4. M0 holds no neural-memory weight; that half of his rule has no object in M0.

## 2. What replaces section 5's precision order

| Step | ADR-0033 section 5 as written | This addendum |
|---|---|---|
| (1) | bfloat16 on MPS | **Unchanged** |
| (2) | If any model fails the load gate in bfloat16, float16 on MPS for every system | **WITHDRAWN as an automatic fallback** |
| (3) | No further fallback: float32 does not fit a 9B model beside other work, and CPU is too slow | The lead takes no fallback. The options are the human lead's (below) |

**The stop.** If any model of the set fails the load gate in bfloat16 on MPS (an unsupported operator, a non-finite value, a load failure, or a refusal of G-DTYPE-M0 that is not an implementation error), the lead stops G-load for every model, records the facts and returns to the human lead. No model is run at another precision or on another device meanwhile, except the CPU reference that section 7's numerical check already specifies. Nothing is scored.

**The options then, his alone; the lead chooses none now:**

| Option | What it is | Consequences |
|---|---|---|
| A. float16 on MPS for every system | Section 5's old step (2) | Two readings of "a minimum of BF16", and **the lead does not choose between them**. *Reading 1:* a floor of 16 bits, so float16 meets it; float16 has more significand bits than bfloat16 (11 against 8). *Reading 2:* bfloat16 and float32 only; float16 has a smaller exponent range. The stored bfloat16 values convert to float16 exactly only for magnitudes from 2^-17 to 65,504; smaller values lose bits as float16 subnormals and become zero below about 2^-25; larger ones overflow [C1, N1]. Overflow of Qwen-family activations in float16 is the hazard ADR-0033 names ([D] UNVERIFIED there). ADR-0034 draft 12 (not approved) writes reading 2 for P11-S1. Needs its own amendment (section 8, decision 2) |
| B. float32 on MPS | Inside the admitted set | It cannot be one precision for every system on this machine. Weight bytes at float32 [E]: 0.5B 1.84 GiB; 1.5B 5.75 GiB; **7B 28.37 GiB**; **9B 35.02 GiB**. The 9B model's weights alone exceed the 34 GiB peak cap by 1.02 GiB: MEMORY by section 10.1. The 7B model's weights are 5.63 GiB under the peak cap before any activation or cache byte and 4.37 GiB above the 24 GiB of the batch-size rule, so no batch size meets that rule. If the CPU copy and the MPS copy coexist during the load, the transient could reach about twice the weights (7B: 56.74 GiB; an upper bound from check 1, not measured). A mixed arrangement breaks the one-precision rule and is a different study design |
| C. REFERENCE NOT RUNNABLE LOCALLY (PRECISION) for the affected models | The registered outcome | The model stays in the reference set; its rows read NOT MEASURED and its comparisons NOT EVALUABLE LOCALLY (section 4.3). If the affected model is S₀, M0 has no student |
| D. CPU, bfloat16 or float32, for every system | A change of the stack of record | Section 5 calls CPU too slow; no rate has been measured here. It binds M1 to M5 to the same stack |

**Section 10.1, cause PRECISION.** As written: "Section 5's precision order ends without a finite run of the model." With step (2) withdrawn the stop comes first: on a bfloat16 failure the lead returns to the human lead, and PRECISION is assigned only by his ruling (option C), or after an option he chose also ends without a finite run. The cause's place in the order and "decided before Decision 2, from gates and timing only, never from a score" are unchanged.

## 3. The load recipe and gate G-DTYPE-M0 (new; part of G-load)

### 3.1 The load recipe, fixed

For the system of record:

`model = <class>.from_pretrained(<local path>, dtype=torch.bfloat16, trust_remote_code=False, local_files_only=True, attn_implementation="sdpa")`, then `model.to("mps")` **with no dtype argument**.

For the CPU reference of section 7's numerical check: the same call with `dtype=torch.float32` (models up to 1.5B; an exact widening of the stored values) or `dtype=torch.bfloat16` (larger models), and no move.

**Never, at any point:** `model.to(dtype=...)`, `model.to(device, dtype=...)`, `.half()`, `.bfloat16()`, `.float()`, or any other cast of a module. `dtype=` is always passed: without it the library loads at float32 [C1, `transformers/modeling_utils.py:1289`]. `device_map=` is not used (`accelerate` is not installed).

**The attention implementation is pinned explicitly: `attn_implementation="sdpa"` for every model, for the MPS system and the CPU reference alike.** This is the "one value for every model" that ADR-0033 section 7 requires and never names; this addendum registers it, and it is his to change (section 8, decision 8). It is passed explicitly and not left to the default, because the default also resolves to SDPA but **falls back to eager attention silently** if SDPA cannot dispatch, while an explicit request raises [C2, `transformers/modeling_utils.py:2696, 2719-2725`]; eager attention takes its softmax in float32 and so changes the internal numerics. After every load the gate requires `model.config._attn_implementation == "sdpa"` (3.2 point 5).

**Why.** Each class registers exactly one buffer, `model.rotary_emb.inv_freq`, which the library creates in float32 and which the recipe above leaves in float32 [C1, section 9]. A module-level dtype cast turns it into bfloat16. Check 1 computed what that does: a relative error of up to 3.65e-3 in the rotary frequencies, and rotary-angle errors at positions below 3,072 of up to 2.90 rad (0.5B), 3.55 rad (1.5B and 7B) and 1.34 rad (GLM) (`addendum2_review1/rope_invfreq_bf16_error.out.txt`). Such a load is still "a minimum of BF16" tensor by tensor, and it is a different model. **D0a's smoke run built its tiny random models and cast them (`cls(cfg).to(device=dev, dtype=dt)`), which is the cast recipe: its "bfloat16 buffers only" line is not evidence about the real load path, and under this addendum that state is a refusal.**

### 3.2 The gate

Run for each model after the recipe of 3.1 and **before any generation**; again after every later load in every stage (R1, R2, R3, M, each fresh process of the repeat identity gate), where it must give the same table hash.

1. **Enumerate** every parameter (`named_parameters()`) and every buffer (`named_buffers()`, which lists non-persistent buffers; `state_dict()` does not [C1]). For each, read **from the tensor object**: name, shape, dtype, device. Nothing is taken from `config.json`, a safetensors header, a `dtype` argument or the model's `.dtype` property.
2. **Parameters.** Every parameter must be exactly `torch.bfloat16` on `mps`. Any other dtype or device is a refusal. No parameter may be an exception.
3. **The exception list is closed and exact.** It has one entry per model, fixed here and in the configuration before the gate first runs:

   | Model | Name | Dtype | Device (system / CPU reference) | Shape |
   |---|---|---|---|---|
   | `Qwen2.5-0.5B-Instruct` | `model.rotary_emb.inv_freq` | `torch.float32` | `mps` / `cpu` | [32] |
   | `Qwen2.5-1.5B-Instruct` | `model.rotary_emb.inv_freq` | `torch.float32` | `mps` / `cpu` | [64] |
   | `Qwen2.5-7B-Instruct` | `model.rotary_emb.inv_freq` | `torch.float32` | `mps` / `cpu` | [64] |
   | `GLM-4-9B-0414` | `model.rotary_emb.inv_freq` | `torch.float32` | `mps` / `cpu` | [32] |

   **A listed tensor passes only at exactly its listed dtype, device and shape. Anything else is a refusal, bfloat16 included.** Its values are also tested: `inv_freq` is recomputed **on CPU** by the library's own formula (`transformers/modeling_rope_utils.py:124-131`) with the model's configuration, and the result is compared bit for bit with `inv_freq.cpu()`, so that a tensor cast down and back up is refused too. The recomputation is never run on MPS: the recheck measured that the same formula evaluated on MPS differs from the library's buffer by up to 2.98e-8, in one or two low bits, which would refuse a correct load, while the CPU recomputation equalled the buffer bit for bit for all four configurations, before and after a move to MPS and back [C2]. A buffer that is not on the list is a refusal, whatever its dtype; so is a listed buffer that is absent. There is no class of admitted exceptions (no "integer buffers"): neither class has an integer or boolean buffer [C1], and such a class would be where packed quantised weights would sit. Any change to the list after the gate's first run on a real model returns to the human lead.
4. **Compare with the published files.** The parameter count and each parameter's shape must equal the safetensors headers of the source verification, name by name: 494,032,768 / 1,543,714,304 / 7,615,616,512 / 9,400,279,040 parameters in 290 / 338 / 339 / 523 tensors [SV]. `named_parameters()` lists a tied tensor once, which is what the comparison needs. The tie is tested by identity, `model.lm_head.weight is model.model.embed_tokens.weight`, and must equal the configuration's `tied_output_head` (true for the two small models, false for the 7B and GLM models [SV]). The headers on disk are re-read and must equal the recorded ones.
5. **Library state, at run time:** `getattr(model, "hf_quantizer", None) is None`; no `quantization_config` in the loaded configuration; `model.config._attn_implementation == "sdpa"`; a census of module types by exact class name, fixed in the configuration, that admits only `Qwen2ForCausalLM`, `Qwen2Model`, `Qwen2DecoderLayer`, `Qwen2Attention`, `Qwen2MLP`, `Qwen2RMSNorm`, `Qwen2RotaryEmbedding` (and the `Glm4*` equivalents for the GLM model), `ModuleList`, `Linear`, `Embedding` and the library's `SiLUActivation` [C2], with the count of each recorded.
6. **Record.** The full table (one row per tensor, sorted by name) goes into the load-gate record with its SHA-256, the count of tensors per dtype, the parameter total and the results of points 3 to 5.
7. **Refuse on any mismatch**: ENGINEERING STOP (PRECISION GATE), before any generation. Every refused attempt is kept with its table. Whether a refusal is an implementation error (fixed, gate repeated) or shows that the stack cannot hold the model (the stop of section 2) is the lead's classification, and each classification is reported to the human lead with the kept table.
8. **The CPU reference** passes the same gate with its own expected parameter dtype (`torch.float32` or `torch.bfloat16` on `cpu`) and the `cpu` column of point 3.

### 3.3 Run-time checks in every registered stage

- **Autocast off.** `torch.is_autocast_enabled` is false for `mps` and for `cpu`, checked and recorded immediately before and after every registered forward or generation call; true is a refusal. This check matters: the default autocast dtype on MPS is **float16** [C1, measured], below his floor, so a stray `torch.autocast("mps")` would compute under it while every stored tensor stayed bfloat16. A test plants an open autocast context for each device and requires a refusal.
- **Float32 matmul precision.** `torch.get_float32_matmul_precision()` is recorded and must equal the configuration's `highest`. **It is recorded for completeness and is not evidence of anything here:** torch's own docstring says the flag "currently only affects one native device type: CUDA" [C1, `torch/__init__.py:1536`], so on MPS and CPU the check is vacuous, and it never applied to bfloat16 products.
- **No compilation.** `disable_compile=True` is set in the generation configuration of section 7, and `torch.compiler.is_compiling()` is recorded. (The library would not compile on MPS with the dynamic cache in any case [C1, `transformers/generation/utils.py:2141-2151`].)
- **The scored generation configuration, at every scored call.** Immediately before every scored generation call the effective generation configuration is checked: `min_new_tokens is None`, `min_length == 0`, and its hash equals the frozen scored configuration's. Anything else is a refusal. This keeps the sizing-only setting of section 7 out of every scored run.
- **`PYTORCH_ENABLE_MPS_FALLBACK` unset** (already ADR-0033 section 5), read from the process environment and recorded.
- **Static test, the repository's own code only.** Over the repository-owned modules reachable from every registered entry point, a static test refuses `torch.compile`, `autocast`, `.half()`, any cast of a module or a weight, any quantisation call and `set_float32_matmul_precision`. **It does not cover the library**, which contains all of these in its own source (an autocast context in the rotary code, casts to float32 in RMSNorm) and would always be refused; the library is covered by the run-time checks above and by 3.2 point 5.
- **First batch of every stage, per model, recorded and required:** `outputs.logits` is `torch.bfloat16` on `mps` (the classes do not upcast it [C1, qwen2 `:461-463`, glm4 `:490-492`]), observed by a forward hook on the model, because `generate()` never hands the caller that tensor and `output_logits=True` returns the float32 copies [C2, `transformers/generation/utils.py:2800, 2810`]; the tensor from which `generate()` takes the greedy choice is a **`torch.float32`** copy of the last position's logits on `mps` [C1, `transformers/generation/utils.py:2800, 2831`], an exact widening that changes no argmax and no tie; the generated ids are `torch.int64`; the key-value cache tensors' dtype is recorded (expected bfloat16). Any other finding is a refusal.

### 3.4 What this cannot see

The gate reads stored tensors and the framework's flags. It does not see: the arithmetic inside an operator on the device (a kernel may compute at another internal precision or in another order, and nothing reports it); which kernel path MPS chooses for scaled-dot-product attention; `original_inv_freq`, a plain attribute and not a buffer (CPU float32, unused with these configurations [C1]); and that the library's rotary code switches autocast off for `cpu` only when the device is MPS [C1, qwen2 `:299-300`], which is why 3.3 checks both devices itself.

**For the device's internal arithmetic the only check is section 7's numerical check, and as ADR-0033 has it that check is NOT sufficient evidence by itself.** Its one pass criterion is finiteness ("a non-finite value fails the precision gate"); the token-agreement rate is recorded and gates nothing, so a low agreement with finite values passes. It is descriptive evidence on 32 prompts unless the human lead registers a criterion (section 8, decision 4), which he can only do before G-load observes any agreement rate. For the two large models the reference is itself bfloat16, so the check compares devices, not precisions.

## 4. The freeze

`configs/m0_reference_models.toml` gains: `admitted_dtypes = ["bfloat16", "float32"]`; per model `dtype_of_record = "bfloat16"`, `device_of_record = "mps"`, `tied_output_head`, the header parameter and tensor counts, the numerical check's reference dtype and device, and `allowed_dtype_exceptions` (exactly the entry of 3.2 point 3: name, dtype, device, shape); for the stack `autocast = false`, `float32_matmul_precision = "highest"`, `disable_compile = true`, `attn_implementation = "sdpa"`, the module census, the load recipe's arguments, and the hashes of the files of section 7. They are hashed at F with the rest of the file. Tests: (1) the configuration's dtype of record, exceptions and flags equal the load-gate record's, model by model, or the freeze refuses; (2) no key or repository-owned code path names a floating-point, complex or quantised dtype outside `admitted_dtypes`. Integer token ids and boolean masks are outside the test's scope. Test 2 refuses float16 **as a consequence of decision 2's recommended option (a)**. If he chooses otherwise, float16 is still refused until an amendment of its own changes `admitted_dtypes`, the recipe, the gate's expected dtypes and this test together.

## 5. The numerical check's reference precision

Unchanged. Section 7 compares against CPU float32 for models up to 1.5B and CPU bfloat16 for larger ones. Both are in the admitted set. CPU float32 for the 7B and 9B models would need 30.46 GB and 37.60 GB of weights (28.37 and 35.02 GiB [E]) and is not asked for.

## 6. What this addendum does not change

Every threshold, margin, grid, cap, size and seed of ADR-0033 and addendum 1; the one-system rule; the decoding rule; the order of the stages; the memory numbers (34 GiB, 24 GiB, 4 GiB); the outcome rules other than the PRECISION cause's trigger; every choice of section 16. Check 1 found the withdrawal of the float16 fallback complete across ADR-0033 and found no sentence that admits a model below bfloat16 or a quantised or converted checkpoint (N7). Training precision (float32; mixed precision only after separate validation) concerns P11 and is registered in P11's own specification. M0 trains nothing.

## 7. The prompts of G-load, defined, and which steps touch no M0 item

"M0 item" means any item of a generator, the tuning draw, a development or sealed pool, or a public set of section 6.7. A separate rule holds any scoring of an M0 item until other decisions are recorded.

**The fixed prompts (ADR-0033 names "32 fixed prompts" and "the fixed example" and defines neither).** One file, `studies/m0/gload_fixed_prompts.json`: 32 prompts; one template example; and the number of new tokens of the numerical check, **64**, generated at **batch size 1** (design values proposed here; ADR-0033 states neither). They are handwritten for this purpose by one named context, a fresh `arbor-implementer` context recorded with its model from session metadata, that has not read the outputs of M0's generators, any pool, the tuning draw or any public set. They are drawn from no generator, seed, pool, tuning draw or public set. The hand-checked expected token sequence of the template example is written by a different context (`arbor-auditor`). The file is committed and SHA-256-hashed **before the first load of a real model**, and is frozen at F; a test at F asserts no exact-string overlap with the development pools and none with the sealed pools through their fingerprint set.

**The synthetic sizing prompts.** Per tokenizer, one prompt of **exactly 2,048 tokens** after the chat template (the admission cap of section 7), built from a fixed handwritten passage repeated and cut, stored as ids and hashed with the file above. A batch is that prompt repeated, so no padding reduces the load.

| Sizing run | Prompt | Generation |
|---|---|---|
| MEMORY at batch size 1 (section 10.1) | 2,048 tokens | 1,024 new tokens |
| Batch size, worked mode | 2,048 tokens | 1,024 new tokens (section 7: the largest candidate) |
| Batch size, direct mode | 2,048 tokens | 32 new tokens |

Each is forced to full length by `min_new_tokens = max_new_tokens` alone: that setting itself holds the logits of the generation configuration's listed end-of-sequence ids at minus infinity until the minimum is reached [C2, `transformers/generation/logits_process.py:220-228`; `transformers/generation/utils.py:1169-1193`]. No `suppress_tokens` is used; it would be a different mechanism. Each sizing generation configuration is built as a separate object and never by changing the scored one. **This is a sizing-only setting: no scored run and no other gate uses it**, the text produced is never scored, the setting is written in the record of each sizing run, and the guard of 3.3 refuses it at every scored call. Peak memory is read as section 10.1 specifies.

| G-load step (section 13) | Prompts | M0 item? |
|---|---|---|
| Load without repository code; G-DTYPE-M0 | None | No |
| Finite run and numerical check | The 32 fixed prompts, 64 new tokens | No |
| Template rendering and token ids | The fixed template example | No |
| Memory at batch size 1; batch sizes | The synthetic sizing prompts | No |
| **Repeat identity** | **64 tuning items, twice** | **Yes. It waits** |

No output of any step is scored against an answer. G-load is not complete until repeat identity has run.

## 8. Decisions that remain the human lead's

1. **Approval of this addendum.** (a) As drafted; (b) with changes; (c) leave section 5 as written. Recommended: (a). It covers the load recipe, the fixed-prompt definition, and the 64 new tokens and batch size 1 of the numerical check (section 7) unless he says otherwise. It does not decide items 2 to 7; item 8 says what it registers by default.
2. **Would float16 ever be acceptable in M0?** (a) Never: "a minimum of BF16" means bfloat16 or float32; (b) acceptable as a fallback he rules on if bfloat16 fails; (c) decided only if the stop of section 2 happens. Recommended: (a), which agrees with ADR-0034 draft 12. **Coupling:** under any answer float16 is outside the admitted set today and the stop of section 2 holds. Under (a) that is the registered rule. Under (b) or (c) a float16 run would need its own amendment first (the admitted set, the recipe, the gate, the test of section 4), approved by him before any float16 load.
3. **The exception.** (a) Exactly the one listed float32 `inv_freq` per model, at its exact dtype, device, shape and values; changes return to him; (b) no exception, which no model can meet without the cast that 3.1 forbids; (c) another rule. Recommended: (a).
4. **A pass criterion for the numerical check, decided before G-load observes any agreement rate.** (a) None, as ADR-0033 has it: finiteness only, agreement descriptive. (b) Exact token agreement over the 64 new tokens on all 32 prompts for the models up to 1.5B (against CPU float32), and a stated minimum agreement rate for the two larger ones (against CPU bfloat16). (c) A tolerance on the largest logit difference at the first generated position. (d) **Recommended**, in the recheck's wording, copied verbatim (the checker's words, not the drafter's; it replaces draft 2's option (d), which admitted any token chosen on MPS wherever the reference had a near-tie):

   > For each model and each of the 32 fixed prompts, generate greedily 64 new tokens at batch size 1 on the system (MPS, bfloat16) and on the CPU reference. If the two token sequences are identical, the prompt passes. Otherwise let k be the first position where they differ, t the token chosen on MPS, and r the CPU reference's raw logits at position k (the row of `outputs.logits` that produced its token k, before any logits processor, read as float32). The prompt passes if and only if max(r) − r[t] ≤ 2u, where u = 2^(⌊log2|max(r)|⌋ − 7) is computed on the float32 value max(r) (u = 2^-133 if max(r) = 0). Positions after k are not compared. A non-finite logit on either side fails. A model passes only if all 32 prompts pass. For every prompt, record k, t, the reference's argmax, max(r) − r[t], u and the number of tokens compared. A failure returns to the human lead.

   **The number, 2 units, is his.** Here u is one bfloat16 unit in the last place at the magnitude of the reference's highest logit (0.125 between 16 and 32, so 2u = 0.25 there [C2]). Option (d) is strictly stricter than (a), "none, as written": everything (d) admits, (a) also admits [C2]. A failure is a stop that returns to him, never an automatic outcome. Reasons for recommending it over (b): exact agreement is not guaranteed even for a correct kernel, because bfloat16 activations differ from float32 ones by design and a near-tie can flip, so (b)'s exact clause can fail for a benign reason, and the drafter has no basis for a minimum rate in (b). Nothing has been measured, and rounding accumulated over 24 to 40 layers may exceed 2u. The criterion may not be set or changed after an agreement rate has been seen.
5. **Sizing at the cap (departure 6) and the MEMORY prompt.** Batch sizes and the batch-1 MEMORY reading taken on the synthetic 2,048-token prompts of section 7, forced to full length. This can give a smaller batch size than "the longest admitted prompt" would, never a larger one, and it fixes a parameter that every later stage uses. (a) As drafted; (b) wait for a pool-based reading, which ADR-0033's own order does not allow before F. Recommended: (a).
6. **Running part of G-load first (departure 8).** Loading, G-DTYPE-M0, the finite run and numerical check, the template check and the sizing may run while repeat identity waits. (a) Yes; (b) G-load runs only whole. Recommended: (a); none of those steps touches an M0 item.
7. **The memory numbers of choice 10** (34 GiB peak, 24 GiB in the batch rule, 4 GiB free). They are still marked PROPOSED in the configuration, and no record of his confirmation was found by the drafter or by check 1. The memory and batch steps wait for it; loading, G-DTYPE-M0 and the numerical check do not use them. Recommended: confirm as proposed.
8. **The attention implementation.** This addendum registers `attn_implementation="sdpa"`, passed explicitly and checked after load, as the one value ADR-0033 section 7 requires and does not name. (a) SDPA, the library's default, with no cast inside the library; (b) eager, whose softmax runs in float32 inside the library; either way explicit and the same for every model. Recommended: (a). Approval under decision 1 registers (a) unless he says otherwise; it is his to change before the first real-model load.

## 9. Facts carried in from check 1 [C1]

Not re-read by the drafter. All upcasts below are to float32, which is at or above BF16 and consistent with his rule; they are known behaviour of the pinned library, recorded here so that no gate discovers them.

| Fact | file:line |
|---|---|
| One buffer per class: `model.rotary_emb.inv_freq`, non-persistent | `transformers/models/qwen2/modeling_qwen2.py:290`; `transformers/models/glm4/modeling_glm4.py:309` |
| It is created as float32 whatever the default dtype; the load leaves buffers that are not in the checkpoint untouched | `transformers/modeling_rope_utils.py:131`; `transformers/modeling_utils.py:1287, 659` |
| No position-id, mask, integer or boolean buffer | qwen2 `:350-357, 371-376`; glm4 `:387-394, 396-403` |
| RMSNorm computes in float32 and casts back | qwen2 `:196-201`; glm4 `:281-286` |
| Rotary cos and sin are computed in float32 under `autocast(enabled=False)`, then cast to bfloat16; on MPS the context is opened for `cpu` | qwen2 `:296-306`; glm4 `:315-325` |
| `generate()` takes the greedy choice from a float32 copy of the last logits | `transformers/generation/utils.py:2800, 2831` |
| Eager attention would take its softmax in float32; this applies only if eager attention were pinned | qwen2 `:114`; glm4 `:145` |
| SDPA attention, the library's default, has no cast; the MPS kernel's internal precision cannot be seen | `transformers/modeling_utils.py:2696`; `transformers/integrations/sdpa_attention.py:96-104` |
| The default autocast dtype on MPS is float16 | `addendum2_review1/probe_torch_flags.out.txt` |
| `get_float32_matmul_precision` affects CUDA only | `torch/__init__.py:1536` |

## 10. Departures from ADR-0033 as written

| # | Text as written | What the addendum does | Whose call |
|---|---|---|---|
| 1 | Section 5: "the checkpoint's published half precision" | Names it: bfloat16 on MPS; admitted set {bfloat16, float32} | Human lead (decision 1) |
| 2 | Section 5, step (2): float16 for every system if bfloat16 fails | Withdrawn as automatic; the lead stops and returns to him | Human lead (decisions 1, 2) |
| 3 | Section 5, step (3): "No further fallback" | Kept for the lead; the options are listed for him | Human lead |
| 4 | Section 10.1, PRECISION | Assigned only by his ruling after the stop, or after an option he chose also fails | Human lead (decision 1) |
| 5 | Section 13, G-load: no dtype verification; frozen items name no dtype key | Adds the load recipe, G-DTYPE-M0, the run-time checks, the keys and the tests | Human lead (decisions 1, 3) |
| 6 | Section 7: batch size at "the longest admitted prompt plus the token limit"; section 10.1: MEMORY "at batch size 1", prompt unstated | Synthetic prompts at the 2,048-token cap, forced to full length | Human lead (decision 5) |
| 7 | Section 7: "32 fixed prompts", "the fixed example"; no number of new tokens, no batch size | Defined in section 7; 64 new tokens at batch size 1 | Human lead (decision 1) |
| 8 | Section 13: G-load as one stage | Steps that touch no M0 item may run first; repeat identity waits | Human lead (decision 6) |
| 9 | Section 7, numerical check: finiteness is the only criterion | Unchanged unless he registers one; stated as not sufficient by itself | Human lead (decision 4) |
| 10 | Section 7, generation config: the listed fields | Adds `disable_compile=True`, and the check of the effective configuration at every scored call | Human lead (decision 1) |
| 11 | Section 7: `attn_implementation` "pinned to one value for every model", no value named | Names it: `"sdpa"`, explicit, checked after load | Human lead (decision 8) |

## 11. What must be defined or decided before G-load can run

1. The fixed prompts file of section 7, written, committed and hashed before the first real-model load.
2. The load recipe and the exception list (section 3), in the configuration.
3. `attn_implementation="sdpa"`, registered by this addendum (3.1; decision 8), written in the configuration before the first load.
4. Decision 4 (the criterion of the numerical check), before any agreement rate is observed.
5. The synthetic sizing prompts (section 7) and decision 5.
6. His confirmation of choice 10's memory numbers, before the memory and batch steps (decision 7).
7. Decision 6, for any step to run ahead of repeat identity.
8. Section 13's other needs for G-load: I0-b; G-gen's record of record.

Still not known, and for the gate to find: whether bfloat16 on MPS runs these four models at all under `torch` 2.8.0.

## 12. Response to check 1 and to the recheck

**Check 1 (of draft 1):**

| Finding | Status | Where |
|---|---|---|
| R1 exceptions pass a degraded load | APPLIED: exact dtype, device, shape and values; closed list of one; fixed recipe with no cast; D0a's run named as the cast recipe | 3.1; 3.2 point 3 |
| R2 float16 pre-empted | APPLIED: his words stated; admitted set defined; the test's refusal tied to decision 2 (a); the amendment needed otherwise stated | 1; 4; 8 (2) |
| R3 logits record | APPLIED: `outputs.logits` bfloat16 and the float32 selection copy, both recorded and required | 3.3 |
| R4 static test would always refuse | APPLIED: repository's own code only; library covered at run time | 3.2 point 5; 3.3 |
| R5 numerical check has no criterion | APPLIED: stated as not sufficient by itself; decision 4 with a recommendation | 3.4; 8 (4) |
| R6 sizing prompts underspecified | APPLIED | 7; 8 (5) |
| R7 decisions list incomplete | APPLIED: decisions 4 to 7 and the coupling under 2 | 8 |
| N1 float16 conversion wording | APPLIED | 2, option A |
| N2 exception classes | APPLIED: no class, one named tensor | 3.2 point 3 |
| N3 matmul flag vacuous | APPLIED | 3.3; 9 |
| N4 tie by identity | APPLIED | 3.2 point 4 |
| N5 what the gate cannot see | APPLIED; cache dtype recorded | 3.3; 3.4 |
| N6 who classifies a refusal | APPLIED | 3.2 points 3 and 7 |
| N7 withdrawal complete | No change needed; recorded | 6 |
| N8 arithmetic confirmed; load transient | APPLIED (the transient, as an unmeasured upper bound) | 2, option B |

Added by the drafter in draft 2 beyond check 1: the bit-for-bit value test of `inv_freq` (3.2 point 3), which is stricter and, with RR1 applied, no longer refuses a correct load; `local_files_only=True` in the recipe, on the coordinator's brief.

**The recheck (of draft 2):**

| Finding | Status | Where |
|---|---|---|
| RR1 the value test's device | APPLIED: recomputed on CPU, compared with `inv_freq.cpu()`; never on MPS | 3.2 point 3 |
| RR2 option (d) admitted any MPS token at a near-tie | APPLIED: replaced by the checker's wording, verbatim; the number stays his; stated as strictly stricter than (a) | 8 (4) |
| RR3 sizing mechanism and leak guard | APPLIED: `min_new_tokens = max_new_tokens` alone, no `suppress_tokens`; separate configuration objects; the check at every scored call | 7; 3.3 |
| RR4 attention implementation | APPLIED: `"sdpa"` explicit in the recipe; checked after load; decision 8 | 3.1; 3.2 point 5; 8 (8) |
| RR5 test 2 would refuse integer ids and boolean masks | APPLIED | 4 |
| N1 observing `outputs.logits` | APPLIED: a forward hook | 3.3 |
| N2 census by exact class name | APPLIED | 3.2 point 5 |
| N3 batch size of the numerical check | APPLIED: 1 | 7 |
| N4 "stricter" | APPLIED with RR1 | this section |

Nothing else changed from draft 2.

Astra review: NOT_PERFORMED
