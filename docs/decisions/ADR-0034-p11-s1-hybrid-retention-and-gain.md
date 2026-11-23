# ADR-0034 — P11-S1: does a frozen pretrained backbone with an expandable, sparsely read memory retain and gain capabilities better than adapters, dense training or plain look-up?

**Status: DRAFT — NOT APPROVED. Draft 1, not reviewed. Nothing in this document authorises implementation, a download, a package install, a model load, a run or a decision.**

- Date: 2026-11-23 (Panama time). Drafted by the `arbor-lead` subagent (Claude Fable 5.2, `claude-fable-5-2`, from session metadata) on the scientific lead's brief. No task was delegated for this draft: no implementer, auditor or clerk ran. The drafter read records only, on branch `claude/p11-s1-spec` cut from `origin/main` at `b6a73837`. It ran no model, no test, no download and no heavy computation.
- `SPEC: PENDING ASTRA REVIEW`. `Astra review: NOT_PERFORMED`. Claude review is not Astra review.
- ArborLM is unproven research. This document claims no result. P1 to P10-I, M0 (ADR-0033) and ADR-0032, with their thresholds, labels, records and rulings, stand exactly as recorded. No existing file is edited.
- Marks used: **[V-n1]** a figure taken from `docs/reviews/adr-0032-model-level-2026-11-20/LITERATURE_NOTE_1.md` through ADR-0033, not re-read at its source; **[D] UNVERIFIED** from the drafter's memory; **[E]** an estimate. None is a fact of this specification until re-read or measured.
- **[KNOWN].** No pretrained model has been loaded, trained or scored in this project's model-level work. No rule below was written after seeing a score of any arm.

> **For the human lead.**
> - **What P11-S1 is.** The first test of your hybrid: one small pretrained Qwen model, kept frozen, with a memory that grows by adding rows and reads only a few of them per token. It is taught two new capabilities one after the other. The same teaching is given to four alternatives: a conventional adapter (LoRA) of the same size, dense training of the same backbone, a larger dense Qwen model, and plain look-up of the stored teaching text. The untouched backbone is the reference for everything.
> - **Two readings, never averaged.** GAIN: what each system can newly do, on held-out items. RETENTION: what it still can do afterwards, both what the backbone could do before and the capability taught first after the second is taught.
> - **What it can tell you.** Whether, at this size and on these tasks, the hybrid is ahead of, level with or behind each alternative on each reading. Every outcome has a label fixed in advance, most of them negative or inconclusive (section 9).
> - **What it cannot tell you.** Anything about parity with the teachers, about efficiency, about storage on SSD, about two teachers, or about scales beyond this one. It runs on development items, never on M0's sealed items.
> - **What is new and unproven in it.** The memory has never been attached to a pretrained token-level model. Addresses learned from natural text have never been shown to work: every earlier addressing result used synthetic records with the answer position given, and the P10-I-S2 store used addresses supplied by rule. A failure of addressing is a likely outcome and has its own label.
> - **Cost (ESTIMATE, nothing measured).** No download beyond the model set you choose for M0; P11-S1 needs three of its models (about 19.3 GB in set B). Registered run: about 46 to 176 hours of machine time at the full design, about 25 to 94 at the reduced design that the code falls back to on a cost projection. Before the freeze: about 21 to 60 hours (teaching material, calibration, rehearsals). Uncertain by a factor of about three.
> - **It cannot be frozen before M0 delivers** (section 11). M0 stands at an engineering stop today. What can be built now, without M0, is listed in section 11.2.
> - **Yours alone:** the twelve decisions of section 16.

## 1. Question, readings, verdict lines and non-claims

**Direction (the human lead, 2026-11-23, verbatim).** "my preference for ArborML is not flat versus dense. It's a hybrid: a capable dense pretrained backbone, complemented by an expandable trainable memory system that retrieves only what is needed. The unresolved scientific question is whether that combination can retain and gain capabilities better than simply training a larger dense network or using conventional adapters."

**Question.** One pretrained student S₀ is taught capability 1, then capability 2, in both orders. On held-out items, scored with M0's harness:

1. **GAIN.** Does each system acquire each taught capability, and is the hybrid ahead of, level with or behind each alternative right after the capability is taught?
2. **RETENTION.** After the second capability is taught, does each system keep (a) the capability taught first and (b) what S₀ could already do on evaluations that were never taught? Is the hybrid's retention better than, level with or worse than each alternative's?

The two readings are computed separately for every arm and every comparison. No number, label or table combines a gain with a retention figure, and no average is taken over capabilities, evaluations, parts or orders for any label.

**Four verdict lines, one per alternative**, each a label from the closed table of section 9: hybrid against the adapter (line A); against dense training of the same backbone (line D1); against the larger dense model (line D2); against plain look-up (line R). A fifth line states the hybrid's own readings against the untouched backbone. A study-level summary follows by a fixed rule.

**Standing of the evidence.** Model-level in kind (a pretrained model, task evaluations) and limited in scope: the comparisons are with conventional adaptation of the same student and with one larger model of its family, on development items. Every label, table and summary carries directly above it the fixed line:

> "P11-S1: one small pretrained student, two taught capabilities, development items only; comparison with conventional adaptation, not with the teachers; capability parity with the reference models is untested; no efficiency claim."

**Non-claims, whatever the outcome.**

- Not parity. None of ADR-0032's labels (PARITY, NO HARM, RETENTION HOLDS, MATCHES CONVENTIONAL ADAPTATION, the section 7 labels) is printed. P11-S1 uses its own labels.
- Not efficiency. Rows read per token, parameters, bytes and seconds are recorded as cost and budget records. Logical counts support no efficiency statement, and measured seconds on a shared machine support no throughput claim.
- Not two-teacher transfer. One teacher supplies material; the second teacher, complementarity and composition are outside this study.
- Not scale. One backbone size, one memory size per step, two capabilities.
- Not code writing. If the taught procedure is C1, it is called code tracing.
- Not a property of memories in general. The hybrid here is one design (section 4).
- No outcome is reported as an achievement. A favourable label is a statement about these arms on these items at these sizes.

## 2. What binds this specification, and how P11-S1 stands beside the M ladder

