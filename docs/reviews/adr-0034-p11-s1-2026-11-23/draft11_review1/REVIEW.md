# Independent review of ADR-0034 draft 11 (P11-S1)

- **Verdict: APPROVABLE AFTER REQUIRED CHANGES.** The two BLOCKING findings must be fixed before the specification is approved; each fix is a short change of text. Approval of the specification is not approval of the registered run: Decision 2 is a separate decision and, by the draft's own sections 13 and 17.3, cannot be put to the human lead before the measured rehearsals (S1-b2, S1-b4) and the freeze exist.
- Counts: **2 BLOCKING, 7 REQUIRED, 12 NOTE.**
- Reviewer: `arbor-auditor` context, Claude Opus 5.5 (`claude-opus-5-5`). I wrote no part of ADR-0034, of its earlier reviews, of the statistics and cost audit, of M0's records, ADR-0032, ADR-0033 or its addendum. I delegated nothing.
- Object: `docs/decisions/ADR-0034-p11-s1-hybrid-retention-and-gain.md`, draft 11 at `ea903fee` on `claude/p11-s1-spec` (worktree `agent-a7a8054724ee5a5fa`, HEAD `ea903fee`, clean), SHA-256 `6760dbeeb744628274be5c75d96d15564336c467215cd92e98a083bc67e98ad4`. Compared with draft 10 (`ec6cd9ae`, `4722ca15…ee3d8d`) and draft 9 (`57150230`, `c0fe7498…6166345`); copies in this folder.
- Sources, read-only: `HUMAN_LEAD_WORDS_17.md`, `_18.md`, `_19.md` and M0's manifests on `claude/m0-impl` at `01ad3fbe` (the six manifests hash to the values draft 11 cites); ADR-0032 section 5 and E2; ADR-0033 sections 5, 7, 13; the approved addendum `2c944302` (copy here); review 1 of draft 10 and the statistics and cost audit of draft 10.
- `Astra review: NOT_PERFORMED`. This is independent engineering and mathematical evidence. It is not Astra validation and not human approval. Scientific questions are marked PENDING LEAD REVIEW.
- I opened no sealed value, ran no model, training, download or generator, and read no score of any model (none exists). Every script is standard library only, imports nothing from `arborlm` or `studies`, and reads only M0's item-side JSON records.

## Commands and environment

Working directory for every `uv` command: `/Users/daniellaloush/dandush03/ArborLM/.claude/worktrees/agent-a0c9d741ea96ce52f`. uv 0.12.15; Python 3.12.14 (locked); macOS-27.2.1-arm64. `$D` is this folder.

```
timeout 590 uv run --locked python $D/r11_confirmatory_power.py 200000 > $D/r11_confirmatory_power_output.txt
timeout 120 uv run --locked python $D/r11_cost.py                      > $D/r11_cost_output.txt
timeout 60  uv run --locked python $D/r11_facts.py $PWD                > $D/r11_facts_output.txt
timeout 60  uv run --locked python $D/r11_section_diff.py $D/draft10_ec6cd9ae.md.txt $D/draft11_ea903fee.md.txt > $D/r11_section_diff_10_11.txt
timeout 60  uv run --locked python $D/r11_section_diff.py $D/draft9_57150230.md.txt  $D/draft11_ea903fee.md.txt > $D/r11_section_diff_9_11.txt
git -C <spec worktree> show {57150230,ec6cd9ae,ea903fee}:docs/decisions/ADR-0034-...md > $D/draft{9,10,11}_*.md.txt
git -C <spec worktree> diff [-U0|--word-diff=plain -U0] ec6cd9ae ea903fee -- <adr>  > $D/draft10_to_draft11.{diff,worddiff}
git -C <m0-spec-push worktree> show 2c944302:docs/decisions/ADR-0033-addendum-1-lineage-clusters.md > $D/addendum_2c944302.md.txt
```

**Departures and failed attempts, kept on record.**
1. Before writing `r11_facts.py` I looked at the *structure* of three M0 JSON records with the system `python3`: keys and first entries only, printed to the terminal and not saved. No figure in this review comes from that look; every figure comes from the locked interpreter.
2. The Write tool refused this folder (a hook: the path is in the base checkout). This file was written by shell heredoc, as the brief allows.
3. No script failed.
4. My first reading took the draft's low case to be the only fast case below ×0.75. My precedence run shows that between ×0.52 and about ×0.65 the rule picks Tier 3 at U = 2,000. That is a gap in the draft's case table, not an error in it (note 3).

## 1. Response table (section 18.9): is the response in the text, and does it fix the finding?

