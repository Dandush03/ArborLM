# M0 stage D0b: fetch code for model set B, notes

Written 2026-11-30 by the implementer (Claude Sonnet 5.5, `arbor-implementer` role, from session metadata). New files only: `studies/m0/fetch_models.py`, `studies/m0/build_fetch_plan_set_b.py`, `studies/m0/fetch_plan_set_b.json`, `tests/test_m0_fetch_models.py`, this file. **The code has not been run against the real hosts**: only against a local server on 127.0.0.1 (66 tests). Every check here is a self-check: not independent review, not Astra validation, not human approval. Astra review: NOT_PERFORMED.

Plan SHA-256: `2962e8932dbf2e68e49fbdffee0d52a683627ad80fd9d4679c62310b958a71b7` (measured on the file; also pinned in a test).

## 1. Where each sentence of ADR-0033 is implemented

### Section 4.1, "How files are fetched"

| ADR sentence | Code |
|---|---|
| "Weights are fetched by plain HTTPS resolve URLs at the pinned revision" | Plan URLs are `https://huggingface.co/<repo>/resolve/<40-char sha>/<path>`; `validate_plan` rejects any URL that is not that shape, not https, or on a host outside the list. `urllib` only; no hub client, no `hf_xet`. |
| "with resumable range requests" | `_one_request` sends `Range: bytes=<offset>-`, appends to `<dest>.part`; `fetch_file` re-reads the `.part` size after any failure and on restart. A 206 must carry a `Content-Range` that starts at the offset and has the planned total; a 200 is accepted only at offset 0; a 200 at a non-zero offset stops the file without touching the part (`failed_range_not_honoured`). |
| "never through the hub's chunked (Xet) transfer" | Nothing in the code imports or calls it. Note (from SOURCE_VERIFICATION section 5): the repositories are Xet-backed and the weight URLs redirect to `us.aws.cdn.hf.co/xet-bridge-us/...`; the plain range request is served through that bridge. Whether a multi-gigabyte resumable fetch behaves the same was not tested by that verification and is not tested here. |
| "the ledger counts transferred bytes" | `Account`: cumulative = plan start total + `bytes_counted` of every ledger row + live bytes. Bytes are added per chunk after they are written to disk, so bytes of a failed or interrupted attempt stay counted. Not counted: HTTP headers, redirect and error bodies, TLS overhead (the same convention as the source verification). |
| "One ledger row per file is written before the fetch and completed after it" | `fetch_file` writes a `started` row (time, repo, revision, path, URL, expected bytes, expected SHA-256, git blob id, cumulative before, resume offset, projected total) before the first request, and a closing row on every exit path (`completed`, `failed_hash`, `failed_size`, `failed_*`, `interrupted_deadline`, `interrupted_stop`, `refused_*`) in a `finally`. The brief asked for this for weights; it is done for every file, config class included, and for each repository listing read (class `listing`). Test `test_happy_path_rows_before_bytes_and_counts` has the server read the ledger at every request and asserts the `started` row was already there. |
| Rule 1: "refuses any fetch that would take the cumulative total above 50,000,000,000 bytes" | `Account.reserve`: counted + reserved (not-yet-fetched bytes of files in flight) + this file's remaining bytes must be at most the limit, else row `refused_limit`, no request, whole invocation stops. A backstop in `Account.transfer` raises if the live count ever passes the cap. |
| Rule 2: M0's own ceiling | Same check against the plan's `m0_ceiling_bytes` (row `refused_ceiling`). `validate_plan` recomputes the ceiling as start + models + dataset allowance + margin and refuses a plan whose stored value differs. The formula is the lead's (see section 3). |
| Rule 3: "the count never goes down" | The count is a sum of non-negative integers; nothing subtracts. Quarantining or never deleting a bad file does not change it. Tests `test_cumulative_never_decreases_across_rows`, `test_wrong_hash_kept_under_new_name_and_everything_stops`. |

### Section 4.2 (allowlist, pins)

| ADR sentence | Code |
|---|---|
| Allowlist: `.safetensors` weights, `model.safetensors.index.json`, `config.json`, `generation_config.json`, tokenizer files, `chat_template.jinja`, LICENSE | `ALLOWED_NAMES` plus the `.safetensors` suffix; top-level names only, nothing starting with a dot, no `/`. `tokenizer files` is read as exactly the names present in the four pinned listings: `tokenizer.json`, `tokenizer_config.json`, `vocab.json`, `merges.txt`, `special_tokens_map.json`. Anything else (`.py`, `.bin`, `.pt`, `.pkl`, `.gguf`, `README.md`, `added_tokens.json`, `tokenizer.model`) is refused at plan validation. |
| "No pickle file is loaded" | No pickle suffix is on the allowlist; the fetcher never opens a downloaded file with any loader (it reads bytes for hashing, and `json.loads` on three config files). |
| "each repository pinned by its full 40-character commit" | `validate_plan` requires `^[0-9a-f]{40}$`; URLs and the listing URL carry the full sha; if a response carries `X-Repo-Commit` it must equal the pin (`failed_wrong_commit`). |

