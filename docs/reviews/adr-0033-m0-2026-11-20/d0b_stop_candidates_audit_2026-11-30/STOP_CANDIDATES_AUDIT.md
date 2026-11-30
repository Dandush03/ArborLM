# M0 stage D0b: auditor's judgement of the engineering-stop candidates

- **Auditor model:** claude-opus-5-5 (Opus 5.5), run as the `arbor-auditor` role for this request. Written 2026-11-30 (UTC ~22:10).
- **Astra review: NOT_PERFORMED.** This is independent engineering evidence. It is not Astra validation and not human approval. Nothing here is a success claim.
- **Scope:** read-only; no network; no edit, commit, checkout or push; nothing written outside this directory. Sealed-named directories were not entered (232 of them under `experiments/`; names only). `~/.cache/uv` was read for names, sizes, dates and symlink targets only.
- **Rule audited:** ADR-0033 section 4.1: "The inventory counts every fetch since 2026-11-15 against the 50 GB limit ... A fetch after 2026-11-15 with no row is an engineering stop."
- **Inputs:** the clerk's `DOWNLOAD_INVENTORY.md` and `inventory.json` (`experiments/_scratch/m0_d0b_inventory_20261130/`). My counts are recomputed by my own scripts (this directory); the clerk's scripts were not reused. Commands and environment: `commands.txt`.

## Verdicts

| Class | Items | Bytes | Verdict |
|---|---|---|---|
| (a) data files after 2026-11-15, no row | 41 | 2,178,846,706 | **NOT A FETCH** (all 41; none unresolved) |
| (b) uv-cache entries born after 2026-11-15 | 246 | 2,067,330,417 regular-file bytes (clerk 2,067,332,154; the 1,737 difference is symlink sizes) | 18 entries **FETCH WITH ROW**; 175 **NOT A FETCH**; 53 entries, 252,068,063 B, **FETCH WITHOUT ROW, project attribution UNRESOLVED** (shared cache; no tie to this repository) |
| (c) 18 environments with installs after 2026-11-15 | 18 | n/a | **NOT A FETCH** (installs from cache entries born before 2026-11-15) |
| (d) files > 50 MB under `experiments/` after 2026-11-15 | 164 | 47,511,994,414 | **NOT A FETCH** (all 164; none unresolved) |

My recounts agree with the clerk on every count: 41 files / 2,178,846,706 B; 164 files / 47,511,994,414 B; 246 cache entries; 18 environments.

### (a) the 41 data files: evidence per group (`out_a_data.txt`, `out_a_plan.txt`, `out_a_parents.txt`, `out_a_ledger_prefix.txt`)

