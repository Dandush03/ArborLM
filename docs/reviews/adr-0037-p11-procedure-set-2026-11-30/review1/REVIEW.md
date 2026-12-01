# Independent review 1 of ADR-0037 draft 1 (P11 purpose-built procedure set, PS1)

**Verdict: APPROVABLE AFTER REQUIRED CHANGES** (0 blocking, 9 required, 9 notes).

Reviewer: Claude Opus 5.5 (`claude-opus-5-5`), running as an independent `arbor-auditor` context. I did not write ADR-0037 or any of its scripts. This is independent engineering and mathematical evidence. It is **not Astra validation and not human approval**. Nothing here is a result about any model, and nothing is called a success.

`Astra review: NOT_PERFORMED`

Under review: `docs/decisions/ADR-0037-p11-procedure-set.md` at `fa7758f9` (branch `claude/p11-procedure-set`, worktree `p11-procedure-set-20261130`), and its seven scripts under `docs/reviews/adr-0037-p11-procedure-set-2026-11-30/scripts/`. I read those scripts only after my own figures existed, to explain differences.

## Plain-language summary

- **The draft's sizing arithmetic holds up.** I rebuilt the registered bound with my own standard-library code. Before using it, I checked it against eight figures in ADR-0034 §9.5, and all eight reproduce. With it, every cell of the first-page table reproduces to within Monte Carlo error or the draft's search-grid step, once the draft's unstated discordance (d = 0.10 for the retention readings) is used. The one sizeable gap is 250 against my 223 for retention at τ = 0.10. It comes from the draft's coarse search grid, and the draft's figure is the more cautious of the two.
- **The ceiling of 0.89 is real, and the draft states its cause too loosely.** The ceiling comes from the every-cell condition of ADR-0034 draft 12 §9.1/§9.3: HOLDS needs each of the five (order, seed) cells above −0.03, and P(all five above −0.03) = Φ(0.03/0.015)^5 = 0.891. **Adding seeds under that rule makes the ceiling lower, not higher** (0.85 at 7 seeds, 0.79 at 10, 0.63 at 20). The first page says "the limit is the seeds", and a reader could take that to mean that more seeds would fix it.
- **Is a confirmatory retention reading at 0.03 attainable?** Not within the registered rules as drafted, and not within the six-day cap under any design I found. Two levers keep the margin and α but change ADR-0034's draft rule, so both are the human lead's decision. (i) Each of the five cells becomes the mean of b seeds. At a seed spread of 0.015 this needs b = 2, so 10 training runs per arm, and then 38 / 88 / 316 taught clusters at τ = 0.03 / 0.05 / 0.10. At a spread of 0.0212 it needs b = 4, so 20 runs, and then 40 / 90 / 327 taught clusters. (ii) The every-cell condition is dropped and the bound alone is kept. With 10 seeds this needs 29 / 62 / 214 taught clusters. Either way the run needs about 83 to 95 hours or more at ADR-0034's central assumed rates, against an admissible 59.4. That is a bound of about 8.2 to 9.3 days or more. In short: two to four times the training runs and 40 to 90 or more taught clusters, for τ up to 0.05, and nothing fits six days. No rule that is at least as strict as the current one, in the sense that it passes only where the current rule passes, can raise the ceiling: a rule that passes a subset of cases has at most the same power.
- **The first page leaves out the cost of the P11 run on the set it proposes.** At the assumed 300 items per cluster, and with 20 + 20 clusters, ADR-0034's own cost formulas give about 159 hours (a 15-day bound) with five seeds. Only about 50 items per cluster fits six days. The large-effect sizing still holds at 50 to 100 items.
- **Supply is probably the binding limit, and the yield range of 0.20 to 0.40 is optimistic.** PS1 counts groups. In groups, M0's observed yield is 0.08 per distinct procedure written (0.05 to 0.18 per evaluation), and that was reached with repair rounds. Single-pass first versions outside R2 registered at about 3 % (4 of 121). The draft's own futility rule gives a 0.69 chance of reaching 40 at a yield of 0.20, not the 0.92 it prints.
- **"Unrelated" is a label, not independence.** An auditor's judgement of one-paragraph descriptions is a useful screen. It cannot establish that teaching effects are independent, and the draft itself says so in §11. A dependence diagnostic is possible at 40 clusters. Its power depends on quantities nobody has measured yet (0.12 to 0.99 at a pairwise correlation of 0.3 in my synthetic model), and it is blind to a component shared by the whole set.

## Environment and commands

- Machine: macOS 27.2.1 arm64. uv 0.12.15. Python 3.12.14 from the locked environment of the `claude/m0-impl` worktree `/Users/daniellaloush/dandush03/ArborLM/.claude/worktrees/agent-a0c9d741ea96ce52f` (HEAD `b6936398`). Standard library only: no torch, no network, no model, no item generated, no sealed value opened.
- Other trees, read only: `p11-procedure-set-20261130` at `fa7758f9`; `agent-a7a8054724ee5a5fa` at `8a09cab5` (ADR-0034 draft 12 and its audit).
- Every command ran as `cd <m0-impl worktree> && timeout <=590 uv run --locked python $S/<script> [args]`, with `S=/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/p11_procedure_set_review1_20261130/deliver/scripts`. Standard output and standard error went to `<script>.out.txt` / `.err.txt` (all `.err.txt` files are empty). At most four ran at once. Each finished in under 10 minutes and exited 0.