### Section 5, "Repository code" paragraph

| ADR sentence | Code |
|---|---|
| "Before any weight is fetched the small configuration files are fetched at the pinned revision" | Phase `config` fetches every class-`config` file of a model (the small files, the tokenizer files, the index and the LICENSE) first. Phase `weights` fetches a model's weights only if the record file holds a `CONFIG_CHECK_PASSED` line for that model **and this plan's SHA-256** (`latest_config_status`); phase `all` does config then weights in one process. |
| "no `auto_map`" | `check_repository_code`: the key `auto_map` anywhere, at any depth, in `config.json`, `tokenizer_config.json` or `generation_config.json`. |
| "no custom tokenizer class" | `tokenizer_class`, if present in `tokenizer_config.json`, must be in the model's `allowed_tokenizer_classes` from the plan: `Qwen2Tokenizer` for the three Qwen models, `PreTrainedTokenizer` for GLM-4-9B-0414 (SOURCE_VERIFICATION sections 1-4: both are classes of the library). A file with no `tokenizer_class` key passes this item (not a custom class). |
| "no `.py` file in the repository listing that the loader would reference" | The listing is re-read from `https://huggingface.co/api/models/<repo>/tree/<sha>?recursive=true` (paged through `Link: rel="next"`, at most 10 pages of 2 MiB) and **any** path ending `.py` fails the model (stricter than "that the loader would reference": no judgement is made about which file is referenced). The listing is also compared with the plan: every planned file present; size equal; LFS oid equal to the planned SHA-256; git blob id equal for non-LFS files (`PLAN_MISMATCH` otherwise). |
| "`model_type` must be a class built into the pinned library" | `model_type` in `{qwen2, glm4}` (the plan's `allowed_model_types`, from SOURCE_VERIFICATION) **and** equal to that model's expected type (stricter than the ADR; a Qwen repository that says `glm4` fails). |
| "A model that fails is not downloaded; it is recorded as REFERENCE NOT RUNNABLE LOCALLY (NEEDS REPOSITORY CODE) and returns to the human lead" | Record line with that exact status and the reasons; the weights phase skips the model (`NO_CONFIG_RECORD` or the failing status). Other models continue. Nothing is approved or overridden by the code; there is no option to bypass. |

Other statuses of the config record (all block weights): `PLAN_MISMATCH` (listing differs from the plan), `CONFIG_HASH_MISMATCH` (a small file's SHA-256 or git blob id differs), `CONFIG_FETCH_INCOMPLETE`, `LISTING_UNAVAILABLE`. The code check runs only when every config-class file was fetched and verified.

### Section 13, stage D0b

D0b's clerk inventory and licence re-reading are not this code's job (done: the inventory and the source verification). The code covers "the repository-code check, then weights". Dataset files are not touched (not authorised by `HUMAN_LEAD_WORDS_19.md`).

## 2. Behaviour the brief listed, with the numbers chosen

| Item | What the code does | Number / choice and why |
|---|---|---|
| Plan hash | Refuses unless the plan file's SHA-256 equals `--expect-plan-sha256` (exit 3, before anything else); required except with `--dry-run` | |
| Per-file hashes | SHA-256 over the whole file after the last byte. Where the plan has a SHA-256 (all weights, LICENSE and config files read by the verification, GLM `tokenizer.json`) it must match. Where it is null (`merges.txt`, `tokenizer.json`, `vocab.json`, the two index files, GLM `special_tokens_map.json`) the SHA-256 is computed, written into the closing ledger row, and the **git blob SHA-1 from the listing is checked** (it is the only source hash for them). | The git-blob check is an addition: it gives those six file kinds a source comparison instead of none. |
| Mismatch | The bad `.part` is renamed to `<dest>.failed_hash.<UTC time>` (or `.failed_size.`); never deleted; row `failed_hash`; the group stops (all of the weights phase; the model's config group). | |
| Final rename | `os.replace(part, dest)` after fsync, inside the file's own destination directory. **This and the quarantine rename are the only moves in the code**, the single exception to the no-move rule the brief allows. | |
| Skip | A final file that exists and verifies is skipped, 0 bytes counted, row `skipped_complete` with its SHA-256. A final file that exists and does **not** verify is never overwritten or moved: row `refused_existing_final_mismatch`, stop. | Stopping is the conservative reading; the lead decides what to do with such a file. |
| Restart | The `.part` size is the resume offset. If the ledger holds fewer bytes for that part than are on disk (a process killed before its closing row), the difference is counted at once (row `reconciled_unledgered_part_bytes`). A part larger than the planned size is quarantined (`failed_oversize_part`). | Counting the unledgered difference is conservative. |
| Redirects | Followed by `urllib`, at most 5; the scheme must be https and the host in the list **at every hop**, else `refused_host` (not retried). | Allowed hosts: `huggingface.co` (resolve URLs, the API, and the 307 that stays on that host) and `us.aws.cdn.hf.co` (the weight redirect target the source verification saw, SOURCE_VERIFICATION section 5). Nothing else was observed, so nothing else is allowed. If the real fetch is sent to another host the file stops with `refused_host` and the lead decides whether to add it. |
| Credentials | No proxy handler (direct connection), no cookie processor, no auth handler, no token; the only request headers are `User-Agent`, `Accept`, `Accept-Encoding: identity`, `Range`. A test checks the server never sees `Cookie` or `Authorization`. TLS: the system certificate store (loads 123 CA certificates under the locked Python 3.12.14, measured). | |
| User-Agent | `range-fetch/1.0` | Generic, no person or project. A server that refuses unknown agents would show as HTTP 403 (not retried). |
| Request timeout | 60 s for connect and for every socket read | Long enough for a slow CDN edge, short enough to notice a stall. |
| Retries | Up to 6 retries after a failure, per file, **consecutive without progress** (a failure after at least one new byte resets the count), backoff `min(60, 2 * 2^(n-1))` s = 2, 4, 8, 16, 32, 60. Retried: network errors, timeouts, short responses, HTTP 429 and 5xx. Not retried: HTTP 4xx, refused host, TLS verification failure, size or range mismatch, wrong commit. | The worst case without progress is about 2 minutes of waiting plus 7 timeouts. With progress it can retry indefinitely, which the deadline bounds. |
| Deadline | `--deadline-seconds` is **required** (> 0) except for `--dry-run`. Checked at every chunk and in every backoff wait; on expiry each in-flight file writes a closing row `interrupted_deadline`, the part stays on disk, the summary says what was not started, exit code 2. | An invocation can overrun by at most one request timeout (60 s) if a read is blocked. |
| Parallelism | `--max-parallel` default 2 files at once. Admission uses counted + reserved, so two files in flight cannot together pass the limit. | Two keeps a single large shard from idling the link at its end without competing for bandwidth. |
| Chunk | 1 MiB reads; 8 MiB hash reads | |
| Progress | A line per file at most every 10 s: file, bytes done of size, percent, MB/s since the start of this attempt; `[start]`, `[retry]`, terminal status lines. File contents are never printed. | |
| Listing reservation | Admission check for each listing assumes 2 MiB (page cap); the actual bytes read are counted. | |
| Summary | Per model status, per file status and bytes this session, bytes counted this invocation, cumulative now, headroom under the limit and under the ceiling, requests made, exit code. It never says "success". | Exit code 0 only if every requested model reached `CONFIG_CHECK_PASSED` (phase config) or `WEIGHTS_FILES_HASH_CHECKED` (weights, all) with nothing unstarted; 2 if the deadline stopped it; 1 for any refusal or failure; 3 for refused start (plan hash, plan invalid, no deadline). |

Files written by a run: the ledger `studies/m0/DOWNLOAD_LEDGER_M0_models.jsonl` (default `--ledger`; JSON lines; its first line is a header holding the plan hash, the start total, the limit and the ceiling; a ledger of another plan is refused) and the record `studies/m0/FETCH_RECORD_M0_models.jsonl` (default `--record`; one line per model per phase). The existing markdown ledger `DOWNLOAD_LEDGER_M0.md` is not edited by the code; the lead copies the totals into it.

## 3. The starting total and the ceiling: arithmetic checked

Plan start (measured by adding the lead's seven components; the plan file holds each): 1,502,260,446 + 25,958,573 + 297,802 + 7,030,741 + 252,068,063 + 26,368,440 + 235,815 = **1,814,219,880**. Equal to the lead's figure. Checked against `STOP_CANDIDATES_AUDIT.md`: every component appears there with the same number (252,068,063; 26,368,440; 25,958,573 and 297,802; 7,030,741; 1,502,260,446). The audit's case 2 (1,535,547,562) plus 252,068,063, 26,368,440 and the source verification's 235,815 gives exactly the lead's total. Differences to report:

- The audit's table has no row for this exact combination; its case 5 adds 101,066,919 bytes of on-2026-11-15 cache entries that the lead's total leaves out.
- The audit prints the clerk's M0 ceiling, 41,814,260,923 (1,150,000,000 for packages and datasets, plus 1 GB, on a 1.50 GB start) and says cases 4-6 exceed it. The lead's formula here is start + models + 1,000,000,000 + 1,000,000,000 = 1,814,219,880 + 38,162,000,477 + 2,000,000,000 = **41,976,220,357**. The packages are already inside the start total, so the lead's formula has no package allowance. 41,976,220,357 is what the code enforces; it is the lead's rule, not mine, and it differs from the clerk's by 161,959,434.
- Attempt 2's regex wheel (294,428 bytes) is inside the 25,958,573 (all 14 wheels at full size); only attempt 1's regex (297,802) is added, so no wheel is counted twice.

Headroom after the models (analytical): 50,000,000,000 - 39,976,220,357 = 10,023,779,643 under the limit; 41,976,220,357 - 39,976,220,357 = 2,000,000,000 under the ceiling. The repository listings (a few KB each) and anything else counted during the fetch come out of the 2,000,000,000 ceiling margin, which the datasets would also use.

## 4. Left open by the ADR or the brief, and what was done

1. **Config class includes the tokenizer files.** The brief says `config` for the small files fetched first. The class holds everything that is not a `.safetensors` file: LICENSE, configs, the index, tokenizer files. That is 11.5 MB per Qwen model (7,031,645 of it `tokenizer.json`) and 20.0 MB for GLM (19,966,496 of it `tokenizer.json`, an LFS file), fetched and counted **before** the repository-code check. A model that fails the check has those bytes counted and kept (nothing deleted).
2. **The ledger holds the config phase too** (not only weights), and the listings. The plan total 38,162,000,477 does not include the listing bytes.
3. **Ceiling formula** is the lead's (section 3).
4. **`tokenizer_class` absent** passes; present and outside the model's list fails.
5. **Any `.py` in the listing fails**, not only those "the loader would reference".
6. **GLM template ambiguity** (SOURCE_VERIFICATION section 4, item 4): the allowlist includes `chat_template.jinja`, so both template texts will be on disk and the library will prefer the `.jinja` file. That is a load-stage (G-load) matter; the fetch only fetches both.
7. **Per-model `model_type` equality and the git blob check** are additions to the ADR (stricter, not weaker).
8. **A hash mismatch of a weight file stops the whole weights phase**; a hash mismatch of a config file stops only that model's group and the other models continue. The brief said "stop" for weights only.
9. **No `--cafile` option.** TLS uses the system store. If verification fails the file stops with `failed_tls_verification` (not retried).
10. **No fetch has been run**, so these are untested against the real service: the 302 to `us.aws.cdn.hf.co` honouring `Range` over multi-gigabyte files; signed redirect URLs expiring mid-file (a retry re-requests the resolve URL and gets a fresh one); rate limiting (HTTP 429 is retried with the backoff above); that the first-hop response carries `x-repo-commit` (checked only if present).
11. `mypy` (not required for these files; the project runs it on `src/arborlm` only) reports 6 typing complaints in the two new scripts (e.g. an instance assignment of `max_redirections`, `str | None` reassignments). Not fixed; no effect on behaviour. `ruff check` on the three code files is clean.

## 5. Commands

Dry run (no request, writes nothing):

```sh
cd /Users/daniellaloush/dandush03/ArborLM/.claude/worktrees/agent-a0c9d741ea96ce52f
uv run --locked python studies/m0/fetch_models.py --dry-run --expect-plan-sha256 2962e8932dbf2e68e49fbdffee0d52a683627ad80fd9d4679c62310b958a71b7
```

Config phase (all four models; the listing, the small files, the code check; 54,545,165 bytes plus listings):

```sh
uv run --locked python studies/m0/fetch_models.py --phase config --expect-plan-sha256 2962e8932dbf2e68e49fbdffee0d52a683627ad80fd9d4679c62310b958a71b7 --deadline-seconds 900
```

Weights phase (about 38.1 GB; safe to re-run: it resumes and skips finished files):

```sh
uv run --locked python studies/m0/fetch_models.py --phase weights --expect-plan-sha256 2962e8932dbf2e68e49fbdffee0d52a683627ad80fd9d4679c62310b958a71b7 --deadline-seconds 14400
```

Both write the ledger and record into `studies/m0/` of the directory they run in (use `--ledger` and `--record` to point elsewhere; a ledger is bound to one plan hash). Both create `/Users/daniellaloush/dandush03/ArborLM/data/m0/models/...` (git-ignored). The tests were run with `--basetemp` under `experiments/_scratch/m0_fetch_impl_20261130/`, and `uv run --locked --offline` was used here so that nothing could be fetched.
