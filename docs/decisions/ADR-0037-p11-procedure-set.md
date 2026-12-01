# ADR-0037: P11 — a purpose-built private procedure set (proposed name PS1)

**Status: DRAFT 2 — NOT APPROVED.** Drafted 2026-11-30 and revised 2026-12-01 by the scientific lead (Claude Fable 5.2) as drafter for the coordinating lead. Draft 1 (`fa7758f9`) had one independent review (`docs/reviews/adr-0037-p11-procedure-set-2026-11-30/review1/REVIEW.md`: 0 blocking, 9 required, 9 notes); draft 2 applies it (section 13) and has not been reviewed. No description and no lineage is written, no item generated, nothing implemented, run on a model, downloaded or trained. Nothing of this text may start before the human lead approves it, and the first thing he could approve is the supply test of section 0 alone.

`SPEC: PENDING ASTRA REVIEW` · `Astra review: NOT_PERFORMED`

Why this exists: the human lead, 2026-11-30, "Procedure set first" (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_20.md` on `claude/m0-impl`), after ADR-0034 draft 12 (not approved) showed that M0's registered cluster counts support no favourable reading on a procedure. His direction of the same day (`HUMAN_LEAD_WORDS_17.md`): the 0.03 margin and every scientific threshold unchanged; exploratory kept apart from confirmatory; his priority is "demonstrating modular capability acquisition and retention"; "I would rather accept an inconclusive result than turn an underpowered experiment into a misleading success claim." A six-day wall-time cap per test stands.

---

## First page: what a hand-written procedure set can and cannot support

**Standing of every figure.** Arithmetic or simulation on synthetic data. The drafter's own figures come from standard-library code under `docs/reviews/adr-0037-p11-procedure-set-2026-11-30/scripts/` (the `d2_*` files are new in this draft); figures marked "the reviewer's" are review 1's and were not recomputed by the drafter. **Nothing is measured.** The spread between clusters (τ), the seed spread, the yield and every run rate are unknown. Counts are clusters per part (the teaching part or the held-out part), five training seeds, seed spread 0.015, as ADR-0034 draft 12 plans. The share of items on which two systems differ (d) is taken as 0.30 for a gain, 0.20 for a lead and 0.10 for retention.

**"Attainable on paper" always carries three conditions, none of which is established:**

1. **Independence.** The clusters' effects are independent. This is untested and in part untestable (section 2.3); an auditor's judgement that two descriptions are unrelated is not independence.
2. **Supply and yield.** Forty mutually unrelated, shortcut-free procedures can be written within the ceiling. This is unverified, and the reviewer judges it more likely than not that 40 is not reached within 240 written (point 4 below).
3. **The run.** P11 can score the stated items per cluster within the six-day cap. At ADR-0034's assumed rates this holds at 50 items per cluster and fails at 100 and 300 (the line under the table).

| Reading P11 wants | Clusters needed per part at **50 items per cluster** (τ = 0.03 / 0.05 / 0.10) | At 100 items per cluster | Power at 20 clusters, 50 items | Verdict |
|---|---|---|---|---|
| (a) Acquisition of a taught procedure, true gain 0.15 or more | 7 / 9 / 16; **20** kept as the count at which the error rate holds when one cluster carries the effect | 5 / 6 / 13 | 1.00 / 0.99 / 0.90 | **Attainable on paper at 20 per part, only if** (1) independence, untested; (2) supply and yield, unverified; (3) the run at 50 items fits the cap at the assumed rates |
| (a) Acquisition, true gain 0.10 | 30 / 37 / 68 | 17 / 24 / 55 | 0.65 / 0.58 / 0.36 | **Not attainable at 20 per part.** Underpowered at every τ |
| (c) Hybrid ahead of an alternative, true lead 0.10 or more | 5 / 7 / 14; **20** for the same reason | 4 / 5 / 12 | 1.00 / 1.00 / 0.93 | **Attainable on paper at 20 per part, only if** (1) independence, untested; (2) supply and yield, unverified; (3) the run at 50 items fits the cap |
| (c) Hybrid ahead, true lead 0.05 | 22 / 28 / 61 | 13 / 20 / 51 | 0.78 / 0.68 / 0.40 | **Not attainable at 20 per part** (just short at τ = 0.03) |
| (c) Hybrid ahead, true lead 0.03 | none: the rule needs an observed lead of at least 0.03, so the power never passes 0.49 | none | 0.36 / 0.30 / 0.17 | **Not attainable at any size** |
| (d) Generalisation to held-out clusters | the counts of (a) and (c), in a held-out part of its own that the run must also score | not scorable within the cap | as (a) and (c), **if** held-out effects are as large as taught ones, which is unlikely | **Attainable on paper for the same large effects only, under the same three conditions**, and only for procedures like those of the set |
| (b) Retention inside the 0.03 margin, one test with power 0.8, no true change | **63 / 99 / 268** taught clusters | 43 / 75 / 236 (at 300 items, which no run can score: the reviewer's 28 / 62 / 223) | 0.53 / 0.39 / 0.19 | **Not attainable**: the counts are beyond any supply in sight, and one-test power is not what the approved rule asks |
| (b) Retention inside 0.03 at the power ADR-0034 draft 12 derives for one test of a five-test conjunction (0.956; its translation of the approved rule, see below) | **none, at any number of clusters or items** | none | — | **Not attainable by any design within the six-day cap** (point 2) |
| (b) Retention read at a margin of 0.05, **shown as information only** (point 3): at the translated 0.956 | 25 / 40 / 101 taught clusters | 17 / 30 / 91 (at 300 items: 12 / 25 / 90) | 0.92 / 0.81 / 0.45 | At 20 taught clusters, underpowered at every τ. Which margin applies is the human lead's decision; the draft assumes 0.03 |
| (b) Detecting a retention failure at the 0.03 margin, true drop 0.10 or more | 6 / 10 / 25 | 5 / 8 / 22 | 1.00 / 0.98 / 0.73 | **Attainable on paper for τ up to 0.05, under the same three conditions.** An unfavourable reading |

**The run that would score this** (`d2_run_cost.py`; the drafter's arithmetic from ADR-0034 draft 12 section 13.1, Tier 4, at its central rates, every one of which is assumed and none measured; it first reproduces that section's 52.0, 47.4, 53.9 and draft 10's 56.5 hours). With 20 + 20 clusters and five seeds, against an admissible 59.4 hours (a six-day bound):

| Items per cluster | Projection, held-out part costed as ADR-0034 draft 10 costed its own | The reviewer's figure | Bound needed | Fits six days |
|---|---|---|---|---|
| 300 (draft 1's assumption) | 173.7 h | 159.1 h | 16.6 days | **No** |
| 100 | 77.3 h | 72.5 h | 7.7 days | **No** |
| 50 | 53.2 h | 50.8 h | 5.4 days | Yes, with 6 hours of room; no longer if every rate is 12 % slower than assumed |

The most that fits is 62 items per cluster (58 with ADR-0034's composition block). 100 items per cluster fits only with no held-out part scored and training halved (55.0 h), which gives up reading (d). **The 50-item column is therefore the one that can be run.** ADR-0034's stated range for its rates is half to two and a half times the central value.

**The 0.956.** The approved rule (ADR-0032 section 5) asks that the probability that every test of a conjunction passes be at least 0.8, found by simulation and without assuming independence. **0.956 per test is ADR-0034 draft 12's translation of that (0.8 to the power one fifth, which assumes five independent tests); it is not the approved rule's wording.** Computing the conjunction jointly needs the correlation of seed effects between parts, which is unknown before the run.

**Plainly.**

1. **What is attainable, and only on paper.** A set of 20 teaching and 20 held-out registered groups, scored at 50 items per cluster, could carry three confirmatory readings for large effects only: a gain of 0.15 or more, a lead of 0.10 or more, and the same two on held-out groups (power 0.90 or more at any τ up to 0.10). It could also detect a retention failure of 0.10 or more when τ is 0.05 or less. Each holds only under the three conditions above. Gains of 0.10 and leads of 0.05 are underpowered at 20 per part and would be labelled so before any score.
2. **A confirmatory retention reading at the 0.03 margin on procedures is not attainable by any design within the six-day cap.**
   - *The cause* is one condition of ADR-0034's draft rule, not the item set: HOLDS needs each of the five seed-cells to lie above −0.03. With unlimited clusters and items, and a system that changes nothing, all five do so with probability Φ(0.03 / 0.015)⁵ = Φ(2)⁵ = **0.891**, against the 0.956 the translation needs (0.664 if the seed spread of a difference is 0.0212).
   - ***More seeds lower this ceiling under that rule; they do not raise it***: 0.851 at 7 seeds, 0.794 at 10, 0.708 at 15, 0.631 at 20 (section 2.2). Draft 1's "the limit is the seeds" could be read the other way and is withdrawn.
   - *What it would take outside the cap* (the reviewer's figures; each is a change to ADR-0034's draft rule and his decision; section 10 C): each cell made the mean of two seeds (ten training runs per arm) and 38 / 88 / 316 taught clusters at 300 items per cluster, or the every-cell condition dropped with ten seeds and 29 / 62 / 214 taught clusters. The reviewer projects 83 to 95 hours or more for ten seeds on ADR-0034's own 1,500-item part, a bound of 8 to 9 days; on this set the drafter's arithmetic gives 181 hours (91 taught clusters at 50 items) to 382 hours (39 at 300), bounds of 17 to 36 days. The reviewer found no design that fits six days, and neither did the drafter.
   - **What a procedure set can give on retention within the cap is the interval, and a detected failure when the drop is 0.10 or more.**
3. **Retention at a margin of 0.05, as information.** ADR-0034 draft 12 (not approved) proposes 0.05 for a capability that was taught and 0.03 for untaught evaluations. At 0.05 the every-cell ceiling is 0.998 and the translated 0.956 needs 25 / 40 / 101 taught clusters at 50 items (12 / 25 / 90 at 300). At 20 taught clusters it is still underpowered. **The human lead has fixed 0.03 for M0's evaluations and has said that thresholds stay unchanged. Whether a procedure of this set is read at 0.03 or at 0.05 is his decision; this draft assumes 0.03 and recommends no wider margin.**
4. **Supply is the likely binding limit.** This set counts unrelated **groups**. In that unit M0's observed yield is **0.079 per procedure written** (13 groups from 165 procedures), reached with up to six repair rounds; no M0 evaluation exceeded 0.20; first versions that registered without a revision, outside R2, were about 3 % (4 of 121). Draft 1's range of 0.20 to 0.40 mixed clusters with groups and is withdrawn. At 0.08, 40 groups need about 500 procedures. Under the stop rule of section 7.5 with its ceiling of 240 written, the chance of reaching 40 is **0.00 at a yield of 0.08, 0.13 at 0.15, 0.66 at 0.20 and 1.00 at 0.40** (draft 1 printed 0.92 at 0.20, which ignored its own first-batch stop). **The reviewer judges it more likely than not that 40 is not reached within 240 written; the drafter has no evidence against that judgement.**
5. **"Unrelated" is a label, not independence.** No number of clusters protects against something common to the whole set (one authoring style, one answer format). At 40 clusters a shared component of 5 % of the cluster variance takes the error rate of the five-seed bound to 0.08 to 0.10 (the reviewer's figures) and of a one-seed bound to 0.17. Every reading is therefore about procedures like these, never about procedures in general.
6. **The recommended first step is the supply test of section 0 alone.** Authors write 96 one-paragraph descriptions and nothing else; two auditors, blind to each other, screen every pair. It costs an assumed 80 agent-hours, no machine time, no model and no download, and its decision rule is fixed in advance. It can show that the set is not supplied; it cannot show that the set would work.

**Recommendation in one line:** approve nothing of the set now; if anything, approve the supply test of section 0 by itself, treat retention at 0.03 on procedures as not confirmable within the cap, and decide on stage 0 and a first batch only after the supply test's result.

---

# Section 0 — Stage −1: the description-only supply test (new in draft 2)

This is the first thing the human lead could approve, and he could approve it without approving anything else in this text. It is specified completely here. **Approving it does not approve the set, stage 0, a batch, a lineage or any code of the pipeline.**

**0.1 Question.** Can independent authors, working under the design discipline of section 6, supply enough one-paragraph procedure descriptions that two independent auditors judge unrelated to each other and to everything in M0's map of record?

**0.2 What is fixed and hashed (SHA-256) before any description is written.**
- This section's text and its numbers.
- The unrelatedness criterion (0.5) and the description format (0.3), as one file.
- The author brief and the auditor brief.
- One-line statements of the 92 clusters in the 30 groups of M0's map of record (`1ba6ddd5…809c`), prepared by an `arbor-clerk` context from the map and the lineage headers. It reads no item pool and no sealed value, and renders no item.
- The counting script (standard library), with test vectors, written by an `arbor-implementer` context that writes no description and checked by an `arbor-auditor` context that takes no other part.

**0.3 Authors.** Four `arbor-implementer` contexts (Claude Sonnet 5.5), 24 descriptions each, **96 in all**. Each description is one paragraph in the format of discipline rule 11: the algorithm, the data structure it maintains, the dependency of its steps, its inputs and its read-out, written so that the procedure could be built under rules 1 to 14, with its free structural parameters named. **No generator, no solver, no battery, no example item and no code is written.** Authors are blind to each other, receive no statement of any M0 procedure and no model result, and write each description once. The model that actually ran each context is recorded from session metadata.

**0.4 Order and hash of the descriptions.** When the 96 exist and before any auditor sees them, each is hashed, the author's identity is removed, and the list is put in the order of those hashes. The list and its hash are recorded. No description is edited afterwards.

**0.5 Auditors and the criterion.** Two auditors in separate contexts, blind to each other and to the authors' identities: auditor A, an `arbor-auditor` context (Claude Opus 5.5); auditor B, a context of a different model (Claude Fable 5.2) that wrote this text's descriptions in no part and does not coordinate the test. Neither wrote a description. Each reads all 96 descriptions and the 92 statements, and judges every pair: the 4,560 pairs of descriptions and the 8,832 pairs of a description with an M0 cluster.
- *Criterion.* A pair is RELATED if the two are the same procedure, or borderline in M0's recorded sense (a shared skeleton or sub-step with a different maintained state, an added step, or a different set of operations on the same structure). **Doubt is RELATED.** Otherwise UNRELATED.
- Each auditor also marks any description that, as written, could not be built under a discipline rule, naming the rule.
- *Each auditor's record:* every RELATED pair with its kind (same, borderline, doubt) and one line of reason; every mark; and a signed statement that every other pair was read and judged UNRELATED. **Each record is hashed before the other is opened by anyone and before the count runs.** No auditor revises a judgement after seeing the other's.

**0.6 The count (by the hashed script; nothing is chosen after the records are opened).** A description is removed if either auditor marked it or judged it RELATED to any M0 cluster. The rest are walked once in the fixed order of 0.4: a description is kept if neither auditor judged it RELATED to a description already kept. **S is the number kept.** This is the sequential screen of rule 11 with both auditors required to accept; it is not the largest unrelated subset, which would be a more favourable count.

**0.7 Outputs.**
- **S**, the number of mutually unrelated descriptions that survive both auditors; the same count under each auditor alone; S after the first 24, 48, 72 and 96 descriptions in order (whether supply is flattening); S per author context; RELATED pairs within and across author contexts; the number removed for an M0 cluster, and for a discipline mark.
- **The agreement rate:** the two-by-two table and Cohen's κ for the 4,560 pairs of descriptions and, separately, for the 8,832 pairs with M0 clusters; the share of RELATED pairs listed by both among those listed by either.
- Every description, record, table and hash, kept whatever the outcome.

**0.8 The decision rule, fixed in advance (his numbers; the drafter's proposals and reasons).**

| Result | Outcome | What it means for the set |
|---|---|---|
| κ for the pairs of descriptions below 0.60, or no RELATED pair of descriptions listed by one of the auditors | **SCREEN NOT RELIABLE** | S is printed and is not read as supply. The set is not put forward on this test. The screen itself is in question, and so is rule 11 |
| S below 40 | **SUPPLY NOT SHOWN** | **Do not build the set at a target of 40.** Forty groups could not be registered from these descriptions even if every one passed every later gate |
| S from 40 to 48 | **SUPPLY WITHOUT MARGIN** | The drafter's recommendation would be not to build; the decision returns to him with the figures |
| S of 49 or more | **SUPPLY NOT RULED OUT** | Stage 0 and one batch may be put to him for approval, as a separate decision. Nothing follows automatically |

- **Why 40:** the target. **Why 49:** 40 ÷ (67 / 82). The best single-pass gate result on M0's record is the fresh shortcut run, 67 of 82 kept, on lineages already hardened by four audit rounds and under rules looser than this set's; it is an upper bound on what accepted descriptions could later pass. If only half passed, 80 survivors would be needed; at 0.65, 62. He may set N higher. **Why 0.60:** a conventional lower edge for substantial agreement; below it the two screens are not measuring one thing.
- **No band is a result about any model, and none is a favourable finding.** The top band says only that this test did not rule the target out.
- The rule is read once. There is no second round of descriptions, no rewording of a rejected description and no third auditor to break a tie.

**0.9 Cost.** **Assumed, not measured** (M0 recorded no agent time): authors about 29 agent-hours (0.3 per description), the two auditors about 38 (0.2 per description each), the statements of M0's clusters 4, the counting script and its check 6, the record 5: **about 80 agent-hours (50 to 120), one to two working days.** It needs no machine time beyond the counting script (seconds), no model run on this machine, no download and no training. No seed is used: the order comes from hashes.

**0.10 Standing and limits.**
- **A description is not a lineage, and writing the 96 does not start the set.** None acquires a place in PS1, and none carries its screen result into PS1. If he later approves the set, whether surviving descriptions may be submitted to rule 11's screen like any other is his decision then; a description judged RELATED by either auditor stays excluded.
- The test **overstates** supply against registered groups: no gate has run, and the map later judges code and rendered items, which show relations a paragraph hides.
- It may **understate** what coordinated authors could supply: blind authors collide, and authors given no M0 statement collide with M0. The per-author and cross-author counts show how much of the loss is collision. This choice is the less favourable one and is his to change (section 10 A).
- Two auditors agreeing is not independence of the clusters' effects, and two models may share blind spots. The test says nothing about τ, about any model, or about whether any reading would come out favourably.

---

# Part I — Sizing

## 1. The readings, and the test behind each

All tests are one-sided at alpha 0.05 on the mean paired difference over identical items, under the inference registered with ADR-0033 addendum 1 (sections 9 and 13 item 19): the cluster is the unit, clusters are random effects, a part is one stratum, the standard error is CR1 (sample standard deviation of cluster means over √G), the quantile is t on G − 1 degrees of freedom. ADR-0034 draft 12 (not approved) adds five training seeds: SE = √(s_c²/5 + SE_items²), t on the smaller of 4 and G − 1, and every one of the five cells on the side of the reading. Both rules are sized below; they are called the one-cell rule and the five-seed rule.

| | Reading | Test, as ADR-0034 draft 12 has it | Part |
|---|---|---|---|
| (a) | Acquisition: gain of a taught system over the untouched student on the taught procedures | Lower bound of the gain above γ_P = 0.05, and above 0.025 in every cell | Teaching part, held-out items of taught clusters |
| (b) | Retention of an earlier-taught capability after a later one is taught | HOLDS: lower bound of (after − before) above the negative margin and every cell above it. FAILS: upper bound below −0.03 and every cell below 0. **Power: the approved rule (ADR-0032 section 5) asks 0.8 for the whole conjunction, by simulation, without assuming independence. ADR-0034 draft 12 translates this into 0.956 per test for five tests assumed independent; that figure is ADR-0034's, not the approved rule's.** Margin: ADR-0034 draft 12 proposes 0.05 for a taught capability and 0.03 for untaught evaluations; the human lead has fixed 0.03 for M0's evaluations; both are sized, and 0.03 is assumed | The clusters taught in the earlier step |
| (c) | Hybrid against each alternative (larger dense network; adapters) on gain | AHEAD: lower bound of (hybrid − alternative) above 0, mean lead at least μ = 0.03, every cell above 0. LEVEL: both bounds inside ±0.05 | Teaching part |
| (d) | Generalisation to held-out clusters | (a) and (c) again, on clusters never used in teaching | **Held-out part. This is the one reading that needs it** |

## 2. Clusters needed

Model: a cluster's mean paired difference is Normal(θ, τ² + d/m), with d the share of items on which the two systems differ and m the items per cluster. **d is 0.30 for a gain, 0.20 for a lead and for LEVEL, and 0.10 for retention** (draft 1 used these without saying so; at d = 0.15, ADR-0034's private-part value, the retention counts are those in brackets in 2.2). Scripts: `sizing_exact.py`, `sizing_sim.py`, `seed_cap.py`, `robustness_sim_v2.py` (draft 1); `d2_sizing_items.py`, `d2_robust_items.py`, `d2_run_cost.py`, `d2_stop_rule.py` (draft 2). The reviewer rebuilt the bound with code of his own, checked it against eight figures of ADR-0034 section 9.5, and reproduced every cell of draft 1's tables within Monte Carlo error or the search step.

**2.1 Five-seed rule. Cells are items per cluster 50 / 100 / 300; power 0.8, with ADR-0034's translated 0.956 in brackets** (`d2_sizing_items.py`; every integer searched, 20,000 draws per point).

| Reading, true value | τ = 0.03 | τ = 0.05 | τ = 0.10 |
|---|---|---|---|
| Acquired, gain 0.03 or 0.05 | not readable: the threshold is 0.05 | | |
| Acquired, gain 0.10 | 30/17/9 (58/32/17) | 37/24/15 (71/46/29) | 68/55/47 (135/107/92) |
| Acquired, gain 0.15 | 7/5/4 (12/7/5) | 9/6/4 (15/10/7) | 16/13/11 (26/22/18) |
| Acquired, gain 0.25 | 3/3/3 (4/4/3) | 4/3/3 (5/4/3) | 5/4/4 (7/6/5) |
| Ahead, lead 0.03 | none (ceiling 0.49) | none | none |
| Ahead, lead 0.05 | 22/13/8 (59/34/19) | 28/20/14 (76/51/38) | 61/51/45 (165/143/125) |
| Ahead, lead 0.10 | 5/4/3 (9/6/4) | 7/5/4 (11/8/6) | 14/12/11 (23/20/18) |
| Ahead, lead 0.15 | 4/3/3 (5/4/3) | 4/4/3 (6/5/4) | 6/5/5 (11/9/8) |
| Level within ±0.05, no difference | 30/18/10 (51/31/17) | 40/28/20 (68/47/33) | 84/72/65 (147/124/112) |
| **Holds at 0.03, no change** | **63/43/28 (none)** | **99/75/63 (none)** | **268/236/224 (none)** |
| Holds at 0.05, no change | 13/9/6 (25/17/11) | 20/15/13 (40/30/24) | 51/47/44 (101/91/87) |
| Fails at 0.03, drop 0.05 | none (ceiling 0.79) | none | none |
| Fails at 0.03, drop 0.10 | 6/5/4 (11/8/5) | 10/8/6 (17/14/11) | 25/22/21 (44/40/36) |
| Fails at 0.03, drop 0.15 | 4/3/3 (5/4/3) | 4/4/4 (6/5/5) | 8/8/7 (14/13/12) |

Fewer items per cluster cost clusters where τ is small (the item term d/m is 0.006 for a gain at 50 items, against τ² of 0.0009 to 0.01), and little where τ is 0.10. The 300-item column agrees with draft 1 and with the reviewer within 2 clusters; where they differ the reviewer's figures are used on the first page (retention at 0.03: 28 / 62 / 223; at 0.05 at the translated power: 12 / 25 / 90).

Power at 20 clusters per part and 50 items (τ = 0.03 / 0.05 / 0.10): gain 0.15, 1.00 / 0.99 / 0.90; gain 0.10, 0.65 / 0.58 / 0.36; lead 0.10, 1.00 / 1.00 / 0.93; lead 0.05, 0.78 / 0.68 / 0.40; LEVEL, 0.57 / 0.37 / 0.03; HOLDS at 0.03, 0.53 / 0.39 / 0.19; HOLDS at 0.05, 0.92 / 0.81 / 0.45; FAILS at a drop of 0.10, 1.00 / 0.98 / 0.73.

**2.2 Retention at 0.03: the ceiling, its cause, and the levers.**

**The cause.** ADR-0034 draft 12, sections 9.1 and 9.3: HOLDS needs the lower bound above the negative margin **and the difference above that margin in every cell**; a cell is one seed of the order run, five in all. As clusters and items grow without limit the five cells differ only by seed, so with no true change the chance that all five lie above −0.03 is Φ(0.03/σ)⁵. At the planned seed spread σ = 0.015 this is Φ(2)⁵ = **0.891** (exact; `seed_cap.py`, `d2_run_cost.py` section 5; the reviewer's simulation gives 0.883 to 0.891 at every τ and item count). The bound alone passes with 0.975. At a spread of 0.0212 (0.015 per arm, independent arms) the ceiling is 0.664; at margin 0.05 and 0.015 it is 0.998. The every-cell condition is ADR-0034's draft rule, not an approved one.

**More seeds lower the ceiling under that rule.** Each added seed is one more cell that must lie above the margin. The table is **the reviewer's** (`r2_seed_lever`, `r2_tabulate`; 300 items per cluster, d = 0.15), printed as his figures; only the ceilings were recomputed by the drafter, and agree. Cells are taught clusters for power 0.8, with the translated 0.956 in brackets, at τ = 0.03 / 0.05 / 0.10.

| Seeds per arm | Every-cell ceiling at σ 0.015 (at 0.0212) | Rule as drafted, σ 0.015 | Rule as drafted, σ 0.0212 | Bound alone (every-cell condition dropped), σ 0.015 | Bound alone, σ 0.0212 | Run projection on ADR-0034's 1,500-item part, U 1,000 / 500 (admissible 59.4 h) |
|---|---|---|---|---|---|---|
| 5 | 0.891 (0.664) | 32 / 67 / 228 (none) | none | 26 / 54 / 190 (145 / 299 / 1,075) | 188 / 385 / 1,315 (none; 0.82) | 52.1 / 47.4 h: fits |
| 7 | 0.851 (0.564) | 32 / 72 / 258 (none) | none | 17 / 36 / 126 (42 / 88 / 312) | 28 / 59 / 205 (none; 0.95) | 69.2 / 62.7 h: no |
| 10 | 0.794 (0.441) | none | none | 15 / 30 / 103 (29 / 62 / 214) | 18 / 39 / 132 (57 / 119 / 426) | 95.0 / 85.7 h: no |
| 15 | 0.708 (0.293) | none | none | 13 / 25 / 90 (24 / 51 / 175) | 15 / 30 / 104 (33 / 69 / 238) | 137.9 / 124.0 h: no |
| 20 | 0.631 (0.195) | none | none | 12 / 25 / 84 (22 / 47 / 161) | 14 / 27 / 93 (27 / 57 / 195) | 180.9 / 162.3 h: no |

**Correction to draft 1.** Draft 1 said that without the every-cell condition the 0.956 "is reachable only in the limit". That was wrong: with the bound alone and five seeds at σ = 0.015 it is reached at about **145 / 299 / 1,075 clusters** (the reviewer's figures, d = 0.15). Finite, and far beyond any supply.

**Seed-averaged cells** (the reviewer's lever; his figures at 300 items and d = 0.10, `r2b_blocks_and_cost`): each of the five cells is the mean of b seeds, so the cell spread is σ/√b and the rule still reads "every one of the five cells". At σ = 0.015, b = 2 (10 training runs per arm) lifts the ceiling to 0.988 and needs 38 / 88 / 316 taught clusters for the translated 0.956; at σ = 0.0212 it takes b = 4 (20 runs) and 40 / 90 / 327. The drafter's own simulation of the same lever at the items a run could more nearly score: 91 / 141 / 376 taught clusters at 50 items per cluster, 60 / 110 / 344 at 100, 39 / 87 / 321 at 300.

**Computing the conjunction jointly, as ADR-0032 words it** (the reviewer's figures): if the seed effects of the five parts are correlated with correlation ρ_s, the probability that all five tests pass at the limit (σ = 0.015) is 0.558 at ρ_s = 0, 0.643 at 0.5, 0.783 at 0.9 and 0.890 at 1. It reaches 0.8 only if seed effects are almost perfectly correlated across parts, and ρ_s cannot be estimated before the run from one calibration seed.

**What sets the seed spread** (the reviewer): the arm's training noise, the perturbation of the second step, and the interaction of seed and item. The every-cell condition reaches 0.956 jointly only if σ is at most about 0.0127 with five seeds, which cannot be verified before the run under ADR-0034's plan.

**Each lever that raises the power passes cases the drafted rule refuses** (the reviewer's argument: a rule that passes only where the drafted one passes cannot have more power). Each keeps the nominal error rate under normal effects and weakens the protection the every-cell condition gives against one bad training run. Each is a change to ADR-0034's draft rule and is the human lead's (section 10 C). The drafter recommends none.

**Other counts.**

| Rule and power (300 items per cluster unless stated) | τ = 0.03 | τ = 0.05 | τ = 0.10 |
|---|---|---|---|
| Five seeds, one test at 0.8, d = 0.10 (the reviewer; draft 1 printed 28 / 65 / 250, the last two a step up its search grid) | 28 | 62 | 223 |
| The same at d = 0.15 (the reviewer) | 31 | 67 | 233 |
| The same at 50 / 100 items per cluster, d = 0.10 (the drafter) | 63 / 43 | 99 / 75 | 268 / 236 |
| Five seeds, the translated 0.956 | none | none | none |
| One cell (no seed term), 0.8 / 0.956 | 10 / 17 | 21 / 37 | 73 / 131 |
| M0's own rule (target 0.99636, sealed pool fixed at 20,000; addendum section 6 (b)) | 30 | 78 | 305 |

Power of HOLDS at 0.03 with no true change, five seeds, 300 items, by count (τ = 0.03 / 0.05 / 0.10): 13 clusters 0.64 / 0.41 / 0.17; 20: 0.75 / 0.53 / 0.21; 30: 0.82 / 0.64 / 0.28; 60: 0.86 / 0.79 / 0.47; 200: 0.89 / 0.87 / 0.78. At 50 items: 13: 0.40 / 0.30 / 0.15; 20: 0.53 / 0.39 / 0.19; 40: 0.72 / 0.60 / 0.31.

**2.3 Robustness and independence.**

Rate at which the bound passes when the truth is exactly at the boundary and one cluster in G, on average, carries the deficit (cluster effects clipped at ±0.20 and re-centred, as the audit did). `robustness_sim_v2.py` at 300 items per cluster:

| G | 4 | 8 | 13 | 16 | 20 | 30 | 60 |
|---|---|---|---|---|---|---|---|
| Five-seed rule, τ = 0.05 / 0.10 | 0.134 / 0.283 | 0.114 / 0.169 | 0.088 / 0.091 | 0.073 / 0.068 | 0.051 / 0.052 | 0.035 / 0.036 | 0.028 / 0.028 |
| One-cell rule, τ = 0.05 / 0.10 | 0.168 / 0.295 | 0.199 / 0.263 | 0.208 / 0.208 | 0.187 / 0.186 | 0.158 / 0.162 | 0.122 / 0.122 | 0.083 / 0.082 |

At the items a run can score (`d2_robust_items.py`; five-seed rule, false HOLDS, τ = 0.05 / 0.10): 50 items, 0.050 / 0.064 at 8 clusters, 0.042 / 0.040 at 13, 0.029 / 0.030 at 20; 100 items, 0.067 / 0.093 at 8, 0.055 / 0.054 at 13, 0.035 / 0.037 at 20. The rate falls with fewer items because item noise blurs the one-cluster spike (the reviewer's explanation, and the reason the audit of ADR-0034 had 0.059 at 13 clusters: it used about 115 items per cluster. Draft 1 wrongly added "with lineage noise"; the audit used lineage noise on the registered parts only). **The requirement of 20 clusters per part is kept and is not lowered at 50 items.** The one-cell rule is at 0.06 at 20 clusters and 50 items and is not near 0.05 at 300, so a reading with no training seed (a retrieval arm against the untouched student; a teacher-ahead test) stays exploratory on any hand-written set. Version 1 of the script omitted the clip and is kept with its output as a failed attempt.

**A component common to all clusters.** One-cell rule, exact (`sizing_exact.py` section 5; reproduced by the reviewer): at a shared share ρ of the cluster variance of 0.02 / 0.05 / 0.10 the false-pass rate is 0.07 / 0.10 / 0.14 at 13 clusters, 0.11 / 0.17 / 0.24 at 40 and 0.17 / 0.25 / 0.32 at 100. **On the five-seed rule, the one any confirmatory reading would use, the reviewer finds 0.081 (τ = 0.05) and 0.104 (τ = 0.10) at 40 clusters and ρ = 0.05.** It rises with G. No count cures it; only the scope of the claim does.

**Is the unrelatedness criterion enough to justify independence? No** (the reviewer's finding, adopted). Rule 11 screens out procedural overlap an auditor can see. Independence of cluster effects is a property of the student's response to teaching, and transfer or interference can run through sub-skills no description shows: number handling, parsing, list manipulation, answer format, prompt template. **Independence stays an untested working assumption**, and a component shared by the whole set cannot be identified from one set at all. Discipline rule 15 (section 6) is what this draft requires so that "unrelated" is more than a label; it does not make it independence.

**(d) rests on a further assumption** (the reviewer's note): that held-out effects are as large as taught ones. Transfer to unrelated procedures is likely smaller, so a held-out reading may need more clusters than (a) and may simply read INCONCLUSIVE.

## 3. Yield, in the unit this set counts

From M0's committed records (`yield_from_m0_records.py`; reproduced exactly by the reviewer's `r4_yield.py`):

| | Written lineages | Distinct procedures (ids without revision suffix) | Clusters in the map | Registered clusters | Unrelated groups holding a registered cluster | **Groups per procedure written** |
|---|---|---|---|---|---|---|
| R1 | 122 | 43 | 25 | 5 | 2 | 0.05 |
| R2 | 44 | 44 | 37 | 14 | 7 | 0.16 |
| M1 | 95 | 38 | 23 | 14 | 7 | 0.18 |
| C1 | 84 | 40 | 34 | 17 | 5 | 0.13 |
| All | 345 | 165 | 92 global | 43 global | 13 | **0.079** |

- **This set's G counts groups (section 7.3), so the yield that matters is groups per procedure written: 0.079 over all of M0.** The per-evaluation figures count the one shared teaching group once in each evaluation and so overstate; even so **none exceeds 0.20**. Draft 1's range (i), "0.08 to 0.26", mixed units: 0.26 is registered clusters per procedure. Its range (ii), "0.20 to 0.40", rested on R2's 0.32, which is also clusters; in groups R2 is 0.16. **Both ranges are withdrawn.**
- **These yields were reached over up to six repair rounds; this set allows none.** Of the 65 registered lineages, 4 outside R2 carry no revision suffix, out of 121 names: about 3 % (R2 reuses ids across rounds, so its first versions cannot be told apart). The proxy is confounded by later rule changes and points the same way.
- The map: 99 borderline pairs chain 57 of the 92 clusters into one group; 30 groups in all, of which one holds 57 clusters, three hold 5, 2 and 2, and 26 are single clusters. All 29 registered teaching clusters are in the one large group. **The 14 registered held-out clusters lie in 12 groups** (two direct borderline edges join them; settled by the reviewer against the map of record; the statistics audit's "14 groups" was wrong).
- The last single-pass stages, on lineages already hardened by four audit rounds: fresh shortcut run 67 of 82 kept; stage-2 conditions 82 of 82; capacity 65 of 67. **The 82 % is an upper bound, under M0's rules.** Under this set's stricter recommended rules (section 7.2) the reviewer finds that the four C1 composite drops would still drop on single counted truncation rules, that `R2.list_ops`' carrying rule is itself a removed step, and that 23 of the 67 survivors have an uncounted rule row over 0.15, at least one of them a truncation (`R2.crt_smallest`, 0.36). Draft 1's remark that five drops "turn on the rule's wording" should not be read as rescuing them.
- **The 15 fresh-run drops and the discipline** (the reviewer's mapping): rule 6, two; rule 1, two; rule 2, four; rule 3, three; rule 4, four. All fifteen fit a rule, **which proves little: the rules were written from these failures.** Only the two rule-6 drops are preventable mechanically; the other 13 depend on the author foreseeing the shortcut, and in M0 it was auditors, over rounds, who found them.

**Estimate.** The observed figure to plan from is about 0.08 groups per procedure, with repairs. A planning range of **0.05 to 0.20**, to be measured and not assumed, is the most the records support; whether single-pass writing under the discipline and a screen before writing reaches the top of it is unknown. **The reviewer's judgement, which the drafter records and does not dispute:** the set needs 40 procedures unrelated to each other and to all 92 M0 clusters, about 70 mutually unrelated procedures in a space where M0's authors, with no such constraint, produced 30 groups; "borderline" is broad and most such tasks share sub-steps; supply, not the gates, is the likely binding limit, and it is more likely than not that 40 cannot be reached within 240 written. This is a judgement, not a measurement. Section 0 is the cheap way to measure the first part of it.

## 4. Sizing table, and what is attainable

**4.1 Per reading.** Registered groups are both parts together where a held-out part is needed. Procedures to write = groups ÷ yield in groups, at 0.20 / 0.08 / 0.05. Agent-hours are assumed (4.2). The last column is the P11 run on that set at 50 items per cluster and U = 1,000 (4.3).

| Reading | Registered groups | Procedures to write at a yield of 0.20 / 0.08 / 0.05 | Agent-hours (assumed) | P11 run at 50 items per cluster |
|---|---|---|---|---|
| (a) + (c), large effects, teaching part only | 20 | 100 / 250 / 400 | 330 to 1,080 | 44.4 h: fits |
| (a) + (c) + (d), large effects | **40** (20 + 20) | **200 / 500 / 800** | **580 to 2,080** | **53.2 h: fits** |
| (a) + (c) + (d), gain 0.10 or lead 0.05 at τ = 0.05 | about 74 (37 + 37) | 370 / 925 / 1,480 | 1,000 to 3,800 | does not fit (40 + 40 is already 77.3 h) |
| (b) Holds at 0.05 at the translated 0.956, τ = 0.03 (information only) | 50 (25 taught + 25) | 250 / 625 / 1,000 | 700 to 2,600 | 59.2 h: at the edge |
| (b) Holds at 0.03, one test at 0.8, τ = 0.03 | 126 (63 taught + 63) | 630 / 1,575 / 2,520 | over 1,600 | does not fit |
| (b) Holds at 0.03 at the translated 0.956 | none under the drafted rule | — | — | — |

The ceiling of 240 written (section 7.5) binds before most of these rows: at a yield of 0.08 it gives about 19 groups.

**4.2 Where the writing-cost figures come from.** Measured in M0: the fresh run took 58 minutes for 82 lineages on three seeds (13:03:40 to 14:01:22, 2026-11-26); the capacity run 4.8 minutes for 67 lineages; M0's lineages were written and audited between 2026-11-20 and 2026-11-26. M0 recorded no agent time. **Assumed:** 2.5 agent-hours per written procedure (author 1.0, screen 0.1, second solver 0.5, pair audit 0.2, rule audit 0.5, map 0.2) plus 80 for the pipeline code and its audits; the second screen auditor of rule 15 adds about 0.1. Machine time for building the set scales with lineages and is not the constraint.

**4.3 The P11 run on this set (review finding R4; `d2_run_cost.py`).** ADR-0034 draft 12 section 13.1 costs its run from assumed rates: 1.0 second per worked item, a float32 factor of 1.75, 0.4 and 1.5 seconds per update, 2 fixed hours. Worked scoring is about 70 % of its 52.0 hours, on a procedure part of 1,500 items scored after each of two steps. On this set that part becomes G_teach × m items, and a held-out part of G_held × m items is added, scored once per cell. The drafter's arithmetic, Tier 4 (one order, five seeds, the larger dense model not trained), central rates:

| Design | Items per cluster | Projection, U = 1,000 (U = 500) | Bound needed | Fits 59.4 h |
|---|---|---|---|---|
| 20 + 20 | 300 | 173.7 h (169.0) | 16.6 days | No |
| 20 + 20 | 100 | 77.3 h (72.6) | 7.7 days | No |
| 20 + 20 | 75 | 65.3 h (60.6) | 6.5 days | No |
| 20 + 20 | 50 | **53.2 h (48.6)** | 5.4 days | **Yes** |
| 20 + 0 (no held-out part) | 100 | 59.7 h (55.0) | 6.0 days | Only at U = 500 |
| 20 + 0 | 50 | 44.4 h (39.7) | 4.6 days | Yes |
| 25 + 25 | 50 | 59.2 h (54.6) | 6.0 days | At the edge |
| 40 + 40 | 50 | 77.3 h (72.6) | 7.7 days | No |
| 20 + 20, ten seeds | 50 | 97.4 h (88.1) | 9.5 days | No |

- The reviewer's figures for 20 + 20 are 159.1, 72.5 and 50.8 hours at 300, 100 and 50 items. The drafter's are higher because the held-out part is also put through the hybrid's float32 pass, as ADR-0034 draft 10 costed its own held-out part; with the reviewer's treatment the drafter's code gives his figures exactly. The dearer treatment is used.
- **The most that fits with 20 + 20 is 62 items per cluster** at U = 1,000 (58 with the composition block; 72 at U = 500). At 50 items the run stays admissible only while every assumed rate is at most 12 % slower than its central value (23 % at U = 500). ADR-0034's stated range is half to two and a half times.
- This is the Tier 4 run: the larger dense network is not trained, so reading (c) against it does not exist in a run that fits. The work before the freeze (teacher answers, rehearsals, calibration: 37 hours central in ADR-0034) is not recomputed here and is under a separate cap.
- No hour here is a measurement, and none is an efficiency statement.

**4.4 Attainable on paper, underpowered, not attainable.**

- **Attainable on paper at 20 + 20 groups and 50 items per cluster, under the three conditions of the first page:** acquisition for gains of 0.15 or more; hybrid ahead of the adapter and same-backbone dense alternatives for leads of 0.10 or more; the same two on held-out groups if held-out effects are as large; detection of a retention failure of 0.10 or more for τ up to 0.05. Each for this student and procedures like these.
- **Underpowered at 20 per part, and labelled so before any score:** gains of 0.10 (0.36 to 0.65); leads of 0.05 (0.40 to 0.78); LEVEL (0.03 to 0.57); HOLDS at 0.05 (0.45 to 0.92 against 0.956).
- **Not attainable by hand-written procedures within the six-day cap:** retention HOLDS at 0.03 at the translated power, at any size; retention HOLDS at 0.03 at one-test power (63 or more taught clusters at 50 items); a lead of 0.03; the comparison with the larger dense network; any reading with no training seed.

**4.5 A parametric family, if he wants retention on procedures.** Procedures would be drawn at random from a defined family (for example random transition tables of a small machine, or random rewrite systems), hundreds of members, each a cluster. "Independent cluster" would then mean an independent draw from a stated distribution, the one case in which the random-effects inference is true by construction; the claim would be about that family and nothing wider. **Under the approved test of sameness (addendum 1 section 1 item 1) such members are one cluster:** one interpreter, written once, solves every member after a change of parameter values. A family set therefore needs a new written test of distinctness (his decision, changing an approved definition for a new evaluation), a proof that members are distinct, and its own answer to whether teaching one member teaches the interpreter. **It meets the same every-cell ceiling at 0.03 and the same run cost per item.** It is named as an option and is not specified.

---

# Part II — Design, conditional on Part I and on the supply test

## 5. Scope

PS1 is a **new evaluation**: its own name and id prefix (`PS1.<name>`), its own map file, status record, partition, shortcut run, capacity run and record. It is outside M0's registered domain list, is never pooled with R1, R2, M1 or C1, repairs nothing of R1, and changes no file, hash or number of M0. It reads M0's frozen map of record (`1ba6ddd5…809c`) to exclude procedures and never writes to it. Code and records live under new paths (`studies/ps1/`, proposed). It serves P11 only.

**Seeds (changed in draft 2; the reviewer's note N8).** Draft 1 derived PS1's streams from M0's seed 400004, which lies inside M0's block. Draft 2 does not: **a block of PS1's own is requested from the seed registry and checked by the registry checker before stage 0**, and PS1's streams are derived from a base seed in it by the derivation of addendum 1 section 4, with the labels `ps1-partition`, `ps1-shortcut-run` with `1`, `2`, `3`, `ps1-dry-run`, `ps1-solver-fixtures`, `ps1-capacity`. No seed is named or computed in this draft, and no stream with a label of M0 is computed. Where the map auditor needs rendered M0 items, they are rendered by M0's generator code under stream labels M0 never used; no sealed pool is read and no M0 stream is recomputed. Authors receive no statement of M0's held-out procedures.

## 6. The design discipline (binding on authors; checked by an independent auditor before the run)

Rules 1 to 10 are those of the follow-on proposal of 2026-11-27, each tied to a lineage that fell.

1. **Every step at every level**; levels scale sizes, never which steps are needed (`venn_counting_r5`, `R2.list_ops`).
2. **No truncated procedure is exact or near it** at level 0; otherwise the procedure is not written (`order_compare_r5`, `nim_xor_r5`, the four C1 partial traces).
3. **No single convention decides**; the answer depends on three or more independent draws of direction, order or sign (`equivalence_exchange_rates_r6`, `ratio_share_r3`, `func_branch_f4`).
4. **Named approximations are listed first** and go into the battery (`mst_cost_r4`, `prime_factors_r3`, `last_digit_power_r3`, `division_counting_r3`).
5. **Surface counts carry nothing**, by construction and not by rejection (`attribute_rule_r5`, `one_culprit`).
6. **The fitted constant sits at chance:** a fixed label set with uniform answers, or at least eight options at every level (`spatial_grid_walk_r5`, `swap_tracking_r5`).
7. **Every option can be the answer; options are not built from the answer** (`stable_matching_r5`, `kinship_ancestor_r4`). **Checked by code (new):** the answer's frequency by option and by position is tabulated per level; a departure from uniform beyond a tolerance fixed at stage 0 is reported to the rule auditor.
8. **No redraw on the answer** (`event_timeline_r6`).
9. **Capacity before wording** (rule 12 below gives the number).
10. **The battery is fixed before the procedures; one pass; no repair** (`containers_queue_line_r5`).

Added from the map and capacity stages:

11. **Unrelated by design, screened before writing, by two auditors (amended in draft 2).** The author submits one paragraph: the algorithm, the data structure it maintains, the dependency of its steps, its inputs and read-out. **Two auditor contexts, blind to each other, neither of which writes a PS1 procedure,** each judge it against every accepted description and against one-line statements of all 92 clusters of M0's map. It is accepted only if **both** judge it neither the same procedure nor borderline, where borderline is M0's recorded sense: a shared skeleton or sub-step with a different maintained state, an added step, or a different set of operations on the same structure. Doubt is a rejection. A rejected description is not written, and is not resubmitted reworded. Each auditor's list is hashed before the other's is opened and before any procedure of the batch is written.
12. **Capacity designed in.** Before writing, the author computes the number of distinct items per level under the distinct-item key and shows at least 21,000 (section 7.4), with at least three free structural parameters.
13. **One procedure, one lineage, one cluster.** No revision, variant or second frame of an accepted procedure is written. A dropped procedure is not written again under another name.
14. **Exceptions to the key are declared with the description** (words that are data and not labels, as in `R2.caesar_shift`), never after a split exists.
15. **So that "unrelated" is more than a label (new; review finding R7). None of this establishes independence.**
    - *(a) Recorded agreement.* For every batch the two screen auditors' agreement is recorded: the two-by-two table and Cohen's κ over the pairs judged. A threshold is fixed at stage 0 (proposed 0.60, his number); a batch below it is not written and returns to him.
    - *(b) A hashed similarity list before any scoring.* After the last batch and before any model scores a PS1 item, a context that screened nothing writes, for every registered group, its three closest other registered groups with one line of reason each. The list is hashed with PS1's record. PS1's map may contain no borderline pair inside a part, so the map itself gives a dependence test nothing to test; this list is what it tests instead.
    - *(c) A dependence diagnostic with its stated power.* The diagnostic of ADR-0034 draft 12 section 9.7 (b) (double-centred residuals of reference models' accuracies by cluster; listed pairs against the rest; relabelling) is run once on that list, on reference-model development scores, before any P11 arm is scored. **Its power, the reviewer's synthetic figures at 40 clusters, four reference models and a correlation of 0.3 inside blocks of five:** 0.87 with an exact similarity list and 0.49 with a half-correct one if the model-by-cluster interaction spread is 0.06 (0.99 and 0.76 with eight models); 0.64 and 0.29 at 0.03; 0.24 and 0.12 at 0.015. The power statement printed with the result uses the interaction spread estimated from M0's set-B development scores when those exist; until then it is the whole range, 0.12 to 0.99. It tests dependence among reference models' accuracies, not among teaching effects; it is blind to a component shared by the whole set; **a result below its threshold is not evidence of independence.** It can only add a caution; it upgrades nothing.
    - *(d) A leave-one-cluster-out print.* Beside every procedure reading: the mean and its bound recomputed with each cluster removed in turn, the least and greatest of them, and the cluster whose removal moves the bound most. It is printed in every case and changes no label.
    - *(e) The scope sentence* of section 8 stays on every reading.

## 7. The pipeline

By reference to ADR-0033 addendum 1 (approved, `2c944302`), sections 1 to 10 and 4A. Every change is listed; anything not listed is as written there. **Stage −1 (section 0) comes before all of it and is approved separately.**

**7.1 Stage 0, hashed before any description is accepted and before any map exists.** The generic battery and its class table; the pooling script; the distinct-item key; the pool builder; the capacity runner; the partition code with test vectors; the unrelatedness criterion; the agreement threshold and the tolerance of rule 7's check; the stop rule's numbers; the items per cluster P11 will score; this text's numbers. M0 hashed the key, the builder and the runner after its partition (ruling R-61, a recorded departure); here the stage does not close without all of them, each audited by a context that did not write it.

**7.2 The shortcut rule: three defects M0 found in its own rule.** PS1 is a new evaluation, so each is a new decision; none changes M0. Each differs from a decision he took for M0, and is his.

| Defect in M0 | Options | Recommendation |
|---|---|---|
| A composite (cross-validated best-of) counted whole, though carried by a component of an uncounted class (four C1 drops) | (a) as M0; (b) no composite in the battery: every rule is a single rule with its own class; the one cross-validated generic choice allowed is among counted rules only | (b), **with the per-shape reading below** |
| The two-sided bound dropped lineages for a constant about 1/k below chance that rules nothing out (two R1 drops) | (a) as M0, two-sided on every counted rule, with discipline rule 6 designing around it; (b) the lower side is read on the exploitable form: a rule below the base rate drops a lineage only if answering among the options it did not name exceeds the base rate by more than 0.15; (c) upper side only | (b), with rule 6 kept, **read with the statement below: for four or more options (b) is (c)** |
| A rule counted or not by a free-text label (`R2.list_ops`, "(artifact)") | (a) as M0: an undefined label counts; (b) a closed list of classes fixed at stage 0, each rule's class set by its kind and checked by code before the hash; a battery with an unclassed rule is refused | (b), **with the confirmation below** |

**Added in draft 2 (review finding R6 and note N9).**
- **Single rules are read per shape.** With no composite, a mixture of single rules, each under 0.15 over a whole level and each strong on one shape of item, could pass where M0's composite would have caught it. **Every counted single rule is therefore read per shape as well as over the level** (as M0's `s5` did with `rate_in_shape`), the bound applies to each, and the one cross-validated choice among counted rules is kept. A shape-wise mixture cannot pass.
- **Option (b) for the lower side equals option (c) whenever an item has four or more options.** For a closed answer with k options, the most that answering among the options a below-chance rule did not name can gain is 1/(k(k − 1)): 0.083 at k = 4 and less beyond, never above 0.15. At k = 3 it is 0.167 and can barely exceed the bound; at k = 2 option (b) is the two-sided rule. So under rule 6's eight-option branch the lower side of (b) never drops anything, and **(b) is a departure from his decision 12 for M0 of the same size as (c)**. What the lower side used to signal (options built so as to leak the answer) then rests on rule 7 and its code check; below-chance rules are reported to the rule auditor and drop nothing. Option (a) is the stricter one and costs yield only.
- **Uncounted classes are narrow and confirmed.** The uncounted classes are two, defined in words at stage 0: the stated procedure itself (controls), and the same procedure with only the output convention changed. Code checks that a label is on the list; it cannot check that the kind is right. **An auditor therefore confirms every uncounted assignment before the hash.** A full solve under a misreading is where an uncounted label can hide a shortcut (8 of the 23 M0 survivors with an uncounted row over the bound are of that kind).

One further decision follows from discipline rule 2: **whether truncations count.** For M0 he left partial runs of the procedure uncounted (addendum section 13 item 18, named to him as the option favourable to passing). Options: (a) the same; (b) truncations of the listed kinds (a step, a round, an operand or an input removed) are counted rules. Recommended (b), the stricter. The bound stays 0.15, at every level, pooled over three seeds, read once.

**7.3 Per batch.** (1) Descriptions screened by two auditors (rules 11 and 15 (a)). (2) Procedures written, each with generator, first solver, its own battery entries and its capacity count; authors see no model result and no other author's work. (3) An auditor adds rules once; battery additions hashed; every uncounted assignment confirmed. (4) Second solvers written from answer-free fixtures from the start (M0 rewrote all of its under ruling R-52), by contexts that read no generator or key; a third context audits each pair. (5) Wording and levels read. (6) The map: an auditor judges every written procedure of the batch against all earlier ones and M0's 92 clusters from code and rendered items; the batch's map file is hashed and no earlier batch's judgement is changed. **Two PS1 procedures judged the same or borderline form one group, and G counts groups**: PS1's registered count is M0's "strictest" count. A procedure linked or borderline to an M0 cluster is NOT REGISTERED. (7) One shortcut run on the batch, three seeds; a procedure over the bound is dropped. (8) Capacity at the per-cluster demand. What passes (1) to (8) is a candidate; **the batch's count is its candidate groups.**

**7.4 Pools and demand (his numbers).** Per cluster: teaching 600, calibration 100, tuning 100, development 300, sealed 1,000; demand 10 × 2,100 = 21,000 distinct items on each of the seven levels (addendum section 10's worst-case reading: one level may carry everything). Quotas are per cluster, so the demand does not rise if a part ends smaller. Held-out clusters need no teaching quota; all clusters are held to the same demand because no part exists yet. **Section 4.3 shows that a P11 run can score about 50 items per cluster, far below these pools. The demand is left unchanged in this draft:** lowering it would be a new choice that raises the yield at the capacity gate, and is his.

**7.5 Batches and the stop rule (his numbers; counted in groups; `d2_stop_rule.py`, exact).** Batches of 24; target 40 **groups**; ceiling 240 procedures written. Stop, and report to him:
- if the first batch yields fewer than 4 candidate groups; or
- if after any batch the groups so far, plus the procedures left under the ceiling multiplied by **the one-sided 90 % upper confidence bound of the yield in groups measured so far**, is below 40; or
- if the two screen auditors together accept fewer than 24 descriptions out of 96 submitted for a batch, or their agreement is below the threshold of rule 15 (a).

**The 0.40 of draft 1's futility test is removed.** It was the top of a range with no basis in M0's records, and with it a process at a yield of 0.12 that survived its first batch wrote about 100 procedures before stopping (the reviewer). A measured bound replaces it.

| True yield in groups | 0.08 (M0's observed) | 0.15 | 0.20 | 0.40 |
|---|---|---|---|---|
| Chance the first batch stops it | 0.88 | 0.51 | 0.26 | 0.004 |
| **Chance of reaching 40 groups, rule as now drafted** | **0.000** | **0.134** | **0.656** | **0.996** |
| The same with draft 1's 0.40 (the reviewer's 0.69 at 0.20) | 0.000 | 0.170 | 0.693 | 0.996 |
| What draft 1 printed, ignoring its own stops | 0.000 | 0.259 | 0.917 | 1.000 |
| Expected procedures written, rule as now drafted | 31 | 96 | 151 | 111 |

The arithmetic treats every procedure as an independent draw at a constant yield, which is favourable: supply falls as groups accumulate. A healthy process at 0.20 is stopped after its first batch in about one case in four. A stop is a recorded outcome with the measured single-pass yield; the candidates stand and nothing is registered below his decision.

**7.6 The split, once, after the last batch.** Authors and auditors work before any part exists. With one evaluation and every group a unit, section 4 of the addendum reduces to its step 3: the groups, sorted by identity, are shuffled once with the stream labelled `ps1-partition`; the first ⌊N/2⌋ go to the teaching part and the rest are held out. **When N is odd the held-out part is the larger half.** Draft 1 took this as settled; it is a design choice and is listed as his (section 10, decision 24). No group is large enough to unbalance the walk, which is what cost M0 its held-out parts (13 against 4 in C1; 4 against 1 in R1). No stream is computed twice. Registration, the status record and PS1's record follow sections 4A stages 5 and 6; the record, with the similarity list of rule 15 (b), is hashed before any model scores a PS1 item.

## 8. How P11-S1 would use it, and what it could then conclude

P11-S1 would be re-specified against PS1 in a new draft of ADR-0034; nothing here amends it. Teaching material, selector prompts, stored texts and calibration items come only from registered lineages of PS1's teaching part. The ban of addendum section 3 item 3 applies to PS1's held-out groups in the same words, and M0's ban on its own part B stands. Retention between two procedure steps would be read on the clusters taught in the earlier step, so its G is that subset, not the part. **The items scored per cluster are fixed at stage 0 at a number the run's projection admits (50 here), and the sizing printed with every reading is the sizing at that number.**

| Reading | At 20 + 20 registered groups, 50 items per cluster | Evidence class the drafter would propose |
|---|---|---|
| Acquisition; hybrid against the adapter and same-backbone dense alternatives | Readable for gains of 0.15 and leads of 0.10 or more | CONFIRMATORY, for this student and procedures like PS1's, **only if** each part has 20 or more groups, PS1's map has no borderline pair inside a part, and the run that scored it was admissible under the cap; otherwise EXPLORATORY as in draft 12. Independence is stated as an untested assumption on every such reading |
| The same on held-out groups | The same, if held-out effects are as large | The same conditions; never "unseen procedures in general" |
| Hybrid against the larger dense network | Not in a run that fits the cap | NOT TESTED (COST), as ADR-0034 has it |
| Smaller gains or leads; LEVEL | INCONCLUSIVE most of the time | Labelled underpowered before any score |
| Retention at 0.03 | Interval printed; FAILS readable for drops of 0.10 or more at τ up to 0.05; HOLDS not sized | Not confirmable as a pass; a FAILS is confirmatory under the same conditions |
| Any reading with no training seed | — | EXPLORATORY at any count |

Every reading carries the leave-one-cluster-out print and the dependence diagnostic's sentence (rule 15). The class rule itself belongs to ADR-0034 and is his to approve there.

## 9. Cost and calendar

**Nothing starts before approval**: not a description, not the battery, not a line of pipeline code.

- **First, and alone: the supply test of section 0.** About 80 agent-hours (assumed), one to two working days, no machine time.
- **Only if he then approves it: stage 0 and one batch of 24.** Assumed: the pipeline code and its audits take three to four days before batch 1; screening, writing and auditing a batch takes two to three working days with parallel contexts. The measured yield in groups, the screen's acceptance rate and the auditors' agreement are reported, and he decides whether a second batch is written.
- **The set as a whole:** at 2.5 agent-hours per procedure, 240 written is about 680 agent-hours and five to seven weeks with his decisions between batches; machine time under one day. Measured: only the M0 stage times of section 4.2.
- **The P11 run on it:** 53.2 hours projected at assumed rates (section 4.3), plus ADR-0034's work before the freeze. Not authorised by anything here.

## 10. Decisions that remain the human lead's

**A. The supply test (section 0): the only thing recommended for approval now.**

| # | Decision | Options | Consequence | Recommendation |
|---|---|---|---|---|
| A1 | Run the description-only supply test | (a) yes, alone; (b) no, and decide on the set without it; (c) no, and do not build | (a) about 80 assumed agent-hours, no machine time; measures the first limit before any pipeline code is written | (a) |
| A2 | Number of descriptions and authors | 96 from four contexts; or 60 to 96 as the reviewer suggests | With 60, a result of 49 or more needs 82 % accepted | 96; his number |
| A3 | The bands: below 40 do not build; 40 to 48 without margin; 49 or more not ruled out | or a higher N: 62 (if 65 % of accepted descriptions later pass every gate), 80 (if half) | A higher N is stricter | 40 and 49; his numbers |
| A4 | Agreement threshold | κ of 0.60; or other | Below it the screen, and rule 11 with it, is in question | 0.60; his number |
| A5 | What authors see | (a) nothing of M0 and nothing of each other (drafted: the less favourable); (b) the statements of M0's teaching-side clusters; (c) each other's accepted descriptions | (a) leans the count low through collisions; (b) and (c) lean it up and need more handling of M0's material | (a) |
| A6 | The second auditor's model | (a) a different model from the first (drafted); (b) two contexts of the same model | (b) likely raises agreement through shared blind spots | (a) |
| A7 | Standing of surviving descriptions if the set is later approved | (a) none; they may be submitted and are screened again like any other (drafted); (b) they enter as accepted | (b) saves work and lets a screen run before stage 0 count | (a) |

**B. The set.**

| # | Decision | Options | Consequence | Recommendation |
|---|---|---|---|---|
| 1 | Build PS1, and to what target | (a) 40 groups; (b) about 50 (25 + 25); (c) not at all; (d) commission a parametric-family specification | (a) large-effect acquisition, comparison and held-out readings, on paper and under three unestablished conditions. (b) the most a six-day run scores at 50 items; adds nothing confirmatory at 0.03. **(c) costs nothing to build and gives his stated priority no confirmatory reading on a procedure of any kind: acquisition stays confirmable on invented facts only (under ADR-0034's gain-side departure), retention at 0.03 nowhere, and every procedure reading stays exploratory on M0's sets.** (d) section 4.5 | **No decision now; decide after the supply test.** If it reads SUPPLY NOT SHOWN, (c) or (d) |
| 2 | Retention at 0.03 on procedures | (a) interval and failure test only; (b) one-test power 0.8 in place of the conjunction's power; (c) one of the seed levers of part C; (d) facts and public sets only | (b) **departs from the approved power rule** and still needs 63 or more taught clusters at 50 items; (c) changes ADR-0034's draft rule and does not fit six days; (d) meets the same every-cell ceiling at 0.03 | (a) |
| 3 | **Which margin applies to retention of a procedure of this set (new; PENDING LEAD REVIEW)** | (a) 0.03, as he fixed for M0's evaluations (assumed in this draft); (b) 0.05, as ADR-0034 draft 12 proposes for a taught capability | (a) not confirmable as a pass within the cap. (b) the ceiling no longer binds; the translated 0.956 needs 25 / 40 / 101 taught clusters at 50 items, so 20 taught clusters stay underpowered | **None from the drafter.** He has said thresholds stay unchanged; whether that sentence covers this reading is his to say. No wider margin is recommended |
| 4 | Items per cluster scored by P11, and the run's cost | (a) 50, with 20 + 20 (53.2 h, fits); (b) up to 62; (c) 100 with no held-out part and U = 500 (55.0 h); (d) 300 under a longer bound (173.7 h, 16.6 days) | (c) gives up reading (d); (d) breaks the six-day cap, which only he can change | (a); fixed at stage 0 |
| 5 | Name and standing | PS1, a new evaluation outside M0 | — | as proposed |
| 6 | Admission against M0's frozen map | exclude linked or borderline; or admit those linked to a teaching cluster | admitting ties PS1 to M0's one large group | exclude |
| 7 | The unrelatedness criterion, "doubt rejects", two screen auditors and both must accept | as rules 11 and 15 (a); or one auditor; or looser | looser brings chaining back; one auditor leaves the screen unchecked | as rules 11 and 15 (a) |
| 8 | G counts groups | groups; or clusters as in M0 | groups is stricter than his answer 1 for M0 | groups |
| 9 | Composite rules, with single rules read per shape | section 7.2 | differs from M0's stage 1S point 6; without the per-shape reading a mixture could pass | (b) with the per-shape reading |
| 10 | Lower side of the bound | section 7.2: (a) two-sided as M0; (b) exploitable form; (c) upper side only | **(b) equals (c) for four or more options; both differ from his decision 12 for M0.** (a) is the stricter and costs yield only | (b), with rule 7's code check; (a) if he prefers no departure |
| 11 | Rule classes: closed list, two narrow uncounted classes, every uncounted assignment confirmed by an auditor | section 7.2 | differs from M0's reading of labels | (b) with the confirmation |
| 12 | Whether truncations count | (a) uncounted as M0; (b) counted | **(b) differs from his decision 18**, in the strict direction; lowers yield | (b) |
| 13 | Bound 0.15, every level, three seeds, read once | unchanged or other | — | unchanged |
| 14 | Distinct-item key | M0's reading (i) with ruling R-62 (b) written in, exceptions declared with the description | — | as proposed |
| 15 | Pools per cluster and the demand of 21,000 | section 7.4; or a lower demand matched to the 50 items a run can score | a lower demand raises yield at the capacity gate and is a new choice | unchanged; his numbers |
| 16 | Batch size, first-batch stop, ceiling | 24, under 4 groups, 240 | section 7.5 | as drafted; his numbers |
| 17 | **The stop rule counts groups, and its futility test uses the measured 90 % upper bound in place of 0.40 (new)** | or keep 0.40; or no futility test | with 0.40, an unhealthy process writes about 100 procedures before stopping | as drafted |
| 18 | No minimum G, but the class conditions of section 8 | 20 groups per part, no borderline pair, an admissible run; or other | below it every procedure reading stays exploratory | as proposed, decided in ADR-0034 |
| 19 | **A seed block for PS1 (new)** | (a) request a block from the seed registry, checked by the registry checker; (b) derive from M0's 400004 as draft 1 did | (b) puts PS1's streams inside M0's block | (a) |
| 20 | Who writes and who audits | `arbor-implementer` authors; separate `arbor-auditor` contexts for the two screens, added rules, second solvers, pairs, the map and the similarity list | — | as proposed |
| 21 | Timing | PS1's record and similarity list before any model scores a PS1 item; authors given no model result of any study | — | yes |
| 22 | Levels | seven as M0; or fewer | fewer lowers the demand and is a new choice | seven |
| 23 | Single pass | no repair, no rewrite under a new name | lowers yield; removes the repairs that made new shortcuts | yes |
| 24 | **The odd-N split rule (new; draft 1 took it without listing it)** | (a) held-out is the larger half; (b) teaching is the larger half | (a) gives the taught readings one cluster fewer | (a) |
| 25 | **The similarity list, the dependence diagnostic and the leave-one-cluster-out print (new)** | rule 15 (b) to (d); or none | without them "unrelated" is checked by nothing after the screen | as rule 15; the diagnostic gates nothing |

**C. The seed levers for retention at 0.03. Each is a change to ADR-0034's draft rule, belongs to that ADR, and is his. The drafter recommends none.** Counts are taught clusters for the translated 0.956 at τ = 0.03 / 0.05 / 0.10; the reviewer's figures unless marked.

| Lever | What changes in ADR-0034's draft rule | Training runs per arm | Taught clusters | Run projection | Fits six days |
|---|---|---|---|---|---|
| C1. Seed-averaged cells | Each of the five cells becomes the mean of b seeds; the every-cell condition then guards against a bad pair, not one bad run | 10 (b = 2) if the seed spread is 0.015; 20 (b = 4) if 0.0212 | 38 / 88 / 316, or 40 / 90 / 327, at 300 items per cluster. The drafter's at 50 items: 91 / 141 / 376 | The reviewer: 85.7 to 95.0 h for ten runs on ADR-0034's 1,500-item part, 162 to 181 h for twenty. On this set (the drafter): 181 h for 91 taught clusters at 50 items, 382 h for 39 at 300 | **No** |
| C2. The bound alone, with ten seeds | The every-cell condition is dropped; nothing then stops one failed run being averaged away | 10 | 29 / 62 / 214 at a spread of 0.015 (57 / 119 / 426 at 0.0212), 300 items per cluster | The reviewer: about 83 to 95 h on 1,500-item parts. On this set (the drafter): 93.6 h for 29 taught clusters even at 50 items, where more clusters would be needed | **No** |
| C3. The conjunction's power computed jointly, as ADR-0032 words it | ADR-0034's 0.956 per test is replaced by a simulation of all five tests together; it needs the correlation of seed effects between parts | 5 for the run, plus calibration seeds to estimate the correlation, each a training run per arm | At the limit the joint probability is 0.558 to 0.783 for a correlation of 0 to 0.9, and 0.890 at 1: the 0.8 is reached only if seed effects are almost perfectly correlated across parts | The run itself is unchanged; the estimate it needs cannot be had before the freeze from one calibration seed | **The run fits; the reading is not reached** |

The reviewer's summary, which the drafter's arithmetic supports: none of these gives a confirmatory retention reading at 0.03 within the six-day cap; ten seeds project to about 83 to 95 hours against 59.4 admissible.

**Departures from an approved rule:** only B2 (b). Decisions 8 to 12 and 14 differ from decisions he took for M0 and apply to PS1 alone. Part C changes a draft rule of ADR-0034, not an approved threshold.

**Choices the drafter made in this revision that the brief did not settle, each drafted as the option less favourable to a favourable reading:** the run is costed with the held-out part in the hybrid's float32 pass (the dearer treatment); the supply test's authors see nothing of M0 or of each other; its second auditor is a different model; its count is a sequential walk and not the largest unrelated subset; a description marked or judged RELATED by either auditor is out; the requirement of 20 clusters per part is not lowered at 50 items; the pool demand is not lowered; retention is assumed at 0.03. One recommendation of draft 1 was kept although a stricter option exists: decision 10 (b).

## 11. Non-claims and limits

- Nothing was written, generated, implemented, run on a model, downloaded or trained for this draft. Every power, error and cost figure is arithmetic or simulation under a stated model; none is a measurement. The reviewer reproduced draft 1's sizing; the figures new in draft 2 (the 50- and 100-item sizing, the run cost with the dearer treatment, the exact stop-rule probabilities, the supply test's numbers) have not been independently reproduced.
- τ, the seed spread, the yield, the supply and every run rate are unknown. The agent-hour figures are assumptions.
- The unrelatedness of hand-written procedures is a judgement by auditors; it is not independence, and nothing here establishes independence. A component shared by the whole set is invisible to every check in this text, the dependence diagnostic included.
- A procedure that passes the shortcut gate is one in which no counted rule exceeded 0.15 in one run; it is not shown free of shortcuts.
- The supply test can show that the set is not supplied. A result in its top band shows only that it was not ruled out.
- This draft does not claim that 40 unrelated procedures can be written, that a run on them fits the cap at measured rates, that any reading will come out favourably, or that PS1 would support capability parity, modularity, generalisation to procedures in general, or any efficiency statement.
- Not settled by the drafter: which retention margin applies to a procedure of this set; the seed spread of a difference between two arms; whether the robustness simulation's shape is the right worst case; whether held-out effects are as large as taught ones.
- This is the drafter's text. It is not an approval, not an independent review and not Astra validation.

## 12. Record

Scripts and outputs, all under `docs/reviews/adr-0037-p11-procedure-set-2026-11-30/scripts/`, standard library only, run with the locked interpreter of the `claude/m0-impl` worktree (`uv run --locked --offline python <script>`, Python 3.12.14; no package fetched; no network, no model):
- Draft 1: `sizing_exact.py`, `sizing_sim.py`, `seed_cap.py`, `robustness_sim.py` (version 1, kept as a failed attempt: no clip), `robustness_sim_v2.py`, `yield_from_m0_records.py`, `batch_stop.py` (its chance of reaching the target ignores the rule's own stops; superseded by `d2_stop_rule.py` and kept).
- Draft 2: `d2_run_cost.py` (the run on this set; checks against ADR-0034 section 13.1 printed first), `d2_sizing_items.py` (sizing at 50, 100 and 300 items per cluster; writes `d2_sizing_items.json`), `d2_robust_items.py`, `d2_stop_rule.py` (exact), each with its `.out.txt` and an empty `.err.txt`.
- Review 1: `review1/REVIEW.md` and `SHA256SUMS.txt`; the reviewer's scripts and outputs are at `experiments/_scratch/p11_procedure_set_review1_20261130/deliver/scripts/` in the main checkout and were read for the figures printed here as his.

Models: draft 1 and draft 2 by Claude Fable 5.2 (`claude-fable-5-2`); review 1 by Claude Opus 5.5, by its own header. No task was delegated in drafting or revising.

## 13. Review 1: what was done with each finding

| Finding | What it asked | What draft 2 does | Where |
|---|---|---|---|
| R1 | Every "Attainable" qualified by its three conditions | Each verdict reads "attainable on paper, only if" with the three conditions; they are defined above the table | First page |
| R2 | Name the cause of the ceiling; more seeds lower it; correct "only in the limit"; add the seed table; state d | The every-cell condition named with Φ(2)⁵ = 0.891; the reviewer's seed table printed as his; the correction to 145 / 299 / 1,075; d stated; 28 / 62 / 223 used | First page point 2; section 2.2 |
| R3 | 0.956 per test is not the approved rule | Said on the first page and in section 1; every later use reads "the translated 0.956" | First page; sections 1, 2, 4, 10 |
| R4 | Cost the P11 run on the set; size at the items that fit | Recomputed from ADR-0034 section 13.1 (173.7 / 77.3 / 53.2 h, beside the reviewer's 159.1 / 72.5 / 50.8); the first page and section 2.1 redone at 50 and 100 items | First page; sections 2.1, 4.1, 4.3, 8 |
| R5 | Yield in groups; 0.69 not 0.92; the stop rule counts groups; justify or replace 0.40 | 0.079 in groups, no evaluation above 0.20, about 3 % single-pass; both of draft 1's ranges withdrawn; the rule counts groups; 0.40 replaced by a measured upper bound; exact probabilities | First page point 4; sections 3, 4.1, 7.5 |
| R6 | Single rules per shape; (b) equals (c) for four or more options; a code check of rule 7 | All three written in | Sections 6 (rule 7), 7.2; decisions 9, 10 |
| R7 | Two screen auditors with agreement; a hashed similarity list; the diagnostic with its power; a jackknife print; "unrelated is not independent" on the first page | Rule 11 amended, rule 15 added; first-page point 5 and condition 1 | Sections 2.3, 6, 7.3, 8; decisions 7, 25 |
| R8 | Show retention at 0.05 beside 0.03; list the margin as his | A first-page row and point 3, as information; decision 3, PENDING LEAD REVIEW, with no recommendation of a wider margin; "which he has refused" removed | First page; section 10 B |
| R9 | Complete section 10 | The supply test (part A); the seed levers with cost (part C); items per cluster and run cost (4); the margin (3); the stop rule's unit (17); the seed block (19); the odd-N rule (24); the second auditor and the diagnostic (7, 25); a consequence for "do not build" in terms of his priority (1 (c)) | Section 10 |
| The reviewer's supply test (O2) | A cheap test before any stage-0 code | Specified in full as stage −1 and recommended as the only first step | Section 0 |
| N1 | State d | Stated | First page; section 2 |
| N2 | 250 is a grid artefact | 223 used; the new script searches every integer | Sections 2.1, 2.2 |
| N3 | The audit's 13-cluster figure had no lineage noise | Wording corrected; the item-count explanation given | Section 2.3 |
| N4 | Held-out groups: 12, not 14 | Settled as 12 | Section 3 |
| N5 | The 0.17 is the one-cell figure | Both figures given | First page point 5; section 2.3 |
| N6 | Held-out effects may be smaller | Said in the table, in section 2.3 and in section 8 | — |
| N7 | Five drops are not rescued; 82 % is an upper bound | Said | Section 3 |
| N8 | Seed block; renderings of M0 items | Section 5 rewritten; decision 19 | Section 5 |
| N9 | Uncounted assignments need an auditor | Written into section 7.2 and decision 11 | Section 7.2 |

**Not applied, or applied in part.** The reviewer's step of a third context judging accepted descriptions against each other is not in the supply test: the brief asks for two auditors and their agreement, and the drafter did not add a third. The reviewer suggested estimating the diagnostic's interaction spread from M0's set-B development scores before PS1 is written; those scores do not exist yet, so the text prints the whole power range until they do. Everything else is applied.

Astra review: NOT_PERFORMED
