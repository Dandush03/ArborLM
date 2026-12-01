# Recheck: ADR-0033 addendum 2 (precision), draft 2 (commit 45a15711; file SHA-256 3435b568…3ebb)

**Verdict: APPROVABLE AFTER REQUIRED CHANGES.** 0 blocking, 5 required, 4 notes. Of check 1's seven required findings, six are fixed and one (R1) is partly fixed.

- Checker: `arbor-auditor` role, run as Claude Opus 5.5 (`claude-opus-5-5`), 2026-11-30. I did not write the addendum. This is independent engineering evidence. It is not Astra validation and not human approval.
- Read only: draft 2 and `git diff 0fed9a8f HEAD`; installed `transformers` 4.57.1 and `torch` 2.8.0 source in `experiments/m0_env_20261130_b`.
- No weights were loaded and no model was built or run. No network was used. The probe built only the two rotary-embedding submodules (which have no parameters) from the saved `config.json` files, plus `GenerationConfig` objects and small tensors.
- Writes: this directory only.
- Command: `env -u PYTORCH_ENABLE_MPS_FALLBACK HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 experiments/m0_env_20261130_b/bin/python -I recheck_probe.py <agent-a0c9d741ea96ce52f>/docs/reviews/adr-0033-m0-2026-11-20/source_verification_2026-11-30/raw/files` (Python 3.12.14, torch 2.8.0, transformers 4.57.1). Output: `recheck_probe.out.txt`. Section 2 of the probe computes one variable (`nxt`) it never uses; the spacing it reports comes from the bit pattern. I note this and left it as written.
- Paths below are relative to `experiments/m0_env_20261130_b/lib/python3.12/site-packages/transformers/`.

## 1. Check 1's findings, R1 to R7
| | Status | Draft 2 text |
|---|---|---|
| R1 | **PARTLY** | 3.1: "`from_pretrained(<local path>, dtype=torch.bfloat16, trust_remote_code=False, local_files_only=True, attn_implementation=<…>)`, then `model.to("mps")` with no dtype argument"; 3.2 point 3: "A listed tensor passes only at exactly its listed dtype, device and shape … bfloat16 included." The recipe is correct, but the bit-for-bit value test does not say which device the recomputation runs on, and on MPS it fails a correct load (RR1). |
| R2 | FIXED | Section 1 item 1: admitted set "{`torch.bfloat16`, `torch.float32`}"; float16 is "his decision 2 … and is not decided by this text"; section 4 ties test 2 to decision 2(a); section 8.2 states the coupling. A new defect in test 2's wording is RR5. |
| R3 | FIXED | 3.3: `outputs.logits` bfloat16, and the greedy choice taken from a float32 copy (`generation/utils.py:2800, 2831`). How to observe the first of these is N1. |
| R4 | FIXED | 3.3: "Static test, the repository's own code only … It does not cover the library". |
| R5 | FIXED | 3.4: "NOT sufficient evidence by itself"; decision 4, to be taken "before G-load observes any agreement rate". |
| R6 | FIXED | Section 7: sizing prompts of exactly 2,048 tokens; 1,024 / 1,024 / 32 new tokens; full length forced. Mechanism and leak guard are covered in RR3. |
| R7 | FIXED | Section 8, decisions 4 to 7, and the coupling under decision 2. |

## 2. Load recipe against the installed library
- `dtype=` is the accepted keyword: `kwargs.pop("dtype", None)` at `modeling_utils.py:4628`. `torch_dtype=` is kept for backward compatibility only (`:4629`) and is **deprecated** ("`torch_dtype` is deprecated! Use `dtype` instead!", `:4669-4672`; when both are given, `dtype` wins).
- `trust_remote_code` is popped at `:4648`. `local_files_only` is an explicit parameter at `:4392`.
- Without `dtype`, the model loads at float32 (`:1289`).
- With `dtype=torch.bfloat16`:
  - every checkpoint parameter is cast to the dtype of its meta parameter, which is bfloat16 (`:1287`, `:659`);
  - `inv_freq` is created explicitly as float32 (`modeling_rope_utils.py:131`) outside the meta device (`integrations/accelerate.py:37`) and is not touched by the load;
  - `.to("mps")` keeps it float32.
- Measured on the rotary submodules built under default dtype bfloat16: `inv_freq` is float32 on CPU with shapes [32] / [64] / [64] / [32].

