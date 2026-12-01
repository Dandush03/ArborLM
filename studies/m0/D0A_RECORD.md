# M0 stage D0a record: packages resolved and installed (2026-11-30)

Self-check by the implementer (Sonnet 5.5). Not an independent review, not Astra validation, not human approval. Nothing here is a success claim. Route: ADR-0033 choice 8, option 2 (human lead, 2026-11-27; `HUMAN_LEAD_WORDS_15.md`). No model, tokenizer or dataset file was fetched. Nothing was committed or staged.

## Environment and tools
- Worktree `/Users/daniellaloush/dandush03/ArborLM/.claude/worktrees/agent-a0c9d741ea96ce52f`, branch `claude/m0-impl`. `uv 0.12.15 (d35f1f270 2026-09-15 aarch64-apple-darwin)`. CPython 3.12.14. macOS arm64.
- `uv.lock` SHA-256 `07c61871ce8a049deb83a0c353aae4ac75c193023433b86ade1581921a2af761`, `pyproject.toml` `d1be91a1c7e96595fae93616672f0935701aa6e9ec82c665950e5511b29d0439`; `git diff --stat -- uv.lock pyproject.toml` is empty (measured), hashes unchanged.
- New environment (git-ignored; verified with `git check-ignore`): `/Users/daniellaloush/dandush03/ArborLM/experiments/m0_env_20261130/`. Scratch (git-ignored): `/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_d0a_20261130/` (dry-run and install logs, `wheel_selection.json`, `verify*.py/.out`, `freeze.out`).

## Files written (SHA-256)
| File | SHA-256 |
|---|---|
| `studies/m0/requirements-m0.in` (the five ADR section 5 pins, nothing else) | `bb4c94cccc691d830a31d7e65f3812fd3f483247d73dfbef85c47fab6bc80fc2` |
| `studies/m0/constraints-m0-from-lock.txt` (23 `name==version` lines from `uv.lock`, plus 2 comment lines) | `ebeff8c6baf1f91bfd994bf68fa58effb952d0b066bd73cf01fd36d0fbc202e0` |
| `studies/m0/requirements-m0.txt` (25 packages, 689 `--hash` lines; the file of record for the freeze) | `df0172f1b489af3dd30c4f40a77360e5a9e9af3b17384519577aae60c023d6b6` |
| `studies/m0/requirements-m0-torch.in` (`torch==2.8.0`; a deviation, see below) | `6b537d1fa2be15cd4fbcec3bc11c801ec28b2a5e411c65db2039668599521a45` |
| `studies/m0/DOWNLOAD_LEDGER_M0.md` (hash at the time of writing this record; the lead may edit it) | `57c381ba726bbc5df592659a0aee080e408583b0f4b0efdfb155369024bc7960` |

## Deviation and one decision for the lead
The brief says `requirements-m0.in` holds the five pins and nothing else, and also that the environment must be self-contained with `torch` at the locked version and hash. Constraints do not add packages, so a compile of the five pins alone omits `torch`. To satisfy both, `torch==2.8.0` is in a second input file, `requirements-m0-torch.in`, compiled together with the first. The five-pin file is exactly as asked. A compile of the five pins alone (kept in scratch, `five_only.txt`) also resolves, without torch, to the same versions for the 14 new packages. **PENDING LEAD REVIEW:** the lead decides whether the second input file is acceptable and whether the freeze list at F names it (it is an input of `requirements-m0.txt`, not an installed file).
Also for the lead: `psutil` (in the lock; ADR section 14 mentions memory limits) is not in the M0 environment, because it is not one of the pins and nothing requires it. No `--exclude-newer` was used (the brief gave none; the P10-S2 precedent used 2026-11-01). As a result `regex` 2026.11.30 (published today) and `certifi` 2026.11.20 are in the set. Resolution and installation were done once; nothing was selected between alternatives.

