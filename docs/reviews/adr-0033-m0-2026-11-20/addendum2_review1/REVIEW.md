# Independent check: ADR-0033 addendum 2 (precision), draft 1, commit 0fed9a8f

**Verdict: APPROVABLE AFTER REQUIRED CHANGES** (0 blocking, 7 required, 8 notes).

- Checker: `arbor-auditor` role, run as Claude Opus 5.5 (`claude-opus-5-5`), 2026-11-30. I did not write the addendum or its script.
- This is independent engineering and mathematical evidence. It is not Astra validation and not human approval. `Astra review: NOT_PERFORMED`.
- Read only: the addendum and its script and output (worktree `m0-spec-push-20261126`); `HUMAN_LEAD_WORDS_17.md` and `_18.md`, ADR-0033 (byte-identical in both worktrees, checked with `diff`), addendum 1, `SOURCE_VERIFICATION.md`, raw headers and configs, `studies/m0/D0A_RECORD_v2.md` and `configs/m0_reference_models.toml` (worktree `agent-a0c9d741ea96ce52f`); installed `transformers` 4.57.1 and `torch` 2.8.0 source in `experiments/m0_env_20261130_b`. I loaded no model weight, built no model, ran no model and used no network. The only writes are in this directory.

## Commands and environment
1. `python3 -I check_sizes_and_headers.py <agent-a0c9d741ea96ce52f>/docs/reviews/adr-0033-m0-2026-11-20/source_verification_2026-11-30/raw` with system Python 3.15.1, standard library only. Output: `check_sizes_and_headers.out.txt` (FAILURES: 0).
2. `env -u PYTORCH_ENABLE_MPS_FALLBACK HF_HUB_OFFLINE=1 experiments/m0_env_20261130_b/bin/python -I probe_torch_flags.py` with Python 3.12.14 and torch 2.8.0. This imports torch only, creates one 1-element MPS tensor and one toy module that has no model in it. Output: `probe_torch_flags.out.txt`.
3. `experiments/m0_env_20261130_b/bin/python -I rope_invfreq_bf16_error.py`. Tensor arithmetic only. Output: `rope_invfreq_bf16_error.out.txt`.

Paths below are relative to `experiments/m0_env_20261130_b/lib/python3.12/site-packages/`.

## A. Buffers and loaded dtypes in the pinned classes