- ADR-0032, section E2: the two levels of evidence, the margin rule, the power rule, the label structure, the order of the M ladder. The human lead reviews them today and may overrule them.
- His standing words: capability parity is mandatory and comes before efficiency; predictive loss on a small frozen backbone is component evidence only; no average may hide a regression; frozen experiments are not modified and no unproven capability is assumed.
- ADR-0033 (M0): the harness, the one-system rule, the splits and seals, the generators.

**The overlap with the M ladder, stated plainly.** P11-S1 covers ground that ADR-0032 gives to rungs M1a (attachment), M1.5 (teaching material), M1b (no harm), M2 (one look-up and one other capability against conventional adaptation) and M3 (retention over a sequence), in one study and against conventional adaptation only. The ladder's order was approved by the lead under the weekend delegation and each rung needs its own specification. P11-S1 does not replace any rung and consumes none of M0's sealed items or reserved development items (section 6.4). Whether it stands beside the ladder under its own labels (recommended) or is declared to be those rungs is decision 1 of section 16.

## 3. Models

P11-S1 chooses no model. It uses the set the human lead chooses for M0 (ADR-0033 choice 1) and three of its four models. Figures as ADR-0033 section 4.2 gives them, all [V-n1], all re-read from the repository listing at the pinned revision at M0's stage D0b:

| Role in P11-S1 | Set B | Set A |
|---|---|---|
| Student S₀ (arms 0, H, A, D1, R) | `Qwen/Qwen2.5-0.5B-Instruct`, 494,032,768 parameters, 0.99 GB | `Qwen/Qwen3-0.6B`, 751,632,384, 1.50 GB |
| Larger dense model (arm D2): M0's sibling | `Qwen/Qwen2.5-1.5B-Instruct`, 1,543,714,304, 3.09 GB | `Qwen/Qwen3-1.7B`, 2,031,739,904, 4.06 GB |
| Teacher, source of teaching material for the procedure | `Qwen/Qwen2.5-7B-Instruct`, 7,615,616,512, 15.23 GB | `Qwen/Qwen3-8B`, 8,190,735,360, 16.38 GB |
| **Bytes P11-S1 needs** | **19.31 GB** | **21.94 GB** |
| Not used by P11-S1 | `zai-org/GLM-4-9B-0414`, 18.80 GB | the same |

**Downloads.** None beyond M0's. The cumulative total after M0 is 40.8 GB (set B) or 43.4 GB (set A) by ADR-0033 section 4.1, under the 50 GB limit. If the human lead wants P11-S1's models fetched before the rest of M0's set, that is a part of M0's stage D0b brought forward, with M0's ledger, licence re-reading and repository-code check unchanged; it is decision 3. Worked figures below use set B.

**Loader.** The locked environment holds `torch==2.8.0` and `psutil==7.0.0` and nothing else (read from `pyproject.toml` and `uv.lock` on 2026-11-23). It has no tokenizer, no weight-file reader and no model classes. P11-S1 proposes **no amendment of its own** to `uv.lock` or `pyproject.toml`. It uses the route the human lead chooses for M0 (ADR-0033 choice 8), because ADR-0033 section 5 binds every later study to the model code M0 measured. P11-S1 adds one requirement that M0 does not have: gradients flow through the student, and a module is inserted inside its forward pass. Under option 3 (the models re-implemented in plain torch and checked once against the library, the pattern P10-S2 used for its 135M-parameter student) that is code the project owns. Under option 2 (a separate hash-pinned package set) it is done by forward hooks on library modules in that second environment, and the training path then also runs outside the lock. The drafter's recommendation for P11-S1 is option 3 (decision 4). LoRA is written inside the study in plain torch under every option; no adapter package is added.

## 4. Arms

Every trained arm gets the same teaching material, the same number of updates, the same batch size, the same optimiser, the same size of rate search and the same stay-as-you-were term (section 6.3).

### 4.1 Arm 0 — the untouched backbone

S₀ as M0 measures it. Reference for every gain and every retention reading. The untouched sibling is scored too (arm 0-big), as the reference for arm D2.

### 4.2 Arm H — the hybrid (the system under test)

The backbone is frozen bit for bit. One read site: after block L of the student, at every token position.