**The value test.** The library's computation is `modeling_rope_utils.py:124-131`:
```
base = config.rope_theta
partial_rotary_factor = getattr(config, "partial_rotary_factor", 1.0)
head_dim = getattr(config, "head_dim", None) or config.hidden_size // config.num_attention_heads
dim = int(head_dim * partial_rotary_factor)
inv_freq = 1.0 / (base ** (torch.arange(0, dim, 2, dtype=torch.int64).to(device=device, dtype=torch.float) / dim))
```
- It is the same function for both classes (`ROPE_INIT_FUNCTIONS["default"]`, called at qwen2 `:287-289` and glm4 `:306-308`).
- `device` is `None`, so the computation runs on CPU, because the rotary module is built outside the meta context.
- Qwen2Config has no `head_dim`, so the code falls back to hidden size ÷ heads (64 / 128 / 128). Glm4Config has `head_dim=128` and `partial_rotary_factor=0.5` (`models/glm4/configuration_glm4.py:110-111, 132-133`). With `rope_theta` 1e6 (Qwen) and 1e4 (GLM), this gives dim 64 / 128 / 128 / 64.

Measured:
- A CPU recomputation equals the library buffer **bit for bit** for all four models, both before and after `.to("mps")` and back.
- **The same formula evaluated on MPS differs** by up to 2.98e-8 (in 1 to 2 low bits).
- A bfloat16 round trip is refused, as intended.

## 3. Option (d), decision 4
- **Stricter or looser?** Strictly stricter than "none, as written": everything (d) admits, "none" also admits.
- **The arithmetic is right.** bfloat16 has 8 significand bits, so its spacing on [2^e, 2^(e+1)) is u = 2^(e−7). Between 16 and 32, u = 0.125, so two units = 0.25. Measured spacings:

| Range | u | 2u |
|---|---|---|
| [1, 2) | 0.0078125 | 0.015625 |
| [4, 8) | 0.03125 | 0.0625 |
| [8, 16) | 0.0625 | 0.125 |
| [16, 32) | 0.125 | 0.25 |
| [32, 64) | 0.25 | 0.5 |
| [64, 128) | 0.5 | 1.0 |

  Near a power of two, u depends on whether it is taken at the reference's float32 value or at that value rounded to bfloat16: 31.99 has u = 0.125, but it rounds to 32, where u = 0.25. The wording must say which.