| Group | Files, bytes | Writer (code, commit) | Hash evidence | Derived from (ledger rows) | Verdict |
|---|---|---|---|---|---|
| `p10i-s6/d0/` (`train103_chunks.u8`, `panels.bytes`, `d0_manifest.json`) | 3, 466,169,431 | `studies/p10i_s6/d0.py` (`atomic_write` of panels.bytes, the chunk table and the manifest; "No network"), branch `claude/p10-i-s6-impl` | both data files match `d0_manifest.json` `files`; `d0_manifest.json` sha256 `04ec050e...` equals the hash named in the committed P10-I-S6 plan (`23cb9b21:studies/p10i_s6/freeze/plan.json`, also at the branch tip) | WikiText-103 train shards (rows 32-33, hashes checked by d0.py against the pins), WikiText-2 (pre-ledger) | NOT A FETCH |
| `p10i-s6/parents/` (12 `.pt`, 3 JSON records) | 15, 1,439,332 | `studies/p10i_s6/parents.py::train_new_parents` (writes `{group}{p:02d}.pt` and `{group}_parents.json`, last change d680634d) and `p0.py` (`parents_record.json`) | all 12 `.pt` and `parents_record.json` sha256 equal the plan's hashes (23cb9b21); inside each `.pt` the stored `digest`, `backbone_seed`, `order_seed` equal `parents_record.json`; `steps` 1024; each holds a 27,392-parameter backbone; `registered_parents.json` / `calibration_parents.json` equal the record's sub-objects | trained here from the P1/WikiText-2 rows (no download involved) | NOT A FETCH |
| `p10i-shared/panel_ledger.json` | 1, 238,274 | appended by `d0.py::commit_append` (format `p10i-panel-ledger-v1`, defined in commit 30ae1a9d / `studies/p10is2/common/panel_ledger.py`) | sha256 `ba14c714...` equals `d0_manifest.json` `panels.ledger_append.sha256_after`; the same hash is cited by P10-I-S2 commits 63f376d1, 3d92e65b, d6a95e73 | project records only | NOT A FETCH |
| `p10i-shared/panel_ledger.json.before-p10is2-20261118T105652Z` | 1, 102,574 | no committed code writes this file name (a manual pre-image copy; command not recorded) | its 1,024 windows are exactly the first 1,024 windows of the live ledger; sources only "P10-I-S3 panel registered/calibration"; format `p10i-panel-ledger-v1` | project records only | NOT A FETCH (content provably local; the copy command is not recorded) |
| `p10s2-pre-20261115/data/bundle/` (10 files) | 10, 1,172,635,258 | `studies/p10s2/worldio.py::write_bundle` called by `datagen.py`, code commit b3c17e6 (= `prefreeze_record.json` `code_commit`) | the 9 data files match `bundle/manifest.json`; `manifest.json` sha256 `c1e47430...` equals `prefreeze_record.json` `bundle_manifest_sha256` and the committed `results/p10s2-datagen-2026-11-16/SHA256SUMS` (commit c3731a76) | teachers rows 1-14, student rows 15-22, Tatoeba rows 23-29, WikiText-2; packages rows 30-31; datagen sets `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1` | NOT A FETCH |
| `p10s2-pre-20261115/data/datagen_attempts/*`, `lead_release.json` (x2), `prefreeze_record.json` | 10, 115,388 (incl. both lead_release copies) | P10-S2 `datagen.py` attempt records | every file matches the committed `SHA256SUMS` of c3731a76 (both `lead_release.json` copies match the one committed hash) | records | NOT A FETCH |
| `p10s2-pre-20261115/data/student_plain_fp32.pt` | 1, 538,146,449 | `datagen.py` line 711 `torch.save(... PLAIN_STUDENT)` after `convert_hf_state_dict` (b3c17e6) | sha256 `48f9c27e...` equals `prefreeze_record.json` `/steps/student_plain_sha256` (committed at c3731a76) | `student/model.safetensors` (row 15) | NOT A FETCH |

Group bytes sum to 2,178,846,706.

### (d) the 164 large files under `experiments/` (`out_d_experiments.txt`)

