# ADR-0034 — P11-S1: does a frozen pretrained backbone with an expandable, sparsely read memory retain and gain capabilities better than adapters, dense training or plain look-up?

> **SUMMARY — READ THIS FIRST. Draft 11. DRAFT — NOT APPROVED. Nothing in it has been run, and no number in it is a result.**
>
> **What P11-S1 is.** One small pretrained student (`Qwen/Qwen2.5-0.5B-Instruct`), kept frozen, with a memory that grows by blocks, is taught two things one after the other: 2,048 invented facts, and one procedure from M0's private sets. The same teaching goes to adapters of the same size, to dense training of the same backbone and to plain look-up. The untouched backbone is the reference. Under the 6-day bound the larger dense model is most likely not tested.
>
> **What it can establish at M0's registered counts (CONFIRMATORY; for this one student; in the one teaching order that is run).**
> 1. Whether each system learns the invented facts well enough to answer them in question forms never used in teaching, and whether the hybrid is ahead of, level with (within ±0.05) or behind each alternative on that one part.
> 2. If the draw teaches the facts first: whether that recall is kept after the procedure is taught (margin 0.05).
> 3. Whether each system's score on each of three public sets (L1, K1, K2) stays within 0.03 of the untouched backbone. **This test is UNDERPOWERED at 0.03**: with no true change it passes in about 74 to 86 cases in 100 per set if seeds differ as planned and about 35 to 40 if they differ twice as much. An INCONCLUSIVE there is not evidence of harm, nor of its absence.
>
> These are statements about single parts. **No line label ("hybrid ahead of the adapters", "no advantage shown", and so on) and no study summary is confirmatory.**
>
> **What it cannot establish, whatever comes out.**
> - **Capability parity** with any reference model. It is not tested.
> - **Generalisation to unseen procedures.** The procedure's gain is measured on new items of the taught clusters. The held-out clusters are **not scored in this study** (your lean on H14); they are kept untouched for a later, adequately powered experiment.
> - **Successful modular acquisition and retention of a procedure.** That needs the readings on the procedure and on the private retention part, and both are exploratory.
> - **"Hybrid ahead of" or "level with" an alternative, as a line label. These labels cannot be reached at all in draft 11.** They need the hybrid's retention to read HOLDS on a private part. The approved addendum to ADR-0033 (section 6) forbids P11 to take a NO HARM reading on a private part whose margin M0 reads NOT EVALUABLE, so draft 11 does not take one. Every line then reads INCONCLUSIVE, HYBRID BEHIND (GAIN) or NEITHER RETAINS. Nothing has been built to make a favourable label reachable.
> - Anything about the larger dense network under a 6-day bound, about efficiency, SSD, two teachers or other sizes.
>
> **What is EXPLORATORY** (printed in a block of its own, never beside the confirmatory readings, each with the words "NOT A CONFIRMED RESULT"): everything on the procedure (acquired or not; hybrid against each alternative); retention of the procedure when it is taught first; backbone retention on the private part; every line label; the study summary built from the lines. Reasons, from the independent audit of 2026-11-30: 8 or 13 clusters, all inside one group of near-related procedures; the interval treats them as independent, which is an untested assumption; where an effect sits in one or two clusters the error rate is above 0.05 (up to 0.12 at the 8 teaching clusters of R2 or M1 and 0.06 at the 13 of C1; up to 0.30 at 3 to 5 clusters). Under the strictest count, one group, no interval exists.
>
> **What is DESCRIPTIVE** (no bound, in no label): learned composition, the monitored parts, per-cluster tables, matched-time readings.
>
> **What it costs — PROVISIONAL; nothing is measured for these models.** No download beyond M0's set. The registered run at assumed central rates: about 52 charged hours (54 with the small composition block), which the 6-day bound admits. Not scoring the held-out clusters saves about 4.4 hours; the saving is not spent on anything. The room is still thin: if every rate is about 11 % slower than assumed the composition block is dropped, at about 15 % the training length is halved, and beyond about 26 % nothing runs (NOT RUN). An earlier study's registered training ran 1.57 times its projection. Work before the freeze: about 37 hours (18 to 92), under its own cap of 72. No cap or bound is raised.
>
> **What must exist before approval of the registered run can be asked for:** an independent review of draft 11; your decisions of section 17, **recorded before M0 produces any model score**; M0's records P11-S1 depends on; and the measured rehearsals, which replace every assumed rate. Section 17.3 lists them.
>
> **Your decisions** are in section 17: what you directed on 2026-11-30 (recorded as directed, provisional where you said provisional) and what is still open. Three open items are departures from approved rules. Each is named as leaning toward a pass, and each has "decline" as an option.