**Expansion block.** Teaching step j adds block j: N rows, each a key k ∈ R^64 and a value V ∈ R^d (d the student's width; 896 for set B [D] UNVERIFIED); a query head q_j(h) = W_j·h + b_j from the hidden state h at the read site; a no-read score c_j (one learned number); a scalar gate g_j with initial value 0.

**Read.** For row s of block j the score is a_s = cos(q_j(h), k_s). Over all rows of all blocks, the 8 largest scores are selected, ties to the lowest row index. Weights are a softmax at temperature 0.2 over the 8 selected scores and one extra entry, the no-read score of the newest block, whose value is the zero vector. The read r = Σ w_s · g_σ(s) · V_s is added to the output of block L. A position where the no-read entry takes the weight adds nearly nothing.

**Growth.** At step 2 a new block is appended. Block 1 (keys, values, query head, gate) is frozen bit for bit. One top-8 runs over both blocks. Retention is therefore empirical, not by construction: new rows can displace old rows from the top-8.

**Sizes (proposed).** N = 4,096 rows per block. Parameters per block: 4,096 × (896 + 64) + (896 × 64 + 64) + 1 + 1 = 3,989,570, about 0.81 % of the student. Two blocks: 7,979,140.

**What is carried from earlier studies.** The flat key-value store with cosine keys, a top-8 read by exact scan of every key, read temperature 0.2, addition to the residual stream, the zero-initialised gate and append-and-freeze growth (ADR-0017 section 5.1; ADR-0022 sections 5 and 6.3; ADR-0025 arm M-append). No tree, no index, no router.

**What is NEW and unproven, each a way this arm can fail.**

1. **Learned addresses on natural text.** The query is computed from the model's own hidden state at every position. No address, task marker, answer position or word code is supplied by rule. Earlier evidence: P9-I, every learned query interface collapsed onto 1 to 6 rows; P10-S0 and P10-I-S0, addressing qualified up to one fact per row on synthetic records of a 27,392-parameter byte model with the answer position given. None of it is evidence for this setting.
2. **The attachment itself**: width 896 against 32, tokens against bytes, a pretrained model against one trained here.
3. **The no-read entry** and a per-block query head. Neither has been tested.
4. **Key width 64** (earlier stores used 16 with rule-made codes).

**Oracle addresses are not part of arm H and carry no verdict.** One separately labelled diagnostic arm exists, for facts only (section 4.7).

### 4.3 Arm A — the conventional adapter

LoRA on the query and value projections of every block of S₀, backbone frozen. Rank: the largest whose parameter count does not exceed one expansion block's; the code computes it from the pinned `config.json` and stops if the difference exceeds 0.5 %. For set B the expected rank is 59 (3,987,456 parameters, −0.05 %) [D] UNVERIFIED. **Sequence policy, mirroring H:** step 2 adds a second adapter of the same rank; the first is frozen; both apply at every position.

### 4.4 Arm D1 — dense training of the same backbone

Full fine-tuning of S₀: every weight trainable, the same material and updates; step 2 continues from step 1's weights. It adds no parameter and changes all of them.

### 4.5 Arm D2 — the larger dense model

M0's sibling, about 3.1 times S₀'s parameters in set B, taught the same material with the same number of updates through a LoRA adapter of the same parameter count and the same sequence policy as arm A. This is the reading of "a larger dense network" that fits one machine: the extra capacity is bought as dense pretrained weights instead of memory rows. Full fine-tuning of the sibling is not specified; its memory need is not known to fit beside other work.

### 4.6 Arm R — plain look-up, nothing learned

The teaching texts are stored as they are. For each evaluation item the most similar stored texts are placed in S₀'s prompt before the question, up to 1,024 prompt tokens, most similar last. Two similarity rules are registered: word-level TF-IDF cosine, and cosine of S₀'s own mean hidden state at the read site (no further model). The rule is chosen once, on calibration items, by the higher calibration score, for both capabilities together. Retrieval is deterministic, so every R prompt is built and tokenised before the run. After step 2 the store holds both capabilities' texts and one search runs over all of them. Its longer prompt is a cost and is printed.

### 4.7 Descriptive arms (one replicate; they enter no verdict line)

| Arm | What it is | Why |
|---|---|---|
| H-seq | One block, continued on step 2, no growth | The unprotected memory: what append-and-freeze buys |
| A-seq | One adapter, continued on step 2 | The usual sequential adapter |
| A-replay | A-seq with one quarter of each step-2 batch drawn from step 1's material | The conventional remedy for forgetting; it is given stored data H does not get (decision 7) |
| H-oracle (facts only) | Arm H's block with the row for each fact supplied by rule from the entity name | Tells an addressing failure from a storage failure. Labelled on every line: "oracle-assisted (addresses supplied by rule); not learned addressing; diagnostic only" |

### 4.8 What "equal" means, and which equalisation carries each line

Four budgets are recorded for every arm: **added stored parameters and bytes**; **training exposure** (teaching items, updates, batch size) and, beside it, measured training seconds; **inference cost** (measured seconds per item and prompt tokens; rows and parameters read are printed as logical counts only); **total stored bytes**.

| Line | Equalised (carries the verdict) | Not equalised, printed, and whom it favours |
|---|---|---|
| H against A | Added parameters within 0.5 %; exposure; rate-search size | Inference seconds (H scans every key): unknown direction, measured |
| H against D1 | Exposure; rate-search size | D1 trains about 124 times more parameters and needs more compute per update: favours D1. D1 stores a second full copy of the model per version: a cost of D1 |
| H against D2 | Exposure; rate-search size; total stored bytes of H at or under D2's (M0's bound on S) | D2 uses about three times the training and inference compute: favours D2 |
| H against R | The teaching material itself | R trains nothing; R's prompts are longer; R stores text: printed |

**The verdict equalisation is exposure** (the same teaching items and the same number of updates), with added parameters also equal for line A and stored bytes bounded for line D2. On every line, whatever is not equal is at least as large for the alternative as for H, except inference seconds on line A, which are measured and printed. **A second reading at matched measured training seconds is printed and is descriptive**: each arm at the registered snapshot whose charged training seconds are nearest to H's at U. It enters no label, because seconds on a shared machine are not a stable unit.

**Rate search, equal for every trained arm:** three learning rates times one two-way structural option, six settings each, on calibration items. H: read site after block ⌊B/3⌋ or ⌊2B/3⌋ (B the number of blocks). A and D2: LoRA on query and value projections, or on every linear layer at the rank that keeps the count. D1: all blocks, or the upper half.

## 5. Capabilities taught

Two capabilities, chosen so that one is a look-up and one is not (the distinction ADR-0032 draws for M2).

**F — invented facts (the look-up).** M0's K0 generator of fictitious entities and facts: every model is at chance on them by construction. 2,048 facts are taught (half a fact per row of a block; the one-fact-per-row licence of P10-I-S0 is context from another setting, not evidence here). Teaching text: each fact stated in four statement forms. No teacher is involved; no model knows these facts.

**P — a procedure (not a look-up).** One of M0's private evaluations (R1, R2, M1 or C1), chosen by code from M0's development record before any P11-S1 score exists: among the evaluations whose part A is evaluable and reads TEACHER AHEAD for the set's Qwen teacher, the one with the largest lower bound L of (teacher − S₀); ties to the order R2, C1, M1, R1. If none qualifies, P11-S1 is NOT EVALUABLE (NO TEACHABLE PROCEDURE) and is not run. Teaching text: the teacher's worked answers to 8,000 new items generated from part-A families, kept only when the extracted answer equals the generator's; 4,000 accepted items are used, by a registered draw. Fewer than 4,000 accepted: NOT EVALUABLE (TEACHING MATERIAL SHORT), decided before any training.

**Sequence.** Two orders, F then P and P then F, in every replicate. A step is U updates on that capability's material only. No replay in any verdict arm.

## 6. Material, evaluations and independence

### 6.1 Gain evaluations (held-out items only; no recall of a teaching item enters any label)

| Part | Items | What is held out |
|---|---|---|
| F-para | 1,500 taught facts, one question each | The question forms: two forms never used in teaching, different in wording and in word order from every statement form. The fact itself is necessarily taught |
| P-in | 1,500 new items from part-A families | The items: no teaching item, checked after normalisation |
| P-out | 1,500 items from part-B families | The families: no teaching item, template or family of part B is ever used (ADR-0033 section 6.4) |