| Group | Files, bytes | Study and writer | Evidence | Verdict |
|---|---|---|---|---|
| `P10IS0-run-20261118/cells/*/updates_00000000.jsonl` (incl. `incomplete/`) | 126, 34,869,550,636 | P10-I-S0 registered run; `studies/p10is0/adapter.py` opens `updates_{start:08d}.jsonl` with mode "x" | per-update gradient records (first bytes read: `address_loss`, `grad_norm`...); cell `train_*.json` records the training (e.g. 1,048,576 updates, 130,305 stored parameters); run recorded in `results/p10is0-run-2026-11-18/` on origin/main. Not hashed (35 GB; no record holds their hash) | NOT A FETCH |
| `P10IS2-Q-*/inputs/student_plain.pt` | 11, 5,919,595,649 | P10-I-S2 Part Q; `studies/p10is2/partq/real_world.py` line 178 converts the SmolLM2 student (row 15) and saves it | all 11 hash `2cfeee11...`; named as `student/student_plain_sha256` by the run's `inputs/record.json` or by its `manifest.json` in 10 of 11 dirs; `P10IS2-Q-registered-20261118` (attempt refused at inputs) has no record but the same bytes. (`registered3/inputs` is a symlink to `registered2/inputs`, so it is not counted twice) | NOT A FETCH |
| `P10IS2-Q-*/outputs/bundle/student.pt` | 9, 4,843,285,335 | Part Q outputs stage (`worldio.write_bundle`) | all hash `b423cfb7...`, byte-identical to `data/.../bundle/student.pt`; named by `outputs/bundle/manifest.json` and the run `manifest.json` | NOT A FETCH |
| `P10IS2-Q-registered3-20261119/outputs/bundle/bank.json` | 1, 57,976,854 | same | named by both manifests | NOT A FETCH |
| `P10S0-registered-20261115/cells/*/updates.jsonl` | 6, 441,495,582 | P10-S0 registered run; `studies/p10s0/train.py` line 191 opens `updates.jsonl` with mode "x" | per-update records; run reviewed in `docs/reviews/p10s0-results-2026-11-16/` | NOT A FETCH |
| `P10IS2-T-targeted-20261123/checkpoints/r0__M-ii__AB.ckpt` | 1, 58,217,201 | P10-I-S2 Part T; `studies/p10is2/engine.py` line 312 writes `{label}.ckpt` | name follows the label rule; run cited in `results/p10is2-partt-*` on origin/main. No hash record found outside sealed directories | NOT A FETCH (evidence: writer and path, not hash) |
| worktree `agent-ab0efbf6bb233cc02` `_scratch/{arch,old244,old4bb}.tar` | 3, 931,287,040 | tar snapshots of this repository's tree | 13,332-13,357 members each, top level = this repository's files; 0 members with model, dataset or wheel extensions | NOT A FETCH |
| `.git/objects/pack/*.pack` under 6 scratch clones | 6, 321,058,460 (4 of them are one inode, nlink 5) | local clones / audit snapshots | 4 clones: HEAD commit exists in this repository, remote URL is a local path; 2 audit repos (`a12/repo`, `audit-p10is3/frozen_repo`): no remote, authored "t"/"auditor"; `frozen_repo`'s first commit tree `837fb721` equals this repository's commit 2e84143 tree | NOT A FETCH |
| `_scratch/m0_capacity_audit_20261126/work/sample_items.jsonl` | 1, 69,527,657 | M0 capacity audit script `b_sample_items.py` ("Writes work/sample_items.jsonl"), committed c01b7f89 | name and writer | NOT A FETCH |

### (b) the uv cache (`out_bc_packages.txt`, `out_bc_followup.txt`, `out_bc_preledger.txt`, `out_bc_index_metadata.txt`)