**Status: DRAFT — NOT APPROVED. Draft 11. Draft 1 (commit `30214b5c`) had Review 1 (APPROVABLE AFTER FIXES, 6 blocking and 18 required defects). Draft 2 (commit `63989e3e`) had Review 2 (APPROVABLE AFTER FIXES; Review 1's blocking defects fixed; 2 new blocking, 7 required). Draft 3 (commit `29748d2f`) had Review 3 (APPROVABLE AFTER FIXES; no blocking defect; 4 required). Draft 4 (commit `2303da16`) was implemented on a toy model (branch `claude/p11-s1-impl`, commit `8e9d72d2`), and the implementer returned 19 items needing a ruling. Draft 5 (commit `40d73ad9`) settled them in the text (section 18.4). Draft 6 (commit `529df76b`) corrected the definition of charged time. Draft 7 (commit `1e1b2a5c`) applied the nine specification changes of implementation audit 2 (section 18.5). Draft 8 (commit `5e82b528`) applied those of implementation audit 4 (section 18.6). Draft 9 (commit `57150230`) applied the seven of the closing implementation audit (section 18.7). Draft 10 (commit `ec6cd9ae`) revised the specification against M0's registered sets, carried in the teaching ban of ADR-0033 addendum 1 and learned composition from ADR-0036 (section 18.8). It had one independent review (`docs/reviews/adr-0034-p11-s1-2026-11-23/draft10_review1/REVIEW.md`: APPROVABLE AFTER REQUIRED CHANGES; 2 blocking, 12 required, 15 notes) and one independent statistical justification and cost audit (`docs/reviews/adr-0034-p11-s1-2026-11-23/draft10_statistics_and_cost_audit/`: 1 blocking, 12 required, 12 notes). **Draft 11, this draft, applies both documents and the human lead's direction of 2026-11-30 (sections 0, 1A, 4.9, 9.7, 13, 17 and 18.9). It has not been reviewed.** Nothing in this document authorises a download, a package install, a load of a real model, a rehearsal, a freeze, a run or a decision.**

- Date: 2026-11-23 (Panama time). Drafts 1 to 9 by the `arbor-lead` subagent (Claude Fable 5.2, `claude-fable-5-2`, from session metadata) on the scientific lead's briefs. Reviews 1 to 3 by the `arbor-auditor` subagent (Claude Opus 5.5, `claude-opus-5-5`, as their own headers state): `experiments/_scratch/reviews_20261123/REVIEW_ADR0034_1.md`, `REVIEW_ADR0034_2.md` and `REVIEW_ADR0034_3.md` in the consolidation worktree. The drafter delegated nothing, read records only, and ran no model, test, download or heavy computation. Branch `claude/p11-s1-spec`, cut from `origin/main` at `b6a73837`. Draft 10: 2026-11-27 to 2026-11-30, by the `arbor-lead` subagent (Claude Fable 5.2, `claude-fable-5-2`, from session metadata) on the coordinating lead's brief; it delegated nothing, read specifications and committed records only (M0's item-side records among them), and ran no model, test, download or training. Its review and its audit are by `arbor-auditor` contexts (Claude Opus 5.5, `claude-opus-5-5`, as their own headers state). **Draft 11: 2026-11-30, by the `arbor-lead` subagent (Claude Fable 5.2, `claude-fable-5-2`, from session metadata) on the coordinating lead's brief.** It delegated nothing; read specifications, reviews and committed records only (M0's item-side records among them, read-only, to recount the part-B groups); ran no model, test, download or training; opened no sealed value of any study; and did the arithmetic of section 13 with a standard-library script kept in scratch and not committed (`experiments/_scratch/p11_s1_draft11_20261130/cost11.py` in the main checkout).
- `SPEC: PENDING ASTRA REVIEW`. `Astra review: NOT_PERFORMED`. Claude review is not Astra review.
- ArborLM is unproven research. This document claims no result. P1 to P10-I, M0 (ADR-0033, and its addendum 1 as approved on 2026-11-26) and ADR-0032, with their thresholds, labels, records and rulings, stand exactly as recorded. No existing ADR, code, config or result is edited.
- Marks: **[V-n1]** a figure from `docs/reviews/adr-0032-model-level-2026-11-20/LITERATURE_NOTE_1.md` through ADR-0033, not re-read at its source; **[D] UNVERIFIED** from the drafter's or the reviewer's memory; **[E]** an estimate; **[SV]** read at its source by M0's source-level verification of 2026-11-30 (`docs/reviews/adr-0033-m0-2026-11-20/source_verification_2026-11-30/SOURCE_VERIFICATION.md` on `claude/m0-impl`; a Claude reading of published files, nothing loaded). None is a fact of this specification until measured on the loaded model.
- **[KNOWN].** No pretrained model has been loaded, trained or scored for this study. No rule below was written after seeing a score of any arm. Drafts 10 and 11 were written with M0's item-side records in view (clusters, lineages, parts) and with no score of any model on any item: "observed before: yes (item-side measurements only)".
- Section 0 says what draft 11 changed. Section 18 maps every finding of every review to the change made; 18.9 has the response tables for the review and the audit of draft 10. The human lead's words are recorded in `docs/reviews/adr-0034-p11-s1-2026-11-23/HUMAN_LEAD_WORDS.md`; his words on M0 and on this specification are in `docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_9.md` to `_18.md` on `claude/m0-impl` (**`_17.md` and `_18.md`, of 2026-11-30, direct this draft**), and on learned composition in `docs/reviews/adr-0036-p10-i-s2-d1-2026-11-25/HUMAN_LEAD_WORDS_2.md` on `claude/p10-i-s2-d1`.

## 0. What changed from draft 10

Draft 11 was written on 2026-11-30 for three reasons: the human lead's direction of that day on draft 10 (`HUMAN_LEAD_WORDS_17.md`, `_18.md`); the independent review of draft 10; and the independent statistical justification and cost audit he asked for. **No threshold, margin, cap, bound, seed rule, tier, refusal or non-claim of draft 10 is weakened or removed, with two exceptions. Both come from his direction, both take effect only if the decision record carries them, and both are listed as his to confirm with the departure named:** for the procedure's gain part, the freeze refusal of guard G-POWER is replaced by printed figures (H10, gain side; section 17.2, item 1); and for the public retention parts, draft 9's declaration of NOT EVALUABLE (UNDERPOWERED) is replaced by the registered bound with its power printed (H22 (a); section 17.2, item 3). **No registered number of any approved ADR is changed.** Guards, refusals and non-claims are added. Section 18.9 gives each change with its reason and the response tables.

**The changes in substance.**

1. **Evidence classes (section 1A).** Every reading, relation, line label and summary carries CONFIRMATORY, EXPLORATORY or DESCRIPTIVE, assigned by code from a rule written here. Every reading that rests on a private part is EXPLORATORY. The report has a confirmatory block and a separate exploratory one.
2. **H10 is split.** Gain side: as he directed, the procedure's gain part is read by the registered bound, with its power and its error rates printed; every such reading is EXPLORATORY. Retention side: **not taken**. On a private part a retention reading can be FAILS or INCONCLUSIVE and never HOLDS. So no arm's retention status is HOLDS and **no line can read HYBRID AHEAD or NO ADVANTAGE SHOWN (LEVEL)** (sections 9.3, 9.4, 10.3).
3. **The held-out clusters are not scored** (his lean on H14). P-out, its suffix, its float32 scoring, its cost and its guard exceptions are removed. The teaching ban and guard G-PARTB stay, and G-PARTB is stricter: no P11-S1 stage opens any part-B item or score.
4. **The decisions are recorded before M0 produces any model score**, and the freeze checks the commit order (requirement 17, guard G-ORDER).
5. **The precision rule** he set on 2026-11-30 (section 4.9), with a load-time gate on the loaded tensors (guard G-DTYPE).
6. **Independence between clusters**: the audit's structure facts and simulation results are carried in, and a dependence diagnostic is registered with its limits (section 9.7).
7. **Facts and arithmetic corrected**: two facts of section 6A; the LEVEL row and the retention row of section 9.5; the family-wise figure; the total before the freeze.
8. **Guards G-BAN and G-PARTB made mechanical** (section 6B), and "part A" written at every selection input.
9. **Cost restated as provisional** (section 13): measured against assumed, row by row; low, central and high cases; the margins.
10. **Learned composition**: descriptive and exploratory by his direction; it cannot consume the registered run's caps while running (requirement 16, guard G-COMP).
11. **The model list is decided** (set B, four models; section 3) and leaves section 17. Section 17 is rewritten.

**Sections touched, exactly:**

| Section | What changed |
|---|---|
| Top of the document | The one-page summary replaces the box "For the human lead"; status, authorship and marks |
| **0** | Replaced by this section (draft 10's section 0 is in the file at `ec6cd9ae`; its content is in section 18.8) |
| 1 | The two senses of "held-out"; the fixed line; the non-claims; what the study can support |
| **1A (new)** | Evidence classes |
| 2 | The decisions of 2026-11-30; the two departures from ADR-0032's power rule named |
| 3 | Rewritten: set B with four models, pinned revisions, M0's package file of record |
| 4.2, 4.8 | Two marks: the dimensions are read at the source |
| 4.10 (row 19) | The float32 keys |
| **4.9** | Rewritten: the precision rule, the per-component table, the load-time gate |
| 4A | Standing as directed; P-out removed; evidence class; what the readings can reach; the cost rule at run time; the cost table |
| 5 | The choice of P: part A written out; "evaluable" read as H11 (b); R1 not a candidate (H13 (b)); what the choice rests on |
| 6.1, 6.2, 6.4 | P-out removed; part A written out; the order of choice and exclusion; distances to the taught clusters; the added demand on the other evaluations |
| 6A | Two facts corrected; the structure of the borderline group; the tables without P-out; evidence classes |
| 6B | Rules B1 to B5 and both guards rewritten |
| 7 | Two seeds named inside the block already asked for |
| 8.1, 8.2 | One printed check per evaluation; the base calibration items |
| 9.1, 9.3, 9.4 | Arm R against arm 0; retention on a private part; RETENTION NOT CHALLENGED binding (H21 (b)); what the relations can reach |
| 9.5 | Rewritten: corrected figures, with whose they are; the freeze rule |
| **9.7 (new)** | Small-cluster inference, independence, and the registered diagnostic |
| 10, 10.2 to 10.5 | The evidence-class field; flags of line H; which labels are reachable; the two blocks of the summary; the wording on every exploratory reading; the P-out suffix removed |
| 10A | Rewritten to the state after his direction |
| 11 (items 4, 16 to 18), 11.1, 11.2 | The composition clause of the precedence stated; three requirements added; four guards added (29 rows); G-POWER, G-BAN, G-PARTB and G-LINE restated |
| 12.1, 12.2, 12.3 | The state of 2026-11-30; "Changes since draft 10" for the implementer; what the study waits for |
| 13 | Rewritten: provisional cost |
| 14, 15 | Stage rows S1-b0, F and Decision 2; two files |
| 16 | Limits restated |
| 17 | Rewritten |
| 18 (title), 18.8 (corrections), **18.9 (new)** | Response tables and the list of changes |
| 19 | The approval record |

**Not touched:** sections 4.1, 4.3 to 4.7, 4.10 except row 19, 6.3, 8.3, 8.4, 9.2, 9.6, 10.1, the tables of 10.3 and 10.4, requirements 1 to 3 and 5 to 15 of section 11, and sections 18.1 to 18.7.

**Observed before writing:** M0's item-side records (the map, the partition, the status and registration records), the review and the audit of draft 10 (synthetic data and item-side records only), and M0's source verification and package record (published files; tiny random models in a smoke check). No model has scored any M0 item, and no P11-S1 score exists. "Observed before: yes (item-side measurements only)" applies to every choice in this draft.

## 1. Question, readings, verdict lines and non-claims

**Direction (the human lead, 2026-11-23, verbatim).** "my preference for ArborML is not flat versus dense. It's a hybrid: a capable dense pretrained backbone, complemented by an expandable trainable memory system that retrieves only what is needed. The unresolved scientific question is whether that combination can retain and gain capabilities better than simply training a larger dense network or using conventional adapters."

**Question.** One pretrained student S₀ is taught one capability, then a second. On held-out items, scored with M0's harness:

1. **GAIN.** Does each system acquire each taught capability, and is the hybrid ahead of, level with or behind each alternative right after the capability is taught?
2. **RETENTION.** After the second capability is taught, does each system keep (a) the capability taught first and (b) what S₀ could already do on evaluations that were never taught? Is the hybrid's retention better than, level with or worse than each alternative's?

**"Held-out" has two senses, kept apart from draft 10 on.** Held-out *items* are new items of taught material: new question forms of taught facts, new items of the taught procedure clusters. The gain readings of the verdict lines are of this kind: in-distribution checks. Held-out *clusters* are M0's part B: never taught, and **not scored in this study** (sections 6.1 and 6B).

The two readings are computed separately for every arm and comparison. **Every reading is computed per teaching order and never pooled over orders.** No number or label combines a gain with a retention figure, and no average is taken over capabilities, evaluations, parts or orders for any label.

**Verdict lines, one per alternative**, each a label from the closed table of section 10: hybrid against the adapters (line A); against dense training of the same backbone (line D1); against the larger dense model (line D2); against plain look-up (line R). Line H states the hybrid's own readings. A study summary follows by a fixed rule. **At M0's registered counts every one of these lines and the summary built from them is EXPLORATORY, and no line can read HYBRID AHEAD or NO ADVANTAGE SHOWN (sections 1A and 10.3). The confirmatory readings are part-level and carry no line label.**

**Standing of the evidence.** Model-level in kind (a pretrained model, task evaluations) and limited in scope. Every label, table and summary carries directly above it:

> "P11-S1: one small pretrained student, two taught capabilities, development items only; comparison with conventional adaptation, not with the teachers; capability parity with the reference models is untested; no efficiency claim; no line label is confirmatory at M0's registered cluster counts. [Orders run: …] [Larger dense model: FULL LINE, REDUCED LINE (GAIN AND SEQUENTIAL RETENTION ONLY) or NOT TESTED (COST)] [Procedure: evaluation …, taught on n clusters of M0's teaching part; HELD-OUT CLUSTERS: NOT SCORED IN THIS STUDY]"

The first two bracketed fields are filled by the tier that ran, the third from M0's registration record; its last clause is fixed, because the held-out clusters are not scored (H14 (b)). When the larger dense model is NOT TESTED, the line continues: "the question 'better than a larger dense network' is not answered by this study."

**Non-claims, whatever the outcome.**

- **Not capability parity with any reference model.** Parity is not tested here, and at the registered counts P11-S1 cannot support a parity statement of any kind. None of ADR-0032's labels is printed. P11-S1 has its own.
- **Not a demonstration of modular capability acquisition and retention.** Every reading on the taught procedure and on the private retention part is exploratory; the confirmatory readings concern recall of invented facts under new question forms and backbone retention on three public sets, in one teaching order (new in draft 11).
- **Not generalisation to unseen procedures.** The procedure's gain is measured on new items of taught clusters; the held-out clusters are not scored (new in draft 11).
- **No line label and no study summary is a confirmed result.** Each is EXPLORATORY at M0's registered counts and is printed as such (new in draft 11).
- **A private reading settles nothing in either direction.** No private retention reading can be HOLDS; a BEHIND or FAILS on a private part is not a confirmed deficit; an INCONCLUSIVE is not evidence of harm or of its absence (new in draft 11).
- Not efficiency. Rows read, parameters, bytes and seconds are budget and cost records. Logical counts support no efficiency statement; seconds on a shared machine support no throughput claim.
- Not two-teacher transfer; not scale; not code writing (C1 is code tracing).
- Not generalisation to other procedures. Every private reading rests on 4 to 13 clusters of M0's teaching part, all in one group of near-related procedures (sections 6A and 9.7). ADR-0033 addendum 1, section 6, says what P11 may not take from the private sets; P11-S1 takes none of it, a NO HARM reading on a private part included (section 9.3).
- Not discovery of which capability an input needs: the two taught capabilities' inputs are easy to tell apart (section 4A).
- Not a verdict on memories in general, nor on the hybrid idea in general. The hybrid here is one plain design (section 4.2), given no more design effort than its alternatives. A negative label speaks about this design.
- No outcome is reported as an achievement.

## 1A. Evidence classes (new in draft 11; fixed here, before any score)

**Why.** The independent audit of draft 10 found that the registered bound, on the 4 to 13 clusters of a private part, keeps its error rate only if cluster effects are normal and independent, that neither can be verified, and that every line label of this study rests on a private part (section 9.7). The human lead's conditions 4 and 5 of 2026-11-30 require underpowered findings to be labelled, exploratory evidence to be kept apart from confirmatory results, and no report of capability parity, of generalisation to unseen procedures or of successful modularity from results that cannot support it.

**The field.** Every part reading, relation, line label, flag-bearing line and summary record has a required field `evidence_class` with exactly one of three values. It is computed by the analysis code from the rule below and never passed in by a caller. A record without it is refused when written and when read (guard G-CLASS, section 11.1).

**The rule, in this order.**

1. **DESCRIPTIVE** if the reading is on the closed list of descriptive readings: the monitored private parts; every per-cluster, per-lineage and per-family table; the matched-time readings (section 4.8); the items of shared clusters (section 6.2); the private retention part restricted to clusters at distance 2 or more from the taught ones (section 6.2); the descriptive arms of section 4.7; the composition diagnostics and every composition reading in which a comparator has one seed (section 4A); the controls of section 9.6. A descriptive reading has no bound that enters anything and is in no label.
2. Otherwise **EXPLORATORY** if any input of the reading is a private part, or is itself EXPLORATORY. A private part is any set of items from M0's private generators R1, R2, M1 or C1. This covers: every reading on P-in (ACQUIRED, AHEAD, LEVEL, BEHIND, and arm R against arm 0); RET-SEQ when the procedure is taught first; the gated private RET-BASE part; the retention status of every arm, because it includes that part; the gain relation G(C), because it includes P-in; the retention relation Rt(C); **every line label of section 10.3 and every summary row of section 10.4 that is built from the lines**; LOOK-UP SUFFICES (P); and every composition reading with five paired cells (the human lead's direction: composition is never confirmatory, whatever part it is read on). Unfavourable readings are EXPLORATORY in the same way as favourable ones: FAILS and BEHIND on a private part are not confirmed deficits.
3. Otherwise **CONFIRMATORY**. At the registered counts that is: ACQUIRED for the facts, per arm; the hybrid against each alternative on F-para (AHEAD, LEVEL WITHIN ±0.05, BEHIND, INCONCLUSIVE, NEITHER ACQUIRED); RET-SEQ when the facts are taught first; RET-BASE on each of L1, K1 and K2, per arm. Each is confirmatory **for this student, for these invented facts or that public set, in the one teaching order run**, and for nothing wider.

**UNDERPOWERED AT THE REGISTERED MARGIN.** A confirmatory reading carries this second field when the power printed for it at the freeze (section 9.5) is below what the power rule asks: 0.8 for a single gain test, and 1 − 0.2/5 = 0.96 per test for a retention test that would enter the five-test conjunction. From the audit's figures this will be the case for RET-BASE on L1, K1 and K2 at δ_e = 0.03. It is decided at the freeze from the registered simulation, before any registered score, and is never removed afterwards.

**What is printed.**

- **Two blocks, never mixed.** The report's first block is headed

  > "CONFIRMATORY READINGS (ITEM-LEVEL UNITS): INVENTED FACTS AND THE PUBLIC SETS L1, K1, K2 ONLY, IN THE ORDER RUN, FOR THIS STUDENT. NO LINE LABEL IS CONFIRMATORY AT M0'S REGISTERED CLUSTER COUNTS."

  It holds the part readings of rule 3, arm by arm and part by part, and nothing else: no line label, no retention status, no relation over parts, no summary label. The second block is headed "EXPLORATORY READINGS — NOT CONFIRMED RESULTS" and holds everything of rule 2, the line labels and the study summary included. Descriptive tables follow under their own heading.
- **On every EXPLORATORY reading, relation, line and summary**, as part of the label's own text:

  > "EXPLORATORY — RESTS ON n CLUSTERS OF EVALUATION e (t ON k DEGREES OF FREEDOM), ALL IN ONE BORDERLINE GROUP OF THE MAP OF RECORD. THE INTERVAL TREATS THE CLUSTERS AS INDEPENDENT AND THEIR EFFECTS AS NORMAL; NEITHER IS VERIFIED, AND WHERE AN EFFECT IS CONCENTRATED IN ONE OR TWO CLUSTERS THE ERROR RATE IS ABOVE 0.05 (UP TO x AT THIS COUNT). STRICTEST COUNT: ONE BORDERLINE GROUP; NO INTERVAL EXISTS UNDER IT; THE INTERVAL SHOWN TREATS THE n CLUSTERS AS INDEPENDENT. UNDERPOWERED AT THE REGISTERED CLUSTER COUNT. NOT A CONFIRMED RESULT."

  x is the figure the registered error simulation prints for that part at τ = 0.10 (section 9.7; the audit's figures are 0.22 for R1's teaching part, 0.11 to 0.12 for R2's and M1's, 0.06 for C1's). A label that rests on several private parts names each.
- **On a confirmatory reading with the second field:**

  > "CONFIRMATORY TEST, UNDERPOWERED AT THE REGISTERED MARGIN: PLANNED POWER p AT NO TRUE CHANGE (MARGIN 0.03; SEED SPREAD 0.015 ASSUMED, NOT MEASURED). AN INCONCLUSIVE READING IS NOT EVIDENCE OF HARM OR OF ITS ABSENCE."

- **No favourable label is ever printed as confirmatory when a reading it rests on is exploratory.** The class of a derived record is the weakest class among its inputs, and guard G-CLASS refuses any other value. At the registered counts this leaves no favourable line label or summary to print in the confirmatory block: that block prints the sentence of its heading instead. In the exploratory block a line label or summary is printed only inside the exploratory wording above. The report's first page, and any summary of the study written by anyone, begins with the confirmatory block's heading sentence and never with a line label.

**What P11-S1 can support, exactly.** Part-level statements, for this student and the one order run: (a) whether each system acquired recall of the invented facts under question forms not used in teaching, and how the hybrid compares with each alternative on that part; (b) when the facts are taught first, whether that recall is retained after the procedure is taught; (c) whether each system's score on L1, K1 and K2 stays inside the margin of 0.03, read by an underpowered test. Beyond that it gives exploratory indications on one taught procedure, which may be used to design a later, adequately powered experiment and for nothing else.

## 2. What binds this specification, and how P11-S1 stands beside the M ladder

- ADR-0032 section E2: the two levels of evidence, the margin rule, the power rule, the label structure, the order of the M ladder. **Two places in this draft set its power rule aside for named parts, as the human lead directed or provisionally favours, and each is his to confirm with the departure named (section 17.2, items 1 and 3). It is set aside nowhere else, and not for the private retention part.** Its retention rule is followed: retention is read "in every registered order", and with fewer than all orders "a registered subset is drawn by a registered seed before any score" and "the verdict is the conjunction over the orders run".
- ADR-0033 (M0) as approved, **with its addendum 1 (approved by the human lead on 2026-11-26; `2c944302` on `claude/m0-spec`)**: the harness, the one-system rule, the splits and seals, the generators; **the cluster is the global cluster of the map of record**, a set of lineages that are one procedure (addendum sections 1 and 3); a private part is one stratum; the standard error is the CR1 form with a t quantile on G − 1 degrees of freedom; no minimum G; the partition into the teaching part A and the held-out part B is by cluster, for the four private evaluations at once; **the teaching ban** (addendum section 3 item 3; section 6B here); **no choice of P11's teaching design on part-B development readings** (addendum section 13 item 15); and what P11 may and may not take from the private sets (addendum section 6).
- The human lead's decisions on ADR-0033's open choices so far: choice 2, the five domains; choice 3 (a), margins fixed before any model scores an item, and on 2026-11-30 their value, **δ_e = 0.03 for every evaluation of the domain list** (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_16.md` on `claude/m0-impl`); choice 8 (2), a separate hash-pinned package file; choice 18 (b); lineages as strata (choice 19) not taken. **Choice 1, the model list, is decided: set B with four models (2026-11-30; section 3).**
- The human lead's direction of 2026-11-30 on draft 10 (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_17.md` on `claude/m0-impl`): the precision rule (section 4.9); H10 (b) on five conditions; his provisional choices and his lean on H14 (section 17.1); learned composition exploratory and descriptive with no increase of the compute budget; and no report of capability parity, of generalisation to unseen procedures or of successful modularity from results that cannot support it.
- The human lead's standing words: parity is mandatory and precedes efficiency; no average may hide a regression; frozen experiments are not modified and no unproven capability is assumed.

**Overlap with the M ladder.** P11-S1 covers ground ADR-0032 gives to rungs M1a, M1.5, M1b, M2 and M3, in one study and against conventional adaptation only. It replaces no rung and consumes none of M0's sealed items or reserved development items. Whether it stands beside the ladder (recommended) or is declared to be those rungs is matter L1 of section 17.

## 3. Models and loader

P11-S1 chooses no model. It uses the set the human lead chose for M0. **ADR-0033 choice 1 is decided (2026-11-30): set B with all four models** (`HUMAN_LEAD_WORDS_17.md` and `_18.md`; changelog rows 56 and 57). In his words it is "a practical decision for the initial modular-memory experiment, not a commitment to Qwen2.5 as ArborLM's final architecture"; replication on newer families would be its own study. The facts below are those of M0's source-level verification of 2026-11-30 [SV]: read from the published files at the pinned revisions, with no weight fetched and nothing loaded. They replace draft 10's figures from memory. **No model of the set has been downloaded, loaded or run.**

| Role in P11-S1 | Repository, and revision to pin (40 characters) | Parameters (from the file headers) | Allowlisted bytes (weights alone) | Stored dtype (file headers) | Licence (text read) |
|---|---|---|---|---|---|
| Student S₀ (arms 0, H, A, D1, R) | `Qwen/Qwen2.5-0.5B-Instruct` at `7ae557604adf67be50417f59c2c2f167def9a775` | 494,032,768 | 999,597,690 (988,097,824) | BF16, 290 of 290 tensors | Apache-2.0 |
| Larger dense model (arm D2, arm 0-big): M0's sibling | `Qwen/Qwen2.5-1.5B-Instruct` at `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` | 1,543,714,304 | 3,098,967,011 (3,087,467,144) | BF16, 338 of 338 | Apache-2.0 |
| Teacher, source of the procedure's worked answers | `Qwen/Qwen2.5-7B-Instruct` at `a09a35458c702b33eeacc393d103063234e8bc28` | 7,615,616,512 | 15,242,799,511 (15,231,271,888) | BF16, 339 of 339 | Apache-2.0 |
| Not run by P11-S1. In M0's set as the second teacher; its M0 part-A development record enters the diagnostic of section 9.7 and nothing else here | `zai-org/GLM-4-9B-0414` at `645b8482494e31b6b752272bf7f7f273ef0f3caf` | 9,400,279,040 | 18,820,636,265 (18,800,618,456) | BF16, 523 of 523 | MIT |
| **Bytes of M0's set that P11-S1 loads (the three Qwen models)** | | | **19,341,364,212 (19.34 GB); weights alone 19,306,836,856 (19.31 GB, draft 10's figure)** | | |

Read at the source [SV] and used below: S₀ has hidden width 896, 24 blocks, 14 attention heads and 2 key-value heads, intermediate width 4,864, vocabulary 151,936, and input and output embeddings tied; the sibling has width 1,536, 28 blocks, 12 heads and 2 key-value heads. The teacher's configuration states a vocabulary of 152,064 and untied embeddings; the three Qwen repositories have the same tokenizer files. A BF16 header is a statement about the published file. **It is not the verification from loaded tensors that the human lead requires**; that is the load-time gate of section 4.9.

**Downloads.** None by P11-S1. The four models are fetched by M0's stage D0b, inside M0's ledger and ceiling, and P11-S1 loads three of them from M0's store by hash. Draft 10's decision H6 (which set, and fetching ahead) is gone: the set is chosen and M0 fetches it.

**Loader.** The locked environment holds `torch==2.8.0` and `psutil==7.0.0` only. P11-S1 proposes **no amendment** to `uv.lock` or `pyproject.toml`. It uses M0's route: by ADR-0033 choice 8 (2), decided on 2026-11-27, the models are run from a separate hash-pinned package file. **M0's package file of record** is `studies/m0/requirements-m0-v2.txt` on `claude/m0-impl` (SHA-256 `250e0b09003b11b51c75aab8c74f080fa8918a6f34752e4049a6de346295489c`; `studies/m0/D0A_RECORD_v2.md`, the implementer's own record of stage D0a, attempt 2, not an independent review): `transformers` 4.57.1, `tokenizers` 0.22.1, `safetensors` 0.6.2, `huggingface-hub` 0.35.3 and `numpy` 2.3.3 beside the locked `torch` 2.8.0, 25 packages in all, with the lock untouched. That record reports the built-in classes `Qwen2ForCausalLM` and `Glm4ForCausalLM` importable, and bfloat16 on MPS exercised on tiny random models only. It is a smoke check of an environment, not M0's load gate. M0 only scores, and P11-S1 trains through the model; whether its training runs in that same pinned environment is decision H16. Whatever the answer, P11-S1 adds its own **loader gate G-LOAD**, run on the real student before any training:

1. *Gradient check.* On the toy model (float64) every trainable module's autograd gradient is compared with central finite differences; on the real student (float32) the same for 16 registered parameters of each trained arm. Relative tolerance 1e-4 (toy) and 1e-2 (real).
2. *Tokens.* The training path uses no tokenizer at run time. Every prompt, teaching text and look-up prompt is tokenised once, in M0's one-off library step, and stored as hashed ids; the check is that M0's tokenisation record covers every stored sequence. The one-off step uses the library of the pinned package file.
3. *Forward equivalence* is M0's own gate and is cited by hash.

A failure of G-LOAD is **ENGINEERING STOP (LOADER)**, before any score. The precision of what was loaded is checked by its own gate, G-DTYPE (section 4.9).

## 4. Arms

Every trained arm gets the same teaching material, updates, batch, optimiser, stay-as-you-were term (section 6.3), calibration budget (section 8) and numeric precision rule (section 4.9).

### 4.1 Arm 0 — the untouched backbone

S₀ as M0 measures it. The untouched sibling is arm 0-big.

### 4.2 Arm H — the hybrid (the system under test)

The backbone is frozen bit for bit. One read site: after block L of the student, at every token position.

**A memory block.** Teaching step j adds block j:

- N rows, each a key k ∈ R^64 and a value V ∈ R^d (d the student's width; 896 for set B [SV]);
- a query head q_j(h) = W_j·h + b_j from the hidden state h at the read site;
- a no-read score c_j, one learned number;
- a gate g_j, one number, initial value exactly 0.

**Read, per block.** In block j the score of row s is cos(q_j(h), k_s). The 8 largest scores of that block are selected, ties to the lowest row index within the block, **on every device**: the selection is by a stable rule written in the study's code, not by a library call whose tie order may differ between CPU and GPU (gate G-ATT (e)). Weights are a softmax at temperature 0.2 over those 8 scores and the block's own no-read score, whose value is the zero vector. The block's read is r_j = Σ w_s·V_s. **The total read is Σ_j g_j·r_j, added to the output of block L.**

**When a block is read.** A block is read if and only if it is being trained or its gate is not exactly zero. So **a block being trained is always read**, also at gate 0, and its gate receives the gradient ⟨∂L/∂output, r_j⟩; if it were skipped at gate 0 that gradient would be zero and the block could never start to learn. A frozen block whose gate is exactly zero is skipped in every mode: it adds an exact zero and needs no gradient. At inference nothing is being trained, so every zero-gate block is skipped.

**Growth.** Step 2 appends block 2. Block 1 (keys, values, head, no-read score, gate) is frozen bit for bit. Each block has its own top-8, its own softmax and its own gate, so **appending a block with gate 0 changes nothing**:

- *at inference* the model's logits equal the step-1 model's **bit for bit** (the new block is skipped);
- *in training mode* the new block is computed and its read multiplied by 0. For a finite read that product is an exact zero, and adding it leaves every value unchanged as a number; the only bit that can differ is the sign of an element that was itself an exact zero. "Identical" in training mode means that: equal under numeric comparison at every element, with no tolerance.

Both are checked by gate G-ATT (section 11.1), with a third check that **at gate 0 the gate's gradient is finite and not zero**. Block 1's read stays the same for every input for ever. Retention is still empirical: once trained, block 2 adds its own read on every input, including the first capability's.

**Abstention is soft.** The no-read entry lowers the weight of a block's rows; it does not switch the block off. A trained block adds some read at every token, and the scan over keys and the rows read grow in proportion to the number of blocks. This is weaker than "retrieves only what is needed", and is said on line H.

**Initialisation.** Keys: standard normal, seeded. Values: normal with standard deviation 0.02 (not zero: with both the gate and the values at zero no gradient would flow). Query head: W normal with standard deviation 1/√d, b = 0. No-read score 0. Gate 0.

**Sizes (proposed).** N = 4,096. Parameters per block: 4,096 × (896 + 64) + (896 × 64 + 64) + 1 + 1 = **3,989,570** (0.81 % of the student). Two blocks: 7,979,140. Rows read per position: 8 per block, 16 after step 2; printed as a logical count.

**Carried from earlier studies:** the flat key-value store with cosine keys, exact scan, top-8, temperature 0.2, addition to the residual stream, the zero gate, append-and-freeze (ADR-0017 section 5.1; ADR-0022 sections 5 and 6.3; ADR-0025 arm M-append).

**NEW and unproven, each a way this arm can fail:**

1. **Learned addresses on natural text.** The query comes from the model's own hidden state at every position; no address, marker, answer position or word code is supplied by rule. Earlier evidence does not cover it: P9-I's learned query interfaces collapsed onto 1 to 6 rows; P10-S0 and P10-I-S0 qualified addressing up to one fact per row on synthetic records of a 27,392-parameter byte model with the answer position given.
2. **The attachment itself** (width 896 against 32, tokens against bytes, a pretrained model).
3. **Per-block top-8, the no-read entry and per-block query heads.** Untested.
4. **Key width 64.**

**Design effort.** The hybrid has one read site, one head per block and no term against address collapse. Nothing is added to protect it; the pilot of section 8.3 exists to learn of a collapse cheaply. Whether to add a load-balancing term before the freeze is matter L5 of section 17.

**Oracle addresses are not part of arm H and carry no verdict** (section 4.7).

### 4.3 Arm A — conventional adapters with a learned selector

The baseline ADR-0032 section 4 names for sequential learning: one low-rank adapter per capability and a learned, not oracle, selector. Backbone frozen.

- **Adapters.** LoRA on the query and value projections of every block of S₀ (or on every linear layer; the structural option of section 8.1). Step j trains adapter j alone on capability j from the untouched student.
- **Selector: one head per adapter.** Head j is one linear unit (896 + 1 = 897 parameters) on the mean hidden state of the prompt **after block ⌊B/2⌋ of the untouched student: a site fixed here, not tuned and not the hybrid's calibrated site**. **It is trained on the kind of text it will see, questions.** Its positives are step j's teaching prompts rendered in M0's evaluation chat format (for facts, the teaching question forms of section 5). Its negatives are **the same WikiText-2 windows that train the hybrid's no-read entry** (section 6.3) and, at step 2, **step 1's teaching prompts (questions only, no answers), so that the two heads are trained against each other**. Head 1 is frozen after step 1. No head sees an evaluation item or a task label. At inference the adapter whose head scores highest is applied to the whole item if that score is above 0; otherwise no adapter is applied.
- **A stated advantage of arm A.** Training head 2 against step 1's prompts uses stored step-1 data, which the hybrid does not get. Draft 3 removed it; without it the heads are never on a common scale, and the baseline could fail through its router alone without anyone seeing it (Review 3, Q3). It is kept, it is prompts only, and every label of line A says "adapters routed with stored step-1 prompts".
- **Routing is measured, and a weak router is flagged.** In calibration and again in the registered run, routing accuracy is recorded without any training on the measured items: per capability, the share of gain-part items routed to their own adapter; and the share of base items routed to no adapter. **SELECTOR WEAK** is set if any of these shares is below **0.90**, in calibration or in the registered run (a number fixed here; the human lead's under H8). When it is set, every label of line A is followed by "(SELECTOR WEAK: routing accuracy …; THE ADAPTER BASELINE MAY BE UNDERSTATED)", and a line A that would read HYBRID AHEAD reads instead **INCONCLUSIVE (ADAPTER BASELINE WEAKLY ROUTED)** and is not counted as an advantage in the summary. The flag is a report: nothing is retuned after it is seen. The same holds for arm D2's heads and line D2.
- **A stated difference:** arm A routes once per item, the hybrid at every token. It is printed, with the selector's confusion table.
- **Why this variant carries line A.** Draft 1's always-on second adapter interferes by construction while the hybrid has a learned no-read; the hybrid could then win retention for a reason that is not its merit. The selector is the adapter's analogue of the no-read entry, and this baseline cannot forget except through selector errors. The always-on variant is a descriptive arm (section 4.7). Fixed here, before any observation.

### 4.4 Arm D1 — dense training of the same backbone (the parameter-matched dense alternative)

Full fine-tuning of S₀: every weight trainable, the same material and updates; step 2 continues from step 1's weights. It adds no parameter and may change all 494 million. A dense model with S₀'s parameters plus the memory's 8 million would in effect be this arm.

### 4.5 Arm D2 — the larger dense model (the compute-rich alternative)

M0's sibling (3.1 times S₀'s parameters in set B), taught the same material with the same updates through adapters and a selector as in arm A, sized by the same rule. Stated limits: this adapts a larger pretrained model; it does not train one from scratch, which one machine cannot do. Its pretraining may put it ahead on the procedure before any teaching; its readings are therefore taken against the untouched sibling (section 9.2).

**Full and reduced forms.** The full arm (Tier 1) is trained and scored like arm A. **The reduced arm (Tiers 2 and 3)** is trained in the drawn order with the same five seeds and the same U as the other arms, and is scored on F-para, P-in, RET-SEQ and the three public RET-BASE parts only. The worked private RET-BASE part is not scored for it. Its retention status is then printed **INCOMPLETE (PRIVATE PART NOT SCORED)**, and line D2 is built from its gain relation and RET-SEQ alone, labelled **GAIN AND SEQUENTIAL RETENTION ONLY** (section 10.3). **What the reduced line cannot show:** whether teaching disturbs the larger model's reasoning-type abilities; anything in the second order. In Tier 4 arm D2 is not trained and line D2 reads NOT TESTED (COST).

### 4.6 Arm R — plain look-up, nothing learned

The teaching texts are stored as they are. For an evaluation item, stored texts whose similarity to the item is at least θ are placed in S₀'s prompt before the question, most similar last. The retrieved text is filled in descending order of similarity from the texts at or above θ, ties broken by the lower item identifier, whole texts only, and **filling stops at the first text that would take the retrieved text above 1,024 tokens or the whole prompt above M0's prompt limit**: no later, shorter text is skipped to, and the budget is never padded with text below θ. **Below θ nothing is added and the prompt is arm 0's** (the analogue of the hybrid's no-read).

- Similarity rules: BM25 over words (k1 = 1.2, b = 0.75, the conventional strong lexical rule; draft 4 named plain TF-IDF); cosine of S₀'s mean hidden state after block ⌊B/2⌋ (a fixed site, the selector's; not the hybrid's calibrated site). No further model is downloaded. Stated limit: no trained dense retriever is compared; mean hidden states of a decoder are a weak embedding [D], and BM25 is expected to be the stronger rule on invented names. "At least θ" means similarity ≥ θ.
- **θ and the rule are fixed before any registered score.** For each rule, θ is the smallest similarity at which at most 1 % of **the same WikiText-2 windows that train the hybrid's no-read entry and the adapters' selector heads** retrieve anything. The three abstention mechanisms are thus set on the same unrelated text, and none is tuned on the retention evaluations' kind of prompt. The rule with the higher mean calibration score over the two capabilities at its θ is used. The 1 % rule may also block retrieval for the procedure; arm R's retrieval share on every part is printed.
- Retrieval is deterministic, so every R prompt is built and tokenised before the run. After step 2 one search runs over both capabilities' texts.

### 4.7 Descriptive arms (one seed; in no verdict line)

| Arm | What it is | Tier |
|---|---|---|
| H-oracle (facts only) | Arm H's block with the row for each fact supplied by rule from the entity name. Labelled on every line: "oracle-assisted (addresses supplied by rule); not learned addressing; diagnostic only" | Every tier (minutes of cost); also in the pilot |
| A-always | Both adapters applied on every item, no selector (draft 1's arm A) | Tier 1 |
| H-seq | One block continued on step 2, no growth | Tier 1 |
| A-seq | One adapter continued on step 2 | Tier 1 |
| A-replay | A-seq with a quarter of each step-2 batch drawn from step 1's material | Tier 1 |

### 4.8 What "equal" means

Recorded for every arm: **added stored parameters and bytes**; **training exposure** (teaching items, updates, batch) with measured training seconds beside it; **inference cost** (measured seconds per item, prompt tokens; rows and parameters read as logical counts only); **total stored bytes**.

| Line | Equalised (carries the verdict) | Not equalised, printed, and whom it favours |
|---|---|---|
| H against A | Added parameters by the rule below; exposure; calibration budget | Inference seconds: unknown direction, measured |
| H against D1 | Exposure; calibration budget | D1 trains about 124 times more parameters and needs more compute per update: favours D1. D1 stores a new full copy of the model per version: a cost of D1 |
| H against D2 | Exposure; calibration budget; added parameters by the rule below | D2 has 3.1 times the pretrained parameters and about three times the training and inference compute: favours D2 |
| H against R | The teaching material itself | R trains nothing; longer prompts; stores text: printed |

**The verdict equalisation is exposure**: the same teaching items and the same number of updates. A reading at matched measured training seconds is printed and is descriptive only.

**Parameter-match rule (computable, with the arithmetic).** For an arm with adapters, the target per adapter is T = one memory block's parameters minus its selector head's. Ranks are set by a fixed rule: (1) the largest uniform rank r whose total does not exceed T; (2) then, walking the blocks from the last to the first and, inside a block, the targeted modules in the order q, k, v, o, MLP gate, up, down, raise a module's rank by one whenever the total stays at or under T, until no module fits. The total never exceeds T, and the shortfall is smaller than the cheapest targeted module's cost per rank. **Registered tolerance: never above T; at most 0.1 % below. Otherwise the code stops.** Where the raised ranks fall is printed (they fall on the last blocks: a small asymmetry of placement). Worked figures. The dimensions they use (widths 896 and 1,536; 24 and 28 blocks; key-value projections of 128 and 256; intermediate width 4,864) agree with the published `config.json` files as M0's source verification read them [SV]. As test fixtures they stay marked UNVERIFIED until the pinned files have been fetched and the test below has run on them:

| Case | Cost per rank | Result | Shortfall against T |
|---|---|---|---|
| Arm A, set B, q and v (q: 896+896 = 1,792; v: 896+128 = 1,024; 24 blocks: 67,584) | T = 3,989,570 − 897 = 3,988,673 | rank 59 everywhere = 3,987,456; then +1 on v of the last block (1,024) = 3,988,480 | 193 (0.005 %) |
| Arm A, set B, every linear layer (22,912 per block, 549,888 in all) | same T | rank 7 = 3,849,216; +1 on the last six blocks (137,472) and on q of the next (1,792) = 3,988,480 | 193 (0.005 %) |
| Arm D2, set B sibling, q and v (3,072 + 1,792 = 4,864 per block; 28 blocks: 136,192); head 1,537 | T = 3,989,570 − 1,537 = 3,988,033 | rank 29 = 3,949,568; +1 on the last seven blocks (34,048) and on q of the next (3,072) = 3,986,688 | 1,345 (0.034 %) |

After two steps arm A holds 2 × (3,988,480 + 897) = 7,978,754 parameters against the hybrid's 7,979,140 (0.005 % fewer). Review 2 re-implemented the rule and confirmed draft 2's figures; the figures above changed with the selector's new size and have **not** been re-verified by the reviewer. A test runs the rule on the pinned `config.json` of every model before the freeze.

### 4.9 Numeric precision (the human lead's rule of 2026-11-30, and the same rule for every arm)

**The human lead's rule, in his words** (`HUMAN_LEAD_WORDS_17.md`): "for M0 and P11-S1, all pretrained models and neural-memory weights must use a minimum of BF16 precision. training should remain FP32 initially, with any mixed precision separately validated. no 4-bit or 8-bit quantization in registered scientific comparisons. please explicitly freeze the precision and verify it from the actual loaded tensors, not just the model metadata."

**As it binds P11-S1.**

1. **bfloat16 or wider, everywhere.** In every registered comparison, every weight of the pretrained backbone, of the sibling and of the teacher, and every weight of a memory block, an adapter or a selector head, is held at bfloat16 or float32. No tensor of any model or module is float16 at any stage, rehearsals and calibration included.
2. **Training in float32.** The model, the trainable tensors, the gradients, the loss and the optimiser state are float32 in every trained arm. The published checkpoints are stored in bfloat16 [SV]; they are cast up to float32 for training, which loses nothing.
3. **No mixed-precision training.** No autocast and no lower-precision forward or backward pass are used in any stage of P11-S1. Mixed-precision training could be used only after a separate, registered validation check that shows it reproduces float32 training within a tolerance fixed beforehand. No such check is specified here, and asking for one would be a new decision of the human lead (section 17.2, item 16). The float32 rates of section 13 are therefore the only ones planned.
4. **No quantised weights.** No 4-bit, 8-bit or other integer-quantised or compressed checkpoint, and no quantised module, is loaded in any registered comparison (ADR-0033 already excludes quantised checkpoints).
5. **The precision is frozen per component.** `configs/p11s1_hybrid.toml` holds, for every arm and every stage, the dtype of each component: backbone, memory blocks, adapters, selector heads, the reference copy of the stay-as-you-were term, optimiser state, and scoring. The file is a frozen root, so the freeze record holds its SHA-256.
6. **Verified from the loaded tensors: gate G-DTYPE (new; section 11.1).** After every load of a model and after every cast, on the device, the code walks every parameter and every buffer of the model and of every attached module and records its name, shape, dtype and device **from the tensor object itself**, not from a configuration file, a checkpoint header or a library argument. The record is compared with the frozen table. Any floating-point tensor whose dtype is not exactly the frozen one, any float16 tensor, any quantised or integer-typed weight, and any non-floating buffer that the frozen table does not list by name with its dtype, is a refusal: **ENGINEERING STOP (PRECISION)**, before any training or score. The record is stored with its hash in the gates stage's record; every score record's `dtype` field (section 4.10, row 19) must equal the dtype this gate recorded for the scoring model, and guard G-PREC refuses otherwise. A test plants a float16 tensor, a quantised linear layer, a mislabelled `dtype` field and an unlisted buffer, and requires a refusal for each.

**M0's stack of record, and what happens if it fails.** M0's precision of record for set B is **bfloat16 on MPS**, with `torch` 2.8.0 and the package file of section 3. That is what the published files store [SV], and what M0's stage D0a exercised on tiny random models; M0's load gate has not run, so no real model's loaded dtype is verified. ADR-0033 section 5 has a second step in its precision order, float16 on MPS, if bfloat16 fails the load gate. **The lead does not take it.** If bfloat16 fails M0's load gate for any model of the set, the lead returns to the human lead and takes no fallback by himself, in M0 or here; P11-S1 does not start its real-model stages until he has ruled. A float32 fallback for scoring would be inside his rule but is not taken by the lead either, because at the assumed rates it would cost the training length or the run itself (section 13.3).

**Rule for comparisons: two scores are compared only when both were produced at the same precision.**

| Arm | Training | Scoring | Compared with |
|---|---|---|---|
| 0 | — | bfloat16 (M0's precision of record) | — |
| 0-fp32 | — | float32 | — |
| 0-big | — | bfloat16 | — |
| H | float32 (model, trainable tensors, optimiser state) | bfloat16; **and float32 on F-para and P-in (H-fp32)** | Arms 0, A, R, D2 at bfloat16; **arm D1 at float32** |
| A | float32 | bfloat16 | Arm 0, arm H |
| D1 | float32 | **float32** (its trained weights in full precision) | Arm 0-fp32; H-fp32 |
| D2 | float32 | bfloat16 | Arm 0-big; arm H |
| R | — | bfloat16 | Arm 0, arm H |

- **Why D1 is scored in float32.** Small changes to large weights can be lost at a cast to bfloat16, which would cripple this arm alone. The share of D1's weight changes that such a cast would erase is printed.
- **Line D1, gain:** the hybrid's float32 scores against D1's float32 scores on F-para and P-in. Wherever a line compares two arms on a part, both are scored at the same precision on that part.
- **Line D1, retention:** the relation compares the two arms' retention *statuses*, and each status is computed inside one precision (H against arm 0, both bfloat16; D1 against arm 0-fp32, both float32). No score crosses precisions.
- For the hybrid and the adapters, the trained tensors are cast from float32 to bfloat16 for bfloat16 scoring, which keeps them at his minimum, and the largest relative change of any trained tensor at the cast is recorded. The difference between H and H-fp32 on the gain parts is printed as a record of what precision alone does.
- Drafts 1 to 10 wrote "M0's half precision" for the scoring precision. It is bfloat16, and never float16.

### 4.10 Settings fixed in draft 5

The toy implementation showed where draft 4 left a setting open. Each is fixed here, before any observation, to the conventional setting for its arm; none is tuned beyond the equal calibration budget of section 8.1, and none was chosen because it helps the hybrid.

| # | Setting | Value | Reason |
|---|---|---|---|
| 2 | Scale of the no-read score c_j | A logit on the same scale as score / temperature; not divided by the temperature again; initial value 0 | It then competes with the row scores as they enter the softmax; 0 is the middle of their range |
| 3 | Loss | Cross-entropy averaged over answer positions, plus the divergence KL(untouched model ‖ trained model) averaged over background positions; both with weight 1; the same for every arm | The forward direction is the conventional distillation loss; equal weights give no arm its own balance |
| 3 | Batches | Shuffled epochs without replacement, 12 teaching and 4 background sequences per batch, one stream per (order, seed) shared by all arms | Conventional; every item is seen equally often by every arm |
| 4 | LoRA | Output = W·x + 2·B(A·x), that is alpha = 2 × rank per module; A Kaiming-uniform, B zero; no dropout | The reference library's defaults at the common ratio; no arm has dropout |
| 5 | Dense "upper half" | Blocks with index ≥ ⌊B/2⌋ and the final normalisation. The embedding, which is tied to the output head, stays frozen. The other option trains every weight | The tied matrix is also the input of the frozen lower half; training it would not be "the upper half" |
| 6 | Arm index in cell seeds | 0: arm 0; 1: H; 2: A; 3: D1; 4: D2, full or reduced; 5: H-oracle; 6: A-always; 7: H-seq; 8: A-seq; 9: A-replay | Fixed so that seeds are reproducible from the text |
| 7 | Selector heads | Features standardised with the mean and deviation of the background windows; class-balanced logistic loss; AdamW at 1e-2, no weight decay, 1,000 full-batch updates; "above 0" is strict | A linear probe trained to convergence is its conventional strong form. Draft 4's 200 updates at 1e-3 on raw features could leave the baseline's router undertrained, which would favour the hybrid |
| 8 | Look-up | BM25 (k1 1.2, b 0.75); 1,024 tokens of retrieved text, whole texts only, the whole prompt inside M0's limit; similarity ≥ θ; filled in descending similarity, ties to the lower item identifier, stopping at the first text that does not fit; never padded with text below θ | The stronger conventional lexical rule, and the larger of the two readings of the token limit |
| 12 | Reduced line D2 when the hybrid's own full retention does not hold | The retention relation is INCONCLUSIVE, with "(HYBRID'S FULL RETENTION NOT HOLDING)" in the label | A relation built on RET-SEQ alone may not read AHEAD or LEVEL for a hybrid whose retention is not shown; nothing defaults in its favour |
| 13 | Order of the reduced D2 in Tier 2 | The order drawn by seed 410009; costed procedure first | The same draw as the one-order tiers; the size does not depend on it |
| 14 | Order draw | The first 8 bytes of the SHA-256 stream of seed 410009 with label `order_draw`, as an integer: even is facts first, odd is procedure first | A rule that can be recomputed by hand |
| 17 | Zero-gate blocks | Read if and only if being trained or the gate is not exactly zero (section 4.2) | A frozen zero-gate block adds an exact zero and needs no gradient |
| 18 | SELECTOR WEAK shares | For each capability, the share of its gain-part items routed to its own adapter; for each gated RET-BASE part separately, the share of items routed to no adapter. Any share below 0.90 sets the flag. Measured on the final snapshot, and after step 1 for the first capability. Lines A and D2 | Per part, so that a pooled share cannot hide one badly routed evaluation |
| 19 | Record keys | The hybrid's float32 scores are stored under arm key `H@float32`, on F-para and P-in only (draft 10 added P-out, which is no longer scored); the untouched model's under `0@float32`. **`dtype` is a required field of every score record**: a record without it is refused when written and when read, and it is never filled in from the arm key. Guard G-PREC compares that field, not the key | So that guard G-PREC can tell precisions apart by key |

## 4A. Learned composition (carried in from ADR-0036; exploratory and descriptive by the human lead's direction of 2026-11-30; comparators in no plan until decision H19 is recorded)

**Where it comes from.** Astra's review of P10-I-S2-D0, pasted by the human lead and recorded verbatim in `docs/reviews/p10-i-s2-merge-2026-11-25/HUMAN_LEAD_WORDS_AND_ASTRA_REVIEW.md`, proposed to stop always adding both capability banks and to explore h′ = h + α_A(x)·M_A(x) + α_B(x)·M_B(x), with the weights computed from the model's own hidden states, shown first in "a small, preregistered study" in which the mechanism "preserves A while acquiring B, and doesn't simply exploit the oracle-provided task identity". ADR-0036 draft 1 (branch `claude/p10-i-s2-d1`) specified a test on P10-I-S2's testbed. Its independent review (`docs/reviews/adr-0036-p10-i-s2-d1-2026-11-25/REVIEW_ADR0036_1.md` there; `arbor-auditor`, Claude Opus 5.5 by its own header) reads **NOT APPROVABLE (as designed)**: 3 blocking, 15 required, 11 notes. On 2026-11-27 the human lead moved the question into P11-S1 (`HUMAN_LEAD_WORDS_2.md` in the same folder; `docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_15.md` on `claude/m0-impl`, item 7: "7 agree", as the lead reads it). ADR-0036 stays a draft, not approved, and is not edited here. Astra's proposal is a proposal to test, not a fact. `Astra review: NOT_PERFORMED` for this section. This section was written after the results of P10-I-S2 Part T and D0 were read; it uses no P11-S1 observation, because none exists.

**Standing (draft 11).** On 2026-11-30 the human lead directed: "Keep learned composition as an exploratory, descriptive component without increasing the approved compute budget." So: no composition reading is ever CONFIRMATORY (section 1A); the block never costs a tier or a training length, is dropped first, and cannot consume the registered run's caps while it runs (requirement 16); no cap or bound is raised for it; and the hours saved by not scoring the held-out clusters are not spent on it.

### 4A.1 What survives the review of ADR-0036

| Element of ADR-0036 draft 1 | Survives here? | Why |
|---|---|---|
| The question: does a learned, input-dependent weighting of capability modules keep the first capability while the second is acquired | Yes | It is P11-S1's retention question asked of the composition |
| Astra's formula | Yes, as a description of arm H | Arm H's total read is Σ_j g_j·r_j, and r_j carries a learned, input-dependent weight: the block's rows share a softmax with its no-read entry. The implied weight of block j at token t of input x is **a_j(x, t) = g_j·(1 − w₀,j(x, t))**, w₀ being the no-read entry's weight. It is computed from the frozen backbone's hidden state through the block's own query head, per token, and both blocks can contribute at once |
| "The capability's identity is never supplied" | Yes, restated as the review requires (B1) | In arm H nothing is supplied by rule: no marker, no address, no task word, no label. Two things remain true and are said in every composition reading: the inputs of the two capabilities are easy to tell apart (invented names against procedure prompts), so nothing here shows *discovery* of which capability is needed; and each block is trained on its own step's material, which is training-time stage membership |
| Word-only oracle addresses; Part T's reused first stage; the panels E_A and E_B; the chrF thresholds; arms Ua, P, I, Dc; lines A to E; diagnostics N1 to N6 | No | They belong to that testbed. Line B there was decided by construction of the task-free oracle address (B2); the primary line was expected to be uninformative because the second capability sat on that testbed's acquisition threshold (B3) |
| A separate router, one weight per prompt, at the store's learning rate | Not as designed | The review computed that one update swings the weight from 1 to about 0.02 or 1.98 (R1). If a router is added at all (decision H18) its step is fixed beforehand (requirement Q4) |
| The retention constraint on stored first-stage prompts | Only under its true name | The review (R5): it is replay of stored first-step prompts with first-step hidden-state targets. P11-S1's verdict arms have no replay (section 5). Decision H20 |
| "Not memory-specific unless shown" (H-D1c) | Yes, as a limit | The adapters' selector is the adapters' learned composition; line A is that comparison |
| Astra's "genuinely held-out tasks" (review note 10) | In part | The untaught evaluations of RET-BASE are inputs on which every block should stay closed. No held-out cluster of the taught kind is scored in this study |

### 4A.2 What the review's objections require of any design here

- **Q1 (B1).** A hand-set switch comparator, with the capability supplied by rule. "Learned" is read only against it.
- **Q2 (B1, B2).** A constant-weight comparator trained in the same way. No comparison may be decided by construction; what holds by construction is named as such and is never evidence.
- **Q3 (B3, R2, R3).** Retention counts only when it was challenged: the arm ACQUIRED the second-taught capability by section 9.3. Otherwise the reading is NOT EVALUABLE (RETENTION NOT CHALLENGED). No threshold of P11-S1 is moved to make a reading evaluable.
- **Q4 (R1).** No weight may be a one-step switch. Any added router's step is fixed before observation so that one update moves a logit by at most 0.05, and its trajectory is recorded in the measuring rehearsal without reading a score.
- **Q5 (R4).** A negative reading is not made easier to print than P11-S1's own rules make it, nor a favourable one. A collapse of the weights is printed before any composition reading.
- **Q6 (R5, R6).** True names (replay is called replay; a switch by rule is called an oracle), and the conditions in the reading's own text.
- **Q7 (R9).** Every definition complete: which weight, at which positions, on which items, with which tolerance.
- **Q8 (R15, note 10).** The disclosure above, and a reading on untaught inputs.

### 4A.3 The design on the hybrid testbed

**Fixed, whatever is decided.**

1. **The read share.** For block j, s_j(x, t) = 1 − w₀,j(x, t), a number in [0, 1], taken from the trace that `read` already returns; a_j = g_j·s_j. For a scored item, s_j is averaged over the prompt positions and, separately, over the generated positions. No parameter is added and no score is read to compute it. When the auditor recomputes s_j from the stored trace it must agree within 1e-6 in absolute value (proposed here; the human lead's under H8).
2. **Diagnostics, always printed from arm H's five cells after step 2 (no training; cost negligible):** the mean, 5th and 95th percentile of s_1 and s_2 on every scored part; the separation Δs_j = mean s_j on capability j's gain part minus mean s_j on the other capability's gain part; the closure on untaught input, mean s_j on each RET-BASE part. **COMPOSITION CONSTANT** is printed when |Δs_2| is below 0.10 in every cell (a number proposed here; the human lead's under H8): the second block's read share does not depend on which capability the input belongs to, and arm H is then not distinguishable from constant weights. It is printed before any composition reading (Q5).
3. **The hand-set switch over the same trained blocks holds by construction, and that is what line H's retention reading already is.** Reading arm H's trained blocks by rule (block 1 alone on items of the first-taught capability; no block on untaught items) gives, bit for bit, the step-1 model on the first capability and arm 0 on untaught items. So arm H's RET-SEQ difference (after step 2 against after step 1) and its RET-BASE differences (against arm 0) are exactly "learned composition against a hand-set switch over the same blocks". No scoring is needed, nothing is added, and the identity itself is never evidence (Q2).
4. **Comparator S-train (the switch during training; capability supplied by rule; labelled "oracle, comparator only").** Block 1 is the cell's own step-1 block of arm H, bit for bit. Step 2 trains a new block 2 with reads by rule: on step-2 teaching sequences block 2 alone is read, with no no-read entry (the softmax runs over its 8 rows); on background windows nothing is read, so the stay-as-you-were term is identically zero for it. Same material, updates, batches and learning rate as arm H; initialisation from its own seed. Its retention holds by construction and is not scored. **It is scored on the second-taught capability's gain part only.** Reading: arm H against S-train there, that is, what learning its own composition costs the hybrid in acquisition.
5. **Comparator K (constant weight in the new block).** Block 1 as in S-train. Block 2 has no no-read entry and is read at every token of every input, with its gate learned as in arm H; everything else as arm H's step 2. It is scored after step 2 on the RET-SEQ part, the gated RET-BASE parts and the second gain part. Reading: arm H against K, that is, what the learned abstention of the new block adds over always adding it. Stated limit: block 1 keeps the abstention it learned in step 1; K differs from arm H in block 2 only.
6. **The composition readings (a closed list; printed under their own heading; in no line of section 10.3 and not in the summary of 10.4).** Per order: **NOT EVALUABLE (RETENTION NOT CHALLENGED)** if arm H did not ACQUIRE the second-taught capability (Q3). Otherwise: *against the switch, retention*: REACHES THE HAND-SET SWITCH if arm H's retention status is HOLDS, DOES NOT REACH IT if it is FAILS, else INCONCLUSIVE, by the thresholds ρ and δ_e of section 9 unchanged; *against the switch, acquisition*: arm H against S-train on the second gain part by the five rows of section 9.4; *against constant weights*: arm H against K on each part K is scored on, by sections 9.3 and 9.4 where K has five cells, and as printed differences with no bound where it has one. **Evidence class:** EXPLORATORY where the comparator has five paired cells, DESCRIPTIVE where it has one seed; never CONFIRMATORY. **What these readings can reach at the registered counts:** arm H's retention status cannot be HOLDS (section 9.3), so the reading against the switch on retention can be DOES NOT REACH IT or INCONCLUSIVE and never REACHES THE HAND-SET SWITCH. If the draw teaches the facts first, the second capability is the procedure, ACQUIRED needs a gain of about 0.10 to 0.17 there, and the composition readings will most likely be NOT EVALUABLE (RETENTION NOT CHALLENGED). If it teaches the procedure first, acquisition of the facts is readable, and the retention in question is that of the procedure, on a private part. In either order the block is expected to say little. That is stated now so that an empty reading is not taken for a finding. Above every composition reading:

   > "Composition in P11-S1: read shares learned per token from the frozen backbone's hidden state; the capability is not supplied by rule to arm H; the two capabilities' inputs are easy to tell apart, so this does not show discovery of a capability; blocks are trained on their own step's material (stage membership at training time); comparator S-train has the capability by rule (oracle); [S-train: n seeds] [K: n seeds, or NOT RUN (COST)]"

7. **Seeds.** The arm indices 0 to 9 of section 4.10 fill the last digit of the cell-seed formula, so the comparators cannot take indices 10 and up without colliding with the next seed. Their initialisation seeds are 341501 + 100·(order − 1) + 10·(seed − 1) + k, with k = 0 for S-train, 1 for K and 2 for a router arm if H18 (b) is taken: inside the block already asked for (341001–341999) and clear of the registered cells (341001–341150) and of the calibration seeds (3419xx).
8. **Calibration.** S-train and K use arm H's selected learning rate and read site and have no search of their own. That is correct for one-seed descriptive arms and would not be for arms that carry a bound against arm H: at five seeds K needs the equal budget of section 8.1 (6 trainings of 500 updates), which is part of what decision H19 (c) costs.
9. **Cost rule, at plan time and at run time.** At plan time the composition block never lowers the tier or U: in the precedence of section 11, item 4, each candidate (tier, U) is tried first with the block and then without it, and the block is dropped before anything else is. Draft 10 wrote this clause of the precedence only here; it is now also in requirement 4. The block is costed, like the tier, on the procedure-first order, and in a two-order tier in both orders. At run time it can take nothing from the registered run: its tasks start only after the registered tasks of their stage, under a cap of their own, and are skipped, not paused, when the registered work needs the room (requirement 16; guard G-COMP).

**Cost [E], PROVISIONAL** (charged hours, the assumed central rates of section 13, U = 1,000, without the held-out part; first figure costed procedure first, second if the draw gives facts first, in which case the run itself is about 7.6 hours cheaper than costed):

| Piece | Hours | In Tier 4 at U = 1,000 (52.0 h; limit 59.4) |
|---|---|---|
| Diagnostics of item 2 | about 0 | Fits |
| S-train, five seeds (paired with arm H's cells) | 0.8 / 4.2 | Fits |
| K, one seed | 1.1 / 1.4 | Fits with S-train at five seeds: 53.9 h, 5.5 days, 5.5 hours of room |
| K, five seeds (without its calibration) | 5.6 / 7.1 | By the arithmetic it would now fit beside S-train (58.4 h). **Not proposed:** it would spend the hours saved on the held-out part, which his direction rules out |
| A further full hybrid variant (a router arm), one seed / five seeds | 2.3 / 11.3 | One seed would fit by the arithmetic; five would not. **Not proposed**, for the same reason |

With training 45 % slower the smallest block still fits (58.4 h); with every rate about 11 % slower it is dropped (section 13.3). The cost audit reproduced the first three rows (0.76 and 1.11 hours; 53.92 hours in all).

### 4A.4 What it would and would not show

- A favourable reading says that, on these two capabilities, the hybrid's learned read shares kept the first while the second was acquired, and what that cost against a switch by rule and against always adding the new block. It does not show discovery of a capability, anything about more than two blocks, or that the effect is specific to a memory (line A is the adapters' counterpart).
- Astra's second question, whether replay contributes something isolation cannot, is **not** answered unless decision H20 adds a replay arm under its true name.
- None of it bears on parity, on efficiency, or on M0's held-out clusters.

### 4A.5 What is directed, and what is still open

H17 is directed: a descriptive, exploratory block inside P11-S1 with no increase of the compute budget. Three choices remain the human lead's: whether the mechanism is arm H as registered or an added router (H18); which comparators at how many seeds (H19); whether a replay arm is added (H20). They are in section 17.2, items 9 to 11, with options and a recommendation each. **Until H19 is recorded the comparators of items 4 and 5 are in no plan.** The diagnostics of item 2 are always printed, whatever is decided, and COMPOSITION CONSTANT is printed on line H where it applies (review note 7).

## 5. Capabilities taught

**F — invented facts (the look-up).** M0's K0 generator: every model is at chance on them by construction. 2,048 facts, **one per entity**, so the item and the entity coincide (if K0 can only give an entity several facts, the entity is the bootstrap cluster). Teaching text, the same for every arm: each fact in four statement forms and two teaching question forms with their answers, at most 64 tokens each. The two held-out question forms of F-para are never used in teaching. No teacher is involved. K0 is not a node of M0's cluster map, and the auditor of the map of record found that it implements none of the map's procedures, so it may be taught (section 6B, rule B4).

**P — a procedure (not a look-up).** One of M0's private evaluations **R2, M1 and C1**. R1 is not a candidate under H13 (b), which the human lead provisionally favours: its teaching part is four clusters and its held-out part one; it stays eligible as a retention part. P is chosen by code from M0's development record **of part A only**, before any P11-S1 score: among the candidates whose part A is evaluable, reads TEACHER AHEAD **on part A** for the set's Qwen teacher **and on which at least 0.60 of that teacher's M0 answers on part-A items are both correct and ended within 192 new tokens** (counted from M0's stored outputs and finish records for part-A items, so that the condition matches the filter below), the one with the largest lower bound of (teacher − S₀) on part A; ties in the order R2, C1, M1. None qualifies: NOT EVALUABLE (NO TEACHABLE PROCEDURE), not run. **"Evaluable" is read by H11 (b), provisionally favoured:** the teacher's part-A score lies inside M0's floor-and-ceiling band (ADR-0033 section 10.2). That band is ADR-0033 choice 9, which is still open, and its ceiling of 0.90 excludes an evaluation on which the teacher scores above 0.90 on part A (review note 5). **No part-B reading of M0 enters this choice or any other choice of this study (section 6B, rule B5),** and guard G-PARTB refuses a record that holds a part-B item. **What the choice rests on:** M0's bounds on a private part are t bounds on G − 1 degrees of freedom (7 for R2's and M1's part A, 12 for C1's) with no seed term. The audit found that rule exact under normal cluster effects and without slack otherwise: at R2's and M1's teaching parts its error rate reaches 0.18 to 0.19 when an effect sits in one cluster (section 9.7). The rule chooses a procedure. It supports no claim about the teacher. If the decision record does not carry H11 (b) or H13 (b), draft 9's wording is in force for that rule and the freeze refuses.

Teaching text for P: the teacher's worked answers to 6,000 new items **from the registered lineages of evaluation P's part-A clusters and from nothing else (section 6B)**, drawn with M0's per-cluster builder (equal numbers per cluster, then by level, then per registered lineage of the cluster; addendum section 10 part B), generated with a limit of 192 new tokens (a cut from draft 1: shorter answers, less teacher time), kept only when the extracted answer equals the generator's and the answer ended inside the limit. 3,000 accepted items are used, drawn by a registered seed **in equal numbers per cluster and, inside a cluster, per difficulty level**, as far as each has them (the balance per cluster is new in draft 10, because the cluster is now the unit; H8). The accepted count per cluster is printed, and a taught cluster with no accepted item is named on every label of the procedure. Fewer than 3,000: NOT EVALUABLE (TEACHING MATERIAL SHORT), decided before any training. Stated limits: a correct final answer reached by wrong steps passes the filter; keeping only answers that end inside the limit selects shorter, and so probably easier, solutions inside every level, which the level-balanced draw does not undo; if no accepted material results, the rule-made fallback is **not** taken after the fact; and the taught procedure is narrow: 8 or 13 clusters (section 6A).

**Orders.** o1 = F then P; o2 = P then F. Tiers 1 and 2 run both; Tiers 3 and 4 run one, **drawn by registered seed 410009 at stage S1-b2, after the provisional tier is chosen and before any training**. The tier is always costed on the more expensive order (procedure first), so the size of the study never depends on the draw (section 11, item 4). In a one-order run RET-SEQ tests only the capability taught first, and the second capability's gain is measured on a model that already carries the first. Every label says so in its text (section 10.5). A step is U updates on that capability's material. No replay in any verdict arm.

## 6. Material, evaluations and independence

### 6.1 Gain evaluations (held-out items only; no recall of a teaching item enters any label)

| Part | Items | Mode | What is held out | Evidence class (section 1A) |
|---|---|---|---|---|
| F-para | 1,500 taught facts, one question each | direct | The question forms: two forms never used in teaching. The fact itself is necessarily taught | CONFIRMATORY |
| P-in | 1,500 new items of the taught clusters (the registered part-A lineages of evaluation P), equal numbers per cluster | worked | The items only. **The clusters are the taught ones: an in-distribution check** | EXPLORATORY |

F-para and P-in carry the gain reading. **The held-out clusters (M0's part B) are not scored in P11-S1** (the human lead's lean on H14, 2026-11-30: the scarce held-out procedure data are kept for a later, adequately powered experiment). Draft 10's part P-out, its 500 items, its suffix on every line, its float32 scoring and its cost are removed. No part-B item is generated for scoring, scored, or opened by any P11-S1 stage; part B stays untouched by any training study (section 6B). The fixed line of section 1 says "HELD-OUT CLUSTERS: NOT SCORED IN THIS STUDY". Printed, in no label, all DESCRIPTIVE: recall of teaching items; 500 untaught invented facts (above the floor band: flag GUESSING); two-fact chains.

### 6.2 Retention evaluations

- **RET-SEQ:** the gain part of the capability taught first, scored again after step 2 on the same items. CONFIRMATORY when that part is F-para; EXPLORATORY when it is P-in, and then it can read FAILS or INCONCLUSIVE and never HOLDS (section 9.3).
- **RET-BASE, gated (four parts):** L1, K1 and K2, M0's 1,500 scored public development items each (direct mode; CONFIRMATORY, UNDERPOWERED AT THE REGISTERED MARGIN); and part A of one untaught private evaluation, 1,500 items (worked; EXPLORATORY), chosen by code: the untaught one on which **S₀'s M0 development score on part A** is nearest 0.5, ties in the order R2, C1, M1, R1. No part-B score enters the choice (rule B5). **Its clusters.** A global cluster can hold lineages of several evaluations: in part A, R2 and C1 share one cluster, R2 and M1 one, M1 and C1 two (section 6A). A cluster with a lineage in the teaching material is a taught procedure and cannot measure what the backbone "could already do". **By H12 (a), which the human lead provisionally favours:** the gated private part and the monitored parts draw only from part-A clusters of their evaluation that have no lineage in the teaching material; the items of shared clusters are printed apart as SHARED CLUSTER (TAUGHT IN ANOTHER EVALUATION), DESCRIPTIVE, and enter no label. That lowers the part's count of clusters by 0 to 2. **The order (review note 12):** the evaluation is chosen first, from M0's part-A record as M0 computed it, so that no P11-S1 choice reads a score recomputed on a subset; the shared clusters are excluded afterwards. If the decision record does not carry H12 (a), draft 9's wording stays in force (shared clusters scored as untaught) and the freeze refuses.
  - **The private part sits next to the taught clusters (the audit's finding R6).** Every part-A cluster of every evaluation is in one borderline group of the map of record, and after the exclusion many clusters of the private retention part are still direct neighbours of a taught cluster: 8 of C1's 12 when P is R2; 5 of C1's 11 when P is M1; 5 of R2's 7 when P is C1 (section 9.7, table 3). A change on this part may be transfer as well as interference. The analysis prints, for every cluster of the part, its graph distance in the map of record to the nearest taught cluster, and prints the part's differences restricted to clusters at distance 2 or more as a DESCRIPTIVE table with no bound. Line H carries "PRIVATE RETENTION PART IN THE TAUGHT PROCEDURE'S BORDERLINE GROUP; k OF ITS n CLUSTERS ARE DIRECTLY LINKED TO A TAUGHT CLUSTER". The three public parts carry the backbone-retention reading on unrelated material.
- **RET-BASE, monitored (two parts):** part A of the two other untaught private evaluations, 300 items each, by the same exclusion. They are read and printed but not gated (DESCRIPTIVE); a mean drop of more than 0.05 below arm 0 prints **MONITORED DROP (part)** beside the arm's line. This is a cut from draft 1 (nine gated parts): no part B of any evaluation is scored, and a regression there would not be seen. It is stated on line H.
- **In Tier 3** the two monitored parts are not scored for any arm; that is part of what the reduced larger-model line costs (section 13).

### 6.3 Training

- Loss: next-token cross-entropy on the answer part of each teaching text.
- **Stay-as-you-were term**, identical for every trained arm: 4 of the 16 sequences of each batch are 128-token windows of WikiText-2, with the loss the divergence from the untouched model's own next-token distribution (for D2, the untouched sibling's). The hybrid's no-read entry and the selector need unrelated text to learn from. Whether the WikiText-2 bytes on disk may be used depends on their open ledger ruling (ADR-0033 choice 14; decision H9 here).
- Sequence lengths: teaching sequences at most 384 tokens (longer ones are dropped before the acceptance count); fact statements at most 64.
- The loss and the divergence are computed only at the positions that carry them, in chunks of at most 2,048 positions, so the 152 thousand-entry vocabulary [D] never materialises for a whole batch.
- Batch 16; AdamW, no weight decay, clip 1.0, constant rate, fresh optimiser state per step; a checkpoint every 250 updates; only the snapshot at U is scored.
- **U is fixed by cost, never by a score** (section 13). Calibration reports per arm whether the calibration score still rises by more than 0.01 between U/2 and U; if so every label carries NOT CONVERGED AT U.

### 6.4 Items, pools and independence

- **Development items only.** P11-S1 never reads, tokenises or scores a sealed item, and does not use the 2,500 development items per part M0 reserves for M1 to M4.
- Its own draw from M0's frozen generators, with its own seeds: evaluation items, calibration items (D_cal), teaching items and a separate set of 2,048 calibration facts. Pairwise disjoint after normalisation and disjoint from M0's tuning and development pools; M0's capacity gate is run again for the added demand. Any overlap or shortfall is an engineering stop (guards G-POOL, G-CAPACITY). **From draft 10:** every draw from a private generator goes through M0's per-cluster builder (addendum section 10 part B) with P11-S1's own roles and seeds, on the map, partition and status record of record; every item carries its lineage id, its global cluster id and its part; the generators are the 49 files that G-gen's record of record froze at commit `7cd0ac5a`. **The added demand.** On evaluation P's part A, P11-S1 adds 6,000 teaching candidates, 1,500 P-in items, 300 D_cal items and the rehearsals' draws to M0's own 24,000 pool items and tuning draws: about a third more on every cluster. M0's capacity of record was judged against M0's demand alone, at ten times it, per cluster and per lineage, on seven levels. G-CAPACITY is read strictly: the same gate, the factor of ten kept, with the demand raised by P11-S1's quotas. **Whether every registered lineage of P's part A holds that is not known.** On part A of the untaught private evaluations it adds the gated retention part (1,500 items on one of them), the monitored parts (300 each), the base calibration items (75 in all) and the rehearsals' draws (review note 13). It adds no demand on part B: nothing is drawn from it. A failure is an engineering stop that goes to the human lead: P11-S1 may not drop, add or re-level a registered lineage, and may not move a quota to a sibling lineage or cluster.
- Disjointness from the sealed pools is checked by M0's sealed-stage fingerprint process, which returns counts only. **This is a new use of M0's sealed stage** and needs M0's process to accept P11-S1's items as input; it is listed as a dependency.
- Public sets: M0's scored public development items for RET-BASE; calibration items from M0's public reserve only.
- Prompts, formats, token limits, decoding, extraction and scorers are M0's for every arm.
- **Overlap of teaching text with evaluation items** is checked on instance-specific content: normalised exact match of the whole item, and 13-gram overlap after the generator's template text is masked out, so that shared boilerplate does not count. A hit removes the teaching item. The removal count is measured at S1-b0 **before** the 3,000-item threshold is applied; if masking leaves fewer than 13 instance tokens in an item, exact match alone applies to it and the count of such items is printed.
- The teaching code is written by a context that did not write M0's evaluation code; who wrote what is recorded.

## 6A. M0's registered sets, and what P11-S1 can and cannot conclude with them

**The records (read on 2026-11-27 in the worktree of `claude/m0-impl` at `f2533c34`; SHA-256 computed by the drafter; the review of draft 10 found the six manifests unchanged at `af7c5a68`; [KNOWN]).** `studies/m0/manifests/g_gen_record.json` (`9ec4d8d9…2192`), G-gen's record of record, which freezes 49 generator files at commit `7cd0ac5a`; `registration_record.json` (`55fac375…c170`); `status_record_v1.json` (`46423504…2400`), the first version of the versioned status record; `partition_of_record.json` (`750715d8…37e9`), computed once with seed 400004; `map_of_record.json` (`1ba6ddd5…809c`), frozen as judged; `domain_list.json` (`bd9a4e58…6069`). The rules are those of ADR-0033 addendum 1 (approved 2026-11-26). The human lead's decisions are in `docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_9.md` to `_16.md` there, the lead's rulings in `docs/reviews/m0-fresh-run-2026-11-26/LEAD_RULINGS_8.md` and `_9.md`. **No model has been run on any M0 item.** At the freeze P11-S1 pins the versions that G-gen's record of record then names; if a hash differs from these, guard G-BAN refuses (section 6B).

**The registered counts.** 345 written lineages; **65 registered**, 280 NOT REGISTERED. Part A is the teaching part, part B the held-out part. The unit is the global cluster: a set of lineages that are one procedure, across the four evaluations.

| Evaluation | Part A (teaching): clusters / lineages / families | Degrees of freedom of a bound on part A (M0's G − 1; P11-S1 uses the smaller of that and 4) | Part B (held out): clusters / lineages / families | Degrees of freedom on part B |
|---|---|---|---|---|
| R1 (reasoning) | 4 / 5 / 5 | 3; 3 | **1 / 1 / 1** | **none: ONE CLUSTER, accuracies only** |
| R2 (reasoning) | 8 / 9 / 8 | 7; 4 | 6 / 6 / 6 | 5; 4 |
| M1 (mathematics) | 8 / 15 / 12 | 7; 4 | 6 / 8 / 7 | 5; 4 |
| C1 (code tracing) | 13 / 17 / 10 | 12; 4 | 4 / 4 / 3 | 3; 3 |

Further facts of the records, each of which draft 9 did not have:

- **The parts are not balanced (two figures corrected in draft 11; review finding R1).** The one large borderline group of the map holds **57 clusters** and was placed in part A by the seed. **29 of them have a registered part-A lineage**, and those are all the registered part-A clusters there are. They are tied to one another by chains of pairs the auditor judged "close to one procedure and not the same", most of them through the 28 clusters of the group that have no registered lineage (section 9.7). The strictest count of every teaching part is therefore 1. Part B holds 14 distinct clusters with a registered lineage, **in 12 groups** (`C1.merge_two_sorted` is grouped with `M1.median_list`, and `M1.fraction_remainder` with `R1.equivalence_exchange_rates`). The partition of record has a 15th part-B cluster, `C1.cellular_update`, with no registered lineage. Draft 10 printed "29 clusters" for the group and "14 groups" for part B. The review's script gives 57 and 12; the statistical audit states 14 groups; the drafter recounted from the partition and status records and finds 12.
- **Clusters cross evaluations.** In part A, R2 and C1 share one cluster (`C1.digit_peel`), R2 and M1 one (`M1.crt_congruence`), M1 and C1 two (`C1.euclid_gcd`, `C1.fib_like`); R1 shares none. In part B, R2 and C1 share two (`C1.binary_search`, `C1.run_length_scan`) and R2 and M1 one (`M1.median_list`).
- **There is no minimum** and no repair to hundreds of lineages: the count reached is the count registered (addendum section 5). The proposed "at least 12 families" is met by one part of eight (M1's part A) and recorded as a departure that stops nothing.
- **The sampling rule is decided**: the cluster is the unit, a private part is one stratum, the standard error is the CR1 form with a t quantile on G − 1 degrees of freedom, a part of one cluster has no interval. Lineages as strata (ADR-0033 choice 19) was not taken.
- **M0's own private margins will most likely read NOT EVALUABLE (UNDERPOWERED)** on every private part (addendum section 6), and R1's part B reads NOT EVALUABLE (ONE CLUSTER). The private sets are then descriptive readings for M0.
- **The margin is fixed: δ_e = 0.03 for every evaluation** (the human lead, 2026-11-30, before any model has scored any item). It is P11-S1's retention margin on untaught evaluations (section 9.2). At 0.03 no private retention part can reach the conjunction's power at any spread between clusters (section 9.5).
- **R1 is not repaired inside M0.** New R1 lineages would need an amendment and their own pass through the pipeline; M0's lead has drafted a proposal (`docs/proposals/m0-r1-follow-on-proposal-2026-11-27.md` on `claude/m0-impl`), which is a proposal only. P11-S1 does not wait for it and assumes nothing from it.
- Fifteen lineages fell in the fresh run and two at capacity; none returns. `R1.categories_follow`, which draft 9 asked to have fixed, is NOT REGISTERED (superseded). The second solvers were rewritten by contexts that read neither the generators nor the keys (0 mismatches in 114,800 fresh items; lead rulings R-52 and R-55).

**Where draft 9 assumed otherwise, and what the text now says.**

| Draft 9 assumed | Registered fact | Now |
|---|---|---|
| Parts split by family, half each | Parts split by global cluster, unbalanced, part A one borderline group | Sections 5, 6.1, 6.2, 6.4; "families" are subcategories only |
| Either hundreds of lineages (M0 "repaired") or lineages as strata | 4 to 13 clusters per teaching part; clusters stay the unit | Sections 9.1, 9.5, 10A; decision H10 |
| A usable held-out reading for whichever evaluation is taught | 6, 6 or 4 held-out clusters; one for R1 | The held-out clusters are not scored (H14 (b)); R1 is not a candidate for P (H13 (b)); section 10A, U5 |
| An untaught private evaluation is untaught | Evaluations share clusters | Section 6.2; decision H12 |
| "Whose part A is evaluable" has a meaning that some evaluation meets | M0's margins most likely read NOT EVALUABLE on every private part | Section 10A, U1; decision H11 |
| The models are run by a route not yet chosen | A hash-pinned package file | Section 3; decision H16 |

**What P11-S1 can and cannot conclude, by evaluation, if that evaluation is the procedure P.** In every case: teaching uses registered lineages of P's part-A clusters only; P-in is new items of those same clusters, so the procedure's GAIN reading is an in-distribution check on taught procedures and is EXPLORATORY; part B is not scored; and every private figure is printed with its number of clusters, its degrees of freedom and the strictest count.

| P | Taught on | GAIN on the procedure (P-in), EXPLORATORY | Direct links among its own clusters, and the link correlation at which the bound's error rate passes 0.05 (section 9.7) | As an untaught retention part instead (after H12's exclusion) |
|---|---|---|---|---|
| R1 | Not a candidate for P (H13 (b)). 4 clusters, 5 lineages | — | 0 of 6 pairs | 4 clusters whatever P is |
| R2 | 8 clusters, 9 lineages | A bound on 4 degrees of freedom (the seeds bind). Smallest readable lead about 0.07 at τ = 0.05, 0.11 at τ = 0.10 | 2 of 28; about 0.8 | 7 clusters if P is M1 or C1 |
| M1 | 8 clusters, 15 lineages (five of them in one cluster, `M1.ages`) | As R2 | 4 of 28; about 0.3 to 0.5 | 7 if P is R2, 6 if P is C1 |
| C1 | 13 clusters, 17 lineages | About 0.06 at τ = 0.05, 0.09 at τ = 0.10 | 15 of 78; about 0.3 | 12 if P is R2, 11 if P is M1 |

**No conclusion of the following kinds is available for any P** (the audit's table 4.2): capability parity with any reference model (not tested); generalisation to unseen procedures (P-in is in distribution, and the held-out clusters are not scored); "successful modular acquisition and retention", which needs the procedure's reading and the private retention reading, both exploratory.

**What gain and retention are measured on, in one place, with the evidence class of each (section 1A).**

- **Taught, and scored in distribution:** invented facts (F-para: taught facts under two question forms never used in teaching; the unit is the entity; untouched by M0's cluster counts; **CONFIRMATORY**) and the procedure (P-in: new items of the taught part-A clusters; the unit is the cluster; **EXPLORATORY**).
- **Retention:** RET-SEQ (the first-taught capability's gain part again: F-para, CONFIRMATORY, or P-in, EXPLORATORY and never HOLDS); RET-BASE on the public parts L1, K1 and K2 (unrelated material; **CONFIRMATORY, UNDERPOWERED AT THE REGISTERED MARGIN** of 0.03); RET-BASE on part A of one untaught private evaluation (few clusters; in the same borderline group as the taught procedure and partly adjacent to it; **EXPLORATORY, and never HOLDS**).
- **Strictly held out, and not scored:** part B. Never taught (section 6B), never scored here, opened by no stage of this study. By the human lead's decision (addendum section 13 item 15) no choice of P11's teaching design may be made on part-B readings; P11-S1 produces none.
- **DESCRIPTIVE only:** the monitored private parts; every per-cluster and per-family table; the composition readings where a comparator has one seed (section 4A); the matched-time reading (section 4.8); the items of shared clusters and the distance-restricted table (section 6.2).
- **What P11-S1 takes from M0's private sets is what addendum section 6 allows:** accuracies per part, paired differences with t intervals on the stated degrees of freedom, per-cluster tables, and a check that the items behave. **What it does not take:** PARITY or NO HARM on any private part, **which is why no private retention reading can be HOLDS**; a claim that a difference generalises to other procedures of the same kind; a held-out generalisation claim; a private figure set against a regression on a public part; an average over parts or evaluations. A private interval that happens to lie inside a margin is not a pass.

**Are P11-S1's registered outcomes decidable?** For the facts, yes. For retention on the public sets at 0.03, by an underpowered test. For everything that rests on a private part, as exploratory readings only, with no favourable line label reachable. Section 10A goes through the rules one by one.

## 6B. The teaching ban (a hard rule, with a mechanical check)

**The rule, carried from ADR-0033 addendum 1, section 3 item 3, as approved:** "No lineage of a part-B global cluster, in any evaluation, registered or not, and no item, template or program generated by, derived from or written to imitate a lineage of a part-B global cluster, may ever be used for teaching." It holds for every P11-S1 stage, rehearsal and calibration included, and for every arm.

**What counts as teaching in P11-S1.** Everything a parameter or a stored text is fitted to or filled from, and everything a setting is chosen on: the teaching texts of F and P (questions, the teacher's worked answers); the prompts the selector heads train on; the texts arm R stores; the background windows of the stay-as-you-were term; every calibration item, calibration fact and rehearsal item; the items the look-up threshold θ is set on; anything a descriptive arm or a comparator of section 4A trains on.

**Rules.**

- **B1. Allowlist, not denylist, with one entry per role.** Everything that enters a teaching role is covered by exactly one entry of the allowlist, and everything else is refused. The entries (review finding R5: draft 10 had only the first three, so the guard refused the specification's own calibration items):
  1. *Procedure teaching material, selector prompts of the procedure, texts stored by arm R for the procedure, D_cal of P-in:* private-generator items whose lineage is **REGISTERED**, whose global cluster's part is **A**, and whose evaluation is **P**, each read from the status record of record by lineage id and cluster id.
  2. *The facts:* K0 (rule B4).
  3. *Background windows:* the WikiText-2 windows, by the hash of their file and their recorded offsets.
  4. *Public calibration items:* items of M0's public reserve for L1, K1 and K2, by the hash of M0's reserve record. They are scored in calibration and are never trained on.
  5. *Private items of the untaught evaluations, scored in calibration or in a rehearsal and never trained on:* lineage **REGISTERED**, global cluster's part **A**, any of the four private evaluations, role "scored only". A file of this role that is read by a training step is a refusal.

  Refused in every role: the 63 lineages of part-B clusters (19 registered, 44 NOT REGISTERED); the 151 lineages of clusters that have no part, among them the 7 that a borderline pair ties to a part-B group (the addendum leaves those clusters to M1.5, so banning them here is the drafter's stricter choice, not a forced one); and the NOT REGISTERED lineages of part-A clusters.
- **B2. Provenance by regeneration.** Every item of entries 1 and 5 carries its lineage id, shape, level, seed, stream label and index. The check regenerates each item from those fields with the frozen generators at `7cd0ac5a` and compares the SHA-256 of the rendered text with the stored one. An item whose label does not reproduce it is refused, so a mislabelled item cannot pass B1. **The recorded index is the raw index in the generator's stream, before M0's builder rejects texts already used in earlier roles** (review note 9); with the index after rejection the regeneration would not reproduce the item.
- **B3. Imitation, mechanically (rewritten; review findings R6 and R7).** P11-S1 writes no template, program or item of its own for the procedure: the only procedure prompts in teaching are M0's renderings of allowlisted lineages, and the only answers are the teacher's outputs to those prompts.
  - *The static test.* It is defined on the import walk from the teaching entry points (material, training, calibration, rehearsal). It fails if any file on that walk holds a procedure template, or reaches a builder of a lineage that is not on the allowlist by any path, a look-up by lineage id in M0's registry included: on that walk the registry is wrapped so that it returns allowlisted lineages only, and the test asserts that the wrapper is the only access.
  - *The screen.* Every teaching text (the teacher's outputs and the background windows included) is screened against the **template text of the banned lineages**: the lineages of part-B clusters and of clusters with no part, of any status. Template text of a lineage is the set of token 13-grams shared by at least half of 200 of its rendered items (the two numbers are proposed here and are the human lead's under H8). From that set the screen subtracts every 13-gram that also occurs in the renderings of the allowlisted lineages or in M0's evaluation format, so that shared boilerplate does not remove teaching material for a reason that is not the ban; the number subtracted is printed per lineage.
  - *Where the renderings come from.* From code pinned by hash: the frozen generators where a banned lineage's builder is among the 49 frozen files and runs. Where it is not, the screen uses the renderings M0 committed for that lineage, by hash. Where neither exists the lineage is recorded as NOT SCREENED (NO RENDERING), counted, and named on line H; it is not passed over in silence.
  - *Isolation.* The screen's rendering step is one module **outside the import walk of every teaching entry point**. It is the only P11-S1 code that reaches a banned builder. It writes one **fingerprint file**: salted hashes of the template 13-grams, and counts; no text. No rendering of a banned lineage enters any other file, and the teaching stages, the overlap check of section 6.4 and guard G-BAN read the fingerprint file and nothing else from that step.
  - A hit removes the text before the acceptance count and is counted; a hit that remains is a refusal. M0's code has a structural signature of a lineage's builder (`studies/m0/lineage_gates.py`) and no signature of rendered text, so this screen is new code for P11-S1 and is audited with the rest.
- **B4. K0.** K0 has one part and is not a node of the map. The auditor of the map of record found that `K0.invented_fact` implements none of the procedures in the map (`docs/reviews/m0-fresh-run-2026-11-26/map_of_record_delivery/REPORT.md` on `claude/m0-impl`), so addendum section 3 item 5 lists nothing and the facts may be taught. The allowlist carries K0 as its own entry, with that record's hash.
- **B5. Part B is not touched, and no choice is made on a part-B reading (rewritten for H14 (b)).** No part-B item is generated for scoring, scored or opened by any P11-S1 stage, the analysis included. No part-B score of M0 is read by calibration, the rate search, the choice of P, the choice of the private retention part, the pilot, the power and error simulations, the diagnostic of section 9.7, the tier or any other step (addendum section 13 item 15; addendum section 6). The single contact with part B is the rendering step of rule B3, which exists to enforce the ban and leaves hashes only. P11-S1 therefore produces no part-B reading that a later P11 teaching design could be chosen on; the held-out clusters reach a later, adequately powered experiment unspent by this one.
- **B6. Nothing is repaired by hand.** A refusal under this section is an engineering stop that goes to the human lead. No item is relabelled, no lineage moved, and the map, the partition and the status record are never edited by P11-S1.

**The mechanical check (guard G-BAN, section 11.1).** Input: the status record, the map of record and the partition of record at the hashes G-gen's record of record names; the fingerprint file by hash; and every file of a teaching role by hash, each with its role. Steps, all by code, none by judgement: (1) the three records' hashes equal the pinned ones; (2) the allowlist is rebuilt from the status record and the five entries of B1, and its hash equals the frozen allowlist's; (3) every item of every file is covered by the entry of that file's role, and for entries 1 and 5 its recorded global cluster equals the status record's `global_cluster` for its lineage; (4) B2's regeneration; (5) B3's screen against the fingerprint file, and B3's static test; (6) no file of any teaching role lists an item whose `cluster_part` is B or none; (7) no file of role "scored only" is in the input list of a training step. It runs at S1-b0 on the generated items, at S1-b1 on the accepted material, at the freeze, at the launch preflight (hashes only) and at the start of every training task (the material's hash against the freeze record, which is G-ID's check). A test plants, one at a time, a part-B registered lineage, a part-B NOT REGISTERED lineage, a no-part lineage tied to a part-B group, a part-A NOT REGISTERED lineage, a mislabelled item, an item indexed after rejection, a text that carries a banned lineage's template text, a public calibration item passed to a training step, and a changed status record, and requires a refusal for each. A further test passes the specification's own calibration set of section 8.2 through the guard and requires that it is admitted.

**Guard G-PARTB (section 11.1; rewritten for H14 (b) and review findings R6 and R8).** It is enforced at the input-output choke point, by content and not by path:

1. The choke point refuses any P11-S1 stage, the analysis included, that asks for an M0 item file or score record of part B.
2. It refuses any record in which the part of any item, resolved from the partition of record by the item's global cluster id, is B or cannot be resolved. A record pooled over parts A and B is therefore refused whatever its path or name.
3. Two processes are excepted, each a single audited module outside every teaching, calibration and analysis walk: the rendering step of rule B3, which reads banned builders and writes the fingerprint file only; and, if M0 delivers a development score record pooled over the parts, an extraction step that reads it and writes the part-A rows only, with counts. Nothing else opens what they read.
4. At S1-b0 and at the freeze, the input list of every calibration, selection, diagnostic, simulation and plan record is checked by rule 2, and a miss is a refusal.

**What the check does not settle, stated.** (1) Text from other sources that happens to exercise a part-B procedure (a background window that sorts a list; a teacher's answer that uses a binary search on its way) is caught only where it carries a banned lineage's template text. The addendum leaves that question to M1.5's specification (section 3 item 4); for P11-S1 it is decision H15. (2) The ban covers the four private evaluations. The public retention parts may contain a part-B procedure (addendum section 3 item 7); they are never trained on here. (3) Part A is one borderline group: what is taught is, by the auditor's own judgement, near other part-A procedures, and by the partition's rule not near any part-B cluster (a borderline pair is kept in one part). (4) The pretrained backbone and the teacher have seen whatever their own training held; no check here reaches that. (5) A banned lineage with no rendering available is not screened, and is named.

## 7. Replicates, cells and seeds

**Five training seeds per order** (initialisation and batch order). A cell is one (order, seed). Teaching material and evaluation items are the same in every cell. **Common random numbers:** one batch-order stream per (order, seed) is shared by every arm, and only the initialisation differs per arm; this tightens the spread of paired differences at no cost. Arms 0, 0-fp32, 0-big and R have no seed and are scored once. Draft 1 had three seeds per order pooled over two orders; with the seed now a sampling unit (section 9.1) three give a bound on 2 degrees of freedom, which cannot carry a 5-point margin unless the spread between seeds is under about 0.01.

**Seed blocks asked for (a proposal; the allocation and the checker run are the auditor's, in a new registry revision).** Read against `SEED_REGISTRY_R4.md` section 5 item 3; revisions 5 to 7 were searched by pattern only (no hit for these blocks in revision 5 by the reviewer, in revision 7 by the drafter; revision 6 not searched). ADR-0030's draft proposes 310001–319999 and 939001–939999; M0 asks for 400001–409999 and 953001–953999.

| Role | Value |
|---|---|
| Data: evaluation draw 410001; D_cal 410002; teaching items 410003; facts and question forms 410004; accepted-item draw 410005; WikiText windows 410006; bootstrap 410007; power simulation 410008; **order draw 410009**; calibration facts 410010; relabellings of the dependence diagnostic 410011 and the error simulation 410012 (section 9.7; new in draft 11, inside the block already asked for); rehearsal draws 419001–419099 | **410001–419999** |
| Initialisation: registered cells 341001 + 100·(order − 1) + 10·(seed − 1) + arm index; calibration 341901; spare calibration repetitions 341903–341909; rehearsal 341902; test mode 341998, 341999 | **341001–341999** |
| Test seeds | **954001–954999** |

Streams are derived by SHA-256 of a seed with a text label, never by adding to a seed (a static test). The band 4,100,000,000–4,100,999,999 is not used and no value here maps into it under the registry's rules. Other drafts of today may ask for the same blocks; the checker decides, and no seed is consumed before it.

## 8. Calibration, the look-up threshold and the pilot (before the freeze; calibration seeds and calibration items only)

### 8.1 Rate search: stated grids, one edge rule, one criterion, equal budget

| Arm | Learning rates | Two-way structural option |
|---|---|---|
| H | 1e-3, 3e-3, 1e-2 | Read site after block ⌊B/3⌋ or ⌊2B/3⌋ |
| A (and D2) | 1e-4, 3e-4, 1e-3 | LoRA on q and v, or on every linear layer |
| D1 | 3e-6, 1e-5, 3e-5 | All blocks trainable, or the upper half |

- **Budget, equal for every arm:** 3 rates × 2 options × 2 capabilities = 12 trainings of U_cal = 500 updates, plus at most 2 edge runs.
- **Edge rule, the same for every arm:** if the selected rate is the lowest or highest of its grid, one further rate a factor of 3 beyond it is run, once per arm and capability; if it is selected it is used and EDGE OF GRID is printed on the arm's lines.
- **Selection criterion, the same for every arm.** Per arm and capability: among the settings whose mean score on the 300 base calibration items is not more than 0.05 below arm 0's, the setting with the highest score on the capability's 300 D_cal items. If no setting meets the retention condition, the one with the smallest drop is taken and CALIBRATION RETENTION CONDITION NOT MET is printed. Draft 1 had no criterion; a gain-only criterion would push the adapters and dense training to rates that hurt their retention and so favour the hybrid. **Printed beside it (draft 11; review note 11):** the mean on the base calibration items of each of the four evaluations separately, with CALIBRATION DROP ON ONE EVALUATION (name) on the arm's lines where a selected setting is more than 0.05 below arm 0 on any one of them, so that the pooled mean cannot hide a regression on one evaluation. The criterion itself is unchanged.
- **Structural option:** one per arm, for both capabilities: the option with the lower sum of ranks of its best setting over the two capabilities; ties to the first listed.
- The selector heads of arms A and D2 have no search and one fixed setting (section 4.10).

### 8.2 Calibration items

300 D_cal items per gain part (F-para and P-in); 2,048 calibration facts taught and asked in the same way as F; 300 base calibration items: 75 from each of L1, K1 and K2's public reserves, and 75 from part A of the untaught private evaluations, from registered lineages of clusters with no lineage in the teaching material. The base items are scored and never trained on; they are entries 4 and 5 of the allowlist of section 6B, so guard G-BAN admits them. **No calibration item comes from a part-B cluster (section 6B, rule B5).**

### 8.3 Confirmation runs and the pilot gate

For each arm and capability, one training at the full U at the selected setting, on the calibration seed. It gives the NOT CONVERGED flag, the paired outcomes for the power simulation, and the **pilot**:

- **NOT STARTED: PILOT (HYBRID DOES NOT LEARN FACTS)** if arm H's calibration score on F is below γ_F/2 above arm 0's. The registered run does not start; the H-oracle diagnostic, run beside it, says whether rows could hold the facts when addressed by rule. The question returns to the human lead.
- **NOT STARTED: PILOT (NO ARM LEARNS THE PROCEDURE)** if no trained arm reaches γ_P/2 on P.
- Arm H below γ_P/2 on P while another arm reaches it does **not** stop the run: that is the scientific question, and it is answered on registered items.
- Any other arm's pilot shortfall is printed and stops nothing.

A pilot stop is a calibration finding. It is recorded with its numbers and is not a registered verdict. The rule is matter L4 of section 17; its numbers are the human lead's (decision H8).

### 8.4 Validity of calibration (ADR-0025 section 7.1 rule 4, carried)

A calibration record holds the SHA-256 of every training and scoring code file and of the thresholds file. It is valid only for those hashes. A change to any of them after a calibration output exists invalidates the calibration, which is then repeated on a spare seed (at most two repetitions; each kept). **Caps and bounds live in a separate file** (`configs/p11s1_caps.toml`) that is outside the calibration identity, so that a change of a resource bound by the human lead does not touch it (Part T, changelog row 34).

## 9. Readings, thresholds and statistics

Every number is a proposal until the human lead confirms it, before the freeze (decision H8).

### 9.1 Scores, units and bounds

A score is the mean of M0's item scores in {0, 1}. Every comparison is paired on identical items, **within one order**.

**Two sampling units enter every bound: the items, under M0's rule, and the training seed.** For a comparison in order o, let D_r be the mean paired difference in cell r (r = 1…5), D̄ their mean and s_c² their sample variance. Let SE_items be the standard error of the item-level values averaged over the five cells, computed **with M0's sampling unit and strata exactly as M0's freeze record has them**: as approved with addendum 1, **the cluster of a private part is the global cluster of the map of record; a private part is one stratum; and, every private part having fewer than 30 clusters, the error is the cluster-robust one in the CR1 form (the sample standard deviation of the cluster means, divisor G − 1, over √G) with a t quantile on G − 1 degrees of freedom. A part of one cluster has no standard error and no bound.** Public parts keep M0's clusters and strata and the cluster bootstrap with 10,000 resamples. Then

SE = √(s_c²/5 + SE_items²), and the one-sided 95 % bounds are D̄ ∓ t(0.95, 4)·SE = D̄ ∓ 2.132·SE,

with the smaller of 4 and M0's own degrees of freedom when M0's small-cluster branch applies. The sum counts the interaction of seed and item twice; that errs on the wide side and is accepted. For a comparison with an arm that has no seed, s_c² is taken over the seeded arm's cells. **Where neither side has a seed** (arm R against arm 0, for arm R's own acquisition and retention readings), there is one cell: s_c² is zero because nothing was seeded, the bound uses SE_items alone with M0's quantile for that part (the normal quantile 1.645 where M0 gives no degrees of freedom), and the every-cell conditions reduce to that one cell. **On a private part that one-cell bound is M0's rule, which has no seed term and so no slack (section 9.7); every such reading is EXPLORATORY.** **Where a seeded arm has fewer than its five cells** (a cell stopped, for example on a non-finite value), every reading and comparison that uses that arm in that order is **INCONCLUSIVE (CELLS MISSING)**: no bound is computed on fewer cells, no cell is replaced, and nothing defaults in any arm's favour. Per-cell values, per-cluster, per-lineage and per-task differences with their intervals are printed beside every part, and the number of clusters and the degrees of freedom beside every private figure.

**Every-cell conditions, symmetric.** A directional reading also needs every one of the five cells on its side: AHEAD needs D_r > 0 in every cell; BEHIND needs D_r < 0 in every cell; HOLDS needs D_r above minus the margin in every cell; FAILS needs D_r < 0 in every cell. A bound that points one way while a cell points the other reads INCONCLUSIVE.

### 9.2 Thresholds

| Symbol | Meaning | Proposed |
|---|---|---|
| γ_F, γ_P | The least gain over the untouched model that counts as acquired | 0.20, 0.05 |
| μ | The smallest difference between two arms that matters | 0.03 |
| ε | The band of LEVEL | 0.05 |
| ρ | Retention margin for a taught capability | 0.05 |
| δ_e | Retention margin for untaught evaluation e | M0's: **0.03 for every evaluation**, fixed by the human lead on 2026-11-30 (not a proposal of this draft) |
| σ_plan | Planning value of the spread between seeds, for the power statement only | 0.015 |

**σ_plan is an unverified planning value.** Its basis is the drafter's and the reviewer's recollection that the spread of small-data fine-tuning between seeds is often one to a few points [D]; nothing was measured. It **cannot be checked before the freeze**, because calibration and the confirmation runs use one seed. It enters the power statement and nothing else: no bound, margin, threshold or label uses it. The spread measured in the registered run is printed per arm and part, with **SEED SPREAD ABOVE PLAN** where it exceeds σ_plan. If it is larger, more readings come out INCONCLUSIVE and that is the result: no threshold or margin is relaxed, no seed is added, and no cell is dropped.

**δ_e and the sampling-unit rule are M0's.** The configuration carries no value for either in registered mode: the code refuses to start a registered stage until M0's freeze record supplies them. On the toy and in dry rehearsals placeholder values are used, both sampling-unit rules are exercised, and every record written with a placeholder is marked PLACEHOLDER and cannot be read by the registered analysis. **State on 2026-11-27:** the sampling-unit rule is decided (section 9.1; lineages as strata not taken) and is registered with M0's plan at M0's freeze; δ_e is fixed at 0.03 for every evaluation (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_16.md` on `claude/m0-impl`), before any model has scored any item; it is not to be changed after a score exists (ADR-0033 section 14). The registered code still takes it from M0's freeze record and from nowhere else.

**The untouched reference of an arm:** arm 0 for H, A and R; arm 0-fp32 for D1 and for H-fp32; **arm 0-big for D2**, for acquisition and for retention alike.

### 9.3 Per-arm readings, per order

- **ACQUIRED (arm X, capability c):** on c's gain part, right after c's own step, the lower bound of (X − X's untouched reference) is above γ_c and D_r is above γ_c/2 in every cell. Otherwise NOT ACQUIRED.
- **Retention on one part:** **HOLDS** if the lower bound of (after − reference) is above −ρ (RET-SEQ; reference: the same cell right after step 1) or −δ_e (RET-BASE; reference: the arm's untouched reference) **and D_r is above that same negative margin in every cell**. **FAILS** if the upper bound is below the negative margin **and D_r is below 0 in every cell**. Otherwise **INCONCLUSIVE**. These are the every-cell conditions of section 9.1, written out; there is no other. RET-SEQ on a capability not acquired: NOT EVALUABLE (NOT ACQUIRED), counted as INCONCLUSIVE.
- **Retention on a private part (draft 11; review finding B1).** Where the part is a private part (the gated private RET-BASE part; RET-SEQ when the procedure is taught first), the reading is **FAILS** by the rule above or **INCONCLUSIVE**. It is never HOLDS. Where the bound and the cells would have met the HOLDS rule, the reading is **INCONCLUSIVE (PRIVATE PART: AN INTERVAL ABOVE THE MARGIN IS NOT A PASS)**, the interval is printed, and nothing counts it as a pass. Reason: a lower bound of (arm − S₀) above −δ_e on a private part is the NO HARM test by another name, and ADR-0033 addendum 1, section 6, forbids P11 to take NO HARM on a private part at a margin that M0 reads NOT EVALUABLE. RET-SEQ on P-in is treated the same way, because its error rate is as unverified (section 9.7). A FAILS there is EXPLORATORY and is not a confirmed deficit; it still makes the arm's status FAILS, which can only remove a favourable reading.
- **RETENTION NOT CHALLENGED (H21 (b), provisionally favoured; binding).** An arm that did not ACQUIRE the second-taught capability keeps the first trivially. For such an arm a status that would be HOLDS is NOT EVALUABLE (RETENTION NOT CHALLENGED), counted as INCONCLUSIVE in every relation it enters. A status of FAILS stays FAILS: draft 11 states this so that the rule cannot hide a failure and can only remove favourable readings. If the decision record does not carry H21 (b), it is a flag on line H only, as in draft 10.
- **Retention status of arm X in order o:** HOLDS if RET-SEQ and all four gated RET-BASE parts HOLD; FAILS if any FAILS; otherwise INCONCLUSIVE. Parts are named. A fourth value, **INCOMPLETE (PRIVATE PART NOT SCORED)**, exists for the reduced arm D2 only. It is in the enum and in the synthetic registry and enters no relation: the reduced line uses RET-SEQ alone. **Because the private gated part can never read HOLDS, no arm's retention status is HOLDS at M0's registered counts: it is INCONCLUSIVE or FAILS, and EXPLORATORY.**

### 9.4 Hybrid against an alternative C, per order, then over the orders run

**On one gain part, in one order** (first match wins):

1. **NEITHER ACQUIRED** if neither H nor C acquired the capability.
2. **AHEAD** if H acquired it, the lower bound of (H − C) is above 0, D̄ ≥ μ, and every cell is above 0.
3. **BEHIND** if the upper bound is below 0, D̄ ≤ −μ, and every cell is below 0.
4. **LEVEL WITHIN ±0.05** if the lower bound is above −ε and the upper bound below +ε. A true difference between 0.03 and 0.05 can read LEVEL; the label carries its band for that reason.
5. **INCONCLUSIVE** otherwise.

The compared quantity is the two systems' scores on the part. For line D2 this lets the sibling's pretraining count, as it would for a user; the sibling's untouched score is printed beside it.

On line D1 the hybrid's scores are its float32 scores (section 4.9), and "H acquired" on that line means H-fp32 against arm 0-fp32.

**Over the orders run** (two in Tiers 1 and 2, one in Tiers 3 and 4), for each part: **BEHIND** if BEHIND in any order; else **AHEAD** if AHEAD in every order; else **LEVEL** if every order reads AHEAD or LEVEL; else **INCONCLUSIVE** (NEITHER ACQUIRED in any order counts here and is named). Retention statuses combine the same way: an arm HOLDS only if it HOLDS in every order run, FAILS if it FAILS in any, else INCONCLUSIVE.

**Gain relation G(C)** over the two gain parts:

| Parts | G(C) |
|---|---|
| At least one AHEAD and at least one BEHIND | MIXED |
| At least one BEHIND, none AHEAD | BEHIND |
| No BEHIND; at least one INCONCLUSIVE | INCONCLUSIVE |
| No BEHIND, no INCONCLUSIVE; at least one AHEAD | AHEAD |
| Both LEVEL | LEVEL |

G(C) includes P-in and is EXPLORATORY. The relation on F-para alone is CONFIRMATORY; it is printed in the confirmatory block as a part relation, never as a line label.

**Retention relation Rt(C)**: H HOLDS and C FAILS: AHEAD. Both HOLD: LEVEL. H FAILS and C HOLDS: BEHIND. Both FAIL: BOTH FAIL. Any other pair: INCONCLUSIVE. **At M0's registered counts no status is HOLDS (section 9.3), so Rt(C) can be BOTH FAIL or INCONCLUSIVE and nothing else.**

**For the reduced arm D2** the relation is taken on RET-SEQ alone: the hybrid's RET-SEQ reading against D2's, by the same five rows. D2's public RET-BASE readings are printed beside it and enter no label.

### 9.5 Power at the planned sizes, at M0's registered cluster counts (corrected in draft 11; every figure is arithmetic or simulation on synthetic data, none is measured)

**Whose figures.** Draft 10's table was the drafter's arithmetic. Two independent recomputations now exist, both by `arbor-auditor` contexts with their own code: the review of draft 10 (`draft10_review1/power_check.py` and `power_check_extra.py`; 40,000 draws per configuration) and the statistical audit (`draft10_statistics_and_cost_audit/s2_power_v2.py`, `s7_powercheck.py`, `s7b_item_unit_holds.py`). Every figure of draft 10 reproduces **except two rows**, which were wrong in the direction that makes a favourable reading look more reachable. Where the three differ, the table prints the independent figures and says whose they are. "N" is a normal approximation, "S" a simulation of the bound alone, "S+" a simulation with μ and the every-cell conditions.

**Method.** d is the share of items on which two systems differ; **τ is the standard deviation between clusters of the paired difference under test**, unknown until models are scored (ADR-0033's planning worst case is 0.10); G is the number of clusters of the part. Seed spread σ_plan = 0.015, five seeds, n = 1,500 items. For a private part SE² = σ_plan²/5 + d/n + τ²/G, with the t quantile on the smaller of 4 and G − 1 degrees of freedom (2.132; 2.353 at 4 clusters). The normal approximation is accurate to about 0.01 at τ = 0.05; at τ = 0.02 the μ and every-cell conditions cost about 0.04 of power (the audit's note N2).

Draft 9's three columns stay withdrawn (draft 10, section 18.8, row 3).

| Reading | Unit is the item or passage: F-para, L1, K1, K2 | Private part, G = 13 (C1's part A) | G = 8 (R2's and M1's part A) | G = 4 (R1's part A; R1 is not a candidate for P under H13 (b), and is 4 clusters as a retention part) |
|---|---|---|---|---|
| Half-width of the one-sided bound on a gain difference, d = 0.20, at τ = 0 / 0.02 / 0.05 / 0.10 (reproduced exactly by both) | 0.028 | 0.028 / 0.031 / 0.041 / 0.066 | 0.028 / 0.032 / 0.047 / 0.081 | 0.031 / 0.039 / 0.067 / 0.122 |
| Smallest true lead read AHEAD with power 0.8, the bound alone, same τ (reproduced by both) | 0.040 | 0.040 / 0.043 / 0.057 / 0.092 | 0.040 / 0.045 / 0.066 / 0.112 | 0.043 / 0.053 / 0.091 / 0.165 |
| The same with μ and the every-cell condition (the review, S+; the audit gives 0.041 at the item unit) | 0.042 | 0.043 / 0.045 / 0.058 / 0.092 | 0.043 / 0.047 / 0.066 / 0.113 | 0.046 / 0.056 / 0.093 / 0.170 |
| **Largest τ at which LEVEL WITHIN ±0.05 is read with power 0.8 when there is no true difference. Draft 10 printed 0.037 / 0.029 / 0.016: wrong.** Those are the τ at power 0.60: the draft counted one of the two bounds LEVEL needs | no cluster term; LEVEL at no difference has power 0.89 (review: N 0.893, S 0.887; audit: 0.89) | **0.022** (review N and audit); **0.019** (review S) | **0.017** (review N and audit); **0.015** (review S) | **0.007** (review N 0.0066 and audit); **not reachable** by the review's simulation: power 0.785 even at τ = 0 |
| Smallest gain over the untouched model read ACQUIRED (γ_P = 0.05) with power 0.8, d = 0.30, at τ = 0.02 / 0.05 / 0.10 (reproduced by both) | — | 0.10 / 0.11 / 0.15 | 0.10 / 0.12 / 0.17 | 0.11 / 0.14 / 0.22 |
| **Retention on an untaught evaluation HOLDS at δ_e = 0.03: power of one test at no true change. Draft 10 printed "about 0.76 (a tenth of the items change), about 0.94 (a thirtieth)": those omit the every-cell condition** | **With the every-cell condition: 0.74 (d = 0.10) and 0.86 (d = 0.03)** (review S+ 0.736 and 0.862; audit 0.737 and 0.860). The every-cell condition alone caps the figure at **0.891** as d goes to 0 (review). At a seed spread of 0.03: about **0.37 and 0.40** (audit). The conjunction needs 0.956 per test | d = 0.15, at τ = 0 / 0.05: **0.63 / 0.34** (review S+) | **0.64 / 0.28** | **0.57 / 0.20** |
| For comparison only, at a margin of 0.05 (draft 9's planning value; **not the margin**): largest τ of the retention difference at which the conjunction's power is reached, d = 0.15 (reproduced by both) | about 0.97 to 0.99 per test | 0.016 | 0.013 | 0.004 |
| False AHEAD on one part when there is no true difference, normal and independent cluster effects (review S+) | 0.012 | 0.024 at τ = 0.05 | 0.028 / 0.033 at τ = 0.05 / 0.10 | 0.047 at τ = 0.10 |

With the shared clusters of H12 (a) excluded and R1 not a candidate for P, the private retention part has: C1 12 clusters (P is R2) or 11 (P is M1); R2 7 (P is M1 or C1); M1 7 (P is R2) or 6 (P is C1); R1 4 whatever P is. At the margin of 0.03 that changes nothing in the retention row.

**What this means, plainly.**

- **F-para is as draft 9 planned it.** M0's cluster counts do not touch it. A lead of 0.04 is read AHEAD with power 0.76 and a lead of 0.05 with 0.93 (simulation paragraph below); LEVEL at no difference with 0.89.
- **Retention on untaught evaluations is read at δ_e = 0.03, and at 1,500 items and five seeds that is underpowered on every part.** On a public set, an arm that truly changes nothing passes one test in about 74 to 86 cases in 100, and never in more than 89, against the 96 the five-test conjunction needs. **Under draft 9's declaration rule every gated retention part, the public ones included, would therefore be declared NOT EVALUABLE (UNDERPOWERED), whatever share of the items an arm changes** (review finding R3; draft 10's "unless that share is very small" was wrong). RET-SEQ keeps its own margin ρ = 0.05.
- **On the procedure, the lead the study was sized for (0.04 to 0.05) can be read only if the clusters barely differ** (τ of about 0.02 or less). At τ = 0.05 the smallest readable lead is about 0.06 to 0.07; at the planning worst case of 0.10, about 0.09 to 0.11. **LEVEL needs τ under about 0.015 to 0.022**, not the 0.03 to 0.04 draft 10 stated.
- **A private retention part would read HOLDS, with no true change, in about 57 to 64 cases in 100 if its clusters did not differ at all, and in 20 to 34 at τ = 0.05** (the review, d = 0.15); the audit's table gives 4 to 40 over τ of 0.05 to 0.10 and d of 0.03 to 0.15. Draft 11 does not let it read HOLDS at all (section 9.3).
- **The unfavourable readings stay reachable.** BEHIND and FAILS need a large effect, not a small spread. On a private part they are exploratory as well (section 9.7).
- **More items do not help.** The term τ²/G does not shrink with n; no size P11-S1 controls makes a private part powered.

**The simulation, stated so that it can be re-run (for a part whose unit is the item, which is F-para).** Each of 20,000 draws (seed 410008, stream label `ahead_power_every_cell`) makes five cell values D_r = lead + e + s_r: e is one normal draw with variance d/n (d = 0.20, n = 1,500), **shared by the five cells because they score the same items**; s_r are five independent normal draws with standard deviation σ_plan = 0.015. From them D̄, s_c², SE = √(s_c²/5 + d/n) and the bound D̄ − t(0.95, 4)·SE are computed, and AHEAD is counted when the bound is above 0, D̄ ≥ μ = 0.03 and every D_r is above 0. The implementer's run of this gives 0.76 at a lead of 0.04 and 0.93 at 0.05; the drafter's own run with other code and 200,000 draws gave 0.759 and 0.925, and 0.011 with no lead; the audit's, with its own code and 200,000 draws, 0.7582, 0.9255 and 0.0118. If the item error were fully independent between cells the figure at 0.04 would be 0.81 (audit: 0.8116); the truth lies between, and 0.76 is the stated planning figure. **Why draft 4 printed 0.71:** it multiplied the approximate power without the condition (0.77) by a probability that all five cells are above 0 (0.916) which had been computed as if each cell carried its own independent item-sampling error and as if the condition were independent of the bound. With the same items in every cell that error is shared, and the condition then costs almost nothing.

**The retention conjunction** for one arm in one order is five tests (RET-SEQ and four gated parts). Its private part cannot read HOLDS (section 9.3). **So no arm's retention status is HOLDS, every arm's status is INCONCLUSIVE or FAILS, and no line can read LEVEL or HYBRID AHEAD** (section 10.3). The public parts and RET-SEQ on the facts are read part by part in the confirmatory block.

**Freeze rule (guard G-POWER).**

- **F-para.** The freeze refuses if F-para is NOT EVALUABLE (UNDERPOWERED) under M0's rule as frozen, because the one confirmatory gain reading could then not be read. Unchanged. Draft 9 did not say which lead is F-para's "margin" for that declaration. The lead does not fill that gap: it decides whether the study can run, so it is a number of decision H8 (section 17.2, item 15), to be recorded with the others before M0 produces any model score.
- **P-in (H10, gain side, as the human lead directed on 2026-11-30, on his five conditions).** For P-in the declaration made before any score and the refusal are replaced by figures printed at the freeze and put before him at Decision 2: for the registered G of evaluation P and for τ of 0.02, 0.05 and 0.10, the smallest lead read AHEAD and the smallest gain read ACQUIRED with power 0.8, the largest τ at which LEVEL is read, **and the error rate of the registered rule under the shapes and correlation structures of section 9.7**. Every bound, margin, every-cell condition and threshold stays as it is. Every reading on P-in is EXPLORATORY and carries UNDERPOWERED AT THE REGISTERED CLUSTER COUNT (section 1A). **This sets aside, for P-in, the power rule of ADR-0032 section E2 item 3** (a part that cannot reach the registered power is NOT EVALUABLE (UNDERPOWERED)), which section 2 names as binding. It leans toward running and toward printing readings that rule would withhold. It is therefore listed as his to confirm with the departure named, with "decline" as an option (section 17.2, item 1). **If the decision record does not carry it, draft 9's refusal is in force and the freeze refuses.**
- **Retention parts.** On the public parts, H22 (a), which he provisionally favours, lets the registered bound decide, with the power printed beside it and the field UNDERPOWERED AT THE REGISTERED MARGIN; that also sets aside ADR-0032 E2 item 3 for those parts and is his to confirm on the same terms (section 17.2, item 3). On the private part nothing is set aside: it cannot read HOLDS.

Further limits, stated:

- **If the spread between seeds is 0.03 instead of 0.015**, one public retention test at no true change passes in about 37 to 40 cases in 100 (audit). Draft 10's "0.80 to 0.85" was computed at the withdrawn margin of 0.05 and was stale. Five seeds cannot rescue a noisy training procedure. The measured spread is printed (section 9.2).
- **Several lines (corrected; review finding R4).** With no true difference anywhere, the chance that some gain part reads AHEAD is, by Boole's inequality: on the three F-para parts of Tier 4, at most 3 × 0.012 = 0.04; on the three P-in parts as well, with normal and independent cluster effects, at most about **0.12 to 0.18** for τ of 0.05 to 0.10 (the review's figure; draft 10's 0.07 assumed item units for every part). Under the shapes of section 9.7 the P-in share is larger: the audit's worst false AHEAD on one teaching part is 0.06 at τ = 0.05 and 0.12 at 0.10 for R2 and M1, 0.04 and 0.05 for C1. No summary label "AHEAD OF SOME ALTERNATIVES" is reachable in draft 11 (section 10.4), so no label carries the figure; it is printed in the exploratory block beside the P-in relations.
- **In the choice of P**, M0's bounds on a private part are t bounds on G − 1 degrees of freedom with no seed term, and so with no slack (section 9.7).

**Rule.** Before the freeze the code repeats the power figures by simulation from the paired outcomes of the confirmation runs on D_cal, each arm from its own outcomes, with M0's simulation code once it has passed its known-truth gate, under M0's rule as frozen. Sizes may be raised, never lowered, inside the generators' capacity and the cost rule; the hours saved by not scoring the held-out clusters are not used to raise any. For a private part the simulation needs τ, and D_cal (300 items of P-in, 23 to 38 per cluster; 75 base items) cannot estimate it; the figures are therefore printed at the three planted values of τ above and at the upper bound of the 90 % interval of ADR-0033 choice 18 (b) where that is computable. **The registered error simulation of section 9.7 is run at the same time, and both sets of figures go to the human lead at Decision 2.** None of them decides a reading after the freeze.

### 9.6 Controls and diagnostics (printed; in no label except where stated)

- Memory off: arm H with every gate at zero equals arm 0 bit for bit (gate G-ATT).
- Values permuted within a block; the selector's confusion table; the share of base items on which arm R retrieved anything.
- Addressing: the number of distinct rows that take 95 % of the read weight on each gain part, and the share of positions on untaught text where the no-read entry holds more than half the weight. Fewer than 5 % of a block's rows carrying 95 % of the weight prints **ADDRESS COLLAPSE** on line H.
- **LOOK-UP SUFFICES (P)** if arm R acquires P.
- Item-level regressions against the untouched reference, per part.

### 9.7 Small-cluster inference and independence between clusters: the independent audit's results, and what is registered because of them (new in draft 11)

The human lead's conditions 1 and 2 of 2026-11-30 asked for the power calculations to be reproduced independently, the small-cluster inference assumptions to be tested, and the independence of the connected group of part-A clusters to be investigated. The audit is `docs/reviews/adr-0034-p11-s1-2026-11-23/draft10_statistics_and_cost_audit/STATISTICAL_JUSTIFICATION.md` (`arbor-auditor`, Claude Opus 5.5 by its own header; synthetic data and M0's item-side records only; 20,000 replicates per cell, Monte Carlo error 0.0015 at a rate of 0.05). Its figures are carried here as that audit's figures. The drafter recomputed none of them. They are simulation results under stated models, not measurements of any system.

**1. Small-cluster inference (the audit's part 2).** The rate at which a part reads HOLDS when the true change is exactly −0.03, and so should not, at d = 0.20:

| Part | Normal effects, τ = 0.05 / 0.10 | Left-skewed effects | One cluster carries the deficit | M0's rule (one cell, no seed term), normal; worst shape at τ = 0.05 / 0.10 |
|---|---|---|---|---|
| 3 to 5 clusters (generic) | 0.039 to 0.046 | 0.08 to 0.12 | **0.14 to 0.15 / 0.27 to 0.30** | 0.047 to 0.051; 0.18 to 0.19 / 0.28 to 0.31 |
| 8 clusters (generic) | 0.032 / 0.031 | 0.054 / 0.067 | **0.091 / 0.134** (0.167 with mixed discordance) | 0.049; 0.147 / 0.277 |
| 13 clusters (generic) | 0.027 / 0.025 | 0.039 / 0.041 | 0.059 / 0.057 (0.071 with mixed discordance) | 0.051; 0.115 / 0.152 |
| R1's teaching part (4 clusters, 5 lineages) | 0.042 / 0.045 | 0.069 / 0.094 | **0.092 / 0.217** | 0.050; 0.112 / 0.232 |
| R2's teaching part (8 / 9) | 0.031 / 0.031 | 0.048 / 0.059 | **0.070 / 0.107** (worst) | 0.050; 0.104 / 0.177 |
| M1's teaching part (8 / 15) | 0.034 / 0.032 | 0.049 / 0.059 | **0.073 / 0.118** (worst) | 0.052; 0.111 / 0.191 |
| C1's teaching part (13 / 17) | 0.024 / 0.022 | 0.034 / 0.039 | 0.044 / 0.059 (worst) | 0.050; 0.084 / 0.122 |
| The retention counts after H12: 7 / 11 / 12 clusters | 0.035 / 0.025 / 0.025 at τ = 0.05 | — | worst 0.103 / 0.074 / 0.065 at τ = 0.05; 0.175 / 0.090 / 0.081 at 0.10 | 0.050; 0.158 / 0.130 / 0.122 at τ = 0.05 |

What the audit concludes, and this specification adopts as its reading:

- **Under normal or symmetric cluster effects the registered P11 rule is conservative at every count tested** (0.022 to 0.046). The slack comes from the seed term and from capping the degrees of freedom at 4.
- **It is anti-conservative where the effect is concentrated in one or a few clusters on the side of the claim**, which is plausible for teaching effects. False AHEAD at no true difference behaves the same way (worst on the teaching parts: R1 0.089 / 0.227; R2 0.057 / 0.116; M1 0.060 / 0.121; C1 0.043 / 0.053 at τ = 0.05 / 0.10).
- **The unfavourable readings fail in the mirror case.** False FAILS reaches 0.08 (C1) to 0.25 (R1) on the registered teaching parts at τ = 0.10, and up to 0.31 at 3 to 5 clusters when a benefit sits in a few clusters or effects are cut off at floor or ceiling. A FAILS or BEHIND on a private part is therefore not a confirmed deficit either.
- **M0's rule has no slack.** It is exact under normality and reaches 0.31 under the same shapes. P11-S1 uses it wherever no seed is involved: arm R against arm 0 on a private part, and TEACHER AHEAD in the choice of P. The choice of P therefore rests on a bound with that behaviour. It chooses a procedure; it claims nothing.
- **No standard alternative removes this.** For an intercept-only model with equal cluster sizes CR2 with Bell–McCaffrey degrees of freedom is numerically identical to CR1; the wild cluster bootstrap tracks CR1; a normal-quantile CR0 is far worse; sign-flip randomisation cannot reject at 0.05 with 4 clusters or fewer (smallest attainable p 1/16 at 4). The problem is too little information, not the formula. The registered rule is not changed.
- At 4 clusters the rule's error control rests entirely on the normal model, which is untested (review note 14).

**2. The structure of the borderline group (the audit's part 3; M0's map of record).** The map has 99 borderline pairs, 80 edges between clusters, 92 clusters in 30 groups. The largest group has 57 clusters: **all 29 registered part-A clusters and 28 clusters with no registered lineage.** No registered part-B cluster is in it. Among the 29 there are 28 direct edges; using only those, the 29 fall into 8 components (13, 6, 4, 2, 1, 1, 1, 1). The single connected group exists through the 28 clusters with no registered lineage.

| Evaluation, part A | Clusters | Direct links among its own clusters | Components inside the evaluation |
|---|---|---|---|
| R1 | 4 | 0 of 6 pairs | 4 singletons |
| R2 | 8 | 2 of 28 | 6 |
| M1 | 8 | 4 of 28 | 4 |
| C1 | 13 | 15 of 78 | 3 (sizes 8, 4, 1) |

The map's recorded reasons for the direct links are of one form: a shared skeleton or sub-step with a different maintained state. Transfer or interference could plausibly run along them.

**Table 3. Distance from the private retention part to the taught clusters, after H12 (a)** (the audit's `s1c_taught_to_retention.py`):

| P | Retention part | Clusters | Distance to the nearest taught cluster |
|---|---|---|---|
| R2 | C1 | 12 | 8 at distance 1, 3 at 2, 1 at 3 |
| M1 | C1 | 11 | 5 at distance 1, 1 at 2, 2 at 3, 3 at 4 |
| C1 | R2 | 7 | 5 at distance 1, 1 at 2, 1 at 7 |
| C1 | M1 | 6 | 2 at distance 1, 1 at 3, 3 at 9 to 10 |
| R2 | M1 | 7 | 2 at 1, 1 at 2, 4 at 4 to 7 |
| M1 | R2 | 7 | 1 at 1, 2 at 2, 4 at 3 to 5 |
| R2, M1, C1 | R1 | 4 | at most 1 at distance 1; the rest at 2 to 8 |

**3. The registered rule under correlated cluster effects** (false HOLDS at the boundary, P11 rule, normal effects, τ = 0.05):

| Part A | A component common to the whole group (block correlation ρ = 0.1 / 0.3 / 0.8) | Correlation along the links only (ρ = 0.3 / 0.5 / 0.8) |
|---|---|---|
| R1 (4) | 0.058 / 0.096 / 0.217 | 0.042 / 0.045 / 0.052 |
| R2 (8) | 0.062 / 0.116 / 0.250 | 0.037 / 0.041 / 0.051 |
| M1 (8) | 0.062 / 0.119 / 0.252 | 0.044 / 0.054 / 0.074 |
| C1 (13) | 0.062 / 0.131 / 0.256 | 0.050 / 0.072 / 0.117 |

With a common component the rule exceeds 0.05 already at ρ = 0.1 in every evaluation. With correlation along links it holds up to about ρ = 0.3 for C1, 0.3 to 0.5 for M1 and 0.8 for R2 and R1. M0's rule, with no slack, exceeds 0.05 at ρ of 0.1 to 0.2 along links. Skew and correlation together were not simulated and would be worse than either.

**4. The reading this specification takes.** **Independence between part-A clusters is an untested working assumption. It is not a finding, and nothing here establishes it.** Three things count against it: the map's own auditor tied every part-A cluster to the others by chains of partial procedural overlap; transfer from teaching would plausibly be correlated along those ties; and the rule breaks at modest correlation. A private interval speaks, at most, to procedures exchangeable with these clusters inside this borderline group. That is why every private reading is EXPLORATORY and is printed beside the strictest count, one group, under which no interval exists (section 1A).

**5. Registered because of it.**

- **(a) The error simulation at the freeze** (seed 410012). Beside every private part, at its own registered G and lineage counts, the freeze prints the rate of false HOLDS, false AHEAD and false FAILS of the registered rule under: normal, left-skewed and right-skewed effects and one cluster carrying the effect, at τ of 0.02, 0.05 and 0.10; and block and link correlation at ρ of 0.1, 0.3, 0.5 and 0.8. 20,000 replicates per cell. The model is the audit's (`simcore_v3.py`), re-implemented by the implementer and checked against the audit's tables within Monte Carlo error by the auditor. The largest rate over the shapes at τ = 0.10 is the "x" of the exploratory wording. These figures go to the human lead at Decision 2 with the power figures. They change no threshold, bound or label.
- **(b) A dependence diagnostic on M0's reference-model records, fixed here before any model is scored.**
  - *Data.* M0's development scores **on part A** for the four models of set B: S₀, the sibling, the Qwen teacher and the GLM teacher. For each private evaluation separately, the accuracy of each model on each registered part-A cluster of that evaluation. No part-B record enters it (rule B5). No P11-S1 arm enters it.
  - *Statistic.* Double-centred residuals r_mg over models m and clusters g, so that each model's level and each cluster's difficulty are removed. For each pair of clusters i, j: s_ij, the mean over models of r_mi·r_mj. T_link is the mean of s_ij over pairs directly linked in the map of record minus the mean over the other pairs. R1 has no linked pair; for it T_mantel = −Pearson(s_ij, graph distance in the map).
  - *Reference distribution.* 999 relabellings of the clusters, the same relabelling for every model (seed 410011, stream label `dependence_relabel`). One-sided, level 0.05, one test per evaluation, four in all, with no correction for the four: a correction would lower a power that is already low, and the result gates nothing.
  - *When.* It is computed once, at S1-b0, from M0's records by hash, for all four evaluations whichever is P, before any P11-S1 arm is scored. It reads no P11-S1 score and enters no choice: not the choice of P, of the retention part, of a setting or of the tier.
  - *Its stated power* (the audit's `s6_diag.py`, 2,000 synthetic data sets per cell): size 0.04 to 0.06; at a link correlation of 0.3, **0.08 to 0.12 for R2, 0.10 to 0.18 for M1, 0.18 to 0.38 for C1**; at 0.5, 0.11 to 0.18, 0.17 to 0.32 and 0.34 to 0.69; for R1 it has no power at all (0.04 to 0.07 at every ρ).
  - *What it cannot see.* A component common to the whole group: the centring removes it, and with one group its variance is not identifiable from these data. Anything about the effects of teaching, which do not exist until P11-S1 scores. Independence: at these powers a result below the threshold means nothing.
  - *What its result does.* If T exceeds the threshold for evaluation e, every private reading of e is printed with "DEPENDENCE ALONG THE MAP'S LINKS DETECTED IN THE REFERENCE MODELS' RECORDS (EVALUATION e): READ AT THE STRICTEST COUNT, ONE GROUP, NO INTERVAL". If it does not: "DEPENDENCE DIAGNOSTIC: NOT DETECTED; POWER 0.08 TO 0.38 AT A LINK CORRELATION OF 0.3; BLIND TO A COMPONENT COMMON TO THE GROUP; NOT EVIDENCE OF INDEPENDENCE". **It can only strengthen a caution. It never upgrades an EXPLORATORY reading to CONFIRMATORY, changes no threshold and no label value, and removes no reading.**

## 10. Outcome rules (closed)

Labels are enumerated values in the records. Every line record holds its gain relation, its retention relation and its label as separate fields, and the summary is computed from the fields, never by searching text. **Every part reading, relation, line and summary record also holds its `evidence_class` (section 1A), computed by the analysis and never passed in.**

### 10.1 Terminal events that are not verdicts

| Label | When |
|---|---|
| NOT EVALUABLE (NO TEACHABLE PROCEDURE) | Section 5 |
| NOT EVALUABLE (TEACHING MATERIAL SHORT) | Section 5 |
| NOT EVALUABLE (ATTACHMENT NOT IDENTITY) | Gate G-ATT cannot be passed |
| NOT STARTED: PILOT (reason) | Section 8.3 |
| NOT RUN (PROJECTED COST ABOVE THE BOUND) | No tier and U fit (section 13) |
| NOT EVALUABLE (UNDERPOWERED) (parts) | Section 9.5, before any registered score |
| STOPPED AT A RESOURCE CAP BY DECISION (stage) | A stage paused at its cap and the human lead declined an extension, or the bound leaves no room. Completed records are kept; no label of 10.3 is printed from a partial run |
| ENGINEERING STOP (cause) | A code, environment, loader or guard failure |
| ENGINEERING STOP — NON-FINITE VALUE (arm, cell) | A loss, parameter or logit that is not finite. The cell is not retried with another seed |

### 10.2 Line H (always printed)

"H (order …): F ACQUIRED or NOT ACQUIRED; P ACQUIRED or NOT ACQUIRED; RETENTION HOLDS, FAILS (parts) or INCONCLUSIVE (parts); backbone retention gated on four evaluations, two monitored (none monitored in Tier 3); abstention is soft and rows read grow with the number of blocks", with MONITORED DROP, SEED SPREAD ABOVE PLAN, ADDRESS COLLAPSE, EDGE OF GRID and NOT CONVERGED AT U where they apply; and, new in draft 10, **RETENTION NOT CHALLENGED (SECOND CAPABILITY NOT ACQUIRED)** when arm H did not acquire the second-taught capability (an arm that learns nothing in the second step keeps the first trivially; section 4A, Q3; binding under H21 (b), section 9.3), **PRIVATE RETENTION PART IN THE TAUGHT PROCEDURE'S BORDERLINE GROUP; k OF ITS n CLUSTERS ARE DIRECTLY LINKED TO A TAUGHT CLUSTER** always (section 6.2), and COMPOSITION CONSTANT where it applies (section 4A.3). If no arm acquires either capability in any order: **NOT EVALUABLE (NOTHING ACQUIRED BY ANY ARM)** and no line below is printed. **Draft 11:** line H is EXPLORATORY as a whole, because its P and RETENTION fields rest on private parts, and at the registered counts its RETENTION field cannot read HOLDS. Its field for the facts is also printed in the confirmatory block. Line H also carries "HELD-OUT CLUSTERS: NOT SCORED IN THIS STUDY", the result line of the dependence diagnostic (section 9.7), and the name of any banned lineage that could not be screened (section 6B).

### 10.3 Lines A, D1, D2 and R: one label for every pair (G, Rt)

| G(C) ↓ / Rt(C) → | AHEAD | LEVEL | BEHIND | BOTH FAIL | INCONCLUSIVE |
|---|---|---|---|---|---|
| **AHEAD** | HYBRID AHEAD (GAIN AND RETENTION) | HYBRID AHEAD (GAIN) | TRADE-OFF (GAIN AHEAD, RETENTION BEHIND) | NEITHER RETAINS | INCONCLUSIVE (RETENTION) |
| **LEVEL** | HYBRID AHEAD (RETENTION) | NO ADVANTAGE SHOWN (LEVEL WITHIN ±0.05) | HYBRID BEHIND (RETENTION) | NEITHER RETAINS | INCONCLUSIVE (RETENTION) |
| **BEHIND** | TRADE-OFF (RETENTION AHEAD, GAIN BEHIND) | HYBRID BEHIND (GAIN) | HYBRID BEHIND (GAIN AND RETENTION) | HYBRID BEHIND (GAIN); NEITHER RETAINS | HYBRID BEHIND (GAIN) |
| **MIXED** | TRADE-OFF (GAIN MIXED: BEHIND ON part) | TRADE-OFF (GAIN MIXED: BEHIND ON part) | HYBRID BEHIND (RETENTION; GAIN MIXED: BEHIND ON part) | HYBRID BEHIND (GAIN, part); NEITHER RETAINS | HYBRID BEHIND (GAIN, part); RETENTION INCONCLUSIVE |
| **INCONCLUSIVE** | INCONCLUSIVE (GAIN) | INCONCLUSIVE (GAIN) | HYBRID BEHIND (RETENTION) | NEITHER RETAINS | INCONCLUSIVE |

Every label names its parts and orders. A HYBRID AHEAD label is possible only when the hybrid's own retention HOLDS. A TRADE-OFF is not an advantage. A line whose arm was not trained reads **NOT TESTED (COST)**; for D2 the untouched sibling's scores are printed beside the hybrid's.

**Which labels are reachable at M0's registered counts (draft 11).** The table is unchanged. With Rt(C) limited to BOTH FAIL and INCONCLUSIVE (section 9.4), a line can read only: INCONCLUSIVE (RETENTION); INCONCLUSIVE; HYBRID BEHIND (GAIN), alone or with "NEITHER RETAINS" or "RETENTION INCONCLUSIVE"; or NEITHER RETAINS. **No line can read HYBRID AHEAD of any kind, NO ADVANTAGE SHOWN (LEVEL WITHIN ±0.05), a TRADE-OFF or HYBRID BEHIND (RETENTION).** Every line label is EXPLORATORY, because G(C) includes P-in. This is the consequence of not taking a HOLDS on a private part. No label has been redefined to make a favourable one reachable; the only way to one is the departure listed as section 17.2, item 2, which is drafted as declined.

**The reduced line D2** uses the same table with its retention relation taken on RET-SEQ alone (section 9.4), and every label it prints is followed by **GAIN AND SEQUENTIAL RETENTION ONLY; LARGER MODEL'S BACKBONE RETENTION INCOMPLETE**. A HYBRID AHEAD on the reduced line still needs the hybrid's own full retention status to be HOLDS.

### 10.4 Study summary (first match wins; computed from the fields)

1. A terminal event of 10.1 or 10.2.
2. **HYBRID RETENTION FAILS (parts, orders)** if arm H's own retention status is FAILS.
3. **HYBRID BEHIND AN ALTERNATIVE (lines)** if any line has a gain relation BEHIND or MIXED, or a retention relation BEHIND. Every TRADE-OFF line falls here, because each has a deficit on one reading; the summary names it as a trade-off. (Draft 2 had a separate TRADE-OFF rule after this one, which could never be reached.)
4. **INCONCLUSIVE (lines)** if any line is INCONCLUSIVE.
5. **NO ADVANTAGE SHOWN** if no line carries HYBRID AHEAD.
6. **HYBRID AHEAD OF SOME ALTERNATIVES (named); NOT OF THE REST (named, with their labels)**; a line NOT TESTED (COST) is named as untested and a reduced line as reduced.
7. **HYBRID AHEAD OF EVERY REGISTERED ALTERNATIVE**, only when lines A, D1, D2 and R all carry HYBRID AHEAD and line D2 is the full line. Not available in Tiers 2, 3 and 4.

**Two blocks (draft 11; section 1A).** The rules above are computed as written, and their result is the **exploratory summary**: it is EXPLORATORY, it is printed in the exploratory block inside the exploratory wording, and at M0's registered counts it can reach rules 1 to 4 only (a terminal event; HYBRID RETENTION FAILS; HYBRID BEHIND AN ALTERNATIVE; INCONCLUSIVE). Rules 5 to 7 cannot be reached: rule 5 needs every line to be free of INCONCLUSIVE and of a deficit, which now happens only when every line reads NEITHER RETAINS, and then rule 2 has already fired. A summary by rule 2 or 3 that rests on a private part is printed with "EXPLORATORY; NOT A CONFIRMED DEFICIT". **The confirmatory summary is not a label.** It is the confirmatory block itself: its heading sentence; then, for each arm, ACQUIRED or NOT ACQUIRED on the facts; the hybrid's relation to each alternative on F-para; RET-SEQ on the facts if they were taught first; and HOLDS, FAILS or INCONCLUSIVE on each of L1, K1 and K2 with the planned power beside it. No rule combines these into one word.

**Whenever line D2 is NOT TESTED (COST), the summary ends with: "THE LARGER DENSE NETWORK WAS NOT TESTED; THAT HALF OF THE QUESTION IS UNANSWERED." When it is the reduced line: "THE LARGER DENSE NETWORK WAS TESTED ON GAIN AND SEQUENTIAL RETENTION ONLY."**

### 10.5 Conditions written into every label

In a one-order run the order is part of the label's own text, not a note beside it. Every line label and the summary begin with one of:

- **"IN THE ORDER FACTS THEN PROCEDURE ONLY (RETENTION AFTER THE LATER STEP TESTED ON FACTS ONLY): "**
- **"IN THE ORDER PROCEDURE THEN FACTS ONLY (RETENTION AFTER THE LATER STEP TESTED ON THE PROCEDURE ONLY): "**

and in a two-order run with "IN BOTH ORDERS: ". Each line also carries: **its evidence class with the wording of section 1A, which for a line label is always the EXPLORATORY wording**; "HELD-OUT CLUSTERS: NOT SCORED IN THIS STUDY" (draft 10's P-out suffix and its values are removed with the part); "(5 seeds, U = …, tier …)"; **the flags of both arms the line compares**: the hybrid's (section 10.2) and the alternative's own (NOT CONVERGED AT U, EDGE OF GRID, SEED SPREAD ABOVE PLAN, SELECTOR WEAK, CALIBRATION RETENTION CONDITION NOT MET, CALIBRATION DROP ON ONE EVALUATION, MONITORED DROP); NOT CONVERGED AT U of any arm goes on every label of the study; the required flags are derived by the analysis from its own result, not passed in by the caller; and the fixed line of section 1. **From draft 10, every label that rests on a private part names the evaluation and the number of clusters behind it** (for example "P = C1, 13 CLUSTERS"; "PRIVATE RETENTION PART: M1, 6 CLUSTERS"). The analysis refuses to write a line without them, without its evidence class, or with a class other than the one the rule of section 1A gives (guards G-LINE and G-CLASS).

## 10A. Which outcome rules are decidable at M0's registered counts, and what draft 11 does with each

"Decidable" means: the rule can be computed from records that will exist, and more than one of its values can be reached. Draft 10 listed seven rules of draft 9 that were no longer decidable and left each in force with the smallest change as a decision. The human lead gave his direction on 2026-11-30. The table says what the text now does. **Each change takes effect only through the decision record of requirement 17; where the record does not carry it, draft 9's rule is in force.**

**Decidable as written, unaffected by the cluster counts, and CONFIRMATORY:** every reading on F-para (acquisition, AHEAD, LEVEL, BEHIND); RET-SEQ when the facts are taught first. **Decidable, CONFIRMATORY and underpowered:** RET-BASE on L1, K1 and K2 at 0.03. **Decidable and not readings:** MONITORED DROP (a point rule); the pilot gate of section 8.3; SELECTOR WEAK; ADDRESS COLLAPSE; the terminal events of 10.1.

**Decidable only for large effects, and EXPLORATORY** (section 9.5): ACQUIRED on the procedure (a gain of about 0.10 to 0.17 over the untouched model, against the 0.05 that defines it); AHEAD or BEHIND on P-in (a lead of about 0.06 to 0.11 unless the clusters barely differ); FAILS on the private retention part; LOOK-UP SUFFICES (P).

| # | Rule of draft 9 | Why it was not decidable | What draft 11 does | Standing |
|---|---|---|---|---|
| U1 | Section 5: P is chosen "among evaluations whose part A is evaluable" | "Evaluable" was not defined; read as M0's power reading no evaluation qualifies and the study ends NOT EVALUABLE (NO TEACHABLE PROCEDURE), **before the teaching material is made** (not after the work before the freeze, as draft 10 said) | "Evaluable" is M0's floor-and-ceiling band for the teacher on part A; TEACHER AHEAD stays M0's bound. No number changes | H11 (b), provisionally favoured |
| U2 | Sections 9.5 and 11.1 (G-POWER): the freeze refuses if P-in is NOT EVALUABLE (UNDERPOWERED) | At 8 or 13 clusters, with the τ of ADR-0033 choice 18 (b), P-in reads UNDERPOWERED almost whatever the truth. The freeze would refuse | For P-in the declaration and the refusal are replaced by power and error figures printed at the freeze and put to him at Decision 2. Every P-in reading is EXPLORATORY. **A departure from ADR-0032 E2 item 3, named** | H10, gain side: directed, on five conditions; the named departure is his to confirm (section 17.2, item 1) |
| U3 | Sections 9.3 and 9.5: the retention status HOLDS only if all four gated parts HOLD | The private gated part cannot reach the conjunction's power at 0.03 | **Not changed in the direction of a pass.** The private part can read FAILS or INCONCLUSIVE and never HOLDS, because the approved addendum (section 6) forbids P11 a NO HARM reading on a private part whose margin M0 reads NOT EVALUABLE. No arm's retention status is HOLDS; no line reads LEVEL or HYBRID AHEAD; the summary reaches rules 1 to 4 of section 10.4 only | H10, retention side: not taken. The departure is listed as his, with "decline" as the drafted option (section 17.2, item 2) |
| U4 | Section 6.2: the private retention parts are "untaught" | Not a question of decidability: **a validity defect** (review note 4). Evaluations share clusters, so a taught procedure would be scored as untaught | The parts draw only from clusters with no lineage in the teaching material; shared clusters are printed apart | H12 (a), provisionally favoured |
| U5 | Sections 6.1 and 10.5: every line carries a held-out suffix read "by the same rules" | R1's held-out part is one cluster; the others have 6, 6 and 4 | The held-out clusters are not scored; the suffix is removed; R1 is not a candidate for P | H14 (b), his lean; H13 (b), provisionally favoured |
| U6 | Section 9.5: "Sizes may be raised, never lowered" as the way to reach power | The cluster term τ²/G does not shrink with more items | Nothing. Stated as a limit (section 16) | — |
| U7 | Sections 9.3 and 9.5: RET-BASE at δ_e inside a conjunction that must reach power 0.8 | δ_e is 0.03. One public test has power 0.74 to 0.86 at no true change and at most 0.89, against 0.956. **Under the declaration rule every gated part, public ones included, is NOT EVALUABLE (UNDERPOWERED) whatever share of items changes** | The registered bound decides on the public parts, with the power printed and the field UNDERPOWERED AT THE REGISTERED MARGIN. **This removes draft 9's declaration for those parts and so makes a part-level HOLDS reachable that draft 9 blocked; it is also a departure from ADR-0032 E2 item 3.** No retention status and no line label can use it (U3) | H22 (a), provisionally favoured; the named departure is his to confirm (section 17.2, item 3) |

**What follows.** The study can run. Its readings on the facts are as powered as draft 9 planned and are confirmatory. Its public retention readings are confirmatory and underpowered. Everything on the procedure and on the private retention part is exploratory and expected to be INCONCLUSIVE unless effects are large. **No favourable line label or summary can be reached, and none has been made reachable.** If item 1 of section 17.2 is declined, the freeze refuses at G-POWER and nothing runs. If item 3 is declined, the public retention parts read NOT EVALUABLE (UNDERPOWERED) and the confirmatory readings are those on the facts alone. Both are registered outcomes under the approved rules, and neither is a defect.

## 11. Engineering requirements (the P10-I lessons, as requirements)

The pattern is ADR-0025 section 11 and ADR-0033 section 13: one entry point and fixed launch scripts for rehearsals and the registered run; frozen inputs by SHA-256 from an import walk; raw outputs stored before scoring; item scores in a sealed archive until the analysis stage; analysis as pure functions over records, tested on a synthetic registry with a known answer for every cell of 10.3 and every rule of 10.1, 10.2 and 10.4; every failed or refused attempt kept; checks run locally. From P10-I-S2 Part T (changelog rows 18, 33 to 36):

1. **One clock: charged time is the sum of the wall time of every process that computes.** For a stage, charged seconds are the sum, over the stage's worker processes, of each worker's wall-clock seconds from its start to its exit: each worker once. **A supervisor that only dispatches and waits is not charged for the time its workers run.** A stage with a single body and no workers (gates, analysis, report) charges its one process. **No work is charged twice.** A paused stage has no live worker and charges nothing. (Draft 5 said the sum ran over "workers and supervisor". With one worker that charged about twice the work done, so a cap would have bound at half the work that section 13's hours describe. Corrected by the lead's ruling.) Draft 4 said "a stage supervisor's wall clock"; that was wrong. With several workers a supervisor's clock counts the work once however many processes do it, and a cap checked against it does not bind: the defect audit 16 of P10-I-S2 Part T found. One function returns charged seconds. **Every cap and both bounds are checked against it at every task start** (before each training cell, each generation block and each scoring block), not only when a stage ends. A test fails if a cap is compared with any other clock.
2. **One budget rule, one function.** `plan_total(tier, U, cost_record, W)` computes the stage projections by the formulas of section 13.1, in charged hours as item 1 defines them (the formulas count seconds of computing work and nothing else) at the per-worker rates measured with W workers running. It returns two numbers: the charged total, the sum over registered stages of 2 × the projected stage hours plus the extension reserve of 10 % of B_charged; and the wall-clock total, the sum over stages of (2 × projected stage hours) / W_stage, plus the reserve divided by W, plus 12 hours of gaps, where W_stage is W for training and scoring and 1 for gates, analysis and report. **A (tier, U) is admissible if and only if the charged total is at most B_charged and the wall-clock total is at most B_wall.** The choice of U, the choice of tier, the writing of the plan and every extension call this one function; nothing compares a bare projection with a bound.
3. **The bound, twice, and both checked.** B_wall = 144 wall-clock hours (6 days: the human lead's word, as the lead reads it) from the first registered launch to the end of the report stage, pauses included. B_charged is the charged-hours figure that converts to at the planned number of workers: **B_charged = (144 − 12) × W = 132 × W charged hours**, W being 1, 2 or 3 as the plan fixes it from the measuring rehearsal. At W = 1 that is 132 charged hours and an admissible projection of (132 − 13.2) / 2 = **59.4 charged hours**; at W = 3 it is 396 and 178.2, at rates that are then measured with three workers sharing one machine, so that no gain from parallel work is assumed. Guard G-BOUND checks the charged sum against B_charged and the elapsed wall-clock time against B_wall at every task start. The 12 hours of gap hold about one overnight pause that waits for a person; a second such pause can end the run at STOPPED AT A RESOURCE CAP BY DECISION. **W, fixed:** W = 1 for every stage before the measuring rehearsal and for the measuring rehearsal's own charge (the teacher runs alone); from the end of S1-b2 on, W is the number of workers the measuring rehearsal found admissible under the memory plan, at most 3. Work before the freeze has its own cap: 72 × W charged hours inside at most 5 wall-clock days from the first pre-freeze stage on a real model, not inside the 6 days (decision H4). The stages before the freeze share that total; each may use what is left of it, and none has a cap of its own. Hours in section 13 are charged hours at W = 1.
4. **Precedence, fixed.** Candidates are tried in this order and the first admissible one is taken: (Tier 1, 2,000), (Tier 1, 1,000), (Tier 2, 2,000), (Tier 2, 1,000), (Tier 3, 2,000), **(Tier 3, 1,000)**, (Tier 4, 2,000), (Tier 4, 1,000), (Tier 4, 500); none: NOT RUN (PROJECTED COST ABOVE THE BOUND). **Each candidate is tried first with the composition block of section 4A and then without it, so that the block is dropped before a tier or a training length is. (Draft 10 wrote this clause in section 4A.3 only; review finding R11.)** Tier 3 comes before a longer Tier 4 because the human lead's question names the larger dense network; every arm of a tier trains at that tier's U, so exposure stays equal. (Tier 3, 500) is absent: a larger-model line bought by training every arm for 500 updates is judged worth less than Tier 4 at 1,000 or more. **For a one-order tier `plan_total` is always evaluated on the more expensive order, procedure first** (P-in is then scored twice), whichever order is later drawn; the size never depends on the draw. A provisional choice is made at S1-b2 from the measuring rehearsal's cost record, before calibration reads any score, and the order is drawn only after it. **The tier is then fixed by the same function after the counting rehearsal, at the rates the counting rehearsal measured**; the draw stands whatever tier is fixed (Part T's counting cells ran 20 to 45 % slower than its measuring rates). If the check fails, the next candidate is taken; if that changes U, the confirmation runs of section 8.3 are repeated at the new U. Seeds, item counts and thresholds are never reduced.
5. **Caps by code:** stage cap = 2 × projected charged stage hours, written into the candidate plan by the function of item 2 and compared with the charged clock of item 1.
6. **Extending a cap without a new freeze.** The rule is the same for every kind of stage, whether it runs as one process or dispatches workers.
   - **Pause first.** When a registered stage reaches its cap, the code stops every computing process of the stage (requirement 14), charges them, and only then, **while nothing is running**, writes a **pause record**, `extensions/<stage>.pause.json` in the run directory: the stage, the charged seconds, the tasks completed and the tasks remaining, the measured mean seconds per task, the cost projection for the remaining work, the largest cap the rule allows (charged so far + 2 × projected remaining), the freeze commit and the run directory. Every figure is computed by the code from the stage's state and timing records. The stage is then `paused:cap`.
   - **The approval answers the pause record.** An approval record names the pause record's SHA-256, the freeze commit, the stage, the extension's index and the new cap in seconds, and repeats the pause record's figures. It is committed and pinned by commit hash, reachable from `refs/heads/p11s1-approvals`, never by a branch name; it is not required to be an ancestor of the run worktree's HEAD, because requirement 11 forbids a commit there during a run.
   - **Admission.** The code admits an extension only if: (a) the approval's figures equal the pause record's, and the pause record equals the stage's ledger as it stood at the moment of the pause, which cannot change afterwards; no figure of a process running at the time of admission plays any part, so a person can write the approval in advance; (b) the new cap is at most the largest cap in the pause record; (c) `plan_total` with the new cap stays within B_charged, and B_wall is not exceeded; no extension can raise either bound; (d) the analysis stage has not started and item scores are still sealed; (e) **at most two extensions are admitted per stage** (the number in `configs/p11s1_caps.toml`; this is the only statement of it); (f) the approval names the run's own freeze commit. The admission is then written durably.
   - **What consumes an extension.** Only a durable admission does. An approval or an extension record that was never admitted consumes nothing, and its index stays available.
   - **Missing or mismatched approval.** The stage stays **`paused:cap`**, with the reason recorded, and can be resumed with a correct approval. It is never a failed stage and never an engineering stop.
   - **A crash before the admission is durable** leaves the stage paused. On the next start the code stops and charges anything left alive, writes a fresh pause record, and needs a fresh approval against it. A crash after the admission is durable resumes with no new approval.
   - **Afterwards.** At every stage start and every task start each admission is verified again: against the committed approval at its pinned commit (existence, hash, equal figures), against the pause record, and against the ledger at the moment of the pause. In registered and rehearsal mode a stage refuses to start if extension files exist and no extension context is given. An extension is never computed from or justified by an outcome value. **Stages before the freeze cannot be extended**: they share one total (item 3), no frozen plan exists to protect, and that total is raised only by the human lead's recorded decision.
7. **Guards match this text exactly.** Section 11.1 is the complete list of refusals. Each guard's code cites its row; a test fails on any guard that is missing, extra or stricter than its row. (Part T was refused at launch by a guard stricter than its ADR's sentence.)
8. **Rehearsals exercise every registered-mode guard, each in its phase.** No guard runs in registered mode only. Section 11.2 gives every guard its phase. The counting rehearsal runs each one in its phase against the real tree as it will stand at launch, other studies' merged files included, and records the list executed per phase; the freeze refuses unless it equals the registered mode's list. A guard's input is always the file its own stage produced in the registered run directory: **no file from a rehearsal directory may satisfy a registered guard, and the launch preflight demands no output that exists only after the run has started**; it records each later guard as "deferred to stage X". The freeze computes the repository HEAD itself, reads the counting rehearsal's recorded hash from a committed record, and re-hashes every input file a preflight entry read. A forced pause and resume, a forced identity pause, a forced cap pause with an extension and its approval commit, and a supervisor killed in the middle of a stage and resumed are each rehearsed.
9. **Memory for at most three workers: measured, not assumed.** Draft 1's per-worker figures are withdrawn. The measuring rehearsal records the peak of every worker type at the registered sequence lengths; the plan is written from those. A worker is admitted only if the sum of registered peaks stays under 30 GiB and free memory is at least its peak plus 4 GiB; otherwise it waits with a deadline. A D1 worker's peak includes the second, frozen copy of S₀ that the stay-as-you-were term needs; H and A workers get the untouched distribution from the same model with their modules off. The teacher runs alone. One, two and three workers are timed; the plan takes the fastest that fits.
10. **Resumable stages.** Completed cells and blocks are recorded atomically; a training cell checkpoints every 250 updates with optimiser and generator state; a resumed cell is marked. Identity differences pause and resume.
11. **No write in the study worktree during a registered run.** Own worktree; status to the chat or another branch; nothing committed, merged or written there between Decision 2 and the end of the report stage. Scratch in new directories under the git-ignored `experiments/_scratch/`; nothing in the system temporary directory; no wait without a deadline.
12. **No stage needs a quiet machine**: no label reads time. Load is recorded at each stage start.
13. **A single input-output choke point.** Every file the study opens goes through one function, which refuses paths under M0's sealed directory; a static test finds any other `open`. Seed derivation by addition is likewise found by a static test.
14. **Worker processes.** Each worker is started through one subcommand that sets the mode and the run directory in the worker's own process, so that its writes go through the choke point. Each worker's process identifier and start time are recorded in the stage ledger, and workers run in their own process group. On a pause, at a cap or on a failure the stage's workers are stopped. On resume the supervisor looks for recorded workers that are still alive and either waits for them, charging their time, or stops them **before** any of their tasks is dispatched again: no task ever runs in two processes, and no computing time goes uncharged. A stage with several workers checks G-ID and applies extensions at every task start exactly as a single-worker stage does. **A process is signalled only after its identity has been verified, member by member**: the process identifier together with the process start time recorded in the ledger, and the run's own token in the process's command line or environment. A process group identifier alone is never the target, since identifiers are reused and this machine is shared with other sessions; the one exception is that a worker launcher may signal its own live group, of which it is itself a member (the identifier cannot have been reused while it is a member). If any member's identity cannot be verified, **when workers are stopped as much as on resume, nothing is signalled**, and the stage pauses with status `paused:resource` and the reason recorded; a person then decides. An unverified member is never left to run on unnoticed and uncharged: the pause names it.
15. **Launch is tied to the committed freeze and to a committed Decision 2.** At the freeze, one commit (the freeze commit) adds `results/p11s1-freeze-<date>/freeze_record.json` and the plan `results/p11s1-freeze-<date>/plan.json`. The freeze record holds: the plan's SHA-256; the hash of every frozen root; the hash of the freeze-phase guard entries. The frozen roots are the import walk from the registered entry point (entry, stages, workers and tasks, not the rehearsal module), both configuration files, the launch scripts, the teaching material, the item files and the freeze-phase records (power, arms, item checks, calibration). The human lead's decision is one committed file, `results/p11s1-freeze-<date>/DECISION_2.md`, whose machine-read part is four lines, each alone on its line: `STUDY: P11-S1`; `FREEZE_COMMIT: <the 40-character commit hash>`; `DECISION: RUN`; `DECIDED_BY: <name>, <date>`. Free text may follow. **At launch and again at every stage start** the code: (a) reads the freeze record and the plan from the committed tree at HEAD, with git, never from the working files; (b) checks that the freeze commit is an ancestor of HEAD; (c) checks that every frozen root is the same as at the freeze commit, by blob for tracked files and, for inputs kept outside git (material, items, model files), by the SHA-256 in the committed freeze record; (d) checks that a committed `DECISION_2.md` at HEAD names that freeze commit and carries the line `DECISION: RUN`. Guards G-ID, G-PLAN and G-CAL take their reference values from the committed freeze record. **A hash or record in the uncommitted run directory is never the reference for any guard.** A run directory's copy of the plan is working data and is compared with the committed plan, not the other way round. **The freeze record's external categories** (teaching material, item files, freeze-phase records) must each be non-empty, and every listed input must have a hash in the record; a freeze record that lacks either is refused. **The hash of the freeze-phase guard entries is compared, not only held:** the entries are those of the counting rehearsal's committed preflight record; the code recomputes them and compares the hash at the freeze, at launch and at every stage start. **The wall clock starts once.** The launch creates `first_launch.json` in the run directory, exclusively and once; it is never overwritten; B_wall is measured from it; no field of the frozen plan sets it; after the launch a missing first-launch record refuses under G-BOUND.

16. **Composition tasks cannot consume the registered run (new in draft 11; review finding R11).** The training and scoring tasks of the comparators of section 4A are not registered tasks. In each stage they are dispatched only after every registered task of that stage has completed and been recorded. They are charged to a cap of their own, the composition cap, which the plan fixes at twice their projected hours and which is outside every registered stage cap. Their charged time counts toward B_charged and their wall time toward B_wall, and neither bound is raised for them. Before each composition task the code computes, by `plan_total` at the rates the run has measured so far, the projection of all registered work still to do, later stages included. The task is admitted only if, after charging its own projected time twice, the charged total and the wall-clock total both still hold that remaining registered projection inside B_charged and B_wall with the reserve intact, and the composition cap is not reached. **Otherwise it is skipped, not paused**: the skip is recorded with its figures, the stage proceeds, the composition reading it would have fed prints NOT RUN (COST), and no extension is ever asked for or admitted on account of a composition task. A composition task still running when a registered stage is due to start is stopped and recorded as skipped. Guard G-COMP.
17. **The decisions come before the scores, and the freeze checks the order (new in draft 11; review finding B2).** One committed file, `results/p11s1-decisions/decision_record.json`, holds for each of H8, H10 (gain side), H10 (retention side), H11, H12, H13, H14, H17, H18, H19, H20, H21 and H22: the option taken, the human lead's words or the path of their record, the date, and the line "observed before: …". The commit that adds or last changes it is the decision commit. **The decision commit must be an ancestor of (i) the first commit, on any branch, that adds a record of a model's output or score on any M0 item, rehearsals and tuning items included, and (ii) the commit that adds S1-b0's first record.** The check is by git ancestry (`git merge-base --is-ancestor <decision commit> <other commit>`), never by dates or timestamps. For (i) the code takes the earlier of two commits: the one M0's committed stage ledger names for its first model run on an item, and the earliest one found by scanning, in every worktree that `git worktree list` reports, the history of M0's run and result directories for the first added record whose type is a model output or a score. The check runs at S1-b0 and at the freeze. If either ancestry fails, if the file lacks one of the thirteen entries, or if the file changed after the decision commit, the result is a refusal: the study cannot be frozen under this specification, and the order cannot be repaired afterwards. The coordinating lead therefore holds M0's first model run on an item until the decision commit exists and is merged into M0's branch. A decision the record does not carry leaves the corresponding rule of draft 9 in force. Guard G-ORDER.
18. **Precision is frozen per component and verified from the loaded tensors (new in draft 11; section 4.9).** Guard G-DTYPE, at every model load and after every cast, in every stage, rehearsals and calibration included.

### 11.1 Registered-mode guards (the complete list)

| Id | Refuses or stops when |
|---|---|
| G-ID | A frozen input's SHA-256 differs from the value in the committed freeze record (pause, resumable) |
| G-PLAN | The plan in use differs from the plan in the committed tree, or the committed plan's hash differs from the one the committed freeze record holds |
| G-FREEZE | The freeze record or the plan is not in the committed tree at HEAD; or the freeze commit is not an ancestor of HEAD; or a frozen root differs from its state at the freeze commit; or no committed Decision 2 record at HEAD names that freeze commit with the line `DECISION: RUN`; or an extension's admission no longer agrees with its committed approval record; or an admission does not agree with its pause record or with the stage's own ledger at the moment of the pause; or the recomputed hash of the freeze-phase entries differs from the committed one; or the freeze record lacks a hash for a listed input or has an empty external category |
| G-CAL | A calibration record's code or thresholds hashes differ from the values in the committed freeze record |
| G-TREE | The study worktree has an uncommitted change to a tracked file |
| G-FOREIGN | Another study's freeze record names this worktree's path or this study's run directory. Freeze records are looked for under `results/*freeze*/` in this worktree and, read-only, in every worktree that `git worktree list` reports. The mere presence of other studies' freeze records is not a refusal |
| G-CAP | At a task start, a stage's charged seconds (the sum of the wall time of its computing processes, each once; a waiting supervisor not counted) have reached its cap (pause; extension by requirement 6). A missing or mismatched approval leaves the stage `paused:cap` with its reason; it is not a refusal that fails the stage |
| G-BOUND | At a task start, a launch or an extension: the charged total would exceed B_charged, or the elapsed wall-clock time since the first registered launch exceeds B_wall; or the cost record lacks a rate the design needs; or a stage is started without its bounds; or the first-launch record is missing after the launch |
| G-MEM | Admitting a worker would exceed the memory plan (wait with a deadline, then pause), or more than three workers are requested |
| G-SEAL | The choke point is asked for a path under M0's sealed directory |
| G-WRITE | The choke point is asked to write outside the registered run directory; or any write is requested in registered mode while no run directory is registered or M0's sealed directory is unknown; or the registered run directory lies inside the worktree and is not git-ignored |
| G-LOCK | Another supervisor holds the lock of this run directory: one supervisor per run directory. Status `paused:locked`, resumable; it is not an engineering stop. A lock is taken over only when its holder is verifiably dead, the holder being identified by its process identifier together with its process start time; a reused identifier with another start time is a dead holder; an empty or unreadable lock file is not evidence of death and refuses |
| G-LOAD | The loader gate of section 3 fails |
| G-ATT | (a) At inference, arm H with every gate at zero differs from arm 0 on the fixed prompts, bit for bit; (b) **at inference, after appending block 2 with gate 0, arm H's logits differ from the step-1 model's, bit for bit; in training mode, they differ at any element under numeric comparison**; (c) arm A's or D2's model with a new adapter, or with no head above 0, differs from its base, bit for bit; (d) **in training mode at gate 0, the gradient of the loss with respect to a new block's gate is zero or not finite on the fixed prompts**; (e) **on a planted tie between row scores, the rows selected are not the lowest-indexed ones, or the selection on the CPU differs from the selection on the target device** |
| G-POWER (at the freeze only; restated in draft 11) | F-para is NOT EVALUABLE (UNDERPOWERED) under M0's rule as frozen; or the decision record does not carry H10 (gain side) as confirmed and P-in is NOT EVALUABLE (UNDERPOWERED) under that rule (draft 9's row, in force without the confirmation); or the power and error figures of sections 9.5 and 9.7 for P-in and for every retention part are not in the freeze record |
| G-PREC | Two scores produced at different precisions are passed to one comparison |
| G-POOL | A P11-S1 item matches an item of M0's tuning or development pools, or the fingerprint process reports a sealed match |
| G-CAPACITY | M0's capacity gate fails for the added demand |
| G-OVERLAP | A teaching item that matches an evaluation item (section 6.4) is still in the material |
| G-BAN (section 6B; restated in draft 11) | An item or text of a teaching role (teaching text, selector prompt, stored look-up text, calibration or rehearsal item, background window) is not covered by the allowlist entry of its role, built from the status record of record and the five entries of rule B1; or its regeneration from the recorded lineage, level, seed, stream and raw index gives another hash; or it matches the fingerprint file of the banned lineages' template text; or a file of role "scored only" is in the input list of a training step; or a file on the import walk of a teaching entry point holds a procedure template or reaches a builder of a lineage that is not on the allowlist; or the status record, the map of record or the partition of record differs from the hash that G-gen's record of record names |
| G-PARTB (section 6B, rule B5; restated in draft 11) | The choke point is asked, by any P11-S1 stage, the analysis included, for an M0 item file or score record of part B; or for any record in which the part of an item, resolved from the partition of record, is B or cannot be resolved (the two audited steps of section 6B, the rendering step that writes the fingerprint file and the part-A extraction step, are the only exceptions); or, at S1-b0 or the freeze, the input list of a calibration, selection, diagnostic, simulation or plan record fails the same rule |
| G-PARAM | An adapter's parameter count is above its target or more than 0.1 % below |
| G-FINITE | A loss, parameter or logit is not finite |
| G-SEED | A seed outside the allocated blocks is requested from the seed function |
| G-LINE | The analysis is asked to write a label without the fixed line and suffixes |
| G-CLASS (new in draft 11; section 1A) | A part reading, relation, line, summary or composition record is written or read without `evidence_class`; or with a class other than the one the rule of section 1A gives for its inputs; or a line label or a summary label is placed in the confirmatory block; or an EXPLORATORY record is printed without the exploratory wording, or an underpowered confirmatory one without its wording |
| G-DTYPE (new in draft 11; section 4.9) | After a load or a cast, the dtype of any parameter or buffer, read from the loaded tensor on the device, differs from the frozen per-component table; or any tensor is float16; or any weight is quantised or integer-typed; or a non-floating buffer is not listed in the table; or a score record's `dtype` differs from the dtype this gate recorded for the scoring model |
| G-ORDER (new in draft 11; requirement 17) | At S1-b0 or the freeze: the decision record is missing, lacks one of its thirteen entries or has changed since the decision commit; or the decision commit is not an ancestor of the first commit that adds a model output or score on any M0 item, or of the commit that adds S1-b0's first record |
| G-COMP (new in draft 11; requirement 16) | A composition task is requested before every registered task of its stage is recorded; or its admission would leave less than the remaining registered projection inside either bound, or would pass the composition cap. The task is skipped and the skip recorded; this guard never pauses or stops a registered stage, and no extension is admitted for a composition task |

### 11.2 Guard phases (which guard is checked when)

A guard is checked in the phase where its input exists, and in every later phase listed for it.

| Phase | Guards | Their inputs |
|---|---|---|
| Freeze | G-POWER, G-CAL, G-PLAN, G-PARAM, G-POOL, G-CAPACITY, G-OVERLAP, G-BAN, G-PARTB (the input lists), G-ORDER | Calibration and counting-rehearsal records, the candidate plan, the pinned model configurations, the item and material checks of S1-b0 and S1-b1, each by hash |
| Launch preflight (before any registered stage) | G-FREEZE, G-ID, G-PLAN, G-CAL, G-TREE, G-FOREIGN, G-WRITE, G-SEAL, G-SEED, G-MEM, G-BOUND, G-BAN (the hashes of the three M0 records, of the allowlist and of the fingerprint file; the static test), and the static forms of G-PREC, G-LINE and G-CLASS | The committed freeze record, plan and Decision 2 record at HEAD; the tree; the configured choke point and seed blocks. Nothing the run itself produces, and nothing from the uncommitted run directory as a reference |
| Stage start | G-LOCK, G-FREEZE (requirement 15 again, the freeze-phase entries hash included; and, for a stage that resumes after an extension, every admission against its committed approval, its pause record and the ledger), G-ID, G-TREE, G-BOUND; in the gates stage G-LOAD, G-DTYPE and G-ATT (a) to (e), which produce their own outputs there; every later stage requires the gates stage's record by hash | The frozen inputs; the registered run directory's own earlier records |
| Task start (each training cell, generation block, scoring block) | G-FREEZE (admitted extensions only), G-ID, G-CAP, G-BOUND, G-MEM, G-WRITE, G-SEAL, G-SEED, G-PARTB (at the choke point), G-DTYPE (after every load or cast in the task), G-COMP (composition tasks only) | The charged clock, the ledger, the memory plan |
| After outputs exist | G-FINITE (at every checkpoint and at the end of each cell); G-PREC (in the analysis, on the `dtype` field of the score records); G-LINE (in the report); G-CLASS (in the analysis and in the report) | The cell's own checkpoints; the score records; the analysis result |

The launch preflight lists the guards of the last three rows as "deferred to stage X". The rule that every guard has run on real inputs is met at the stage that produces each input. **Draft 10:** G-BAN also runs before the freeze, at S1-b0 on the generated items and at S1-b1 on the accepted material, where a refusal costs least; after the freeze the teaching material is a frozen input and G-ID protects it by hash at every task start. The list of section 11.1 now has 25 rows. **Draft 11:** G-ORDER, G-PARTB and G-DTYPE also run at S1-b0, and G-DTYPE in every rehearsal and calibration stage that loads a model. With G-CLASS, G-DTYPE, G-ORDER and G-COMP the list of section 11.1 has 29 rows.

## 12. Dependencies

### 12.1 What must exist from M0 before P11-S1 can be frozen

| M0 output | Used for |
|---|---|
| The model list (choice 1: **decided, set B with four models**), pinned revisions and file hashes of S₀, the sibling and the Qwen teacher (the revisions are read at the source; the files are not yet fetched) | Sections 3, 4 |
| The route by which models are run (choice 8: **decided, a hash-pinned package file**), its code, its equivalence records, and the one-off library step that tokenises stored sequences | Every load; G-LOAD |
| The domain list (choice 2: **decided, five domains; R1, R2, M1 and C1 all stay gate candidates**) | The choice of P; RET-BASE |
| The load gate's results: **the precision, verified from the loaded tensors** (bfloat16 on MPS is the stack of record; no float16 fallback is taken by the lead), batch sizes, repeat identity | Scoring; section 4.9; the memory plan |
| The frozen generators and G-gen's record of record (**made 2026-11-26/27**: generators frozen at `7cd0ac5a`; 65 registered lineages, no minimum; a procedure cannot sit in both parts, because the partition is by global cluster and a borderline pair is kept in one part; `R1.categories_follow` is NOT REGISTERED; the second solvers were rewritten by contexts that read neither the generators nor the keys. Draft 9's "after M0's repairs: enough distinct lineages" is withdrawn: the count reached is the count registered) | Teaching and evaluation items; the acceptance filter, which trusts the generator's answer |
| The cluster partition of record into the teaching part A and the held-out part B, the map of record and the status record (**exist; section 6A**) | The allowlist and the ban of section 6B; P-in; the clusters of every private bound; the distances of section 6.2 |
| The one-system record: templates, formats, level ranges, token limits, grammars, scorers and their hand-label test | Every score |
| Public development items and reserves for L1, K1, K2 | RET-BASE; calibration |
| M0's development scores **on part A** of S₀, the sibling, the Qwen teacher and the GLM teacher, with TEACHER AHEAD and the band flags (the band is choice 9, open), delivered by part or through the extraction step of section 6B | The choice of P and of the gated private part; the diagnostic of section 9.7 |
| δ_e per evaluation (choice 3: **decided, 0.03 for every evaluation, 2026-11-30**) | RET-BASE margins |
| The sampling-unit rule (**decided**: the global cluster, one stratum per private part, CR1, t on G − 1; choice 19 not taken), registered with M0's plan at M0's freeze, and a power simulation that has passed its known-truth gate **at the registered G** | Sections 9.1, 9.5 |
| The sealed-stage fingerprint process, **extended to take P11-S1's items** | G-POOL |
| The ruling on the WikiText-2 bytes (choice 14) | The stay-as-you-were term |
| The download ledger total; M0's seed allocation | Sections 3, 7 |

**State on 2026-11-30 (draft 11).** M0's generators are frozen and its private sets registered (section 6A). Choices 1 (set B, four models), 2, 3 (0.03 for every evaluation), 8 and 18 are decided; choices 9 and 14 are open as far as the records the drafter read show. M0's source-level verification is reported and its package file of record exists (stage D0a). Stage D0b has an inventory and has fetched nothing. **No model, no download of a model and no score of M0 exists.** Section 12.3 lists, in the order it binds, what P11-S1 still waits for.

### 12.2 For the implementer: what is built now, on a toy model, in the locked environment (stage S1-a)

**Authority (one statement, the same in sections 12.2, 14, 17 and 19).** The human lead's words are recorded in `docs/reviews/adr-0034-p11-s1-2026-11-23/HUMAN_LEAD_WORDS.md`, which is the lead's report of chat. Its second sentence (2026-11-23), "I would like to draft and implement each then estimate time and after that we can decide what goes first", authorises drafting and implementation only: for this study, stage S1-a on the toy model. It authorises no rehearsal on a real model, no download, no package, no freeze and no run. Decision 2 is not given. This specification remains a draft, so code written now may need changes after his review. **The changes of drafts 10 and 11 to the toy implementation (section 12.2) are not covered by those words:** by the reading recorded on 2026-11-27 (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_15.md` on `claude/m0-impl`, item 6) the revision is drafting only, and nothing is implemented or run under it without his approval. **His words of 2026-11-30 (`HUMAN_LEAD_WORDS_17.md` there) give direction on draft 10 and say of themselves: "Do not treat this message as approval for P11-S1's registered training run or for increasing its resource caps."** They approve neither this specification, nor any stage, nor any cap.

The toy model is a decoder of the Qwen block shape with random weights (2 blocks, width 64, grouped-query attention, vocabulary 512), built in `studies/p11s1/toy.py`; the real loader is injected later behind the same interface. Light tests may run beside a registered run under the standing machine rules.

| Module | Contents and interface | Tests (`tests/test_p11s1_*.py`) |
|---|---|---|
| `backbone.py` | The interface a model must offer: `forward(ids, hooks) -> logits`, `hidden_at(site)`, `num_blocks`, `width`, `linear_modules()` | Toy model satisfies it; causal masking |
| `memory.py` | `MemoryBlock(n_rows, width, key_width, seed)`; `HybridMemory.append_block()`, `.read(h, training) -> (r, trace)`, `.freeze_block(j)`; per-block top-8, no-read entry, gate; a block is read if and only if it is being trained or its gate is not exactly zero | Inference: identity at gate 0 and at append, bit for bit. Training mode: equality under numeric comparison at append. **At gate 0 in training mode the gate's gradient is finite and not zero.** Ties to the lowest index; gradients reach only selected rows, the head, the no-read score and the gate; frozen block unchanged after step 2; parameter count 3,989,570 at the registered sizes |
| `lora.py` | `LoraAdapter(model, targets, ranks)`; `allocate_ranks(config, target) -> ranks` (the rule of 4.8), with the placement of raised ranks in its record | Identity at initialisation; the worked figures of 4.8 reproduced as fixtures marked UNVERIFIED (dimensions from memory); never above target; within 0.1 % |
| `selector.py` | `SelectorHead(width)`, one per adapter; fixed site ⌊B/2⌋; trained on the step's question prompts against background windows and, at step 2, step 1's prompts; head 1 frozen; inference rule (highest head above 0, else none); routing accuracy and the SELECTOR WEAK flag at 0.90 | No head above 0 is identity; a planted two-capability case is learned; step 2 leaves head 1 bit-identical and reads step-1 prompts only, never answers; a planted weak router sets the flag and turns HYBRID AHEAD on line A into INCONCLUSIVE (ADAPTER BASELINE WEAKLY ROUTED) |
| `dense.py` | Full fine-tuning set-up, the upper-half option, the frozen reference copy | Only the listed parameters change |
| `retrieval.py` | BM25 and hidden-state similarity over stored token sequences; threshold θ set on background windows; prompt assembly from stored segments | Below θ the prompt equals arm 0's; deterministic order; the 1 % rule on a synthetic set |
| `teach.py` | The teaching-material filter on stored teacher outputs: answer equals the generator's, ended within 192 new tokens, sequence at most 384 tokens; the level-balanced draw; template-masked 13-gram and exact-match overlap; the removal count; the teacher-accuracy condition of section 5 computed from stored records | Synthetic items with planted cases for each rule: a correct answer over the limit is rejected; boilerplate alone gives no overlap hit; a planted overlap is removed; the draw is balanced and reproducible; a shortfall gives TEACHING MATERIAL SHORT |
| `precision.py` | The table of section 4.9 as data: per arm, training and scoring precision and permitted comparisons; the cast with its largest-relative-change record; the 0-fp32 and H-fp32 scoring paths; the share of D1's changes a half-precision cast would erase | A comparison across precisions is refused (G-PREC); the cast record on planted tensors; a planted small delta is counted as erased |
| `train.py` | One step function for every arm: chunked loss, stay-as-you-were term, AdamW, clip, checkpoint and resume; one batch-order stream per (order, seed) shared by all arms | Resume is bit-identical to an uninterrupted run; chunked loss equals the unchunked loss; gradient check (G-LOAD part 1) on the toy; two arms see the same batches |
| `sequence.py` | The two steps per arm and order; the order draw from seed 410009, callable only after a tier record exists; snapshots; the full and the reduced arm D2 | Step 2 leaves step-1 parts frozen where the arm says so; the draw is reproducible |
| `descriptive.py` | H-oracle (row by rule from the entity name), A-always, H-seq, A-seq, A-replay, each with its fixed label text | Each runs on the toy; H-oracle's label cannot be removed; none can be passed to a verdict line |
| `stats.py` | The bound of 9.1 under **both** sampling-unit rules; every-cell conditions; the power table with and without the every-cell condition; the seed-spread flag | Known-answer cases, including a planted seed spread and a planted lineage spread; the two rules differ where they should |
| `quantities.py`, `labels.py`, `analysis.py`, `report.py` | Sections 9.3, 9.4, 10 as pure functions over records; labels as enums; the order written into every label; the reduced line D2 | A synthetic registry with a hand-computed answer for all 25 cells of 10.3, every rule of 10.1, 10.2 and 10.4, both orders and one order, the reduced line, NOT TESTED, swapped records (must fail), a missing order prefix or suffix (must refuse) |
| `caps.py`, `plan.py` | `plan_total`; the precedence of requirement 4; extension records with approval hash | The 59.4-hour limit; a projection of 60 hours is refused by the same function that picks the tier; the precedence on planted cost records; an extension without a valid approval hash is refused |
| `guards.py` | Every row of 11.1, each citing its id | The parity test of requirement 7; every guard fires on a planted fault |
| `calibration.py` | Grids, edge rule, criterion, structural choice, pilot, validity hashes | Planted cases for each rule |
| `seeds.py`, `io.py` | SHA-256 derivation; the choke point | Static tests of requirement 13 |
| `stages.py`, `rehearsal.py`, `freeze.py`, `launch/` | Stage runner, both rehearsals in a dry profile, freeze with G-POWER | A dry end-to-end run on the toy, with the forced pauses |

Not possible before M0: anything that loads a real checkpoint or stored token ids; the items, prompts and scorers; the choice of P; the margins; every measured number. After S1-a the implementer reports toy-scale timings as engineering records only; the study's cost estimate is replaced at the measuring rehearsal, not before.

**Changes since draft 2 (for an implementer who started from it).**

1. `memory.py`: a zero-gate block is skipped at inference only; training always reads it; new test of the gate's gradient at 0; `read` takes a `training` argument.
2. `selector.py`: one frozen head per adapter (897 parameters at width 896) at a fixed site, trained against background windows only; the three-class selector is gone.
3. `lora.py`: the target per adapter is the block minus one head; the worked figures changed (3,988,480 for arm A in both options; shortfall 193); placement of raised ranks is recorded.
4. `retrieval.py`: θ is set on background windows, not on base calibration prompts.
5. New modules: `teach.py`, `precision.py`, `descriptive.py`; new guards G-PREC and G-POWER; G-ATT has parts (b) in two modes and (d).
6. `sequence.py`: the order draw; the reduced arm D2. `plan.py`: four tiers and the new precedence.
7. `labels.py`: the order prefix in every label; the reduced-line suffix; the closing sentences about the larger dense network; summary rule for TRADE-OFF removed (seven rules).
8. `train.py`: the batch-order stream is shared by all arms.
9. `stats.py`: the power table with the every-cell condition; SEED SPREAD ABOVE PLAN.

**Changes since draft 3.**

1. `selector.py`: heads train on question prompts in the evaluation chat format; head 2 also against step 1's prompts; routing accuracy; SELECTOR WEAK at 0.90 and its effect on line A's label.
2. `teach.py`: facts are taught in four statement forms and two teaching question forms.
3. `plan.py`: one-order tiers are costed on the procedure-first order; (Tier 3, 2,000) joins the precedence; the order draw refuses to run before a tier record exists.
4. `retrieval.py`: hidden-state similarity at block ⌊B/2⌋.
5. `labels.py`: the status value INCOMPLETE (PRIVATE PART NOT SCORED); on line D1 "acquired" is read at float32.

**Audit history of the toy implementation (a note; reported by the lead and read from the audits' own headers where the drafter read them).** Branch `claude/p11-s1-impl`. Seven implementation audits by `arbor-auditor` contexts (Claude Opus 5.5 per their headers), `experiments/_scratch/audits/AUDIT_P11S1_IMPL_1.md` to `AUDIT_P11S1_IMPL_7.md` in the consolidation worktree; the drafter read audits 2, 4 and 7. Final verdict, audit 7, at commit `f57de28b1144db38a5aadff2a177226f92f70e0c`: **TOY IMPLEMENTATION SOUND (ready to wait for M0)**, 220 tests passing, nothing found that affects the arms, the statistics, the labels, the analysis or the budget arithmetic. Audit 7 classes four items as required before a freeze, all in the registered extension and multi-worker machinery: the pause-record rule for stages run as one process; a mismatched approval pausing instead of failing; the comparison of the freeze-phase entries hash; and stopping workers when a member is unverified. Draft 9 specifies all four; the code does not yet do them. This is a verdict on a toy implementation. It is not a result, not an audit of any run, not Astra validation and not human approval.

**Changes since draft 10 (draft 11). What the branch `claude/p11-s1-impl` would have to change beyond the draft-10 list that follows; not to be implemented before the human lead's approval.** The drafter did not touch that branch.

1. `analysis.py`, `labels.py`, `report.py`, the score and line registries: the required field `evidence_class` on every part reading, relation, line, summary and composition record, computed by the rule of section 1A; the two blocks of the report; the exploratory and the underpowered wording; guard G-CLASS; known answers in the synthetic registry, including a planted favourable label marked confirmatory, which must be refused.
2. `quantities.py`, `stats.py`: a retention reading on a private part returns FAILS or INCONCLUSIVE and never HOLDS, with the value INCONCLUSIVE (PRIVATE PART: AN INTERVAL ABOVE THE MARGIN IS NOT A PASS); RETENTION NOT CHALLENGED binding; a test that no synthetic input at the registered counts yields a HOLDS status, a LEVEL line or an AHEAD line. From the audit's note N3: the CR1 form in `stats.py` is computed on cluster totals and equals the registered form (the sample standard deviation of the cluster means over √G) only for equal cluster sizes, so it is to be computed on cluster means as section 9.1 states; its grouping key is named `lineages` and must be passed the global cluster id; `SamplingRule.LINEAGE_STRATA` goes, or stays only as a refused value.
3. Everything of P-out is removed: the part, its items, its suffix and values, `H@float32` on it, the guard exceptions; X = 600 in `plan.py`, which reproduces the eight rows of section 13.1 (draft 11 column) to 0.1 hour.
4. `precision.py`, `gates.py`, `config.py`: bfloat16 in place of "half precision"; the per-component dtype table in the configuration; guard G-DTYPE with its four planted cases; no float16 path anywhere, with a static test.
5. `guards.py`, `io.py`, `preflight.py`, `freeze.py`: rows G-CLASS, G-DTYPE, G-ORDER and G-COMP; G-BAN by role with five allowlist entries, the raw index, the fingerprint file and the test that admits the calibration set of section 8.2; G-PARTB by content; G-POWER as restated; the parity test counts 29 rows.
6. A new isolated module for the rendering step of rule B3 and, if needed, for the part-A extraction step, each outside every teaching, calibration and analysis import walk, with the static test defined on those walks.
7. `freeze.py` and a new `decisions.py`: the decision record and the ancestry check of requirement 17.
8. `stages.py`, `caps.py`, `plan.py`: composition tasks after the registered tasks of their stage, their own cap, the admission rule and the skip of requirement 16.
9. A new `diagnostics.py`: the dependence diagnostic and the error simulation of section 9.7 and the distances of section 6.2, with seeds 410011 and 410012; the diagnostic refuses any input that is not a part-A record.
10. `calibration.py`: R1 is not a candidate for P; "evaluable" by M0's band; the 0.60 condition on part-A items; the per-evaluation printed check of section 8.1.

**Changes since draft 9 (draft 10). What the branch `claude/p11-s1-impl` would have to change; not to be implemented before the human lead's review.** The drafter did not touch that branch and read it by search only, at `47ee0459`.

1. `stats.py`, `quantities.py`: one sampling rule for private parts: the global cluster, one stratum, CR1, t on G − 1, and a part of one cluster returning no bound. The `LINEAGE_STRATA` rule and its use as the toy placeholder default (`quantities.py`) go, or stay only as a refused value; the cluster field of an item is the global cluster id, not the lineage id; the family strata argument is dropped for private parts.
2. `m0_stubs.py`, `config.py`: stubs for the map, the partition and the status record of record by hash; parts by cluster, not by family; δ_e read from M0's freeze record (0.03), still with no default in registered mode.
3. `analysis.py`, `labels.py`, `report.py`, `flags.py`, `synthetic.py`: the suffix HELD-OUT CLUSTERS (n, DESCRIPTIVE) and its value NOT EVALUABLE (ONE CLUSTER); the third field of the fixed line; evaluation and cluster count in every private label; the flags RETENTION NOT CHALLENGED, PRIVATE RETENTION PART IN THE TAUGHT PROCEDURE'S BORDERLINE GROUP and COMPOSITION CONSTANT; known answers for each in the synthetic registry.
4. `guards.py`, `io.py`, `preflight.py`, `freeze.py`: rows G-BAN and G-PARTB with their phases; the parity test counts 25 rows; the planted cases of section 6B.
5. `teach.py`, `material.py`: draws through M0's per-cluster builder; the allowlist; provenance by regeneration; the template-text screen; the accepted-item draw balanced per cluster, then per level; the accepted count per cluster.
6. A new module for the capacity count of the added demand (section 6.4) and for the shared-cluster exclusion of section 6.2, the latter behind decision H12.
7. `freeze.py`, `stats.py` (G-POWER and the power simulation): the cluster term at the registered counts. What the freeze does with the result waits for H10 and H22; until then the code keeps draft 9's refusal.
8. `calibration.py`: no part-B input; the choice of P from part-A records only, with the reading of "evaluable" behind H11 and R1's candidacy behind H13.
9. Only if H17 to H20 are decided for it: `memory.py` (a block without a no-read entry; reads by rule), `sequence.py`, `descriptive.py`, `plan.py` (the comparators, their seeds 341501 and up, the precedence with and without the block, their cost formulas), `analysis.py` (the composition readings). The read-share diagnostics need only the trace `read` already returns.
10. `tests/`: the fixtures that assume families, lineages as clusters or 23 guard rows.

**Changes since draft 8 (from implementation audit 7; section 18.7).**

1. `runstate.py`, `stages.py`, `workers.py`, `caps.py`: at a cap, stop and charge every process, then write `extensions/<stage>.pause.json` with nothing running; approvals name the pause record's hash and equal its figures; admission compares the pause record with the ledger at the pause, never with a live process's elapsed time; the same path for stages run as one process and for dispatched stages.
2. The same modules: an approval or extension record never admitted consumes no index; a missing or mismatched approval leaves `paused:cap` with its reason (it now ends the stage as failed); at most two admitted extensions per stage, read from `configs/p11s1_caps.toml`.
3. A crash before the admission is durable: on the next start, stop and charge what is alive, write a fresh pause record, require a fresh approval.
4. `freezecheck.py`, `preflight.py`, `entry.py`: the freeze-phase entries are recomputed and their hash compared at the freeze, at launch and at every stage start (G-FREEZE). The non-empty categories, the per-input hashes and the exclusive first-launch record are already implemented and are now in the text.
5. `workers.py`: `stop_all` pauses with `paused:resource` on any unverified member and signals nothing; the launcher's signal to its own live group is the one stated exception.
6. `guards.py`: the G-FREEZE, G-BOUND and G-CAP rows gained clauses; the row count stays 23.

**Changes since draft 7 (from implementation audit 4; section 18.6).**

1. `entry.py`, `preflight.py`, `freeze.py`: `run` takes the freeze commit; the freeze record and the plan are read from the committed tree at HEAD; the freeze commit must be an ancestor of HEAD; the frozen roots are walked from the registered entry point and include the configurations, launch scripts, material, items and freeze-phase records; a committed `DECISION_2.md` with `FREEZE_COMMIT:` and `DECISION: RUN` is required at launch and at every stage start; no reference hash comes from the run directory. New guard G-FREEZE.
2. `runstate.py`, `caps.py`: the approval names the new cap in seconds and the extension index; approvals are pinned by commit hash reachable from `refs/heads/p11s1-approvals`, not by the branch name `approvals`; admissions are re-verified at every stage and task start; a missing or foreign freeze commit refuses.
3. `stages.py`, `workers.py`, `guards.py`: new guard G-LOCK with status `paused:locked` (the lock no longer reports under G-ID, and `paused:claimed` is replaced); takeover only from a verifiably dead holder, identified by process identifier and start time; tests for two concurrent acquirers, a dead holder, a reused identifier with another start time and an unreadable lock file.
4. `workers.py`: no group signal; each member's identity is verified before it is signalled; on a mismatch nothing is signalled and the stage is `paused:resource`.
5. `registry` (score records): `dtype` required when written and when read; no default from the arm key.
6. `guards.py`: the G-WRITE row gains the git-ignore clause the preflight already applies. The parity test counts 23 rows.

**Changes since draft 6 (from implementation audit 2; section 18.5).**

1. `guards.py`, `io.py`: new row G-WRITE; the write refusals move to it from G-SEAL. G-BOUND also refuses a missing cost rate and a stage without bounds; G-MEM also refuses more than three workers. The parity test counts 21 rows.
2. `preflight.py`, `freeze.py`, `entry.py`: guards run in the phases of section 11.2; the launch preflight records later guards as deferred and demands no run output; the freeze computes HEAD itself, reads the recorded hash from a committed record and re-hashes the inputs; G-FOREIGN also reads the other worktrees.
3. `runstate.py`, `caps.py`: an extension's remaining work comes from the state and timing records; the approval is named by commit hash and path, read with the commit hash, must match the code's figures and must not be an ancestor of the run branch; extension files without a context refuse; no extension before the freeze.
4. `prefreeze.py`: W = 1 until the measuring rehearsal has ended; pre-freeze stages share 72 × W.
5. `precision.py`, `analysis.py`, `plan.py`: the hybrid's float32 scoring covers P-out where P-out is scored; line D1's suffix is then real; the worked formula gains 5 × 500 × φ32 per order outside Tier 3; score records carry `dtype`, which G-PREC compares.
6. `analysis.py`, `report.py`, `flags.py`: each line carries the flags of both its arms; NOT CONVERGED AT U of any arm on every label; NOT SCORED only where true; required flags derived from the analysis result.
7. `retrieval.py`: fill in descending similarity above θ, ties to the lower item identifier, stop at the first text that does not fit, no padding.
8. `memory.py`, `gates.py`: top-8 by a stable rule in the study's code; G-ATT (e) on a planted tie, CPU against the target device.
9. `workers.py`, `entry.py`: the worker subcommand; recorded process identifiers and groups; orphans waited for or stopped before a task is dispatched again; G-ID and extensions at every task start in multi-worker stages; a test that stops a supervisor in mid-stage and resumes.
10. `analysis.py`: Tier 1b is a named tier (one order, full D2).

**Changes since draft 5 (one).** `clock.py`, `timing.py`, `caps.py`: charged seconds are the sum of the wall time of the processes that compute, each worker once; a supervisor that only dispatches and waits adds nothing for the time its workers run; a single-body stage charges its one process; a test asserts that a one-worker stage charges the worker's time once, not twice, and that a three-worker stage charges the three workers' times and no more. No formula, table, threshold or label changes.

**Changes since draft 4 (the implementer's 19 items, by number; section 18.4 has the rulings; item 1 as corrected above).**

1. `clock.py`, `caps.py`, `timing.py`, `guards.py`: charged time is the sum of the wall time of the computing processes; caps and both bounds are checked at every task start; the supervisor-clock figure is no longer the charged figure.
2. `memory.py`: no change (the no-read score is a logit on the scale of score / temperature); item 17: a frozen zero-gate block is skipped in every mode.
3. `train.py`: batches by shuffled epochs without replacement; the divergence and the weights are as implemented.
4. `lora.py`: scale 2 (alpha = 2 × rank per module), A Kaiming-uniform, B zero.
5. `dense.py`: the upper half excludes the tied embedding and head.
6. `arms.py`, `seeds.py`: the arm indices as implemented, now in the text.
7. `selector.py`: standardised features, rate 1e-2, 1,000 full-batch updates, class-balanced logistic loss.
8. `retrieval.py`: BM25 in place of TF-IDF; the 1,024 tokens cover the retrieved text only; whole texts; ties to the lower index.
9. `stats.py`, `quantities.py`: HOLDS and FAILS as written out in 9.3; one-cell comparisons; INCONCLUSIVE (CELLS MISSING).
10. `config.py`, `m0_stubs.py`: no default for the sampling-unit rule or δ_e in registered mode; PLACEHOLDER marks.
11. `labels.py`: the reduced line's fallback as implemented, with its reason in the label; SELECTOR WEAK shares per part.
12. `sequence.py`: Tier 2's reduced D2 runs in the drawn order; the draw rule as implemented.
13. `plan.py`: the stage formulas of section 13.1, which differ from the implemented ones in four places (float32 factor on arm D1's scoring, the sibling factor on arm D2's scoring, the arms scored once, split facts and procedure update rates); `plan_total` takes W and returns the charged and the wall-clock totals. A test reproduces the eight rows of the table in 13.1 to 0.1 hour.
14. `stats.py`: the simulation is the registered planning figure; its test pins 0.76 and 0.93 within Monte Carlo error.

### 12.3 What P11-S1 still waits for outside itself, and what could start earlier

**Waits for, in the order it binds (state on 2026-11-30).**

| # | What | Whose | State |
|---|---|---|---|
| 1 | **The decisions of section 17, recorded in the decision record of requirement 17 before M0 produces any model score.** If M0 scores first, guard G-ORDER refuses P11-S1's freeze and the order cannot be repaired afterwards | The human lead; the coordinating lead for the timing | Not recorded. M0 has fetched no model (stage D0b: inventory only), so the order can still be kept |
| 2 | An independent review of draft 11 by a context that did not write it, and a recorded approval of the specification | `arbor-auditor`; the human lead | Not started |
| 3 | **The human lead's review of the split** (review finding R12). `HUMAN_LEAD_WORDS_15.md`, item 1: he reviews the partition of record, which "stands unless he says otherwise after reviewing it". The drafter found no record that closes it. Every count of section 6A rests on the split | The human lead | Open, as far as the records read show |
| 4 | ADR-0033 choice 1, the model list | The human lead | **Decided: set B, four models** (`HUMAN_LEAD_WORDS_17.md`, `_18.md`) |
| 5 | M0's source-level verification and package file (stage D0a) | M0 | Reported: `SOURCE_VERIFICATION.md`; `requirements-m0-v2.txt` is the file of record (`D0A_RECORD_v2.md`, the implementer's own record) |
| 6 | **M0's downloads and load gate** (D0b, G-load), with the precision verified from the loaded tensors; the short addendum to ADR-0033 that removes the float16 fallback | M0; the human lead | D0b: the clerk's inventory only; nothing fetched. G-load not run. The addendum is not approved |
| 7 | **M0's harness** (I0-b: loaders, the one-system record, the tokenisation step) | M0 | Not reported as done |
| 8 | **M0's rehearsals and freeze** (R1 to R3, F): the worked token limit; level ranges, formats, scorers; the development pools, by part; the sealed pools with their fingerprint process, extended to take P11-S1's items; the sampling rule and the power simulation with its known-truth gate passed at the registered G; M0's band (ADR-0033 choice 9, open), on which H11 (b) rests | M0; the human lead for every number | Not started |
| 9 | **M0's measurement, analysis and verification** (Decision 2 of M0, then M, A, V): the development scores of the four models **on part A**, TEACHER AHEAD, the band flags; delivered by part, or through the extraction step of section 6B | M0; the human lead | Not started. The choice of P, the private retention part and the diagnostic of section 9.7 need them |
| 10 | The ruling on the WikiText-2 bytes (ADR-0033 choice 14; H9 here) | The human lead | Open |
| 11 | A seed registry revision that allocates the blocks of section 7, with the checker run | `arbor-auditor` | Not made |
| 12 | The changes to the toy implementation that drafts 10 and 11 make necessary (section 12.2), their audit, and a recorded approval of the stages on real models | The human lead; `arbor-implementer`; `arbor-auditor` | Not started; needs items 1 and 2 |
| 13 | **The measured rehearsals** (M0's R2; P11-S1's S1-b2 and S1-b4), which replace the assumed rates of section 13 | M0; P11-S1 | Not started. Decision 2 of P11-S1 cannot be asked for before them |

P11-S1 does not wait for: the R1 follow-on proposal; ADR-0033 choices that only concern M5; M1 to M4; ADR-0030; anything of P10.

**What could start before M0's models run, each only after the human lead approves it** (none loads a model, downloads anything or reads a score):

1. The independent review of draft 11.
2. The toy-implementation changes of section 12.2 and their audit.
3. The allowlist of section 6B, built from the status record of record, and guard G-BAN's planted tests against the real records. Item-side only.
4. **A capacity count for P11-S1's added demand** on the generators frozen at `7cd0ac5a` (section 6.4), reported for all four evaluations so that it cannot steer the choice of P.
5. The fingerprint file of rule B3, by the isolated rendering step.
6. The registered error simulation of section 9.7 with planted effects (no model score).
7. The seed registry revision.

**What cannot start earlier:** anything that loads a real checkpoint; the teaching material (it needs the teacher and M0's harness); P11-S1's own items of record (they must be disjoint from M0's development and sealed pools, which exist only after M0's freeze); the choice of P; the dependence diagnostic (it needs M0's part-A records); calibration; every measured number.

## 13. Size, tiers and cost — PROVISIONAL; nothing is measured for these models

**Standing of every hour in this section.** No model of set B has been downloaded or run on this machine, so no rate below can have been measured. The independent cost audit (`docs/reviews/adr-0034-p11-s1-2026-11-23/draft10_statistics_and_cost_audit/COST_AUDIT.md`) reproduced every hour figure of draft 10 within 0.05 hour from the stated rates and found no rate that is measured. **The projection is PROVISIONAL. It becomes provisional-on-measurement at P11-S1's measuring rehearsal (S1-b2) and is fixed only at the counting rehearsal (S1-b4).** Until then "audited" is the most it can be called. **Approval of the registered run (Decision 2) cannot be asked for before the measured rehearsals exist.** No cap or bound is raised in this draft: the run's bound stays 144 wall-clock hours (6 days) and 132 charged hours per planned worker, the stage caps stay twice the projection, and the work before the freeze stays capped at 72 charged hours in 5 days. The human lead's words of 2026-11-30 approve neither the registered run nor any increase of a cap.

### 13.0 Where each rate comes from (measured or assumed), and the tiers

| Rate | Central value | Where it comes from | Measured? |
|---|---|---|---|
| u_F: seconds per facts update, arms H, A / D1 / D2 | 0.4, 0.4 / 0.6 / 1.2 | Review 2's range of 0.3 to 0.5 s, with weights 1, 1, 1.5 and 3 times by parameter ratio | **Assumed** |
| u_P: seconds per procedure update, H, A / D1 / D2 | 1.5, 1.5 / 2.25 / 4.5 | Review 2's range of 1.0 to 2.0 s; Review 1's arithmetic on floating-point operations at a throughput recalled from memory | **Assumed** |
| w: seconds per worked item, student, bfloat16 | 1.0 (range 0.45 to 2.5) | Reviews 1 and 2: 250 to 350 output tokens at 140 to 550 tokens per second, from memory. The output length depends on M0's worked token limit, which M0's rehearsal R1 has not yet chosen | **Assumed** |
| d: seconds per direct item | 0.1 | Draft 5 | **Assumed** |
| φ32: float32 scoring factor | 1.75 | Review 2: 1.5 to 2 times | **Assumed** |
| φbig: sibling factor | 3 | Parameter ratio | **Assumed** |
| φR: look-up prompt factor | 1.5 | Arm R's longer prompts | **Assumed** |
| g: gates, analysis, report | 2 h | Section 13 of draft 4 | **Assumed** |
| Teacher generation | 30 to 100 tokens per second; 6 h (3 to 14) for 6,000 answers | ADR-0033 section 11: "No generation rate has been measured on this stack" | **Assumed** |
| The speed of bfloat16 on MPS under torch 2.8.0, which the precision rule makes the scoring precision | not separately costed | — | **Not measured** |
| Counting rehearsal | 13 h (6 to 30) | P10-I-S2 Part T's took 14.58 h (changelog row 34) | Measured, **for another study**: other models, another design |
| Slow-down between the two rehearsals | +45 % on training | Part T's counting cells trained 20 to 45 % slower than its measuring rates (changelog row 34) | Measured, **for another study** |
| **The registered run against its projection** | **× 1.57 on training** | Part T's registered training stage took 99.02 h against "near 63 h" projected at the counting rehearsal's rates, because three parallel cells each held 32.5 GB of MPS driver memory (changelog rows 34, 37 and 39, as the cost audit read them). Draft 10 did not cite it | Measured, **for another study** |

**Tiers.**

| Tier | What runs | What is cut, and its price |
|---|---|---|
| 1 | Both orders; 5 seeds each; H, A, D1, full D2, R; descriptive arms | Nothing |
| 1b (not in the precedence; added only by the human lead's decision H2 (c)) | One order, drawn by seed; 5 seeds; H, A, D1, full D2, R; H-oracle | The second order; the descriptive arms |
| 2 | Both orders; 5 seeds each; H, A, D1, R; reduced D2 in the first-drawn order; H-oracle | The larger model's backbone retention on worked evaluations and its second order. Descriptive arms dropped |
| 3 | One order, drawn by seed; 5 seeds; H, A, D1, R; reduced D2; H-oracle | As Tier 2, and: the second order (every label is conditional on the drawn order); **the two monitored parts are not scored**, so backbone retention rests on the four gated parts alone |
| **4 (expected under 6 days at central rates)** | **One order, drawn by seed; 5 seeds; H, A, D1, R; H-oracle; monitored parts scored** | **Arm D2 not trained: line D2 NOT TESTED (COST); the "larger dense network" half of the question is unanswered**, and the summary says so |

Cuts in every tier against draft 1, and their price:

- **Backbone retention gated on four parts, monitored on two** (was nine gated). A regression on an unscored part is not seen; a monitored one (300 items, standard error about 0.02) is printed only when large and cannot fail the arm. Abilities outside M0's battery are not measured at all.
- **The held-out clusters are not scored** (draft 1: 1,500 items; drafts 2 to 10: 500). No reading on a procedure the systems were not taught exists in this study.
- **Teacher answers limited to 192 tokens and 3,000 teaching items** (was 4,000 with no length limit).
- **Seeds rose from 3 to 5 per order** because the seed is a sampling unit; that is why one order is what fits.

### 13.1 The stage formulas (the one set; `plan_total` implements exactly these)

Rates, from the cost record: u_F[a] and u_P[a], seconds per update of the facts step and of the procedure step for arm a; w and d, seconds per worked and per direct item for the student at bfloat16; φ32, the float32 factor; φbig, the sibling factor; φR, arm R's prompt factor; g, the fixed hours. One-order tiers are costed procedure first. **X = 600 worked items (the two monitored parts; draft 10 had 1,100 with P-out), and X = 0 in Tier 3.**

| Item set | Worked items | Direct items |
|---|---|---|
| A trained cell, procedure first (P-in after step 1 and again after step 2, the private gated part, X; F-para and the three public parts) | 4,500 + X | 6,000 |
| A trained cell, facts first | 3,000 + X | 7,500 |
| A reduced D2 cell, procedure first / facts first | 3,000 / 1,500 | 6,000 / 7,500 |
| A single pass (each part once) | 3,000 + X | 6,000 |

- **Training seconds** = for each order run and each trained arm a: 5 × U × (u_F[a] + u_P[a]); plus U × u_F[H] for H-oracle; plus, in Tier 1, per order, U × (v[H] + 2 × v[A]) for H-seq, A-seq and A-replay, v being the second step's rate. A-always trains nothing.
- **Worked seconds** = w × the sum of: per order, 5 × cell × (1 + 1 + φ32) for H, A and D1; per order, 5 × 1,500 × φ32 for the hybrid's float32 scoring of P-in (draft 10 added 500 for P-out); per order, cell × φR for arm R; per order in which D2 is trained, 5 × its cell × φbig; a single pass × (1 + φ32) for arms 0 and 0-fp32; for arm 0-big, φbig × (a single pass if D2 is full, 1,500 if it is reduced or untrained); in Tier 1, per order, 4 × cell for the descriptive arms.
- **Direct seconds** = d × the same sum with direct items, with these differences: the hybrid's float32 scoring is 5 × 1,500 × φ32 per order; arm 0-big is φbig × (a single pass if D2 is full, 6,000 if reduced, 1,500 if untrained); plus 1,500 for H-oracle.
- **Composition block** (section 4A; procedure first, so the second-taught capability is the facts): training 5 × U × u_F[H] for S-train and U × u_F[H] for K; direct items 5 × 1,500 for S-train and 6,000 for K; worked items 3,000 for K.
- **Projection** = (training + worked + direct seconds) / 3,600 + g. In Tier 2 the reduced D2 runs in one order and is costed procedure first.

**The table.** The first column of hours is draft 10's, with the held-out part scored; the cost audit reproduced each of those within 0.05 hour. The second is draft 11's, without it. **The second column is the drafter's own arithmetic** (a standard-library implementation of the formulas above, which reproduces the first column and the audit's margins before it is used for the new figures) **and has not been reproduced by anyone.** For Tier 4 at U = 1,000 the audit gives the same 52.05 h, and 53.92 h with the composition block.

| (Tier, U), one worker, central rates | Draft 10 (held-out part scored) | Training | Worked | Direct | Fixed | **Draft 11 projection** | Admissible under 6 days (at most 59.4) |
|---|---|---|---|---|---|---|---|
| Tier 4, 500 | 51.8 | 4.7 | 36.3 | 4.4 | 2 | **47.4** | Yes |
| Tier 4, 1,000 | 56.5 | 9.3 | 36.3 | 4.4 | 2 | **52.0** | **Yes; 7.4 hours of room, 5.5 with the composition block (53.9)** |
| Tier 4, 2,000 | 65.8 | 18.7 | 36.3 | 4.4 | 2 | **61.4** | No, by 2.0 hours |
| Tier 3, 1,000 | 71.5 | 17.3 | 45.0 | 7.2 | 2 | **71.5** | No |
| Tier 3, 2,000 | 88.8 | 34.5 | 45.0 | 7.2 | 2 | **88.8** | No |
| Tier 1b, 2,000 (one order with the full D2 line; not in the precedence) | 110.0 | 34.5 | 59.3 | 7.2 | 2 | **103.1** | No |
| Tier 2, 2,000 | 148.0 | 53.0 | 72.7 | 11.8 | 2 | **139.6** | No |
| Tier 1, 2,000 | 212.5 | 72.0 | 107.9 | 16.4 | 2 | **198.3** | No |

**The saving, and what is done with it.** Not scoring the held-out clusters removes 15,875 worked-item seconds from Tier 4: 5 × 500 × 3.75 for arms H, A and D1, 5 × 500 × 1.75 for the hybrid's float32 pass, 500 × 1.5 for arm R and 500 × 2.75 for arms 0 and 0-fp32. That is **4.41 hours** (the cost audit: 4.4). **It is not spent.** No item count, seed, arm, comparator or training length is added on account of it; at central rates the rule chooses the same design as before, Tier 4 at U = 1,000, with more room. Tier 3 scored no held-out part in draft 10 either, so its rows do not move. If the draw gives facts first the run is about 7.6 hours cheaper than costed and the difference is not used.

Worked scoring is about 70 % of the Tier 4 projection (36.3 of 52.0 hours), so the number of updates is not the lever: halving U saves 4.7 hours.

### 13.2 What bound admits what (for decision H2)

The bound needed, in wall-clock days with one worker, is (2 × projection / 0.9 + 12) / 24. The slow-down column adds 45 % to training.

| Design | Projection | Bound needed, central | Bound needed with the slow-down | Larger dense network |
|---|---|---|---|---|
| Tier 4, U = 500 | 47.4 h | 4.9 days | 5.1 days | Not tested |
| Tier 4, U = 1,000 | 52.0 h | 5.3 days | 5.7 days | Not tested |
| Tier 4, U = 2,000 | 61.4 h | 6.2 days | 7.0 days | Not tested |
| Tier 3, U = 1,000 (reduced line) | 71.5 h | 7.1 days | 7.8 days | Gain and the first capability's retention only |
| Tier 3, U = 2,000 (reduced line) | 88.8 h | 8.7 days | 10.2 days | The same, at full training |
| Tier 1b, U = 2,000 (one order with the full line; added only on his decision) | 103.1 h | 10.0 days | 11.5 days | Full line in one order |
| Tier 2, U = 2,000 (both orders, reduced line in one) | 139.6 h | 13.4 days | 15.6 days | Reduced |
| Tier 1, U = 2,000 (both orders, full line, descriptive arms) | 198.3 h | 18.9 days | 21.9 days | Full line, both orders |

**What the reduced line costs every arm (Tier 3 at an 8-day bound):** training at U = 1,000 for every arm, with the hybrid, whose learned addressing is the least proven part, the most likely to read NOT CONVERGED AT U; no monitored parts; about 20 more hours. **What it cannot show:** the larger model's backbone retention, worked or public (the public readings are printed and enter no label); the second order. Nothing here raises the bound: the six-day cap per test stands unless the human lead changes it (decision H2).

### 13.3 Low, central and high cases, and what the drop rule does in each

The stated range of every variable rate is about half to two and a half times its central value. The rule of requirement 4 is applied to each case as written: tiers in the order 1, 2, 3, 4; inside a candidate, with the composition block and then without it; then U from 2,000 to 1,000 to 500; then NOT RUN.

| Case | Every variable rate | Tier 4, U = 1,000, with composition would cost | What the rule chooses |
|---|---|---|---|
| Low | × 0.5 | 28.0 h | **Tier 2, U = 1,000: 57.5 h, without the composition block** (costed in both orders the block would bring it to 61.3 h, so it is dropped). Both orders are run and the larger model enters on the reduced line in one order. Tier 2 is admissible only up to × 0.517 |
| Rather fast | × 0.75 | 40.9 h | Tier 3, U = 1,000, with composition: 55.5 h. One order; the reduced line; no monitored parts. Admissible up to about × 0.82 |
| A little fast | × 0.83 to 0.96 | 45.1 to 51.8 h | Tier 4, U = 2,000 (with composition up to × 0.927, without it up to × 0.966) |
| **Central** | **× 1** | **53.9 h (5.5 days)** | **Tier 4, U = 1,000, with composition; 5.5 hours of room** |
| High | × 2.5 | 131.8 h | **Nothing: NOT RUN (PROJECTED COST ABOVE THE BOUND)** |

**The design that runs depends on the measured speed** (the audit's note C6): at faster rates the rule buys the larger model's reduced line or a second order before a longer training of Tier 4. The fixed line and every label carry the tier that ran.

**The margins (the knife edge).** With every variable rate multiplied by f and the 2 fixed hours unchanged, a candidate is admissible while 2 + f × (its variable hours) ≤ 59.4, that is while f ≤ 57.4 / (its variable hours):

| Candidate | Variable hours, draft 10 (held-out part scored) | Admissible up to | Variable hours, draft 11 | Admissible up to |
|---|---|---|---|---|
| Tier 4, U = 1,000, with composition | 56.33 | **+ 1.9 %** | 51.92 | **+ 10.6 %** |
| Tier 4, U = 1,000, without composition | 54.45 | **+ 5.4 %** | 50.05 | **+ 14.7 %** |
| Tier 4, U = 500, with composition | 51.32 | + 11.8 % | 46.91 | + 22.4 % |
| Tier 4, U = 500, without composition | 49.78 | **+ 15.3 %** | 45.37 | **+ 26.5 %** |

So in draft 10 a uniform slow-down of 2 % dropped the composition block, 5 % halved the training length and 15.3 % meant NOT RUN (the cost audit's figures, reproduced). **In draft 11 the same three points are at about 11 %, 15 % and 26 %.** The room is wider and still thin against a range of half to two and a half times.

Single causes, the other rates central (draft 11):

- **Training 45 % slower** (Part T between its rehearsals): Tier 4 at U = 1,000 with composition is 58.4 h and stays admissible with 1.0 hour of room.
- **Training 1.57 times slower** (Part T's registered run against its projection): 57.4 h without composition is admissible; with it, 59.6 h is not, and the block is dropped. That overrun came from several workers sharing memory. **The run is costed for one worker, and a second worker is admitted only at rates measured with two** (requirement 9).
- **The worked-item rate alone:** the composition block is kept up to 1.15 s per item, U = 1,000 up to 1.20 s and U = 500 up to 1.33 s; at 1.5 s the result is NOT RUN (70.2 h at U = 1,000, 65.5 h at U = 500).
- **If bfloat16 failed M0's load gate and the human lead chose float32 for all scoring** (the lead takes no fallback himself; section 4.9): the cost audit's figure, with the held-out part and every pass kept, is 76.1 h, NOT RUN. The drafter's rough figure without the held-out part and without the passes that a single precision makes redundant is about 62 h at U = 1,000 and 57 h at U = 500. Neither is a plan.

**Does the six-day bound hold in the high case?** Yes, and only because the rule refuses to run. The run itself never exceeds 6 days: guard G-BOUND stops it. What is lost when the refusal comes late is the work before it: about 10 charged hours of P11-S1's own (5 to 22: item generation, the teacher's answers, the measuring rehearsal), besides M0's stages.

**What is dropped first, by the rule as written:** the larger dense model's full line and the second order (tiers 1 and 2); then the reduced line (tier 3); inside the chosen candidate, the composition block before anything else; then training length, from 2,000 to 1,000 to 500; then the run. Seeds, item counts and thresholds are never reduced.

### 13.4 Which rehearsal supplies which rate

| Rate | Supplied by | Standing after it |
|---|---|---|
| The worked token limit, the main driver of w | M0's rehearsal R1 | Fixed for M0 and for P11-S1 |
| w and d for S₀ at bfloat16; φbig; the teacher's generation rate | M0's rehearsal R2 (its measuring rehearsal), after M0's downloads and load gate. M0 trains nothing, so it can supply nothing else | Measured for scoring |
| u_F and u_P for arms H, A and D1 (float32 training with the stay-as-you-were term and its reference forward); φ32; φR; memory peaks with training state, with one, two and three workers | **P11-S1's S1-b2 (measuring rehearsal)**, after S1-b0 and S1-b1 | **Provisional**: the provisional tier, U and caps |
| Every rate, as the rule fixes the tier | **P11-S1's S1-b4 (counting rehearsal)** | **Fixed**: the plan of record |

**A cheaper way to learn NOT RUN early (the cost audit's proposal; PENDING LEAD REVIEW; decision H23, section 17.2, item 12).** S1-b0 already loads the real student for G-LOAD. A timing probe there (a few hundred updates of each arm on synthetic token sequences of the registered lengths, and bfloat16 against float32 generation on M0 tuning prompts) needs no teaching material and reads no score. It would show whether any tier fits before the teacher's 3 to 14 hours are spent, so that a NOT RUN outcome costs about 2 to 4 hours instead of about 10. It is work on a real model and needs his approval; it is not in the plan until he decides.

### 13.5 Before the freeze, and the whole study

**Before the freeze (separate cap: 72 charged hours within 5 wall-clock days):**

| Work | Central | Range |
|---|---|---|
| Teaching material: 6,000 teacher answers of at most 192 tokens, with prompts | 6 h | 3–14 |
| Measuring rehearsal | 4 h | 2–8 |
| Calibration at its real size: 36 trainings of 500 updates (48 with D2), edge runs, confirmation runs at U, calibration scoring, the power and error simulations | 14 h (20 with D2) | 7–40 |
| Counting rehearsal (Part T's took 14.6 h) | 13 h | 6–30 |
| **Total** | **37 h; 43 h with D2** (the cost audit's sums; draft 10 printed "about 38" and "about 44") | **18–92 h** (draft 10 printed "20–100") |

Arm D2 is calibrated only if the provisional tier includes it; if the counting rehearsal then drops the tier, about 6 hours of calibration are lost and the confirmation runs are repeated at the new U.

**The whole study's machine time, central and assumed:** 37 + 52.0 = 89 charged hours, 91 with the composition block (draft 10: 95.3 by the audit's sum, printed as "95 to 115"). At the bounds: 6 wall-clock days for the run plus 5 for the work before it. If "6 days for any test" is read as covering the work before the freeze too, the run's bound falls to about 60 charged hours, the admissible projection to about 27, and no tier fits (decision H4). **Plainly:** under the 6-day bound the expected design is Tier 4 at U = 1,000, and the study then says in its fixed line that the larger dense network was not tested. If even Tier 4 at U = 500 is above the limit at the measured rates, nothing runs and the question returns to the human lead. None of these figures is a measurement or an efficiency statement.

## 14. Stages

**Authority (one statement, the same in sections 12.2, 14, 17 and 19).** The human lead's words are recorded in `docs/reviews/adr-0034-p11-s1-2026-11-23/HUMAN_LEAD_WORDS.md`, which is the lead's report of chat. Its second sentence (2026-11-23), "I would like to draft and implement each then estimate time and after that we can decide what goes first", authorises drafting and implementation only: for this study, stage S1-a on the toy model. It authorises no rehearsal on a real model, no download, no package, no freeze and no run. Decision 2 is not given. This specification remains a draft, so code written now may need changes after his review. **The changes of drafts 10 and 11 to the toy implementation (section 12.2) are not covered by those words:** by the reading recorded on 2026-11-27 (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_15.md` on `claude/m0-impl`, item 6) the revision is drafting only, and nothing is implemented or run under it without his approval. **His words of 2026-11-30 (`HUMAN_LEAD_WORDS_17.md` there) give direction on draft 10 and say of themselves: "Do not treat this message as approval for P11-S1's registered training run or for increasing its resource caps."** They approve neither this specification, nor any stage, nor any cap. Every stage from S1-b0 on also needs M0's outputs (section 12.1), the human lead's decisions of section 17, and a recorded approval of work on real models.

| Stage | Content | Needs |
|---|---|---|
| S1-a | Section 12.2; `ruff`, `mypy`, `pytest` locally | The human lead's words as recorded in `docs/reviews/adr-0034-p11-s1-2026-11-23/HUMAN_LEAD_WORDS.md` (implementation only) |
| S1-a audit | `arbor-auditor`, a separate context, from code and records only | S1-a |
| S1-b0 | **G-ORDER first**; real loaders; G-LOAD, G-DTYPE and G-ATT on the real student; the allowlist of section 6B built from the status record of record; the fingerprint file; items generated; G-BAN and G-PARTB on every generated file and input list; overlap, pool and capacity checks; removal count; the dependence diagnostic of section 9.7; the timing probe, only if H23 is decided for it | Every row of 12.1; **the decision record with H8, H10 (both sides), H11 to H14 and H17 to H22, committed before M0 produced any model score** (requirement 17); a recorded approval of the stages on real models |
| S1-b1 | Teaching material: teacher answers, filtered; frozen by hash | S1-b0 |
| S1-b2 | Measuring rehearsal; memory peaks; provisional tier, U and caps by `plan_total` on the procedure-first order; **then** the order is drawn | S1-b1 |
| S1-b3 | Calibration, look-up threshold, confirmation runs, pilot, the power and error simulations (sections 9.5 and 9.7) | S1-b2 |
| S1-b4 | Counting rehearsal against the candidate plan; every guard; forced pauses; the tier fixed by `plan_total` at the counting rehearsal's rates | S1-b3 |
| F | Freeze. Refuses unless: plan hash as recorded by S1-b4; guard lists equal; registry revision present; **G-POWER passes**, with the power and error figures in the freeze record; **G-BAN, G-PARTB and G-ORDER pass**; the per-component dtype table is in the frozen configuration and the gates record of G-DTYPE exists; every number of both config files confirmed by the human lead | S1-b4; the implementation audit |
| — | **Decision 2 (the human lead). Not given, and not asked for.** It cannot be put to him before the measured rehearsals (S1-b2, S1-b4) and the freeze exist. He then receives the plan at measured rates and the power and error figures of sections 9.5 and 9.7 | F |
| Run | gates → train → generate → score (sealed) → analysis, once → report | Decision 2 |
| V | `arbor-auditor` recomputes every label from raw records with code that imports nothing from the study; the outcome record is written only after that | Run |

## 15. Files

New files only. `uv.lock` and `pyproject.toml` do not change by this specification.

- `studies/p11s1/`: the modules of section 12.2, `launch/`, `freeze/`, `README.md`.
- `configs/p11s1_hybrid.toml` (thresholds, sizes, grids, seeds, and the dtype of every component of every arm and stage) and `configs/p11s1_caps.toml` (caps and bounds). A test asserts that every number in this ADR equals the configs' values.
- `tests/test_p11s1_*.py`.
- `results/p11s1-freeze-<date>/`, `results/p11s1-run-<date>/`; run directories under the git-ignored `experiments/`.
- `results/p11s1-decisions/decision_record.json` (requirement 17), committed before M0 produces any model score.

## 16. Honest limits, and what would count against the hybrid

**What would falsify the hybrid's advantage here.** The pilot stopping on facts; arm H not acquiring a capability an alternative acquires; HYBRID BEHIND on any line; HYBRID RETENTION FAILS, which means the memory disturbs the backbone it is meant to leave alone; line R at HYBRID BEHIND or NO ADVANTAGE SHOWN, which means plain look-up does as well; line A at NO ADVANTAGE SHOWN, which means adapters with a selector already retain and gain as well; ADDRESS COLLAPSE. A TRADE-OFF is not the advantage asked about. **At M0's registered counts several of these cannot be read at confirmatory standing, and the labels NO ADVANTAGE SHOWN and HYBRID BEHIND (RETENTION) cannot be reached at all (section 10.3).** What can count against the hybrid at confirmatory standing: the pilot stopping on facts; arm H not acquiring the facts when an alternative does; BEHIND on F-para; FAILS on RET-SEQ for the facts or on a public set. Everything on the procedure is an exploratory indication only, in either direction.

**What the drafter expects, before any observation.** Addressing learned from natural text is the weakest point. Adapters with a selector are a strong retention baseline, and line A is more likely LEVEL than AHEAD. Look-up is expected strong on facts and weak on the procedure. Full fine-tuning is expected to lose retention. None of this is a measurement.

**Limits.**

- Two capabilities, one backbone, one memory size, one teacher, five seeds. In the tiers that can fit: one order, so every label is conditional on it; and the larger dense model either on a reduced line (gain and the first capability's retention only) or not tested at all.
- Abstention is soft: a trained block adds some read at every token, and reads grow with the number of blocks. "Retrieves only what is needed" is not shown by this design.
- The planning value for the spread between seeds is unverified; if the real spread is larger, more readings are INCONCLUSIVE.
- Five seeds give a bound on 4 degrees of freedom. At the margin of 0.03 retention on the public sets is underpowered even at the planned seed spread of 0.015.
- The verdict equalisation is exposure; under matched time the order may differ.
- Every trained arm receives the stay-as-you-were term; retention without it is not shown.
- One step of growth. Reads grow by eight rows per block; many blocks are untested.
- Backbone retention is gated on four evaluations.
- Private generated evaluations are narrow. The taught procedure is 8 or 13 clusters, its bounds are t bounds on at most 4 degrees of freedom, and a label on it speaks under the cluster model computed from these few clusters. More items do not widen it. Choice 19 was not taken.
- The procedure's gain reading is in distribution: new items of taught clusters. The held-out clusters are not scored, so the study has no reading on any procedure it did not teach.
- **No line label and no summary is confirmatory at M0's registered counts, and no favourable line label is reachable.** The confirmatory readings are part-level: invented facts and three public sets, in one order, for one student.
- Independence between the part-A clusters is an untested working assumption. Where an effect sits in one or two clusters the registered bound's error rate on a private part is above 0.05 (section 9.7).
- Every hour of section 13 is assumed; no rate is measured for these models.
- bfloat16 on MPS under torch 2.8.0 has been exercised on tiny random models only.
- Every teaching-part cluster is in one borderline group: the "untaught" private retention part is, by the auditor's own judgement, near the taught procedures.
- The teaching ban is checked mechanically on generated material and on template text. Text from other sources that exercises a held-out procedure without its template is not caught (section 6B).
- Learned composition is compared with a switch set by rule on inputs that are easy to tell apart. It does not show discovery of a capability, and at one seed its comparators carry no bound (section 4A).
- Facts are invented: F-para tests recall under a changed question.
- No trained dense retriever is compared in arm R.
- The read scans every key; nothing here bears on reading a large memory cheaply.
- A LEVEL label allows a true difference of up to 0.05.
- Evaluation and teaching code come from agents of one provider.
- Whether torch 2.8.0 trains these models in float32 on this machine at useful speed is not known.

## 17. Decisions: what the human lead has directed, what is still open, and what must exist before approval of the registered run

The lead takes none of these decisions. Every recommendation was written with M0's item-side counts in view and with no score of any model. **By requirement 17, every decision that can change which evaluation becomes P or what is read (H8, H10 to H14, H17 to H22) must be recorded, with its "observed before" line, before M0 produces any model score.** Identifiers are those the rest of the text uses. H3 and H7 were decided before draft 10 and H6 on 2026-11-30 (section 17.5).

**Authority (one statement, the same in sections 12.2, 14, 17 and 19).** The human lead's words are recorded in `docs/reviews/adr-0034-p11-s1-2026-11-23/HUMAN_LEAD_WORDS.md`, which is the lead's report of chat. Its second sentence (2026-11-23), "I would like to draft and implement each then estimate time and after that we can decide what goes first", authorises drafting and implementation only: for this study, stage S1-a on the toy model. It authorises no rehearsal on a real model, no download, no package, no freeze and no run. Decision 2 is not given. This specification remains a draft, so code written now may need changes after his review. **The changes of drafts 10 and 11 to the toy implementation (section 12.2) are not covered by those words:** by the reading recorded on 2026-11-27 (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_15.md` on `claude/m0-impl`, item 6) the revision is drafting only, and nothing is implemented or run under it without his approval. **His words of 2026-11-30 (`HUMAN_LEAD_WORDS_17.md` there) give direction on draft 10 and say of themselves: "Do not treat this message as approval for P11-S1's registered training run or for increasing its resource caps."** They approve neither this specification, nor any stage, nor any cap.

### 17.1 What he directed on 2026-11-30 (recorded as directed; provisional where he said provisional)

| Matter | His direction | How draft 11 carries it |
|---|---|---|
| The model list (ADR-0033 choice 1; draft 10's H6) | **Decided.** Set B: student `Qwen/Qwen2.5-0.5B-Instruct`, larger dense reference `Qwen/Qwen2.5-1.5B-Instruct`, teacher `Qwen/Qwen2.5-7B-Instruct`; "Keep GLM teacher" (`_18.md`). A practical choice for this first experiment, not a commitment to Qwen2.5 | Section 3. No longer a decision of this section |
| Precision | **A rule of his.** bfloat16 at least for pretrained models and memory weights; float32 training at first; mixed precision only after separate validation; no 4-bit or 8-bit quantisation in registered comparisons; frozen, and verified from the loaded tensors | Section 4.9; guard G-DTYPE. No float16 fallback is taken by the lead |
| H10, private parts at few clusters | **Option (b), on five conditions**: (1) the power calculations reproduced independently and the small-cluster assumptions tested; (2) the independence of the connected part-A group investigated; (3) the 0.03 margin and every scientific threshold unchanged; (4) underpowered findings labelled, exploratory evidence kept apart from confirmatory; (5) no report of capability parity, generalisation to unseen procedures or successful modularity from results that cannot support it | Conditions 1 and 2: the audit, carried into sections 9.5 and 9.7. Condition 3: no threshold changed. Conditions 4 and 5: section 1A and the non-claims of section 1. **The review's blocking finding B1 required the option to be split.** Gain side: carried as directed; one named departure is his to confirm (17.2, item 1). Retention side: **not taken** (17.2, item 2) |
| H11 (b), H12 (a), H13 (b), H21 (b), H22 (a) | **Provisionally favoured, "subject to the independent review"** | Each is written into the text and takes effect only through the decision record. The review objected to none of the five as a choice; it required H22 to say what it relaxes (17.2, item 3) and noted what H11 rests on (item 5). Each is listed in 17.2 for his confirmation |
| H14, the held-out clusters | **He leans to (b)**: "preserving the scarce held-out procedure data for a future adequately powered experiment rather than consuming it now for descriptive results" | Drafted as (b). Sections 6.1 and 6B. Listed for confirmation (17.2, item 4) |
| H17, learned composition | **"Keep learned composition as an exploratory, descriptive component without increasing the approved compute budget"** | Section 4A; requirement 16; guard G-COMP. Never CONFIRMATORY; never costs a tier or a training length; dropped first; cannot consume the registered run's caps while running. H18 to H20 stay open |
| Before final approval is asked for | The independent review finished; the revised statistical justification; any blocking finding left; the cost projection, measured or audited | The review and the audit of draft 10 are committed and applied here (section 18.9). The cost projection is audited, not measured (section 13). Draft 11 itself is not yet reviewed |
| His priority | "demonstrating modular capability acquisition and retention. I would rather accept an inconclusive result than turn an underpowered experiment into a misleading success claim" | The non-claims of section 1; section 1A. At the registered counts this study cannot demonstrate it, and says so |

### 17.2 Still open, each with options and one recommendation

**Three of these (items 1 to 3) are departures from approved rules. Each is named as leaning toward a pass or toward running, and each has "decline" as an option.**

1. **[H10, gain side] Reading the procedure's gain part although it cannot reach the registered power.** As directed, the freeze does not refuse on P-in and its readings are computed by the registered bound, EXPLORATORY and marked UNDERPOWERED AT THE REGISTERED CLUSTER COUNT. **This departs from ADR-0032 section E2 item 3 (the power rule: a part that cannot reach the registered power is NOT EVALUABLE (UNDERPOWERED)). It leans toward running the study and toward printing readings the rule would withhold.** His direction of 2026-11-30 was given before this was named to him. *Options:* (a) confirm, with the departure named; (b) decline: P-in is NOT EVALUABLE (UNDERPOWERED), guard G-POWER refuses the freeze, and P11-S1 does not run in this form. *Recommended:* (a). No label can become confirmatory through it, and the alternative teaches nothing about the procedure at all.
2. **[H10, retention side] A HOLDS on the private retention part.** Under draft 10's H10 (b) the private gated part could read HOLDS: the lower bound of (arm − S₀) above −0.03. That is the NO HARM test against S₀ by another name, on a part whose margin M0 will most likely read NOT EVALUABLE. **ADR-0033 addendum 1, section 6, approved, forbids P11 to take it; taking it would be a departure from the addendum and from ADR-0032 E2 item 3, and it leans toward passing: it is the only way a line could read HYBRID AHEAD or NO ADVANTAGE SHOWN (LEVEL).** *Options:* (a) decline, as drafted: a private retention reading is FAILS or INCONCLUSIVE, no arm's retention status is HOLDS, and no favourable line label is reachable; (b) take the departure: the private part may read HOLDS as an EXPLORATORY reading and count in the status, so that LEVEL and AHEAD labels become reachable, as EXPLORATORY labels only. *Recommended:* (a), decline. A favourable label resting on a reading the addendum forbids is the misleading claim his fifth condition rules out.
3. **[H22] Retention on the public sets at the margin of 0.03.** He provisionally favours (a). **Option (a) removes draft 9's declaration rule for the public parts, so that a part-level HOLDS becomes reachable on parts that rule would declare NOT EVALUABLE (UNDERPOWERED) (planned power 0.74 to 0.86 against 0.956); it departs from ADR-0032 E2 item 3 and leans toward passing.** Draft 10 did not say so (review finding R10). *Options:* (a) confirm: the registered bound decides, CONFIRMATORY, UNDERPOWERED AT THE REGISTERED MARGIN, with the power printed; (b) decline: the public parts are declared underpowered, no part can read HOLDS, FAILS stays readable; this is the option least favourable to a pass; (c) more public items per part, about 4,000, which M0 does not provide; (d) a wider retention margin for this study: a relaxation, his alone, and against his third condition. *Recommended:* (a). On item units the bound's error rate is controlled, so a HOLDS there is a valid reading of low power, and it feeds no status and no line label in draft 11. Not recommended: (d).
4. **[H14] The held-out clusters.** *Options:* (a) score them once, descriptively: the only reading on untaught procedures, at the price that every later P11 teaching design would be chosen by people who have seen part-B readings, which is what addendum section 13 item 15 guards against; (b) not scored in P11-S1, as drafted on his lean; (c) scored, with the scores sealed and unopened until M5's freeze or his release (the review's suggestion, R9): the data are still consumed by a study that cannot use them. *Recommended:* (b), confirm the lean.
5. **[H11] What "evaluable" means in the choice of the procedure.** *Options:* (a) M0's power reading: most likely no evaluation qualifies and nothing runs; (b) M0's floor-and-ceiling band for the teacher on part A, with TEACHER AHEAD as M0 computes it; (c) he names the procedure himself before any model is scored. *To know about (b):* the band is ADR-0033 choice 9, still open, and its ceiling of 0.90 would exclude an evaluation on which the teacher scores above 0.90 on part A; and the choice rests on M0's bound, which has no slack at these counts (section 9.7). *Recommended:* (b), confirm.
6. **[H12] Clusters that an untaught evaluation shares with the taught one.** *Options:* (a) excluded from the private retention parts and printed apart; the evaluation is chosen first from M0's part-A record as computed, the exclusion follows; (b) as draft 9: scored as untaught. *Recommended:* (a), confirm. It is the stricter option.
7. **[H13] R1 as the procedure.** *Options:* (a) R1 stays a candidate (4 teaching clusters, 3 degrees of freedom); (b) R1 is removed from the candidates for P before any model is scored and stays eligible as a retention part; (c) wait for new R1 lineages. *Recommended:* (b), confirm. Not recommended: (c).
8. **[H21] RETENTION NOT CHALLENGED.** *Options:* (a) a flag only; (b) binding: an arm that did not acquire the second-taught capability cannot have the retention status HOLDS (it reads NOT EVALUABLE, counted as INCONCLUSIVE); a FAILS stays a FAILS. *Recommended:* (b), confirm. Written this way it can only remove favourable readings.
9. **[H18] Learned composition: which mechanism.** *Options:* (a) arm H as registered: its per-token read shares are the learned composition, and nothing is added; (b) (a) and a further one-seed arm with a router, about 2.3 hours; (c) replace arm H's abstention by a router: a new system under test. *Recommended:* (a). It adds no compute.
10. **[H19] Learned composition: comparators and seeds.** *Options:* (a) the switch-trained comparator at five seeds and the constant-weight comparator at one seed: about 1.9 hours inside the unchanged bound; (b) both at one seed: about 1.3 hours; (c) both at five seeds: about 6.3 hours and a calibration; (d) no trained comparator: the diagnostics only, no added compute at all. *Recommended:* (a), which is what the review of ADR-0036 asked for at the smallest size; (d) if "without increasing the approved compute budget" is to be read as no added task at all. Until this is recorded the comparators are in no plan. Not recommended: (c), which would spend the hours saved on the held-out part.
11. **[H20] Learned composition: a replay arm.** *Options:* (a) none; the question is left open and the report says so; (b) one further one-seed arm, named for what it is. *Recommended:* (a).
12. **[H23, new] A timing probe at S1-b0** (the cost audit's proposal; section 13.4). *Options:* (a) run it: about 2 to 4 hours of work on the real student, no score read, so that a NOT RUN outcome is known before the teacher's 3 to 14 hours are spent; (b) do not: the rates are first measured at S1-b2. *Recommended:* (a). It is work on a real model and needs his approval like every real-model stage.
13. **[H15] The teaching ban and text from other sources (section 6B).** *Options:* (a) the mechanical rules B1 to B6; anything subtler is not screened, and line H says so; (b) add a reading of samples of teacher outputs and background windows by an independent auditor for part-B procedures; (c) wait for M1.5's specification. *Recommended:* (a).
14. **[H16] Where P11-S1 trains.** *Options:* (a) M0's pinned package file for training and scoring, with gates G-LOAD and G-DTYPE; (b) training in plain torch on the locked environment, checked once against the pinned library. *Recommended:* (a).
15. **[H8] Every number.** As in draft 9: γ_F 0.20, γ_P 0.05, μ 0.03, ε 0.05, ρ 0.05; σ_plan 0.015 (unverified, power statement only); N 4,096, key width 64, top-8 per block, temperature 0.2; 2,048 facts; 3,000 teaching items of at most 192 answer tokens; 1,500 items per gated part, 300 per monitored part; 5 seeds; the grids of 8.1; U from {500, 1,000, 2,000}; caps at twice the projection, 10 % reserve; 144 wall-clock hours, 132 charged hours per planned worker, 72 per worker before the freeze; the settings of section 4.10 and the planning rates of section 13. From draft 10: the teaching draw balanced per cluster; 13-grams shared by half of 200 renderings; 0.10 for COMPOSITION CONSTANT. **New in draft 11:** 999 relabellings and level 0.05 for the dependence diagnostic; distance 2 for the descriptive restriction of the private retention part; 1e-6 for the recomputation of a read share; the grid of the error simulation. **One number is missing and is his:** the lead at which F-para's power is declared for guard G-POWER. *Options for it:* 0.05, the LEVEL band, at which the planned power is 0.93 and the freeze passes; 0.04, at which it is 0.76 and the freeze refuses. *Recommended:* 0.05, named as the option that lets the study run; a lead smaller than the band can read LEVEL by rule 4 of section 9.4. δ_e is not among the numbers: he fixed it at 0.03. None of draft 9's numbers is changed.
16. **[H24, new] Mixed-precision training.** By his rule it needs a separate validation. *Options:* (a) none in P11-S1, as drafted: float32 training only; (b) a separate, registered validation check, specified and approved on its own. *Recommended:* (a).
17. **[H2] The larger dense network, which his question names.** *Options:* (a) raise the run's bound to about 8 days for a reduced line; (b) keep 6 days and answer it in a follow-on study on the same frozen items; (c) about 10 to 11.5 days for a full line in one order, about 19 to 22 for the full design (section 13.2). *Recommended:* (b). His six-day cap per test stands unless he changes it, and his words of 2026-11-30 raise no cap.
18. **[H4] What the 6 days cover.** *Options:* (a) the registered run, with the work before it capped separately at 72 charged hours in 5 days; (b) everything, in which case no tier fits. *Recommended:* (a).
19. **[H5] One order or two.** *Options:* (a) one order drawn by seed; (b) both, about 13.5 to 15.5 days. *Recommended:* (a).
20. **[H9] The WikiText-2 bytes** (ADR-0033 choice 14). *Options:* count them in the ledger; do not. *Recommended:* count them.
21. **[H1] The scope of what has started.** His words of 2026-11-23 are read as covering drafting and the toy-model implementation of draft 9; his "6 yes" of 2026-11-27 and his words of 2026-11-30 as direction for revising the specification, drafting only. *Options:* (a) confirm; (b) correct. *Recommended:* (a).

### 17.3 What must exist before approval of the registered run can be asked for

1. **Draft 11 reviewed** by an independent context, with no blocking finding left, and the specification approved by him.
2. **The decision record** with H8, H10 (both sides), H11 to H14 and H17 to H22, committed **before M0 produces any model score** (requirement 17).
3. **His review of the split** (section 12.3, item 3).
4. **M0's records that P11-S1 depends on**: the load gate with the precision verified from the loaded tensors; the harness and the one-system record; the freeze; the part-A development scores of the four models; the fingerprint process extended to P11-S1's items (section 12.1).
5. **The audited implementation** of this specification, and his approval of the stages on real models.
6. **The measured rehearsals**: M0's R2 for the scoring rates, P11-S1's S1-b2 and S1-b4 for the training rates, the memory peaks and the plan of record. Until S1-b4 the cost projection is provisional.
7. **The freeze**, with the power and error figures of sections 9.5 and 9.7 printed for him.

Only then is Decision 2 put to him. Nothing in this draft asks for it.

### 17.4 Settled by the lead, and reported to the human lead

| # | Matter | Position in this draft |
|---|---|---|
| L1 [1] | Standing | Beside the M ladder, with its own labels; no rule of ADR-0032 is amended. The two departures from its power rule are the human lead's (17.2, items 1 and 3) |
| L2 [5] | What is taught | Invented facts and one procedure chosen by rule, from the Qwen teacher's rule-checked answers of at most 192 tokens |
| L3 [10] | Line A's variant | Adapters with one frozen selector head each; the always-on variant is descriptive |
| L4 [11] | The pilot rule | Stop before the registered run if the hybrid's calibration gain on facts is under γ_F/2 or no arm reaches γ_P/2 on the procedure; the numbers follow H8 |
| L5 [12] | The hybrid's own design | Kept plain: no term against address collapse, one read site; the pilot and the oracle diagnostic report |
| L6 [13] | The oracle-address diagnostic for facts | Included, one seed, labelled, in no verdict |
| L7 [15] | Seed blocks 410001–419999, 341001–341999, 954001–954999 | Subject to the auditor's registry revision and checker run |

### 17.5 Decided earlier (recorded; no longer open)

| Item | Decided | Record |
|---|---|---|
| H3, how private items are sampled (ADR-0033 choice 19) | **Lineages are not strata.** The cluster is the unit; a private part is one stratum; CR1; t on G − 1; no minimum G | ADR-0033 addendum 1, sections 5, 9 and 13 (approved 2026-11-26) |
| H7, how the models are run (ADR-0033 choice 8) | **A separate hash-pinned package file**; what remains is H16 | `HUMAN_LEAD_WORDS_15.md` on `claude/m0-impl`, item 3 |
| H6, the model list (ADR-0033 choice 1) | **Set B with four models** | `HUMAN_LEAD_WORDS_17.md`, `_18.md`; changelog rows 56 and 57 |
| The domain list (ADR-0033 choice 2) | Five domains; R1, R2, M1 and C1 stay gate candidates for M0 | `HUMAN_LEAD_WORDS_13.md` there |
| The margins (ADR-0033 choice 3) | Option (a), and on 2026-11-30 the value, **0.03 for every evaluation** | `HUMAN_LEAD_WORDS_15.md`, item 2; `HUMAN_LEAD_WORDS_16.md`; changelog row 55 |
| The precision rule | bfloat16 at least; float32 training; no quantisation; verified from loaded tensors | `HUMAN_LEAD_WORDS_17.md`; changelog row 56 |
| Learned bank composition | Moved from P10-I-S2-D1 (ADR-0036) into this study; exploratory and descriptive, with no increase of the compute budget | `HUMAN_LEAD_WORDS_15.md`, item 7; `HUMAN_LEAD_WORDS_2.md` in ADR-0036's review folder; `HUMAN_LEAD_WORDS_17.md` |
| R1 | Not repaired inside M0 | `HUMAN_LEAD_WORDS_15.md`, item 5 |

## 18. Reviews 1 to 3, the implementer's items, implementation audits 2, 4 and 7, and drafts 10 and 11: what was done

### 18.1 Review 1 (applied in draft 2; rows as written then, some since superseded by 18.2)

| Defect | Change | Where |
|---|---|---|
| B1 pooling over orders | Every reading is per order; lines take the conjunction over the orders run, as ADR-0032's retention rule; Tier 3 runs one order drawn by seed | 1, 5, 9.1, 9.3, 9.4 |
| B2 append not an identity | Per-block top-8, softmax, no-read entry and gate; zero-gate blocks skipped; G-ATT (b) | 4.2, 11.1 |
| B3 parameter match unreachable | Per-module rank allocation by a fixed rule; never above, at most 0.1 % below; arithmetic shown; guard G-PARAM | 4.8 |
| B4 budget arithmetic | One function, `plan_total`; admissible projection 59.4 h stated; fixed precedence; second check after the counting rehearsal; calibration costed at its real size | 11 (2–5), 13 |
| B5 D2's reference | Arm 0-big for acquisition and retention | 9.2, 9.3 |
| B6 power under the approved rule; seed as a unit | Three-column power table (as approved with G 5–7, as approved repaired, choice 19); consequence stated; seed variance in every bound, 5 seeds, t on 4 degrees of freedom; facts one per entity | 7, 9.1, 9.5 |
| R1 adapter with learned selector | It is arm A and carries line A; always-on is descriptive | 4.3, 4.7 |
| R2 look-up abstention | Threshold θ fixed on calibration items by the 1 % rule | 4.6 |
| R3 rate search | Grids, edge rule, criterion with a retention condition, equal budget | 8.1 |
| R4 pilot | NOT STARTED: PILOT, thresholds for the human lead | 8.3 |
| R5 precision | float32 training for all; D1 scored in float32 against arm 0-fp32; cast losses recorded | 4.9 |
| R6 lengths, initialisation, ties, chunking | Stated | 4.2, 6.3 |
| R7 13-gram on boilerplate | Template text masked; removal count measured before the threshold | 6.4 |
| R8 terminal labels | Added | 10.1 |
| R9 approval hash in extensions | Added and verified by code | 11 (6) |
| R10 guard list; calibration validity | List completed (G-CAL, G-LOAD, G-POOL, G-CAPACITY, G-PARAM, G-FINITE, G-ATT b); rule 4 carried; caps in a separate file; static tests and a choke point | 8.4, 11 (13), 11.1 |
| R11 symmetric every-cell conditions; seed interval | Every directional reading has its condition; the seed term is inside the registered bound | 9.1 |
| R12 M0 repairs as dependencies | Listed | 12.1 |
| R13 band against μ | Band kept at 0.05, named in the label, limit stated; his number | 9.4, 16, 17 (8) |
| R14 table and summary | The two MIXED cells carry HYBRID BEHIND; summary rule 2 names a failing hybrid; rule 3 reads fields | 10.3, 10.4 |
| R15 WikiText-2 ruling | Decision 14; dependency | 6.3, 12.1, 17 |
| R16 loader gate | G-LOAD: gradient check, stored tokens, failure label | 3 |
| R17 pre-freeze cap and the 6-day reading | Costed at 32 h central, cap 72 h; both readings and the total stated | 13, 17 (2) |
| R18 memory figures | Withdrawn; measured; D1's reference copy counted | 11 (9) |
| A1 power arithmetic | Recomputed throughout under the new bound | 9.5 |
| A2 retriever limit | Stated | 4.6, 16 |
| A3 D1 and D2 named for what they are; vacuous byte equalisation | Applied; dropped | 4.4, 4.5, 4.8 |
| A4 the hybrid's design strength | Stated as a non-claim and put as decision 12 | 1, 4.2, 17 |
| A5 per-lineage and per-task differences | Printed | 9.1 |
| A6 family-wise rate | Stated on the summary label; no correction applied, because the every-cell conditions already lower it and a correction on 4 degrees of freedom would remove most of the power | 9.5 |
| A7 labels as enums | Applied | 10 |
| A8 level-stratified draw; teacher accuracy | Applied; P needs teacher accuracy of at least 0.60 | 5 |
| A9 charged-time scale | ADR-0031's, stated | 11 (1) |
| A10 calibration facts | A separate set of 2,048 | 6.4, 8.2 |
| A11 seed blocks in later revisions | Revision 7 searched by pattern, no hit; revision 6 not searched; left to the auditor | 7 |

### 18.2 Review 2 (applied in draft 3)

| Defect | Change | Where |
|---|---|---|
| N1 zero-gate skip would stop learning | Skipped at inference only; always read in training; what "identical" means in each mode; gate-gradient check G-ATT (d) and its test | 4.2, 11.1, 12.2 |
| N2 precision confound on line D1 | Precision table for every arm; the hybrid also scored in float32 on the gain parts and compared with D1 there; retention statuses each inside one precision; guard G-PREC | 4.9, 9.4, 11.1 |
| N3 the larger dense network | Reduced D2 line in Tiers 2 and 3, ahead of a longer Tier 4 in the precedence; its cost and limits stated; the box, the fixed line and the summary say when that half of the question is unanswered; decision H2 | Box, 1, 4.5, 9.4, 10.3, 10.4, 11 (4), 13, 17 |
| R-N3 σ_plan cannot be checked | Declared an unverified planning value with its basis; used in the power statement only; SEED SPREAD ABOVE PLAN printed; no threshold relaxed, no seed added | 9.2 |
| R-N4 freeze rule | The freeze refuses if F-para or P-in is underpowered (G-POWER) | 9.5, 11.1, 14 |
| R-N5 teacher condition | Correct and ended within 192 tokens, at least 0.60, from M0's stored outputs; the selection effect of the length filter stated | 5 |
| R-N6 selector | Fixed site; background is the same WikiText windows; one head per adapter, frozen after its step; no step-1 material at step 2; per-item routing printed | 4.3, 4.8 |
| R-N7 look-up threshold | Set on the same WikiText windows | 4.6 |
| R-N8 one order | Order and the capability whose retention was tested are in every label's text | 5, 10.5 |
| R-N9 authority; section 12.2 incomplete | The human lead's sentence recorded as reported, for the toy-model implementation only; sections 14, 17 and 19 made consistent; `teach.py`, `precision.py`, `descriptive.py`, the order draw, the selector's site and data, the gate-gradient test added; "Changes since draft 2" | 12.2, 14, 17, 19 |
| A-N1 soft abstention | Stated in the box, in 4.2 and on line H | Box, 4.2, 10.2 |
| A-N2 days and gaps | Hours are charged; the pre-freeze cap has a 5-day wall bound; what 12 hours of gap hold | 11 (3), 13 |
| A-N3 unreachable TRADE-OFF rule | Removed; rule 3 names trade-offs | 10.4 |
| A-N4 power figures | Every-cell condition included (about 0.71 at a lead of 0.04); 0.80 to 0.85 at a seed spread of 0.03; 0.93 to 0.95 under the repaired cluster rule | 9.5 |
| A-N5 common random numbers | One batch-order stream per (order, seed) for all arms | 7, 12.2 |
| A-N6 placement of raised ranks | Printed | 4.8 |
| Review 2 section 5, cost | Its figures are adopted; draft 2's were lower | 13 |

Review 3 re-verified the rank-allocation figures of section 4.8 and the Tier 3 sums of draft 3.

### 18.3 Review 3 (applied in draft 4)

| Defect | Change | Where |
|---|---|---|
| Q1 size depending on the drawn order | One-order tiers are costed on the procedure-first order; provisional tier at S1-b2, then the draw; tier fixed at the counting rehearsal's rates; stated that 6 days selects Tier 4 at central rates; table of bound against what it admits | Box, 5, 11 (4), 13, 14 |
| Q2 price of the reduced line | Stated in H2, the box and section 13: U = 1,000 for every arm, no held-out-family reading, no monitored parts, the hybrid most likely unconverged | Box, 13, 17 |
| Q3 selector quality | Heads trained on question prompts in the evaluation chat format, head 2 against step 1's prompts (a stated advantage of arm A); routing accuracy measured; SELECTOR WEAK at 0.90; line A then cannot read HYBRID AHEAD. The optional score normalisation is not taken: training the heads against each other addresses the same problem | 4.3, 5, 12.2 |
| Q4 authority | Record file committed; one statement in 12.2, 14, 17 (H1) and 19; H1 is a confirmation of scope | 12.2, 14, 17, 19; the record file |
| A-Q1 "acquired" on line D1 | H-fp32 against arm 0-fp32 | 9.4 |
| A-Q2 INCOMPLETE in the enum | Added, with the synthetic registry | 9.3, 12.2 |
| A-Q3 arm R's hidden-state site | Fixed at block ⌊B/2⌋ | 4.6 |
| A-Q4 absent precedence entries | (Tier 3, 2,000) added; why (Tier 3, 500) is absent is stated | 11 (4) |
| Review 3 section 2.2, wasted D2 calibration | Answered, not removed: D2 is calibrated only if the provisional tier includes it | 13 |

**One point where the lead's instruction and the stage order had to be reconciled.** The instruction was to fix the tier at the counting rehearsal's rate and only then draw the order at S1-b2. The counting rehearsal is S1-b4, after calibration. This draft keeps the draw at S1-b2, after a provisional tier, and fixes the tier at S1-b4; both evaluations use the procedure-first order, so the size cannot depend on the draw at either point. If the draw should instead wait until S1-b4, that is one sentence to change and costs nothing.

**Not re-verified by a reviewer:** the cost figures of section 13 as recomputed for draft 4 (the procedure-first Tier 4 column, the U = 2,000 Tier 3 column, the bound table).

### 18.4 The implementer's 19 items (settled in draft 5)

| Item | Ruling | Where |
|---|---|---|
| 1 clock | **The lead's ruling: draft 4 was wrong.** Charged time is the sum of the wall time of the processes that compute, each worker once, a waiting supervisor not counted (corrected in draft 6: draft 5 had added the supervisor, which charged one-worker stages twice); caps and both bounds checked at every task start; the bound stated in wall-clock days and in charged hours at the planned number of workers | 11 (1–3, 5), 11.1 |
| 2 no-read scale | As implemented | 4.10 |
| 3 loss, divergence, batches | Loss as implemented; batches by shuffled epochs, not with replacement | 4.10 |
| 4 LoRA form | Scale 2, Kaiming-uniform A, zero B (was scale 1, normal A) | 4.10 |
| 5 dense upper half | Blocks ≥ ⌊B/2⌋ and the final normalisation; the tied embedding and head frozen (the implementation trained the head) | 4.10 |
| 6 arm indices | As implemented | 4.10 |
| 7 selector | Standardised features, 1e-2, 1,000 updates, class-balanced (was 1e-3, 200) | 4.10, 8.1 |
| 8 retrieval | BM25; 1,024 tokens of retrieved text only; ≥ θ; ties to the lower index | 4.6, 4.10 |
| 9 every-cell wording | 9.3 now writes out 9.1's conditions | 9.3 |
| 10 no seed on either side; missing cells | One cell, item error only; fewer than five cells of a seeded arm reads INCONCLUSIVE (CELLS MISSING) | 9.1 |
| 11 placeholders | **The lead's ruling:** they stay M0's; no default in registered mode; PLACEHOLDER marks elsewhere | 9.2 |
| 12 reduced-line fallback | As implemented, with its reason in the label | 4.10 |
| 13 Tier 2's reduced D2 order | The drawn order | 4.10 |
| 14 order draw | As implemented | 4.10 |
| 15 `plan_total` | One set of stage formulas; cause of the difference stated; tables regenerated (Tier 4 at 1,000: 55.2 h, not 52 or 47.3; Tier 3 at 1,000: 71.5 h, not 69 or 59.4; draft 7 then moved Tier 4 at 1,000 to 56.5 h, section 18.5) | 13.1, 13.2 |
| 16 power | Simulation stated; 0.76 printed; cause of 0.71 stated | 9.5 |
| 17 frozen zero-gate blocks | Skipped in every mode (the implementation read them in training) | 4.2, 4.10 |
| 18 SELECTOR WEAK shares | As implemented, with the base share per gated part | 4.10 |
| 19 record keys | As implemented | 4.10 |

Row A9 of section 18.1 ("charged-time scale: ADR-0031's") is superseded by item 1. **Not verified by a reviewer:** everything in drafts 5 and 6. **Reproduced by the implementer** (reported by the lead; implementation commit `179408d8` on `claude/p11-s1-impl`; a self-check by the implementer, not an independent audit): all eight rows of the table of section 13.1 from the stated formulas, within 0.05 hour; and the power simulation of section 9.5 at 20,000 draws, 0.760 at a lead of 0.04, 0.928 at 0.05 and 0.0105 with no lead. The drafter's own standard-library recomputation gave the same table and 0.759, 0.925 and 0.011 at 200,000 draws.

### 18.5 Implementation audit 2: the nine specification changes (applied in draft 7)

| # | Audit's item | Change | Where |
|---|---|---|---|
| 1 | G-WRITE; wider G-BOUND and G-MEM | Added; 21 rows | 11.1 |
| 2 | Guards by phase; where G-FOREIGN looks | Section 11.2; requirement 8 rewritten; no rehearsal file satisfies a registered guard; the freeze's own evidence | 11 (8), 11.1, 11.2 |
| 3 | Extensions: remaining work from records; approval by commit; before the freeze | Applied; stages before the freeze cannot be extended | 11 (6) |
| 4 | W before the measuring rehearsal; caps before the freeze | W = 1 until S1-b2 has ended, then the measured admissible number, at most 3; the pre-freeze stages share 72 × W | 11 (3) |
| 5 | The hybrid's float32 scores on P-out | **The lead's ruling: both arms at the same precision on every part a line compares, P-out included.** Scored; 1.2 hours per order outside Tier 3; six table rows moved | 4.9, 4.10 (19), 13.1, 13.2 |
| 6 | Flags on lines | Both arms' flags on each line; NOT CONVERGED AT U of any arm on every label; NOT SCORED only where true | 10.5 |
| 7 | One order with the full D2 line | Named Tier 1b; outside the precedence | 13, 17 |
| 8 | How the retrieval budget is filled | Descending similarity above θ, ties to the lower identifier, stop at the first text that does not fit, never padded | 4.6, 4.10 (8) |
| 9 | Worker processes | Requirement 14 | 11 (14) |
| — | Top-8 ties on the target device (audit's advisory A9; the lead's ruling) | Stable rule in the study's code; G-ATT (e) | 4.2, 11.1 |
| — | G-PREC trusting arm keys (A8) | A `dtype` field in every score record | 4.10 (19), 11.2 |

Not specification matters and left to the implementer as the audit states them: R1-a, R3-a's code fixes, W2 to W4, R11-b, A-new-1 to A-new-4. A13 (strata with a single item) waits for M0's sampling-unit rule. **Not verified by a reviewer:** draft 7; the six moved table rows have not been reproduced by the implementer's code.

### 18.6 Implementation audit 4: specification changes (applied in draft 8)

| Audit's item | Change | Where |
|---|---|---|
| E3; item 3 of its list: the launch is not tied to the committed freeze; no Decision 2 record | Requirement 15; guard G-FREEZE; G-ID, G-PLAN and G-CAL refer to the committed freeze record; the path and format of `DECISION_2.md` | 11 (15), 11.1, 11.2 |
| E1; item 2: admissions can be forged; what the approval names | Admissions re-verified at every stage and task start against the committed approval at its pinned commit; the approval names the new cap and the index; a missing freeze commit refuses | 11 (6) |
| A-a; item 1: the lock has no row | Guard G-LOCK, status `paused:locked` | 11.1, 11.2 |
| E2; item 4: signalling a reused group | Identity verified member by member before any signal; otherwise nothing signalled, `paused:resource` | 11 (14) |
| A3: `dtype` | Required field | 4.10 (19) |
| S1: the G-WRITE row lacked the git-ignore clause | Added | 11.1 |
| A-b: the ref name | `refs/heads/p11s1-approvals` | 11 (6) |

**One ruling applied with a difference, for the lead.** The ruling asked that approvals be pinned by a commit hash reachable from HEAD. For the freeze commit and the Decision 2 record that is what requirement 15 says. For an extension approval, which is written while a run is paused, a commit reachable from the run worktree's HEAD would be a commit in the run worktree during a run, which requirement 11 forbids (and which stopped 171 cells in an earlier study). Draft 8 therefore pins extension approvals by commit hash reachable from the study's approvals ref. If the lead wants them reachable from HEAD, requirement 11 needs an exception for that one kind of commit. Left to the implementer as the audit states them: E4's tests, the lock's empty-file window, the keyword-argument error, the default worktree of the dry rehearsal, A-c, A-nan. The audit's note that stages before the freeze get no G-TREE at stage start is not changed: before the freeze there is no frozen tree to protect, and the freeze itself hashes its inputs. **Not verified by a reviewer:** draft 8.

### 18.7 The closing implementation audit (audit 7): seven specification changes (applied in draft 9)

| # | Audit's item | Change | Where |
|---|---|---|---|
| 1 | Extensions: pause record, admission, what consumes an extension, pause instead of failure | Requirement 6 rewritten; one rule for stages run as one process and for dispatched stages; a crash before a durable admission needs a fresh pause record and approval | 11 (6) |
| 2 | The freeze record: non-empty categories, a hash per input, what the freeze-phase entries hash is compared with | Stated; compared at the freeze, at launch and at every stage start | 11 (15), 11.1 |
| 3 | The first-launch record | Created once and exclusively; B_wall measured from it; missing after launch refuses under G-BOUND | 11 (15), 11.1 |
| 4 | The launcher exception; stopping workers with an unverified member | The audit's sentence, as written; an unverified member pauses the stage at stop as at resume and nothing is signalled | 11 (14) |
| 5 | Guard rows | G-FREEZE and G-BOUND gained the audit's clauses; G-CAP says a bad approval pauses | 11.1 |
| 6 | Phases: a stage resuming after an extension | Stated in the stage-start row | 11.2 |
| 7 | The number of extensions per stage | Two, stated once, in requirement 6 (e), as the configuration has it | 11 (6) |

Draft 8's sentence that an extension approval "checks that its figures equal the code's own" is replaced by equality with the pause record. Left to the implementer as audit 7 states it: the two-process lock race test (advisory). **Not verified by a reviewer:** draft 9.

### 18.8 Draft 10: every change, with its reason (reviewed once and audited once afterwards; section 18.9)

"Forced" means a registered fact or a recorded decision of the human lead leaves no other text. "Proposed" means the drafter's proposal, in force only once the named decision is taken.

| # | Change | Reason | Kind | Where |
|---|---|---|---|---|
| 1 | "Families" as the unit of the split replaced by global clusters; "the cluster is the lineage" by the cluster of the map of record | The family partition was withdrawn and the cluster partition approved (addendum sections 1, 3 and 4) | Forced | 2, 5, 6.1, 6.4, 9.1 |
| 2 | One stratum per private part; CR1; t on G − 1; a part of one cluster has no bound | Decided by the human lead (addendum section 13 items 3, 7 and 19) | Forced | 9.1 |
| 3 | The three power columns of draft 9 withdrawn; the table recomputed at G of 4, 8 and 13 | The audit counts are superseded; no minimum of 300; choice 19 not taken | Forced | 9.5 |
| 4 | P-out's suffix renamed HELD-OUT CLUSTERS, marked DESCRIPTIVE, with the value NOT EVALUABLE (ONE CLUSTER) | R1's part B is one cluster (addendum section 9 item 5) | Forced | 6.1, 10.5 |
| 5 | The third field of the fixed line; cluster counts in every private label | So that no private figure is read without its count (addendum section 6: degrees of freedom printed beside every figure) | Forced in substance; the wording is proposed | 1, 10.5 |
| 6 | The teaching ban as rules B1 to B6 with guards G-BAN and G-PARTB | Addendum section 3 item 3 and section 13 item 15, approved | Forced for part-B clusters; the ban on lineages of clusters with no part is the drafter's stricter choice, since the addendum leaves those clusters to M1.5 (corrected in draft 11); the screen's two numbers and the reading on other sources are proposed (H8, H15) | 6B, 11.1, 11.2, 14 |
| 7 | The choice of P reads part A only | Addendum section 13 item 15 | Forced | 5 |
| 8 | Draws through M0's per-cluster builder; the teaching draw balanced per cluster; the added capacity demand stated | The pool builder decided for M0 (addendum section 10 part B); capacity of record was judged on M0's demand alone | The builder forced; the per-cluster teaching balance proposed (H8) | 5, 6.4 |
| 9 | Shared clusters excluded from the private retention parts | Clusters cross evaluations (the map of record) | Proposed (H12); draft 9's wording in force until then | 6.2 |
| 10 | The loader paragraph; draft 9's recommendation of plain torch withdrawn | ADR-0033 choice 8 decided as (2) | Forced; where training runs is H16 | 3 |
| 11 | The dependency table at the state of 2026-11-27; section 12.3 | G-gen's record of record, the registration and the decisions of 2026-11-26/27 | Forced | 12.1, 12.3 |
| 12 | Section 4A, learned composition; the flag RETENTION NOT CHALLENGED on line H | The human lead moved the question here; the flag is requirement Q3 of ADR-0036's review | The move forced; the design proposed (H17 to H21) | 4A, 10.2 |
| 13 | Section 10A; the gaps of the power rule stated | The registered counts make three rules undecidable | A statement; the changes are proposed (H10, H11, H13, H14) | 9.5, 10A |
| 14 | Section 17 rewritten with options and consequences; H3 and H7 recorded as decided | The brief; the decisions of 2026-11-26/27 | Editorial | 17 |
| 15 | δ_e stated as 0.03 for every evaluation; the retention rows of 9.5 restated at that margin; U7 and H22 | Fixed by the human lead on 2026-11-30 (`HUMAN_LEAD_WORDS_16.md`). Draft 9 had the margin as "M0's" and had already said that at 0.03 retention is not powered | Forced; nothing widened; the reading is proposed (H22) | 2, 6A, 9.2, 9.5, 10A, 12, 17 |
| 16 | Four limits of section 16 rewritten or added; the statements of section 6.4 on the builder and the added demand (a row added in draft 11: no row of draft 10 named these sections) | Rows 1, 6 and 8 changed what the limits and section 6.4 must say | Editorial | 6.4, 16 |

**Kept exactly as in draft 9:** every threshold (γ_F, γ_P, μ, ε, ρ, σ_plan, the 0.90 of SELECTOR WEAK, the 0.05 of MONITORED DROP); the every-cell conditions; the tables of 10.3 and 10.4; the terminal events of 10.1; all 23 guards (two are added, none is loosened, G-POWER included); the fifteen engineering requirements; the caps, both bounds and the precedence; the tiers and every hour of section 13; the seeds; the arms and their settings; the pilot; every non-claim (two are added). **No registered number of ADR-0032, ADR-0033, its addendum or any other approved ADR is changed, and none of their files is edited.**

**Since verified in part:** the review and the audit of draft 10 recomputed the counts of section 6A and the arithmetic of sections 4A.3, 9.5 and 13; what did not reproduce is corrected in draft 11 (section 18.9). **As written in draft 10, not verified by a reviewer:** draft 10, including the arithmetic of sections 4A.3 and 9.5 (the drafter's standard-library script, kept in scratch at `experiments/_scratch/p11_s1_draft10_20261127/arith.py` in the main checkout and not committed; it reproduces draft 9's 51.8, 56.5 and 65.8 hours for Tier 4 before it is used for the new figures) and the counts of section 6A (read from M0's JSON records by the drafter).

### 18.9 Draft 11: the review and the audit of draft 10, and every change with its reason (not reviewed)

Draft 10 had two independent documents, both by `arbor-auditor` contexts (Claude Opus 5.5, as their own headers state), neither of which read the other: **the review** (`docs/reviews/adr-0034-p11-s1-2026-11-23/draft10_review1/REVIEW.md`) and **the statistical justification and cost audit** (`docs/reviews/adr-0034-p11-s1-2026-11-23/draft10_statistics_and_cost_audit/STATISTICAL_JUSTIFICATION.md` and `COST_AUDIT.md`). Where two findings conflict the stricter is taken, and the row says so.

**(a) The review: 2 blocking, 12 required, 15 notes.**

| Finding | What was done | Where |
|---|---|---|
| B1 H10 (b) on the retention side takes a reading the addendum forbids | H10 split. Gain side kept as directed, with the departure from ADR-0032 E2 item 3 named. Retention side not taken: a private retention reading is FAILS or INCONCLUSIVE, never HOLDS; no arm's status is HOLDS; no line reads LEVEL or AHEAD. The departure from the addendum is listed as its own decision with "decline" drafted. Stricter than the audit's B1, which would have kept such labels as exploratory; both are applied | 9.3, 9.4, 9.5, 10.3, 10.4, 10A, 17.2 (items 1 to 3) |
| B2 decisions can be taken after scores exist | H8, H10 to H14 and H17 to H22 are recorded before M0 produces any model score (stricter than the review's "before stage M": rehearsal scores count); the freeze checks commit ancestry; "marked 'his'" replaced by the list | 11 (17), 11.1 (G-ORDER), 12.3, 14, 17 |
| R1 two facts of 6A | 14 part-B clusters in 12 groups; the large group holds 57 clusters; the 15th part-B cluster named. The drafter recounted the first from the records | 6A |
| R2 the LEVEL row at power 0.60 | Row replaced by the independent figures, with whose they are | 9.5 |
| R3 retention at 0.03 overstated | Figures with the every-cell condition; the cap of 0.891; U7 restated: every gated part is declared underpowered under draft 9's rule | Summary, 9.5, 10A |
| R4 stale family-wise figure | Recomputed per part class and τ; the label that carried it is no longer reachable | 9.5 |
| R5 G-BAN refuses the draft's own calibration items | Five allowlist entries by role; a test admits the specification's own calibration set | 6B (B1), 8.2, 11.1 |
| R6 G-PARTB against the overlap checks and the screen | No P-out exists (H14 (b)); the screen writes a fingerprint file only, and the checks read only that | 6B (B3, B5, G-PARTB), 6.4 |
| R7 the B3 screen is not mechanical | Screened lineages named; renderings from pinned code or committed renderings, else NOT SCREENED and named; shared 13-grams subtracted and counted; the static test defined on the teaching import walk; the rendering step outside it | 6B (B3) |
| R8 selection inputs ambiguous about part B | "Part A" written in both; G-PARTB works by content and refuses a pooled record | 5, 6.2, 6B |
| R9 item 15 holds after the study only by promise | No part-B reading is produced, so there is nothing a later design could be chosen on; the consequence of scoring is stated, and the sealed-score option is listed and not recommended | 6B (B5), 17.2 (item 4) |
| R10 H22 (a) does not say what it relaxes | Stated, with the ADR-0032 point; (b) named as the least favourable to a pass | 9.5, 10A, 17.2 (item 3) |
| R11 the composition block can cost the registered run | Composition tasks run after every registered task of their stage, under a cap of their own, and are skipped, not paused; the change to requirement 4 is listed | 4A.3 (item 9), 11 (4, 16), 11.1 (G-COMP), 0 |
| R12 the human lead's review of the split | Listed as a dependency; no closing record was found | 12.3 (item 3), 17.3 |
| N1 the typo in section 0 | Section 0 is replaced | 0 |
| N2 rows of 18.8 | Order corrected; row 6's "Forced" corrected (the ban on clusters with no part is the drafter's stricter choice); the limits of section 16 and the statements of 6.4 named in a row | 18.8, 6B |
| N3 the retention counts in 9.5 | All counts given, by P | 9.5 |
| N4 order and classes in 10A | U4 named a validity defect; U6 before U7; U1 stops before the teaching material | 10A |
| N5 what H11 (b) rests on | Stated: M0's band is choice 9, open, with a ceiling of 0.90 | 5, 12.3, 17.2 (item 5) |
| N6 set A's bytes | Not applicable: set B is decided and the set A column is removed | 3 |
| N7 COMPOSITION CONSTANT printed whatever H17 decides | Stated: the diagnostics are always printed | 4A |
| N8 how informative the composition readings can be; no tolerance for s_j | Stated per order; a tolerance of 1e-6 proposed under H8 | 4A.3 (items 1, 6) |
| N9 the recorded index | The raw stream index before rejection | 6B (B2) |
| N10 "0.80 to 0.85" stale | Replaced by the figure at 0.03 | 9.5 |
| N11 one mean over four evaluations in the calibration criterion | Applied by a printed check per evaluation; the criterion is not changed, because changing a rule that selects every arm's setting is not the drafter's to do | 8.1 |
| N12 order of choice and exclusion | Stated | 6.2, 17.2 (item 6) |
| N13 added capacity demand on the other evaluations | Stated; the demand on part B is gone with P-out | 6.4 |
| N14 error control at 4 clusters rests on normality | Stated | 9.7 |
| N15 the box leaves out R1 | Not applicable as written: the box is replaced and R1 is not a candidate for P; its figures are in 9.5 | Summary, 9.5 |

**(b) The statistical audit: 1 blocking, 9 required, 7 notes.**

| Finding | What was done | Where |
|---|---|---|
| B1 private readings, and every label built on them, must be EXPLORATORY | The `evidence_class` field, the rule, the wording, the two blocks, the non-claims. Exactly as the audit's table 4.1, with composition never confirmatory by the human lead's direction | 1, 1A, 10, 11.1 (G-CLASS) |
| R1 the LEVEL row | Corrected (same as the review's R2); the review's simulated figures are printed beside the audit's, and for 4 clusters the stricter, "not reachable", is stated | 9.5 |
| R2 retention figures omit the every-cell condition | 0.74 and 0.86; 0.37 and 0.40 at a seed spread of 0.03 | Summary, 9.5, 10A |
| R3 register the small-cluster simulation and print error rates | Registered at the freeze, seed 410012; figures to the human lead at Decision 2 | 9.7 (5a), 9.5, 14 |
| R4 the strictest count beside every private reading | In the exploratory wording | 1A, 10.5 |
| R5 a pre-scoring dependence diagnostic with its limits | Registered as proposed, on the four models of set B; it can only strengthen a caution | 9.7 (5b) |
| R6 the private retention part sits next to the taught clusters | Distances printed; the restriction to distance 2 or more as a descriptive table; the flag extended | 6.2, 10.2 |
| R7 the unfavourable readings' fragility | FAILS and BEHIND on a private part are EXPLORATORY and are not presented as shown deficits | 1, 1A, 9.7, 10.4 |
| R8 M0's rule has no slack | Stated for arm R against arm 0 and for the choice of P | 5, 9.1, 9.7 |
| R9 a non-claim on modularity | Added, in the audit's wording | 1 |
| N1 μ at the item unit | 0.041 printed | 9.5 |
| N2 normal approximation against simulation | Stated | 9.5 |
| N3 the implementation's statistics module | For the implementer: CR1 on cluster totals equals the registered form only for equal sizes; the grouping key must be the global cluster; `LINEAGE_STRATA` to go | 12.2 |
| N4 CR2 identical to CR1 here | Stated | 9.7 |
| N5 sign-flip cannot reject at 4 clusters | Stated | 9.7 |
| N6 "part B holds 14 clusters in 14 groups" | **Not applied: it does not reproduce.** The review's script and the drafter's recount from the partition and status records give 12 groups (`C1.merge_two_sorted` with `M1.median_list`; `M1.fraction_remainder` with `R1.equivalence_exchange_rates`). The audit's conclusion that part B is the better-placed part, and is kept unscored, stands | 6A |
| N7 the counts of 6A reproduce | Noted | 6A |

**(c) The cost audit: no blocking finding, 3 required, 5 notes.**

| Finding | What was done | Where |
|---|---|---|
| C1 state the margins | The knife-edge table for drafts 10 and 11; worked scoring as the lever | 13.1, 13.3, summary |
| C2 Part T's registered overrun | Cited (× 1.57 on training); one worker costed; a second only at rates measured with two | 13.0, 13.3 |
| C3 nothing is measured; which stage measures what; the timing probe | Row by row; the rehearsal table; the probe as decision H23 | 13.0, 13.4, 17.2 (item 12) |
| C4 the totals before the freeze | 37 h, 43 h with D2, 18 to 92 h | 13.5 |
| C5 recompute for H14 (b) | Done by the drafter's own arithmetic; agrees with the audit's 52.05 and 53.92 h | 13.1 to 13.3 |
| C6 the design that runs depends on the measured speed | Stated with the cases | 13.3 |
| C7 bfloat16 on MPS unmeasured; the float32 case | Stated; no fallback is taken by the lead | 4.9, 13.0, 13.3 |
| C8 the figures reproduce | Noted | 13 |

**Counts.** 54 findings: 3 blocking, 24 required, 27 notes. **Applied: 51** (all 3 blocking, all 24 required, 24 notes). **Not applied, with the reason in its row: 3 notes** (the review's N6 and N15, which no longer apply to the text; the audit's N6, which does not reproduce).

**(d) Every change of draft 11, with its reason.** "Directed" means the human lead's words of 2026-11-30 leave no other text. "Required" means a blocking or required finding. "Stricter" means the drafter took the option least favourable to a favourable reading, and it is listed for the human lead.

| # | Change | Reason | Kind | Where |
|---|---|---|---|---|
| 1 | The one-page summary replaces the box | The brief; his conditions 4 and 5 | Editorial | Top |
| 2 | Evidence classes; two blocks; wording; guard G-CLASS | Audit B1; his conditions 4 and 5 | Required | 1A, 10, 11.1 |
| 3 | Non-claims on modularity, on unseen procedures and on private HOLDS, FAILS and BEHIND; what the study can support | Audit R9; his condition 5 | Required | 1, 1A |
| 4 | H10 split; no private retention reading can be HOLDS; no favourable line label reachable | Review B1; addendum section 6 | Required; stricter | 9.3, 9.4, 10.3, 10.4 |
| 5 | The gain-side refusal of G-POWER on P-in replaced by printed power and error figures | His direction H10 (b); the departure named | Directed; his to confirm | 9.5, 11.1 |
| 6 | H22 (a) written in for the public parts, with what it relaxes | His provisional direction; review R10 | Directed, provisional | 9.5, 10A |
| 7 | H11 (b), H12 (a), H13 (b), H21 (b) written in | His provisional direction | Directed, provisional | 5, 6.2, 9.3, 9.4 |
| 8 | The held-out clusters not scored; P-out removed everywhere | His lean on H14 | Directed (a lean) | 1, 4.9, 4.10, 6.1, 6B, 10.5, 13 |
| 9 | Decisions before any M0 score; the commit-order check | Review B2 | Required; stricter in the trigger | 11 (17), 11.1 |
| 10 | The precision rule and guard G-DTYPE; "half precision" named bfloat16; no float16 fallback | His rule | Directed | 3, 4.9, 11 (18), 11.1 |
| 11 | Section 9.7: the audit's results; the error simulation; the dependence diagnostic | His conditions 1 and 2; audit R3, R5 | Required | 9.7 |
| 12 | Corrected facts and figures | Review R1 to R4; audit R1, R2; cost C4 | Required | 6A, 9.5, 13.5 |
| 13 | G-BAN and G-PARTB rewritten | Review R5 to R8 | Required | 6B, 11.1 |
| 14 | Cost restated as provisional; cases; margins | Cost C1 to C3; his words on the projection | Required | 13 |
| 15 | Composition at run time: requirement 16, guard G-COMP; never confirmatory | Review R11; his direction | Required; directed | 4A, 11 |
| 16 | Set B with four models; the set A column and decision H6 removed | His decision | Directed | 3, 17 |
| 17 | Section 17 rewritten; H23 and H24 added; the missing number of G-POWER for F-para listed | The brief; cost C3; his precision rule; a gap draft 9 left | Editorial; one open number | 17 |
| 18 | Two seeds named inside the block already asked for (410011, 410012) | The diagnostic and the error simulation need reproducible streams | Required by 11 | 7 |

**Kept exactly as in draft 10:** every threshold (γ_F, γ_P, μ, ε, ρ, δ_e = 0.03, σ_plan, the 0.90 of SELECTOR WEAK, the 0.05 of MONITORED DROP, the 0.10 of COMPOSITION CONSTANT); the every-cell conditions; the bound of section 9.1; the tables of 10.3 and 10.4; the terminal events of 10.1; all 25 guards, of which G-POWER alone is narrowed, on P-in, by his direction (four are added: G-DTYPE, G-ORDER, G-COMP, G-CLASS); the power declaration rule of section 9.5, set aside only on P-in and on the public retention parts, each by his direction and each for him to confirm; requirements 1 to 15, with one clause of requirement 4 stated that draft 10 had left in section 4A (three are added); the caps, both bounds and the precedence; the tiers; the seeds; the arms and their settings; the pilot; every non-claim (four are added). **No registered number of ADR-0032, ADR-0033, its addendum or any other approved ADR is changed, and none of their files is edited.**

**Not verified by a reviewer:** draft 11, including the arithmetic of section 13 for the design without the held-out part (the drafter's standard-library script, `experiments/_scratch/p11_s1_draft11_20261130/cost11.py` in the main checkout, not committed; it reproduces draft 10's eight rows and the cost audit's 2 %, 5 % and 15.3 % before it is used for the new figures) and the recount of the part-B groups.


## 19. Approval record

No approval of this specification exists. Draft 11 has not been reviewed. Draft 10 was reviewed once and audited once (section 18.9); neither is an approval, an Astra review or a validation.

The human lead's words of 2026-11-27, as the scientific lead recorded and read them (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_15.md` on `claude/m0-impl`): "6 yes", read as the revision of this specification against M0's registered sets, drafting only; and "7 agree", read as moving learned composition into this specification. His words of 2026-11-30 (`HUMAN_LEAD_WORDS_17.md` and `_18.md` there) decide the model list and the precision rule and give direction on draft 10 (section 17.1). In his words: "Do not treat this message as approval for P11-S1's registered training run or for increasing its resource caps." None of these approves this draft, any implementation, any stage on a real model, any run, any cap or any open decision of section 17.2.

**Authority (one statement, the same in sections 12.2, 14, 17 and 19).** The human lead's words are recorded in `docs/reviews/adr-0034-p11-s1-2026-11-23/HUMAN_LEAD_WORDS.md`, which is the lead's report of chat. Its second sentence (2026-11-23), "I would like to draft and implement each then estimate time and after that we can decide what goes first", authorises drafting and implementation only: for this study, stage S1-a on the toy model. It authorises no rehearsal on a real model, no download, no package, no freeze and no run. Decision 2 is not given. This specification remains a draft, so code written now may need changes after his review. **The changes of drafts 10 and 11 to the toy implementation (section 12.2) are not covered by those words:** by the reading recorded on 2026-11-27 (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_15.md` on `claude/m0-impl`, item 6) the revision is drafting only, and nothing is implemented or run under it without his approval. **His words of 2026-11-30 (`HUMAN_LEAD_WORDS_17.md` there) give direction on draft 10 and say of themselves: "Do not treat this message as approval for P11-S1's registered training run or for increasing its resource caps."** They approve neither this specification, nor any stage, nor any cap. `Astra review: NOT_PERFORMED`. Claude review is not Astra review.