| Fact | file:line |
|---|---|
| The only buffer `Qwen2ForCausalLM` registers is `model.rotary_emb.inv_freq`, with `persistent=False` | `transformers/models/qwen2/modeling_qwen2.py:290` |
| The only buffer `Glm4ForCausalLM` registers is `model.rotary_emb.inv_freq`, with `persistent=False` | `transformers/models/glm4/modeling_glm4.py:309` |
| `inv_freq` is created explicitly as float32 (`.to(device=device, dtype=torch.float)`), whatever the default dtype is. These configs set no `rope_scaling`, so the default rope function is used | `transformers/modeling_rope_utils.py:131` |
| Length 32 (0.5B: head_dim 64; GLM: 128 × `partial_rotary_factor` 0.5) or 64 (1.5B and 7B: head_dim 128). Computed from the configs | `check_sizes_and_headers.out.txt` |
| `original_inv_freq` is a plain attribute, not a buffer. `named_buffers()` does not list it and `.to()` does not move it, so it stays as the CPU float32 tensor. It is used only for dynamic or longrope types, which these configs do not use | qwen2 `:291`, glm4 `:310`, `modeling_rope_utils.py:80-86` |
| There are no position-id buffers. Position ids are built each forward from `cache_position` | qwen2 `:350-357`, glm4 `:387-394` |
| There are no causal-mask buffers. The mask is built each forward: boolean for sdpa, and float in the input dtype (`finfo(bf16).min`) for eager | qwen2 `:371-376`, glm4 `:396-403`, `transformers/masking_utils.py:519-521, 794` |
| There are no integer or boolean buffers in either class | the same files (grep for `register_buffer`) |
| Load path. Parameters are built on the meta device, but buffers are not (`include_buffers=False`), so `inv_freq` is a real CPU float32 tensor from construction | `transformers/modeling_utils.py:4378, 4971`; `transformers/integrations/accelerate.py:37` |
| Loaded checkpoint tensors are cast to the dtype of the meta parameter, which was built under the default dtype that `dtype=torch.bfloat16` sets. Buffers that are not in the checkpoint are not touched | `transformers/modeling_utils.py:1287, 659` |
| If `dtype` is not passed, the model loads at **float32** (back-compatibility default). `torch_dtype=` still works but is deprecated in favour of `dtype=` | `transformers/modeling_utils.py:1289`, `:2284-2285`, `:4669-4670` |
| No `_keep_in_fp32_modules` setting on these classes (base default `None`) | `transformers/modeling_utils.py:1921, 1924` |
| `accelerate` is not installed (D0a's list of 25 packages), so `device_map=` cannot be used. The model is loaded on CPU and moved with `.to("mps")` | `studies/m0/D0A_RECORD_v2.md` |
| `Module.to("mps")` keeps a float32 buffer as float32 on MPS. `Module.to(dtype=torch.bfloat16)` casts it to bfloat16. `named_buffers()` lists non-persistent buffers; `state_dict()` does not | `probe_torch_flags.out.txt` (toy module) |
| D0a's smoke run built and cast its models (`cls(cfg).to(device=dev, dtype=dt)`), so its "bfloat16 buffers only" result is the cast path. The real `from_pretrained(dtype=torch.bfloat16)` load path gives a float32 `inv_freq` | `experiments/_scratch/m0_d0a_20261130/verify_v2.py:10` |

**Therefore:**
- "Every floating-point parameter exactly bfloat16" can hold. All 290, 338, 339 and 523 parameters are BF16 in the headers, and the parameter and tensor counts derived from the configs equal the headers. My recomputation agrees.
- The allowed-exceptions list must contain exactly one entry per model: `model.rotary_emb.inv_freq`, `torch.float32`, `mps`, shape [32] / [64] / [64] / [32], non-persistent, created at `modeling_rope_utils.py:131`. On the CPU reference the same entry applies with device `cpu`.
- No integer or boolean exception is needed.
- The addendum's item 10.3 ("whether these classes hold any such buffer") is settled by the code. It is no longer `[D] UNVERIFIED`.

## B. Places where the library computes in float32 internally (all at or above BF16)

| Where | file:line |
|---|---|
| RMSNorm: input cast to float32, variance and rsqrt in float32, cast back to the input dtype, then multiplied by the bf16 weight. GLM has four norms per layer | qwen2 `:196-201`; glm4 `:281-286` (four norms at `:73-76`) |
| Rotary cos/sin: `inv_freq.float()`, a float32 matmul with the positions, cos and sin in float32, then cast to bfloat16. The code runs under `torch.autocast(device_type=..., enabled=False)`, and **on MPS the device_type passed is `"cpu"`**, so the code turns off CPU autocast, not MPS autocast | qwen2 `:296-306` (`:299-300`); glm4 `:315-325` (`:318-319`) |
| Eager attention softmax in float32, then cast back. This applies only if `attn_implementation="eager"` | qwen2 `:114`; glm4 `:145` |
| Default attention is `sdpa`. The library calls `F.scaled_dot_product_attention` in bf16 with no cast; any internal precision of the MPS kernel cannot be seen | `transformers/modeling_utils.py:2696`; `transformers/integrations/sdpa_attention.py:96-104` |
| Model logits stay bf16 (no upcast; see the comment in the code) | qwen2 `:461-463`; glm4 `:490-492` |
| **`generate()` copies the last-position logits to float32 before the greedy argmax.** The bf16 to float32 conversion is exact, so the argmax and its ties do not change | `transformers/generation/utils.py:2800, 2831` |
| SiLU has no cast. The hub-kernel decorators are no-ops because `kernels` is not installed | `transformers/activations.py:99`; `transformers/integrations/hub_kernels.py:139-147` |

These upcasts are consistent with his rule. The rule sets a minimum precision for the weights ("a minimum of BF16"), and float32 intermediates are above that minimum. They are also consistent with the addendum's wording, which constrains stored tensors. However, two checks as written would misreport them: the "first batch logits, expected bfloat16" record, and a "static test over the import walk" that refuses autocast, `.half()` and casts. See R3 and R4.

## C. Run-time checks on MPS with torch 2.8.0
- `torch.is_autocast_enabled(device_type: str)` exists (`torch/_C/__init__.pyi:1493`), and `torch.amp.is_autocast_available("mps")` is True. Measured: both are False for `mps` and `cpu` at rest, and True inside a planted `torch.autocast("mps"|"cpu", dtype=torch.bfloat16)`. The check works as written.
- **The default MPS autocast dtype is float16** (`torch.get_autocast_dtype("mps")` returns `torch.float16`, measured). A stray `torch.autocast("mps")` would therefore run below his floor. This is a strong reason to keep the check.
- `torch.get_float32_matmul_precision()` exists (`torch/__init__.py:1536`) and returns `highest`. Its own docstring says: "This flag currently only affects one native device type: CUDA." On MPS and CPU it therefore changes nothing, and it does not apply to bf16 matmuls. It can be checked, but the check is vacuous here (N3).
- Compilation. `generate()` auto-compiles only on CUDA or when `compile_config._compile_all_devices` is set, and only with a compileable (static) cache. With MPS and the default dynamic cache it does not compile (`transformers/generation/utils.py:2141-2151`). `disable_compile=True` can be set explicitly. `torch.compiler.is_compiling()` exists (measured False).
- Quantisation. None of the four `config.json` files has a `quantization_config` (measured). No quantiser package (`bitsandbytes`, `optimum`, `torchao`, `accelerate`, `kernels`) is installed. A run-time check can require `getattr(model, "hf_quantizer", None) is None`, and can count module types (only `Linear`, `Embedding`, the RMSNorm class, the rotary class, SiLU and the containers).

## Findings

**R1 (REQUIRED). The exceptions rule passes a degraded load.** Section 3 point 3 refuses "a tensor that is neither bfloat16 on `mps` nor on the list with exactly its listed dtype". Under that wording, a listed float32 `inv_freq` that has been cast to bfloat16 passes, because it is bfloat16 on `mps`. That cast happens with `model.to(device, dtype=torch.bfloat16)`, which is the recipe D0a's smoke run used. Measured consequence: bf16 rounding of `inv_freq` has relative error up to 3.65e-3, which gives rotary-angle errors of up to 2.90 rad (0.5B), 3.55 rad (1.5B and 7B) and 1.34 rad (GLM) at positions below 3,072 (`rope_invfreq_bf16_error.out.txt`). This is still "a minimum of BF16", but it changes the model, and the cast would differ from the CPU reference if that reference is loaded differently.
*Fix:* "A listed tensor is accepted only at exactly its listed dtype, device and shape; anything else, including bfloat16, is a refusal." Fix the load recipe for the MPS system and the CPU reference alike: `from_pretrained(path, dtype=torch.bfloat16 (or float32 for the CPU reference), trust_remote_code=False, attn_implementation=<pinned>)`, then `.to(device)` only, with no dtype argument at any point. Write in the exception list given in section A.

**R2 (REQUIRED). Section 1 item 1 and the section 4 test already decide decision 2.** "bfloat16 or wider" together with "a second test asserts that no key or code path names float16" registers reading 2. Option A (float16) and decision 2(b) then need a further amendment, which the draft does not say. "Wider" is also undefined: float16 is 16 bits, the same width as bfloat16.
*Fix:* Define the admitted set as `{torch.bfloat16, torch.float32}`. State that approving decision 1(a) registers reading 2 unless he chooses 2(b) or 2(c), and that option A would then need its own amendment before any float16 run. Alternatively, make decision 2 a precondition of decision 1.

**R3 (REQUIRED). The logits record expects the wrong dtype.** Section 3 expects the "logits tensor from which the greedy choice is taken" to be bfloat16 on `mps`. Under `generate()` that tensor is float32, an exact copy (`generation/utils.py:2800`).
*Fix:* Record two things: `outputs.logits` (expected bf16 on mps), and the selection-point tensor (expected float32 on mps under `generate()`, as an exact upcast). Name the internal upcasts of section B as known behaviour of the pinned library and record them. A gate should not discover them.

**R4 (REQUIRED). The static test as worded would always refuse.** "A static test over the import walk of every registered entry point refuses" `torch.compile`, autocast, `.half()` and casts. The import walk includes `transformers`, which contains all of these: `torch.autocast` in the rotary code, `.to(torch.float32)` in RMSNorm, `def half` and `get_compiled_call` in `modeling_utils.py`.
*Fix:* Limit the static test to repository-owned modules. Cover the library with run-time checks: `disable_compile=True`, `hf_quantizer is None`, no `quantization_config`, the module-type census, and autocast off for both `mps` and `cpu` (section C).

**R5 (REQUIRED). Section 3 calls the numerical check "the evidence" for kernel-internal precision, but it has no pass criterion beyond finiteness.** ADR-0033 line 376 only records the agreement rate. Section 10 item 5 notes this, but section 8 does not list it as a decision. A threshold can only be set before the agreement rates are first observed, which is before G-load's numerical check runs.
*Fix:* Reword it as "descriptive evidence; only non-finiteness gates". Add to section 8: "Register a token-agreement threshold for the numerical check before G-load, or confirm none." PENDING LEAD REVIEW.

**R6 (REQUIRED). The prompts for the memory and batch-sizing steps are underspecified.** Section 7's table says "a synthetic prompt" for MEMORY at batch 1, which is a registered outcome cause in section 10.1, without a length. It sizes batches at "2,048 tokens generated to 1,024 new tokens" for every mode, but section 7's rule is "plus the token limit", and direct mode's limit is 32. Nothing makes the generation actually reach 1,024 tokens: greedy decoding may stop at EOS.
*Fix:* Use one registered synthetic prompt of exactly 2,048 tokens per tokenizer. For the batch-1 MEMORY step and worked-mode sizing: 2,048 + 1,024 new tokens. For direct-mode sizing: 2,048 + 32. Force the length (EOS suppressed, `min_new_tokens` equal to the limit, for the sizing runs only, recorded). Add the MEMORY prompt to the departures and to section 8.

**R7 (REQUIRED). The decisions list (section 8) is incomplete.** Departures 6 (batch sizing at the cap) and 8 (G-load split, with repeat identity waiting) are marked "Human lead" in section 9 but are missing from section 8. R2's coupling, R5's threshold and R6's MEMORY prompt are not there either.
*Fix:* List each one as a lettered decision, or state explicitly that decision 1(a) covers it.

**N1 (NOTE). Option A wording: "exact for values within float16's range".** bf16 to fp16 is exact only for |x| from 2^-17 to 65,504. Smaller values lose bits as fp16 subnormals and flush to zero below about 2^-25. *Fix:* reword.

**N2 (NOTE). Exception classes.** Since neither class has an integer or boolean buffer, narrow the allowed class to "the listed float32 `inv_freq` only". An "integer buffer" class would be the natural home of packed quantised weights (for example GPTQ `qweight`). Point 4's name-by-name parameter comparison would still catch such weights.

**N3 (NOTE). Matmul precision.** Keep `highest` as a recorded setting, but say it has no effect on MPS or CPU per torch's own docstring, and none on bf16 matmuls.

**N4 (NOTE). Tied heads.** `named_parameters()` drops duplicates by default, so tied models list no `lm_head.weight`. That is what the point 4 comparison with the headers needs. Test the tie by identity (`model.lm_head.weight is model.model.embed_tokens.weight`), not through `named_parameters()`.

**N5 (NOTE). What the gate cannot see; add to the disclosure:**
- `original_inv_freq`, which is not a buffer (CPU float32, unused here);
- the key-value cache tensors (not parameters or buffers; record their dtype on the first batch);
- the sdpa kernel path chosen by MPS;
- the CPU-autocast-only disable inside the rotary code.

**N6 (NOTE). Who classifies a refusal.** Section 3 point 6 leaves "implementation error" against "the stack cannot hold the model" to the lead. Require that every refused attempt is kept with its table and that the classification is reported to him. Any change to `allowed_dtype_exceptions` after the gate's first real run should return to him.

**N7 (NOTE). Withdrawal of the float16 fallback is complete.** It covers ADR-0033 §5 lines 182 and 184, §10.1 line 483, the §13 G-load row (line 591) and the §16 open list (line 673). §14 has no precision row and never mentions the fallback; the new keys of addendum section 4 fill the gap in the freeze list (§13 line 601). Review-record line 749 ("R7 … precision fallback FIXED") is historical text and needs no change. Line 94 already excludes quantised or converted checkpoints. No sentence lets a model below bfloat16, or a quantised or converted checkpoint, into a registered comparison. The quote of his rule matches `HUMAN_LEAD_WORDS_17.md` exactly. The only additions are stricter ones (rehearsals and gates included; no converted checkpoint, which ADR-0033 already had).

**N8 (NOTE). Float32 arithmetic.** Recomputed from the raw headers and confirmed against config-derived counts, with ties handled (the 0.5B and 1.5B models store no `lm_head.weight`; the 7B and GLM models store a separate one). Float32 weights: 1.84 / 5.75 / 28.37 / 35.02 GiB. 7B: 5.63 GiB under 34 GiB and 4.37 GiB over 24 GiB. 9B: 1.02 GiB over 34 GiB. 7B and 9B in GB: 30.46 / 37.60. All equal the addendum (0 mismatches). The conclusions hold. One addition: if the CPU float32 copy and the MPS copy coexist during load, the transient could reach about 2× the weights (7B: 56.74 GiB). This was not measured; it is an upper bound to disclose under option B.

## Answers to the brief, items 5 and 6
- **Item 5, the G-load table.** It matches ADR §13 (line 591) and §7 (lines 360, 375, 376, 381). The 32 fixed prompts and the fixed template example are **undefined**: there is no definition in ADR-0033, addendum 1, `configs/m0_reference_models.toml` or `studies/m0/` (grep, no match). The numerical check also states no number of new tokens.
  - *Smallest registered definition:* one file, for example `studies/m0/gload_fixed_prompts.json`, holding 32 prompts, one template example and the number of new tokens for the check (for example 64).
  - *Who writes them:* a named context, recorded, writes them by hand and draws them from no generator, seed, tuning draw, pool or public set. The hand-checked token sequences come from a different context.
  - *When hashed:* committed and SHA-256-hashed before the first real-model load, then entered in F's frozen list.
  - *Test:* at F, a test asserts no exact-string overlap with the development and sealed pools.
- **Item 6, the open points.** All three are really open in ADR-0033.
  - The agreement threshold must be decided (or explicitly declined) before G-load's numerical check runs (R5).
  - "Longest admitted prompt" is internally inconsistent in ADR-0033, because the pools are generated at F, after G-load. Sizing at the 2,048 cap is the conservative reading. It gives batch sizes no larger than any pool-based reading and changes no threshold. It does fix a frozen system parameter that affects cost and numerics, so it should go to him inside the approval (R6, R7). It does not need a separate ruling.
  - The choice 10 memory numbers are still marked "PROPOSED" in the config (lines 83-85) and are confirmed in no human-lead record I found. ADR §13 makes them a need of G-load, so they must be confirmed before the memory and batch steps. Loading, G-DTYPE-M0 and the numerical check do not use them, but running those steps first is departure 8, which is his call.

## Files
`check_sizes_and_headers.py` / `.out.txt`; `probe_torch_flags.py` / `.out.txt`; `rope_invfreq_bf16_error.py` / `.out.txt`; `SHA256SUMS.txt`. No failed checker attempts in this check.

Astra review: NOT_PERFORMED
