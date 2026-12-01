# M0 stage D0a record, attempt 2 (2026-11-30)

Self-check by the implementer (Sonnet 5.5); not independent review, not Astra validation, not human approval; no success claim. Attempt 1 (`D0A_RECORD.md`, `requirements-m0.txt`, `m0_env_20261130/`) is unchanged and kept. Reason for attempt 2: lead ruling that the resolved set may not include a release from the last two weeks (attempt 1 took `regex` 2026.11.30, published the same day), with the cutoff of the P10-S2 precedent type. No model, tokenizer or dataset was fetched. Nothing committed or staged.

## Command of record (uv 0.12.15; run from the worktree root)
`uv pip compile --generate-hashes --python-version 3.12 --python-platform aarch64-apple-darwin --exclude-newer 2026-11-16T00:00:00Z -c studies/m0/constraints-m0-from-lock.txt studies/m0/requirements-m0.in studies/m0/requirements-m0-torch.in -o studies/m0/requirements-m0-v2.txt` (rc 0; the same command appears in the output file's header). Same five pins, same constraints from the lock, same extra `torch==2.8.0` input. The five pins and every locked version resolved under the cutoff; nothing was loosened.
Then: `uv venv --python 3.12 .../experiments/m0_env_20261130_b`; `uv pip install --dry-run -v --require-hashes -r studies/m0/requirements-m0-v2.txt --python <env>/bin/python`; ledger rows (appended to `DOWNLOAD_LEDGER_M0.md`, section "Attempt 2 (file of record)") written before the install; `uv pip install -v --require-hashes -r studies/m0/requirements-m0-v2.txt --python <env>/bin/python` (rc 0; `Prepared 1 package in 677ms`, `Installed 25 packages in 267ms`).
Environment: `/Users/daniellaloush/dandush03/ArborLM/experiments/m0_env_20261130_b/` (git-ignored). Scratch: `experiments/_scratch/m0_d0a_20261130/` (`compile_v2.out`, `dryrun_v2.out`, `install_v2.out`, `wheel_selection_v2.json`, `verify_v2.py/.out`, `pipcheck_v2.out`).

## What changed from attempt 1 (4 of 25 packages; publication dates from PyPI JSON, earliest file upload, UTC)
| Package | Attempt 1 | Published | Attempt 2 (file of record) | Published |
|---|---|---|---|---|
| regex | 2026.11.30 | 2026-11-30 | 2026.11.15 | 2026-11-15 |
| certifi | 2026.11.20 | 2026-11-20 | 2026.10.23 | 2026-10-23 |
| charset-normalizer | 3.5.3 | 2026-11-23 | 3.5.2 | 2026-09-30 |
| pyyaml | 6.0.4 | 2026-11-20 | 6.0.3 | 2025-09-25 |

The other 21 packages are identical: the five pins (transformers 4.57.1, tokenizers 0.22.1, safetensors 0.6.2, huggingface-hub 0.35.3, numpy 2.3.3), hf-xet 1.8.0, idna 3.20, requests 2.34.2, tqdm 4.70.1, urllib3 2.8.0, and the 11 locked packages at the lock's versions (torch 2.8.0, filelock 4.2.10, fsspec 2026.9.0, jinja2 3.1.6, markupsafe 3.0.4, mpmath 1.3.0, networkx 3.7, packaging 26.3, setuptools 84.2.1, sympy 1.14.0, typing-extensions 4.16.0). Note: the cutoff 2026-11-16 is a date, not a "14 days before today" computation; regex 2026.11.15 is one day inside it. Whether that satisfies the lead's "last two weeks" wording is the lead's reading (today is 2026-11-30, so everything before 2026-11-16 is at least 14 days old).

## Hashes (SHA-256)
| File | SHA-256 |
|---|---|
| `studies/m0/requirements-m0-v2.txt` (file of record) | `250e0b09003b11b51c75aab8c74f080fa8918a6f34752e4049a6de346295489c` |
| `studies/m0/requirements-m0.txt` (attempt 1, unchanged) | `df0172f1b489af3dd30c4f40a77360e5a9e9af3b17384519577aae60c023d6b6` |
| `studies/m0/requirements-m0.in` / `-torch.in` / `constraints-m0-from-lock.txt` (unchanged inputs) | `bb4c94cc...fc2` / `6b537d1f...a45` / `ebeff8c6...2e0` (full values in `D0A_RECORD.md`) |
| `studies/m0/DOWNLOAD_LEDGER_M0.md` (after attempt-2 rows appended, at this writing) | `34af9725a974a8d66fa88c67c0970b6ba4e1c779cccf089407d9ff1501efc9a5` |
| `uv.lock` / `pyproject.toml` | `07c61871...2af761` / `d1be91a1...439` (unchanged) |

## Ledger (details in the ledger's attempt 2 section)
Only `regex` 2026.11.15 was transferred (294,428 bytes, wheel size; uv prints no byte count); the other 24 packages were "already cached". Conservative total, attempt 2 (14 new wheels at full size, 25,958,573 bytes, from the ADR's unconfirmed start 1,502,260,446): **1,528,219,019**. Minimal (regex only): 1,502,554,874. If attempt 1's real fetch (regex 2026.11.30, 297,802 bytes) is added too: conservative 1,528,516,821, minimal 1,502,852,676. All far below 50,000,000,000 and M0's ceiling (about 41.8 GB).

## Verification, measured in `m0_env_20261130_b`, `-I -W default`, `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`
```
torch 2.8.0 | transformers 4.57.1 | tokenizers 0.22.1 | safetensors 0.6.2
huggingface_hub 0.35.3 | numpy 2.3.3 | jinja2 3.1.6
mps available True built True
Qwen2ForCausalLM -> transformers.models.qwen2.modeling_qwen2.Qwen2ForCausalLM
Glm4ForCausalLM  -> transformers.models.glm4.modeling_glm4.Glm4ForCausalLM
```
`uv pip check`: "Checked 25 packages in 0.95ms / All installed packages are compatible".
Tiny random models (2 layers, hidden 32, intermediate 64, 4 heads, 2 KV heads, vocab 100, seed 0, ids 0..9; Glm4 with `head_dim=8`, `pad_token_id=0`; one forward pass; dtypes read from `parameters()` and `buffers()`):

| Model | Device, dtype | Logits | Finite | Parameter dtypes | Buffer dtypes |
|---|---|---|---|---|---|
| Qwen2 | CPU float32 | (1,10,100) float32 | True | float32 only (27 tensors, 25,120 params) | float32 |
| Qwen2 | MPS bfloat16 | (1,10,100) bfloat16 | True | bfloat16 only (27 tensors) | bfloat16 |
| Glm4 | CPU float32 | (1,10,100) float32 | True | float32 only (29 tensors, 25,248 params) | float32 |
| Glm4 | MPS bfloat16 | (1,10,100) bfloat16 | True | bfloat16 only (29 tensors) | bfloat16 |

No warning printed. This is a smoke check of the environment, not the load gate.

## Lock untouched (measured)
`git diff --stat -- uv.lock pyproject.toml` is empty; hashes unchanged; `uv run --locked --offline python -c ...` prints torch `2.8.0` and `no transformers`.

## Failed
Nothing failed in attempt 2. (Attempt 1's tiny-Glm4 config error is recorded in `D0A_RECORD.md`; its fix, `pad_token_id=0`, was built in from the start here.) The two attempt-1 open points are unchanged: the second input file `requirements-m0-torch.in` was accepted by the lead; whether earlier cached wheels have ledger rows is for the clerk.