## Commands run (all with `timeout`)
1. `uv --version`
2. Generated the constraints file from `uv.lock` with a one-off `python3` script (`tomllib`; every package except `arborlm`; the lock's `torch 2.8.0+cpu` Linux entry read as `2.8.0`).
3. Dry compile (five pins only, to scratch): `uv pip compile --generate-hashes --python-version 3.12 --python-platform aarch64-apple-darwin -c studies/m0/constraints-m0-from-lock.txt studies/m0/requirements-m0.in -o <scratch>/five_only.txt`
4. **Resolution of record:** `uv pip compile --generate-hashes --python-version 3.12 --python-platform aarch64-apple-darwin -c studies/m0/constraints-m0-from-lock.txt studies/m0/requirements-m0.in studies/m0/requirements-m0-torch.in -o studies/m0/requirements-m0.txt` (exact command also in the output file's header). The resolver satisfied all five pins with the lock's constraints; no pin was loosened.
5. `uv venv --python 3.12 /Users/daniellaloush/dandush03/ArborLM/experiments/m0_env_20261130`
6. `uv pip install --dry-run -v --require-hashes -r studies/m0/requirements-m0.txt --python <env>/bin/python` (selected wheels; "Would download 1 package", "Would install 25 packages").
7. A one-off script read the selected wheels' URL, size and SHA-256 from `https://pypi.org/pypi/<package>/<version>/json` (25 metadata requests, no wheel fetch) and checked that every selected wheel's SHA-256 is in `requirements-m0.txt`. Ledger rows were written from it before the install.
8. **Install:** `uv pip install -v --require-hashes -r studies/m0/requirements-m0.txt --python <env>/bin/python` (rc 0; `Prepared 1 package in 618ms`, `Installed 25 packages in 464ms`).
9. Verification with the network off: `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 <env>/bin/python -I -W default verify.py` and `verify_b.py`; `uv pip check --python <env>/bin/python`; `uv pip list --format freeze`.
10. `git diff --stat -- uv.lock pyproject.toml`; `uv run --locked --offline python -c ...` in the worktree.
Note on "network off": `HF_HUB_OFFLINE` and `TRANSFORMERS_OFFLINE` were set; the machine's network was not disabled, and the verification scripts load no file from any hub.

## Resolved list (25 packages; all pinned with hashes)
Locked = in `uv.lock` at exactly this version (hashes of the locked wheel(s) are among the file's hashes). New = not in the lock.

| Package | Version | Status | In ADR section 5's table? |
|---|---|---|---|
| transformers | 4.57.1 | new | yes (pin) |
| tokenizers | 0.22.1 | new | yes (pin) |
| safetensors | 0.6.2 | new | yes (pin) |
| huggingface-hub | 0.35.3 | new | yes (pin) |
| numpy | 2.3.3 | new | yes (pin) |
| regex | 2026.11.30 | new | yes ("resolver dependencies") |
| pyyaml | 6.0.4 | new | yes (same) |
| tqdm | 4.70.1 | new | yes (same) |
| requests | 2.34.2 | new | yes (same) |
| certifi | 2026.11.20 | new | not named: `requests` family |
| charset-normalizer | 3.5.3 | new | not named: `requests` family |
| idna | 3.20 | new | not named: `requests` family |
| urllib3 | 2.8.0 | new | not named: `requests` family |
| hf-xet | 1.8.0 | new | **not named** (required by `huggingface-hub` 0.35.3 on arm64) |
| torch | 2.8.0 | locked (same version; macOS arm64 wheel SHA-256 `619c2869db3ada2c0105487ba21b5008defcc472d23f8b80ed91ac4a380283b0` is in the file) | named as the platform's torch |
| filelock | 4.2.10 | locked | no (torch / hub dependency) |
| fsspec | 2026.9.0 | locked | no (same) |
| jinja2 | 3.1.6 | locked | no (ADR expected it in the lock: confirmed) |
| markupsafe | 3.0.4 | locked | no |
| mpmath | 1.3.0 | locked | no |
| networkx | 3.7 | locked | no |
| packaging | 26.3 | locked | no |
| setuptools | 84.2.1 | locked | no |
| sympy | 1.14.0 | locked | no |
| typing-extensions | 4.16.0 | locked | no |

Every shared package equals the lock's version (checked by script against `uv.lock`; `torch` 2.8.0 was not re-resolved). Not in the ADR's table: `hf-xet` and `certifi`, `charset-normalizer`, `idna`, `urllib3` (all new), plus the locked torch dependencies. `psutil` and `pyarrow` (in the lock) are not in this environment.
The requirements file lists every published wheel and sdist hash of each pin (689 hash lines), so `--require-hashes` accepts any listed file; the installed files are the ones in `DOWNLOAD_LEDGER_M0.md` (the `numpy` wheel picked is `numpy-2.3.3-cp312-cp312-macosx_14_0_arm64.whl`, `charset-normalizer` `...macosx_10_13_universal2.whl`).

## Downloads and ledger (details in `studies/m0/DOWNLOAD_LEDGER_M0.md`)
- uv's own output: only `regex` was fetched (297,802 bytes, wheel size; `uv` prints no byte counts). Torch and the other 23 packages: "Registry requirement already cached", no transfer by this install.
- Ledger: 14 rows, one per new wheel, written before the install; total of the 14 wheels 25,981,210 bytes. Starting total 1,502,260,446 (ADR figure, unconfirmed pending the clerk's inventory). After: conservative 1,528,241,656; minimal (regex only) 1,502,558,248. Limit 50,000,000,000; M0 ceiling about 41.8 GB: not approached.
- The cached wheels pre-date this task (uv cache mtimes 2026-09-17 to 2026-11-23). Whether those earlier fetches (for example certifi, pyyaml, charset-normalizer, hf-xet, tqdm) have ledger rows is for the clerk's inventory. This ledger counts them regardless.

## Verification outputs (measured, in `m0_env_20261130`, `-I -W default`, `HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`)
```
torch 2.8.0 | transformers 4.57.1 | tokenizers 0.22.1 | safetensors 0.6.2
huggingface_hub 0.35.3 | numpy 2.3.3 | jinja2 3.1.6
mps available True built True
Qwen2ForCausalLM -> transformers.models.qwen2.modeling_qwen2.Qwen2ForCausalLM
Glm4ForCausalLM  -> transformers.models.glm4.modeling_glm4.Glm4ForCausalLM
```
`uv pip check`: "Checked 25 packages in 1ms / All installed packages are compatible".

Tiny random models (no download, no pretrained weights; 2 layers, hidden 32, intermediate 64, 4 heads, 2 KV heads, vocab 100, max positions 64, seed 0; input ids 0..9; one forward pass, `eval`, `no_grad`). Dtypes read from `model.parameters()` and `model.buffers()` after the cast:

| Model | Device, dtype | Logits | Finite | Parameter dtypes (all tensors) | Buffer dtypes | Parameters |
|---|---|---|---|---|---|---|
| Qwen2 | CPU, float32 | (1,10,100) float32 | True | float32 only (27 tensors) | float32 | 25,120 |
| Qwen2 | MPS, bfloat16 | (1,10,100) bfloat16 | True | bfloat16 only (27 tensors) | bfloat16 | 25,120 |
| Glm4 | CPU, float32 | (1,10,100) float32 | True | float32 only (29 tensors) | float32 | 25,248 |
| Glm4 | MPS, bfloat16 | (1,10,100) bfloat16 | True | bfloat16 only (29 tensors) | bfloat16 | 25,248 |

No warning was printed in any verification run (`-W default`). This is a smoke check of the environment: it says the classes construct and run once on tiny random weights on both devices. It is not the load gate and says nothing about the real models, their numerics, or bfloat16 behaviour at size.

## Locked environment unchanged (measured)
`uv run --locked --offline python -c "import torch; ..."` printed `2.8.0` and `no transformers: No module named 'transformers'`, with torch's own warning `Failed to initialize NumPy: No module named 'numpy'` (the locked environment has no numpy, as the source verification said). `git status` shows only the new `studies/m0/` files from this stage (plus a pre-existing untracked `tests/test_m0_m1_fix3_capacity.py.bak2`, not mine).

## What failed (kept)
1. First tiny Glm4 run (`verify.py`, in scratch, output `verify.out`): `AssertionError: Padding_idx must be within num_embeddings` at `Glm4Model.__init__`. Cause: `Glm4Config`'s default `pad_token_id` (151329) exceeds my tiny vocab of 100; my test config, not the environment. Rerun as a new file `verify_b.py` with `pad_token_id=0` and `head_dim=8`: passed (table above). The Qwen2 part of the first run passed and is the table's Qwen2 rows.
2. Nothing else failed. The pip check and the install returned 0.

## Things the lead may wish to check
- The hash file allows sdists of the pins (for example `pyyaml`, `regex`) because `uv pip compile --generate-hashes` lists them; `uv` chose binary wheels here. Passing `--only-binary :all:` at install would forbid a source build; it was not used because the brief did not ask for it.
- `requests`, `urllib3`, `idna`, `certifi` are used by `huggingface-hub`; with `HF_HUB_OFFLINE=1` nothing here uses the network.
