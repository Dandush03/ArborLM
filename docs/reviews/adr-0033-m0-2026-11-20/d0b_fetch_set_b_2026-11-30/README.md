# M0 stage D0b: the fetch of model set B (2026-11-30)

By the coordinating lead (Claude Fable 5.2). A transfer record, not a scientific result. No model has been loaded or run.

- Authorised by the human lead on 2026-11-30 (`docs/reviews/m0-lineage-decision-2026-11-25/HUMAN_LEAD_WORDS_19.md`). Plan `studies/m0/fetch_plan_set_b.json` (SHA-256 `2962e893…71b7`): 40 allowlisted files, 38,162,000,477 bytes, four repositories at pinned 40-character revisions.
- Phase `config` (commit `b02dbe6d`): the small files of all four models fetched first; the repository-code check passed for all four (no `auto_map`, no `.py` file in the listing, the expected `model_type`, the allowed tokenizer class, every listed size equal to the plan). 54,552,403 bytes counted, listings included.
- Phase `weights`: 21 weight files, 38,107,455,312 bytes, plain HTTPS with range requests, two files at a time; started 16:41 and ended 17:17 local time, exit status 0, nothing on standard error, no retry recorded as failed. A ledger row was written before each file's first byte and completed after its last (`studies/m0/DOWNLOAD_LEDGER_M0_models.jsonl`, 89 rows; `studies/m0/FETCH_RECORD_M0_models.jsonl`).
- **Cumulative total after the fetch: 40,002,475,765 bytes** (start 1,814,219,880 by the human lead's ledger ruling); 9,997,524,235 under the limit of 50,000,000,000; 1,973,744,592 under M0's ceiling.
- Checked again by the lead with separate code after the fetch: all 40 files present at the plan's sizes (38,162,000,477 bytes in all); the SHA-256 of each of the 28 files that have a published or previously computed hash equals it (all 21 weight files against their LFS object ids); the other 12 small files have no SHA-256 at the source and were checked by the fetch code against their git blob ids.
- A reporting quirk, not a ledger error: the fetch code's end summary prints "bytes this session" per file as a running figure that exceeds some files' sizes; the ledger rows and the invocation total (38,107,455,312) are the file sizes.
- Files are at `data/m0/models/<repository>/<revision>/` in the main checkout (git-ignored).
- Not done: no model loaded; the precision of the loaded tensors not yet verified (stage G-load, which waits for the precision addendum); no dataset fetched (ADR-0033 choice 7 is not decided).

Astra review: NOT_PERFORMED
