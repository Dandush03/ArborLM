# Independent review of ADR-0034 draft 10 (P11-S1)

- **Verdict: APPROVABLE AFTER REQUIRED CHANGES.** The two BLOCKING findings must be fixed before approval. Each fix is a short change to the text.
- Counts: **2 BLOCKING, 12 REQUIRED, 15 NOTE.**
- Reviewer: `arbor-auditor` context, Claude Opus 5.5 (`claude-opus-5-5`). I wrote no part of ADR-0034, of M0's records or of ADR-0036, and I delegated nothing.
- Object: `docs/decisions/ADR-0034-p11-s1-hybrid-retention-and-gain.md`, draft 10 at commit `ec6cd9ae` on `claude/p11-s1-spec`, in worktree `.claude/worktrees/agent-a7a8054724ee5a5fa`. That worktree's HEAD is `138fb3d3`, a merge, and the file is byte-identical to `ec6cd9ae`. I compared it with draft 9 at `57150230`.
- Sources, all read-only:
  - M0's records at `af7c5a68` on `claude/m0-impl`. The six manifests match the drafter's hashes (SHA-256 in `facts_check_output.txt`) and have not changed since the drafter read them at `f2533c34`.
  - The approved addendum: `2c944302:docs/decisions/ADR-0033-addendum-1-lineage-clusters.md`, copied verbatim as `addendum_2c944302.md.txt`.
  - ADR-0036 draft 1 and `REVIEW_ADR0036_1.md` in `p10-i-s2-d1-20261125`.
- `Astra review: NOT_PERFORMED`. This is independent engineering and mathematical evidence. It is not Astra validation and not human approval. Scientific questions are marked PENDING LEAD REVIEW.
- I did not read, open or score any sealed value. I ran no model, training, download or generator. Every script uses the standard library only and imports nothing from `arborlm` or `studies`.

## Commands and environment

The working directory for every command was `/Users/daniellaloush/dandush03/ArborLM/.claude/worktrees/agent-a0c9d741ea96ce52f`. Environment: uv 0.12.15, Python 3.12.14, macOS-27.2.1-arm64. `$D` is this folder.

```
timeout 120 uv run --locked python $D/facts_check.py $PWD          > $D/facts_check_output.txt
timeout 60  uv run --locked python $D/stem_check.py $PWD           > $D/stem_check_output.txt
timeout 590 uv run --locked python $D/power_check.py               > $D/power_check_output.txt   # 26 s
timeout 300 uv run --locked python $D/power_check_extra.py         > $D/power_check_extra_output.txt
git -C <adr worktree> diff -U0 57150230 ec6cd9ae -- docs/decisions/ADR-0034-...md > $D/draft9_to_draft10.diff
git -C <adr worktree> show 57150230:docs/decisions/ADR-0034-...md  > $D/draft9_57150230.md.txt
timeout 60  uv run --locked python $D/diff_by_section.py $D/draft9_to_draft10.diff $D/draft9_57150230.md.txt <adr file> > $D/diff_by_section_output.txt
```

**Failed attempts, kept on record.**
- My first attempt to write `facts_check.py` with the Write tool was refused by a hook because the path is in the base checkout. The run that followed failed with "No such file". I then wrote every file with a shell heredoc, as the brief allows. The unsaved first version also had a stray debug print, which the saved version does not have.

## 1. Facts (draft 10 against M0's records)

Recomputed by `facts_check.py` from the status record, the partition, the map and the registration record.

**Matches.** Each of the following agrees with the records:
- 345 written lineages, 65 REGISTERED and 280 NOT REGISTERED.
- Clusters, lineages and families per part, and the degrees of freedom:

| | A | B |
|---|---|---|
| R1 | 4/5/5 | 1/1/1 |
| R2 | 8/9/8 | 6/6/6 |
| M1 | 8/15/12 | 6/8/7 |
| C1 | 13/17/10 | 4/4/3 |