| Script | What it does | Arguments |
|---|---|---|
| `rv_lib.py` | Reviewer library: t CDF and quantile (incomplete beta), normal CDF, a simulator of the registered bound with K seeds (cluster term drawn exactly as N(0, v/G) and v·χ²_{G−1}/(G−1)) | — |
| `r1_sizing.py` | Self-check against ADR-0034 §9.5, then clusters needed for every reading, τ ∈ {0.03, 0.05, 0.10}, m ∈ {100, 300, 1,000}, power 0.8 and 0.956; bisection, 20,000 draws per point | `check r1_check.json`; `<tau> r1_sizing_tau<tau>.json` |
| `r1_tabulate.py` | Tables from those runs | — |
| `r1b_retention_d.py` | Retention rows at the drafter's d = 0.10 | `r1b_retention_d.json` |
| `r2_seed_lever.py` / `r2_tabulate.py` | Ceiling by K seeds (exact and simulated), clusters needed by K, σ, with and without the every-cell condition, joint conjunction under seed correlation, Tier 4 cost by K | `r2_seed_lever.json` |
| `r2b_blocks_and_cost.py` | Seed-averaged cells (b seeds per cell); P11 run cost if its procedure parts were PS1's | `r2b_blocks_and_cost.json` |
| `r3_robustness.py` | False HOLDS at the boundary, one cluster in G carrying the deficit (clipped, re-centred, exact multinomial items), m = 115 and 300; shared component exact (one cell) and simulated (five seeds) | `r3_robustness.json` |
| `r3b_diagnostic_power.py`, `r3c_diagnostic_sensitivity.py` | Power of a dependence diagnostic at G = 40 on synthetic reference-model scores | `.json` |
| `r4_yield.py` | Recount from M0's records (input hashes in its output) | — |
| `r5_batch.py` | First-batch stop probabilities, exact; the whole sequential rule, simulated | `r5_batch.json` |

**Self-check (`r1_check.out.txt`), against ADR-0034 draft 12 §9.5 (figures from the earlier review and audit).** False AHEAD 0.0115 (0.0118); AHEAD at a lead of 0.04 → 0.758 (0.758); at 0.05 → 0.925 (0.925); LEVEL 0.888 (0.888), 0.763 at σ 0.0212 (0.763); HOLDS at item unit, d 0.10 / 0.03 → 0.738 / 0.863 (0.737 / 0.860); private G = 13, τ 0 / 0.05 → 0.630 / 0.332 (0.63 / 0.34). All eight reproduce.

**Discrepancies, my own included.**
- (a) My first sizing run took d = 0.15 for retention, which is ADR-0034's private-part value. The draft's script uses d = 0.10, and the draft's text does not state it. I kept both runs; `r1b` is at d = 0.10.
- (b) Attempt 1 of the yield script's uncounted-row check used the `over_bound` flag. That flag is set only for counted rows, so the attempt found 0 rows, which is wrong. Attempt 2 recomputes |excess| + u > 0.15 from the figures. Both outputs are kept in `r4_yield.out.txt`.
- (c) `r2_tabulate` first ran inline. It was then saved as a script and re-run, with identical output.
- (d) The seed-lever clusters table (`r2_*`) is at d = 0.15. The seed-block table (`r2b`) is at d = 0.10.

## 1. Part I reproduced: the first-page table

