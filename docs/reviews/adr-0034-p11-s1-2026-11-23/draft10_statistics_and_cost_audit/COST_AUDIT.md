# P11-S1, ADR-0034 draft 10: audit of the cost projection (part 5)

- Auditor: `arbor-auditor` subagent, running as **Claude Opus 5.5 (`claude-opus-5-5`)**, from session metadata. Date 2026-11-30.
- Standing: independent engineering evidence. Not Astra validation, not human approval. `Astra review: NOT_PERFORMED`.
- I ran no model, download, training or benchmark. Every figure here is arithmetic on stated rates.
- Draft audited: `ec6cd9ae`, SHA-256 `4722ca15…3d8d`.
- Arithmetic: `s5_cost.py` and `s5_cost_v2.py`, standard library, my own implementation of section 13.1 (not `studies/p11s1/plan.py`). Run as `timeout 60 uv run --project /Users/daniellaloush/dandush03/ArborLM/.claude/worktrees/agent-a0c9d741ea96ce52f --locked python s5_cost.py` (and `s5_cost_v2.py`), Python 3.12.14. Outputs: `rerun2_s5.txt` and `rerun2_s5v2_full.txt` (identical to the system-Python runs `s5_cost.out.txt` and `s5_cost_v2.out.txt`).

## Summary in plain language

**Is anything measured? No, and it cannot be yet.**
- Every rate behind draft 10's hours is assumed: seconds per training update of each arm, seconds per scored item, the float32, larger-model and look-up factors, and teacher tokens per second.
- They come from two earlier reviews' estimates, which rest on arithmetic about floating-point operations, not on any run of these models.
- No Qwen model has been downloaded or run on this machine, so none of these rates can have been measured.
- The only measured figures in the cost basis come from another study, P10-I-S2 Part T, on other models: its counting rehearsal took 14.58 h, and its counting cells were 20 to 45 % slower than its measuring rehearsal.
- That same study's registered training stage then took **1.57 times** what its counting rehearsal projected, because parallel workers ran out of memory. Draft 10 does not cite this.

**What I reproduced.** Every hour figure of draft 10 reproduces to within 0.05 h: 51.8, 56.5 and 65.8 h for Tier 4; 71.5 and 88.8 h for Tier 3; 110.0, 148.0 and 212.5 h; the days of section 13.2; the slow-down case of 60.7 h; and composition, 0.8 + 1.1 h for 58.3 h in all. The pre-freeze table sums to 37 h (43 h with D2), where the draft says "about 38 (44)".

**The projection sits on a knife edge.** At central rates Tier 4 at U = 1,000 with the composition block is 58.3 h, against an admissible 59.4 h.
- A **2 %** uniform slow-down drops the composition block.
- **5 %** drops U to 500.
- **15.3 %** leaves nothing admissible: the study reads NOT RUN (PROJECTED COST ABOVE THE BOUND).
- Scoring of worked items is 70 % of the hours, so the number of training updates is not the lever: halving U saves 4.7 h.