- The shared clusters:
  - Part A: `C1.digit_peel` (R2 and C1), `M1.crt_congruence` (R2 and M1), `C1.euclid_gcd` and `C1.fib_like` (M1 and C1).
  - Part B: `C1.binary_search` and `C1.run_length_scan` (R2 and C1), `M1.median_list` (R2 and M1).
  - R1 shares no cluster on registered lineages.
- All 29 part-A clusters lie in one borderline component, so the strictest count is 1.
- R1's held-out part is one registered lineage (`R1.temporal_weekday_shift_r6`) in the cluster `R1.equivalence_exchange_rates`.
- `M1.ages` holds 5 registered lineages.
- 15 lineages were dropped by the fresh run and 2 at capacity.
- `R1.categories_follow` is NOT REGISTERED (superseded).
- 0 mismatches in 114,800 items, under R-52 and R-55.
- K0 is not a node of the map, and the REPORT says it implements none of the map's procedures.
- 49 frozen generator files at `7cd0ac5a`.
- The populations behind rule B1:
  - 63 lineages in part-B clusters (19 registered, 44 not).
  - 151 lineages in clusters with no part, of which 7 are tied to a part-B group.
- The cluster counts after H12 for every P, in the 6A table and in section 6.2.
- δ_e = 0.03, set on 2026-11-30 (`HUMAN_LEAD_WORDS_16.md`).
- Decided: choices 2, 3 (a), 8 (2) and 18 (b), with 19 not taken. Still open: choices 1, 9 and 14.
- The parameter counts in section 3, against `MODEL_FACTS.md`.

There are 0 borderline pairs and 0 same-procedure links between a part-A and a part-B cluster, and no component holds both parts. A check by lineage-id stem (`stem_check.py`) found no registered part-A lineage that shares a stem with a banned lineage.

**Mismatches.** These are findings R1 and N6 below:
- **"Part B holds 14 distinct clusters in 14 groups"** (6A). The records give **14 clusters in 12 groups**. `M1.median_list` is grouped with `C1.merge_two_sorted`, and `R1.equivalence_exchange_rates` with `M1.fraction_remainder`. The partition of record also has a 15th part-B cluster, `C1.cellular_update`, with no registered lineage.
- **"The one large borderline group of the map (29 clusters)"** (6A). That group holds **57 clusters** in the map. 29 is the number of those clusters with a registered part-A lineage.
- **Set A bytes** (section 3). The byte counts in `MODEL_FACTS.md` sum to 21.95 GB, not 21.94. The set B figure of 19.31 GB is correct.

## 2. Recomputed power, beside the draft's (section 9.5)

**Method.** This follows the addendum's section 6 method as ADR-0034 section 9.1 carries it:
- The standard error is CR1: the sample SD of G balanced cluster means, divisor G − 1, over √G, plus a seed term s_c²/5.
- The bound uses the t quantile on min(4, G − 1).
- The every-cell conditions and μ apply where the rule has them.

**Assumptions:**
- The 1,500 items are spread evenly over G clusters.
- The true difference in cluster g is the effect plus τ·z_g.
- Item noise in a cluster is N(0, d/m) and is shared by the five cells.
- Seed noise in each cell is N(0, 0.015²).
- For a public part or F-para, the item standard error is taken as known, sqrt(d/n), as in the draft's own simulation.
- 40,000 draws per configuration, seed 20261130, with common random numbers across τ.