| Finding | Status | Evidence in draft 11 / what is left |
|---|---|---|
| Review B1 (H10 (b) takes a NO HARM reading the addendum forbids) | **FIXED** | 9.3 (private reading FAILS or INCONCLUSIVE, never HOLDS); 9.4 (Rt limited); 10.3 (reachable labels); 17.2 items 1 to 3 (the departure from ADR-0032 E2 item 3 named; the addendum departure a separate option, drafted as declined). The rule is extended beyond the addendum to RET-SEQ on P-in without being listed (R5) |
| Review B2 (decisions after scores) | **PARTLY** | Requirement 17 and G-ORDER exist and list the 13 decisions; "marked 'his'" is gone. The check keys on commits, not on when an output exists; it can be satisfied after the fact, and it does not say which M0 steps are allowed (R1) |
| Review R1 (facts of 6A) | **FIXED** | 57 clusters; 12 groups; `C1.cellular_update`. Recounted from the records (section 4) |
| Review R2 (LEVEL row) | **FIXED** | 9.5 row 4 |
| Review R3 (retention at 0.03) | **FIXED** | 0.74 and 0.86, cap 0.891, U7 restated. Reproduced: 0.736, 0.861, 0.891 |
| Review R4 (family-wise figure) | **FIXED** | 9.5 "Several lines", 0.12 to 0.18 |
| Review R5 (G-BAN refuses own calibration items) | **FIXED** | Five allowlist entries; a test admits the set of 8.2. The same class of defect reappears in G-PARTB rule 2 and G-BAN step 6 (R2) |
| Review R6 (G-PARTB against overlap and screen) | **FIXED** | P-out gone; fingerprint file only |
| Review R7 (B3 screen) | **FIXED** | B3 rewritten (lineages screened, renderings, NOT SCREENED, subtraction, import walk). The rendering step has no seed (note 6) |
| Review R8 (selection inputs and part B) | **FIXED** | "part A" in sections 5 and 6.2; G-PARTB by content. Over-broad as written (R2) |
| Review R9 (item 15 by promise) | **FIXED** | B5; 17.2 item 4 with the sealed option (c) |
| Review R10 (H22 relaxes) | **FIXED** | 9.5, 10A U7, 17.2 item 3 |
| Review R11 (composition at run time) | **FIXED** | Requirement 16, G-COMP, the requirement 4 clause, section 0. The composition cap is not defined for the facts-first draw (note 2) |
| Review R12 (split review) | **FIXED** | 12.3 item 3; 17.3 item 3 |
| Audit B1 (EXPLORATORY labels) | **PARTLY** | Section 1A, the two blocks, G-CLASS, the wording are in. Gaps: the line flags and SELECTOR WEAK do not reach the confirmatory F-para relation (B2); RETENTION NOT CHALLENGED is not carried to the confirmatory RET-SEQ (R3); the wording template and the class order are not exact for every record (R7) |
| Audit R1 (LEVEL row) | **FIXED** | 9.5 |
| Audit R2 (every-cell condition in retention figures) | **FIXED** | Summary, 9.5, 10A |
| Audit R3 (register the error simulation) | **FIXED** | 9.7 (5a), seed 410012 |
| Audit R4 (strictest count) | **FIXED** | 1A wording |
| Audit R5 (dependence diagnostic) | **FIXED** | 9.7 (5b). Its result text contradicts itself (note 12) |
| Audit R6 (distance to taught clusters) | **FIXED** | 6.2, 9.7 table 3, the 10.2 flag |
| Audit R7 (unfavourable readings fragile) | **FIXED** | Section 1, 1A, 10.4 |
| Audit R8 (M0's rule has no slack) | **FIXED** | 5, 9.1, 9.7 |
| Audit R9 (non-claim on modularity) | **FIXED** | Section 1. 4A.4 still describes a favourable composition reading in the old terms (note 4) |
| Cost C1 (margins) | **FIXED** | 13.3; reproduced exactly |
| Cost C2 (Part T's ×1.57) | **FIXED** | 13.0, 13.3 |
| Cost C3 (nothing measured; probe) | **FIXED** | 13.0, 13.4, H23 |
| 18.9 "Kept exactly as in draft 10: … the power declaration rule of section 9.5, set aside only on P-in and on the public retention parts" | **CLAIMED BUT ABSENT** | The sentence that *is* that rule was deleted from 9.5 (B1) |

## 2. Findings

### BLOCKING

**B1. The general power-declaration rule was deleted, and the deletion is not one of the three named departures.**
- *Where:* 9.5 "Rule" paragraph; 10.1 row NOT EVALUABLE (UNDERPOWERED); 1A (the UNDERPOWERED field); 18.9 "Kept exactly"; section 0.
- *Defect:* drafts 9 and 10 ended 9.5's Rule with "A part that cannot reach conjunction power 0.8 at its margin is NOT EVALUABLE (UNDERPOWERED), decided before any registered score." Draft 11's Rule paragraph does not contain it (`r11_section_diff_10_11.txt`; `draft10_to_draft11.worddiff`, hunk `-629 +744`). What remains of the rule is G-POWER for F-para. The consequences:
  - **RET-SEQ on the facts, a CONFIRMATORY reading,** is no longer declared when it falls below the conjunction's 0.956 per test. It is read with the field UNDERPOWERED AT THE REGISTERED MARGIN instead.
    - That is the departure from ADR-0032 E2 item 3 that H22 makes for the public parts. It leans toward a pass, because HOLDS becomes readable, and it is not named.
    - It is not hypothetical. At ρ = 0.05 and σ = 0.015, per-test power at no change is 0.996, 0.989, 0.972, 0.942 and 0.853 for d = 0.03, 0.10, 0.15, 0.20 and 0.30. At σ = 0.03 it is 0.64 to 0.77 (`r11_confirmatory_power_output.txt` [3]).
  - The private RET-BASE part and RET-SEQ on P-in were NOT EVALUABLE under draft 9 and now read FAILS or INCONCLUSIVE. That is the unfavourable direction, but it is still an unnamed change of an approved rule.
  - 18.9 says the rule is kept and set aside only on P-in and the public parts. The text does not support that.
- *Smallest fix:* restore the sentence with its two named exceptions (P-in under 17.2 item 1; the public RET-BASE parts under item 3). Otherwise list "RET-SEQ (either order) and the private RET-BASE part read without a declaration" as a fourth departure in 17.2, with "decline" as an option, and correct section 0 and 18.9. PENDING LEAD REVIEW.

**B2. The one favourable comparative reading still reachable, "hybrid AHEAD on F-para", reaches the confirmatory block without SELECTOR WEAK, its override, or the flags of either arm.**
- *Where:* 4.3 and 4.10 row 18 (SELECTOR WEAK; HYBRID AHEAD on line A becomes INCONCLUSIVE (ADAPTER BASELINE WEAKLY ROUTED)); 10.5 (the flags of both arms and the order prefix, "on each line"); 1A and 10.4 (the confirmatory block holds part readings and "no line label").
- *Defect:*
  - Draft 11 makes every favourable *line label* unreachable (verified, section 3). The flag and the override are written for line labels only, so they now act on nothing.
  - The reading that can be favourable is the confirmatory part relation "H against A (or D2) on F-para: AHEAD". Nothing in the text carries onto that reading SELECTOR WEAK, its override, NOT CONVERGED AT U, EDGE OF GRID, CALIBRATION RETENTION CONDITION NOT MET, SEED SPREAD ABOVE PLAN or the order prefix.
  - The path: arm A's facts head routes the held-out question forms of F-para badly; A scores near arm 0 on F-para; "hybrid AHEAD of the adapters on invented facts" prints as CONFIRMATORY with no caveat. The specification itself names this case: "the adapter baseline may be understated".
  - This is the misleading favourable claim that his fifth condition and his closing sentence rule out.
- *Smallest fix:*
  - Every confirmatory part reading carries, in its own text, the order prefix of 10.5, its part name and the flags of both arms it compares.
  - For arms A and D2, the F-para SELECTOR WEAK share (4.10 row 18) applies to the confirmatory F-para relation, and an AHEAD there reads INCONCLUSIVE (ADAPTER BASELINE WEAKLY ROUTED).
  - G-LINE and G-CLASS refuse a confirmatory record without these.

### REQUIRED

**R1. The order lock (requirement 17, G-ORDER) is keyed on commits, can be satisfied after the fact, and does not say what M0 may do.**
- *What is compared:*
  - The decision commit is the last commit that touched `results/p11s1-decisions/decision_record.json`. It must be a git ancestor of two commits.
  - (i) The earlier of: the commit "M0's committed stage ledger names for its first model run on an item"; and the first commit found by scanning the history of M0's run and result directories, in every worktree `git worktree list` reports, for an added record "whose type is a model output or a score".
  - (ii) The commit that adds S1-b0's first record.
  - The check runs at S1-b0 and at the freeze. Dates are not used, which is right.
- *How it can be defeated or satisfied late:*
  - (a) The trigger is the first *commit* that holds an output, not the moment an output exists. Outputs held in a git-ignored run directory (under `experiments/`), or not yet committed, are invisible. The decision can be committed after they are seen and before they are committed.
  - (b) A rebase, cherry-pick or squash of M0's branch onto a history that contains the decision commit makes the ancestry true after the fact. A merge does not: it leaves the ancestry of the earlier score commit unchanged.
  - (c) A removed worktree, another clone, and branches checked out in no worktree are not scanned.
  - (d) "Record whose type is a model output or a score" is not defined, so the scan is not mechanical.
  - (e) ADR-0033 does not require M0's stage ledger to name a commit for its first model run. This is an unlisted dependency on M0 (12.1).
  - So the check detects a violation only if it was committed and its history was not rewritten. The real protection is the coordinating lead's hold, which the text states in one sentence.
- *What M0 may do is not stated, and the text as written blocks part of M0's load gate:*
  - ADR-0033 section 7's repeat identity gate runs "64 tuning items … twice" per model and mode at G-load. Those are model outputs on M0 tuning items, which requirement 17 counts ("rehearsals and tuning items included").
  - The numerical check uses "32 fixed prompts", and the batch-size rule uses "the longest admitted prompt". ADR-0033 does not say whether either is an M0 item.
  - 12.3 row 1 says only that "the order can still be kept".
  - `HUMAN_LEAD_WORDS_19.md` (16:24), recorded after draft 11 was committed (16:19), has authorised the fetch of set B, so this is now the next live question.
- *Smallest fix:*
  - (1) Name the M0 steps allowed before the decision commit, and the steps held: the repeat identity gate, any G-load step that runs an M0 item, and R1 onward.
  - (2) Define "model output or score record" by M0's record types and paths.
  - (3) Either anchor the check on a fact written *before* the first model call, or state plainly that the check detects only committed, unrewritten violations and that the order rests on the hold. The anchor: M0's launch preflight writes HEAD and the decision commit hash into a committed launch record and refuses unless the ancestry holds. That touches approved ADR-0033 and is the human lead's to approve.
  - (4) List the hold on M0's repeat identity step in 17.2 as a consequence he should see.
  - PENDING LEAD REVIEW.

**R2. G-PARTB rule 2 and G-BAN step 6, as written, refuse the study's own facts and public parts.**
- *Where:* 6B G-PARTB item 2 ("refuses any record in which the part of any item, resolved from the partition of record by the item's global cluster id, is B or cannot be resolved"); the 11.1 G-PARTB row; G-BAN step (6) ("no file of any teaching role lists an item whose `cluster_part` is B or none").
- *Defect:*
  - K0 facts, L1/K1/K2 items and WikiText windows have no global cluster, so their part "cannot be resolved".
  - Every F-para, public RET-BASE, fact-teaching and background record is therefore refused. Requirement 7 forbids the code from being looser than its row.
  - This is the class of defect review 1's R5 found in G-BAN.
- *Fix:*
  - Apply both rules to items of R1, R2, M1 and C1 only.
  - State that K0, public and WikiText items carry no `cluster_part` and are governed by allowlist entries 2 to 4.
  - State that the fingerprint file is admitted by hash and holds no item identifiers (it is keyed by banned lineages, whose part is B or none).

**R3. RETENTION NOT CHALLENGED does not reach the confirmatory RET-SEQ on the facts.**
- *Where:* 9.3 (H21 (b) binds the retention *status*); 1A rule 3 and 10.4 (the confirmatory block prints RET-SEQ on the facts per arm).
- *Defect:*
  - In the facts-first order the second capability is the procedure. ACQUIRED there needs a true gain of about 0.10 to 0.17 (4A.3 item 6; 9.5), so most arms will likely not acquire it.
  - The confirmatory block then prints "RET-SEQ on facts: HOLDS" for arms whose retention was, by the draft's own H21 reasoning, not challenged. Line H's flag RETENTION NOT CHALLENGED sits only in the exploratory block.
  - If H21 (b) applied to the part reading, rule 2 of 1A would turn it EXPLORATORY, because ACQUIRED on P is exploratory. The text decides neither way.
- *Fix:*
  - State that H21 (b) does not change the part reading.
  - Beside every confirmatory RET-SEQ reading print the arm's ACQUIRED status on P, marked EXPLORATORY, with one fixed sentence: a HOLDS after a step that acquired nothing shows retention under training on the procedure's material, not retention while a second capability was acquired.
  - Add it to the summary's item 2.

**R4. The missing F-para number and the planning alternative of every confirmatory reading: the options are incomplete, and σ_plan is undefined for differences between two arms.**
- *Where:* 9.5 G-POWER bullet; 17.2 item 15; 1A (UNDERPOWERED field); 9.2 (σ_plan).
- *Is the number undefined in draft 9?* Yes.
  - Draft 9's rule declares a part that "cannot reach conjunction power 0.8 at its margin". F-para is a gain part and has no margin; ρ and δ_e are retention margins.
  - ADR-0032's power rule is defined "at … a true difference of zero" for the non-inferiority tests of its conjunction, not for a superiority lead.
  - Draft 9's own table says of private parts that "a 3-point lead [is] out of reach", which points at μ = 0.03 as the lead of interest. That settles nothing either.
- *Recomputed figures* (`r11_confirmatory_power_output.txt` [1]; 200,000 draws; σ is the seed spread of the paired difference):

| Option for the F-para "lead" | σ = 0.015 (the draft's reading) | σ = 0.015·√2 = 0.0212 (σ_plan per arm, two independent arms) | Freeze at 0.8 |
|---|---|---|---|
| μ = 0.03, "the smallest difference that matters" (not listed) | 0.484 (at most 0.5 by construction: AHEAD needs D̄ ≥ μ) | 0.420 | refuses, at any size |
| 0.04 (listed) | **0.758** | 0.669 | refuses |
| ε = 0.05, the LEVEL band (listed, recommended) | **0.925** | 0.854 | passes |
| LEVEL within ±0.05 at a true difference of 0, the analogue of ADR-0032's rule (not listed) | 0.889 | **0.764** | passes at 0.015; **refuses** if σ_plan is per arm |

  False AHEAD at no difference: 0.0118 (0.0159 at σ_diff 0.0212). False LEVEL at a true difference of ±0.05: 0.018 (0.021). The draft's two figures reproduce: 0.76 and 0.93.
- *Judgement on the presentation:*
  - Naming 0.05 "as the option that lets the study run" is honest about its lean.
  - The list is not complete. It omits the strictest reading (μ), which refuses whatever the size, and the reading closest to ADR-0032 (LEVEL at zero).
  - It does not say that every figure assumes σ_plan is the spread of the *difference*. If σ_plan is each arm's spread, H against C has about √2 times it, and LEVEL at zero falls below 0.8.
  - The UNDERPOWERED field of 1A ("0.8 for a single gain test") also needs a stated alternative for ACQUIRED. At d = 0.30, power 0.8 is reached at a true gain of about 0.25 (0.852 at 0.25 and 0.665 at 0.24; [2]).
- *Fix:*
  - List all four options with the figures above.
  - Define σ_plan as per arm or per difference; if per arm, print the figures for two arms at √2·σ_plan.
  - State the planning alternative of each confirmatory reading: F-para lead; LEVEL at 0; ACQUIRED gain; retention at 0 with the d from D_cal.
  - PENDING LEAD REVIEW.

**R5. A rule the drafter made is not put to the human lead: RET-SEQ on P-in can never read HOLDS (9.3).**
- *Defect:*
  - The approved addendum, section 6, forbids P11 "NO HARM on any private part at a margin that read NOT EVALUABLE". RET-SEQ on P-in is a retention test against the arm's own step-1 state at P11's own ρ = 0.05. It is not ADR-0032's NO HARM against S₀, and its margin is not one that M0 reads.
  - The draft also applies the private-part rule unconditionally, even if M0 were to read a private δ_e as evaluable.
  - Both choices are stricter and both are reasonable. Both are scientific rules that change what can be read, and 18.9 row 4 says stricter choices "are listed for the human lead". 17.2 item 2 speaks only of the private RET-BASE part.
- *Fix:* add both to 17.2 item 2, or as an item of their own, with options: (a) as drafted; (b) RET-SEQ on P-in may read HOLDS, as EXPLORATORY, which still cannot make a status HOLDS. PENDING LEAD REVIEW.

**R6. G-DTYPE cannot see mixed precision.**
- *Where:* 4.9 items 3 and 6; the G-DTYPE row; 12.2 change list item 4.
- *Defect:*
  - G-DTYPE checks the dtypes of parameters and buffers.
  - Autocast leaves float32 parameters in place while computing in lower precision. So does a reduced float32 matmul precision, such as `torch.set_float32_matmul_precision('medium')` or backend-specific reduced-precision reductions.
  - Either is mixed precision in the sense of his rule, and neither changes any tensor's dtype.
  - The only static test listed is "no float16 path".
- *Fix:*
  - At every training and scoring task start, G-DTYPE also records and refuses an enabled autocast (`torch.is_autocast_enabled()` for the device) and a float32 matmul precision other than "highest".
  - A static test refuses `autocast`, `.half()` and float16 casts on every registered path.

**R7. The class rule and its wording are not exact for every record G-CLASS must check.**
- (a) Class order. 1A's last bullet says the class of a derived record is "the weakest class among its inputs". The rule list puts DESCRIPTIVE first, and "weakest" is not ordered between EXPLORATORY and DESCRIPTIVE. If a descriptive input of a line (MONITORED DROP, COMPOSITION CONSTANT, a per-cluster table) counts as an input, a line label could be demoted to DESCRIPTIVE and printed without the exploratory wording.
- (b) Wording. The one exploratory wording ("RESTS ON n CLUSTERS OF EVALUATION e … ALL IN ONE BORDERLINE GROUP") is false for readings that are EXPLORATORY by direction but rest on item units. An example is a composition reading on F-para, the second-taught part when the procedure is taught first. G-CLASS requires the wording exactly.
- *Fix:* order the classes (CONFIRMATORY > EXPLORATORY > DESCRIPTIVE for rule 2's purpose, with descriptive flags not counted as inputs), and add a second wording for readings that are EXPLORATORY by direction on item units.

### NOTES

1. **State after draft 11's commit.** `HUMAN_LEAD_WORDS_19.md` (2026-11-30, 16:24, after `ea903fee` at 16:19) decides ADR-0033 choice 14: WikiText-2 is counted. That is H9 here (17.2 item 20; 12.1; 12.3 row 10). The same record authorises the fetch of set B (12.3 row 6; section 3 says "fetched nothing"). Update both.
2. **Composition cap for the facts-first draw.** The plan costs the block procedure first: 1.88 h, so a cap of 2 × 1.88 = 3.75 h. Facts first, the block costs 5.58 h, of which S-train alone is 4.17 h (`r11_cost_output.txt` [G]), so most of S-train would be skipped by its own cap. Say on which order the composition cap is computed once the order is drawn.
3. **Cost cases (13.3) and the summary's knife edge.** The figures reproduce, but three details are missing.
   - Between ×0.517 and about ×0.65 the rule picks Tier 3 at U = 2,000 with the block ([D]); the case table skips this.
   - Between +14.7 % and +22.4 % the block *returns* at U = 500. The summary's "at about 15 % the training length is halved" should add "and the block is kept up to about 22 %".
   - Tier 3 at U = 1,000 is admissible up to ×0.826 without the block and ×0.804 with it.
4. **4A.4, first bullet,** still describes a favourable composition reading ("kept the first while the second was acquired"). Draft 11 makes it unreachable: REACHES THE HAND-SET SWITCH needs HOLDS. If it were reached it would be a modularity statement of the kind his condition 5 rules out. Mark it unreachable and EXPLORATORY.
5. **Line D1 and one precision per comparison.**
   - Every *score* comparison is at one precision: H-fp32 is compared with D1-fp32, and each status is computed within one precision.
   - ADR-0033 section 5's "the same [precision] for every system" is already departed from for D1 and 0-fp32. That is within his "BF16 or wider", and 4.9 explains it.
   - Line D1's retention relation still compares H's status at bfloat16 with D1's at float32. The hybrid enters line D1 at float32 for gain and at bfloat16 for retention. The effect is now nil, because Rt cannot reach AHEAD or LEVEL.
   - Fix: label the relation "STATUSES AT DIFFERENT PRECISIONS", or score H-fp32 on the retention parts for line D1.
   - "Or wider" is otherwise well defined: bfloat16 and float32 share the 8-bit exponent, and float32 is wider in mantissa. Float16 is excluded by the lead's reading, the stricter one.
6. **Fingerprints and the rendering step.**
   - The salted hashes of template 13-grams carry no text.
   - With the salt, which the screen must hold, they allow membership tests of guessed 13-grams and nothing more. The banned builders are in the repository anyway, so nothing new about part B leaks, and no fingerprint enters teaching. "Salted" adds no secrecy, and the text should say so.
   - A 13-gram shared by half of 200 renderings can be instance content in a lineage with little variety. That leaks nothing to the models, and the subtraction step limits the effect on teaching.
   - Section 7 assigns no seed or stream label to the rendering step. Assign one inside 410001–419999.
7. **Indirect reads of part B.**
   - The 9.5 Rule uses "the upper bound of the 90 % interval of ADR-0033 choice 18 (b)" without "part A".
   - Section 5 uses "TEACHER AHEAD as M0 computes it" on part A.
   - If M0 delivers these pooled over A and B, P11-S1 must recompute them on part-A rows, which 6.2 says no P11-S1 choice does. G-PARTB rule 4 would refuse a pooled input, so the failure is safe.
   - Write "part A" in both places, and say what happens if M0 delivers them pooled.
8. **The confirmatory block has no family-wise statement.**
   - In Tier 4 it holds about 24 readings: ACQUIRED for 4 or 5 arm-precision pairs, 3 F-para relations, 4 RET-SEQ and 12 RET-BASE.
   - Per reading the error is controlled. Simulated false rates under the shared-item normal model:

     | Reading | False rate |
     |---|---|
     | ACQUIRED at γ_F | 0.016–0.022 |
     | AHEAD | 0.012–0.020 |
     | LEVEL | 0.018–0.025 |
     | HOLDS | 0.019–0.029 |
     | FAILS | 0.017–0.047 |
     | Arm R one-cell readings | exact at 0.05 |

   - Arm R's public RET-BASE HOLDS is near-certain by construction: retrieval rarely fires below θ (simulated 1.000 at d ≤ 0.03). Print the retrieval share beside it, as 4.6 provides.
   - Print a family-wise figure for the block, as 9.5 does for AHEAD.
9. **RET-SEQ on the facts may itself be underpowered** at ρ = 0.05 (B1's figures). The summary's item 2 should say so, as item 3 does for L1, K1 and K2.
10. **H10 recorded as "directed".** 17.1 records H10 (b) as directed. His words were "My preferred direction is H10(b), with conditions". Quote "preferred".
11. **Coverage of the decision record and of 17.2.**
    - Requirement 17's thirteen entries omit H2 and H5, which decide whether line D2 and a second order are read; H15, which decides what the screen removes; and H16 and H24.
    - The ban on lineages of clusters with no part (6B B1, 18.8 row 6) is flagged as the drafter's stricter choice but is not in 17.2.
    - Add them, or say why not.
12. **The dependence diagnostic's text contradicts its effect; one stale implementer item.**
    - The text printed when dependence is detected reads "READ AT THE STRICTEST COUNT, ONE GROUP, NO INTERVAL", while the reading and its interval are still printed and "no reading is removed". Reword it, for example: "THE INTERVAL SHOWN ASSUMES INDEPENDENCE, WHICH THE DIAGNOSTIC CONTRADICTS; UNDER THE STRICTEST COUNT NO INTERVAL EXISTS".
    - The implementer's list "Changes since draft 6", item 5 (12.2), still instructs float32 scoring of P-out. Mark it superseded.

## 3. The evidence classes, traced

**Is the rule mechanical and fixed before any score?** Mostly yes. DESCRIPTIVE is a closed list, EXPLORATORY is decided by the inputs, and the rest is CONFIRMATORY. The class is computed by code, the field is required, and G-CLASS refuses on write and on read. Three gaps remain: the class order (R7 a), the wording (R7 b) and the H21 dependency (R3).

**Can a reading that rests on a private part, on the procedure or on the untested independence assumption print as CONFIRMATORY?** I traced every reading of sections 9 and 10.
- EXPLORATORY by rule 2:
  - every reading on P-in: ACQUIRED, AHEAD, LEVEL, BEHIND, and arm R against arm 0;
  - RET-SEQ on P-in and the private RET-BASE part;
  - every retention status, G(C) and Rt(C);
  - every line and every summary row;
  - LOOK-UP SUFFICES (P) and the five-seed composition readings.
- DESCRIPTIVE: the monitored parts, the per-cluster tables, matched time, the shared clusters, the distance-restricted table, the descriptive arms and the one-seed composition readings.
- CONFIRMATORY:
  - ACQUIRED on F-para per arm, and H-fp32 against 0-fp32 on line D1;
  - the F-para relation per alternative;
  - RET-SEQ on F-para;
  - RET-BASE on L1, K1 and K2.
- None of the confirmatory readings rests on a private part, on P or on the independence of clusters. **The exceptions are the two dependencies the rule does not see:** the line flags and SELECTOR WEAK (B2), and RETENTION NOT CHALLENGED (R3).

**Is any favourable line label or summary reachable? No.** I enumerated the rules.
- No private retention part can read HOLDS (9.3), and every gated status needs the private part. So every status is INCONCLUSIVE or FAILS in every order and tier, including arm R's one-cell reading and the two-order tiers.
- Rt(C) is therefore BOTH FAIL or INCONCLUSIVE. On the reduced D2 line, 4.10 row 12 makes Rt INCONCLUSIVE whenever H's full status does not hold.
- In the 5 × 5 table of 10.3, the BOTH FAIL and INCONCLUSIVE columns give only these labels:
  - NEITHER RETAINS;
  - INCONCLUSIVE (RETENTION);
  - INCONCLUSIVE;
  - HYBRID BEHIND (GAIN), alone or with "NEITHER RETAINS" or "RETENTION INCONCLUSIVE";
  - HYBRID BEHIND (GAIN, part), with the same suffixes.
- So no HYBRID AHEAD, NO ADVANTAGE SHOWN, TRADE-OFF or HYBRID BEHIND (RETENTION) is reachable, and SELECTOR WEAK's override has nothing left to act on in the lines.
- Summary rules of 10.4:
  - Rule 5 needs every line free of INCONCLUSIVE and of any deficit. That leaves only NEITHER RETAINS on every line, which needs H's status FAILS, so rule 2 has already fired.
  - Rules 6 and 7 need HYBRID AHEAD.
  - Only rules 1 to 4 are reachable, as the drafter states. **Verified.**
- Favourable *relations and readings* remain reachable, as the text intends:
  - G(C) = AHEAD, EXPLORATORY, printed in the exploratory block with its wording;
  - the composition readings "against the switch, acquisition" and "against K", AHEAD or LEVEL, EXPLORATORY;
  - **the confirmatory "AHEAD on F-para"**, which is where B2 applies.

**Does each confirmatory reading deserve the name?** The figures are my recomputations (`r11_confirmatory_power_output.txt`), under the draft's shared-item model, with t(0.95, 4) = 2.13185 from my own integration. Error control holds at five seeds within the one order drawn, conditional on that order and on roughly normal seed effects; the every-cell conditions add slack.

| Confirmatory reading | Planned power | False-positive rate at the boundary | Deserves "confirmatory"? Underpowered? |
|---|---|---|---|
| ACQUIRED, facts (γ_F 0.20, cells > 0.10) | 0.8 at a true gain of about 0.25 (d 0.30; σ 0.015); about 0.26 to 0.27 at d 0.50 or σ 0.03. Arm R (one cell): 0.97 at 0.25 | 0.016–0.022 (arm R: 0.051, no slack) | **Yes**: item unit, error controlled. Not underpowered for true gains a few points above 0.25, which invented-fact learning should give if it works at all |
| H against C on F-para | AHEAD 0.758 at a lead of 0.04 and 0.925 at 0.05; LEVEL at 0: 0.889 (σ_diff 0.015). If σ_plan is per arm: 0.669, 0.854, 0.764 | AHEAD 0.012 (0.016); LEVEL at ±0.05: 0.018 (0.021) | **Yes**, error controlled. Adequately powered for AHEAD at a lead of 0.05 or more, and for LEVEL **only if σ_plan is the spread of the difference** (R4). Subject to B2 for arms A and D2 |
| RET-SEQ on facts (ρ 0.05), facts-first order only | 0.996 / 0.989 / 0.972 / 0.942 / 0.853 at d 0.03 / 0.10 / 0.15 / 0.20 / 0.30 (σ 0.015); 0.64–0.77 at σ 0.03; the target is 0.956 | false HOLDS 0.017–0.029; false FAILS 0.017–0.041 | **Yes**, error controlled. **Underpowered if d is about 0.18 or more, or if σ > 0.015.** The declaration that would have applied was deleted (B1). Subject to R3 |
| RET-BASE on L1, K1, K2 (δ_e 0.03) | 0.882 / 0.861 / 0.736 / 0.632 at d 0.01 / 0.03 / 0.10 / 0.15; cap 0.891; 0.35–0.41 at σ 0.03. FAILS power at a true change of −0.06: 0.64–0.96 (σ 0.015) | false HOLDS 0.019–0.029; false FAILS 0.019–0.047 | **Yes**, error controlled, and **underpowered**, as the draft labels it. An INCONCLUSIVE there is evidence neither of harm nor of its absence, as the draft says |

## 4. Other items of the brief, in short

- **His five conditions.**
  - (1) Sections 9.5 and 9.7, carried from the audit; my recomputation of the confirmatory figures agrees with it.
  - (2) Section 9.7, parts 2 to 5.
  - (3) Every margin and threshold is unchanged. I checked twenty-two by string against drafts 9 and 10, and every one is present in all three. One refusal, the declaration rule, was dropped (B1).
  - (4) Section 1A, 10.4, 10.5 and G-CLASS, with the gaps of B2, R3 and R7.
  - (5) The non-claims are in the summary, section 1, 6A, 16 and 1A, and in the fixed line ("capability parity … untested"; "HELD-OUT CLUSTERS: NOT SCORED IN THIS STUDY").
  - No label name now reads as parity or as an achievement, except the reachable confirmatory "AHEAD on F-para" without its caveats (B2) and the stale 4A.4 (note 4).
  - The one-page summary is accurate in every figure I checked. A reader who stops there is not misled, apart from notes 3 and 9 and the missing caveat of R3.
- **Thresholds against draft 9.**
  - Beyond the three named departures (H10 gain side; H10 retention side, drafted as declined; H22 (a)), the only weakening found is the deleted declaration sentence (B1).
  - Removing P-out removes a reading, not a threshold.
  - Removing R1 as a candidate under H13 (b) is neutral.
  - H11 (b) defines a word draft 9 left undefined, and it is listed.
  - The guards grow from 25 to 29 rows. None is loosened except G-POWER on P-in, which is named.
- **Held-out clusters (H14 (b)).**
  - No reading, cost line, guard exception or suffix of P-out survives. Its 17 mentions are history or change lists; 12.2's draft-6 item 5 should be marked superseded.
  - The teaching ban holds (B1 to B6, G-BAN).
  - G-PARTB is stricter: it refuses by content and refuses pooled records. As written it is too broad (R2).
  - The sealed-stage fingerprint process returns counts, and the rerun of the capacity gate is on part A only.
  - Pooled inputs could reach part B indirectly only by the route of note 7, where the guard refuses them.
- **Precision.**
  - His rule is implemented:
    - bfloat16 or float32 for every pretrained, memory, adapter and selector weight;
    - float32 training;
    - no autocast, and H24 for any validation of mixed precision;
    - no quantisation;
    - a frozen table per component;
    - G-DTYPE on the loaded tensors, with a refusal on mismatch.
  - Gaps: R6 (the dtype check cannot see autocast or matmul precision) and note 5 (line D1's retention compares statuses across precisions).
- **Cost.** Every figure of 13.1 to 13.5 and of 4A.3 reproduces from the stated rates to within 0.05 h (`r11_cost_output.txt`). Every rate is marked assumed; nothing is presented as measured.

  | Figure | Recomputed |
  |---|---|
  | Tier 4, U = 1,000 | 52.05 h; 53.92 h with the composition block |
  | Margins, draft 11 (draft 10) | +10.6 %, +14.7 %, +26.5 % (+1.9 %, +5.4 %, +15.3 %) |
  | Low case | 57.5 h at Tier 2, U = 1,000 |
  | Training ×1.45 | 58.43 h |
  | Training ×1.57 | 57.37 h without the block; 59.63 h with it |
  | Limits on the worked rate w | 1.15, 1.20 and 1.33 s |
  | Saving from not scoring the held-out clusters | 15,875 s = 4.41 h |
  | Facts first instead of procedure first | 7.59 h cheaper |
  | Before the freeze | 37 h (43 with D2); range 18 to 92 h |

  The text states that Decision 2 cannot be asked for before the measured rehearsals: in section 13, in section 14 (the Decision 2 row), in 17.3 and in 12.3 row 13.
- **Section 17.**
  - It is complete apart from R5 and notes 1 and 11.
  - Provisional items are recorded as provisional, and H14 is recorded as a lean.
  - The two stricter choices the drafter flags:
    - procedure retention when taught first never HOLDS: defensible, but his to decide (R5);
    - the ban on lineages of clusters with no part: defensible and costs little, but his to confirm (note 11).
- **Internal consistency.**
  - The 29 guard rows each appear in a phase of 11.2.
  - Requirements 1 to 18 are numbered in order, and the thirteen entries of requirement 17 match section 17.
  - The cross-references to 17.2 items 1, 3, 12, 15 and 16 are right.
  - "Family" survives only as a subcategory. No set A or draft-10 wording survives outside the history.
  - The "Not touched" claims of section 0 hold:
    - byte-identical: 4.1, 4.3 to 4.7, 6.3, 8.3, 8.4, 9.2, 9.6, 10.1, 18.1 to 18.7;
    - 4.10 changes in row 19 only;
    - 10.3 and 10.4 gain paragraphs, with their tables unchanged;
    - in section 11 only requirement 4 changes, and requirements 16 to 18 are added.
- **Facts recounted from M0's records** (`r11_facts_output.txt`). Every figure matches draft 11.

  | Fact | Recounted |
  |---|---|
  | Lineages: written / registered / not registered | 345 / 65 / 280 |
  | Part A, clusters/lineages (R1, R2, M1, C1) | 4/5, 8/9, 8/15, 13/17 |
  | Part B, clusters/lineages (R1, R2, M1, C1) | 1/1, 6/6, 6/8, 4/4 |
  | Registered part-A clusters | 29, all in the 57-cluster group; no registered part-B cluster in that group |
  | Registered part-B clusters | 14, in 12 groups |
  | Part-B clusters in the partition | 15 (the 15th is `C1.cellular_update`) |
  | Lineages of part-B clusters | 63 (19 registered) |
  | Lineages of clusters with no part | 151, of which 7 are tied to a part-B group |
  | Map | 99 borderline pairs, 80 edges, 92 clusters, 30 groups |
  | Direct edges among the 29 | 28, in components of 13, 6, 4, 2, 1, 1, 1, 1 |
  | Direct links within each evaluation's part A (R1, R2, M1, C1) | 0 of 6, 2 of 28, 4 of 28, 15 of 78 |

## 5. What M0 may do before the P11-S1 decisions are recorded (my reading of requirement 17 as written)

- **May:**
  - D0a, which is done;
  - D0b, the fetch of set B, now authorised by `_19`, with hashing and ledger rows;
  - the harness (I0-b), with tests on tiny random models;
  - G-gen, which is done;
  - the G-load steps that run no M0 item: loading, the dtype record from the loaded tensors, memory, and the template and token-id check on the fixed example.
  - The numerical check on "32 fixed prompts" and the batch sizing at "the longest admitted prompt" are allowed only if those prompts are not M0 items, which ADR-0033 does not say.
  - G-load also waits for the precision addendum (`_19`).
- **May not:**
  - the G-load repeat identity gate (64 tuning items, twice per model and mode);
  - R1 (tuning and format choice) and everything after it, up to and including the measurement.
- **Caveat:** the check that enforces this sees only committed, unrewritten records (R1). Until it is anchored, the order rests on the coordinating lead's hold.

## 6. Files in this folder

- Scripts:
  - `r11_confirmatory_power.py`: power and false-positive rates of the confirmatory readings, and the F-para options;
  - `r11_cost.py`: sections 13 and 4A.3, the precedence at uniform factors, and the single causes;
  - `r11_facts.py`: counts from M0's records;
  - `r11_section_diff.py`: section-by-section comparison, with the numbers removed.
- Outputs: `r11_confirmatory_power_output.txt`, `r11_cost_output.txt`, `r11_facts_output.txt`, `r11_section_diff_10_11.txt`, `r11_section_diff_9_11.txt`.
- Inputs, copied verbatim: `draft9_57150230.md.txt`, `draft10_ec6cd9ae.md.txt`, `draft11_ea903fee.md.txt`, `addendum_2c944302.md.txt`, `draft10_to_draft11.diff`, `draft10_to_draft11.worddiff`.
- Checksums: `SHA256SUMS.txt`.

Reviewer model: Claude Opus 5.5 (`claude-opus-5-5`), from session metadata. `Astra review: NOT_PERFORMED`. This review is not a validation and not an approval. It calls no result a success; none exists.