300 items per cluster, five seeds, σ = 0.015, power 0.8. Discordance d: gain 0.30, lead 0.20, retention 0.10 (the draft's own value; at 0.15 in brackets).

| Reading | Draft, τ 0.03 / 0.05 / 0.10 | Mine | Reproduced? |
|---|---|---|---|
| (a) gain ≥ 0.15 | 4 / 4 / 11 | 4 / 5 / 11 | Yes. 5 against 4 at τ 0.05 is at the edge of Monte Carlo error |
| (a) 20 for robustness | 20 | five-seed false HOLDS with one cluster carrying the effect: 0.052 / 0.051 at G = 20 | Yes |
| (a) gain 0.10 | 9 / 15 / 48 | 9 / 16 / 47 | Yes |
| (c) lead ≥ 0.10 | 3 / 4 / 11 | 3 / 4 / 10 | Yes |
| (c) lead 0.05 | 8 / 15 / 46 | 8 / 14 / 47 | Yes |
| (c) lead 0.03 | none; power ≤ 0.49 | none; 0.485 to 0.495 at every G and m | Yes |
| (d) held-out | as (a), (c) | as (a), (c) by construction | Yes, under the stated assumption that held-out effects are as large as taught ones |
| (b) HOLDS 0.03, one test 0.8 | 28 / 65 / 250 | 28 / 62 / 223 (31 / 67 / 233 at d 0.15) | Yes at τ 0.03. At 0.05 and 0.10 the draft's figures sit one step up its search grid (power 0.795 at 60 and 0.78 at 200 in both runs), so 250 overstates the need by about 12 % |
| (b) HOLDS 0.03 at 0.956 | none; ceiling 0.89 | none; ceiling 0.883 to 0.891 at every τ and m | Yes |
| (b) FAILS, drop 0.10 | 4 / 6 / 21 | 4 / 6 / 21 (4 / 7 / 21 at d 0.15) | Yes |
| (b) FAILS, drop 0.05 (§2.1) | none; ceiling 0.79 | none; 0.76 to 0.78 | Yes |
| §2.1 full table (m 100 / 1,000, power 0.956) | — | `r1_tabulate.out.txt` | Within ±2 everywhere, except AHEAD 0.05 at power 0.956, τ 0.10: 150 / 130 / 120 against my 138 / 123 / 119. That is the flat top of the power curve; no consequence |
| §2.2 one-cell HOLDS 0.03, 0.8 / 0.956 | 10/17, 21/37, 73/131 | 10/17, 21/37, 72/129 | Yes |
| §2.2 power by G | 13: 0.64/0.41/0.17; 20: 0.75/0.53/0.21; 30: 0.82/0.64/0.28; 60: 0.86/0.79/0.47; 200: 0.89/0.87/0.78 | 0.647/0.411/0.165; 0.747/0.526/0.210; 0.812/0.647/0.283; 0.860/0.795/0.468; 0.880/0.869/0.779 | Yes |
| Plain 2, 0.021 spread | 0.65 | every-cell 0.664 exact; joint 0.657 | Yes |

**Not reproduced: none.** Two items are only partly right.
- §2.2's statement that without the every-cell condition "the 0.956 target is reachable only in the limit" is wrong. With the bound alone and five seeds at σ 0.015, 0.956 is reached at 145 / 299 / 1,075 clusters (d 0.15). That is finite, though large. See finding R2.
- The first page and §3 do not state d. See N1.

## 2. The seed ceiling, and the levers the draft does not name

**The cause, from the rule as ADR-0034 draft 12 writes it.** §9.1 "Every-cell conditions" and §9.3: "HOLDS if the lower bound … is above −ρ or −δ_e **and D_r is above that same negative margin in every cell**." A cell is one (order, seed), and there are five seeds per order (§7). As clusters and items grow without limit, the cluster term goes to zero, so D_r = Δ + s_r with s_r ~ N(0, σ²). At Δ = 0:

P(every cell > −δ) = Φ(δ/σ)^K = Φ(2)^5 = **0.8913** (exact; simulated 0.890).

The bound alone (noncentral t, 4 df) passes with 0.975. Joint: 0.889. The power target of 0.956 per test is ADR-0034 §9.5's per-test translation of a conjunction power of 0.8 over five tests (0.8^{1/5}). It assumes the five tests are independent (see R3).

**Seed table, HOLDS at 0.03 with no true change** (`r2_seed_lever.out.txt`, `r2_tabulate.out.txt`; d 0.15, 300 items per cluster). Clusters needed for power 0.8, with power 0.956 in brackets, at τ 0.03 / 0.05 / 0.10.

| Seeds K (training runs per arm, ×5-seed design) | Every-cell ceiling at σ 0.015 (exact) | Rule as drafted (every seed), σ 0.015 | The same, σ 0.0212 | Bound alone (every-cell dropped), σ 0.015 | Bound alone, σ 0.0212 | Tier 4 projection, U 1,000 / 500, ADR-0034 rates (h; admissible ≤ 59.4) |
|---|---|---|---|---|---|---|
| 5 (×1) | 0.891 (0.664 at 0.0212) | 32 / 67 / 228 (none, 0.89) | none (0.65) | 26 / 54 / 190 (145 / 299 / 1,075) | 188 / 385 / 1,315 (none, 0.82) | 52.1 / 47.4 ✓ |
| 7 (×1.4) | 0.851 (0.564) | 32 / 72 / 258 (none, 0.85) | none (0.56) | 17 / 36 / 126 (42 / 88 / 312) | 28 / 59 / 205 (none, 0.95) | 69.2 / 62.7 ✗ |
| 10 (×2) | 0.794 (0.441) | none (0.79) | none (0.44) | 15 / 30 / 103 (29 / 62 / 214) | 18 / 39 / 132 (57 / 119 / 426) | 95.0 / 85.7 ✗ |
| 15 (×3) | 0.708 (0.293) | none (0.71) | none (0.29) | 13 / 25 / 90 (24 / 51 / 175) | 15 / 30 / 104 (33 / 69 / 238) | 137.9 / 124.0 ✗ |
| 20 (×4) | 0.631 (0.195) | none (0.63) | none (0.19) | 12 / 25 / 84 (22 / 47 / 161) | 14 / 27 / 93 (27 / 57 / 195) | 180.9 / 162.3 ✗ |

Only K = 6 at U = 500 (55.0 h) fits the six-day cap at central assumed rates (`r2_seed_lever.out.txt`). These projections use ADR-0034's 1,500-item procedure part. With PS1's parts they are higher (R4).

**Seed-averaged cells** (`r2b_blocks_and_cost.out.txt`; d 0.10). Each of the five cells is the mean of b seeds, so the cell spread is σ/√b. The text still reads "every one of the five cells". Taught clusters needed for 0.8, with 0.956 in brackets, at τ 0.03 / 0.05 / 0.10:

| σ per seed | b = 1 (5 runs) | b = 2 (10) | b = 3 (15) | b = 4 (20) |
|---|---|---|---|---|
| 0.015 | 29 / 62 / 223 (none; cap 0.891) | 16 / 37 / 132 (**38 / 88 / 316**; cap 0.988) | 15 / 33 / 120 (29 / 64 / 231) | 15 / 32 / 114 (26 / 59 / 211) |
| 0.0212 | none (cap 0.664) | 28 / 61 / 223 (none; cap 0.892) | 18 / 41 / 149 (140 / 303 / 1,132; cap 0.965) | 17 / 36 / 131 (**40 / 90 / 327**; cap 0.988) |

**Is there a combination over seeds that is fixed in advance, no less strict, and lifts the ceiling?** Only if "no less strict" means "the same α". Any rule that passes only where the drafted rule passes has, at every truth, a power no higher than the drafted rule's. **So every alternative that raises power is, in the pass-region sense, a relaxation of ADR-0034's drafted every-cell condition.** Some alternatives keep the nominal error rate. The bound alone: false HOLDS at the boundary, normal effects, τ 0.05, is 0.022 at G 20 and 40, against 0.021 / 0.020 with the every-cell condition (`size_at_boundary`). Seed-averaged cells and "at least K − 1 of K cells" also keep it. Each one weakens the protection the every-cell condition gives against a single bad training run. That makes each a decision for the human lead. They change a draft rule, not an approved threshold. I do not recommend any of them.

**A third lever, inside the approved rule's own wording.** ADR-0032 §5's power rule (approved under E2) asks that "the probability that every test in the conjunction passes is at least 0.8", computed "by simulation … not by assuming independence". ADR-0034's 0.956 per test assumes independence. The five retention tests of one arm and order share the same five seeds. If the seed effects are correlated across parts with correlation ρ_s, the joint probability at the limit (σ 0.015) is 0.558 at ρ_s 0, 0.643 at 0.5, 0.783 at 0.9 and 0.890 at 1 (`conjunction_shared_seed`). ρ_s cannot be estimated before the run (one calibration seed). So this lever is real on paper but cannot be checked before the freeze.

**A smaller seed spread by design.** What sets σ for a part:
- the training noise of the arm (initialisation of new parameters, batch order, learning rate, number of updates);
- the step-2 perturbation, for RET-SEQ (same cell, two times);
- the interaction of seed and item, which shrinks with items (about √(d_seed/N), under 0.004 at N ≥ 6,000 for d_seed 0.1).

Common batch order across arms tightens differences between arms (ADR-0034 §7). The every-cell condition reaches 0.956 jointly at σ ≤ 0.0127 with 5 seeds (0.0120 with 7, 0.0115 with 10; `sigma_for_joint_0.956`). **σ cannot be estimated before the run under ADR-0034's plan** (§9.2: calibration uses one seed). Estimating it needs extra calibration seeds, at their training cost. The one-sided 90 % upper bound of σ is σ̂ × 3.08 from 3 seeds, × 1.94 from 5 and × 1.47 from 10 (χ² quantiles). A declaration made on that upper bound would need σ̂ ≤ 0.0065 from 5 calibration seeds. A frozen-backbone hybrid might have a very small RET-SEQ spread. The declaration is made per part at the least favourable arm (§9.5), so the dense and adapter arms decide it.

**Plain answer.** Under ADR-0034's registered rules as drafted (5 seeds, every seed-cell above −0.03, 0.956 per test), no design gives a confirmatory HOLDS at 0.03 unless the seed spread is at most about 0.0127, which cannot be verified before the run. With the drafted every-seed rule kept, more seeds make it worse. Changing the rule's unit or dropping the every-cell condition makes it attainable at 0.03: 38 to 90 taught clusters for τ ≤ 0.05 (about 210 to 330 at τ 0.10), 10 to 20 training runs per arm, and a run bound of at least about 8 to 9 days on ADR-0034's 1,500-item parts. That is more than six days, and more again with PS1's parts. **No design reaches it within the six-day cap.**

## 3. Robustness

Five-seed rule, false HOLDS at the boundary, with one cluster in G carrying the deficit (two-point shape, clipped at ±0.20, re-centred; exact multinomial items; 20,000 draws). One-cell rule in brackets.

| G | τ 0.05, 300 items | τ 0.10, 300 items | τ 0.05, 115 items | τ 0.10, 115 items |
|---|---|---|---|---|
| 13 | 0.089 (0.204) | 0.093 (0.212) | 0.055 (0.113) | 0.055 (0.108) |
| 20 | 0.052 (0.157) | 0.051 (0.158) | 0.038 (0.086) | 0.037 (0.092) |
| 40 | 0.032 (0.104) | 0.029 (0.102) | 0.026 (0.067) | 0.025 (0.067) |

These reproduce the draft's §2.3 to within 0.005: 0.088 / 0.091 at 13, 0.051 / 0.052 at 20, 0.134 / 0.283 at 4, 0.114 / 0.169 at 8.

**Why the audit had 0.059 at 13.** The audit's generic G = 13 used about 115 items per cluster (1,500 / 13). At 115 items I get 0.055 / 0.055, against the audit's 0.059 / 0.057. The difference from the draft's 0.09 is the item count. Item noise blurs the one-cluster spike towards symmetry, so with more items per cluster the CR1 t bound becomes more anti-conservative. The draft's wording "at 115 items per cluster **with lineage noise**" is half right. The audit says lineage noise was used on the registered parts only (STATISTICAL_JUSTIFICATION.md line 477), not at generic G = 13 (N6).

**Shared component** (`r3_robustness.out.txt`). One-cell rule, exact, with share ρ of the cluster-mean variance:
- G 13: 0.070 / 0.097 / 0.138
- G 40: 0.109 / **0.172** / 0.237
- G 100: 0.172 / 0.254 / 0.317

for ρ 0.02 / 0.05 / 0.10. These reproduce the draft's figures. **On the five-seed rule, which is the one any confirmatory reading uses, the figures are lower: at G 40 and ρ 0.05, 0.081 (τ 0.05) and 0.104 (τ 0.10).** The first page quotes the one-cell figure only (N5). The mechanism is exact: (D̄ − θ)/SE = √(1 + Gρ/(1 − ρ)) · t_{G−1}. This is an error only with respect to a population of sets. Conditional on this set, CR1 is valid for clusters exchangeable with these. The draft's remedy, which is to limit every claim to "procedures like these", is therefore the right one.

**Is the unrelatedness criterion enough to justify independence? No.**
- Rule 11 screens out procedural overlap that an auditor can see, the source the map found in M0.
- Independence of cluster effects is a property of the student's response to teaching. Transfer and interference run through shared sub-skills that no procedural description shows: number handling, parsing, list manipulation, answer format, prompt template.
- So for a purpose-built set, independence stays an untested working assumption. A component shared by the whole set cannot be identified from one set at all.

What the specification should require, so that "unrelated" is more than a label (R7):
1. Two independent screen auditors, with their agreement recorded (a chance-corrected agreement figure, fixed as a threshold before the screen).
2. Before any model scores a PS1 item, a hashed **similarity list** of the closest pairs, written by a context that did not screen. The PS1 map is required to contain no borderline pair, so ADR-0034's link statistic T_link would have nothing to test.
3. ADR-0034 §9.7 (b)'s diagnostic, run on that list.
4. A leave-one-cluster-out (jackknife) influence print beside every procedure reading.
5. The scope sentence, kept as the draft has it.

**The diagnostic's power at G 40** (`r3b`, `r3c`; synthetic; 4 reference models; 8 latent blocks of 5; 300 items; 199 relabellings; 300 data sets per cell).

| Model-by-cluster interaction spread | Size (ρ 0) | Power at a within-block correlation of 0.3, with an exact similarity list / a half-correct one |
|---|---|---|
| 0.06 | 0.04 / 0.08 | 0.87 / 0.49 (8 models: 0.99 / 0.76) |
| 0.03 | 0.03 / 0.05 | 0.64 / 0.29 |
| 0.015 | 0.05 / 0.08 | 0.24 / 0.12 |

So the power ranges from about 0.1 to about 0.99 depending on two unknowns: the size of the interaction, and how good the similarity list is. The interaction spread can be estimated cheaply from M0's development scores of set B once they exist, before PS1 is written. The diagnostic tests dependence among reference models' accuracies, not among teaching effects. It cannot see a shared component. A result below the threshold is not evidence of independence. The size of 0.08 in two cells is within 2.3 Monte Carlo SE of 0.05 at 300 data sets.

## 4. Yield and supply (`r4_yield.out.txt`; input SHA-256 printed there)

The draft's table reproduces exactly:

| | Written | Distinct ids | Map clusters | Registered clusters | Groups |
|---|---|---|---|---|---|
| R1 | 122 | 43 | 25 | 5 | 2 |
| R2 | 44 | 44 | 37 | 14 | 7 |
| M1 | 95 | 38 | 23 | 14 | 7 |
| C1 | 84 | 40 | 34 | 17 | 5 |
| All | 345 | 165 | 92 | 43 | 13 |

The 165 count strips `_rN`/`_fN` and `_traced`; with `_rN`/`_fN` only it is 170. The 43 registered clusters split 29 A / 14 B. The 29 A clusters are all in the one 57-cluster group. **The 14 B clusters lie in 12 groups.** Two direct borderline edges join them: `C1.merge_two_sorted`–`M1.median_list` and `M1.fraction_remainder`–`R1.equivalence_exchange_rates`. This settles the draft's open point in favour of 12. The audit's note N6 ("14 groups, no borderline links among them") is wrong against the map of record.

**"165 procedures formed only 30 unrelated groups before any gate".** Right as a count: the map has 30 groups covering all 345 lineages and 92 clusters. It needs two qualifications. The map's auditor judged the 165 names to be 92 distinct procedures. Of the 30 groups, one holds 57 clusters, three hold 5, 2 and 2, and **26 are single clusters**.

**Yield in the unit PS1 counts (groups).** M0's observed yield is 13 / 165 = **0.079** groups per distinct procedure, with repairs. Per evaluation it is 0.05 to 0.18, but the per-evaluation figures count the shared teaching group once per evaluation, so they overstate. The draft's range (i), "0.08 to 0.26", mixes units: 0.26 is registered *clusters* per procedure. Since PS1's G counts groups (decision 6), the observed figure to plan from is about 0.08. Range (ii), 0.20 to 0.40, rests on R2's 0.32, which is clusters; R2 in groups is 7 / 44 = 0.16. **No M0 evaluation reached 0.20 groups per procedure, even with repairs.** The closest single-pass proxy is first versions that registered without revision outside R2: 4 of 121 names (3.3 %). That proxy is confounded by later rule changes, but it points the same way. **0.20 to 0.40 is optimistic.** A planning range of about 0.05 to 0.20, measured by batch 1, is easier to defend.

**The drops the discipline would have prevented** (my mapping of the 15 fresh-run drops, from `dropped.json` and RECOMPUTE.md §2a and §3(ii)):

| Discipline rule | Drops | Count |
|---|---|---|
| Rule 6 | `spatial_grid_walk_r5`, `swap_tracking_r5` | 2 |
| Rule 1 | `venn_counting_r5`; `R2.list_ops` (36 % of its level-0 items have no move or reverse) | 2 |
| Rule 2 | the four C1 `EFF_F` drops, each 100 % carried by an `M.*` partial-trace entry | 4 |
| Rule 3 | `equivalence_exchange_rates_r6`, `ratio_share_r3`, `func_branch_f4` | 3 |
| Rule 4 | `division_counting_r3`, `prime_factors_r3`, `last_digit_power_r3`, `grid_perimeter_r3` | 4 |

That is 15 of 15, as the draft says, and as the draft also says, it proves little. **Only the two rule-6 drops are preventable mechanically.** The other 13 depend on the author foreseeing the shortcut, and in M0 auditors found them over rounds.

**Under PS1's recommended rules, five of those drops do not "turn on the rule's wording" in a way that rescues them (N7).** Under decision 10 (b), where truncations count:
- the four C1 drops would still drop, on single counted truncation rules: `M.ignore_dead_initial` 0.28, `M.no_find` 0.31, `M.rounds_x_final` about 0.22, `M.copy_on_alias` 0.153;
- `R2.list_ops`' carrying rule is itself a removed step.

Of the 67 survivors, **23 have an uncounted rule row over 0.15**. Most are controls or full-solve misreadings, but at least `R2.crt_smallest` has a "(partial)" truncation at 0.36, and the R1 `partial_walk_3` row is below base. So the fresh run's 82 % pass is an upper bound under M0's rules, and PS1's stricter rules lower it.

**My judgement on supply.** PS1 needs 40 procedures that are pairwise unrelated *and* each unrelated to all 92 M0 clusters, which span 30 groups. That is about 70 mutually unrelated procedures in the space of rule-generated reasoning, maths and code-tracing tasks. Without an unrelatedness constraint, M0's authors produced 30. M0's "borderline" standard is broad: a shared skeleton or sub-step with a different maintained state. Most such tasks share sub-steps (scans, accumulators, modular arithmetic, queues and stacks). **I expect supply, not gates, to be the binding limit, and I think it more likely than not that 40 cannot be reached within 240 written.** This is a judgement, not a measurement.

**A cheap test before any stage-0 code** (O2):
1. Authors write 60 to 96 one-paragraph descriptions only. No generator, no battery.
2. Two independent auditors screen them against each other and against the 92 one-line M0 statements, under rule 11 with "doubt rejects".
3. Report the acceptance count, the agreement between auditors, and how many accepted descriptions a third context judges borderline to another accepted one.

The cost is a few dozen agent-hours and no machine time. If fewer than about 40 survive two auditors, PS1 at 40 groups is not supplied, whatever the gates do.

## 5. Part II, the design

- **Fixed before the map?** Mostly yes. Stage 0 covers what M0 fixed late (key, builder and runner after the partition, R-61; the class table; second-solver fixtures, R-52). Still open or fixed late:
  - the items per cluster of P11's reading (assumed 300; R4);
  - the reading of single rules per shape (R6);
  - the similarity list for a diagnostic (R7);
  - the stop rule's counting unit (R5);
  - the rule "held-out is the larger half when N is odd", a design choice that §10 does not list (R9);
  - the seed block. PS1 derives streams from M0's seed 400004, inside M0's block 400001–409999. Allocation is the registry checker's (N8).
- **No composite (7.2 a).** It fixes the C1 defect. It opens one path: a shape-wise mixture of single rules, each under 0.15 level-wide, that together exceed it. M0's `s5` read single rules per shape (`rate_in_shape`). Unless PS1 requires every single counted rule to be read per shape as well as level-wide, with the one cross-validated choice among counted rules kept, the change opens a way to pass (R6).
- **Lower side read only where exploitable (7.2 b).** For a closed answer with k options, the exploitable excess of the inverted rule is at most 1/(k(k − 1)), so for k ≥ 4 it can never exceed 0.15. For k = 2 it equals the two-sided rule. **(b) is therefore option (c), "upper side only", for every k ≥ 4, and nearly so at k = 3.** Under rule 6 (at least 8 options) the lower side never drops anything. The draft presents (b) and (c) as different options (R6). What the lower side used to signal (option construction leaking the answer) then rests on rule 7, which code can check: answer frequency by option and position. I suggest that check, with below-chance rules flagged for the auditor and not used to drop.
- **Closed list of rule classes checked by code (7.2 c).** It fixes the free-text label defect. It does not stop a rule being *placed* in an uncounted class: code checks that the label is on the list, not that the kind is correct. The uncounted classes should be narrow and defined in words: the stated procedure itself (controls), and the same procedure with only the output convention changed. An auditor should confirm each uncounted assignment before the hash. 8 of the 23 survivors with an uncounted row over the bound carry `(P)` "full solve under a misreading" entries (all in R2; a first count of 10 in this text was my miscount, corrected), which is exactly where this matters (N9).
- **Batch numbers** (`r5_batch.out.txt`).
  - First-batch stop at 24 / under 4: 0.97, 0.88, 0.68, 0.26, 0.12 and 0.04 at yields 0.05, 0.08, 0.12, 0.20, 0.25 and 0.30. These reproduce the draft.
  - **The whole rule reaches the target of 40 with probability 0.69 at a yield of 0.20, not 0.92.** The draft's 0.92 is P(Bin(240, 0.2) ≥ 40) (its `batch_stop.py`), which ignores its own first-batch stop. At 0.12 the probability is 0.013 (draft 0.02); at 0.30, 0.955.
  - A healthy process at 0.20 is stopped after batch 1 in 27 % of cases.
  - An unhealthy one continues past batch 1 in 32 % of cases at 0.12 and 12 % at 0.08. Because the futility rule uses 0.40, the top of the unverified range, such a process then writes on average about 100 procedures before stopping (E = 87 overall at 0.12).
  - Replacing 0.40 by the 90 % upper confidence bound of the measured yield cuts the expected writing at 0.12 from 87 to 57, and leaves P(target) at 0.20 nearly unchanged (0.65). This illustrates the point; it does not propose numbers (R5).
  - The rule counts *candidates*, while the target and G are *groups* (R5).
- **M0's records.** PS1 changes nothing of M0 and pools nothing with it. It reads the map. Two contacts need words:
  - the map auditor judges PS1 procedures against M0 clusters "from code and rendered items", so the text should say the renderings use M0 generator code with stream labels unused by M0, read no sealed pool and compute no M0 stream (N8);
  - the screen gives auditors one-line statements of M0's part-B procedures, which is acceptable for auditors, and authors should not receive them.

## 6. The first page

It contains no success claim. Several statements are, however, more favourable or less precise than the numbers allow:
- **"Attainable"**, in bold, for (a), (c) and (d). This rests on:
  - independence, which is untested and partly untestable;
  - 300 items per cluster, which the P11 run cannot score within six days (R4);
  - a yield and a supply that are unverified, where the draft's 0.92 is 0.69 under its own rule (R5) and where supply is in my judgement more likely short than not.
  
  "Attainable on paper, if …" with the three conditions would match the numbers (R1).
- **"The limit is the seeds, not the item set".** Under the drafted rule, more seeds lower the ceiling. The limit is the every-seed condition at the planned spread. The levers that lift it are rule changes for the human lead, at 2 to 4 times the training runs and more than six days (R2).
- **"The power the approved rule asks of a five-test conjunction (0.956 per test)".** The approved rule asks 0.8 for the conjunction, by simulation, without assuming independence. 0.956 is ADR-0034 draft 12's translation (R3).
- **Retention is sized at 0.03 only.** §1 says ADR-0034 proposes ρ = 0.05 for a taught capability, and §2.1 has the row: HOLDS at 0.05 at power 0.956 needs 12 / 25 / 90 taught clusters (mine 12 / 24 / 89). Which margin applies to retention of a PS1 procedure is not settled by the human lead's words, which fix M0's δ_e at 0.03. Decision 2 (c) calls a larger margin "one he has refused". The first page should show both and list the choice as his: **PENDING LEAD REVIEW** (R8).
- **Shared component, 0.17.** This is the one-cell figure. On the five-seed rule it is 0.08 to 0.10 (N5).
- **Yield (i), "0.08 to 0.26".** The range mixes clusters and groups (R5 / N7).

## 7. Decisions list (§10)

Missing options or decisions:
- (a) **The seed lever**: seeds per arm, seed-averaged cells, or dropping the every-cell condition, each with its cost and its effect on the error rate. It belongs to ADR-0034, but whether PS1 can ever carry a retention reading depends on it.
- (b) **Which retention margin applies to PS1**: 0.03 or ADR-0034's proposed ρ = 0.05.
- (c) **Items per cluster for P11's scoring, and the P11 run cost on PS1.**
- (d) **A description-only supply test before stage 0** (O2).
- (e) A second screen auditor and an agreement threshold.
- (f) The similarity list and dependence diagnostic for PS1.
- (g) The odd-N partition rule.
- (h) The stop rule's counting unit, and its futility yield.
- (i) The seed block request.

The option of **not building PS1 and reading procedures as exploratory only** is present as 1 (c), with a one-line consequence. It should say what it gives the human lead's stated priority: no confirmatory procedure reading of any kind, at no building cost.

Decisions the draft takes that are his: the odd-N rule (unlisted). The assumption of 300 items, the yield range and the agent-hours are proposals and are labelled as such. Decision 2 (c) frames ρ = 0.05 as a refused margin, which prejudges (b).

## Findings

**BLOCKING:** none.

**REQUIRED**

- **R1 (first page).** Qualify every "Attainable" with its three conditions: independence untested; supply and yield unverified (P(target) 0.69 at 0.20 under the draft's rule); P11 scoring at the stated items per cluster within the cap. *Fix:* "attainable on paper if …" in the verdict column.
- **R2 (§2.2 and first page).** Name the every-seed condition (ADR-0034 §9.1/§9.3) as the cause. State that more seeds lower the ceiling under it. Correct "reachable only in the limit": without the condition, 0.956 is reached at about 145 / 299 / 1,075 clusters. Add the seed table above. *Fix:* replace "the limit is the seeds" with "the limit is the every-seed condition at the planned spread; levers: [table]".
- **R3 (first page, §1).** "The approved rule asks 0.956 per test" is not what ADR-0032 §5 says. *Fix:* "ADR-0034 draft 12 translates the approved conjunction power of 0.8 into 0.956 per test, assuming independence. The approved rule asks for a simulation without that assumption, which needs the seed correlation between parts, which is unknown before the run."
- **R4 (§4, §8, §9).** Cost the P11 run on PS1. By ADR-0034 §13.1's formulas at central assumed rates, 20 + 20 clusters with five seeds: 300 items per cluster → 159 h (15-day bound); 100 → 72.5 h (7.2 days); 50 → 50.8 h (fits). *Fix:* size at 50 to 100 items per cluster (the large-effect counts barely change: gain 0.15 needs 5 / 6 / 13 at 100 items) and print the run projection beside the sizing.
- **R5 (§3, §4.1, §7.5).**
  - Use groups as the yield unit: the observed figure is 0.079, and no M0 evaluation reached 0.20 in groups.
  - Correct 0.92 to 0.69 at a yield of 0.20, for the rule as written.
  - Make the stop rule count groups, not candidates.
  - Either justify 0.40 in the futility rule or replace it by a measured upper bound.
  
  *Fix:* rewrite §3's estimate and §7.5's figures from `r5_batch`.
- **R6 (§7.2).**
  - (a) Require every counted single rule to be read per shape as well as level-wide, and keep the cross-validated choice among counted rules. Otherwise a shape-wise mixture passes.
  - (b) State that option (b) equals option (c) for k ≥ 4, and nearly so at k = 3. Add a code check of rule 7.
  
  *Fix:* two sentences in 7.2 and a row in §10.
- **R7 (independence).** Require two independent screen auditors with recorded agreement; a hashed similarity list before any scoring; the §9.7 (b) diagnostic run on that list, with its power stated from the interaction spread estimated on M0's set-B development scores; and a jackknife print. Keep "unrelated ≠ independent" on the first page. *Fix:* a new discipline rule 15 and an item in §10.
- **R8 (retention margin).** Show retention at ρ = 0.05 beside 0.03 on the first page (HOLDS at 0.956: 12 / 25 / 90 taught clusters). List "which margin applies to RET-SEQ on PS1" as the human lead's decision, separate from 2 (c). **PENDING LEAD REVIEW.** *Fix:* one row and one decision.
- **R9 (§10 completeness).** Add the missing items (a) and (c) to (i) of section 7 above. Add a consequence for 1 (c) in terms of the human lead's priority. *Fix:* rows in §10.

**NOTES**

- **N1.** State d (0.30 / 0.20 / 0.10) on the first page. At d = 0.15, retention needs 31 / 67 / 233.
- **N2.** The 250 at τ 0.10 is a grid artefact (my figure is 223). The draft's figure is cautious, so no change to the conclusion.
- **N3.** §2.3: the audit's generic G = 13 had no lineage noise. The difference is items per cluster: at 115 items I get 0.055, against the audit's 0.059.
- **N4.** The count of held-out groups is settled: 14 registered B clusters in 12 groups, with two direct edges. The audit's N6 is wrong on this.
- **N5.** The shared-component figure of 0.17 is the one-cell rule's. The five-seed rule gives 0.08 to 0.10 at G 40, ρ 0.05.
- **N6.** (d) assumes held-out effects as large as taught ones. Transfer to unrelated procedures is likely smaller, so held-out readings may need more clusters than (a).
- **N7.** Under PS1's own decision 10 (b), the four C1 composite drops and `R2.list_ops` would still drop. 23 of the 67 fresh-run survivors have uncounted rows over 0.15, so the 82 % pass is an upper bound under M0's rules.
- **N8.** Seeds: request a PS1 block from the registry checker rather than deriving from M0's 400004. Say that renderings of M0 items for the map use no M0 stream label and no sealed pool.
- **N9.** Rule-class assignment needs auditor confirmation for every uncounted assignment. `(P)` misreadings that solve the item are where an uncounted label can hide a shortcut.

## Files

All under `/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/p11_procedure_set_review1_20261130/deliver/`: this `REVIEW.md`; `scripts/` with every script listed above and each one's `.out.txt`, `.err.txt` and, where written, `.json`; and `SHA256SUMS.txt`. Nothing was written anywhere else. No file outside this directory was edited, committed or pushed.

Reviewer model: Claude Opus 5.5 (`claude-opus-5-5`). No task was delegated.

Astra review: NOT_PERFORMED