P-in and F-para carry the gain reading. P-out is read with the same rules and printed as the generalisation suffix (section 9.5); it enters no verdict line. Also printed, in no label: recall of teaching items; 500 untaught invented facts, on which every arm should stay at chance (above the floor band: flag GUESSING); two-fact chains over taught facts.

### 6.2 Retention evaluations

- **RET-SEQ:** the gain part of the capability taught first (F-para or P-in), scored again after step 2, on the same items.
- **RET-BASE:** every gate-candidate evaluation part of M0 that is not the taught procedure: the other three private evaluations in both parts (six parts, worked mode) and L1, K1, K2 (three parts, direct mode), 1,000 items each, scored on the final snapshot and compared with arm 0 on the same items.

### 6.3 Training

Loss: next-token cross-entropy on the answer part of each teaching text. Every update also carries the **stay-as-you-were term**, identical for every trained arm: one quarter of the batch is windows of WikiText-2 (already on disk), with the loss the divergence from S₀'s own next-token distribution on those windows (for D2, from the untouched sibling's). Without it the hybrid's no-read entry gets no training signal on unrelated text. Batch 16; AdamW, no weight decay, clip 1.0, constant rate, fresh optimiser state per step; snapshots at U/4, U/2 and U; only the snapshot at U is scored for labels.

**U is fixed by cost, never by a score.** Ladder {500, 1,000, 2,000}. The code takes the largest rung whose projected registered run, from the measuring rehearsal's cost record alone, stays under the budget bound (section 12). Calibration then reports, per arm, whether the calibration score still rises by more than 0.01 between U/2 and U; if so every label carries NOT CONVERGED AT U. This is the lesson of P10-I-S2 Part T, where a score-driven ladder selected a duration the registered budget could not hold.

### 6.4 Items, pools and independence

- P11-S1 scores **development items only**. It never reads, tokenises or scores a sealed item.
- It does not use the 2,500 development items per part that M0 leaves unscored for M1 to M4. It generates its own draw from M0's frozen generators with its own seeds: evaluation items, calibration items (D_cal) and teaching items, pairwise disjoint after normalisation and disjoint from M0's tuning and development pools. Disjointness from the sealed pools is checked through M0's sealed-stage fingerprint process, which returns counts only. Any overlap is an engineering stop.
- M0's capacity gate is run again for the added demand before generation.
- For public sets (L1, K1, K2) P11-S1 uses M0's public development items and takes its calibration items from M0's public reserve; where M0 registered no reserve for a set, that set has no calibration role.
- Prompts, formats, token limits, decoding, answer extraction and scorers are M0's, unchanged, for every arm. Arm R's prompt adds retrieved text before the same question.
- Teaching text is checked against every evaluation item by normalised exact match and 13-gram overlap; the counts are recorded and any hit removes the teaching item.
- The teaching code is written by a context that did not write M0's evaluation code; which agent and model wrote each is recorded.

## 7. Replicates, cells and seeds

Three replicates (initialisation and batch-order seeds), two orders: six cells per sequential verdict arm. The teaching material and every evaluation item are the same in every cell, so every comparison is paired on identical items. Arms 0, 0-big and R have no seed and are scored once. Descriptive arms run in replicate 1 only and say so.

**Seed blocks asked for (a proposal; the allocation and the checker run are the auditor's, in a new registry revision that cites the earlier files by hash).** Read against `SEED_REGISTRY_R4.md` section 5 item 3 and the registry files up to revision 7 on branch `claude/p10-i-s2-impl`: the unapproved ADR-0030 draft proposes data block 310001–319999 and test range 939001–939999; M0 asks for 400001–409999 and 953001–953999.

| Role | Value |
|---|---|
| Data block: evaluation draw 410001; D_cal 410002; teaching items 410003; fact subset and question forms 410004; accepted-item draw 410005; WikiText windows 410006; bootstrap 410007; power simulation 410008; rehearsal draws 419001–419099 | **410001–419999** |
| Initialisation row: registered cells 341001 + 10·(replicate − 1) + arm index; calibration 341901; rehearsal 341902; test mode 341998, 341999 | **341001–341999** |
| Test seeds | **954001–954999** |

Streams are derived by SHA-256 of a seed with a text label, never by adding to a seed; a test asserts it. The band 4,100,000,000–4,100,999,999 is not used, and no value of these blocks maps into it under the registry's rules (the R3 images of the data block are 410,001,000 to 419,999,999). Other studies being drafted today may ask for the same blocks; the auditor's checker run decides, and no seed is consumed before it.

## 8. Readings, thresholds and statistics

Every number here is a proposal until the human lead confirms it, before the freeze (decision 8).

### 8.1 Scores and bounds

A score is the mean of M0's item scores in {0, 1}. Every comparison is paired on identical items. For a comparison over several cells, an item's value is the mean over the cells of its paired difference. Bounds: one-sided 95 % by bootstrap with 10,000 resamples and a registered seed, **using M0's sampling unit and strata exactly as they stand in M0's freeze record**. That rule is open today: M0's implementation audit recommends lineages as registered strata with items as the unit, and the human lead has not ruled (decision 9). P11-S1 cannot be frozen before he does. Training seeds are treated as fixed: three replicates cannot estimate seed-to-seed spread, so every "ahead" also needs every cell on the right side (below), and the per-cell values are always printed.

### 8.2 Thresholds

| Symbol | Meaning | Proposed |
|---|---|---|
| γ_F, γ_P | Gain floor: the least gain over S₀ that counts as acquired | 0.20, 0.05 |
| μ | The smallest difference between two arms that matters | 0.03 |
| ρ | Retention margin for a taught capability | 0.05 |
| δ_e | Retention margin for an untaught evaluation e: M0's margin for e | the human lead's, fixed in M0 |
| band | M0's floor and ceiling band | 0.10, 0.90 |

### 8.3 Per-arm readings

- **ACQUIRED (arm X, capability c):** on c's gain part, the lower bound of (X right after c's step − arm 0) is above γ_c, pooled over the six cells, and every cell's own difference is above γ_c/2. Otherwise **NOT ACQUIRED**.
- **Retention status of arm X on one retention part:** **HOLDS** if the lower bound of (score after − reference score) is above −ρ (RET-SEQ; reference: the same arm right after the first step) or above −δ_e (RET-BASE; reference: arm 0), and no cell's own difference is below twice that margin. **FAILS** if the upper bound is below the margin. Otherwise **INCONCLUSIVE**. RET-SEQ on a capability the arm did not acquire is **NOT EVALUABLE (NOT ACQUIRED)** and counts as INCONCLUSIVE.
- **Retention status of arm X:** HOLDS if every one of its retention parts HOLDS (two RET-SEQ parts and nine RET-BASE parts); FAILS if any part FAILS; otherwise INCONCLUSIVE. The failing parts are named. Arm D2's reference for RET-BASE is arm 0-big.