The table gives three figures per cell: "N" is my normal approximation (a reproduction of the draft's arithmetic), "S" is my simulation of the bound alone, and "S+" is the simulation with μ and the every-cell conditions.

| Reading | Draft 10 | Mine |
|---|---|---|
| Half-width of the bound, d = 0.20 (public; G13; G8; G4 at τ 0/.02/.05/.10) | .028; .028/.031/.041/.066; .028/.032/.047/.081; .031/.039/.067/.122 | Reproduced exactly (N) |
| Smallest lead read AHEAD with power 0.8, public | .040 | N .040; S .040; S+ .042 |
| Same, G = 13 | .040/.043/.057/.092 | N same; S .040/.043/.058/.092; S+ .043/.045/.058/.092 |
| Same, G = 8 | .040/.045/.066/.112 | N same; S .040/.045/.066/.113; S+ .043/.047/.066/.113 |
| Same, G = 4 | .043/.053/.091/.165 | N same; S .044/.055/.093/.170; S+ .046/.056/.093/.170 |
| **Largest τ for LEVEL ±0.05 at power 0.8**, G13/G8/G4 | **.037/.029/.016** | **N .022/.017/.0066; S .019/.015/not reachable** (power .785 at τ = 0 for G = 4). The draft's figures are the τ at power **0.60**: it used a one-sided z₀.₈ where LEVEL needs \|D̄\| < ε − t·SE, a two-sided condition |
| LEVEL power on a public part at no difference | (not given) | N .893; S .887 |
| Smallest gain read ACQUIRED, d = 0.30, τ .02/.05/.10, G13; G8; G4 | .10/.11/.15; .10/.12/.17; .11/.14/.22 | N .099/.112/.145; .101/.120/.165; .109/.144/.217. S+ .100/.113/.146; .101/.121/.166; .111/.147/.222 |
| **Retention HOLDS at δ = 0.03, public, per test, no true change** | **"about 0.76 (d = 0.10), about 0.94 (d = 0.03)"** | N .760/.944. **With the every-cell condition: S+ .736/.862. At d → 0 the cap is .891.** The conjunction needs .956 per test |
| Same, private, d = 0.15, τ = 0 / 0.05 | "below the public figure; not reached even at τ = 0" | S+ G13 .633/.336; G8 .638/.278; G4 .570/.198 (agrees) |
| Largest τ for per-test power .96 at δ = 0.05, d = 0.15, G13/G8/G4 | .016/.013/.004 | N .0165/.0129/.0037 (agrees); public .978 (d .15), .995 (d .10) |
| False AHEAD per part at no true difference | .011 (F-para) | S+ F-para .012. **P-in: G13 τ .05 .024; G8 τ .05/.10 .028/.033; G4 τ .10 .047** |
| False HOLDS at a true change of exactly −δ (error control) | "a bound keeps its error rate" | S+ ≤ .048 in every configuration (largest at G4, τ .10). Supports the claim under normal cluster effects |
| Tier 4 family-wise false AHEAD (Boole) | "0.07" | **0.12 to 0.18** at private P-in with τ of 0.05 to 0.10 (`power_check_extra_output.txt`) |

## 3. Findings

### BLOCKING

**B1. H10 (b), applied to U3, lets P11-S1 take a reading that the approved addendum forbids, while the text says it takes none.**
- **Where:** 17.1 H10; 10A U3; 6A "What it does not take"; section 1, non-claims; section 2.
- **Defect:**
  - Under H10 (b) the private gated RET-BASE part can read HOLDS: the one-sided lower bound of (arm − S₀) is above −δ_e. That is the NO HARM test against S₀ by another name.
  - It would be read on a private part at δ_e = 0.03. M0 will most likely read that margin NOT EVALUABLE (UNDERPOWERED) on that part (addendum §6; `HUMAN_LEAD_WORDS_16.md`).
  - Addendum §6, approved, says P11 may not take "PARITY or NO HARM on any private part at a margin that read NOT EVALUABLE".
  - Draft 10 says "P11-S1 takes none of it" (§1, §6A). H10's stated consequence never mentions the addendum.
  - H10 (b) and H22 (a) also set aside the power rule of ADR-0032 E2 item 3 (approved), which section 2 says binds this specification. The options do not say so.
- **Smallest fix:**
  - Split H10 in two.
  - For P-in (gain), keep option (b) as written.
  - For the private retention part, state that while M0 reads that part's δ_e NOT EVALUABLE, it can read FAILS or INCONCLUSIVE and never HOLDS. The consequence follows: no arm's retention status is HOLDS, and no line reads LEVEL or AHEAD.
  - Offer, as a separate option, an explicit departure from addendum §6, named as one that leans toward passing.
  - In H10 and H22, name the departure from ADR-0032 E2 item 3.
  - PENDING LEAD REVIEW.

**B2. The decisions that make favourable readings reachable, or that select P, can be taken after scores exist, including part-B readings.**
- **Where:** §14 rows S1-b0 and F; §17 introduction; §10A; §12.3.
- **Defect:**
  - The freeze waits only for H10–H12, H17 and H22. S1-b0 waits for decisions "marked 'his'", a marker that no longer exists.
  - Every row of 12.1 comes first. That includes M0's development scores of S₀, the sibling and the teacher, and M0 scores both parts.
  - P11-S1's own S1-b3 also comes first: calibration, the confirmation runs, the pilot and the power simulation.
  - So H10 (b) and H22 (a), which make HOLDS, LEVEL and AHEAD reachable, can be decided with calibration outcomes in view.
  - H11 and H13, which change which evaluation becomes P, can be decided after seeing which evaluation each option would select.
  - The human lead could also decide them with M0's part-B readings in front of him. Addendum §13 item 15 forbids choosing P11's teaching design on those readings, and B5 binds code only.
- **Smallest fix:**
  - Require H8, H10–H14 and H17–H22 to be recorded, each with its "observed before" line, before M0's stage M produces any score, and in every case before S1-b0.
  - The freeze checks that the decision record's commit is an ancestor of M0's first score record and of S1-b0's first record, and refuses otherwise.
  - Replace "marked 'his'" with the list.

### REQUIRED

**R1. Facts in 6A.**
- **Where:** 6A, the "Further facts" bullets.
- **Defect:** see section 1 above: 14 part-B clusters in 12 groups, not 14; the large group holds 57 clusters, not 29.
- **Fix:** correct both, and mention the 15th part-B cluster, `C1.cellular_update`, which has no registered lineage.

**R2. The LEVEL row of 9.5 is computed at power 0.60.**
- **Where:** 9.5 table row 3; "What this means" bullet 3; 6A.
- **Defect:** the draft gives .037/.029/.016. The correct figures are about .019–.022 (G = 13), .015–.017 (G = 8), and for R1 (G = 4) LEVEL never reaches power 0.8, even at τ = 0. The error overstates how reachable a favourable reading is, and H10 turns on these figures.
- **Fix:** replace the row with the figures above.

**R3. Retention at δ_e = 0.03 is overstated.**
- **Where:** the box; 9.5; U7; H22.
- **Defect:**
  - "About 0.94 if a thirtieth change" ignores the every-cell condition. With it the figure is 0.86 at d = 0.03 and 0.74 at d = 0.10.
  - At σ_plan = 0.015 the every-cell condition alone caps per-test power at 0.891, below the 0.956 the conjunction needs.
  - Under draft 9's declaration rule, every gated retention part, the public ones included, is therefore declared UNDERPOWERED whatever share of items changes. U7's "unless that share is very small" is wrong.
- **Fix:** restate the figures and U7.

**R4. The family-wise false-AHEAD figure is stale.**
- **Where:** 9.5 "Several lines", which the summary label "AHEAD OF SOME ALTERNATIVES" carries.
- **Defect:** 8 × 0.012 (0.07 in Tier 4) assumes item-unit parts. At private P-in the false-AHEAD rate is 0.024–0.047 per part (simulated), and the Tier 4 Boole bound is 0.12–0.18.
- **Fix:** recompute at the registered G over a τ range and print the τ-dependent figure. This sentence was not revised in draft 10.

**R5. G-BAN refuses the draft's own calibration items.**
- **Where:** 6B (the "what counts as teaching" paragraph); G-BAN; 8.2.
- **Defect:**
  - 8.2 draws 75 base calibration items from each of the L1, K1 and K2 reserves, and 75 from the untaught private evaluations' part A.
  - Section 6B counts every calibration item as teaching.
  - G-BAN allows only evaluation P, K0 and the background windows. It therefore refuses these items, or the check is skipped in practice.
- **Fix:** add allowlist entries for public-reserve calibration items and for registered part-A items of other evaluations used only for scoring in calibration. Both keep the checks REGISTERED and part A.

**R6. G-PARTB conflicts with the overlap checks and the B3 screen.**
- **Where:** G-PARTB; 6.4 overlap; B3 (screen against P-out's 13-grams); G-OVERLAP.
- **Defect:** both checks need P-out's items at S1-b1 and at the freeze. G-PARTB lets only item generation, scoring and analysis open them.
- **Fix:**
  - At generation, write a fingerprint file of P-out: masked 13-gram hashes and exact-match hashes, nothing else.
  - The checks read only that file, and G-PARTB lists it as allowed.

**R7. The B3 screen is not mechanical as written.**
- **Where:** B3; G-BAN.
- **Defect:**
  - (a) "Every lineage not on the allowlist, registered or not" means rendering NOT REGISTERED lineages. Many of their builders sit outside the frozen set: 43 of the 98 lineage modules are among the 49 frozen files.
  - (b) The 13-grams shared by half of 200 renderings can include boilerplate that allowlisted lineages share, such as M0's prompt format or C1 grammar fragments. Part-A NOT REGISTERED siblings in P's own clusters share template text with allowlisted lineages by construction. The screen may then remove all material, a fail-safe stop at TEACHING MATERIAL SHORT, for a reason that is not the ban.
  - (c) "Imports a builder of a lineage not on the allowlist" cannot be decided statically when builders are looked up by id in M0's registry. The study's own P-out generation and screen must reach banned builders.
- **Fix:**
  - Screen against the lineages of part-B clusters and of clusters with no part, of any status.
  - Render from code pinned by hash. Where no builder runs, use committed fixtures and say so.
  - Subtract 13-grams that occur in the allowlisted lineages' renderings or in the evaluation format.
  - Put P-out generation and the screen in modules outside the teaching entry points' import walk, and define the static test on that walk.

**R8. The selection inputs are ambiguous about part B.**
- **Where:** §5 (the 0.60 teacher condition); §6.2 ("S₀'s M0 score nearest 0.5"); G-PARTB.
- **Defect:**
  - Neither selection input says "part A".
  - G-PARTB recognises part-B records by path, so a record pooled over A and B would pass.
- **Fix:** write "part A" in both places, and have G-PARTB refuse any record that contains an item whose part is B.

**R9. Addendum §13 item 15 holds after P11-S1 only by promise.**
- **Where:** B5; H14.
- **Defect:**
  - After the report, the printed sentence is the only safeguard.
  - H14 (a) does not say that every later P11 teaching design would then be chosen with P11-S1's part-B readings in view of the people choosing. That is what item 15's reason ("would spend the held-out part") guards against.
- **Fix:** add an option to score P-out but keep it sealed and unopened until M5's freeze (or until the human lead releases it), and state the consequence of (a) plainly. PENDING LEAD REVIEW.

**R10. H22 (a) does not say what it relaxes.**
- **Where:** 17.1 H22; U7.
- **Defect:**
  - Option (a), H10 (b) extended to the public parts, removes draft 9's declaration rule for those parts. Favourable readings that draft 9 blocked become reachable.
  - H10 says this about its own change; H22 does not.
  - (b) is the option least favourable to passing.
- **Fix:** state both points, and the ADR-0032 point of B1.

**R11. The composition block can cost the registered run at run time.**
- **Where:** 4A.3 item 9; §11 item 4.
- **Defect:**
  - "Never costs a tier or training length" is enforced only when the plan is made.
  - At run time the comparator tasks draw on the same stage caps and on B_charged. If rates are slower than planned, they can push a registered stage to its cap or to STOPPED AT A RESOURCE CAP.
  - 4A.3 item 9 changes requirement 4's precedence and `plan_total`'s inputs. Section 0 lists the §11 requirements as untouched, so this is an unlisted change.
- **Fix:**
  - Run composition tasks after every registered task of their stage, under a cap of their own.
  - Skip them, rather than pause, if admitting them would leave less than the remaining registered projection.
  - List the change to requirement 4 in §0 and §18.8.

**R12. A missing dependency: the human lead's review of the split.**
- **Where:** 12.3; §17.
- **Defect:**
  - `HUMAN_LEAD_WORDS_15.md` item 1 ("1, the split") records that he reviews the split, which stands "unless he says otherwise after reviewing it".
  - I found no record that the review has been completed.
  - Every count in 6A rests on the split.
- **Fix:** list the review in 12.3 and §17, or cite the record that closes it.

### NOTE

1. §0, last row of the table reads "'held-out-cluster' replaced by 'held-out-cluster'". It should read "held-out-family" replaced by "held-out-cluster".
2. Rows of §18.8:
   - They run 13, 15, 14.
   - No row's "Where" covers §16's new limits or the new statements in 6.4.
   - Row 6 calls the ban on lineages of clusters with no part "Forced". Addendum §8 leaves those clusters to M1.5, so the ban is the drafter's stricter choice.
3. 9.5, "11 or 12 (C1) or 6 or 7 (R2, M1)" leaves out R1's 4 and the 13/8/8 that apply when P is R1.
4. Order and classification in 10A:
   - U4 is a validity defect, not a question of decidability.
   - U7 is listed before U6.
   - U1 stops the study before the teaching material is made, not after the 38–44 hours of pre-freeze work.
5. H11 (b) rests on M0's band, which is choice 9 and still open. The band's 0.90 ceiling would exclude an evaluation where the teacher scores above 0.90 on part A. Neither point is stated.
6. §3: set A needs 21.95 GB, not 21.94 (byte sums from `MODEL_FACTS.md`). The parameter counts and the set B bytes match.
7. COMPOSITION CONSTANT is printed on line H and so, by 10.5, on every line label whatever H17 decides. "In no plan until H17 to H20" should name this exception.
8. Composition readings and the ADR-0036 review:
   - In the facts-first order the second capability is P, and ACQUIRED needs a gain of about 0.10 to 0.22, so the composition readings will most likely be NOT EVALUABLE (RETENTION NOT CHALLENGED). The draft should state how informative they are expected to be in each order; this is the counterpart of ADR-0036 review B3.
   - No recomputation tolerance is given for s_j (that review's R9).
   - Otherwise §4A answers the review's B1 and B2 (switch and constant-weight comparators, with the construction identity disclosed), R1 (Q4), R2 (Q3), R4 (Q5), R5 (H20) and R6 (the fixed text).
9. B2: M0's builder rejects texts already used in earlier roles (builder item 6). The recorded index must be the raw stream index before rejection, or regeneration will not reproduce the item.
10. 9.5: "seed spread 0.03 → 0.80 to 0.85 per test" is draft 9's figure at a margin of 0.05 and is stale at 0.03.
11. 8.1's selection criterion takes one mean over 300 base items from four evaluations. This is pre-existing and enters no label, but an average used in a choice of setting can hide a regression on one evaluation.
12. 6.2 and H12 do not say in which order the private retention part is chosen and the shared clusters excluded.
13. 6.4 and 12.3 item 4 state the added capacity demand for P's part A only. P-out adds demand on P's part B, and the private RET-BASE parts add demand on the other evaluations' part A.
14. The bound's error control under H10 (b) holds in my simulation (false HOLDS and false AHEAD ≤ 0.048), but at 4 clusters it rests on normal cluster effects, which is untested.
15. The box's "a lead under about 0.06 to 0.11" leaves out R1, where the figure is 0.09 to 0.17.

## 4. Answers to the brief's questions, in short

- **Teaching ban (Q2).**
  - B1 is at least as strict as addendum §3 item 3 and §8. It also bans NOT REGISTERED part-A lineages and lineages of clusters with no part.
  - No path to part-B material exists through shared clusters: the partition is per global cluster and covers every evaluation.
  - None exists through borderline pairs: 0 pairs cross the parts, and the 7 B-tied lineages with no part are excluded.
  - Public sets are never trained on. They reach "teaching" only as calibration items, which is R5.
  - What is left to judgement or unspecified: R7 (the screen), R6 and R8 (G-PARTB's reach), and text from other sources (H15, disclosed).
  - Item 15 is enforced by rule inside P11-S1's code (B5, G-PARTB). It is not enforced for the human lead's decisions (B2) or for later studies (R9).
- **Decidability (Q3).**
  - U1, U2, U3, U5 and U6 are right. U7 is stronger than stated (R3). U4 is misclassified (N4).
  - H10 (b) weakens draft 9's refusal and makes favourable readings reachable, and the draft says so. It also conflicts with the addendum on the retention side (B1). It can be exercised after results (B2). It is rightly the human lead's. It is not the option least favourable to passing; (a) is.
  - H11 (b) changes no threshold. It enables the study and can be exercised after results (B2). It is his. It is not the least favourable option.
  - H12 (a) is stricter and is the least favourable. Correct.
  - H13 (b) is neutral on thresholds. It can steer P if taken after M0's scores (B2). It is his.
  - H22 (a) weakens draft 9's declaration on the public parts and does not say so (R10). It is his, and it is not the least favourable option.
- **Unlisted changes (Q4).**
  - The change to requirement 4 through 4A.3 item 9 (R11) is unlisted.
  - The stale 9.5 sentences (R4, N10) were not revised.
  - I found no unlisted change in the untouched sections (4.1–4.8, 4.10, 6.3, 7, 8.1, 8.3, 8.4, 9.3, 9.4, 9.6, 10.1, 10.3, 10.4, 11 items 1–15, the figures of 13, 15, 18.1–18.7). Every hunk maps to a listed section (`diff_by_section_output.txt`).
  - No threshold, cap, seed rule, guard or non-claim of draft 9 is weakened in the text itself. The weakenings sit only in the recommended options (B1, R10).
- **Parity (Q6).**
  - No label rests on next-token loss. The loss is used for training only.
  - No average enters a label.
  - The fixed line states that parity is untested.
  - The one exception is B1: through H10 (b), a NO HARM-equivalent reading on a private part M0 reads NOT EVALUABLE.
- **Decisions (Q7).**
  - Missing: the timing of the decisions (B2), the addendum departure (B1), the split review (R12) and the sealed-P-out option (R9).
  - The ban on clusters with no part is the drafter's choice, labelled "Forced" (N2). No decision the draft took itself is wrongly the human lead's beyond that.
  - All 20 listed decisions are genuinely open.
- **Consistency (Q8).**
  - Correct: 25 guard rows; 20 decisions, 13 of them new; "family" is used only where it belongs.
  - Wrong: N1, N2, N4, and the S1-b0 marker (B2).

## 5. Files in this folder

- **Scripts:** `facts_check.py`, `stem_check.py`, `power_check.py`, `power_check_extra.py`, `diff_by_section.py`.
- **Their outputs:** `*_output.txt`.
- **Inputs copied verbatim:** `draft9_57150230.md.txt`, `addendum_2c944302.md.txt` and `draft9_to_draft10.diff`.
- **Checksums:** `SHA256SUMS.txt`.

Reviewer model: Claude Opus 5.5 (`claude-opus-5-5`). `Astra review: NOT_PERFORMED`.