**Low / central / high** (the draft's own range is 0.5 to 2.5 times):

| Case | Rates | Tier 4, U = 1,000, with composition | What the rule chooses |
|---|---|---|---|
| Low | × 0.5 | 30.2 h | Tier 3, U = 2,000 (46.7 h, 4.8 days): the reduced line for the larger model enters; P-out and the monitored parts drop out |
| Central | × 1 | **58.3 h (5.9 days)** | That plan, with 1.1 h of room |
| High | × 2.5 | 142.8 h (13.7 days) | **Nothing**: NOT RUN (PROJECTED COST ABOVE THE BOUND) |

**Does the six-day cap hold under the high case?** Yes, but only because the rule refuses to run. The run itself never exceeds 6 days. The hours spent before the refusal is known are lost: about 10 h central (5 to 22 h) of P11-S1 work (item generation, teacher answers, the measuring rehearsal), plus M0's own stages.

**What is dropped first (the draft's own rule):**
1. tiers in order 1 → 4 (the larger dense model and the second teaching order go first);
2. inside a tier, the composition block before U;
3. then U from 2,000 to 1,000 to 500;
4. then NOT RUN.

The human lead's lean H14 (b), not scoring P-out, saves 4.4 h and moves the NOT RUN point from +15 % to +26 %.

**When can it be called measured?** Not before P11-S1's own measuring rehearsal (S1-b2), and it is fixed only at the counting rehearsal (S1-b4).
- M0's measuring rehearsal (R2) can measure the scoring rates of the student and of the larger model, and the teacher's generation rate.
- No M0 stage trains anything. It cannot measure update rates, the float32 factor or the look-up factor.

## 1. Where each rate comes from

| Rate (section 13) | Central value | Source, as recorded | Measured? |
|---|---|---|---|
| u_F: H, A / D1 / D2 (s per facts update) | 0.4, 0.4 / 0.6 / 1.2 | Draft 10 section 13 "Basis": "Review 2's ranges, with one central value each, fixed here as planning rates [E]". Review 2 (`experiments/_scratch/reviews_20261123/REVIEW_ADR0034_2.md`, section 5): "F updates about 0.3–0.5 s; weights H 1, A 1, D1 1.5"; D2 at 3× by parameter ratio | **Assumed** |
| u_P: H, A / D1 / D2 (s per procedure update) | 1.5, 1.5 / 2.25 / 4.5 | Review 2 section 5: "P updates about 4,700 tokens each, 1.0–2.0 s". Review 1 (`REVIEW_ADR0034_1.md`, Q7): floating-point arithmetic "at 5–10 TFLOP/s achieved on MPS [D]" (from memory, not measured) | **Assumed** |
| w (s per worked item, student, half precision) | 1.0 (range 0.45 to 2.5) | Review 2 section 5; Review 1 Q7: "250–350 output tokens per worked item … 140–550 tok/s" [D] | **Assumed**. The output length depends on M0's worked token limit, chosen in M0's R1 from {384, 512, 768, 1,024} |
| d (s per direct item) | 0.1 | Draft 5 (the implementer's 0.2 was replaced) | **Assumed** |
| φ32 (float32 scoring factor) | 1.75 | Review 2: "D1 and 0-fp32 in float32 on MPS cost about 1.5–2× per token" | **Assumed** |
| φbig (sibling factor) | 3 | Parameter ratio (3.1×) | **Assumed** |
| φR (look-up prompt factor) | 1.5 | "arm R's longer prompts" | **Assumed** |
| g (gates, analysis, report) | 2 h | Section 13 | **Assumed** |
| Teacher generation | 30 to 100 tokens/s; 6 h (3 to 14) for 6,000 answers | ADR-0033 section 11 [E] ("No generation rate has been measured on this stack"; note 1's only figures are a third-party 4-bit table [V]) | **Assumed** |
| Counting rehearsal | 13 h (6 to 30) | "Part T's took 14.6 h": P10-I-S2 Part T, 52,498.7 s, changelog row 34 | **Measured, for another study** (other models, other design) |
| Slow-down column | +45 % on training | Part T: "counting cells trained 20 to 45 percent slower per update than the measuring rates", changelog row 34 | **Measured, for another study** |
| *(not used by draft 10)* Part T's registered training stage | 99.02 h, against "near 63 h" projected at the counting rehearsal's rates (× 1.57); three parallel cells each held 32.5 GB of MPS driver memory and took 23,669 s and 25,535 s against 2,827 s in the counting rehearsal | Changelog rows 34, 37 and 39 (I read the changelog, not the underlying run records) | **Measured, for another study** |

**Plainly: no rate in section 13 is measured for P11-S1's models.**
- The human lead chose model set B on 2026-11-30.
- The brief states that no reference model has been downloaded or run on this machine.
- So every training rate, every scoring rate and every precision factor is an estimate.
- His new precision rule (bfloat16 at least; float32 training; no float16 fallback without asking) adds one more unmeasured item: the speed of bfloat16 on MPS under torch 2.8.0.

## 2. Recomputation

All figures in charged hours, one worker, central rates, costed procedure first.

| (Tier, U) | Training | Worked | Direct | Fixed | Total (mine) | Draft 10 | Days needed (2P/0.9 + 12)/24 |
|---|---|---|---|---|---|---|---|
| 4, 500 | 4.67 | 40.74 | 4.36 | 2 | 51.78 | 51.8 | 5.29 |
| 4, 1,000 | 9.35 | 40.74 | 4.36 | 2 | 56.45 | 56.5 | 5.73 |
| 4, 2,000 | 18.69 | 40.74 | 4.36 | 2 | 65.80 | 65.8 | 6.59 |
| 3, 1,000 | 17.26 | 45.00 | 7.24 | 2 | 71.50 | 71.5 | 7.12 |
| 3, 2,000 | 34.53 | 45.00 | 7.24 | 2 | 88.77 | 88.8 | 8.72 |
| 1b, 2,000 | 34.53 | 66.24 | 7.24 | 2 | 110.01 | 110.0 | 10.69 |
| 2, 2,000 | 53.00 | 81.17 | 11.82 | 2 | 147.99 | 148.0 | 14.20 |
| 1, 2,000 | 72.00 | 122.03 | 16.45 | 2 | 212.48 | 212.5 | 20.17 |

Further checks:
- **Admissible projection:** (132 − 13.2)/2 = 59.4 h. Reproduced.
- **Slow-down:** Tier 4 at U = 1,000 with training +45 % is 60.66 h (6.12 days); the draft says 60.7. Reproduced.
- **Composition, procedure first:** S-train 0.76 h, K 1.11 h, total **58.33 h (5.90 days)**, room 1.07 h; the draft says 0.8, 1.1, 58.3 and 5.9. Reproduced.
- **Composition, facts first:** S-train 4.17 h and K 1.42 h; the draft says 4.2 and 1.4. Reproduced.
- **Facts-first run:** cheaper by 7.59 h; the draft says about 7.6. Reproduced.
- **Pre-freeze:** the rows 6 + 4 + 14 + 13 sum to **37 h** (43 h with D2); the draft says "about 38 h; about 44 h with D2". The ranges sum to **18 to 92 h**; the draft says 20 to 100. Small discrepancies (note C4).
- **Whole study, central:** 37 + 58.3 = 95.3 h. The draft says 95 to 115.

## 3. Sensitivity and the rule's fallbacks (`s5_cost_v2.py`, full precedence; composition tried first per candidate)

| Uniform change in every variable rate | Plan chosen by the rule | Projection |
|---|---|---|
| × 0.5 | Tier 3, U = 2,000, with composition | 46.7 h |
| × 0.75 | Tier 3, U = 1,000, with composition | 55.5 h |
| × 1 | Tier 4, U = 1,000, with composition | 58.3 h |
| × 1.05 | Tier 4, U = 1,000, **without** composition | 59.2 h |
| × 1.10 | Tier 4, **U = 500**, with composition | 58.5 h |
| × 1.153 | Tier 4, U = 500, without composition | 59.4 h |
| × 1.16 and above | **NOT RUN (PROJECTED COST ABOVE THE BOUND)** | – |
| Training only + 45 % (Part T between rehearsals) | Tier 4, U = 500, with composition | 55.6 h |
| Training only + 57 % (Part T's registered overrun) | Tier 4, U = 500, with composition | 56.2 h |
| Worked items at 1.5 s (others central) | NOT RUN | (79.1 h at U = 1,000) |
| Scoring that must run in float32 (if bfloat16 failed the load gate and the human lead chose float32; the fallback cannot be taken without him) | NOT RUN | (76.1 h at U = 1,000) |
| × 2.5 | NOT RUN | (142.8 h at U = 1,000) |

Break-even points:
- The worked-item rate alone, others central: 1.026 s keeps composition; 1.072 s keeps Tier 4 at U = 1,000; 1.187 s keeps Tier 4 at U = 500.
- Worked scoring is 70 to 79 % of the projection.

**With H14 (b) (P-out not scored; X = 600):**
- Tier 4 at U = 1,000 is 52.05 h (53.92 h with composition, 5.5 h of room).
- NOT RUN only beyond a uniform +26.5 % (U = 500).
- Under the slow-down cases the rule then keeps U = 1,000.

## 4. What must be measured, and when, before the projection can be called measured

| Rate | Can M0 measure it? | Where and when |
|---|---|---|
| w, d for S₀ at bfloat16; φbig; the teacher's generation rate | **Yes** | M0's R1 fixes the worked token limit, the main driver of w. M0's R2, the measuring rehearsal, measures seconds per item per evaluation and model "through the same launch scripts as the registered run". Both come after D0b (downloads within M0's budget) and G-load. Rehearsals R1 to R3 have a 48 h cap. Not started |
| u_F, u_P for H, A, D1 (training through the model in float32, with the stay-as-you-were term and its reference forward) | **No**: M0 trains nothing | P11-S1's S1-b2 (measuring rehearsal), after S1-b0 and S1-b1 (6,000 teacher answers, 3 to 14 h) |
| φ32 (float32 scoring) | **No**: M0 scores at bfloat16 | S1-b2 |
| φR (look-up prompts) | **No** | S1-b2 |
| Memory with training state, and the effect of more than one worker | **No** | S1-b2 and S1-b4. Part T's overrun came from exactly this (three parallel cells, 32.5 GB of MPS driver memory each) |
| Everything above, as the rule fixes the tier | – | S1-b4 (counting rehearsal) |

**When the projection becomes measured.** It is provisional at S1-b2 and fixed at S1-b4. Until then "audited" is the most it can be called. This audit is that, not a measurement.

**A cheaper way to learn NOT RUN early.** This is a proposal, and it is work on a real model, so it needs the human lead's approval: **PENDING LEAD REVIEW**.
- S1-b0 already loads the real student for G-LOAD.
- At that point, a timing probe could run: a few hundred updates of each arm on synthetic token sequences of the registered lengths, and bfloat16 against float32 generation on M0 tuning prompts. It needs no teaching material and reads no score.
- That would show whether any tier fits before the teacher's 3 to 14 hours are spent.

## 5. Findings

No BLOCKING cost finding: the rule refuses to run above the bound, so the six-day bound cannot be exceeded by the run.

- **C1 (REQUIRED).** Section 13 and the box must state the margins: 1.1 h (1.9 %) with composition and 2.9 h (5.4 %) without; a uniform slow-down of 15.3 % gives NOT RUN; worked scoring is about 72 % of the hours, so U is not the lever. "6 days admits Tier 4 at U = 1,000" must be read as "at assumed central rates, with 2 % to spare".
- **C2 (REQUIRED).** Add Part T's measured registered-run overrun (training × 1.57 against the counting-rehearsal projection, from parallel-worker memory pressure) beside the 45 % slow-down. State that the run is costed for one worker and that a second worker is admitted only at rates measured with two.
- **C3 (REQUIRED).** State, rate by rate, that nothing is measured for these models, which M0 stage can measure which rate, and that the projection cannot be called measured before S1-b2 (provisional) or S1-b4 (fixed). Put to the human lead (PENDING LEAD REVIEW) whether training and precision rates are timed at S1-b0, before the teacher generation, so that a NOT RUN outcome costs about 2 to 4 h instead of about 10 h (5 to 22).
- **C4 (NOTE).** The pre-freeze table sums to 37 h (43 h) and 18 to 92 h, not "about 38 (44)" and "20 to 100".
- **C5 (NOTE).** If H14 (b) is taken, recompute the box and section 13: −4.4 h, and Tier 4 at U = 1,000 with composition becomes 53.9 h.
- **C6 (NOTE).** At faster-than-central rates the rule picks Tier 3, which drops P-out and the monitored parts and adds the reduced D2 line. The design that runs depends on the measured speed. The labels of section 10.5 already carry the tier, so this is a disclosure, not a defect.
- **C7 (NOTE).** The speed of bfloat16 on MPS is unmeasured. Under the human lead's precision rule a float16 fallback cannot be taken without him. A float32 fallback for scoring would add about 17.8 h and give NOT RUN at central rates.
- **C8 (NOTE).** Every hour figure of draft 10 reproduces within 0.05 h (section 2). My first scenario script (`s5_cost.py`) searched Tier 4 only, an omission of mine. `s5_cost_v2.py` searches the full precedence, and its table is the one reported here.

`Astra review: NOT_PERFORMED`
