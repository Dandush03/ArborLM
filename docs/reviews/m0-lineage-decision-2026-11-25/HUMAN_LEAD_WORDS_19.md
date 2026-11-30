# M0: the human lead's ruling on the download ledger and the go-ahead to fetch model set B (2026-11-30)

Recorded by the scientific lead (Claude Fable 5.2). The human lead's words are quoted exactly.

## What was put to the human lead

The source-level verification of set B (`docs/reviews/adr-0033-m0-2026-11-20/source_verification_2026-11-30/`), the package stage D0a, the clerk's download inventory and the independent judgement of its stop candidates (`d0b_download_inventory_2026-11-30/`, `d0b_stop_candidates_audit_2026-11-30/`): no data or experiment file is an unrecorded download; 53 entries of the machine's shared package cache (252,068,063 bytes unpacked) and 26,368,440 bytes of package-index metadata were fetched after 2026-11-15 with no ledger row, their owner unresolved; set B fits under the limit in every case. The lead recommended four things: (1) count WikiText-2 (7,030,741 bytes; ADR-0033 choice 14); (2) count the 53 entries and the index metadata as a recorded ledger gap with their owner stated as unresolved, not as an engineering stop; (3) ledger every package fetch from now on, including analysis tools fetched on the fly; (4) then fetch set B: the four models at the pinned revisions, allowlisted files only, each with a ledger row written before the fetch and each hash checked after.

The question asked: "Do you agree to count those items conservatively, ledger all packages from now on, and fetch set B, or do you want to discuss the ledger rule first?"

## The human lead's words

> Yes, count and fetch

## The lead's reading

- **ADR-0033 choice 14:** the WikiText-2 bytes count against the limit.
- **The ledger gap:** the 53 unowned cache entries and the index metadata are entered in M0's ledger as counted, owner unresolved. He rules it a recorded gap and not an engineering stop. The 235,815 bytes the source verification read from the model repositories are entered too.
- **From now on** every package fetch for this project gets a ledger row, including tools fetched with `uv run --with`.
- **The fetch of set B is authorised:** `Qwen/Qwen2.5-0.5B-Instruct` at `7ae557604adf67be50417f59c2c2f167def9a775`, `Qwen/Qwen2.5-1.5B-Instruct` at `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, `Qwen/Qwen2.5-7B-Instruct` at `a09a35458c702b33eeacc393d103063234e8bc28`, `zai-org/GLM-4-9B-0414` at `645b8482494e31b6b752272bf7f7f273ef0f3caf`; the allowlisted files only (38,162,000,477 bytes by the listing); by plain HTTPS at the pinned revision, never the hub's chunked transfer; one ledger row per file written before its fetch and completed after; every weight file's SHA-256 checked against the listing; the fetch code refuses above the limit of 50,000,000,000 bytes and above M0's ceiling.
- **Not authorised by these words:** any dataset fetch (ADR-0033 choice 7, ANLI's licence, is not decided); loading or running a model beyond what stage G-load specifies, which waits for the precision addendum he was promised; any model score on any item.

Astra review: NOT_PERFORMED