### 8.4 Hybrid against an alternative C

**On one gain part** (first match wins):

1. **NEITHER ACQUIRED** if neither H nor C acquired the capability.
2. **AHEAD** if H acquired it, the lower bound of (H − C) is above 0, the estimate is at least μ, and (H − C) is above 0 in every cell.
3. **BEHIND** if the upper bound of (H − C) is below 0 and the estimate is at most −μ.
4. **NOT SEPARATED** if the lower bound is above −0.05 and the upper bound below +0.05.
5. **INCONCLUSIVE** otherwise.

For line D2, C is the taught sibling, and the gain compared is each system's final score on the part, not its gain over its own starting point: a user would deploy whichever scores higher.

**Gain relation G(C)** over the two gain parts F-para and P-in:

| Parts | G(C) |
|---|---|
| At least one AHEAD and at least one BEHIND | MIXED |
| At least one BEHIND, none AHEAD | BEHIND |
| No BEHIND; at least one INCONCLUSIVE or NEITHER ACQUIRED | INCONCLUSIVE |
| No BEHIND, no INCONCLUSIVE, no NEITHER ACQUIRED; at least one AHEAD | AHEAD |
| Both NOT SEPARATED | LEVEL |

**Retention relation Rt(C)**, from the two arms' retention statuses:

| H | C | Rt(C) |
|---|---|---|
| HOLDS | FAILS | AHEAD |
| HOLDS | HOLDS | LEVEL |
| FAILS | HOLDS | BEHIND |
| FAILS | FAILS | BOTH FAIL |
| any other pair | | INCONCLUSIVE |

### 8.5 Power at the planned sizes (arithmetic, [E]; replaced by simulation before the freeze)

With n paired items and a share d of items on which two systems differ, the standard error of the difference is at most √(d/n).

- **Retention, 1,000 items, d = 0.15:** standard error 0.012. At a true difference of zero and a margin of 0.05, one test passes with probability about 0.995. Arm H has eleven retention tests; by Boole's inequality the chance that all pass is at least 0.94. At a margin of 0.03 the same arithmetic gives about 0.80 per test and no guarantee for the conjunction: **a 3-point margin is powered at these sizes only if d is at most about 0.06.**
- **Gain, 1,500 items, d = 0.20:** standard error 0.0115. AHEAD is reached with probability about 0.81 at a true lead of 0.04 and about 0.96 at 0.05. With no true difference, AHEAD is printed on a part with probability about 0.005.
- These figures ignore the spread between training seeds and between lineages; the every-cell conditions and M0's strata rule are there for that.

**Rule.** Before the freeze, the code repeats the calculation by simulation from the paired item outcomes on D_cal (calibration items, never registered items), with M0's simulation code once that code has passed its own known-truth gate. Sizes may be raised, never lowered, inside the generators' capacity and the cost bound. A part that cannot reach conjunction power 0.8 at its margin is **NOT EVALUABLE (UNDERPOWERED)**, decided before any registered score, and the arm's retention status is then INCONCLUSIVE.

### 8.6 Controls and diagnostics (printed; in no label except where stated)

- **Memory off:** arm H with every gate set to zero must equal arm 0 bit for bit (a gate, section 10).
- **Values permuted** within a block: the gain should vanish; printed.
- **Addressing:** the number of distinct rows that receive 95 % of the read weight on each gain part, and the share of positions on untaught text where the no-read entry holds more than half the weight. Fewer than 5 % of a block's rows carrying 95 % of the weight prints **ADDRESS COLLAPSE** beside arm H's line.
- **LOOK-UP SUFFICES (P):** printed if arm R acquires P. The procedure was then answerable by look-up on these items, and line R is the one to read.
- Item-level regressions against arm 0, per part: items lost, items gained.

## 9. Outcome rules (closed)

### 9.1 Events that stop the study before any outcome

NOT EVALUABLE (NO TEACHABLE PROCEDURE); NOT EVALUABLE (TEACHING MATERIAL SHORT); NOT EVALUABLE (ATTACHMENT NOT IDENTITY) if gate G-ATT cannot be passed; NOT RUN (PROJECTED COST ABOVE THE BOUND) if even the reduced design does not fit (section 12). Each is decided before any registered score.

### 9.2 Line H (always printed)

"H: F ACQUIRED or NOT ACQUIRED; P ACQUIRED or NOT ACQUIRED; RETENTION HOLDS, FAILS (parts) or INCONCLUSIVE (parts)", with ADDRESS COLLAPSE and NOT CONVERGED AT U where they apply. If no arm acquires either capability: **NOT EVALUABLE (NOTHING ACQUIRED BY ANY ARM)** and no line below is printed.

### 9.3 Lines A, D1, D2 and R: one label for every pair (G, Rt)

| G(C) ↓ / Rt(C) → | AHEAD | LEVEL | BEHIND | BOTH FAIL | INCONCLUSIVE |
|---|---|---|---|---|---|
| **AHEAD** | HYBRID AHEAD (GAIN AND RETENTION) | HYBRID AHEAD (GAIN) | TRADE-OFF (GAIN AHEAD, RETENTION BEHIND) | NEITHER RETAINS | INCONCLUSIVE (RETENTION) |
| **LEVEL** | HYBRID AHEAD (RETENTION) | NO ADVANTAGE SHOWN (LEVEL) | HYBRID BEHIND (RETENTION) | NEITHER RETAINS | INCONCLUSIVE (RETENTION) |
| **BEHIND** | TRADE-OFF (RETENTION AHEAD, GAIN BEHIND) | HYBRID BEHIND (GAIN) | HYBRID BEHIND (GAIN AND RETENTION) | HYBRID BEHIND (GAIN); NEITHER RETAINS | HYBRID BEHIND (GAIN) |
| **MIXED** | TRADE-OFF (GAIN MIXED) | TRADE-OFF (GAIN MIXED) | HYBRID BEHIND (RETENTION); GAIN MIXED | NEITHER RETAINS | INCONCLUSIVE (RETENTION); GAIN MIXED |
| **INCONCLUSIVE** | INCONCLUSIVE (GAIN) | INCONCLUSIVE (GAIN) | HYBRID BEHIND (RETENTION) | NEITHER RETAINS | INCONCLUSIVE |

