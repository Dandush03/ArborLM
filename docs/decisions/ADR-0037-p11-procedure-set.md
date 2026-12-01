# ADR-0037: P11 — a purpose-built private procedure set (proposed name PS1)

**Status: DRAFT 1 — NOT APPROVED.** Drafted 2026-11-30 by the scientific lead (Claude Fable 5.2) as drafter for the coordinating lead. Not reviewed. No lineage is written, no item generated, nothing implemented, run, downloaded or trained. No lineage may be written before the human lead approves a specification.

`SPEC: PENDING ASTRA REVIEW` · `Astra review: NOT_PERFORMED`

Why this exists: the human lead, 2026-11-30, "Procedure set first" (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_20.md` on `claude/m0-impl`), after ADR-0034 draft 12 (not approved) showed that M0's registered cluster counts support no favourable reading on a procedure. His direction of the same day (`HUMAN_LEAD_WORDS_17.md`): the 0.03 margin and every scientific threshold unchanged; exploratory kept apart from confirmatory; "I would rather accept an inconclusive result than turn an underpowered experiment into a misleading success claim."

---

## First page: what a hand-written procedure set can and cannot support

Every figure is arithmetic or simulation on synthetic data by the drafter's own standard-library code (`docs/reviews/adr-0037-p11-procedure-set-2026-11-30/scripts/`), checked against the figures of ADR-0033 addendum 1 section 6 and of the statistics audit of ADR-0034 draft 10, which it reproduces. **Nothing is measured. The spread between clusters (τ) is unknown until models are scored.** "Per part" means per part of the set: the teaching part or the held-out part. Counts assume clusters that are independent, 300 items per cluster, five training seeds and a seed spread of 0.015, as ADR-0034 plans.

| Reading P11 wants | Clusters needed per part, at τ = 0.03 / 0.05 / 0.10 | Verdict |
|---|---|---|
| (a) Acquisition of a taught procedure, true gain 0.15 or more | 4 / 4 / 11; **20** for the error rate to hold when one cluster carries the effect | **Attainable** |
| (a) Acquisition, true gain 0.10 | 9 / 15 / 48 | Attainable only if clusters differ little (τ up to about 0.05) |
| (c) Hybrid ahead of an alternative, true lead 0.10 or more | 3 / 4 / 11; **20** for robustness | **Attainable** |
| (c) Hybrid ahead, true lead 0.05 | 8 / 15 / 46 | Attainable only if τ is up to about 0.05 |
| (c) Hybrid ahead, true lead 0.03 | none: the rule needs an observed lead of at least 0.03, so the power never passes 0.49 | **Not attainable at any size** |
| (d) Generalisation to held-out clusters | the same counts as (a) and (c), in a held-out part of its own | **Attainable for the same large effects**, and only for procedures like those of the set |
| (b) Retention inside the 0.03 margin, one test with power 0.8, no true change | **28 / 65 / 250** in the taught part | Reachable only if τ is about 0.03 or less; **not credible by hand** above that |
| (b) Retention inside 0.03 with the power the approved rule asks of a five-test conjunction (0.956 per test) | **none, at any number of clusters or items**: five seeds at a seed spread of 0.015 cap the power at 0.89 | **Not attainable. The limit is the seeds, not the item set** |
| (b) Detecting a retention failure, true drop 0.10 or more | 4 / 6 / 21 | **Attainable** (the unfavourable reading) |

**Plainly.**

1. **A set of about 40 registered, mutually unrelated clusters (20 teaching, 20 held-out) is the size at which acquisition, the hybrid-against-alternative comparison and held-out generalisation can be confirmatory, for large effects only**: gains of 0.15 or more and leads of 0.10 or more at any τ up to 0.10; gains of 0.10 and leads of 0.05 only if τ is 0.05 or less. Below 20 per part the registered bound's error rate is not near 0.05 when an effect sits in one cluster (0.09 at 13, 0.11 to 0.17 at 8, 0.13 to 0.28 at 4; near 0.05 from 20).
2. **Retention at the 0.03 margin cannot be made a confirmatory favourable reading by any procedure set.** With five seeds and the planned seed spread, a system that changes nothing passes one 0.03 test at most 89 times in 100 however many clusters and items there are, against the 96 the conjunction needs; if the seed spread of a difference is 0.021 the ceiling is 0.65. A single test at power 0.8 needs 28, 65 or 250 taught clusters. At 20 taught clusters a system that truly changes nothing reads HOLDS in 75, 53 or 21 cases in 100. The same ceiling binds the invented facts and the public sets at 0.03 (ADR-0034 draft 12 found it there). **What a procedure set can honestly give on retention is the interval, and a detected failure when the drop is 0.10 or more.**
3. **Writing cost for 40 registered clusters: about 150 to 500 procedures at M0's observed yield; about 100 to 200 at the yield the design discipline might give, which is unverified.** M0 wrote 165 distinct procedures (345 lineages) over several repair rounds and registered 43 clusters lying in 13 unrelated groups. Roughly 330 to 1,300 agent-hours (assumed, not measured) and under one machine-day. For retention at one-test power the same arithmetic gives 140 to 700 procedures at τ = 0.03, 325 to 1,600 at τ = 0.05 and 1,250 to 6,250 at τ = 0.10.
4. **The supply of unrelated procedures may be the binding limit, and it is untested.** M0's 165 procedures formed only 30 unrelated groups before any gate removed anything. Whether 40 unrelated, shortcut-free procedures can be written is not known; the first batch measures it, which is why this draft proposes batches with a stop rule.
5. **No number of clusters protects against something common to the whole set** (one authoring style, one answer format). At 40 clusters a shared component of 5 % of the cluster variance takes a one-seed bound's error rate to 0.17. Every reading is therefore about procedures like these, never about procedures in general.

**Honest alternatives for retention**, none recommended over another here: read retention on a procedure as an interval and a failure test only (the drafter's recommendation); accept one-test power 0.8 in place of the conjunction's power, which is a departure from the approved power rule and is his alone; a larger margin, which is his alone and which he has refused; procedures drawn from a parametric family (section 4.4), which changes what a cluster is and needs its own specification.

**Recommendation in one line:** approve at most one batch of 24 procedures toward a target of 40, with the stop rule of section 7.5, and treat retention at 0.03 on procedures as not confirmable.

---

# Part I — Sizing

## 1. The readings, and the test behind each

All tests are one-sided at alpha 0.05 on the mean paired difference over identical items, under the inference registered with ADR-0033 addendum 1 (sections 9 and 13 item 19): the cluster is the unit, clusters are random effects, a part is one stratum, the standard error is CR1 (sample standard deviation of cluster means over √G), the quantile is t on G − 1 degrees of freedom. ADR-0034 draft 12 (not approved) adds five training seeds: SE = √(s_c²/5 + SE_items²), t on the smaller of 4 and G − 1, and every one of the five cells on the side of the reading. Both rules are sized below; they are called the one-cell rule and the five-seed rule.

| | Reading | Test, as ADR-0034 draft 12 has it | Part |
|---|---|---|---|
| (a) | Acquisition: gain of a taught system over the untouched student on the taught procedures | Lower bound of the gain above γ_P = 0.05, and above 0.025 in every cell | Teaching part, held-out items of taught clusters |
| (b) | Retention of an earlier-taught capability after a later one is taught | HOLDS: lower bound of (after − before) above −0.03 and every cell above −0.03. FAILS: upper bound below −0.03 and every cell below 0. Power asked: 0.8 for one test; 0.956 per test where five tests form a conjunction. (ADR-0034 draft 12 proposes 0.05 for a taught capability and 0.03 for untaught evaluations; the brief for this draft asks for 0.03, and both are sized.) | The clusters taught in the earlier step |
| (c) | Hybrid against each alternative (larger dense network; adapters) on gain | AHEAD: lower bound of (hybrid − alternative) above 0, mean lead at least μ = 0.03, every cell above 0. LEVEL: both bounds inside ±0.05 | Teaching part |
| (d) | Generalisation to held-out clusters | (a) and (c) again, on clusters never used in teaching | **Held-out part. This is the one reading that needs it** |

## 2. Clusters needed

Model: a cluster's mean paired difference is Normal(θ, τ² + d/m), with d the share of items on which the two systems differ and m the items per cluster. Scripts and outputs: `sizing_exact.py` (noncentral t by integration; one-cell rule), `sizing_sim.py` (five-seed rule, 20,000 draws per point), `seed_cap.py`, `robustness_sim_v2.py`. Self-checks printed in the outputs: the addendum's table (b) and its 18 (b) figures (0.081, 0.208) reproduce; the audit's eight power figures reproduce within 0.007.

**2.1 Five-seed rule, power 0.8 (in brackets 0.956). Cells are items per cluster 100 / 300 / 1,000.**

| Reading, true value | τ = 0.03 | τ = 0.05 | τ = 0.10 |
|---|---|---|---|
| Acquired, gain 0.03 or 0.05 | not readable: the threshold is 0.05 | | |
| Acquired, gain 0.10 | 17/9/6 (34/16/11) | 24/15/13 (46/30/24) | 56/48/46 (110/95/85) |
| Acquired, gain 0.15 | 5/4/3 (7/5/4) | 6/4/4 (10/7/6) | 13/11/10 (22/19/18) |
| Acquired, gain 0.25 | 3/3/3 (4/3/3) | 3/3/3 (4/3/3) | 4/4/4 (6/5/5) |
| Ahead, lead 0.03 | none (ceiling 0.49) | none | none |
| Ahead, lead 0.05 | 13/8/6 (36/21/14) | 20/15/13 (54/40/34) | 52/46/44 (150/130/120) |
| Ahead, lead 0.10 | 4/3/3 (6/4/4) | 5/4/4 (8/6/5) | 12/11/10 (20/18/17) |
| Ahead, lead 0.15 | 3/3/3 (4/3/3) | 4/3/3 (5/4/4) | 5/5/5 (9/8/8) |
| Ahead, lead 0.25 | 3/2/2 (3/3/3) | 3/3/3 (3/3/3) | 4/3/3 (4/4/4) |
| Level within ±0.05, no difference | 18/10/7 (32/18/12) | 28/20/17 (48/34/29) | 75/65/65 (130/110/110) |
| **Holds at 0.03, no change** | **44/28/23 (none)** | **75/65/58 (none)** | **250/250/225 (none)** |
| Holds at 0.05, no change | 9/6/5 (17/12/9) | 15/13/12 (32/25/23) | 48/44/44 (95/90/90) |
| Fails at 0.03, drop 0.05 | none (ceiling 0.79) | none | none |
| Fails at 0.03, drop 0.10 | 5/4/4 (8/5/5) | 8/6/6 (13/11/10) | 22/21/21 (40/38/38) |
| Fails at 0.03, drop 0.15 or 0.25 | 3 to 4 | 3 to 5 | 4 to 13 |

More items per cluster help little: τ²/G does not shrink with items.

**2.2 Where retention at 0.03 becomes reachable.**

| Rule and power | τ = 0.03 | τ = 0.05 | τ = 0.10 |
|---|---|---|---|
| Five seeds, one test at 0.8 (300 items per cluster) | 28 | 65 | 250 |
| Five seeds, 0.956 per test | none | none | none |
| One cell (no seed term), 0.8 / 0.956 | 10 / 17 | 21 / 37 | 73 / 131 |
| M0's own rule (target 0.99636, sealed pool fixed at 20,000; addendum section 6 (b)) | 30 | 78 | 305 |
| M0's rule read under choice 18 (b) (upper bound of τ̂; 300 drawn and 1,000 sealed per cluster): count at which the part reads reachable in at least 9 draws in 10 | about 60 | about 100 | not computed above 0.05 |

Power of HOLDS at 0.03 with no true change, five seeds, by count (τ = 0.03 / 0.05 / 0.10): 13 clusters 0.64 / 0.41 / 0.17; 20: 0.75 / 0.53 / 0.21; 30: 0.82 / 0.64 / 0.28; 60: 0.86 / 0.79 / 0.47; 200: 0.89 / 0.87 / 0.78.

**The ceiling (`seed_cap.py`, exact).** With unlimited clusters and items the five cells differ only by seed. At margin 0.03 and seed spread 0.015 the chance that all five lie above −0.03 is 0.891, and the bound alone passes with 0.975. At a spread of 0.0212 (0.015 per arm, independent arms) these are 0.664 and 0.826; at 0.03, 0.42 and 0.58. At margin 0.05 the ceiling is 0.998 at 0.015. The every-cell condition is ADR-0034's draft rule, not an approved one; without it the 0.956 target is reachable only in the limit, at a spread of 0.015 exactly.

**2.3 Robustness (`robustness_sim_v2.py`).** Rate at which the bound passes when the truth is exactly at the boundary and one cluster in G, on average, carries the deficit (cluster effects clipped at ±0.20 and re-centred, as the audit did; 300 items per cluster):

| G | 4 | 8 | 13 | 16 | 20 | 30 | 60 |
|---|---|---|---|---|---|---|---|
| Five-seed rule, τ = 0.05 / 0.10 | 0.134 / 0.283 | 0.114 / 0.169 | 0.088 / 0.091 | 0.073 / 0.068 | 0.051 / 0.052 | 0.035 / 0.036 | 0.028 / 0.028 |
| One-cell rule, τ = 0.05 / 0.10 | 0.168 / 0.295 | 0.199 / 0.263 | 0.208 / 0.208 | 0.187 / 0.186 | 0.158 / 0.162 | 0.122 / 0.122 | 0.083 / 0.082 |

So: **20 clusters per part for the five-seed rule** (13 suffices for skewed effects; the audit's 0.059 at 13 was at 115 items per cluster with lineage noise, the drafter's 0.09 is at 300). **The one-cell rule is not near 0.05 at any count up to 150** (0.06 to 0.07 there), so a reading with no training seed (a retrieval arm against the untouched student; a teacher-ahead test) stays exploratory on any hand-written set. Version 1 of this script omitted the clip and is kept with its output as a failed attempt.

**A component common to all clusters** (`sizing_exact.py` section 5; exact, one-cell rule): at a shared share ρ of the cluster variance of 0.02 / 0.05 / 0.10 the false-pass rate is 0.07 / 0.10 / 0.14 at 13 clusters, 0.11 / 0.17 / 0.24 at 40 and 0.17 / 0.25 / 0.32 at 100. It rises with G. No count cures it; only the scope of the claim does.

## 3. Yield

From M0's committed records (`yield_from_m0_records.py`; hashes in its output):

| | Written lineages | Distinct procedures (ids without revision suffix; the script's count) | Clusters in the map | Registered clusters | Unrelated groups holding a registered cluster |
|---|---|---|---|---|---|
| R1 | 122 | 43 | 25 | 5 | 2 |
| R2 | 44 | 44 | 37 | 14 | 7 |
| M1 | 95 | 38 | 23 | 14 | 7 |
| C1 | 84 | 40 | 34 | 17 | 5 |
| All | 345 | 165 | 92 global | 43 global | 13 |

- Registered clusters per procedure written: 0.12 (R1) to 0.43 (C1), 0.26 over all. Unrelated groups per procedure: 0.05 (R1) to 0.18 (M1), 0.08 over all. **These were reached over up to six repair rounds.** Of the 65 registered lineages, only 4 outside R2 carry no revision suffix (R2 reuses ids across rounds, so its first versions cannot be told apart).
- The map: 99 borderline pairs chain 57 of the 92 clusters into one group; 30 groups in all. All 29 registered teaching clusters are in the one group. The drafter counts the 14 registered held-out clusters in 12 groups across evaluations; the statistics audit's note N6 says 14 groups. Not settled here.
- The last single-pass stages, on lineages already hardened by four audit rounds: fresh shortcut run 67 of 82 kept; stage-2 conditions 82 of 82; capacity 65 of 67.
- **The 15 fresh-run drops.** Two (`spatial_grid_walk_r5`, `swap_tracking_r5`) fell to a constant about 1/k below chance that cannot be exploited: avoidable mechanically by discipline rule 6. Four C1 lineages fell only to a composite that counted whole while its carrying component was of an uncounted class, and `R2.list_ops` to a rule counted for a label its header did not define: these five turn on the rule's wording (section 7.2). The other eight fell to real cheap rules of kinds the discipline names (a step absent at a level, a convention that never varies, a named approximation). **That all fifteen fit a discipline rule proves little: the rules were written from these failures.** In M0 it was auditors, not authors, who found them.

**Estimate.** (i) At M0's observed yield, 0.08 to 0.26 registered unrelated clusters per procedure written. (ii) With the discipline from the start, unrelatedness screened before writing, and no repair round: **0.20 to 0.40, unverified.** It rests on R2 (written last, 0.32 clusters per procedure with repairs), on the 82 % pass of the fresh run among hardened lineages as an upper bound, and on the screen turning M0's largest loss (chaining) into a cheap rejection of descriptions. Against it: no repair round, and an unrelatedness standard M0 never had to meet.

## 4. Sizing table, and what is attainable

**4.1 Per reading.** Registered clusters are both parts together where a held-out part is needed. Procedures to write = clusters ÷ yield.

| Reading | Registered clusters | Procedures to write, (i) M0's yield | (ii) discipline, unverified | Agent-hours (assumed) | Machine-hours |
|---|---|---|---|---|---|
| (a) + (c) large effects, teaching part only | 20 | 80 to 250 | 50 to 100 | 200 to 700 | under 4 |
| (a) + (c) + (d) large effects | **40** (20 + 20) | **150 to 500** | **100 to 200** | **330 to 1,300** | under 8 |
| (a) + (c) + (d), gain 0.10 or lead 0.05 at τ = 0.10 | about 96 (48 + 48) | 370 to 1,200 | 240 to 480 | 700 to 3,100 | under 16 |
| (b) Holds at 0.03, one test at 0.8, τ = 0.03 | 56 (28 taught + 28) | 215 to 700 | 140 to 280 | 430 to 1,800 | under 12 |
| (b) the same, τ = 0.05 | 130 | 500 to 1,600 | 325 to 650 | 900 to 4,100 | — |
| (b) the same, τ = 0.10 | 500 | 1,900 to 6,250 | 1,250 to 2,500 | over 3,000 | — |
| (b) Holds at 0.03 at conjunction power | none | — | — | — | — |

**4.2 Where the cost figures come from.** Measured in M0: the fresh run took 58 minutes for 82 lineages on three seeds (13:03:40 to 14:01:22, 2026-11-26); the capacity run 4.8 minutes for 67 lineages; M0's lineages were written and audited between 2026-11-20 and 2026-11-26. M0 recorded no agent time. Extent on its registration day: seven second-solver author contexts (10 to 27 calls each), four stage-2 auditors, a pair auditor, a map auditor (345 lineages, 425 judged rows), two class-table derivations, and auditors of the amendment list, the copies, the pooling script, the partition, the capacity code, the pooled result and the records. **Assumed:** 2.5 agent-hours per written procedure (author 1.0, screen 0.1, second solver 0.5, pair audit 0.2, rule audit 0.5, map 0.2) plus 80 for the pipeline code and its audits. Machine time scales with lineages and is not the constraint.

**4.3 Attainable, attainable for large effects only, not attainable.**

- **Attainable at 40 clusters:** acquisition for gains of 0.15 or more; hybrid ahead for leads of 0.10 or more; the same two on held-out clusters; detection of a retention failure of 0.10 or more. Each for this student and procedures like these.
- **Attainable only for large effects or small τ:** gains of 0.10 and leads of 0.05 (τ up to 0.05 at 20 per part; about 48 per part at τ = 0.10); LEVEL (20 per part at τ = 0.05, 65 at 0.10).
- **Not attainable by hand-written procedures at the 0.03 margin:** retention HOLDS at conjunction power, at any size; retention HOLDS at one-test power unless τ is about 0.03 or less and some 60 unrelated clusters can be registered; a lead of 0.03; any reading with no training seed.

**4.4 A parametric family, if he wants retention on procedures.** Procedures would be drawn at random from a defined family (for example random transition tables of a small machine, or random rewrite systems), hundreds of members, each a cluster. "Independent cluster" would then mean an independent draw from a stated distribution, which is the one case in which the random-effects inference is true by construction; the claim would be about that family and nothing wider. **Under the approved test of sameness (addendum 1 section 1 item 1) such members are one cluster:** one interpreter, written once, solves every member after a change of parameter values. A family set therefore needs a new written test of distinctness (his decision, changing an approved definition for a new evaluation), a proof that members are distinct, and its own answer to whether teaching one member teaches the interpreter. It also meets the same seed ceiling at 0.03. It is named here as an option and is not specified.

---

# Part II — Design, conditional on Part I

## 5. Scope

PS1 is a **new evaluation**: its own name and id prefix (`PS1.<name>`), its own map file, status record, partition, shortcut run, capacity run and record. It is outside M0's registered domain list, is never pooled with R1, R2, M1 or C1, repairs nothing of R1, and changes no file, hash or number of M0. It reads M0's frozen map of record (`1ba6ddd5…809c`) to exclude procedures and never writes to it. Code and records live under new paths (`studies/ps1/`, proposed). It serves P11 only.

Seeds are derived, none invented: `stream(400004, label, …)` with the derivation of addendum 1 section 4 (SHA-256 of the seed and labels joined by `|`, first 8 bytes, big-endian), and the new labels `ps1-partition`, `ps1-shortcut-run` with `1`, `2`, `3`, `ps1-dry-run`, `ps1-solver-fixtures`, `ps1-capacity`. No stream with a label of M0 is computed. No derived integer is computed in this draft.

## 6. The design discipline (binding on authors; checked by an independent auditor before the run)

Rules 1 to 10 are those of the follow-on proposal of 2026-11-27, each tied to a lineage that fell.

1. **Every step at every level**; levels scale sizes, never which steps are needed (`venn_counting_r5`, `R2.list_ops`).
2. **No truncated procedure is exact or near it** at level 0; otherwise the procedure is not written (`order_compare_r5`, `nim_xor_r5`, the four C1 partial traces).
3. **No single convention decides**; the answer depends on three or more independent draws of direction, order or sign (`equivalence_exchange_rates_r6`, `ratio_share_r3`, `func_branch_f4`).
4. **Named approximations are listed first** and go into the battery (`mst_cost_r4`, `prime_factors_r3`, `last_digit_power_r3`, `division_counting_r3`).
5. **Surface counts carry nothing**, by construction and not by rejection (`attribute_rule_r5`, `one_culprit`).
6. **The fitted constant sits at chance:** a fixed label set with uniform answers, or at least eight options at every level (`spatial_grid_walk_r5`, `swap_tracking_r5`).
7. **Every option can be the answer; options are not built from the answer** (`stable_matching_r5`, `kinship_ancestor_r4`).
8. **No redraw on the answer** (`event_timeline_r6`).
9. **Capacity before wording** (rule 12 below gives the number).
10. **The battery is fixed before the procedures; one pass; no repair** (`containers_queue_line_r5`).

Added from the map and capacity stages:

11. **Unrelated by design, screened before writing.** The author submits one paragraph: the algorithm, the data structure it maintains, the dependency of its steps, its inputs and read-out. An `arbor-auditor` context that will write no PS1 procedure judges it against every accepted description and against one-line statements of all 92 clusters of M0's map. It is accepted only if the auditor judges it neither the same procedure nor borderline, where borderline is M0's recorded sense: a shared skeleton or sub-step with a different maintained state, an added step, or a different set of operations on the same structure. Doubt is a rejection. A rejected description is not written, and is not resubmitted reworded. The auditor's list is hashed before any procedure of the batch is written.
12. **Capacity designed in.** Before writing, the author computes the number of distinct items per level under the distinct-item key and shows at least 21,000 (section 7.4), with at least three free structural parameters.
13. **One procedure, one lineage, one cluster.** No revision, variant or second frame of an accepted procedure is written. A dropped procedure is not written again under another name.
14. **Exceptions to the key are declared with the description** (words that are data and not labels, as in `R2.caesar_shift`), never after a split exists.

## 7. The pipeline

By reference to ADR-0033 addendum 1 (approved, `2c944302`), sections 1 to 10 and 4A. Every change is listed; anything not listed is as written there.

**7.1 Stage 0, hashed before any description is accepted and before any map exists.** The generic battery and its class table; the pooling script; the distinct-item key; the pool builder; the capacity runner; the partition code with test vectors; the unrelatedness criterion; this text's numbers. M0 hashed the key, the builder and the runner after its partition (ruling R-61, a recorded departure); here the stage does not close without all of them, each audited by a context that did not write it.

**7.2 The shortcut rule: three defects M0 found in its own rule.** PS1 is a new evaluation, so each is a new decision; none changes M0. Each differs from a decision he took for M0, and is his.

| Defect in M0 | Options | Recommendation |
|---|---|---|
| A composite (cross-validated best-of) counted whole, though carried by a component of an uncounted class (four C1 drops) | (a) as M0; (b) no composite in the battery: every rule is a single rule with its own class; the one cross-validated generic choice allowed is among counted rules only | (b) |
| The two-sided bound dropped lineages for a constant about 1/k below chance that rules nothing out (two R1 drops) | (a) as M0, two-sided on every counted rule, with discipline rule 6 designing around it; (b) the lower side is read on the exploitable form: a rule below the base rate drops a lineage only if answering among the options it did not name exceeds the base rate by more than 0.15; (c) upper side only | (b), with rule 6 kept |
| A rule counted or not by a free-text label (`R2.list_ops`, "(artifact)") | (a) as M0: an undefined label counts; (b) a closed list of classes fixed at stage 0, each rule's class set by its kind and checked by code before the hash; a battery with an unclassed rule is refused | (b) |

One further decision follows from discipline rule 2: **whether truncations count.** For M0 he left partial runs of the procedure uncounted (addendum section 13 item 18, named to him as the option favourable to passing). Options: (a) the same; (b) truncations of the listed kinds (a step, a round, an operand or an input removed) are counted rules. Recommended (b), the stricter. The bound stays 0.15, at every level, pooled over three seeds, read once.

**7.3 Per batch.** (1) Descriptions screened (rule 11). (2) Procedures written, each with generator, first solver, its own battery entries and its capacity count; authors see no model result and no other author's work. (3) An auditor adds rules once; battery additions hashed. (4) Second solvers written from answer-free fixtures from the start (M0 rewrote all of its under ruling R-52), by contexts that read no generator or key; a third context audits each pair. (5) Wording and levels read. (6) The map: an auditor judges every written procedure of the batch against all earlier ones and M0's 92 clusters from code and rendered items; the batch's map file is hashed and no earlier batch's judgement is changed. **Two PS1 procedures judged the same or borderline form one group, and G counts groups**: PS1's registered count is M0's "strictest" count. A procedure linked or borderline to an M0 cluster is NOT REGISTERED. (7) One shortcut run on the batch, three seeds; a procedure over the bound is dropped. (8) Capacity at the per-cluster demand. What passes (1) to (8) is a candidate.

**7.4 Pools and demand (his numbers).** Per cluster: teaching 600, calibration 100, tuning 100, development 300, sealed 1,000; demand 10 × 2,100 = 21,000 distinct items on each of the seven levels (addendum section 10's worst-case reading: one level may carry everything). Quotas are per cluster, so the demand does not rise if a part ends smaller. Held-out clusters need no teaching quota; all clusters are held to the same demand because no part exists yet.

**7.5 Batches and the stop rule (his numbers; `batch_stop.py`).** The proposal's rule (12 per batch, stop under 3) stops a batch with probability 0.25 when the true yield is a healthy 0.30: too noisy. Proposed: **batches of 24; target 40 groups; ceiling 240 procedures written.** Stop, and report to him, if the first batch yields fewer than 4 candidates (probability 0.88 at a yield of 0.08, 0.68 at 0.12, 0.26 at 0.20, 0.04 at 0.30), or if after any batch the candidates so far plus 0.40 × the procedures left under the ceiling is below 40, or if the screen accepts fewer than 24 descriptions out of 96 submitted for a batch. With a ceiling of 240 the target is met with probability 0.92 at a yield of 0.20 and 0.02 at 0.12. A stop is a recorded outcome with the measured single-pass yield; the candidates stand and nothing is registered below his decision.

**7.6 The split, once, after the last batch.** Authors and auditors work before any part exists. With one evaluation and every group a unit, section 4 of the addendum reduces to its step 3: the groups, sorted by identity, are shuffled once with `stream(400004, "ps1-partition")`; the first ⌊N/2⌋ go to the teaching part and the rest are held out. **The held-out part is the larger half when N is odd, and never the smaller**, because no group is large enough to unbalance the walk, which is what cost M0 its held-out parts (13 against 4 in C1; 4 against 1 in R1). No stream is computed twice. Registration, the status record and PS1's record follow sections 4A stages 5 and 6; the record is hashed before any model scores a PS1 item.

## 8. How P11-S1 would use it, and what it could then conclude

P11-S1 would be re-specified against PS1 in a new draft of ADR-0034; nothing here amends it. Teaching material, selector prompts, stored texts and calibration items come only from registered lineages of PS1's teaching part. The ban of addendum section 3 item 3 applies to PS1's held-out groups in the same words, and M0's ban on its own part B stands. Retention between two procedure steps would be read on the clusters taught in the earlier step, so its G is that subset, not the part.

| Reading | At 20 + 20 registered groups | Evidence class the drafter would propose |
|---|---|---|
| Acquisition; hybrid against each alternative | Readable for gains of 0.15 and leads of 0.10 or more | CONFIRMATORY, for this student and procedures like PS1's, **only if** each part has 20 or more groups and PS1's map has no borderline pair inside a part; otherwise EXPLORATORY as in draft 12 |
| The same on held-out groups | The same | The same condition; never "unseen procedures in general" |
| Smaller gains or leads | INCONCLUSIVE most of the time unless τ is 0.05 or less | Labelled underpowered before any score |
| Retention at 0.03 | Interval printed; FAILS readable for drops of 0.10 or more; HOLDS not sized | Not confirmable as a pass; a FAILS is confirmatory under the same condition |
| Any reading with no training seed | — | EXPLORATORY at any count |

The class rule itself belongs to ADR-0034 and is his to approve there.

## 9. Cost and calendar

Measured: the M0 stage times of section 4.2. Assumed: agent-hours per procedure; that screening, writing and auditing a batch of 24 takes two to three working days with parallel contexts; that the pipeline code and its audits take three to four days before batch 1. For 100 to 200 procedures that is about two to four weeks, his decisions between batches included. **Nothing starts before approval**: not the battery, not a description, not a line of pipeline code. The first approved step would be the smallest: stage 0 and one batch of 24, after which the measured yield and the screen's acceptance rate are reported and he decides whether a second batch is written.

## 10. Decisions that remain the human lead's

| # | Decision | Options | Consequence | Recommendation |
|---|---|---|---|---|
| 1 | Build PS1, and to what target | (a) 40 groups; (b) about 60; (c) not at all; (d) commission a parametric-family specification | (a) large-effect acquisition, comparison and held-out readings; (b) adds one-test retention only if τ ≤ 0.03; (c) procedures stay exploratory on M0's sets | (a), one batch first |
| 2 | Retention at 0.03 on procedures | (a) interval and failure test only; (b) one-test power 0.8 in place of conjunction power; (c) a larger margin; (d) facts and public sets only | (b) **departs from the approved power rule**; (c) changes a margin he has refused to change; (d) meets the same seed ceiling at 0.03 | (a) |
| 3 | Name and standing | PS1, a new evaluation outside M0 | — | as proposed |
| 4 | Admission against M0's frozen map | exclude linked or borderline; or admit those linked to a teaching cluster | admitting ties PS1 to M0's one large group | exclude |
| 5 | The unrelatedness criterion and "doubt rejects" | as rule 11; or looser | looser brings chaining back | as rule 11 |
| 6 | G counts groups | groups; or clusters as in M0 | groups is stricter than his answer 1 for M0 | groups |
| 7 | Composite rules | section 7.2 | differs from M0's stage 1S point 6 | (b) |
| 8 | Lower side of the bound | section 7.2 | **(b) and (c) differ from his decision 12 for M0** | (b) |
| 9 | Rule classes | section 7.2 | differs from M0's reading of labels | (b) |
| 10 | Whether truncations count | (a) uncounted as M0; (b) counted | **(b) differs from his decision 18**, in the strict direction; lowers yield | (b) |
| 11 | Bound 0.15, every level, three seeds, read once | unchanged or other | — | unchanged |
| 12 | Distinct-item key | M0's reading (i) with ruling R-62 (b) written in, exceptions declared with the description | — | as proposed |
| 13 | Pools per cluster and the demand of 21,000 | section 7.4 | sets what a procedure must hold | as proposed; his numbers |
| 14 | Batch size, stop numbers, ceiling | 24, under 4, 240; or the proposal's 12 and under 3 | section 7.5 | 24 / 4 / 240; his numbers |
| 15 | No minimum G, but the class condition of section 8 | 20 groups per part and no borderline pair; or other | below it every procedure reading stays exploratory | as proposed, decided in ADR-0034 |
| 16 | Seeds by derivation from 400004 with new labels | section 5 | — | as proposed |
| 17 | Who writes and who audits | `arbor-implementer` authors; separate `arbor-auditor` contexts for the screen, added rules, second solvers, pairs and the map | — | as proposed |
| 18 | Timing | PS1's record before any model scores a PS1 item; authors given no model result of any study | — | yes |
| 19 | Levels | seven as M0; or fewer | fewer lowers the demand and is a new choice | seven |
| 20 | Single pass | no repair, no rewrite under a new name | lowers yield; removes the repairs that made new shortcuts | yes |

Departures from an approved rule: only 2 (b) and 2 (c). Decisions 6 to 10 and 12 differ from decisions he took for M0 and apply to PS1 alone.

## 11. Non-claims and limits

- Nothing was written, generated, implemented, run on a model, downloaded or trained for this draft. Every power and error figure is arithmetic or simulation under a stated model with normal or stated cluster effects; none is a measurement, and none was independently reproduced.
- τ, the seed spread and the yield are unknown. The yield range (ii) and every agent-hour figure are assumptions.
- The unrelatedness of hand-written procedures is a judgement by an auditor; it is not independence, and nothing here establishes independence. A component shared by the whole set is invisible to every check in this text.
- A procedure that passes the shortcut gate is one in which no counted rule exceeded 0.15 in one run; it is not shown free of shortcuts.
- This draft does not claim that 40 unrelated procedures can be written, that any reading will come out favourably, or that PS1 would support capability parity, modularity, generalisation to procedures in general, or any efficiency statement.
- Not settled by the drafter: the count of groups among M0's held-out clusters (12 against the audit's 14); whether ADR-0034's retention margin for a taught procedure is 0.03 or its proposed 0.05; the seed spread of a difference between two arms; whether the robustness simulation's shape is the right worst case; the choice 18 (b) count at τ = 0.10.
- This is the drafter's text. It is not an approval, not an independent review and not Astra validation.

## 12. Record

Scripts and outputs (standard library; run with the locked interpreter of the `claude/m0-impl` worktree, `uv run --project <that worktree> --locked --offline python <script>`, Python 3.12.14; no package was fetched): `sizing_exact.py`, `sizing_sim.py`, `seed_cap.py`, `robustness_sim.py` (version 1, kept as a failed attempt: no clip), `robustness_sim_v2.py`, `yield_from_m0_records.py`, `batch_stop.py`, each with its `.out.txt` and, where written, `.json`, under `docs/reviews/adr-0037-p11-procedure-set-2026-11-30/scripts/`. Model that drafted: Claude Fable 5.2. No task was delegated.

Astra review: NOT_PERFORMED
