# M0 stage D0b: download inventory (clerk, read-only)

- **Generated:** 2026-11-30T21:45:14Z (UTC). Local time of the run: 2026-11-30 15:52:28 CST -0600.
- **Model run:** claude-haiku-5-5 (Haiku 5.5), run directly by the assistant for this request. No subagent was launched; the request asked for the clerk's inventory.
- **Astra review:** NOT_PERFORMED
- **Repository:** `/Users/daniellaloush/dandush03/ArborLM`, read through `git -C`. Session worktree: `.claude/worktrees/arborlm-consolidation-experiment-2b31c1`.
- **Scope:** no fetch, no network, no checkout, merge, commit, edit or delete. Writes only to `experiments/_scratch/m0_d0b_inventory_20261130/`. Sealed-named paths appear by path and size only; no sealed file was opened or hashed.
- **Files in this directory:** `DOWNLOAD_INVENTORY.md` (this file), `inventory.json` (machine-readable), `inventory_d0b.py` and `render_md.py` (the scripts), `commands.txt`, `SHA256SUMS.txt` (hashes of this directory's files and of every file under `data/`), `refs.txt`, `ledger_candidates_raw.txt`, `download_ledger_refs.txt`, `data_files_raw.txt`, and `ledger_blob_*.md` (the five distinct ledger contents, dumped from git).
## Summary

- **Inventoried total: 1,502,260,446 bytes** (every ledger row dated 2026-11-15 or later, union of all ledgers, each row once: 33 rows, one of them failed). It is held by the ledger blob `11560e165eeabb675fd163b41d6d1363f30463ff`, the copy carried by `origin/main` (tip d69412ce, 2026-11-30) and by `claude/p10-i-s6-impl` (d6a95e73). The ledger's last running total is the same figure, 1,502,260,446.
- **Largest ledger total:** 1,502,260,446 bytes (blob `11560e165eeabb675fd163b41d6d1363f30463ff`). The ADR's "main" copy, 1,188,183,868 bytes, is the same file as at origin/main commit d6957b72 (history, 2026-11-15); it is no longer the tip. It is carried by 60 ref tips; none of them is `main`.
- **Rows missing from the 1,188,183,868 copy:** 2 rows, both dated 2026-11-19 (WikiText-103 train shards, 156,987,808 and 157,088,770 bytes; total 314,076,578, the ADR's stated gap).
- **Local branch `main` (2f629a36) has no download ledger.** `origin/main` does.
- **With and without WikiText-2:** 1,502,260,446 bytes without (7,030,741 with, 1,509,291,187 total). **Headroom under 50,000,000,000:** 48,497,739,554 without WikiText-2, 48,490,708,813 with it.
- **M0 planned cumulative total:** 40,814,260,923 bytes (model set B 38,162,000,477 and allowance 1,150,000,000 added to the inventoried total); **M0 ceiling** (planned total + 1,000,000,000): **41,814,260,923 bytes** without WikiText-2, 41,821,291,664 with it.
- **Files with no ledger row:** non-package files on disk: 47 (main copy); 5 dated before 2026-11-15 (WikiText-2 only), 1 on 2026-11-15, 41 after 2026-11-15 (section 6). Package-tree files (4270) have no per-file row and are covered at install level by ledger row 31 (the 2026-11-16 install).
- **ENGINEERING STOP CANDIDATES** (section 6): (a) 41 non-package files dated after 2026-11-15 with no row, 2,178,846,706 bytes; (b) 246 uv-cache entries born after 2026-11-15 (apparent 2,067,332,154 bytes, not project-specific); (c) 18 counted environments with dist-info installed after 2026-11-15; (d) 164 files over 50 MB under experiments/ dated after 2026-11-15 (47,511,994,414 bytes), whose paths name run outputs. None is judged. Each one needs the human lead's decision.
- **In progress, not counted:** `studies/m0/DOWNLOAD_LEDGER_M0.md` in worktree `agent-a0c9d741ea96ce52f` (20,100 bytes at scan time; an earlier listing at 15:35 CST showed 10,993 bytes, so it was still being written; not committed to any ref), and `experiments/m0_env_20261130/` (born 2026-11-30 15:34:47 CST; the worktree `experiments/` is a symlink to the base repo's, so it is the same directory).
- **Worktree data copy:** 4323 files exist in both `data/` and the worktree copy `.claude/worktrees/agent-a91c79a181109bb9c/data/`; all 4323 pairs have identical SHA-256. They are separate files (no hardlinks), so they take disk space but are not new fetches.
- **Astra review: NOT_PERFORMED.**

## 1. Download ledgers on every ref

Search: every ref from `git for-each-ref`, `git ls-tree -r` over each ref for names containing `LEDGER` or `ledger`. The download ledger is `docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md` (all other ledger-named files are run, cost or panel ledgers, not download ledgers). Distinct contents by blob hash: 5 (four with rows and one placeholder with none).

### 1a. Distinct ledger contents

| Blob (git) | File bytes | Rows | Sum of row bytes = final running total | Tip refs carrying it | Tip refs (first six) | Carried by commits on origin/main history |
|---|---|---|---|---|---|---|
| 11560e165e... | 10,586 | 33 | 1,502,260,446 | 22 | local:claude/m0-impl, local:claude/p10-i-s1-impl, local:claude/p10-i-s2-d0, local:claude/p10-i-s2-d1, local:claude/p10-i-s2-impl, local:claude/p10-i-s6-impl, ... (+16 more) | aa41a62e |
| fa2f58f701... | 9,606 | 31 | 1,188,183,868 | 60 | local:claude/changelog-18, local:claude/changelog-2026-11-20, local:claude/delegation-next-phase, local:claude/m0-i0a-audit, local:claude/m0-spec, local:claude/model-level-requirements, ... (+54 more) | d6957b72 |
| a09f4625e2... | 9,394 | 30 | 1,062,001,736 | 0 | none (no ref tip carries it) | e4c07329 |
| a6b93ff626... | 9,185 | 29 | 936,320,520 | 0 | none (no ref tip carries it) | 1b07fe6f |
| af5ae27734... | 526 | 0 | 0 | 9 | local:claude/concept-diagram, local:claude/p10-design, local:claude/p10-s0, local:claude/p10-s2-fix-A, local:claude/p10-s2-fix-B, local:claude/p10-s2-fix-C, ... (+3 more) | 14f6e829 |

Ledger totals agree with their own running-total column in every blob (no inconsistencies recorded). The blob `af5ae277` (526 bytes) is the placeholder "nothing has been downloaded" file.

### 1b. The 33 rows of the largest ledger, and which copies carry each row

Row 1 to 33 are the rows of blob `11560e165eeabb675fd163b41d6d1363f30463ff`. "In 1,188,183,868 copy" is the ADR's "main" copy (blob `fa2f58f701`).

| Row | Date (UTC) | Study | Item (ledger "What") | Bytes | Status | Running total | In 1,188,183,868 copy | In 1,062,001,736 copy | In 936,320,520 copy | Data copy and hash check |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2026-11-15 | P10-S2 | teacher_a/pytorch_model.bin | 297,928,209 | completed | 297,928,209 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 2 | 2026-11-15 | P10-S2 | teacher_a/config.json | 1,335 | completed | 297,929,544 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 3 | 2026-11-15 | P10-S2 | teacher_a/generation_config.json | 293 | completed | 297,929,837 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 4 | 2026-11-15 | P10-S2 | teacher_a/source.spm | 768,489 | completed | 298,698,326 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 5 | 2026-11-15 | P10-S2 | teacher_a/target.spm | 796,845 | completed | 299,495,171 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 6 | 2026-11-15 | P10-S2 | teacher_a/vocab.json | 1,273,232 | completed | 300,768,403 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 7 | 2026-11-15 | P10-S2 | teacher_a/tokenizer_config.json | 42 | completed | 300,768,445 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 8 | 2026-11-15 | P10-S2 | teacher_b/pytorch_model.bin | 300,827,685 | completed | 601,596,130 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 9 | 2026-11-15 | P10-S2 | teacher_b/config.json | 1,416 | completed | 601,597,546 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 10 | 2026-11-15 | P10-S2 | teacher_b/generation_config.json | 293 | completed | 601,597,839 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 11 | 2026-11-15 | P10-S2 | teacher_b/source.spm | 778,395 | completed | 602,376,234 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 12 | 2026-11-15 | P10-S2 | teacher_b/target.spm | 802,397 | completed | 603,178,631 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 13 | 2026-11-15 | P10-S2 | teacher_b/vocab.json | 1,339,166 | completed | 604,517,797 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 14 | 2026-11-15 | P10-S2 | teacher_b/tokenizer_config.json | 42 | completed | 604,517,839 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 15 | 2026-11-15 | P10-S2 | student/model.safetensors | 269,060,552 | completed | 873,578,391 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 16 | 2026-11-15 | P10-S2 | student/config.json | 704 | completed | 873,579,095 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 17 | 2026-11-15 | P10-S2 | student/generation_config.json | 111 | completed | 873,579,206 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 18 | 2026-11-15 | P10-S2 | student/tokenizer.json | 2,104,556 | completed | 875,683,762 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 19 | 2026-11-15 | P10-S2 | student/tokenizer_config.json | 3,658 | completed | 875,687,420 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 20 | 2026-11-15 | P10-S2 | student/vocab.json | 800,662 | completed | 876,488,082 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 21 | 2026-11-15 | P10-S2 | student/merges.txt | 466,391 | completed | 876,954,473 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 22 | 2026-11-15 | P10-S2 | student/special_tokens_map.json | 831 | completed | 876,955,304 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 23 | 2026-11-15 | P10-S2 | tatoeba/eng_sentences.tsv.bz2 | 24,947,715 | completed | 901,903,019 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 24 | 2026-11-15 | P10-S2 | tatoeba/deu_sentences.tsv.bz2 | 12,144,786 | completed | 914,047,805 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 25 | 2026-11-15 | P10-S2 | tatoeba/fra_sentences.tsv.bz2 | 9,805,546 | completed | 923,853,351 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 26 | 2026-11-15 | P10-S2 | tatoeba/eng_deu_links.tsv.bz2 | 3,557,634 | completed | 927,410,985 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 27 | 2026-11-15 | P10-S2 | tatoeba/eng_fra_links.tsv.bz2 | 2,679,128 | completed | 930,090,113 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 28 | 2026-11-15 | P10-S2 | tatoeba/deu_eng_links.tsv.bz2 | 3,552,331 | completed | 933,642,444 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 29 | 2026-11-15 | P10-S2 | tatoeba/fra_eng_links.tsv.bz2 | 2,678,076 | completed | 936,320,520 | yes | yes | yes | main (sha ok); worktree (sha ok) |
| 30 | 2026-11-16 | P10-S2 | data-generation packages (hash-pinned wheels, uv pip install --require | 125,681,216 | failed | 1,062,001,736 | yes | yes | no | no per-file copy (package install level) |
| 31 | 2026-11-16 | P10-S2 | data-generation packages (hash-pinned wheels, uv pip install --require | 126,182,132 | completed | 1,188,183,868 | yes | no | no | no per-file copy (package install level) |
| 32 | 2026-11-19 | P10-I-S6 | wikitext103/train-00000-of-00002.parquet | 156,987,808 | completed | 1,345,171,676 | NO | no | no | main (sha ok) |
| 33 | 2026-11-19 | P10-I-S6 | wikitext103/train-00001-of-00002.parquet | 157,088,770 | completed | 1,502,260,446 | NO | no | no | main (sha ok) |

Data copy check: "sha ok" means the file on disk matches the SHA-256 in the ledger row (or in `fetch_record.json` for the P10-S2 files, and the git-blob SHA-1 where the row gives one). Rows 30 and 31 are the package install: a wheel install has no per-file row, so no file is matched to them.

### 1c. Rows the `main` copy lacks

- The ADR calls 1,188,183,868 "the ledger on `main`". That file is the version at origin/main commit d6957b72 (2026-11-15 21:30 -0500, "running total 1,188,183,868 bytes"). Tip refs of that blob: 60, none of them named `main`.
- The copy on `origin/main` now (commit d69412ce) is blob `11560e165eeabb675fd163b41d6d1363f30463ff` with 33 rows and 1,502,260,446 bytes. That copy is ahead by the two rows below.
- Rows missing from the 1,188,183,868 copy: row 32 (2026-11-19, P10-I-S6, `wikitext103/train-00000-of-00002.parquet`, 156,987,808 bytes) and row 33 (2026-11-19, `wikitext103/train-00001-of-00002.parquet`, 157,088,770 bytes). Sum 314,076,578 bytes.
- Local `refs/heads/main` (2f629a36, 2026-11-13) has no file at `docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md` (`git ls-tree` empty).

## 2. Git-ignored data on disk

### 2a. Scope

- `data/` in the base repository: 4348 files, 3,562,461,544 bytes.
- `.claude/worktrees/agent-a91c79a181109bb9c/data/` (the only worktree with a `data/` directory): 4323 files, 2,780,419,366 bytes. Every one of its files has an identical copy in the base `data/` (see 2d).
- Every file was hashed (SHA-256 and git-blob SHA-1; no size limit was hit; the largest file is 538,146,449 bytes). Hashes for all 8671 files are in `SHA256SUMS.txt`; the per-file size, mtime (UTC), inode, link count and both hashes are in `inventory.json` (`files`).
- Git-ignored: `.gitignore` line 9 (`/experiments/`) and line 10 (`/data/`) cover both trees; `git ls-files data` returns nothing.

### 2b. Groups in `data/` (base repository)

| Group (main data/) | Files | Bytes | Files matched to a ledger row | Package-tree files (no per-file row; wheel mtime by side) | Files with no row, non-package (by mtime, UTC) |
|---|---|---|---|---|---|
| wikitext2 | 5 | 7,030,741 | 0 | 0 | 5 (before 5; on 11-15 0; after 0) |
| datagen-packages | 4270 | 126,182,132 | 0 | 4270 (after 3949, before 321) | 0 (before 0; on 11-15 0; after 0) |
| p10i-s6 | 20 | 781,685,341 | 2 | 0 | 18 (before 0; on 11-15 0; after 18) |
| p10i-shared | 2 | 340,848 | 0 | 0 | 2 (before 0; on 11-15 0; after 2) |
| p10s2-pre-20261115/data | 21 | 1,710,897,095 | 0 | 0 | 21 (before 0; on 11-15 0; after 21) |
| p10s2-pre-20261115/downloads | 30 | 936,325,387 | 29 | 0 | 1 (before 0; on 11-15 1; after 0) |

### 2c. Files with no ledger row, non-package (base `data/`), with date and evidence

Evidence is taken from the file's path or from a record file in the same folder, named in the last column. Where no record gives a hash, the column says so. Nothing is judged here; the list is complete.

| Path (under data/ unless shown) | Bytes | mtime (UTC) | Side of 2026-11-15 | Evidence used (class) |
|---|---|---|---|---|
| data/p10i-s6/d0/d0_manifest.json | 7,826 | 2026-11-19T19:49:37Z | after | under p10i-s6/d0/; d0_manifest.json does not list it by hash |
| data/p10i-s6/d0/panels.bytes | 66,560 | 2026-11-19T19:49:26Z | after | record hash match (d0_manifest.json) |
| data/p10i-s6/d0/train103_chunks.u8 | 466,095,045 | 2026-11-19T19:49:20Z | after | record hash match (d0_manifest.json) |
| data/p10i-s6/parents/calibration00.pt | 119,451 | 2026-11-19T18:09:59Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/calibration01.pt | 119,451 | 2026-11-19T18:10:03Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/calibration02.pt | 119,451 | 2026-11-19T18:10:07Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/calibration_parents.json | 548 | 2026-11-19T18:10:07Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/parents_record.json | 4,047 | 2026-11-19T18:10:07Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered00.pt | 119,417 | 2026-11-19T18:09:26Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered01.pt | 119,417 | 2026-11-19T18:09:30Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered02.pt | 119,417 | 2026-11-19T18:09:34Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered03.pt | 119,417 | 2026-11-19T18:09:37Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered04.pt | 119,417 | 2026-11-19T18:09:41Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered05.pt | 119,417 | 2026-11-19T18:09:45Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered06.pt | 119,417 | 2026-11-19T18:09:48Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered07.pt | 119,417 | 2026-11-19T18:09:52Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered08.pt | 119,417 | 2026-11-19T18:09:56Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered_parents.json | 1,631 | 2026-11-19T18:09:56Z | after | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-shared/panel_ledger.json | 238,274 | 2026-11-19T19:49:37Z | after | panel ledger (not a download ledger) |
| data/p10i-shared/panel_ledger.json.before-p10is2-20261118T105652Z | 102,574 | 2026-11-18T09:26:26Z | after | panel ledger (not a download ledger) |
| data/p10s2-pre-20261115/data/bundle/accepted.json | 1,400,086 | 2026-11-16T20:51:01Z | after | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/bank.json | 358,758,505 | 2026-11-16T20:50:59Z | after | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/equivalence_tensors.pt | 201,329,237 | 2026-11-16T20:51:01Z | after | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/extra.json | 124,565 | 2026-11-16T20:51:01Z | after | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/manifest.json | 1,026 | 2026-11-16T20:51:01Z | after | SHA-256 equals the bundle_manifest_sha256 field in prefreeze_record.json (checked) |
| data/p10s2-pre-20261115/data/bundle/partition.json | 59,871,720 | 2026-11-16T20:51:00Z | after | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/student.pt | 538,142,815 | 2026-11-16T20:50:57Z | after | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/teacher_outputs.json | 303,715 | 2026-11-16T20:51:01Z | after | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/tokenizer_table.json | 812,232 | 2026-11-16T20:50:57Z | after | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/windows.json | 11,891,357 | 2026-11-16T20:51:01Z | after | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-001.json | 4,719 | 2026-11-16T02:30:13Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-002.json | 4,827 | 2026-11-16T02:30:40Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-003.json | 7,429 | 2026-11-16T02:31:52Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-004.json | 7,394 | 2026-11-16T04:12:34Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-005.json | 915 | 2026-11-16T12:04:45Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-006.json | 7,396 | 2026-11-16T14:35:18Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-007.json | 7,396 | 2026-11-16T15:35:45Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/lead_release.json | 163 | 2026-11-16T11:43:48Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/lead_release.json | 163 | 2026-11-16T11:43:48Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/prefreeze_record.json | 74,986 | 2026-11-16T20:51:01Z | after | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/student_plain_fp32.pt | 538,146,449 | 2026-11-16T20:16:03Z | after | under the P10-S2 data/ folder; no record hash |
| data/p10s2-pre-20261115/downloads/fetch_record.json | 4,867 | 2026-11-15T19:35:44Z | on 11-15 | local record file, 4,867 bytes (ADR 4.1 names it as a local record, not a fetch) |
| data/wikitext2/README.upstream.md | 10,464 | 2026-11-13T02:23:10Z | before | pre-ledger WikiText-2 (ADR 4.1 separate line) |
| data/wikitext2/manifest.json | 4,917 | 2026-11-13T02:23:10Z | before | pre-ledger WikiText-2 (ADR 4.1 separate line) |
| data/wikitext2/provenance-notes.jsonl | 608 | 2026-11-13T02:26:36Z | before | pre-ledger WikiText-2 (ADR 4.1 separate line) |
| data/wikitext2/train-00000-of-00001.parquet | 6,357,543 | 2026-11-13T02:23:09Z | before | pre-ledger WikiText-2 (ADR 4.1 separate line) |
| data/wikitext2/validation-00000-of-00001.parquet | 657,209 | 2026-11-13T02:23:10Z | before | pre-ledger WikiText-2 (ADR 4.1 separate line) |

### 2d. Duplicates and worktree copy

- Paired files (same relative path in both copies): 4323. Identical SHA-256: 4323. Different: 0. Hardlinked: 0 (separate inodes).
- Files only in the base `data/` (not in the worktree copy): 25, including p10i-s6/d0/d0_manifest.json, p10i-s6/d0/panels.bytes, p10i-s6/d0/train103_chunks.u8, p10i-s6/parents/calibration00.pt, p10i-s6/parents/calibration01.pt and 20 more.
- Ledger-matched rows: 31 of 33 rows have file copies (main copy); the worktree copy has 29 of them (the 2026-11-15 rows). Rows 30 and 31 are package installs.

### 2e. Package tree (`data/datagen-packages/`)

- 4270 package-tree files, no per-file ledger row. The 28 `dist-info/INSTALLER` files in the base `data/` all date from 2026-11-16T02:30:02Z to 2026-11-16T02:30:02Z (UTC; within one second), which is the install of ledger row 31 (2026-11-16). The per-file mtimes of the other package files are the wheel-archive timestamps (for example `click` 2026-09-17, `certifi` 2026-10-23), so they are not fetch dates.
- Per-file bytes cannot be matched to row 31 (126,182,132 bytes): the row counts transferred wheel bytes; the tree holds unpacked files.

## 3. WikiText-2 (pre-ledger)

| File (data/wikitext2/) | Bytes | mtime (UTC) | Side | SHA-256 | Acquisition summary (git) |
|---|---|---|---|---|---|
| validation-00000-of-00001.parquet | 657,209 | 2026-11-13T02:23:10Z | before | 204929b7ff... | match |
| README.upstream.md | 10,464 | 2026-11-13T02:23:10Z | before | d5aabf145d... | no record hash |
| provenance-notes.jsonl | 608 | 2026-11-13T02:26:36Z | before | ae4bd845b0... | no record hash |
| train-00000-of-00001.parquet | 6,357,543 | 2026-11-13T02:23:09Z | before | e83889baab... | match |
| manifest.json | 4,917 | 2026-11-13T02:23:10Z | before | 5bd36b25b6... | no record hash |

- Total of the five files: 7,030,741 bytes, equal to the ADR's 7,030,741 (ADR 4.1, choice 14). The two parquet files alone are 7,014,752 bytes.
- Acquisition time: `acquired_utc` 2026-11-13T02:23:10Z (the file mtimes agree). The ADR says "fetched 2026-11-12". That is 2026-11-12 in local time (CST) and 2026-11-13 in UTC. Both are before the ledger began on 2026-11-15.
- The deferred test split (`wikitext-2-raw-v1/test-00000-of-00001.parquet`, 732,610 bytes) is recorded `acquired: false` in the acquisition summary; no test file is on disk.

## 4. Python packages and environments

### 4a. Ledger rows of this kind

- Row 30 (2026-11-16): install attempt `f6255a58aebb`, **failed**, 125,681,216 bytes, counted in the running total.
- Row 31 (2026-11-16): install `d549380e67b2`, **completed**, 126,182,132 bytes (the ADR's 126,182,132-byte row).

### 4b. uv cache (`~/.cache/uv`, user-wide, outside the repository)

| uv cache sub-directory | Bytes (apparent) | Files |
|---|---|---|
| .tmpd0DK25 | 13,282,955 | 1168 |
| .tmppGCuyK | 4,079,669 | 248 |
| archive-v0 | 10,872,060,129 | 799035 |
| builds-v0 | 65,076 | 34 |
| environments-v2 | 0 | 0 |
| interpreter-v4 | 487,071 | 210 |
| sdists-v9 | 55,710,977 | 2623 |
| simple-v25 | 45,548,120 | 149 |
| wheels-v6 | 656,312 | 1213 |

Entries of `archive-v0` (unpacked wheels), by creation time (birth, UTC):

| archive-v0 entries, by birth time (UTC side) | Entries | Apparent bytes (sum of file sizes) |
|---|---|---|
| before 2026-11-15 | 404 | 8,703,661,056 |
| on 2026-11-15 | 19 | 101,066,919 |
| after 2026-11-15 | 246 | 2,067,332,154 |

- The archive entries born before 2026-11-15 hold 404 entries (8,703,661,056 apparent bytes) with no ledger row. The ADR does not rule on pre-ledger package fetches; this needs the human lead's ruling.
- Entries born after 2026-11-15: 246 (2,067,332,154 apparent bytes). Each entry is an unpacked distribution cached by uv, first created after the ledger began; a first unpack is consistent with a download but does not prove one. The transferred byte count is not recorded anywhere on disk, so no transferred total can be given. The cache is user-wide, so an entry cannot be attributed to this project from the cache alone. The full entry list is in Appendix A2.

### 4c. Environment directories (names and sizes; install dates from INSTALLER files, UTC)

| Environment directory | KiB (du -sk) | dist-info dirs | INSTALLER dates by side | Status |
|---|---|---|---|---|
| main .venv | 642,604 | 24 | before 2026-11-15 24 | counted |
| main experiments/m0_env_20261130 | 553,112 | 25 | after 2026-11-15 25 | in progress; not counted |
| worktree agent-a051b03a842b43c4c .venv | 492,468 | 23 | after 2026-11-15 23 | counted |
| worktree agent-a0c9d741ea96ce52f .venv | 506,456 | 23 | after 2026-11-15 23 | counted |
| worktree agent-a43e44d2d4988e3f8 .venv | 492,468 | 23 | after 2026-11-15 23 | counted |
| worktree agent-a444d90389ae526ad .venv | 492,468 | 23 | on 2026-11-15 23 | counted |
| worktree agent-a55a8c784aa3e72dd .venv | 492,468 | 23 | on 2026-11-15 23 | counted |
| worktree agent-a64fa146b8b5b93b0 .venv | 529,452 | 23 | after 2026-11-15 23 | counted |
| worktree agent-a71d1c708f3f74022 .venv | 492,468 | 23 | after 2026-11-15 23 | counted |
| worktree agent-a88b472a7e0dd417b .venv | 492,468 | 23 | on 2026-11-15 23 | counted |
| worktree agent-a8a655df6017ce8d1 .venv | 602,972 | 24 | after 2026-11-15 24 | counted |
| worktree agent-a91c79a181109bb9c .venv | 616,968 | 24 | after 2026-11-15 1, on 2026-11-15 23 | counted |
| worktree agent-a9976922e8c647b3b .venv | 492,468 | 23 | after 2026-11-15 23 | counted |
| worktree agent-aa8d259993f10c595 .venv | 492,468 | 23 | after 2026-11-15 23 | counted |
| worktree agent-aaf3e2e17ef8546e4 .venv | 640,140 | 24 | after 2026-11-15 24 | counted |
| worktree agent-ab0efbf6bb233cc02 .venv | 529,452 | 23 | after 2026-11-15 23 | counted |
| worktree agent-ab85673ff3c4d1eb2 .venv | 492,468 | 23 | after 2026-11-15 23 | counted |
| worktree agent-abf2602a3b28c64ac .venv | 492,488 | 23 | after 2026-11-15 23 | counted |
| worktree agent-acd0bce1f7811562f .venv | 617,116 | 24 | after 2026-11-15 24 | counted |
| worktree agent-ad1ab069e2b7518c5 .venv | 506,612 | 23 | after 2026-11-15 23 | counted |
| worktree agent-afc8a4b295465fecc .venv | 531,604 | 23 | on 2026-11-15 23 | counted |
| worktree arborlm-consolidation-experiment-2b31c1 .venv | 640,260 | 24 | before 2026-11-15 24 | counted |
| worktree p10-design .venv | 492,468 | 23 | on 2026-11-15 23 | counted |
| worktree p10-i-s2-d0-20261124 .venv | 506,612 | 23 | after 2026-11-15 23 | counted |
| worktree p10-i-s2-d1-20261125 .venv | 492,468 | 23 | after 2026-11-15 23 | counted |
| worktree p10-integration-check .venv | 602,972 | 24 | after 2026-11-15 24 | counted |

- The base `.venv` (24 dist-info dirs) and the session worktree `.venv` (24) hold installs dated before 2026-11-15 with no ledger row.
- The M0 environment `experiments/m0_env_20261130` is in progress and is not counted (dated 2026-11-30 by its own files). The worktree `experiments/` symlink points to the base `experiments/`, so the same directory appears in both places.

### 4d. Download-named and ledger-named files in working trees (names only; excluding nested worktree copies)

- Ledger-named files (all scanned trees, nested worktree copies excluded): 5388. Most are tracked files of each worktree checkout, or run-ledger JSON under `experiments/`. Apart from the `DOWNLOAD_LEDGER.md` copies below, none is a download ledger. Full names are in `inventory.json`.
- Download-named files: 122 (names and sizes in Appendix A3).
- `DOWNLOAD_LEDGER` files in working trees, compared by git-blob SHA-1 with the download-ledger blobs of section 1a:

| File | Bytes | git-blob SHA-1 | Comparison |
|---|---|---|---|
| .claude/worktrees/agent-a051b03a842b43c4c/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-a0c9d741ea96ce52f/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/agent-a0c9d741ea96ce52f/studies/m0/DOWNLOAD_LEDGER_M0.md | 20,100 | ae5a7c47e4... | matches no download-ledger blob (modified or untracked) |
| .claude/worktrees/agent-a43e44d2d4988e3f8/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-a444d90389ae526ad/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | af5ae27734... | same as ledger blob af5ae27734 |
| .claude/worktrees/agent-a55a8c784aa3e72dd/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | af5ae27734... | same as ledger blob af5ae27734 |
| .claude/worktrees/agent-a64fa146b8b5b93b0/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-a64fa146b8b5b93b0/experiments/_scratch/archive/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-a71d1c708f3f74022/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-a7a8054724ee5a5fa/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/agent-a88b472a7e0dd417b/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | af5ae27734... | same as ledger blob af5ae27734 |
| .claude/worktrees/agent-a8a655df6017ce8d1/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-a8a655df6017ce8d1/experiments/_scratch/arch/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-a91c79a181109bb9c/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-a9976922e8c647b3b/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-aa8d259993f10c595/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-aaf3e2e17ef8546e4/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/agent-ab0efbf6bb233cc02/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/agent-ab0efbf6bb233cc02/experiments/_scratch/arch/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-ab0efbf6bb233cc02/experiments/_scratch/old244/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-ab0efbf6bb233cc02/experiments/_scratch/old4bb/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-ab85673ff3c4d1eb2/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-abf2602a3b28c64ac/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/agent-abf2602a3b28c64ac/experiments/_scratch/p10ii_s5_impl/regtree/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/agent-acd0bce1f7811562f/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/agent-acd0bce1f7811562f/experiments/_scratch/clone/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/agent-ad1ab069e2b7518c5/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/agent-afc8a4b295465fecc/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | af5ae27734... | same as ledger blob af5ae27734 |
| .claude/worktrees/arborlm-consolidation-experiment-2b31c1/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/concept-diagram/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | af5ae27734... | same as ledger blob af5ae27734 |
| .claude/worktrees/m0-spec-push-20261126/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/p10-design/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | af5ae27734... | same as ledger blob af5ae27734 |
| .claude/worktrees/p10-i-design/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| .claude/worktrees/p10-i-s2-d0-20261124/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/p10-i-s2-d1-20261125/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| .claude/worktrees/p10-integration-check/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is0/copy/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is1/copy/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is1/copy2/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is2-partq/a12/repo/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is2-partq/copy/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is2-partq/copy2/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is3/clone/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is3/code/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is3/code2/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is3/frozen_repo/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audit-p10is5/code/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/audits/audit_p10iis5_4_work/copy/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| experiments/_scratch/p10is2_audit10_clone/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| experiments/_scratch/p10is2_audit12_plant/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 11560e165e... | same as ledger blob 11560e165e |
| experiments/_scratch/s0-merge-check/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/seed_registry_r5/tree_impl/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/seed_registry_r5/tree_main/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |
| experiments/_scratch/seed_registry_r5/tree_main_fix/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | fa2f58f701... | same as ledger blob fa2f58f701 |

- The M0 ledger is present only as an untracked file, at scan time: .claude/worktrees/agent-a0c9d741ea96ce52f/studies/m0/DOWNLOAD_LEDGER_M0.md (20,100 bytes).

## 5. Totals

| Quantity | Bytes | Note |
|---|---|---|
| Inventoried total: every ledger row since 2026-11-15 (union of all ledgers, each row once; 33 rows) | 1,502,260,446 | Includes the failed 2026-11-16 row of 125,681,216 (the ledger running total counts it) |
|   of which completed rows | 1,376,579,230 | Shown for information only |
|   of which failed row | 125,681,216 | 2026-11-16, status failed |
| WikiText-2 (pre-ledger; ADR choice 14; ruling pending) | 7,030,741 | Files on disk sum to the same figure |
| Total with WikiText-2 | 1,509,291,187 | If the human lead rules it counts |
| Limit | 50,000,000,000 | Standing delegation of 50 GB (ADR 4.1) |
| Headroom, without WikiText-2 | 48,497,739,554 |  |
| Headroom, with WikiText-2 | 48,490,708,813 |  |
| M0 planned additions, model set B (allowlisted model files) | 38,162,000,477 | As given in the request |
| M0 planned additions, packages and datasets allowance | 1,150,000,000 | As given in the request |
| M0 planned cumulative total, without WikiText-2 | 40,814,260,923 | Inventoried total + model set B + allowance |
| M0 ceiling, without WikiText-2 (planned total + 1,000,000,000) | 41,814,260,923 |  |
| M0 planned cumulative total, with WikiText-2 | 40,821,291,664 |  |
| M0 ceiling, with WikiText-2 | 41,821,291,664 |  |
| Candidate bytes not in any total above (non-package, after 2026-11-15, no row; section 6) | 2,178,846,706 | Not added: the clerk does not decide whether these were fetched |

- Dates in the ledger are UTC. Ledger row bytes are as recorded; a failed row is counted because the ledger's running total counts it.
- "Candidate bytes" (last row) are reported as an amount only. They are not added to any total, because whether they were fetched is not known to the clerk.

## 6. ENGINEERING STOP CANDIDATES

Rule (ADR 4.1): a fetch dated after 2026-11-15 with no ledger row is an engineering stop. The clerk lists every candidate and the evidence used. Whether each item is a fetch or a local output is not judged here, unless the path or a record in the same folder makes it plain (the evidence is named).

### 6a. Non-package files on disk, dated after 2026-11-15, no ledger row (base `data/`; the worktree copies are identical)

| Path | Bytes | mtime (UTC) | Evidence used (class) |
|---|---|---|---|
| data/p10i-s6/d0/d0_manifest.json | 7,826 | 2026-11-19T19:49:37Z | under p10i-s6/d0/; d0_manifest.json does not list it by hash |
| data/p10i-s6/d0/panels.bytes | 66,560 | 2026-11-19T19:49:26Z | record hash match (d0_manifest.json) |
| data/p10i-s6/d0/train103_chunks.u8 | 466,095,045 | 2026-11-19T19:49:20Z | record hash match (d0_manifest.json) |
| data/p10i-s6/parents/calibration00.pt | 119,451 | 2026-11-19T18:09:59Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/calibration01.pt | 119,451 | 2026-11-19T18:10:03Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/calibration02.pt | 119,451 | 2026-11-19T18:10:07Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/calibration_parents.json | 548 | 2026-11-19T18:10:07Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/parents_record.json | 4,047 | 2026-11-19T18:10:07Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered00.pt | 119,417 | 2026-11-19T18:09:26Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered01.pt | 119,417 | 2026-11-19T18:09:30Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered02.pt | 119,417 | 2026-11-19T18:09:34Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered03.pt | 119,417 | 2026-11-19T18:09:37Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered04.pt | 119,417 | 2026-11-19T18:09:41Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered05.pt | 119,417 | 2026-11-19T18:09:45Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered06.pt | 119,417 | 2026-11-19T18:09:48Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered07.pt | 119,417 | 2026-11-19T18:09:52Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered08.pt | 119,417 | 2026-11-19T18:09:56Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-s6/parents/registered_parents.json | 1,631 | 2026-11-19T18:09:56Z | parents file (parents_record.json names it by seed; no file hash in record) |
| data/p10i-shared/panel_ledger.json | 238,274 | 2026-11-19T19:49:37Z | panel ledger (not a download ledger) |
| data/p10i-shared/panel_ledger.json.before-p10is2-20261118T105652Z | 102,574 | 2026-11-18T09:26:26Z | panel ledger (not a download ledger) |
| data/p10s2-pre-20261115/data/bundle/accepted.json | 1,400,086 | 2026-11-16T20:51:01Z | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/bank.json | 358,758,505 | 2026-11-16T20:50:59Z | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/equivalence_tensors.pt | 201,329,237 | 2026-11-16T20:51:01Z | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/extra.json | 124,565 | 2026-11-16T20:51:01Z | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/manifest.json | 1,026 | 2026-11-16T20:51:01Z | SHA-256 equals the bundle_manifest_sha256 field in prefreeze_record.json (checked) |
| data/p10s2-pre-20261115/data/bundle/partition.json | 59,871,720 | 2026-11-16T20:51:00Z | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/student.pt | 538,142,815 | 2026-11-16T20:50:57Z | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/teacher_outputs.json | 303,715 | 2026-11-16T20:51:01Z | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/tokenizer_table.json | 812,232 | 2026-11-16T20:50:57Z | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/bundle/windows.json | 11,891,357 | 2026-11-16T20:51:01Z | record hash match (bundle/manifest.json) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-001.json | 4,719 | 2026-11-16T02:30:13Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-002.json | 4,827 | 2026-11-16T02:30:40Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-003.json | 7,429 | 2026-11-16T02:31:52Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-004.json | 7,394 | 2026-11-16T04:12:34Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-005.json | 915 | 2026-11-16T12:04:45Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-006.json | 7,396 | 2026-11-16T14:35:18Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/attempt-007.json | 7,396 | 2026-11-16T15:35:45Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/datagen_attempts/lead_release.json | 163 | 2026-11-16T11:43:48Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/lead_release.json | 163 | 2026-11-16T11:43:48Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/prefreeze_record.json | 74,986 | 2026-11-16T20:51:01Z | attempt or release record under the P10-S2 data/ folder (named by path) |
| data/p10s2-pre-20261115/data/student_plain_fp32.pt | 538,146,449 | 2026-11-16T20:16:03Z | under the P10-S2 data/ folder; no record hash |

Count 41; bytes 2,178,846,706. These are the rows of section 2c whose side is "after 2026-11-15".

### 6b. uv cache entries born after 2026-11-15 (no ledger row)

246 entries, apparent 2,067,332,154 bytes. Names are the dist-info names from each entry (Appendix A2). The cache is user-wide and may hold packages for other projects.

### 6c. Counted environments with dist-info installed after 2026-11-15

| Environment with dist-info installed after 2026-11-15 (INSTALLER mtime, UTC) | Dist-info after | Dist-info total |
|---|---|---|
| worktree agent-a051b03a842b43c4c .venv | 23 | 23 |
| worktree agent-a0c9d741ea96ce52f .venv | 23 | 23 |
| worktree agent-a43e44d2d4988e3f8 .venv | 23 | 23 |
| worktree agent-a64fa146b8b5b93b0 .venv | 23 | 23 |
| worktree agent-a71d1c708f3f74022 .venv | 23 | 23 |
| worktree agent-a8a655df6017ce8d1 .venv | 24 | 24 |
| worktree agent-a91c79a181109bb9c .venv | 1 | 24 |
| worktree agent-a9976922e8c647b3b .venv | 23 | 23 |
| worktree agent-aa8d259993f10c595 .venv | 23 | 23 |
| worktree agent-aaf3e2e17ef8546e4 .venv | 24 | 24 |
| worktree agent-ab0efbf6bb233cc02 .venv | 23 | 23 |
| worktree agent-ab85673ff3c4d1eb2 .venv | 23 | 23 |
| worktree agent-abf2602a3b28c64ac .venv | 23 | 23 |
| worktree agent-acd0bce1f7811562f .venv | 24 | 24 |
| worktree agent-ad1ab069e2b7518c5 .venv | 23 | 23 |
| worktree p10-i-s2-d0-20261124 .venv | 23 | 23 |
| worktree p10-i-s2-d1-20261125 .venv | 23 | 23 |
| worktree p10-integration-check .venv | 24 | 24 |

### 6d. Files over 50 MB under `experiments/`, dated after 2026-11-15 (model-like and dataset-like; sizes and dates only)

Paths name run outputs (for example `P10IS0-run-20261118`, `P10IS2-Q-…`), and the extensions are `.jsonl` (run records), `.pt` and `.ckpt` (checkpoints), `.dylib` and `.pack` (library or git pack files) and `.tar`. Whether any file was downloaded rather than written by a run is not visible from its name or record, so each is listed here.

| Folder under experiments/ (where the path is under a worktree, the worktree is named) | Files over 50 MB, dated after 2026-11-15 | Bytes |
|---|---|---|
| ArborLM :: P10IS0-run-20261118 | 126 | 34,869,550,636 |
| ArborLM :: P10IS2-Q-rehearsal-counting2-20261118 | 2 | 1,076,287,874 |
| ArborLM :: P10IS2-Q-rehearsal-counting5-20261119 | 2 | 1,076,287,874 |
| ArborLM :: P10IS2-Q-rehearsal-measure-20261118 | 2 | 1,076,287,874 |
| ArborLM :: P10IS2-Q-rehearsal-measure2-20261118 | 2 | 1,076,287,874 |
| ArborLM :: P10IS2-Q-rehearsal-measure3-20261118 | 2 | 1,076,287,874 |
| ArborLM :: P10IS2-Q-rehearsal-measure4-20261119 | 2 | 1,076,287,874 |
| ArborLM/.claude/worktrees/agent-ab0efbf6bb233cc02 :: _scratch | 3 | 931,287,040 |
| ArborLM :: P10IS2-Q-registered3-20261119 | 2 | 596,119,669 |
| ArborLM :: P10IS2-Q-registered-20261118 | 1 | 538,145,059 |
| ArborLM :: P10IS2-Q-registered2-20261118 | 1 | 538,145,059 |
| ArborLM :: P10IS2-Q-rehearsal-counting-20261118 | 1 | 538,145,059 |
| ArborLM :: P10IS2-Q-rehearsal-counting3-20261118 | 1 | 538,145,059 |
| ArborLM :: P10IS2-Q-rehearsal-counting4-20261119 | 1 | 538,145,059 |
| ArborLM :: P10IS2-Q-rehearsal-counting6-20261119 | 1 | 538,142,815 |
| ArborLM :: P10IS2-Q-rehearsal-counting7-20261119 | 1 | 538,142,815 |
| ArborLM :: P10S0-registered-20261115 | 6 | 441,495,582 |
| ArborLM :: _scratch | 6 | 335,402,489 |
| ArborLM :: P10IS2-T-targeted-20261123 | 1 | 58,217,201 |
| ArborLM/.claude/worktrees/agent-acd0bce1f7811562f :: _scratch | 1 | 55,183,628 |

Full list of files over 50 MB (before and after 2026-11-15) is in Appendix A1.

## 7. NEEDS REVIEW

1. **ADR 4.1 "main" label.** The 1,188,183,868-byte copy is on origin/main history (d6957b72), not on the tip or on local `main`. The tip of origin/main already holds the 1,502,260,446-byte file. Which copy the ADR means needs the lead's confirmation.
2. **WikiText-2 ruling** (choice 14) and the date: UTC 2026-11-13 02:23Z (acquisition summary), local 2026-11-12 20:23 CST (ADR wording).
3. **Failed row counted.** The failed 2026-11-16 row (125,681,216 bytes) is in the running total. Completed-only total: 1,376,579,230 bytes.
4. **Pre-ledger package installs.** 404 uv-cache entries and 48 dist-info installs in the base `.venv` and the session worktree `.venv` predate 2026-11-15. No ADR rules on them.
5. **Packages without per-file rows.** Row 31 covers the datagen install at install level only; the transferred bytes of other package installs (after 2026-11-15) are not recorded.
6. **Environment and cache installs after 2026-11-15.** 246 cache entries and 18 counted environments have post-ledger installs with no row. Whether those came from the network (a fetch) or from an existing cache entry is not recorded.
7. **experiments/ files over 50 MB** dated after 2026-11-15 (164 files): the names point to local runs, but the clerk cannot confirm that from the files alone.
8. **Hash checks that agree.** All 29 rows dated 2026-11-15 match their files by size and by the SHA-256 in `fetch_record.json` (and the ledger where it states one). The two WikiText-103 rows match their ledger SHA-256. The bundle `manifest.json` hash equals the `prefreeze_record.json` field; `d0_manifest.json` hashes match `panels.bytes` and `train103_chunks.u8`.
9. **Local record file.** `data/p10s2-pre-20261115/downloads/fetch_record.json` (4,867 bytes) is the local record the ADR names; it is not a fetch.
10. **Astra review: NOT_PERFORMED.** This inventory has not been reviewed by Astra.

## Appendix A1. Files over 50 MB under experiments/ (all, sizes and dates only)

| Path under experiments/ (sizes and dates only; nothing opened or hashed) | Bytes | mtime (UTC) | Side | Ext |
|---|---|---|---|---|
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d01-i330001/incomplete/20261120T032808218540Z/updates_00000000.jsonl | 297,598,047 | 2026-11-19T23:23:03Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d01-i330001/updates_00000000.jsonl | 590,541,751 | 2026-11-20T08:01:56Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d02-i330002/incomplete/20261120T032808231433Z/updates_00000000.jsonl | 295,571,398 | 2026-11-19T23:23:03Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d02-i330002/updates_00000000.jsonl | 590,632,683 | 2026-11-20T08:02:14Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d03-i330001/updates_00000000.jsonl | 590,464,376 | 2026-11-20T11:46:11Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d04-i330002/updates_00000000.jsonl | 590,543,953 | 2026-11-20T11:47:21Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d05-i330001/updates_00000000.jsonl | 590,584,780 | 2026-11-20T11:47:04Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d06-i330002/updates_00000000.jsonl | 590,774,200 | 2026-11-20T11:46:50Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d07-i330001/updates_00000000.jsonl | 590,533,450 | 2026-11-20T15:07:27Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d08-i330002/updates_00000000.jsonl | 590,366,478 | 2026-11-20T15:06:33Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d09-i330001/updates_00000000.jsonl | 590,716,308 | 2026-11-20T19:33:22Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-2K-d10-i330002/updates_00000000.jsonl | 590,428,807 | 2026-11-20T19:33:56Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d01-i330001/updates_00000000.jsonl | 296,101,790 | 2026-11-19T18:01:03Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d02-i330002/updates_00000000.jsonl | 296,223,601 | 2026-11-19T18:01:26Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d03-i330001/updates_00000000.jsonl | 296,093,508 | 2026-11-19T18:01:36Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d04-i330002/updates_00000000.jsonl | 295,879,891 | 2026-11-19T18:01:13Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d05-i330001/updates_00000000.jsonl | 295,902,980 | 2026-11-19T18:19:20Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d06-i330002/updates_00000000.jsonl | 296,140,567 | 2026-11-19T18:20:11Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d07-i330001/updates_00000000.jsonl | 296,051,635 | 2026-11-19T22:34:56Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d08-i330002/updates_00000000.jsonl | 295,940,576 | 2026-11-19T22:33:03Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d09-i330001/updates_00000000.jsonl | 296,029,227 | 2026-11-19T22:35:17Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A0-8K-4K-d10-i330002/updates_00000000.jsonl | 295,890,203 | 2026-11-19T22:34:42Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d01-i330001/updates_00000000.jsonl | 605,469,707 | 2026-11-19T22:08:09Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d02-i330002/updates_00000000.jsonl | 605,493,056 | 2026-11-19T22:08:35Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d03-i330001/updates_00000000.jsonl | 605,510,140 | 2026-11-20T09:40:39Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d04-i330002/updates_00000000.jsonl | 605,479,925 | 2026-11-20T09:41:11Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d05-i330001/updates_00000000.jsonl | 605,487,582 | 2026-11-20T09:40:53Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d06-i330002/updates_00000000.jsonl | 605,556,514 | 2026-11-20T09:40:48Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d07-i330001/updates_00000000.jsonl | 605,576,675 | 2026-11-20T12:39:04Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d08-i330002/updates_00000000.jsonl | 605,558,313 | 2026-11-20T12:39:04Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d09-i330001/updates_00000000.jsonl | 605,469,170 | 2026-11-20T16:54:50Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-2K-d10-i330002/updates_00000000.jsonl | 605,409,408 | 2026-11-20T16:55:29Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d01-i330001/updates_00000000.jsonl | 303,437,293 | 2026-11-19T16:40:55Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d02-i330002/updates_00000000.jsonl | 303,453,208 | 2026-11-19T16:41:07Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d03-i330001/updates_00000000.jsonl | 303,426,637 | 2026-11-19T16:41:28Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d04-i330002/updates_00000000.jsonl | 303,445,972 | 2026-11-19T16:41:18Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d05-i330001/updates_00000000.jsonl | 303,399,993 | 2026-11-19T16:58:58Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d06-i330002/updates_00000000.jsonl | 303,454,302 | 2026-11-19T16:59:38Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d07-i330001/updates_00000000.jsonl | 303,468,090 | 2026-11-19T20:45:38Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d08-i330002/updates_00000000.jsonl | 303,457,878 | 2026-11-19T20:45:08Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d09-i330001/updates_00000000.jsonl | 303,432,190 | 2026-11-19T20:45:58Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A5-D-8K-4K-d10-i330002/updates_00000000.jsonl | 303,404,316 | 2026-11-19T20:45:36Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d01-i330001/updates_00000000.jsonl | 557,994,189 | 2026-11-20T10:16:16Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d02-i330001/updates_00000000.jsonl | 558,012,501 | 2026-11-20T10:16:41Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d03-i330001/updates_00000000.jsonl | 557,874,949 | 2026-11-20T14:18:51Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d04-i330001/updates_00000000.jsonl | 557,887,313 | 2026-11-20T14:20:34Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d05-i330001/updates_00000000.jsonl | 557,881,686 | 2026-11-20T14:19:56Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d06-i330001/updates_00000000.jsonl | 557,914,710 | 2026-11-20T14:20:07Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d07-i330001/updates_00000000.jsonl | 557,913,960 | 2026-11-20T17:37:35Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d08-i330001/updates_00000000.jsonl | 557,912,189 | 2026-11-20T17:36:32Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d09-i330001/updates_00000000.jsonl | 558,004,544 | 2026-11-20T21:49:58Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-2K-d10-i330001/updates_00000000.jsonl | 557,991,280 | 2026-11-20T21:50:31Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d01-i330001/updates_00000000.jsonl | 279,905,452 | 2026-11-19T19:15:12Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d02-i330001/updates_00000000.jsonl | 279,911,001 | 2026-11-19T19:15:28Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d03-i330001/updates_00000000.jsonl | 279,897,654 | 2026-11-19T19:15:34Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d04-i330001/updates_00000000.jsonl | 279,906,534 | 2026-11-19T19:15:31Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d05-i330001/updates_00000000.jsonl | 279,905,107 | 2026-11-19T19:32:34Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d06-i330001/updates_00000000.jsonl | 279,917,540 | 2026-11-19T19:33:01Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d07-i330001/incomplete/20261120T032808203477Z/updates_00000000.jsonl | 148,371,292 | 2026-11-19T23:23:03Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d07-i330001/updates_00000000.jsonl | 279,875,495 | 2026-11-20T07:13:47Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d08-i330001/incomplete/20261120T032808189174Z/updates_00000000.jsonl | 152,672,602 | 2026-11-19T23:23:03Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d08-i330001/updates_00000000.jsonl | 279,869,370 | 2026-11-20T07:13:59Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d09-i330001/incomplete/20261120T032808204191Z/updates_00000000.jsonl | 147,346,508 | 2026-11-19T23:23:04Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d09-i330001/updates_00000000.jsonl | 279,860,698 | 2026-11-20T07:13:49Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d10-i330001/incomplete/20261120T032808204586Z/updates_00000000.jsonl | 148,575,953 | 2026-11-19T23:23:03Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-M-A6-8K-4K-d10-i330001/updates_00000000.jsonl | 279,864,178 | 2026-11-20T07:13:54Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d01-i330001/updates_00000000.jsonl | 152,479,406 | 2026-11-20T18:12:03Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d02-i330002/updates_00000000.jsonl | 152,487,107 | 2026-11-20T18:12:55Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d03-i330001/updates_00000000.jsonl | 152,499,810 | 2026-11-20T18:43:50Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d04-i330002/updates_00000000.jsonl | 152,510,048 | 2026-11-20T18:44:36Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d05-i330001/updates_00000000.jsonl | 152,506,369 | 2026-11-20T19:23:42Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d06-i330002/updates_00000000.jsonl | 152,516,768 | 2026-11-20T19:24:20Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d07-i330001/updates_00000000.jsonl | 152,522,380 | 2026-11-20T19:51:34Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d08-i330002/updates_00000000.jsonl | 152,514,572 | 2026-11-20T19:52:20Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d09-i330001/updates_00000000.jsonl | 152,539,369 | 2026-11-20T20:25:12Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-1K-d10-i330002/updates_00000000.jsonl | 152,537,484 | 2026-11-20T20:25:51Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d01-i330001/updates_00000000.jsonl | 77,043,979 | 2026-11-20T15:10:25Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d02-i330002/updates_00000000.jsonl | 77,035,867 | 2026-11-20T15:10:52Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d03-i330001/updates_00000000.jsonl | 77,087,385 | 2026-11-20T15:49:27Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d04-i330002/updates_00000000.jsonl | 77,090,756 | 2026-11-20T15:49:58Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d05-i330001/updates_00000000.jsonl | 77,093,660 | 2026-11-20T16:29:08Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d06-i330002/updates_00000000.jsonl | 77,062,369 | 2026-11-20T16:29:35Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d07-i330001/updates_00000000.jsonl | 77,092,148 | 2026-11-20T17:07:00Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d08-i330002/updates_00000000.jsonl | 77,056,917 | 2026-11-20T17:07:23Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d09-i330001/updates_00000000.jsonl | 77,075,531 | 2026-11-20T17:47:16Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-2K-d10-i330002/updates_00000000.jsonl | 77,087,422 | 2026-11-20T17:47:51Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d01-i330001/updates_00000000.jsonl | 152,219,986 | 2026-11-20T20:48:04Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d02-i330002/updates_00000000.jsonl | 152,217,539 | 2026-11-20T20:48:50Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d03-i330001/updates_00000000.jsonl | 152,233,324 | 2026-11-20T21:20:40Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d04-i330002/updates_00000000.jsonl | 152,227,503 | 2026-11-20T21:21:13Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d05-i330001/updates_00000000.jsonl | 152,222,404 | 2026-11-20T21:39:22Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d06-i330002/updates_00000000.jsonl | 152,248,806 | 2026-11-20T21:40:09Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d07-i330001/updates_00000000.jsonl | 152,214,025 | 2026-11-20T22:11:54Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d08-i330002/updates_00000000.jsonl | 152,213,651 | 2026-11-20T22:12:30Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d09-i330001/updates_00000000.jsonl | 152,253,543 | 2026-11-20T22:16:25Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A5-D-2K-512-d10-i330002/updates_00000000.jsonl | 152,235,048 | 2026-11-20T22:16:53Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d01-i330001/updates_00000000.jsonl | 140,766,382 | 2026-11-20T18:47:24Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d02-i330001/updates_00000000.jsonl | 140,732,320 | 2026-11-20T18:48:14Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d03-i330001/updates_00000000.jsonl | 140,786,562 | 2026-11-20T19:18:24Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d04-i330001/updates_00000000.jsonl | 140,775,303 | 2026-11-20T19:19:10Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d05-i330001/updates_00000000.jsonl | 140,806,416 | 2026-11-20T19:54:40Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d06-i330001/updates_00000000.jsonl | 140,789,669 | 2026-11-20T19:55:19Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d07-i330001/updates_00000000.jsonl | 140,810,712 | 2026-11-20T20:20:34Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d08-i330001/updates_00000000.jsonl | 140,798,881 | 2026-11-20T20:21:19Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d09-i330001/updates_00000000.jsonl | 140,805,258 | 2026-11-20T20:53:51Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-1K-d10-i330001/updates_00000000.jsonl | 140,784,929 | 2026-11-20T20:54:26Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d01-i330001/updates_00000000.jsonl | 71,605,516 | 2026-11-20T15:28:32Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d02-i330001/updates_00000000.jsonl | 71,561,875 | 2026-11-20T15:29:01Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d03-i330001/updates_00000000.jsonl | 71,653,648 | 2026-11-20T16:08:53Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d04-i330001/updates_00000000.jsonl | 71,629,814 | 2026-11-20T16:09:22Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d05-i330001/updates_00000000.jsonl | 71,635,408 | 2026-11-20T16:48:23Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d06-i330001/updates_00000000.jsonl | 71,569,149 | 2026-11-20T16:48:48Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d07-i330001/updates_00000000.jsonl | 71,644,531 | 2026-11-20T17:25:51Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d08-i330001/updates_00000000.jsonl | 71,594,858 | 2026-11-20T17:26:14Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d09-i330001/updates_00000000.jsonl | 71,625,577 | 2026-11-20T18:07:03Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-2K-d10-i330001/updates_00000000.jsonl | 71,629,130 | 2026-11-20T18:07:38Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d01-i330001/updates_00000000.jsonl | 140,380,456 | 2026-11-20T21:13:40Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d02-i330001/updates_00000000.jsonl | 140,348,380 | 2026-11-20T21:14:27Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d03-i330001/updates_00000000.jsonl | 140,377,585 | 2026-11-20T21:45:06Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d04-i330001/updates_00000000.jsonl | 140,367,384 | 2026-11-20T21:45:42Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d05-i330001/updates_00000000.jsonl | 140,375,412 | 2026-11-20T22:05:00Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d06-i330001/updates_00000000.jsonl | 140,390,934 | 2026-11-20T22:05:47Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d07-i330001/updates_00000000.jsonl | 140,385,625 | 2026-11-20T22:36:32Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d08-i330001/updates_00000000.jsonl | 140,380,472 | 2026-11-20T22:37:07Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d09-i330001/updates_00000000.jsonl | 140,379,960 | 2026-11-20T22:40:49Z | after 2026-11-15 | .jsonl |
| P10IS0-run-20261118/cells/REG-S-A6-2K-512-d10-i330001/updates_00000000.jsonl | 140,366,031 | 2026-11-20T22:41:16Z | after 2026-11-15 | .jsonl |
| P10IS2-Q-registered-20261118/inputs/student_plain.pt | 538,145,059 | 2026-11-18T20:47:01Z | after 2026-11-15 | .pt |
| P10IS2-Q-registered2-20261118/inputs/student_plain.pt | 538,145,059 | 2026-11-19T12:20:59Z | after 2026-11-15 | .pt |
| P10IS2-Q-registered3-20261119/outputs/bundle/bank.json | 57,976,854 | 2026-11-20T04:08:13Z | after 2026-11-15 | .json |
| P10IS2-Q-registered3-20261119/outputs/bundle/student.pt | 538,142,815 | 2026-11-20T04:08:13Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-counting-20261118/inputs/student_plain.pt | 538,145,059 | 2026-11-18T19:26:55Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-counting2-20261118/inputs/student_plain.pt | 538,145,059 | 2026-11-18T19:53:07Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-counting2-20261118/outputs/bundle/student.pt | 538,142,815 | 2026-11-18T20:45:47Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-counting3-20261118/inputs/student_plain.pt | 538,145,059 | 2026-11-18T21:03:05Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-counting4-20261119/inputs/student_plain.pt | 538,145,059 | 2026-11-19T09:25:50Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-counting5-20261119/inputs/student_plain.pt | 538,145,059 | 2026-11-19T10:59:07Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-counting5-20261119/outputs/bundle/student.pt | 538,142,815 | 2026-11-19T12:20:06Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-counting6-20261119/outputs/bundle/student.pt | 538,142,815 | 2026-11-19T22:53:46Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-counting7-20261119/outputs/bundle/student.pt | 538,142,815 | 2026-11-20T03:50:11Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-measure-20261118/inputs/student_plain.pt | 538,145,059 | 2026-11-18T15:21:34Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-measure-20261118/outputs/bundle/student.pt | 538,142,815 | 2026-11-18T17:17:51Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-measure2-20261118/inputs/student_plain.pt | 538,145,059 | 2026-11-18T17:17:57Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-measure2-20261118/outputs/bundle/student.pt | 538,142,815 | 2026-11-18T18:15:40Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-measure3-20261118/inputs/student_plain.pt | 538,145,059 | 2026-11-18T18:32:28Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-measure3-20261118/outputs/bundle/student.pt | 538,142,815 | 2026-11-18T19:26:14Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-measure4-20261119/inputs/student_plain.pt | 538,145,059 | 2026-11-19T09:51:30Z | after 2026-11-15 | .pt |
| P10IS2-Q-rehearsal-measure4-20261119/outputs/bundle/student.pt | 538,142,815 | 2026-11-19T10:58:33Z | after 2026-11-15 | .pt |
| P10IS2-T-targeted-20261123/checkpoints/r0__M-ii__AB.ckpt | 58,217,201 | 2026-11-23T23:00:52Z | after 2026-11-15 | .ckpt |
| P10S0-registered-20261115/cells/PR-A5-D-32K64K-d11-j0/updates.jsonl | 76,424,169 | 2026-11-16T04:29:06Z | after 2026-11-15 | .jsonl |
| P10S0-registered-20261115/cells/PR-A5-D-32K64K-d12-j0/updates.jsonl | 76,422,643 | 2026-11-16T04:29:12Z | after 2026-11-15 | .jsonl |
| P10S0-registered-20261115/cells/PR-A5-D-32K64K-d13-j0/updates.jsonl | 76,426,998 | 2026-11-16T04:29:28Z | after 2026-11-15 | .jsonl |
| P10S0-registered-20261115/cells/PR-A6-32K64K-d11-j0/updates.jsonl | 70,747,773 | 2026-11-16T04:23:09Z | after 2026-11-15 | .jsonl |
| P10S0-registered-20261115/cells/PR-A6-32K64K-d12-j0/updates.jsonl | 70,740,596 | 2026-11-16T04:23:16Z | after 2026-11-15 | .jsonl |
| P10S0-registered-20261115/cells/PR-A6-32K64K-d13-j0/updates.jsonl | 70,733,403 | 2026-11-16T04:22:55Z | after 2026-11-15 | .jsonl |
| _scratch/arch.tar | 310,108,160 | 2026-11-18T20:36:02Z | after 2026-11-15 | .tar |
| _scratch/arch/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/arch/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/archive/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is0/copy/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is0/out/rehearsal/repo/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is1/copy/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is1/copy2/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is2-partq/a12/repo/.git/objects/pack/pack-d87119b721026e03b83cc8a8dd8ee11d40c38770.pack | 50,226,441 | 2026-11-18T10:45:26Z | after 2026-11-15 | .pack |
| _scratch/audit-p10is2-partq/copy/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is2-partq/copy2/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is3/clone/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is3/code/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is3/code2/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is3/frozen_repo/.git/objects/pack/pack-44497cf69a97fc9b6447887a3fb6f90d7ae285df.pack | 50,097,507 | 2026-11-18T09:00:32Z | after 2026-11-15 | .pack |
| _scratch/audit-p10is3/frozen_repo/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audit-p10is5/code/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/audits/audit_p10iis5_4_work/copy/.git/objects/pack/pack-00a906a49091779e7c0b75a19ea00b8036d62ff9.pack | 55,183,628 | 2026-11-26T03:43:39Z | after 2026-11-15 | .pack |
| _scratch/clone/.git/objects/pack/pack-00a906a49091779e7c0b75a19ea00b8036d62ff9.pack | 55,183,628 | 2026-11-26T03:43:39Z | after 2026-11-15 | .pack |
| _scratch/clone/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/m0_capacity_audit_20261126/work/sample_items.jsonl | 69,527,657 | 2026-11-26T22:23:38Z | after 2026-11-15 | .jsonl |
| _scratch/old244.tar | 310,609,920 | 2026-11-20T12:29:30Z | after 2026-11-15 | .tar |
| _scratch/old4bb.tar | 310,568,960 | 2026-11-20T12:14:34Z | after 2026-11-15 | .tar |
| _scratch/p10is2_audit10_clone/.git/objects/pack/pack-00a906a49091779e7c0b75a19ea00b8036d62ff9.pack | 55,183,628 | 2026-11-26T03:43:39Z | after 2026-11-15 | .pack |
| _scratch/p10is2_audit12_pytest/a/test_a_throwaway_clone_launche0/clone/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/p10is2_audit13_pytest/a/test_a_throwaway_clone_launche0/clone/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| _scratch/s0-merge-check/.git/objects/pack/pack-00a906a49091779e7c0b75a19ea00b8036d62ff9.pack | 55,183,628 | 2026-11-26T03:43:39Z | after 2026-11-15 | .pack |
| _scratch/s0-merge-check/.venv/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| m0_env_20261130/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |
| m0_env_20261130_b/lib/python3.12/site-packages/torch/lib/libtorch_cpu.dylib | 213,290,816 | 2026-11-13T02:10:46Z | before 2026-11-15 | .dylib |

## Appendix A2. uv cache entries born after 2026-11-15 (names only)

| Entry | Birth (UTC) | Apparent bytes | dist-info name(s) |
|---|---|---|---|
| uRsSdbWnWAKgAqg0 | 2026-11-16T01:44:33Z | 25,265 | arborlm-0.1.0.dist-info |
| 8-mPyUAw7E6vWvd_ | 2026-11-16T01:51:58Z | 25,268 | arborlm-0.1.0.dist-info |
| kRVpM2Cwh8xuWvJd | 2026-11-16T01:56:34Z | 25,265 | arborlm-0.1.0.dist-info |
| 4nzfP-kVtwA8ZHT3 | 2026-11-16T02:29:19Z | 150,857 | tabulate-0.10.0.dist-info |
| 7cA3ILjz7GsuWxsG | 2026-11-16T02:29:19Z | 19,246,810 | numpy-2.3.3.dist-info |
| HfbkFhIyhlwMhYp9 | 2026-11-16T02:29:19Z | 3,538,451 | sentencepiece-0.2.1.dist-info |
| MEqgADwfaSLscY2g | 2026-11-16T02:29:19Z | 1,061,051 | safetensors-0.6.2.dist-info |
| Rx_5GvbWKTSI8WYR | 2026-11-16T02:29:19Z | 1,269,196 | regex-2026.9.29.dist-info |
| TuEQl8obkd86Bqiu | 2026-11-16T02:29:19Z | 19,933,704 | lxml-6.1.3.dist-info |
| _lT9-4cFSW9sTt-O | 2026-11-16T02:29:19Z | 77,669 | colorama-0.4.6.dist-info |
| bOHEyAGhR0DRsRKP | 2026-11-16T02:29:19Z | 52,406,713 | transformers-4.57.1.dist-info |
| bpFz3QOpPb2AAj9T | 2026-11-16T02:29:19Z | 921,902 | joblib-1.6.0.dist-info |
| kLMwb094PAZ3vifM | 2026-11-16T02:29:19Z | 585,701 | filelock-4.2.6.dist-info |
| kNbzJJbkG4hf-Y-t | 2026-11-16T02:29:19Z | 1,658,288 | sacremoses-0.1.1.dist-info |
| nw9UATNmgbqEznYt | 2026-11-16T02:29:19Z | 374,273 | sacrebleu-2.5.1.dist-info |
| sOf77znyMX24Vovr | 2026-11-16T02:29:19Z | 8,701,619 | tokenizers-0.22.1.dist-info |
| t7kgUisMM82Lfrpo | 2026-11-16T02:29:19Z | 68,989 | cloudpickle-3.1.2.dist-info |
| xLHejPZxnuQ2KPJF | 2026-11-16T02:29:19Z | 2,246,477 | huggingface_hub-0.35.3.dist-info |
| yjm5oaIPh4Wz8l4O | 2026-11-16T02:29:19Z | 454,089 | portalocker-4.4.2.dist-info |
| w1Sk0cCaKFPMKJKO | 2026-11-16T21:12:21Z | 25,157 | arborlm-0.1.0.dist-info |
| qC3CEMfhyPkReop9 | 2026-11-17T03:19:29Z | 82,404,667 | (no dist-info at top level) |
| N5sVNqTwjI7DeWcn | 2026-11-17T03:19:30Z | 818,983 | authlib-1.9.8.dist-info |
| PmYIdSjPVHyr7YD- | 2026-11-17T03:19:30Z | 113,354 | python_multipart-0.0.34.dist-info |
| awoI5USnuWnsvKY7 | 2026-11-17T03:19:30Z | 21,014,899 | botocore-1.44.4.dist-info |
| mkSi9XecPm-c18IO | 2026-11-17T03:19:30Z | 991,217 | boto3-1.44.4.dist-info |
| r49CRk-y7u91in6t | 2026-11-17T03:19:30Z | 1,082,670 | cyclopts-5.5.2.dist-info |
| V4qfp8MLAcahczgN | 2026-11-17T19:23:27Z | 671,671 | platformdirs-4.14.6.dist-info |
| l8rgwmpVCF_8YVRM | 2026-11-17T19:23:27Z | 82,913,167 | (no dist-info at top level) |
| dWTuB-i2cntKJp89 | 2026-11-17T20:39:11Z | 991,217 | boto3-1.44.5.dist-info |
| e9qPgztoZr37IA3e | 2026-11-17T20:39:11Z | 100,048,079 | (no dist-info at top level) |
| ksuizgByJl22Q_Vj | 2026-11-17T20:39:11Z | 74,158 | cachetools-8.0.1.dist-info |
| qQa_eEbUmNomcU0I | 2026-11-17T20:39:11Z | 819,228 | authlib-1.9.9.dist-info |
| w8mP7UIQXqBDwaU2 | 2026-11-17T20:39:11Z | 671,843 | platformdirs-4.14.7.dist-info |
| zbufKLD3E8JC0Bu_ | 2026-11-17T20:39:11Z | 21,111,421 | botocore-1.44.5.dist-info |
| 5_jLayyJ0wxHD7Oy | 2026-11-18T03:31:58Z | 25,267 | arborlm-0.1.0.dist-info |
| TpBW0f7GdT-_18ov | 2026-11-18T03:56:59Z | 25,159 | arborlm-0.1.0.dist-info |
| Y9SlEQ-g1mNbwW6v | 2026-11-18T04:02:50Z | 25,159 | arborlm-0.1.0.dist-info |
| pTp8i5dleKY80noX | 2026-11-18T04:05:20Z | 25,159 | arborlm-0.1.0.dist-info |
| aQi16ZXqDXvIZSOh | 2026-11-18T04:06:51Z | 25,159 | arborlm-0.1.0.dist-info |
| 9L7cTOQQBU2U5y9- | 2026-11-18T04:07:17Z | 25,159 | arborlm-0.1.0.dist-info |
| 401XHBX0BAWdPjoR | 2026-11-18T04:07:54Z | 25,159 | arborlm-0.1.0.dist-info |
| trl-iR8HTEOXfsaI | 2026-11-18T04:09:53Z | 25,159 | arborlm-0.1.0.dist-info |
| jD6IcSySeRu7JizF | 2026-11-18T04:27:20Z | 25,159 | arborlm-0.1.0.dist-info |
| BRUbjG03J32fT84F | 2026-11-18T04:28:03Z | 25,159 | arborlm-0.1.0.dist-info |
| _QPlwA4iZKvXNZNq | 2026-11-18T04:34:38Z | 25,159 | arborlm-0.1.0.dist-info |
| D8GvlWyDgjyouVe9 | 2026-11-18T04:36:22Z | 111,174,242 | (no dist-info at top level) |
| PX7StCHd8Xnykv1e | 2026-11-18T04:40:42Z | 25,156 | arborlm-0.1.0.dist-info |
| E8nAKim9Go8pAKmP | 2026-11-18T04:50:27Z | 25,157 | arborlm-0.1.0.dist-info |
| lvat9FWoAzD_u45C | 2026-11-18T08:49:10Z | 25,156 | arborlm-0.1.0.dist-info |
| 2aHxXiCATWao46hw | 2026-11-18T08:58:01Z | 25,157 | arborlm-0.1.0.dist-info |
| WMmoF6ZvfDOrenwO | 2026-11-18T09:00:02Z | 25,163 | arborlm-0.1.0.dist-info |
| _uaHHoP9QZTYUEVB | 2026-11-18T09:09:40Z | 25,156 | arborlm-0.1.0.dist-info |
| TNV2SJWVHl7ukrJG | 2026-11-18T09:10:17Z | 25,162 | arborlm-0.1.0.dist-info |
| j9nwvaWSO2stVHCo | 2026-11-18T09:18:35Z | 25,186 | arborlm-0.1.0.dist-info |
| Bk41Z95S61Mctuh- | 2026-11-18T09:19:42Z | 25,186 | arborlm-0.1.0.dist-info |
| UJ_H2_kDQ85JFUOa | 2026-11-18T09:24:53Z | 25,156 | arborlm-0.1.0.dist-info |
| UNYJ5eKHoKjiNoeh | 2026-11-18T09:28:43Z | 25,189 | arborlm-0.1.0.dist-info |
| ChjKidmYZdE42VHV | 2026-11-18T09:31:58Z | 25,186 | arborlm-0.1.0.dist-info |
| GNNHAOqA_Cn8clKU | 2026-11-18T09:39:00Z | 25,170 | arborlm-0.1.0.dist-info |
| vzQHMJRYsa2gPHi0 | 2026-11-18T09:46:44Z | 25,189 | arborlm-0.1.0.dist-info |
| cyL4vE9Y2GB9sr8Z | 2026-11-18T09:48:05Z | 25,189 | arborlm-0.1.0.dist-info |
| jrq7UFcZjggkBr7I | 2026-11-18T09:53:51Z | 25,156 | arborlm-0.1.0.dist-info |
| BZJ1Q1khmYbpJFj7 | 2026-11-18T10:06:51Z | 25,189 | arborlm-0.1.0.dist-info |
| d3IBhC_Ke6QCl4dL | 2026-11-18T10:09:48Z | 25,186 | arborlm-0.1.0.dist-info |
| A0YsBophFMhhVKhu | 2026-11-18T10:15:29Z | 25,157 | arborlm-0.1.0.dist-info |
| o_c1B6ldxkB9BeZM | 2026-11-18T10:19:44Z | 25,189 | arborlm-0.1.0.dist-info |
| h4zMEIuXO17eVmaB | 2026-11-18T10:37:37Z | 25,189 | arborlm-0.1.0.dist-info |
| 5sXe8-DgPuNBLYf7 | 2026-11-18T10:40:03Z | 25,163 | arborlm-0.1.0.dist-info |
| EUZ6Ma3lzUxdfOuP | 2026-11-18T10:54:22Z | 25,189 | arborlm-0.1.0.dist-info |
| gBvPNLrv1VhTpi4x | 2026-11-18T13:42:06Z | 25,189 | arborlm-0.1.0.dist-info |
| LBE392VgCHbp0-_h | 2026-11-18T13:42:36Z | 25,186 | arborlm-0.1.0.dist-info |
| URzREHucgeIKD69W | 2026-11-18T13:46:15Z | 25,156 | arborlm-0.1.0.dist-info |
| Ckfk_q0v1sZQo-s2 | 2026-11-18T13:48:32Z | 25,189 | arborlm-0.1.0.dist-info |
| db5Tsqoyk2VxZ_xq | 2026-11-18T13:58:54Z | 25,156 | arborlm-0.1.0.dist-info |
| zfHDcQ-Xa5B_WFoM | 2026-11-18T14:01:36Z | 25,146 | arborlm-0.1.0.dist-info |
| ZK9T4lu5grWnhxiw | 2026-11-18T14:03:25Z | 25,147 | arborlm-0.1.0.dist-info |
| _f-FKB8Cx6mXXLiC | 2026-11-18T14:13:56Z | 25,154 | arborlm-0.1.0.dist-info |
| y5trfaD5Zc9Y7q5b | 2026-11-18T15:07:07Z | 25,189 | arborlm-0.1.0.dist-info |
| T72aNE06-HjRZjyA | 2026-11-18T15:07:31Z | 25,189 | arborlm-0.1.0.dist-info |
| dCyf1y8P4_euJdxh | 2026-11-18T15:18:53Z | 25,146 | arborlm-0.1.0.dist-info |
| 2BXhTlAxHX9BKhZ0 | 2026-11-18T15:34:52Z | 25,146 | arborlm-0.1.0.dist-info |
| M1IjMcWW4bPCZIoZ | 2026-11-18T15:41:58Z | 25,154 | arborlm-0.1.0.dist-info |
| cpf2IdIKQYxVaKdI | 2026-11-18T15:45:43Z | 25,189 | arborlm-0.1.0.dist-info |
| 37WIyigj43AgCaqz | 2026-11-18T16:12:52Z | 25,189 | arborlm-0.1.0.dist-info |
| hZuzEO9lI_JD5rit | 2026-11-18T16:38:59Z | 25,147 | arborlm-0.1.0.dist-info |
| 58Q4l7tsJHTHkDIa | 2026-11-18T16:48:26Z | 25,189 | arborlm-0.1.0.dist-info |
| CT9I0z33_mD3uOOg | 2026-11-18T16:50:28Z | 25,189 | arborlm-0.1.0.dist-info |
| EnizQs6AM2O4mvT_ | 2026-11-18T17:16:30Z | 25,147 | arborlm-0.1.0.dist-info |
| onoYSVYoDnodmmrZ | 2026-11-18T17:28:00Z | 25,189 | arborlm-0.1.0.dist-info |
| quZeOKnQL4L87nco | 2026-11-18T18:22:30Z | 25,189 | arborlm-0.1.0.dist-info |
| L0inb7oic4NEqDZ9 | 2026-11-18T19:27:41Z | 25,148 | arborlm-0.1.0.dist-info |
| PVPrxhu6GvVbixPH | 2026-11-18T19:31:55Z | 25,189 | arborlm-0.1.0.dist-info |
| ouiPs7vQyE0SHbaE | 2026-11-18T19:41:37Z | 25,189 | arborlm-0.1.0.dist-info |
| __wfMgNQbF7xfnWz | 2026-11-18T19:53:52Z | 25,141 | arborlm-0.1.0.dist-info |
| 8OwhCBIuZspUhrsJ | 2026-11-18T20:36:07Z | 25,186 | arborlm-0.1.0.dist-info |
| -K_d8_z5ugF3Iskf | 2026-11-18T20:56:01Z | 25,189 | arborlm-0.1.0.dist-info |
| UO0IwGWLP73292S4 | 2026-11-18T21:04:44Z | 25,142 | arborlm-0.1.0.dist-info |
| k1ZY-3iWPwjssDvh | 2026-11-18T21:12:34Z | 25,189 | arborlm-0.1.0.dist-info |
| XwEp4LGAO3TnrFqC | 2026-11-19T00:11:58Z | 25,201 | arborlm-0.1.0.dist-info |
| HLlFg9Nf_HSOe93X | 2026-11-19T00:13:28Z | 25,156 | arborlm-0.1.0.dist-info |
| qVWXXXThi5LnRthX | 2026-11-19T00:26:22Z | 25,189 | arborlm-0.1.0.dist-info |
| kuoWP41SFgu9puCJ | 2026-11-19T04:11:55Z | 25,141 | arborlm-0.1.0.dist-info |
| lIXtPVFNk3jaupd2 | 2026-11-19T09:41:39Z | 25,189 | arborlm-0.1.0.dist-info |
| WoMSTmUK2D_YUCSX | 2026-11-19T09:53:21Z | 25,141 | arborlm-0.1.0.dist-info |
| KhXx3E3dURL2-wk_ | 2026-11-19T10:11:46Z | 25,189 | arborlm-0.1.0.dist-info |
| MIMHiwO5Tmhl9fSq | 2026-11-19T10:31:04Z | 25,193 | arborlm-0.1.0.dist-info |
| _NsMg90bJnaA2Ap7 | 2026-11-19T12:43:11Z | 25,189 | arborlm-0.1.0.dist-info |
| adwWuIpCjaa6TMN0 | 2026-11-19T13:00:35Z | 25,193 | arborlm-0.1.0.dist-info |
| yMEJ05CU4KtEIMCg | 2026-11-19T16:32:14Z | 25,159 | arborlm-0.1.0.dist-info |
| MPXP5zRePjqqHbeu | 2026-11-19T16:55:47Z | 25,136 | arborlm-0.1.0.dist-info |
| cCH_D0Mk5HWkDPHj | 2026-11-19T17:32:19Z | 25,136 | arborlm-0.1.0.dist-info |
| 7clVRQZPW0Kxgpfv | 2026-11-19T17:42:00Z | 25,157 | arborlm-0.1.0.dist-info |
| JX-Odn7upwzU0Epa | 2026-11-19T17:52:17Z | 25,218 | arborlm-0.1.0.dist-info |
| 78w_HcNyIdbXpYz0 | 2026-11-19T18:09:10Z | 25,136 | arborlm-0.1.0.dist-info |
| qlssM2DBcBZlCEdB | 2026-11-19T18:14:21Z | 25,218 | arborlm-0.1.0.dist-info |
| kSzKt58HOWvihXJ7 | 2026-11-19T18:30:18Z | 25,136 | arborlm-0.1.0.dist-info |
| nYkGM3zoX2gtRpy1 | 2026-11-19T21:08:58Z | 25,189 | arborlm-0.1.0.dist-info |
| SS8Hh_jwmvJAeEZF | 2026-11-19T21:23:32Z | 25,189 | arborlm-0.1.0.dist-info |
| 1fne-1MEYoNM7lGo | 2026-11-19T21:41:35Z | 25,141 | arborlm-0.1.0.dist-info |
| sPeFHAQGl1CTLoX1 | 2026-11-19T21:55:47Z | 25,189 | arborlm-0.1.0.dist-info |
| max0dRhd8_M7Yx6i | 2026-11-19T22:15:53Z | 25,141 | arborlm-0.1.0.dist-info |
| SLnp-Ll7Tpx9QTwN | 2026-11-19T23:25:56Z | 83,219,372 | (no dist-info at top level) |
| 1LWE_39fDR8KWHLO | 2026-11-19T23:25:57Z | 991,217 | boto3-1.44.7.dist-info |
| 7nt---zNMlRdXk-A | 2026-11-19T23:25:57Z | 4,863,486 | pydantic_core-2.50.5.dist-info |
| T0H3eje-yk4ez8tC | 2026-11-19T23:25:57Z | 74,931 | cachetools-8.0.2.dist-info |
| WA56GKNv1A57v5xX | 2026-11-19T23:25:57Z | 52,252 | uncalled_for-0.6.2.dist-info |
| gcab7zRvfskOr8-O | 2026-11-19T23:25:57Z | 1,990,898 | pydantic-2.14.4.dist-info |
| mVJPZ-efrFSZRenn | 2026-11-19T23:25:57Z | 52,481 | exceptiongroup-1.3.2.dist-info |
| xDGsIsdIl6WngIyk | 2026-11-19T23:25:57Z | 21,309,494 | botocore-1.44.7.dist-info |
| Zah0JrMO1lt3lN9O | 2026-11-20T03:35:08Z | 25,141 | arborlm-0.1.0.dist-info |
| 3jJVc0JpXbbsSpYe | 2026-11-20T05:25:27Z | 25,189 | arborlm-0.1.0.dist-info |
| J2pt47O5M1jiDDw8 | 2026-11-20T08:04:56Z | 25,189 | arborlm-0.1.0.dist-info |
| yqNwWWP1VJEywDz4 | 2026-11-20T08:46:57Z | 25,209 | arborlm-0.1.0.dist-info |
| WapjdpnubKoURYdf | 2026-11-20T12:02:36Z | 25,189 | arborlm-0.1.0.dist-info |
| gkshoPVGkTjcKpDa | 2026-11-20T12:07:27Z | 25,209 | arborlm-0.1.0.dist-info |
| ls2j9PPuYb4gRyOy | 2026-11-20T12:24:31Z | 25,209 | arborlm-0.1.0.dist-info |
| G7PCyurxIKrH7RWA | 2026-11-20T12:53:14Z | 25,189 | arborlm-0.1.0.dist-info |
| ZrgKlkzuQN_7bOTA | 2026-11-20T12:59:14Z | 25,209 | arborlm-0.1.0.dist-info |
| cAPYNIovJ23hCltD | 2026-11-20T13:12:31Z | 25,189 | arborlm-0.1.0.dist-info |
| ysl5VDJ7imaimDF9 | 2026-11-20T13:18:29Z | 25,209 | arborlm-0.1.0.dist-info |
| lNR6vaw3hhDxKbr0 | 2026-11-20T13:40:44Z | 25,189 | arborlm-0.1.0.dist-info |
| matRuRjU3jmpbFLX | 2026-11-20T13:45:59Z | 25,209 | arborlm-0.1.0.dist-info |
| 8Bocv417aTwFmYaO | 2026-11-20T14:09:23Z | 25,201 | arborlm-0.1.0.dist-info |
| qItEglvZVeOFhalO | 2026-11-20T14:37:21Z | 25,209 | arborlm-0.1.0.dist-info |
| 9josftXWzK1jo_t8 | 2026-11-20T14:49:58Z | 25,187 | arborlm-0.1.0.dist-info |
| DJV1TFvCrFKs11bv | 2026-11-20T14:58:43Z | 25,209 | arborlm-0.1.0.dist-info |
| 9Qll0Aapb42OMSf5 | 2026-11-20T15:14:38Z | 25,187 | arborlm-0.1.0.dist-info |
| KGjZSTEtYAzbRscj | 2026-11-20T15:23:33Z | 25,209 | arborlm-0.1.0.dist-info |
| -_8WlWSmY8syLRA2 | 2026-11-20T15:35:41Z | 100,705,993 | (no dist-info at top level) |
| Jv2i9s6ijk8Hg2Zt | 2026-11-20T15:35:41Z | 685,785 | platformdirs-4.14.8.dist-info |
| L4XcmYcPps5hIUJg | 2026-11-20T15:35:41Z | 819,561 | authlib-1.9.10.dist-info |
| S8n0DQMhLrCfeCw9 | 2026-11-20T15:52:28Z | 25,201 | arborlm-0.1.0.dist-info |
| sZnlxoSPbKA3_DdB | 2026-11-20T16:18:07Z | 25,209 | arborlm-0.1.0.dist-info |
| hyBM1BRPa09h7rxQ | 2026-11-20T16:26:04Z | 25,187 | arborlm-0.1.0.dist-info |
| TR0H4ZDvNT-lov4A | 2026-11-20T16:35:58Z | 25,209 | arborlm-0.1.0.dist-info |
| 0utVzAFWGIAYACi7 | 2026-11-20T17:08:14Z | 25,187 | arborlm-0.1.0.dist-info |
| VteS1ortpN92aayg | 2026-11-20T17:17:41Z | 25,209 | arborlm-0.1.0.dist-info |
| brZbfkLyftbGp09x | 2026-11-20T17:53:53Z | 25,187 | arborlm-0.1.0.dist-info |
| IB_PwUfew_4KuwKn | 2026-11-20T18:03:34Z | 25,209 | arborlm-0.1.0.dist-info |
| X0SmiMbKWR36MweT | 2026-11-20T18:20:13Z | 25,187 | arborlm-0.1.0.dist-info |
| xRMkAZ8sVGDMq4ZT | 2026-11-20T18:31:12Z | 25,209 | arborlm-0.1.0.dist-info |
| 3dKIPCf9zArp90dw | 2026-11-20T19:10:18Z | 25,187 | arborlm-0.1.0.dist-info |
| 1cy0sGYG0nHm6T4a | 2026-11-20T19:20:43Z | 25,209 | arborlm-0.1.0.dist-info |
| j0QxZTfF26DOzLkb | 2026-11-20T19:48:45Z | 25,209 | arborlm-0.1.0.dist-info |
| vTRR2ABQQPkScWLp | 2026-11-20T21:49:31Z | 25,209 | arborlm-0.1.0.dist-info |
| DfrJ3oNjby6mfa9e | 2026-11-21T00:56:19Z | 25,209 | arborlm-0.1.0.dist-info |
| q2-AqkoKHg-eYzcs | 2026-11-21T01:06:16Z | 25,153 | arborlm-0.1.0.dist-info |
| GAxNJ1uD6OmCUClW | 2026-11-21T01:47:16Z | 100,865,388 | (no dist-info at top level) |
| Vshauj-Jk55egWHY | 2026-11-21T01:47:16Z | 21,478,529 | botocore-1.44.9.dist-info |
| tDqRWZJjunlzhuTp | 2026-11-21T01:47:16Z | 608,664 | pyyaml-6.0.4.dist-info |
| viHtY_cjsdy9TSYc | 2026-11-21T01:47:16Z | 991,217 | boto3-1.44.9.dist-info |
| wWL1W6c7w7iQQmm0 | 2026-11-21T01:47:16Z | 232,408 | certifi-2026.11.20.dist-info |
| miFvGSa5y72K9Fty | 2026-11-21T02:50:56Z | 25,159 | arborlm-0.1.0.dist-info |
| gpLwGwZzMjQ-lmus | 2026-11-21T04:01:42Z | 25,209 | arborlm-0.1.0.dist-info |
| 3CjB3SoN78kqvq_d | 2026-11-21T06:03:57Z | 25,209 | arborlm-0.1.0.dist-info |
| vJt5odOIS5mDfcE2 | 2026-11-21T06:24:49Z | 25,203 | arborlm-0.1.0.dist-info |
| MK_8sIqEF9Tubakm | 2026-11-21T08:26:31Z | 25,209 | arborlm-0.1.0.dist-info |
| ZidhwI39ZKNH4b-Z | 2026-11-21T09:03:08Z | 25,209 | arborlm-0.1.0.dist-info |
| qerdknftfzKXHiZ6 | 2026-11-21T14:52:44Z | 25,218 | arborlm-0.1.0.dist-info |
| uOdPifq7R2RYzC6J | 2026-11-21T15:42:54Z | 25,218 | arborlm-0.1.0.dist-info |
| yKM2s36WSmd9lQaM | 2026-11-21T16:07:03Z | 25,218 | arborlm-0.1.0.dist-info |
| TofquJLu-O1HALMq | 2026-11-21T17:47:46Z | 25,218 | arborlm-0.1.0.dist-info |
| tNxIMX8QJkaRyVNm | 2026-11-21T19:10:25Z | 25,209 | arborlm-0.1.0.dist-info |
| oqlkvrgzJNCCKzO9 | 2026-11-21T19:19:52Z | 25,218 | arborlm-0.1.0.dist-info |
| GJikMYY-GODVpS1I | 2026-11-21T19:36:34Z | 25,209 | arborlm-0.1.0.dist-info |
| hAABh-UuufUZ2w7p | 2026-11-21T20:02:58Z | 25,209 | arborlm-0.1.0.dist-info |
| YjjiBObelxpYr9Yr | 2026-11-21T20:19:14Z | 25,201 | arborlm-0.1.0.dist-info |
| 04iaJJhuK0PVrKt0 | 2026-11-22T03:23:50Z | 25,209 | arborlm-0.1.0.dist-info |
| 8mXKWYsVSmSEtngI | 2026-11-22T03:40:40Z | 25,201 | arborlm-0.1.0.dist-info |
| hB2VEn-ks67NYdWV | 2026-11-22T19:33:31Z | 100,449,532 | (no dist-info at top level) |
| -sK8qS5JnxV53o9A | 2026-11-22T19:33:32Z | 50,621 | sse_starlette-3.7.1.dist-info |
| xxWqQiEQY90QCiLC | 2026-11-23T11:50:24Z | 102,119,500 | (no dist-info at top level) |
| 1J_zkISdR8pBPeDF | 2026-11-23T11:50:25Z | 3,261,948 | redis-8.2.0.dist-info |
| IQ23nc34NvcqVqQh | 2026-11-23T11:50:25Z | 1,237,311 | charset_normalizer-3.5.3.dist-info |
| ECby5ABMMVhBpEp6 | 2026-11-23T12:56:38Z | 25,159 | arborlm-0.1.0.dist-info |
| 8T-T-8w_AmzyXsPJ | 2026-11-23T13:02:14Z | 25,159 | arborlm-0.1.0.dist-info |
| iz6MTGD2-1Zn2otb | 2026-11-23T22:17:15Z | 25,209 | arborlm-0.1.0.dist-info |
| e5NgNrUkezmNeLJK | 2026-11-23T22:26:25Z | 25,209 | arborlm-0.1.0.dist-info |
| I1W8bLvvxkK-Zd94 | 2026-11-24T12:05:10Z | 102,169,279 | (no dist-info at top level) |
| 0Kz0rW65qg199PTw | 2026-11-24T12:05:11Z | 991,226 | boto3-1.44.10.dist-info |
| 7YtWGuZ8pyyJeyuB | 2026-11-24T12:05:11Z | 533,676 | packaging-26.4.dist-info |
| _ScZbWimI-hTdQ_7 | 2026-11-24T12:05:11Z | 21,493,541 | botocore-1.44.10.dist-info |
| S3SRcjbUVmbws-cY | 2026-11-25T02:18:31Z | 25,218 | arborlm-0.1.0.dist-info |
| MfM6yrgU8FRjToMT | 2026-11-25T02:59:56Z | 25,209 | arborlm-0.1.0.dist-info |
| 8v8KBIZ7WyCK7H44 | 2026-11-25T03:08:45Z | 25,156 | arborlm-0.1.0.dist-info |
| EAfkl9SHQv7H1AX4 | 2026-11-25T03:42:56Z | 389,168 | plane_mcp_server-0.3.7.dist-info |
| FCJTUqaNhn3CvUOt | 2026-11-25T03:42:56Z | 20,245 | fastmcp-3.4.11.dist-info |
| OP4zOjqceT45qTyg | 2026-11-25T03:42:56Z | 845,126 | mcp-1.30.0.dist-info |
| OXfIyweXPX69kiup | 2026-11-25T03:42:56Z | 2,841,806 | fastmcp_slim-3.4.11.dist-info |
| Z57lj-fEAY8H-w-l | 2026-11-25T03:42:56Z | 21,494,129 | botocore-1.44.11.dist-info |
| f_Cn2fHlC8FvHPEa | 2026-11-25T03:42:56Z | 991,226 | boto3-1.44.11.dist-info |
| hSICmPa_M3UKyBg4 | 2026-11-25T03:42:56Z | 1,085,602 | cyclopts-5.5.3.dist-info |
| karN9GWuiNAJ31A8 | 2026-11-25T03:42:56Z | 683,736 | griffelib-2.4.1.dist-info |
| xKGJym1-YJvNd30C | 2026-11-25T03:42:56Z | 104,183,256 | (no dist-info at top level) |
| xXxY_q7cyFPJmOVy | 2026-11-25T03:42:56Z | 1,572,599 | plane_sdk-0.3.3.dist-info |
| lc1EZqrC7vICjc0c | 2026-11-25T04:04:14Z | 25,209 | arborlm-0.1.0.dist-info |
| ma3wWu69cXm9dw4- | 2026-11-25T04:11:53Z | 25,209 | arborlm-0.1.0.dist-info |
| F_Fgv9OH2sYnWOwm | 2026-11-25T04:24:45Z | 25,209 | arborlm-0.1.0.dist-info |
| KlYTjxqzNjoLPKNn | 2026-11-25T04:54:12Z | 25,218 | arborlm-0.1.0.dist-info |
| NBsPGvEIw-lGoAUw | 2026-11-25T06:49:53Z | 25,209 | arborlm-0.1.0.dist-info |
| FjuG3w1mJxLTu4Vn | 2026-11-25T07:22:08Z | 25,218 | arborlm-0.1.0.dist-info |
| 1BVnxQk-WmjKAW89 | 2026-11-25T07:54:50Z | 25,209 | arborlm-0.1.0.dist-info |
| xwdRl28Iu7qz7LNl | 2026-11-25T12:38:26Z | 25,156 | arborlm-0.1.0.dist-info |
| 0JGit93Hdc1UiOxs | 2026-11-25T22:32:54Z | 104,196,012 | (no dist-info at top level) |
| 3DedaOKjup40nNVZ | 2026-11-25T22:32:54Z | 991,226 | boto3-1.44.12.dist-info |
| HVWsRRUdqWrFvS3q | 2026-11-25T22:32:54Z | 76,220 | cachetools-8.0.3.dist-info |
| ti4-q8xX2w6EKS__ | 2026-11-25T22:32:54Z | 21,505,596 | botocore-1.44.12.dist-info |
| FsPQ7SsA1Q25dg2O | 2026-11-26T22:16:57Z | 25,180 | arborlm-0.1.0.dist-info |
| KPnj85MNG_eYw6zx | 2026-11-27T16:17:49Z | 104,196,025 | (no dist-info at top level) |
| jOJS-YOinxx9U1y- | 2026-11-27T16:17:49Z | 295,338 | httpx-0.29.0.dist-info |
| 9pOt0KlfSMn6N8SV | 2026-11-28T12:11:38Z | 685,807 | platformdirs-4.14.9.dist-info |
| K8yZA34BDj-HrdI9 | 2026-11-28T12:11:38Z | 991,226 | boto3-1.44.13.dist-info |
| cj_XZvg_OhDzh_Kj | 2026-11-28T12:11:38Z | 21,509,386 | botocore-1.44.13.dist-info |
| sacdf3Ctc7X_M0Qr | 2026-11-28T12:11:38Z | 104,199,837 | (no dist-info at top level) |
| ZJOR0nxKwNneWv9y | 2026-11-28T17:10:31Z | 104,196,836 | (no dist-info at top level) |
| mraeeNHv6aILwhX9 | 2026-11-28T17:10:31Z | 292,954 | uvicorn-0.55.0.dist-info |
| WP9DQxR-PmtaXNPz | 2026-11-30T02:02:06Z | 104,471,685 | (no dist-info at top level) |
| 1xSFxNaqjwVgfXIb | 2026-11-30T02:02:07Z | 56,081 | uncalled_for-0.6.3.dist-info |
| 45lhW8s-ta9Nbq7R | 2026-11-30T02:02:07Z | 76,447 | cachetools-8.0.4.dist-info |
| AXJYYC8QnuXM-slz | 2026-11-30T02:02:07Z | 21,775,012 | botocore-1.44.14.dist-info |
| Gv5iUHMlwlkH5mK- | 2026-11-30T02:02:07Z | 991,226 | boto3-1.44.14.dist-info |
| XMLgN9RHzZ4MZwrD | 2026-11-30T18:39:43Z | 21,826,774 | botocore-1.44.15.dist-info |
| gYmGOUIVR0WIrF46 | 2026-11-30T18:39:43Z | 991,226 | boto3-1.44.15.dist-info |
| r0-zfr_UsM1-5MI4 | 2026-11-30T18:39:43Z | 104,523,447 | (no dist-info at top level) |
| Rzdygod1DOHZepu1 | 2026-11-30T21:35:28Z | 1,281,008 | regex-2026.11.30.dist-info |
| LKdG8sL6plEoCX4H | 2026-11-30T21:38:09Z | 1,271,752 | regex-2026.11.15.dist-info |

## Appendix A3. Download-named files outside nested worktrees (names and sizes)

| Path | Bytes | mtime (UTC) |
|---|---|---|
| .claude/worktrees/agent-a051b03a842b43c4c/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T03:52:13Z |
| .claude/worktrees/agent-a051b03a842b43c4c/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T03:52:14Z |
| .claude/worktrees/agent-a0c9d741ea96ce52f/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-26T21:47:11Z |
| .claude/worktrees/agent-a0c9d741ea96ce52f/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-21T02:32:19Z |
| .claude/worktrees/agent-a0c9d741ea96ce52f/studies/m0/DOWNLOAD_LEDGER_M0.md | 20,100 | 2026-11-30T21:38:46Z |
| .claude/worktrees/agent-a43e44d2d4988e3f8/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T03:56:44Z |
| .claude/worktrees/agent-a43e44d2d4988e3f8/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T03:56:44Z |
| .claude/worktrees/agent-a444d90389ae526ad/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | 2026-11-15T16:47:00Z |
| .claude/worktrees/agent-a444d90389ae526ad/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-15T16:47:00Z |
| .claude/worktrees/agent-a55a8c784aa3e72dd/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | 2026-11-15T16:47:44Z |
| .claude/worktrees/agent-a55a8c784aa3e72dd/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-15T16:47:44Z |
| .claude/worktrees/agent-a64fa146b8b5b93b0/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T04:03:30Z |
| .claude/worktrees/agent-a64fa146b8b5b93b0/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T04:03:30Z |
| .claude/worktrees/agent-a64fa146b8b5b93b0/experiments/_scratch/archive/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-19T12:42:50Z |
| .claude/worktrees/agent-a64fa146b8b5b93b0/experiments/_scratch/archive/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-19T12:42:50Z |
| .claude/worktrees/agent-a71d1c708f3f74022/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T04:31:06Z |
| .claude/worktrees/agent-a71d1c708f3f74022/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T04:31:06Z |
| .claude/worktrees/agent-a7a8054724ee5a5fa/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-23T12:21:47Z |
| .claude/worktrees/agent-a7a8054724ee5a5fa/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-23T12:21:47Z |
| .claude/worktrees/agent-a88b472a7e0dd417b/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | 2026-11-15T16:47:23Z |
| .claude/worktrees/agent-a88b472a7e0dd417b/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-15T16:47:23Z |
| .claude/worktrees/agent-a8a655df6017ce8d1/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T03:58:11Z |
| .claude/worktrees/agent-a8a655df6017ce8d1/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T03:58:11Z |
| .claude/worktrees/agent-a8a655df6017ce8d1/experiments/_scratch/arch/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T09:26:34Z |
| .claude/worktrees/agent-a8a655df6017ce8d1/experiments/_scratch/arch/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T09:26:34Z |
| .claude/worktrees/agent-a91c79a181109bb9c/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-16T02:30:02Z |
| .claude/worktrees/agent-a91c79a181109bb9c/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-15T12:36:59Z |
| .claude/worktrees/agent-a9976922e8c647b3b/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T03:56:08Z |
| .claude/worktrees/agent-a9976922e8c647b3b/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T03:56:09Z |
| .claude/worktrees/agent-aa8d259993f10c595/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T03:52:53Z |
| .claude/worktrees/agent-aa8d259993f10c595/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T03:52:53Z |
| .claude/worktrees/agent-aaf3e2e17ef8546e4/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-19T18:08:33Z |
| .claude/worktrees/agent-aaf3e2e17ef8546e4/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-19T16:23:57Z |
| .claude/worktrees/agent-ab0efbf6bb233cc02/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-21T17:46:52Z |
| .claude/worktrees/agent-ab0efbf6bb233cc02/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T04:21:55Z |
| .claude/worktrees/agent-ab0efbf6bb233cc02/experiments/_scratch/arch/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T20:35:59Z |
| .claude/worktrees/agent-ab0efbf6bb233cc02/experiments/_scratch/arch/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T20:35:59Z |
| .claude/worktrees/agent-ab0efbf6bb233cc02/experiments/_scratch/old244/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-20T12:14:58Z |
| .claude/worktrees/agent-ab0efbf6bb233cc02/experiments/_scratch/old244/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-20T12:14:58Z |
| .claude/worktrees/agent-ab0efbf6bb233cc02/experiments/_scratch/old4bb/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-20T05:11:05Z |
| .claude/worktrees/agent-ab0efbf6bb233cc02/experiments/_scratch/old4bb/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-20T05:11:05Z |
| .claude/worktrees/agent-ab85673ff3c4d1eb2/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T03:55:04Z |
| .claude/worktrees/agent-ab85673ff3c4d1eb2/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T03:55:04Z |
| .claude/worktrees/agent-abf2602a3b28c64ac/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-23T12:46:02Z |
| .claude/worktrees/agent-abf2602a3b28c64ac/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-23T12:46:02Z |
| .claude/worktrees/agent-abf2602a3b28c64ac/experiments/_scratch/p10ii_s5_impl/regtree/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-22T13:11:10Z |
| .claude/worktrees/agent-abf2602a3b28c64ac/experiments/_scratch/p10ii_s5_impl/regtree/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-22T13:11:10Z |
| .claude/worktrees/agent-acd0bce1f7811562f/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-21T19:01:23Z |
| .claude/worktrees/agent-acd0bce1f7811562f/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T04:17:14Z |
| .claude/worktrees/agent-acd0bce1f7811562f/experiments/_scratch/clone/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-20T19:10:14Z |
| .claude/worktrees/agent-acd0bce1f7811562f/experiments/_scratch/clone/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-20T19:10:14Z |
| .claude/worktrees/agent-ad1ab069e2b7518c5/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-23T12:51:17Z |
| .claude/worktrees/agent-ad1ab069e2b7518c5/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-23T12:51:17Z |
| .claude/worktrees/agent-afc8a4b295465fecc/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | 2026-11-15T13:47:27Z |
| .claude/worktrees/agent-afc8a4b295465fecc/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-15T12:07:07Z |
| .claude/worktrees/arborlm-consolidation-experiment-2b31c1/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-25T11:37:33Z |
| .claude/worktrees/arborlm-consolidation-experiment-2b31c1/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-15T10:53:00Z |
| .claude/worktrees/concept-diagram/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | 2026-11-17T03:34:48Z |
| .claude/worktrees/concept-diagram/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-17T03:34:48Z |
| .claude/worktrees/m0-spec-push-20261126/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-26T21:47:40Z |
| .claude/worktrees/m0-spec-push-20261126/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-26T21:47:38Z |
| .claude/worktrees/p10-design/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 526 | 2026-11-15T12:41:31Z |
| .claude/worktrees/p10-design/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-15T06:34:19Z |
| .claude/worktrees/p10-i-design/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-17T21:05:07Z |
| .claude/worktrees/p10-i-design/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-16T21:02:28Z |
| .claude/worktrees/p10-i-s2-d0-20261124/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-25T03:06:31Z |
| .claude/worktrees/p10-i-s2-d0-20261124/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-25T03:06:31Z |
| .claude/worktrees/p10-i-s2-d1-20261125/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-25T12:08:01Z |
| .claude/worktrees/p10-i-s2-d1-20261125/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-25T12:08:01Z |
| .claude/worktrees/p10-integration-check/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-16T21:12:14Z |
| .claude/worktrees/p10-integration-check/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-16T21:12:14Z |
| experiments/_scratch/audit-p10is0/copy/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T09:08:38Z |
| experiments/_scratch/audit-p10is0/copy/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T09:08:38Z |
| experiments/_scratch/audit-p10is1/copy/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T09:19:24Z |
| experiments/_scratch/audit-p10is1/copy/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T09:19:24Z |
| experiments/_scratch/audit-p10is1/copy2/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T10:09:40Z |
| experiments/_scratch/audit-p10is1/copy2/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T10:09:40Z |
| experiments/_scratch/audit-p10is2-partq/a12/repo/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T10:19:36Z |
| experiments/_scratch/audit-p10is2-partq/a12/repo/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T10:19:36Z |
| experiments/_scratch/audit-p10is2-partq/copy/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T09:07:36Z |
| experiments/_scratch/audit-p10is2-partq/copy/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T09:07:36Z |
| experiments/_scratch/audit-p10is2-partq/copy2/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T10:19:36Z |
| experiments/_scratch/audit-p10is2-partq/copy2/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T10:19:36Z |
| experiments/_scratch/audit-p10is3/clone/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T04:50:25Z |
| experiments/_scratch/audit-p10is3/clone/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T04:50:25Z |
| experiments/_scratch/audit-p10is3/code/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T04:33:37Z |
| experiments/_scratch/audit-p10is3/code/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T04:33:37Z |
| experiments/_scratch/audit-p10is3/code2/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T08:54:40Z |
| experiments/_scratch/audit-p10is3/code2/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T08:54:40Z |
| experiments/_scratch/audit-p10is3/frozen_repo/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-18T08:54:40Z |
| experiments/_scratch/audit-p10is3/frozen_repo/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-18T08:54:40Z |
| experiments/_scratch/audit-p10is5/code/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-19T00:12:20Z |
| experiments/_scratch/audit-p10is5/code/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-19T00:12:20Z |
| experiments/_scratch/audits/audit_p10iis5_4_work/copy/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-25T04:56:40Z |
| experiments/_scratch/audits/audit_p10iis5_4_work/copy/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-25T04:56:40Z |
| experiments/_scratch/m0_d0b_inventory_20261130/download_ledger_refs.txt | 12,486 | 2026-11-30T21:36:21Z |
| experiments/_scratch/p10is2_audit10_clone/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-21T20:12:11Z |
| experiments/_scratch/p10is2_audit10_clone/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-21T08:47:06Z |
| experiments/_scratch/p10is2_audit12_plant/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 10,586 | 2026-11-21T20:12:53Z |
| experiments/_scratch/p10is2_audit12_plant/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-21T20:12:53Z |
| experiments/_scratch/s0-merge-check/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-21T01:06:13Z |
| experiments/_scratch/s0-merge-check/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-21T01:06:13Z |
| experiments/_scratch/seed_registry_r5/tree_impl/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-20T05:34:33Z |
| experiments/_scratch/seed_registry_r5/tree_impl/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-20T05:34:33Z |
| experiments/_scratch/seed_registry_r5/tree_main/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-20T04:56:17Z |
| experiments/_scratch/seed_registry_r5/tree_main/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-20T04:56:17Z |
| experiments/_scratch/seed_registry_r5/tree_main_fix/docs/reviews/p10-design-2026-11-15/DOWNLOAD_LEDGER.md | 9,606 | 2026-11-20T05:41:38Z |
| experiments/_scratch/seed_registry_r5/tree_main_fix/docs/reviews/p10-design-2026-11-15/adr-0022-review/web/tatoeba/downloads_page.html | 316,939 | 2026-11-20T05:41:38Z |
| experiments/m0_env_20261130/lib/python3.12/site-packages/huggingface_hub/__pycache__/_snapshot_download.cpython-312.pyc | 14,838 | 2026-11-30T21:36:01Z |
| experiments/m0_env_20261130/lib/python3.12/site-packages/huggingface_hub/__pycache__/file_download.cpython-312.pyc | 71,808 | 2026-11-30T21:36:01Z |
| experiments/m0_env_20261130/lib/python3.12/site-packages/huggingface_hub/_snapshot_download.py | 16,166 | 2026-11-16T02:29:19Z |
| experiments/m0_env_20261130/lib/python3.12/site-packages/huggingface_hub/cli/download.py | 7,115 | 2026-11-16T02:29:19Z |
| experiments/m0_env_20261130/lib/python3.12/site-packages/huggingface_hub/commands/download.py | 8,310 | 2026-11-16T02:29:19Z |
| experiments/m0_env_20261130/lib/python3.12/site-packages/huggingface_hub/file_download.py | 78,926 | 2026-11-16T02:29:19Z |
| experiments/m0_env_20261130/lib/python3.12/site-packages/transformers/commands/download.py | 2,395 | 2026-11-16T02:29:19Z |
| experiments/m0_env_20261130_b/lib/python3.12/site-packages/huggingface_hub/__pycache__/_snapshot_download.cpython-312.pyc | 14,840 | 2026-11-30T21:38:23Z |
| experiments/m0_env_20261130_b/lib/python3.12/site-packages/huggingface_hub/__pycache__/file_download.cpython-312.pyc | 71,810 | 2026-11-30T21:38:22Z |
| experiments/m0_env_20261130_b/lib/python3.12/site-packages/huggingface_hub/_snapshot_download.py | 16,166 | 2026-11-16T02:29:19Z |
| experiments/m0_env_20261130_b/lib/python3.12/site-packages/huggingface_hub/cli/download.py | 7,115 | 2026-11-16T02:29:19Z |
| experiments/m0_env_20261130_b/lib/python3.12/site-packages/huggingface_hub/commands/download.py | 8,310 | 2026-11-16T02:29:19Z |
| experiments/m0_env_20261130_b/lib/python3.12/site-packages/huggingface_hub/file_download.py | 78,926 | 2026-11-16T02:29:19Z |
| experiments/m0_env_20261130_b/lib/python3.12/site-packages/transformers/commands/download.py | 2,395 | 2026-11-16T02:29:19Z |