Every label names the parts behind it. A HYBRID AHEAD label is possible only when arm H's own retention HOLDS, by the definition of Rt. A TRADE-OFF is not an advantage: a lead on one reading does not pay for a deficit on the other. If arm D2 was not trained (section 12), line D2 reads **NOT TESTED (COST)** and the untouched sibling's scores are printed beside arm H's.

### 9.4 Study summary (first match wins)

1. NOT EVALUABLE (reason), from 9.1 or 9.2.
2. **HYBRID BEHIND AN ALTERNATIVE (named lines)** if any line carries HYBRID BEHIND.
3. **TRADE-OFF (named lines)** if any line is a TRADE-OFF.
4. **INCONCLUSIVE (named lines)** if any line is INCONCLUSIVE.
5. **NO ADVANTAGE SHOWN** if no line carries HYBRID AHEAD.
6. **HYBRID AHEAD OF SOME ALTERNATIVES (named); NOT OF THE REST (named, with their labels)**.
7. **HYBRID AHEAD OF EVERY REGISTERED ALTERNATIVE**, only when lines A, D1, D2 and R all carry HYBRID AHEAD. With line D2 NOT TESTED (COST) this label is not available.

### 9.5 Suffixes

Each of lines A to R carries one generalisation suffix from P-out, read with the rules of 8.4: (HELD-OUT FAMILIES: AHEAD, NOT SEPARATED, BEHIND, INCONCLUSIVE or NEITHER ACQUIRED). Every line carries "(3 replicates, U = …)", NOT CONVERGED AT U where section 6.3 says so, and the fixed line of section 1. The analysis refuses to write a line without them.

## 10. Engineering requirements (the P10-I lessons, as requirements)

The pattern is ADR-0025 section 11 and ADR-0033 section 13: one entry point and fixed launch scripts for rehearsals and the registered run; frozen inputs by SHA-256 from an import walk; raw outputs stored before scoring; analysis as pure functions over records, tested on a synthetic registry with a known answer for every cell of the table in 9.3 and every rule of 9.1, 9.2 and 9.4; every failed or refused attempt kept; checks run locally. The lessons of P10-I-S2 Part T (changelog rows 18 and 33 to 36) add:

1. **A cap stated in charged time is enforced on charged time.** One function returns a stage's charged seconds (the stage supervisor's wall clock, pauses excluded, as ADR-0031 section 17). Every cap comparison calls it. A test fails if any cap is compared with another clock.
2. **The budget bound is stated twice and both are enforced:** B_wall, wall-clock hours from the first registered launch to the end of the report stage, pauses included; and B_charged, the sum of charged hours over registered stages. Proposed: 144 hours (6 days) and 120 hours. Work before the freeze has its own cap, proposed 60 charged hours. The plan refuses to be written if stage caps plus the extension reserve exceed either bound.
3. **Caps by code:** stage cap = charged so far + 2 × projected remaining, from the measuring rehearsal's cost record, written into the candidate plan.
4. **A registered way to extend a resource cap without a new freeze.** A stage that pauses at its cap may be extended by an extension record written to the run directory, which is outside the frozen set. The code accepts it only if: (a) its inputs are fields of the cost ledger (seconds, items done, items left) and nothing else, enforced by the record's schema; (b) the new cap is at most charged so far + 2 × projected remaining; (c) the total over all stages stays within B_wall and B_charged, which no extension can raise; (d) no public score exists yet, that is, the analysis stage has not started and item scores are still in the sealed archive; (e) at most two extensions per stage; (f) it names who authorised it and the record of that authorisation. An extension is never justified by, or computed from, an outcome value, and the freeze reserves the room: 15 % of B_charged is held back for extensions when the caps are written.
5. **Scope on a cost projection, by a rule fixed here.** Tier 1 is the full design. If the measuring rehearsal projects Tier 1 above either bound, the code selects Tier 2: arm D2 is not trained (line D2 reads NOT TESTED (COST); the untouched sibling is still scored) and the descriptive arms are dropped. If Tier 2 does not fit, nothing runs and the question returns to the human lead. The tier is chosen once, before calibration reads any score, from the cost record alone. Replicates, orders, item counts and thresholds are never reduced.
6. **Guards match this text exactly.** Section 10.1 lists every refusal the registered mode may make, in words. Each guard's code cites its row; a test compares the list of guards in the code with the list here and fails on any guard that is missing, extra or worded more strictly than its row. (Part T's launch was refused by a guard stricter than its ADR's sentence.)
7. **Rehearsals exercise every registered-mode guard.** No guard runs in registered mode only. The counting rehearsal runs each guard against the real tree as it will stand at launch, merged files of other studies included, and records the list of guards executed; the freeze refuses unless that list equals the registered mode's list. A forced pause and resume, a forced identity pause and a forced cap pause with an extension record are each rehearsed.
8. **Memory plan for at most three workers.** The registered plan states a measured peak per worker type and the code admits a worker only if the sum stays under 30 GiB and free memory is at least the worker's need plus 4 GiB, else it waits with a deadline. Expected, unmeasured [E]: light workers (H, A, scoring of S₀) about 6 to 8 GiB; heavy workers (D1, D2) about 12 to 16 GiB; at most one heavy and one light together, or three light. The teacher runs alone, one model in memory. The measuring rehearsal times one, two and three workers; the plan takes the fastest that fits. Workers on one GPU may not speed each other up; that is measured, not assumed.
9. **Resumable stages.** Each completed training cell, generation block and scoring block is recorded atomically. A training cell checkpoints every 250 updates with optimiser and generator state; a resumed cell is marked. Identity differences pause and resume; code and environment errors are engineering stops.
10. **No write in the study worktree during a registered run.** The run has its own worktree; status goes to the chat or another branch; nothing is committed, merged or written there between Decision 2 and the end of the report stage. Workers re-check a clean tree. Scratch goes to the git-ignored `experiments/_scratch/` in new directories; nothing is written to the system temporary directory; no wait without a deadline.
11. **The quiet-machine question.** No registered label reads time, so no stage needs a quiet machine. Load is recorded at each stage start.