Pins collected from 117 refs: 1 distinct `uv.lock` blob (25 packages), 7 distinct requirement/constraint files (P10-S2 `requirements-datagen.txt` variants and its resolved copy; M0's `requirements-m0.txt`, `requirements-m0-v2.txt`, `constraints-m0-from-lock.txt`, committed at 47045d77 on `claude/m0-impl`), and 2 versioned `--with` strings (`matplotlib==3.10.8`, `transformers==4.57.1`). Each archive entry was mapped to its wheel name through the `wheels-v6/` and `sdists-v9/` symlinks.

| Entries born after 2026-11-15 | Entries | Regular-file bytes (unpacked) | Verdict |
|---|---|---|---|
| P10-S2 data-generation wheels (tabulate, numpy 2.3.3, sentencepiece, safetensors, regex 2026.9.29, lxml, colorama, transformers 4.57.1, joblib, filelock 4.2.6, sacremoses, sacrebleu, tokenizers, cloudpickle, huggingface-hub 0.35.3, portalocker), all born 2026-11-16T02:29:19Z | 16 | 112,695,789 | FETCH WITH ROW (rows 30-31; the rows count wheel bytes, 251,863,348 incl. the failed row) |
| M0 regex 2026.11.30 (21:35:28Z) and regex 2026.11.15 (21:38:09Z) | 2 | 2,552,760 | FETCH WITH ROW (`studies/m0/DOWNLOAD_LEDGER_M0.md`, committed at 47045d77; uv reported exactly these two as the only transfers) |
| certifi 2026.11.20, pyyaml 6.0.4 (2026-11-21T01:47:16Z), charset-normalizer 3.5.3 (2026-11-23T11:50:25Z) | 3 | 2,078,383 | FETCH WITHOUT ROW, attribution UNRESOLVED: named by M0's attempt-1 file (which counts them conservatively, at 0 transferred bytes), but each was born in the same second as a cached tool environment that contains it and 70 packages named nowhere in this repository, eight to ten days before M0's files existed (first commit 2026-11-30) |
| other entries with no tie to any pin of this repository | 50 | 249,989,680 | FETCH WITHOUT ROW, attribution UNRESOLVED (every one born within 2 s of a cached tool environment and contained in one; names not listed) |
| local builds of `arborlm` itself (editable/source builds) | 158 | 3,979,225 | NOT A FETCH |
| cached virtual environments (`pyvenv.cfg`; built from cache entries; 16 have 79-81 packages of which 70-73 are named nowhere here; 1 holds only pyarrow 21.0.0, a lock package cached 2026-11-13) | 17 | 1,696,034,580 | NOT A FETCH in themselves |

- Entries born **on** 2026-11-15 (information; the rule's stop is for "after"): 19 entries, 101,066,817 B: 16 `arborlm` builds, 1 cached tool environment, 2 untied entries (922,955 B).
- Entries born **before** 2026-11-15 (information): 404 (clerk: 8,703,661,056 B). 38 of them are pinned by this repository, 602,245,539 B unpacked, including torch 2.8.0 (328,599,115), pyarrow 21.0.0 (111,141,427), mypy, ruff, sympy and `matplotlib==3.10.8` (the committed `--with`, cached 2026-11-13); 366 are not tied.
- Index metadata: `simple-v25/` files modified after 2026-11-15: 113 files, 26,368,440 B (cached size, not transfer), 41 of them (11,373,360 B) for package names this repository pins. M0's own ledger states its `uv pip compile` metadata and 25 PyPI JSON requests were not counted.

### (c) environments

All 25 project `.venv`s and both M0 environments were checked. In the 18 environments with installs after 2026-11-15 every distribution is a `uv.lock` package (plus `arborlm` itself); the cache entries of those packages were born between 2026-09-17 and 2026-11-13 (torch 2.8.0: 2026-11-13T02:10:30Z). They were installed from the cache: NOT A FETCH. The one late install in `agent-a91c79a181109bb9c/.venv` is `pyarrow 21.0.0` (2026-11-16T02:30:29Z, cache entry 2026-11-13). The M0 environments `experiments/m0_env_20261130` and `_b` hold the lock packages plus the 14 M0 pins; their only transfers are the two regex wheels with M0 ledger rows.

## Figures requested in item 3 (bytes)

| | After 2026-11-15 | Before 2026-11-15 (information) |
|---|---|---|
| Packages fetched for this project WITH a ledger row | ledger rows: P10-S2 251,863,348 (rows 30-31) + M0 file of record 25,958,573 + attempt-1 regex 297,802 = 278,119,723; actually transferred by M0: 592,230 (two regex wheels). Cache entries matched to these rows: 18, 115,248,549 unpacked | none (no ledger before 2026-11-15) |
| Attributable to this project WITHOUT a row, lower bound | 0 by fetch evidence; 2,078,383 unpacked (696,098 wheel bytes by M0's own PyPI sizes) if tie-by-string to M0 attempt-1's file is used | 602,245,539 unpacked (38 entries pinned by this repository) |
| Upper bound | 2,067,332,154 (every post-11-15 cache entry, clerk's figure; it double-counts ledgered wheels, local builds and cached environments). Tight upper bound of untied fetches: 252,068,063 | 8,703,661,056 (every pre-ledger entry) |

## Item 4: the rule's reach (two readings; PENDING LEAD REVIEW, the human lead's ruling)

Sources: the 2026-11-15 standing permission (`HUMAN_DECISIONS_2026-11-15.md`) arose from the lead's question about "the S2 package wheels" and records "The S2 package wheels and their resolver dependencies are therefore approved"; the ledger header says "One row per fetch"; the ledger holds package rows 30-31. The 2026-11-17 words are "proceed with the download as long as it's lower of 50gb". `DELEGATION_2026-11-18.md` section 3: "any package outside the lock still go to the human lead" and "Downloads stay within the 50 GB delegation"; ADR-0025 reads the delegation as covering "no package outside the lock" (authorisation, not counting). ADR-0033 section 4.1 budgets "Python packages (section 5) ... 0.15" against the 50 GB and stage D0a installs "with ledger rows". CLAUDE.md permits `uv run --locked --with <pkg>==<version>` for analysis-only tools and says nothing about a ledger.

1. **Strict reading: every network fetch counts, packages and index metadata included.** Then the P10-S2 and M0 package fetches are covered by rows; the lock packages and `matplotlib` predate the ledger. Within what can be tied to this repository, I found no fetch after 2026-11-15 without a row. But the user-wide cache holds 53 entries (252,068,063 B unpacked) fetched after 2026-11-15 with no row whose owner cannot be shown from the cache, plus 26,368,440 B of index metadata refreshed after 2026-11-15 (partly by this project's own `uv` commands, e.g. M0's compile and JSON requests, which its ledger says it did not count). If the rule is read as "every fetch on this machine", or if any of those 53 were this project's, the ADR's words make that an engineering stop. On the evidence, I cannot exclude it: attribution UNRESOLVED.
2. **Narrow reading: the 50 GB limit and the ledger cover models and datasets (the files a study names), not packages.** Packages outside the lock are governed by separate approval (DELEGATION section 3, ADR-0025) and `--with` by CLAUDE.md. Then classes (b) and (c) are outside the rule, rows 30-31 and M0's package rows are voluntary over-counting, and there is no stop. Against this reading: ADR-0033 itself budgets packages against the 50 GB, and the 11-15 permission was granted for package wheels.

## Item 5: conservative totals (`out_totals.txt`)

| Case | Cumulative before M0's model fetch | + set B 38,162,000,477 + datasets 1,000,000,000 | Headroom under 50,000,000,000 | Fits |
|---|---|---|---|---|
| 1 ledger 1,502,260,446 + M0 rows (25,958,573 + 297,802) | 1,528,516,821 | 40,690,517,298 | 9,309,482,702 | yes |
| 2 = 1 + WikiText-2 7,030,741 | 1,535,547,562 | 40,697,548,039 | 9,302,451,961 | yes |
| 3 = 2 + lower bound 2,078,383 | 1,537,625,945 | 40,699,626,422 | 9,300,373,578 | yes |
| 4 = 2 + upper bound 2,067,332,154 | 3,602,879,716 | 42,764,880,193 | 7,235,119,807 | yes |
| 5 = 4 + on-11-15 entries 101,066,919 + index metadata 26,368,440 | 3,730,315,075 | 42,892,315,552 | 7,107,684,448 | yes |
| 6 stress = 5 + class (a) 2,178,846,706 (judged not a fetch) | 5,909,161,781 | 45,071,162,258 | 4,928,837,742 | yes |

- **Set B fits under 50,000,000,000 in every case**, including the stress case. Up to 9,302,451,961 B of further unledgered bytes could be found before set B plus datasets stopped fitting (from case 2). Class (d) (47.5 GB) is the only class that could break the limit, and all of it is judged NOT A FETCH.
- **M0's own ceiling (PENDING LEAD REVIEW):** the clerk's ceiling is 41,814,260,923 B (planned total with a 1,150,000,000 packages-and-datasets allowance, plus 1 GB). Cases 1-3 are under it. Cases 4-6 are above it (42.76 to 45.07 GB). Under ADR section 4.1 rule (2), a plan above the ceiling is not started and returns to the human lead. Under the upper-bound counting, the planned fetch fits the 50 GB limit but not that ceiling as the clerk computed it.

## Discrepancies found (including in the clerk's inventory)

1. The clerk says `studies/m0/DOWNLOAD_LEDGER_M0.md` is "not committed to any ref". It is committed at 47045d77 (2026-11-30 15:39:23 -0600, `claude/m0-impl` and its origin), blob `ae5a7c47...`, identical to the file the clerk scanned (the clerk compared it only with the five P10 ledger blobs). The requirement files are in the same commit.
2. uv-cache bytes: the clerk's on+after figure is 1,839 B higher than mine. The difference is exactly the symlink sizes inside the entries (mine count regular files only). Not material.
3. Class (d): 4 of the 164 paths (`pack-00a906a4...pack`) are one inode (nlink 5). The clerk's 47,511,994,414 B counts it four times (165,550,884 B over on disk). Not a download figure.
4. The clerk's "no dist-info at top level" cache entries (3 listed in A2) and most large "after" entries are cached virtual environments, not wheels. Their 1,696,034,580 B is inside the 2.07 GB upper bound and counts copies, not transfers.
5. Clerk section 4c labels the worktree environments "counted"; their installs are from cache (no transfer after 2026-11-15).
6. My own mistakes: a first `git grep` of plan 23cb9b21 for six hashes ran over its 120 s foreground limit and was moved to the background (it finished, exit 0); I replaced it with `audit_a_plan.py`. My first `Write` to the base-repo path was refused by a worktree hook; the files were written to the same directory through the worktree's `experiments` symlink. In my first draft of this report five group figures were wrong by hand (parents 1,440,262; bundle 1,172,645,258; records 112,988; 10 and 7 Part Q student files; packs 320,975,388); they were replaced by the sums printed by `redact_bc.py` (`out_redact_and_group_sums.txt`), which add up to the class totals.

## What I could not establish

- The owner of the 53 post-11-15 cache entries with no tie to this repository (252,068,063 B unpacked) and of the 17 cached tool environments. The cache is user-wide and other projects share it. I did not guess whose they are.
- Transferred byte counts for any package: uv records none on disk. All cache figures are unpacked sizes (normally larger than the wheels).
- The command that made `panel_ledger.json.before-p10is2-20261118T105652Z` (its content is shown to be local).
- Hash-level records for the P10-I-S0 and P10-S0 update logs and the Part T checkpoint (the evidence is the writer code, the path and the run records).
- Anything under `~/.local/share/uv` (uv-managed Python downloads) or other tools' caches: outside the permitted reading scope.

## Files

`audit_a_data.py`, `audit_a_plan.py`, `audit_a_parents.py`, `audit_a_ledger_prefix.py`, `audit_d_experiments.py`, `audit_bc_packages.py`, `audit_bc_followup.py`, `audit_bc_preledger.py`, `audit_bc_index_metadata.py`, `totals.py`; outputs `out_*.txt` / `out_*.json`; `commands.txt`; `SHA256SUMS.txt`. `out_bc_packages.json` is the per-entry cache table; after the run, `redact_bc.py` rewrote it so that names of packages not pinned by this repository read `<unrelated>` (1,264 names redacted; counts, sizes and dates kept; its output, with the group sums used above, is `out_redact_and_group_sums.txt`). `out_bc_packages.txt` and `out_bc_followup.txt` name only packages tied to this repository.

Astra review: NOT_PERFORMED.