- **Divergence after the first difference is handled:** "tokens after a first difference are not compared". Teacher forcing would be stronger (every one of the 64 positions compared on the reference's prefix), but it is not needed for the criterion to be well defined.
- **Not well defined as worded (RR2):**
  - It tests only the reference's top-two gap. It does not require the MPS token to be one of the reference's top tokens. If the reference has a near-tie at k and MPS chooses the reference's 500th-ranked token, the prompt passes.
  - "Logits" is not pinned: raw `outputs.logits` or after the processors, and at which position.
  - u is not pinned at boundaries or at 0.
  - The batch size of the numerical check is not stated, in ADR-0033 or in draft 2.
- **Gaming.** The lead cannot steer which prompts are used, because they are fixed and hashed before the first load. However, a prompt whose first difference comes early compares few tokens. The record should state the number of compared tokens per prompt.

**Smallest precise wording (proposed; the number is his):**
> For each model and each of the 32 fixed prompts, generate greedily 64 new tokens at batch size 1 on the system (MPS, bfloat16) and on the CPU reference. If the two token sequences are identical, the prompt passes. Otherwise let k be the first position where they differ, t the token chosen on MPS, and r the CPU reference's raw logits at position k (the row of `outputs.logits` that produced its token k, before any logits processor, read as float32). The prompt passes if and only if max(r) − r[t] ≤ 2u, where u = 2^(⌊log2|max(r)|⌋ − 7) is computed on the float32 value max(r) (u = 2^-133 if max(r) = 0). Positions after k are not compared. A non-finite logit on either side fails. A model passes only if all 32 prompts pass. For every prompt, record k, t, the reference's argmax, max(r) − r[t], u and the number of tokens compared. A failure returns to the human lead.

## 4. Generation keywords (question 3)
- `disable_compile`: `generation/configuration_utils.py:418` (default False); honoured at `generation/utils.py:2141`.
- `max_new_tokens` and `min_new_tokens`: `configuration_utils.py:336, 338`. `min_new_tokens` also sets `min_length = min_new_tokens + prompt length` (`utils.py:1685-1693`).
- **EOS is suppressed by `min_new_tokens` itself.** `MinLengthLogitsProcessor` and `MinNewTokensLengthLogitsProcessor` (`utils.py:1169-1193`) set the logits of `_eos_token_tensor` to −inf until the minimum is reached (`generation/logits_process.py:220-228`). No `suppress_tokens` is needed, and a separate suppression would be a different mechanism (`utils.py:1227`).
- Only the EOS ids listed in the generation config are suppressed, which is the "model's listed EOS ids" of ADR-0033 §7.
- Measured: `GenerationConfig(..., max_new_tokens=64, disable_compile=True)` gives `min_new_tokens None`, `min_length 0`. Building a sizing config does not change it.
- **Leak risk:** if the harness mutates one shared `GenerationConfig`, or passes `min_new_tokens` to a shared call path, the sizing setting reaches scored runs. Draft 2 states "no scored run … uses it" but gives no guard (RR3).

## 5. `attn_implementation` (question 4)
- **ADR-0033 §7** says: "`attn_implementation` is pinned to one value for every model; the KV cache is the library's default dynamic cache; both are recorded." It names no value.
- **Library default:** `None` resolves to `"sdpa"` (`modeling_utils.py:2696`). Both classes declare `_supports_sdpa = True` (qwen2 `:262`, glm4 `:336`).
- **The fallback:** if left as the default and SDPA cannot dispatch, the library **silently falls back to `"eager"`**. Only an explicit request for `"sdpa"` raises instead (`modeling_utils.py:2719-2725`).
- Eager changes the internal numerics: its softmax runs in float32 (qwen2 `:114`, glm4 `:145`).
- **Smallest registered definition:** `attn_implementation="sdpa"` passed explicitly in the recipe for every model, for the MPS system and the CPU reference alike, and written in the configuration. After load, the gate requires `model.config._attn_implementation == "sdpa"`; anything else is a refusal (RR4).

## 6. New wording that softens his rule or decides his questions (question 5)
I found none that softens his rule. Decision 1's coverage of the recipe, the prompt definition and the 64 new tokens is disclosed as such. Decision 4 is left his, and draft 2 says "The number is his". The one new defect is in section 4's test 2 (RR5).

## Required
- **RR1.** In 3.2 point 3, write: "recomputed **on CPU** by `modeling_rope_utils.py:124-131` with the model's configuration; compared bit for bit with `inv_freq.cpu()`". A recomputation on MPS differs in the low bits and would refuse a correct load.
- **RR2.** Option (d) as worded admits any MPS token when the reference's top-two gap is small. Replace it with the wording in §3 (chosen token's reference logit within 2u of the reference maximum; raw logits at position k; u defined on the float32 value; batch size 1; non-finite fails). The number remains his.
- **RR3.** For the sizing runs:
  - Name the mechanism: `min_new_tokens = max_new_tokens`, which suppresses the listed EOS ids (`logits_process.py:220-228`), and no `suppress_tokens`.
  - Build each sizing `GenerationConfig` as a separate object.
  - At every scored call, assert that the effective config has `min_new_tokens is None` and `min_length == 0` and equals the frozen scored config's hash.
- **RR4.** Pin `attn_implementation="sdpa"` (or another value, explicitly) in the recipe now, and add the post-load check `model.config._attn_implementation ==` the pinned value. Without an explicit request, the library falls back to eager silently.
- **RR5.** Section 4, test 2, "names a dtype outside `admitted_dtypes`", would refuse the harness's own `torch.int64` token ids and boolean masks. Change it to "names a floating-point, complex or quantised dtype outside `admitted_dtypes`".

## Notes
- **N1.** During `generate()`, the harness never sees `outputs.logits`. With `output_logits=True` it gets the float32 copies instead (`generation/utils.py:2800, 2810`). Observe the bfloat16 `outputs.logits` with a forward hook on the model, or with one separate forward pass, or the required check will refuse a correct run.
- **N2.** The module census should list exact class names, for example: `Qwen2ForCausalLM`, `Qwen2Model`, `ModuleList`, `Qwen2DecoderLayer`, `Qwen2Attention`, `Qwen2MLP`, `Qwen2RMSNorm`, `Qwen2RotaryEmbedding`, `Linear`, `Embedding`, `SiLUActivation` (`activations.py:89, 332`), and the `Glm4*` equivalents. The library's SiLU class is `SiLUActivation`, not `nn.SiLU`.
- **N3.** Write the numerical check's batch size (1 is proposed in §3) into section 7. ADR-0033 does not state it.
- **N4.** Section 12 says the value test is "stricter". It is, once RR1 is applied.

## Files
- `recheck_probe.py`, `recheck_probe.out.txt`
- `draft2_commit.txt` (HEAD and the draft's SHA-256)
- `SHA256SUMS.txt`

Astra review: NOT_PERFORMED