### 10.1 Registered-mode guards (the complete list)

| Id | Refuses when |
|---|---|
| G-ID | A frozen input's SHA-256 differs from the freeze record (pause, resumable) |
| G-PLAN | The plan file's hash differs from the one the counting rehearsal recorded |
| G-TREE | The study worktree has an uncommitted change to a tracked file |
| G-FOREIGN | Another study's freeze record names this worktree's path or this study's run directory. The presence of other studies' freeze records in the tree is not a refusal |
| G-CAP | A stage's charged seconds reach its cap (pause; extension by requirement 4) |
| G-BOUND | A launch or extension would take the total above B_wall or B_charged |
| G-MEM | Admitting a worker would exceed the memory plan (wait with a deadline, then pause) |
| G-SEAL | Any path under M0's sealed directory is opened, other than by the fingerprint process |
| G-ATT | With every gate at zero, arm H's logits differ from arm 0's on the gate's fixed prompts; or arm A's and D2's with a new adapter differ from their base |
| G-OVERLAP | A teaching item matches an evaluation item (section 6.4) |
| G-SEED | A seed outside the allocated blocks is used, or one is derived by addition |
| G-LINE | The analysis is asked to write a label without the fixed line and suffixes |

## 11. Dependencies

### 11.1 What must exist from M0 before P11-S1 can be frozen

| M0 output | Used for |
|---|---|
| The human lead's model list (choice 1) and the pinned revisions and file hashes of S₀, the sibling and the Qwen teacher (D0b) | Sections 3 and 4 |
| The route by which models are run (choice 8), its code and, under option 3, its equivalence records | Every model load; the training path |
| The load gate's results: precision, batch sizes, repeat identity (G-load) | Scoring on M0's stack; the memory plan |
| The frozen generators and their G-gen record for R1, R2, M1, C1 and K0; the family partition into parts A and B | Teaching and evaluation items; held-out families |
| The one-system record: templates, chosen formats, level ranges, token limits, answer grammars, scorers and their hand-label test (R1) | Every score |
| The public development items and reserve for L1, K1, K2 | RET-BASE |
| M0's development scores of S₀, the sibling and the teacher per part, with TEACHER AHEAD and the floor and ceiling flags | The choice of P; the band |
| δ_e per evaluation (choice 3) | RET-BASE margins |
| The sampling unit and strata rule, and a power simulation that has passed its known-truth gate | Sections 8.1 and 8.5 |
| The sealed pools' fingerprint process | The disjointness check |
| The download ledger total and M0's seed allocation | Sections 3 and 7 |

**State today.** M0's locked-environment stage is implemented and audited, and stands at an engineering stop (`docs/reviews/adr-0033-m0-2026-11-20/STATUS_AFTER_I0A.md`): the power simulation fails its known-truth gate, and 5 to 7 distinct lineages per part exist where the design needs hundreds. Both bear on P11-S1 directly. Nothing of M0 beyond that stage exists: no package, no model, no score.

### 11.2 What can be implemented now, in the locked environment, without M0

On a small random-weight model of the Qwen block shape (for example 2 blocks of width 64), with synthetic items: the expansion blocks and the read; LoRA; the sequence policies of every arm; the training loop with the stay-as-you-were term; checkpoints and resume; arm R's two similarity rules; the readings, relations, table and summary of sections 8 and 9 with their synthetic known-answer registry; caps, the extension record, the tier rule, the guards and their parity test; the plan, freeze and rehearsal code; the seed derivation. Not possible before M0: anything that loads a real checkpoint or tokenizer, the items, the prompts, the scorers, the choice of P, the margins and every measured number.

## 12. Stages

| Stage | Content | Needs |
|---|---|---|
| S1-a | Implementation of section 11.2 in the locked environment; `ruff`, `mypy`, `pytest` locally | Decision 1 |
| S1-a audit | `arbor-auditor`, a separate context, from code and records only | S1-a |
| S1-b0 | Real loaders attached; gate G-ATT on the real student; teaching and evaluation items generated; the overlap and disjointness checks | Every row of 11.1 |
| S1-b1 | Teaching material: the teacher's worked answers, filtered by rule; frozen by hash | S1-b0 |
| S1-b2 | Measuring rehearsal: seconds per update of every arm, seconds per item of every scoring kind, peak memory per worker type, one to three workers; caps, U and the tier written by code | S1-b1 |
| S1-b3 | Calibration on D_cal: rate and structural option per arm; arm R's similarity rule; the convergence flag; the power simulation | S1-b2 |
| S1-b4 | Counting rehearsal against the candidate plan: every registered stage, every guard, the forced pauses | S1-b3 |
| F | Freeze. Refuses unless the plan's hash is the one S1-b4 recorded, the guard lists match, the registry revision exists and every number of the config is confirmed by the human lead | S1-b4; the implementation audit |
| — | **Decision 2 (the human lead)** | F |
| Run | gates → train → generate → score (sealed archive) → analysis, once → report | Decision 2 |
| V | `arbor-auditor` recomputes every label from raw records with code that imports nothing from the study; the outcome record is written only after that | Run |

## 13. Cost — an ESTIMATE, not measured

No training or generation rate has been measured on this stack. Basis: ADR-0033 section 11's guess of 140 to 550 output tokens per second in aggregate for the student and 30 to 100 for a 9B model, and the drafter's guess of 0.3 to 1.0 seconds per update for the frozen student at batch 16 [E]. Arm D1 is taken as 1.5 times and arm D2 as 3 times the student's cost.

| Work | Tier 1 | Tier 2 |
|---|---|---|
| Training at U = 2,000 (verdict arms, three replicates; descriptive arms once) | 14–48 h | 7–23 h |
| Generation and scoring (about 450,000 / 243,000 worked-item equivalents) | 31–125 h | 17–68 h |
| Gates, analysis, report | 1–3 h | 1–3 h |
| **Registered run** | **46–176 h** | **25–94 h** |
| Before the freeze: teaching material 7–22 h; measuring rehearsal 3–8 h; calibration 3–10 h; counting rehearsal 8–20 h | 21–60 h | the same |

Against 144 wall-clock hours, Tier 1 fits only toward the fast end of the range; Tier 2 fits across it. The measuring rehearsal replaces every figure. Wrong by a factor of three either way would not surprise the drafter. None of these figures is an efficiency statement.

## 14. Files

New files only. `uv.lock` and `pyproject.toml` do not change by this specification.

- `studies/p11s1/`: `memory.py`, `lora.py`, `dense.py`, `retrieval.py`, `teach.py`, `train.py`, `generate.py`, `score.py`, `quantities.py`, `labels.py`, `analysis.py`, `report.py`, `plan.py`, `caps.py`, `guards.py`, `stages.py`, `rehearsal.py`, `freeze.py`, `seeds.py`, `launch/`, `freeze/`, `README.md`.
- `configs/p11s1_hybrid.toml`: every threshold, size, grid, cap, bound and seed of this document. A test asserts that every number in this ADR equals the config's value.
- `tests/test_p11s1_*.py`.
- Results: `results/p11s1-freeze-<date>/`, `results/p11s1-run-<date>/`. Run directories under the git-ignored `experiments/`.

## 15. Honest limits, and what would count against the hybrid

**What would falsify the hybrid's advantage here.** Any of: arm H does not acquire a capability that arm A or D1 acquires (the look-up F included: a memory that cannot learn facts from text has failed on its home ground); HYBRID BEHIND on any line; arm H's retention FAILS on any untaught evaluation, which means the memory disturbs the backbone it is meant to leave alone; line R at HYBRID BEHIND or NO ADVANTAGE SHOWN, which means plain look-up does as well and the trained memory adds nothing on these tasks; line D2 at HYBRID BEHIND, which means the extra bytes are better spent on a larger dense model; ADDRESS COLLAPSE. A TRADE-OFF is also not the advantage asked about.

**What the drafter expects, stated before any observation.** Addressing learned from natural text is the weakest point. On the procedure, the larger model may be ahead before any teaching. Plain look-up is expected to be strong on facts and weak on the procedure. Full fine-tuning is expected to fail retention. None of this is a measurement.

**Limits.**

- Two capabilities, one backbone, one memory size, one teacher, three replicates. A label says nothing beyond them.
- Three replicates do not estimate the spread between training seeds; bounds are conditional on these seeds.
- The verdict equalisation is exposure. Under matched compute or matched time the order may differ; that reading is printed and carries no label.
- Every trained arm receives the stay-as-you-were term. The study does not show retention without it.
- Append-and-freeze protects old rows by construction; what is tested is whether new rows displace them, at one step of growth. Many steps are untested.
- Private generated evaluations are narrower than human-written ones. If M0 treats lineages as strata, every label means "on these registered task families".
- Facts are invented, so F-para tests recall under a changed question, not understanding. P-out is the only reading of generalisation to new task families, and it is a suffix.
- The read scans every key. Nothing here bears on reading a large memory cheaply.
- Evaluation and teaching code are written by agents of one provider; they are not independent authors in the strong sense.
- Whether torch 2.8.0 trains these models on this machine in the planned precision is not known.

## 16. Decisions for the human lead

1. **Standing.** (a) P11-S1 stands beside the M ladder as its own study, with its own labels and the fixed line of section 1 (**recommended**); (b) it is declared to be rungs M1a to M3 at the level of conventional adaptation. Under (a) the ladder is untouched and nothing of ADR-0032 is amended.
2. **The budget rule.** "Up to 6 days for any test" is read as 144 wall-clock hours of the registered run on this one Mac, with 120 charged hours inside it, and 60 charged hours for the work before the freeze counted separately (**recommended reading, unconfirmed**). If the 6 days cover everything, Tier 2 is the expected design.
3. **Models and their fetch.** The set is M0's choice 1. For P11-S1 alone the drafter would take set B: the smallest student, no thinking switch, a 135M precedent for the same architecture family in plain torch; the facts that separate A from B are still unverified. Whether S₀, the sibling and the Qwen teacher may be fetched ahead of the rest of M0's set.
4. **How the models are run** (M0's choice 8). **Recommended for P11-S1: option 3**, the plain-torch re-implementation on the locked environment, because this study trains through the model. No lockfile amendment is asked for.
5. **What is taught.** F from the K0 generator and P chosen by rule from M0, with the Qwen teacher's rule-checked worked answers as material (**recommended**); or P taught from rule-made worked solutions with no teacher (cheaper by 7 to 22 hours, and then not teacher transfer).
6. **The dense alternative.** Both D1 (full fine-tuning of the same backbone) and D2 (the sibling with an adapter) as verdict lines, with D2's training dropped first on a cost projection (**recommended**); or D1 alone.
7. **The adapter with replay.** Descriptive in this study (**recommended**), because replay gives the adapter stored data the hybrid does not get; or a fifth verdict line.
8. **Every number:** γ_F 0.20, γ_P 0.05, μ 0.03, ρ 0.05, the 0.05 band of NOT SEPARATED; N 4,096, key width 64, top-8, temperature 0.2; 2,048 facts, 4,000 teaching items; 1,500 and 1,000 scored items; three replicates; the ladder of U; the background quarter; B_wall 144, B_charged 120, 60 before the freeze. Recommended as proposed; all his before the freeze.
9. **The sampling unit** (M0's open stop). P11-S1 inherits M0's rule. **Recommended:** the auditor's option, lineages as registered strata, with every label worded "on these registered task families".
10. **The oracle-address diagnostic for facts.** Include, one replicate, labelled, in no verdict (**recommended**); or leave out.
11. **Seed blocks** 410001–419999, 341001–341999 and 954001–954999, subject to the auditor's registry revision.
12. **Decision 1** (stage S1-a and its audit, locked environment, toy model only) and later **Decision 2** (the registered run). Neither is given.

## 17. Approval record

No approval exists. No review has been performed. `Astra review: NOT_PERFORMED`. Claude review is not Astra review.
