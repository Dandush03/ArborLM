# M0 (ADR-0033) — source-level verification before any model is fetched

- Read on **2026-11-30, 21:21 to about 21:35 UTC**. Every figure below was read by `curl` over plain HTTPS (default `curl` User-Agent, no token, no hub client library, no summarising tool) and the response is saved under `raw/`.
- Run by: **Claude Fable 5.2 (`claude-fable-5-2`)**, as a delegated agent of the scientific lead's session. This is a Claude reading, not an Astra review and not an independent audit.
- **No weight file was fetched** (only the first 8 bytes and the JSON header of each `.safetensors` file, by HTTP range). **No dataset was fetched. No package was installed and no package file was fetched** (PyPI JSON metadata only). **Nothing was loaded or run.** Nothing here is a statement that any model loads, runs or meets any gate.
- The fourth model, `zai-org/GLM-4-9B-0414`, is verified here but its **inclusion is still to be confirmed by the human lead**; nothing of it beyond the small text files and header ranges listed in section 7 was read.

Astra review: NOT_PERFORMED

## 0. Summary table

| | Qwen2.5-0.5B-Instruct | Qwen2.5-1.5B-Instruct | Qwen2.5-7B-Instruct | GLM-4-9B-0414 (inclusion TO BE CONFIRMED) |
|---|---|---|---|---|
| Repository | `Qwen/Qwen2.5-0.5B-Instruct` | `Qwen/Qwen2.5-1.5B-Instruct` | `Qwen/Qwen2.5-7B-Instruct` | `zai-org/GLM-4-9B-0414` |
| Revision to pin (head of `main`) | `7ae557604adf67be50417f59c2c2f167def9a775` | `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` | `a09a35458c702b33eeacc393d103063234e8bc28` | `645b8482494e31b6b752272bf7f7f273ef0f3caf` |
| Head commit date; title | 2024-09-25T12:32:56Z; "Update metadata: Add library_name to Transformers (#2)" | 2024-09-25T12:32:50Z; "Update metadata: Add library_name to Transformers (#1)" | 2025-01-12T02:10:10Z; "Update README.md" | 2025-04-14T15:40:17Z; "final_2340" |
| `private` / `gated` / `disabled` | false / false / false | false / false / false | false / false / false | false / false / false |
| Allowlisted bytes | 999,597,690 | 3,098,967,011 | 15,242,799,511 | 18,820,636,265 |
| of which weights | 988,097,824 (1 file) | 3,087,467,144 (1 file) | 15,231,271,888 (4 files) | 18,800,618,456 (4 files) |
| Licence from the LICENSE text | Apache-2.0 | Apache-2.0 | Apache-2.0 | MIT |
| Copyright line | "Copyright 2024 Alibaba Cloud" | the same | the same | "Copyright (c) 2025 Zhipu AI" |
| LICENSE SHA-256 (bytes) | `832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e` (11,343) | the same file, byte-identical | the same file, byte-identical | `d08ac7b31e69ddf9845d56f2705325e69873f87b0b34b4bd53a3185428a784ae` (1,064) |
| Card licence tag (API) | `apache-2.0` (agrees) | `apache-2.0` (agrees) | `apache-2.0` (agrees) | `mit` (agrees) |
| Safetensors header dtypes | BF16, 290 of 290 tensors | BF16, 338 of 338 | BF16, 339 of 339 | BF16, 523 of 523 |
| Parameters from header shapes | 494,032,768 | 1,543,714,304 | 7,615,616,512 | 9,400,279,040 |
| `architectures` / `model_type` | `Qwen2ForCausalLM` / `qwen2` | `Qwen2ForCausalLM` / `qwen2` | `Qwen2ForCausalLM` / `qwen2` | `Glm4ForCausalLM` / `glm4` |
| `auto_map` in config or tokenizer config | absent | absent | absent | absent |
| `.py` files in the repository | 0 | 0 | 0 | 0 |
| Files not on the allowlist | `.gitattributes`, `README.md` | the same two | the same two | the same two |

Totals of allowlisted bytes: **four models 38,162,000,477; three Qwen models 19,341,364,212.** Weights alone, four models: 38,107,455,312 (ADR-0033 section 4.1 prints 38.11 GB, which is this weights-only figure).

## 1. `Qwen/Qwen2.5-0.5B-Instruct` (S₀, the student)

1. **Revision.** `sha` = `7ae557604adf67be50417f59c2c2f167def9a775` (40 characters), `lastModified` 2024-09-25T12:32:56.000Z, created 2024-09-16T11:52:46Z, `private` false, `gated` false. The commit list's first entry is the same commit (10 commits in all). ADR-0033's pointer `7ae55760…` agrees.
2. **Files.** 10 entries, no directory. Allowlisted: `LICENSE`, `config.json`, `generation_config.json`, `merges.txt`, `model.safetensors`, `tokenizer.json`, `tokenizer_config.json`, `vocab.json` = 999,597,690 bytes. Not on the allowlist, would not be fetched or loaded: `.gitattributes` (1,519), `README.md` (4,917). Only `model.safetensors` is an LFS file: SHA-256 `fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe`, 988,097,824 bytes. Full table in the appendix.
3. **Licence.** LICENSE at the pinned revision: 11,343 bytes, SHA-256 `832dd9e0…e92e`. Compared line by line with the canonical text fetched from `https://www.apache.org/licenses/LICENSE-2.0.txt` (11,358 bytes, saved): the only differences are the appendix line "Copyright [yyyy] [name of copyright owner]" replaced by "Copyright 2024 Alibaba Cloud", and no newline at the end of the file. **No clause beyond the standard Apache-2.0 text** (no naming clause, no use restriction). Card tag `apache-2.0` with a `license_link` to this file: tag and file agree.
4. **Loader facts.** `config.json` (659 bytes, SHA-256 `18e18afcaccafade98daf13a54092927904649e1dd4eba8299ab717d5d94ff45`): `architectures` `["Qwen2ForCausalLM"]`, `model_type` `qwen2`, no `auto_map`, `torch_dtype` `bfloat16`, `transformers_version` `4.43.1`, `vocab_size` 151,936, `hidden_size` 896, `num_hidden_layers` 24, `num_attention_heads` 14, `num_key_value_heads` 2, `intermediate_size` 4,864, `tie_word_embeddings` **true**, `max_position_embeddings` 32,768, `bos_token_id` 151643, `eos_token_id` 151645.
   `generation_config.json` (242 bytes, SHA-256 `e558847a8b4402616f1273797b015104dc266fe4b520056fca88823ba8f8ebe6`): `do_sample` **true**, `temperature` 0.7, `top_p` 0.8, `top_k` 20, `repetition_penalty` **1.1**, `eos_token_id` [151645, 151643], `pad_token_id` 151643, `bos_token_id` 151643, `transformers_version` 4.37.0. Greedy decoding must override all five sampling keys.
   `tokenizer_config.json` (7,305 bytes, SHA-256 `5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583`): `tokenizer_class` `Qwen2Tokenizer` (a class of the library, not repository code), no `auto_map`, `eos_token` `<|im_end|>`, `pad_token` `<|endoftext|>`, `bos_token` null, `add_bos_token` false, `model_max_length` 131,072, no `padding_side` key (the library default applies; ADR-0033 section 7 requires left padding, so it must be set explicitly). 22 added tokens, ids 151643 to 151664: `<|endoftext|>` 151643, `<|im_start|>` 151644, `<|im_end|>` 151645, then object, box, quad, vision, image and video markers (151646 to 151656, special), `<tool_call>`, `</tool_call>`, `<|fim_*|>`, `<|repo_name|>`, `<|file_sep|>` (151657 to 151664, not special). The chat template is inside this file (2,507 characters); there is no `chat_template.jinja`. Its default system message, inserted when the first message is not a system message: **"You are Qwen, created by Alibaba Cloud. You are a helpful assistant."** The template has no thinking switch. The generation prompt is `<|im_start|>assistant\n`.
   No `.py` file exists in the repository at this revision.
5. **Safetensors header.** `model.safetensors`: header length N = 32,280 bytes; 290 tensors, **all BF16**; `__metadata__` `{"format": "pt"}`; parameters from shapes 494,032,768, equal to the API record. 8 + N + data bytes = 988,097,824 = the listed file size. `model.embed_tokens.weight` is [151936, 896] = 136,134,656 parameters; there is **no `lm_head.weight` tensor** in the file (consistent with tied embeddings). This is a reading of the published file's header. **It is not the verification from loaded tensors that the human lead requires**; that is done at the load gate.

## 2. `Qwen/Qwen2.5-1.5B-Instruct` (the sibling, equal stored bytes)

1. **Revision.** `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`, `lastModified` 2024-09-25T12:32:50.000Z, created 2024-09-17T14:10:29Z, `private` false, `gated` false; first commit-list entry is the same commit (8 commits).
2. **Files.** 10 entries. Allowlisted = 3,098,967,011 bytes. Not on the allowlist: `.gitattributes`, `README.md`. LFS: `model.safetensors`, SHA-256 `dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee`, **3,087,467,144 bytes** — this is "the byte size of the sibling's weight files at the pinned revision" that ADR-0033 section 4.3 leaves to be filled in at D0b.
3. **Licence.** LICENSE byte-identical to the 0.5B repository's (same SHA-256, same git blob): Apache-2.0, "Copyright 2024 Alibaba Cloud", no added clause. Tag `apache-2.0`: agree.
4. **Loader facts.** `config.json` (660 bytes, SHA-256 `98d2ff8cc47488d08a2b0b3acf4eb99ef210779b42bd48605f6b8e36acdbf670`): `Qwen2ForCausalLM`, `qwen2`, no `auto_map`, `torch_dtype` `bfloat16`, `transformers_version` 4.43.1, `vocab_size` 151,936, `hidden_size` 1,536, `num_hidden_layers` 28, `num_attention_heads` 12, `num_key_value_heads` 2, `intermediate_size` 8,960, `tie_word_embeddings` **true**. `generation_config.json`: byte-identical to the 0.5B file (`do_sample` true, 0.7, 0.8, 20, `repetition_penalty` 1.1, EOS [151645, 151643]). `tokenizer_config.json`: byte-identical to the 0.5B file (same template, same default system message, same tokens). No `.py` file.
5. **Safetensors header.** N = 38,528; 338 tensors, **all BF16**; parameters 1,543,714,304 = API record; size identity holds. `model.embed_tokens.weight` [151936, 1536]; no `lm_head.weight` tensor. Not the loaded-tensor verification.

## 3. `Qwen/Qwen2.5-7B-Instruct` (the Qwen teacher)

1. **Revision.** `a09a35458c702b33eeacc393d103063234e8bc28`, `lastModified` 2025-01-12T02:10:10.000Z, created 2024-09-16T11:55:40Z, `private` false, `gated` false; first commit-list entry is the same commit (13 commits; the head commit is titled "Update README.md").
2. **Files.** 14 entries. Allowlisted = 15,242,799,511 bytes (four weight shards 15,231,271,888; `model.safetensors.index.json` 27,752; the rest tokenizer, config, LICENSE). Not on the allowlist: `.gitattributes`, `README.md`. LFS SHA-256: shard 1 `a1333e6293854747c481288ea83b348226af178dd565c49b6f9495ba1966aba7` (3,945,441,440); shard 2 `f5d25a2772cb825164a2a2c0fb6d51a87e282abf21e4dd75bc5cfb3cd0ea6185` (3,864,726,352); shard 3 `8efdec4c1bc12317ae1a38dc42b595ce777738a64deea3fcb8a0a91381bcdfd5` (3,864,726,424); shard 4 `1a72d403cdf0c1ec3cb7f289f17b394a01e64394c2e9b3c0f94dbce3faf879bd` (3,556,377,672).
3. **Licence.** LICENSE byte-identical to the other two Qwen repositories': Apache-2.0, "Copyright 2024 Alibaba Cloud", no added clause. Tag agrees.
4. **Loader facts.** `config.json` (663 bytes, SHA-256 `7463bb0ea78315365e6c6b74de4e73bbcc8359dfb0c5a737584e077d42c0b03c`): `Qwen2ForCausalLM`, `qwen2`, no `auto_map`, `torch_dtype` `bfloat16`, `transformers_version` 4.43.1, **`vocab_size` 152,064** (the two smaller models state 151,936), `hidden_size` 3,584, `num_hidden_layers` 28, `num_attention_heads` 28, `num_key_value_heads` 4, `intermediate_size` 18,944, **`tie_word_embeddings` false**. `generation_config.json` (243 bytes, SHA-256 `3a8f9087e486054c8a4a08dae2e5a3ba62e23da212b5b8c08bc42cb983c3459f`): `do_sample` true, `temperature` 0.7, `top_p` 0.8, `top_k` 20, **`repetition_penalty` 1.05**, EOS [151645, 151643], pad 151643. `tokenizer_config.json`: byte-identical to the other two Qwen repositories' (and `tokenizer.json`, `vocab.json`, `merges.txt` have the same git blob ids in all three). No `.py` file.
5. **Safetensors headers.** Four files, N = 9,368 / 11,080 / 11,152 / 7,232; 82 + 97 + 97 + 63 = 339 tensors, **all BF16**; parameters 7,615,616,512 = API record; size identity holds for each shard. `model.embed_tokens.weight` [152064, 3584] and a **separate `lm_head.weight` [152064, 3584]** are both stored (untied; 544,997,376 parameters each). Not the loaded-tensor verification.

## 4. `zai-org/GLM-4-9B-0414` (second teacher — **inclusion TO BE CONFIRMED by the human lead**)

1. **Revision.** `645b8482494e31b6b752272bf7f7f273ef0f3caf`, `lastModified` 2025-04-14T15:40:17.000Z, created 2025-04-07T11:57:02Z, `private` false, `gated` false; first commit-list entry is the same commit (7 commits; head titled "final_2340").
2. **Files.** 14 entries. Allowlisted = 18,820,636,265 bytes (four shards 18,800,618,456; `tokenizer.json` 19,966,496, which here is an LFS file, SHA-256 `76ebeac0d8bd7879ead7b43c16b44981f277e47225de2bd7de9ae1a6cc664a8c`; `model.safetensors.index.json` 43,614; `chat_template.jinja` 1,015; `special_tokens_map.json` 601; config, generation config, tokenizer config, LICENSE). Not on the allowlist: `.gitattributes` (1,569), `README.md` (43,961). Shard SHA-256: 1 `f428f8621a3b09c8dc85640d35b147fd52515c4de3eeed71a0bd24fe28a475e8` (4,984,283,160); 2 `5fe3a4f6c126a8f831df97dcd3436660b5e744f7307b84e8512d4847c369b359` (4,895,274,600); 3 `9716302a052d79c2750e3c98d34f4c4048871092831fc158cd89286513df83d9` (4,895,274,616); 4 `d81b5e2c294f5f2aecd6c82ae522f86a4ce25c00d24bab19bb41386ab6874de4` (4,025,786,080).
3. **Licence.** LICENSE: 1,064 bytes, SHA-256 `d08ac7b31e69ddf9845d56f2705325e69873f87b0b34b4bd53a3185428a784ae`. Read in full: the standard MIT text, "Copyright (c) 2025 Zhipu AI". **No naming, attribution or use clause beyond the standard MIT notice condition.** Card tag `mit` (no `license_link`): agree. The card body (`README.md`) was not read here.
4. **Loader facts.** `config.json` (689 bytes, SHA-256 `98794d8150da03ca7baec63208584810d01caf43427e376071c00e770f4b4fa7`): `architectures` `["Glm4ForCausalLM"]`, `model_type` `glm4`, no `auto_map`, `torch_dtype` `bfloat16`, **`transformers_version` `4.52.0.dev0`** (a development version, later than 4.51.3), `vocab_size` 151,552, `hidden_size` 4,096, `num_hidden_layers` 40, `num_attention_heads` 32, `num_key_value_heads` 2, `head_dim` 128, `intermediate_size` 13,696, `partial_rotary_factor` 0.5, `attention_bias` true, `rms_norm_eps` 1e-05, `tie_word_embeddings` **false**, `eos_token_id` [151329, 151336, 151338], `pad_token_id` 151329.
   `generation_config.json` (160 bytes, SHA-256 `56ee0be8c595f22a6a80a822096533e10455fcd1e859e0fc36a6e760088147fa`): `_from_model_config` true, EOS [151329, 151336, 151338], pad 151329, `transformers_version` 4.52.0.dev0; **no sampling key at all** (no `do_sample`, temperature, `top_p`, `top_k`, `repetition_penalty`).
   `tokenizer_config.json` (4,170 bytes, SHA-256 `e316474d867ad1f91165a12d90c73b27a7e0f9a1c9293831cca66c792bfe9a36`): `tokenizer_class` `PreTrainedTokenizer` (a library base class, not repository code), no `auto_map`, `eos_token` `<|user|>` (151336), `pad_token` `<|endoftext|>` (151329), `padding_side` `left`, `model_max_length` 128,000. 14 special tokens, ids 151329 to 151342: `<|endoftext|>`, `[MASK]`, `[gMASK]`, `[sMASK]`, `<sop>`, `<eop>`, `<|system|>`, `<|user|>`, `<|assistant|>`, `<|observation|>`, `<|begin_of_image|>`, `<|end_of_image|>`, `<|begin_of_video|>`, `<|end_of_video|>`.
   **Two chat template texts exist in this repository and they are not the same bytes:** `chat_template.jinja` (1,015 bytes, SHA-256 `db700f25fa300e53634c6fc78dee86b7fbd6d27e624edb855b18a4078c83a822`) and the `chat_template` string inside `tokenizer_config.json` (892 characters). They differ in whitespace layout, and the `tokenizer_config.json` version has a space after `{{ meta }}` in the assistant-with-metadata branch that the `.jinja` file does not. In the library source at tag v4.51.3 (and v4.57.1) a `chat_template.jinja` beside the tokenizer files replaces the config's template ("Clobbers any template in the config", `tokenization_utils_base.py` line 2136). So which text applies depends on whether `chat_template.jinja` is among the fetched files. Both begin with the prefix `[gMASK]<sop>`; **neither inserts a default system message** (a `<|system|>` block is written only for a supplied system message or tools); the generation prompt is `<|assistant|>` with no newline after it. Whether the two render to identical text for one user message was not checked (no template was rendered).
   No `.py` file.
5. **Safetensors headers.** Four files, N = 14,352 / 18,016 / 18,032 / 9,944; 125 + 156 + 156 + 86 = 523 tensors, **all BF16**; parameters 9,400,279,040 = API record; size identity holds for each shard. `model.embed_tokens.weight` [151552, 4096] and a separate `lm_head.weight` [151552, 4096] (untied). Not the loaded-tensor verification.

## 5. How the files were served (for ADR-0033 section 4.1's fetch rule)

- Small non-LFS files: `https://huggingface.co/<repo>/resolve/<sha>/<file>` answered 307 to a path on `huggingface.co` and then 200; the response carries `x-repo-commit` equal to the pinned revision, and the git blob SHA-1 recomputed from the bytes equals the listing's `oid` for every one of the 17 small files fetched.
- Weight files: the same URL answered 302 to `us.aws.cdn.hf.co/xet-bridge-us/...`; the range requests were honoured (HTTP 206, exact lengths, `content-range: bytes 8-32287/988097824` for the first). The 302 carries `x-linked-size` and `x-linked-etag`, and for the one checked by eye (`Qwen2.5-0.5B` `model.safetensors`) the etag equals the LFS SHA-256. So the repositories are stored on the hub's Xet storage, and a plain HTTPS range request at the pinned revision was served through its bridge without the chunked transfer protocol, at the time of reading. Whether a multi-gigabyte resumable fetch behaves the same was not tested.

## 6. Package constraints

**What is locked (`uv.lock`, SHA-256 `07c61871ce8a049deb83a0c353aae4ac75c193023433b86ade1581921a2af761`; `pyproject.toml`, SHA-256 `d1be91a1c7e96595fae93616672f0935701aa6e9ec82c665950e5511b29d0439`; both read in the worktree, unchanged).** `requires-python` `==3.12.*` (`.python-version` 3.12.14). `torch` 2.8.0 (macOS arm64 wheel `torch-2.8.0-cp312-none-macosx_11_0_arm64.whl`, 73,630,478 bytes, SHA-256 `619c2869db3ada2c0105487ba21b5008defcc472d23f8b80ed91ac4a380283b0`; PyPI's JSON gives the same hash and size), `psutil` 7.0.0, the `pilot` extra `pyarrow` 21.0.0. Present as dependencies: `filelock` 4.2.10, `fsspec` 2026.9.0, `jinja2` 3.1.6, `markupsafe` 3.0.4, `mpmath` 1.3.0, `networkx` 3.7, `packaging` 26.3, `setuptools` 84.2.1, `sympy` 1.14.0, `typing-extensions` 4.16.0 (plus the dev tools). **Not in the lock: `numpy`, `tokenizers`, `safetensors`, `huggingface-hub`, `transformers`, `regex`, `pyyaml`, `requests`, `tqdm`.** ADR-0033's "`jinja2` ... expected in the lock [D] UNVERIFIED" is confirmed: 3.1.6 is there, and the library's `setup.py` asks `jinja2>=3.1.0`.

**`transformers` metadata from PyPI.**

| | 4.51.3 | 4.57.1 (ADR-0033 section 5's proposed pin) | 4.57.6 (the latest 4.x on PyPI; uploaded 2026-01-16) |
|---|---|---|---|
| `requires_python` | `>=3.9.0` | `>=3.9.0` | `>=3.9.0` |
| `torch` | not a core requirement; extra `torch`: `torch>=2.0` (no upper bound) | extra: `torch>=2.2` (no upper bound) | extra: `torch>=2.2` |
| `tokenizers` | **`>=0.21,<0.22`** | `>=0.22.0,<=0.23.0` | `>=0.22.0,<=0.23.0` |
| `huggingface-hub` | `>=0.30.0,<1.0` | `>=0.34.0,<1.0` | `>=0.34.0,<1.0` |
| `safetensors` | `>=0.4.3` | `>=0.4.3` | `>=0.4.3` |
| `numpy` | `>=1.17` (hard requirement) | `>=1.17` (hard) | `>=1.17` (hard) |
| `regex` / `pyyaml` / `packaging` / `tqdm` | `!=2019.12.17` / `>=5.1` / `>=20.0` / `>=4.27` | the same | the same |
| `requests` / `filelock` | no version bound | the same | the same |
| Wheel (pure Python) | `transformers-4.51.3-py3-none-any.whl`, 10,383,940 bytes, SHA-256 `fd3279633ceb2b777013234bbf0b4f5c2d23c4626b05497691f00cfda55e8a83` (uploaded 2025-04-14T08:13:43Z) | `transformers-4.57.1-py3-none-any.whl`, 11,990,925, `b10d05da8fa67dc41644dbbf9bc45a44cb86ae33da6f9295f5fbf5b7890bd267` | `transformers-4.57.6-py3-none-any.whl`, 11,993,498, `4c9e9de11333ddfe5114bc872c9f370509198acf0b87a832a0ab9458e2bd0550` |

PyPI's current `transformers` is 5.24.1; the 5.x line was not examined. 4.52.0 and 4.57.0 are yanked.

**Can `transformers` 4.51.3 sit beside the locked `torch` 2.8.0 in a separate hash-pinned environment, with the lock untouched?** By the declared metadata, **yes**: its only statement about torch is `torch>=2.0` in an extra, with no upper bound; `requires_python` admits 3.12; every package it shares with the lock (`filelock`, `packaging`, and through `huggingface-hub` also `fsspec` and `typing-extensions`) is accepted at the lock's version, since those requirements are unbounded or lower bounds far below the locked versions. `jinja2` 3.1.6 from the lock meets the library's `jinja2>=3.1.0`. **This is a statement about declared constraints only.** `torch` 2.8.0 was released on 2025-08-06, after `transformers` 4.51.3 (2025-04-14), so that library release cannot have been tested against it; nothing was installed or imported here.

**Extra packages that environment needs (beyond the lock's own).** `numpy` is a **hard requirement** of `transformers` (in its core `requires_dist`, `numpy>=1.17`, at every version read), so an environment with the library always contains `numpy`, which the project's lock deliberately does not; `torch` in that environment will then see `numpy`, which it does not in the locked environment. The full set by a hand resolution from PyPI metadata (highest final release meeting every declared specifier; lock versions held; **not** the output of `uv pip compile`, which must produce the real hash-pinned file at D0a):

| Package | Candidate A: `transformers` 4.51.3 | Candidate B: 4.57.1 with ADR-0033's five pins | Wheel for CPython 3.12, macOS arm64 (A / B where they differ); bytes; SHA-256 |
|---|---|---|---|
| `transformers` | 4.51.3 | 4.57.1 | see above |
| `tokenizers` | **0.21.4** (highest under `<0.22`) | 0.22.1 | A: `tokenizers-0.21.4-cp39-abi3-macosx_11_0_arm64.whl`, 2,732,457, `5e2f601a8e0cd5be5cc7506b20a79112370b9b3e9cb5f13f68ab11acd6ca7d60`. B: `tokenizers-0.22.1-cp39-abi3-macosx_11_0_arm64.whl`, 2,926,478, `8d4e484f7b0827021ac5f9f71d4794aaef62b979ab7608593da22b1d2e3c4edc` |
| `safetensors` | 0.8.0 (highest) or ADR's 0.6.2, both allowed | 0.6.2 | 0.8.0: `safetensors-0.8.0-cp310-abi3-macosx_11_0_arm64.whl`, 484,562, `c80201d22cbf405b80647a60ada77bba06c8fba2da2743ba1e89cdcc39a81f25`. 0.6.2: `safetensors-0.6.2-cp38-abi3-macosx_11_0_arm64.whl`, 432,206, `d6675cf4b39c98dbd7d940598028f3742e0375a6b4d4277e76beb0c35f4b843b` |
| `huggingface-hub` | 0.36.2 (highest under 1.0), or ADR's 0.35.3, or 0.30.2 / 0.31.4 (see `hf-xet`) | 0.35.3 | 0.36.2: `huggingface_hub-0.36.2-py3-none-any.whl`, 566,395, `48f0c8eac16145dfce371e9d2d7772854a4f591bcb56c9cf548accf531d54270`. 0.35.3: 564,262, `0e3a01829c19d86d03793e4577816fe3bdfc1602ac62c7fb220d593d351224ba`. 0.30.2: 481,433, `68ff05969927058cfa41df4f2155d4bb48f5f54f719dd0390103eefa9b191e28`. 0.31.4: 489,319, `4f70704760296cc69b612916056e9845f5490a33782b924fc531767967acc15d` |
| `hf-xet` | **1.8.0, required by `huggingface-hub` 0.32.0 and later on arm64**; not required by 0.30.x or 0.31.x | 1.8.0 (required; hub must be `>=0.34.0`) | `hf_xet-1.8.0-cp38-abi3-macosx_11_0_arm64.whl`, 3,600,947, `3e8934784425781f0f779b91044df441f3a7af4dab47375d7e3aeaecbb8eecb4` |
| `numpy` | 2.5.5 (highest) or ADR's 2.3.3 | 2.3.3 | 2.5.5: `numpy-2.5.5-cp312-cp312-macosx_14_0_arm64.whl`, 5,513,680, `a3856a97e48ed8371c680fb04120b99fbcc29f2076ebe6dc3deb34f77947c5ca` (also `..._macosx_11_0_arm64.whl`, 10,749,920, `b96e9ee49ccbdb5676359f852a4497f7a9c5df6c377d8877f5330d6fd3ff42e4`). 2.3.3: `numpy-2.3.3-cp312-cp312-macosx_14_0_arm64.whl`, 5,113,918, `396b254daeb0a57b1fe0ecb5e3cff6fa79a380fa97c8f7781a6d08cd429418fe` (also `..._macosx_11_0_arm64.whl`, 14,185,220, `cb32e3cf0f762aee47ad1ddc6672988f7f27045b0783c887190545baba73aa25`) |
| `regex` | 2026.11.30 | the same | `regex-2026.11.30-cp312-cp312-macosx_11_0_arm64.whl`, 297,802, `ad15e88f5be52ac74456b194ba50a51c0c5eb1368334bebe192f9e6f5ff87a85` |
| `pyyaml` | 6.0.4 | the same | `pyyaml-6.0.4-cp312-cp312-macosx_11_0_arm64.whl`, 179,510, `4d30c2f186612bd2f9f07c08a4c96721af59cfc8da3ec7cb27dfa2834e8bb019` |
| `tqdm` | 4.70.1 | the same | `tqdm-4.70.1-py3-none-any.whl`, 80,199, `c293e525e6fef9c20e8728fd4612df02a0aa31bb5fe91ecd93e123b1b7bffa73` |
| `requests` | 2.34.2 | the same | `requests-2.34.2-py3-none-any.whl`, 73,075, `2a0d60c172f83ac6ab31e4554906c0f3b3588d37b5cb939b1c061f4907e278e0` |
| `charset-normalizer` | 3.5.3 | the same | `charset_normalizer-3.5.3-py3-none-any.whl`, 68,878, `96e268b0cbda016ac519513294fcd17032264085b600abaac58b93049477e132` (compiled universal2 wheels of 376,114 and 388,675 bytes also exist) |
| `idna` | 3.20 | the same | `idna-3.20-py3-none-any.whl`, 69,583, `ab7ae7122974553370f0bdb919e1a960b2cd1bc1ef0276416d896db81c14582c` |
| `urllib3` | 2.8.0 | the same | `urllib3-2.8.0-py3-none-any.whl`, 135,717, `0cf3cae568d36aa9576b28dfb35f11328f1cb974ca7647d9475ebb86c75ac6e3` |
| `certifi` | 2026.11.20 | the same | `certifi-2026.11.20-py3-none-any.whl`, 127,913, `7422df25243767b9877031a2248cb14d09ddac9beee846f4cef3d5c9191d488f` |
| held at the lock's versions | `filelock` 4.2.10, `packaging` 26.3, `fsspec` 2026.9.0, `typing-extensions` 4.16.0 (and `torch` 2.8.0 with its own locked dependencies, `jinja2` 3.1.6, `markupsafe` 3.0.4) | the same | lock hashes apply |

Every wheel listed is in `raw/pypi/resolution_*.json` with its upload time.

**Total wheel bytes of the packages that are not in the lock (smallest usable wheel per package):**

| Candidate | Packages not in the lock | Wheel bytes |
|---|---:|---:|
| A: `transformers` 4.51.3, highest compatible versions (hub 0.36.2, with `hf-xet`) | 14 | 24,314,658 |
| A′: the same with `huggingface-hub` 0.30.2 (no `hf-xet`) | 13 | 20,628,749 |
| B: `transformers` 4.57.1 with ADR-0033's pins (tokenizers 0.22.1, safetensors 0.6.2, hub 0.35.3, numpy 2.3.3) | 14 | 25,661,413 |
| C: `transformers` 4.57.6, highest compatible versions | 14 | 26,173,231 |

Not counted: whether a separate environment transfers the locked `torch` wheel (73,630,478 bytes) and its dependencies again, or takes them from the local cache. ADR-0033 section 4.1 allows 0.15 GB (150,000,000 bytes) for packages. If the installer chooses the larger `macosx_11_0` numpy wheel the totals rise by 5.2 MB (A, C) or 9.1 MB (B).

**Two findings on the pins.**
1. **`transformers` 4.51.3 cannot be installed with ADR-0033 section 5's `tokenizers` 0.22.1**: 4.51.3 requires `tokenizers>=0.21,<0.22` (resolution D in `raw/pypi/` records the violation). The ADR's five pins are consistent with its own `transformers` 4.57.1 (resolution B: no violation). So the package file is either "4.57.1 with the ADR's pins" or "4.51.3 with `tokenizers` 0.21.x"; the two are not interchangeable and the choice is not made here.
2. **`huggingface-hub` 0.32.0 and later declares `hf-xet` as a required dependency on arm64** (0.35.3, the ADR's pin, included). ADR-0033 section 4.1 says weights are never fetched through the hub's chunked (Xet) transfer. The fetch is by plain HTTPS and later stages are offline, so the package would be present but unused; it is not in the ADR's package table. With `transformers` 4.51.3, `huggingface-hub` 0.30.x or 0.31.x meets every constraint without it; with 4.57.x it cannot be avoided by the declared metadata.

**Built-in classes at the tagged source (GitHub API listings and raw files, saved under `raw/github/`).**

| Tag (tag object) | `models/qwen2/` | `models/glm4/` | In the auto mappings |
|---|---|---|---|
| v4.51.2 (`f111282b638cfd88c572b0696e20ff04d2961b79`) | present; `Qwen2ForCausalLM` | **absent** (API 404; raw files 404; 0 occurrences of `glm4` in the three auto files; the older `glm` type is present) | `qwen2` only |
| v4.51.3 (`b99fa8251c7327130243a0b76e36d0a922492e41`) | present: `modeling_qwen2.py` (50,670 bytes) defines `Qwen2Model`, `Qwen2ForCausalLM`; `Qwen2Config.model_type = "qwen2"`; `tokenization_qwen2.py`, `tokenization_qwen2_fast.py` | **present**: `__init__.py`, `configuration_glm4.py`, `modeling_glm4.py` (46,951 bytes), `modular_glm4.py`; defines `Glm4Model`, **`Glm4ForCausalLM`** (line 748); `Glm4Config.model_type = "glm4"` | `("qwen2", "Qwen2Config")`, `("qwen2", "Qwen2ForCausalLM")`, `("glm4", "Glm4Config")`, `("glm4", "Glm4ForCausalLM")`; tokenizer mapping `("glm4", (None, "PreTrainedTokenizerFast"))` |
| v4.57.1 (`a47e6666f8f9a61e44a5d149c5e3d230e6c8053c`) | present (`modeling_qwen2.py` now 21,621 bytes) | present (`modeling_glm4.py` now 22,267 bytes) | the same four entries |
| v4.57.6 (`7dacdf4543ca4fe081f99dedacdb70d8df0fd366`) | present, same blob ids as v4.57.1 | present, same blob ids as v4.57.1 | not read separately |

The earlier report's statement that GLM-4 is absent at v4.51.2 and present at v4.51.3 is confirmed. The model code for both architectures was rewritten between v4.51.3 and v4.57.1 (file sizes roughly halved); whether the two versions compute the same outputs was not examined. This bears on ADR-0033 section 5's condition that the resolved versions M0 measured bind M1 to M5.

## 7. Ledger arithmetic

Limit 50,000,000,000 bytes; already downloaded 1,502,260,446 (ADR-0033 section 4.1); M0's ceiling is the planned cumulative total plus 1,000,000,000. Packages and datasets are taken at the ADR's allowances (150,000,000 and 1,000,000,000), models at the allowlisted bytes read from the listings here.

| | With GLM (four models) | Without GLM (three Qwen models) |
|---|---:|---:|
| Already downloaded | 1,502,260,446 | 1,502,260,446 |
| Models, allowlisted files | 38,162,000,477 | 19,341,364,212 |
| Packages (ADR allowance) | 150,000,000 | 150,000,000 |
| Datasets (ADR ceiling) | 1,000,000,000 | 1,000,000,000 |
| **Planned cumulative total after M0** | **40,814,260,923** | **21,993,624,658** |
| **M0 ceiling (planned + 1 GB)** | **41,814,260,923** | **22,993,624,658** |
| Left under the limit after the planned total | 9,185,739,077 | 28,006,375,342 |
| Left under the limit if M0 reaches its ceiling | 8,185,739,077 | 27,006,375,342 |
| Planned total if this verification's pre-fetch reads count (235,815 with GLM; 168,341 without) | 40,814,496,738 | 21,993,792,999 |
| ... and if WikiText-2 (7,030,741; choice 14) also counts | 40,821,527,479 | 22,000,823,740 |

Both plans are under the limit. ADR-0033's table prints 40.8 GB for set B; the figure here, with the tokenizer and configuration files included, is 40.81 GB, so the printed figure stands to one decimal. The models line is 54,545,165 bytes above the ADR's 38.11 GB because the ADR summed the weight files only. If the code-execution image (ADR ceiling 2.0 GB) were approved, add 2,000,000,000 to each planned total.

**Pre-fetch reads.** This verification transferred 235,815 bytes of model-repository files in 37 requests (17 small text files and 20 range requests on 10 weight files: 8 bytes and one JSON header each). The largest header was 38,528 bytes; none came near the 20 MB stop. Of the 235,815 bytes, 67,474 are from `zai-org/GLM-4-9B-0414`, whose inclusion is not yet confirmed. Whether these bytes enter the download ledger is the human lead's ruling; the row-by-row table (URL, range, bytes, SHA-256) is in the appendix. API and metadata JSON responses are listed separately there.

## 8. Differences from ADR-0033's tables and from MODEL_FACTS.md

| # | Where | What it says | What was read here | Kind |
|---:|---|---|---|---|
| 1 | ADR-0033 §4.1, "Models 38.11" (set B) | 38.11 GB | That is the four models' weight files only (38,107,455,312). All allowlisted files: 38,162,000,477 (38.16 GB), 54,545,165 more | Figure to correct; the cumulative 40.8 still holds to one decimal |
| 2 | ADR-0033 §4.2, "each file [pinned] by the SHA-256 of its LFS metadata" | Every file has an LFS SHA-256 | Only the weight files, and GLM's `tokenizer.json`, are LFS files. Every other allowlisted file (configs, LICENSE, `model.safetensors.index.json`, and the Qwen `tokenizer.json` of 7,031,645 bytes, `vocab.json`, `merges.txt`) is a plain git blob: the source gives a git SHA-1 blob id, **no SHA-256**. Their SHA-256 can only be computed from fetched bytes (done here for the 17 small files fetched; `pins.json` has `null` for the rest) | The pinning rule needs a second clause for non-LFS files |
| 3 | ADR-0033 §5, package table | `transformers` 4.57.1, `tokenizers` 0.22.1, `safetensors` 0.6.2, `huggingface-hub` 0.35.3, `numpy` 2.3.3 | Mutually consistent by PyPI metadata. But the task for this verification, and MODEL_FACTS §2, speak of `transformers` 4.51.3, which **excludes `tokenizers` 0.22.1** (`>=0.21,<0.22`). The version of record is not settled between 4.51.3 and 4.57.1 | Open choice; a conflict if 4.51.3 is taken with the ADR's other pins |
| 4 | ADR-0033 §5, package table | Lists five packages and "resolver dependencies (`regex`, `pyyaml`, `tqdm`, `requests` and theirs)" | `huggingface-hub` 0.35.3 also requires **`hf-xet`** on arm64 (3.6 MB wheel); and `requests` brings `charset-normalizer`, `idna`, `urllib3`, `certifi`. 14 packages outside the lock in all | Addition to the table; `hf-xet` against §4.1's no-Xet rule (present, not used) |
| 5 | ADR-0033 §5, "`jinja2` ... expected in the lock [D] UNVERIFIED" | Unverified | `jinja2` 3.1.6 and `markupsafe` 3.0.4 are in `uv.lock` | Confirmed |
| 6 | ADR-0033 §5, "Whether `transformers` 4.57.1 has built-in classes for every model of the chosen set is [D] UNVERIFIED" | Unverified | At tag v4.57.1 the source has `Qwen2ForCausalLM` and `Glm4ForCausalLM`, both in the auto mappings (also at v4.51.3; `glm4` absent at v4.51.2) | Confirmed at source level; not load-tested |
| 7 | ADR-0033 §4.3, "embeddings about 136 M of 494 M ([D] UNVERIFIED)"; "hidden width 896, vocabulary about 151 thousand" | Unverified | `model.embed_tokens.weight` is [151936, 896] = 136,134,656 of 494,032,768; `hidden_size` 896; `vocab_size` 151,936; Apache-2.0 | Confirmed |
| 8 | ADR-0033 §4.3, the active-compute count ("tied embeddings are counted once") | Written for S₀ | The 0.5B and 1.5B models tie input and output embeddings (`tie_word_embeddings` true; no `lm_head.weight` in the file). **The 7B model and GLM-4-9B do not** (`tie_word_embeddings` false; a separate `lm_head.weight` is stored). No contradiction; a fact for whoever applies the count across models | Note |
| 9 | ADR-0033 §4.2 table; MODEL_FACTS | One Qwen2.5 vocabulary | `vocab_size` is 151,936 for 0.5B and 1.5B and **152,064 for 7B**; the tokenizer files are identical (same git blob ids) in all three repositories | Note |
| 10 | ADR-0033 §7, "Each model's own published template, from its tokenizer files" | One template per model | GLM-4-9B-0414 publishes two texts that differ in bytes (`chat_template.jinja` and `tokenizer_config.json`'s `chat_template`); the library at v4.51.3 and v4.57.1 lets the `.jinja` file override when present. Which one is "the model's template" needs stating; equality of their renderings was not checked | To settle before G-load, if GLM is in |
| 11 | ADR-0033 §7, "the model's listed EOS ids" | — | Qwen: `generation_config.json` lists [151645, 151643]; `config.json` lists 151645 only. A GenerationConfig built from scratch must name the list it takes. GLM: [151329, 151336, 151338] in both files | Note |
| 12 | ADR-0033 §7, "Left padding" | — | GLM's `tokenizer_config.json` sets `padding_side` `left`; the Qwen files have no `padding_side` key, so the library default would apply unless set | Note |
| 13 | ADR-0033 §7, generation defaults to override | "overriding each model's own generation defaults" | Qwen 0.5B and 1.5B: `do_sample` true, 0.7, 0.8, 20, `repetition_penalty` 1.1. Qwen 7B: the same with `repetition_penalty` 1.05. GLM: no sampling key at all | Agrees with MODEL_FACTS; listed for the record |
| 14 | ADR-0033 §4.1, fetch by "plain HTTPS resolve URLs ... never through the hub's chunked (Xet) transfer" | — | The weight URLs redirect to a `xet-bridge` path on `us.aws.cdn.hf.co`; plain range requests were honoured there (HTTP 206). The storage is Xet-backed; the transfer used here was not the chunked protocol | Note; large resumable fetch not tested |
| 15 | MODEL_FACTS §1.1–1.3, 1.7: revisions | Prefix `7ae55760…` only (via the ADR) | Full 40-character revisions for all four, each equal to the first commit-list entry | Completed |
| 16 | MODEL_FACTS §1.2, §1.3, UNCONFIRMED 6 | LICENSE text of 1.5B and 7B "not read separately" | Read: byte-identical to the 0.5B file (same SHA-256) | Confirmed |
| 17 | MODEL_FACTS UNCONFIRMED 5 | GLM LICENSE "worth one direct look" | Read in full: standard MIT text, "Copyright (c) 2025 Zhipu AI", no added clause | Confirmed (LICENSE file only; card body not read here) |
| 18 | MODEL_FACTS §1.1–1.3, 1.7: sizes, parameter counts, BF16, configs, generation configs, default system message, GLM template prefix | As listed there | Every figure checked agrees: weight bytes 988,097,824 / 3,087,467,144 / 15,231,271,888 / 18,800,618,456; parameters 494,032,768 / 1,543,714,304 / 7,615,616,512 / 9,400,279,040; LICENSE 11,343 and 1,064 bytes; `transformers_version` 4.43.1 (7B config), 4.37.0 (Qwen generation configs), 4.52.0.dev0 (GLM); seven GLM commits, the last 2025-04-14T15:40:17Z | No difference found |
| 19 | MODEL_FACTS §3, "Tokenizer and config files add roughly ... 11 MB (Qwen2.5) and 20 MB (GLM)" | Rough | Exactly 11,499,866 / 11,499,867 / 11,527,623 (Qwen 0.5B / 1.5B / 7B) and 20,017,809 (GLM) allowlisted non-weight bytes | Made exact |
| 20 | MODEL_FACTS §2, v4.51.3 "published 2025-04-14T15:51:52Z" | GitHub release time | PyPI's wheel upload time is 2025-04-14T08:13:43Z | Two different clocks; no conflict |
| 21 | MODEL_FACTS §2, `torch>=2.0` for v4.51.3 | From `setup.py` | PyPI metadata agrees, and shows it is in the `torch` extra only; the core requirements name no torch | Refined |
| 22 | MODEL_FACTS §2, "current documentation site shows v5.24.1" | — | PyPI's current release is 5.24.1; the latest 4.x is 4.57.6 (2026-01-16) | Agrees; added |

## 9. NOT VERIFIED

1. **Nothing was loaded.** That any of the four models loads with the built-in classes, with `trust_remote_code=False`, at either library version, on this machine. The statements above rest on configuration files, file listings and tagged source.
2. **The precision of loaded tensors.** The BF16 result is the published files' header only. The human lead's rule (verify from the actual loaded tensors, every parameter and buffer, on the device) is for the load gate and is not met by this reading.
3. **bfloat16 on MPS with torch 2.8.0**, and any numerical behaviour.
4. **`transformers` 4.51.3 (or 4.57.x) working with `torch` 2.8.0.** Only declared constraints were read. The 4.51.3 release predates torch 2.8.0.
5. **The real resolution.** The package sets above are a hand resolution from PyPI JSON; `uv pip compile --generate-hashes` was not run, no wheel was fetched, and no wheel hash was recomputed (hashes are PyPI's stated digests). Whether a separate environment re-transfers the locked `torch` wheel and its dependencies was not determined.
6. **The weight files' SHA-256.** The LFS oids are the listing's statement; no weight file was fetched or hashed. (The 302 response for one file carried an etag equal to its oid.)
7. **SHA-256 of the allowlisted non-LFS files that were not fetched**: `tokenizer.json`, `vocab.json`, `merges.txt` (three Qwen repositories), `model.safetensors.index.json` (7B and GLM), `special_tokens_map.json` (GLM). Only their sizes and git blob SHA-1 ids are known.
8. **Agreement of `model.safetensors.index.json` with the shard headers** (the index was not fetched), and that the tensor names in the headers match what `Qwen2ForCausalLM` / `Glm4ForCausalLM` expect.
9. **Rendering of any chat template.** No template was rendered; in particular whether GLM's two template texts render identically for one user message, and the exact rendered strings and token ids of ADR-0033 section 7.
10. **The tokenizers.** `tokenizer.json` was not fetched for any model; that GLM's `tokenizer_class` `PreTrainedTokenizer` resolves to the fast tokenizer through the `glm4` auto mapping without repository code was read in the source mapping only, not run.
11. **The model cards' bodies** (`README.md`, not on the allowlist, not fetched here): any licence wording, usage condition or minimum library version stated only on a card. Licence tags were read from the API record's card data.
12. **The Qwen and GLM release dates** beyond repository and commit dates.
13. **Equivalence of the Qwen2 and GLM-4 model code between v4.51.3 and v4.57.x**, which was rewritten in between.
14. **A multi-gigabyte resumable plain-HTTPS fetch** from the storage bridge; only ranges of at most 38,528 bytes were requested.
15. **The 5.x library line**: not examined.
16. **The download ledger and the 1,502,260,446 figure** were taken from ADR-0033 section 4.1 as written; the ledger itself was not re-inventoried here (that is the clerk's D0b task).
17. **Stability of the revisions.** The four `sha` values are the heads of `main` at the time of reading; a later push would move `main` but not these commits.

## 10. Files in this directory

- `SOURCE_VERIFICATION.md` (this file); `pins.json` (per model: repository, revision, allowlisted files with size and SHA-256 or its absence, licence, header dtypes; totals; ledger arithmetic).
- `raw/api/` model records, commit lists and recursive trees with response headers; `parsed_api.json`, `parsed_trees.json`.
- `raw/files/<repo>/` the LICENSE, `config.json`, `generation_config.json`, `tokenizer_config.json` (and GLM's `chat_template.jinja`) at the pinned revision, each with its response headers; `fetch_log_small_files_and_headers.json`.
- `raw/headers/<repo>/` for each weight file the first 8 bytes and the JSON header; `parsed_headers.json`.
- `raw/pypi/` PyPI JSON (project and per-version) and `resolution_A..D*.json`; `raw/github/` tag refs, directory listings and raw source files; `raw/reference/` the canonical Apache-2.0 text.
- `scripts/` every script used. `02_parse_api.py` failed on a file-name error and is kept; `02b_parse_api.py` replaced it. Three short inline checks (licence diff, tokenizer-config print, source greps) were run from the shell and are described in the text; their inputs are all saved.
- `tables_generated.md`, `part1_prose.md`, `part2_prose.md`: the pieces this file was assembled from. `SHA256SUMS.txt`: SHA-256 of every file here except itself.

Astra review: NOT_PERFORMED

---

# Appendix: generated tables (file lists, headers, pre-fetch reads, ledger)

#### File list at `7ae557604adf67be50417f59c2c2f167def9a775` — Qwen/Qwen2.5-0.5B-Instruct

| Path | Bytes | Class | SHA-256 (LFS oid, or computed if fetched) | git blob SHA-1 |
|---|---:|---|---|---|
| `.gitattributes` | 1,519 | **NOT on allowlist; not fetched, not loaded** | `— (not fetched; none at source)` | `a6344aac8c09253b3b630fb776ae94478aa0275b` |
| `LICENSE` | 11,343 | allowlisted: LICENSE | `832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e (computed)` | `6634c8cc3133b3848ec74b9f275acaaa1ea618ab` |
| `README.md` | 4,917 | **NOT on allowlist; not fetched, not loaded** | `— (not fetched; none at source)` | `4b8373851d093eb9f3017443f27781c6971eff24` |
| `config.json` | 659 | allowlisted: config.json | `18e18afcaccafade98daf13a54092927904649e1dd4eba8299ab717d5d94ff45 (computed)` | `0dbb161213629a23f0fc00ef286e6b1e366d180f` |
| `generation_config.json` | 242 | allowlisted: generation_config.json | `e558847a8b4402616f1273797b015104dc266fe4b520056fca88823ba8f8ebe6 (computed)` | `dfc11073787daf1b0f9c0f1499487ab5f4c93738` |
| `merges.txt` | 1,671,839 | allowlisted: tokenizer | `— (not fetched; none at source)` | `20024bfe7c83998e9aeaf98a0cd6a2ce6306c2f0` |
| `model.safetensors` | 988,097,824 | allowlisted: weights | `fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe (LFS)` | `d7db405a3f0d9bf1ba5bdd4e4211db8022ebe4eb` |
| `tokenizer.json` | 7,031,645 | allowlisted: tokenizer | `— (not fetched; none at source)` | `443909a61d429dff23010e5bddd28ff530edda00` |
| `tokenizer_config.json` | 7,305 | allowlisted: tokenizer | `5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583 (computed)` | `07bfe0640cb5a0037f9322287fbfc682806cf672` |
| `vocab.json` | 2,776,833 | allowlisted: tokenizer | `— (not fetched; none at source)` | `4783fe10ac3adce15ac8f358ef5462739852c569` |

Allowlisted bytes: **999,597,690** (weights 988,097,824; other allowlisted files 11,499,866). Not on the allowlist: `.gitattributes`, `README.md` (6,436 bytes). `.py` files: 0. Pickle-like files (.bin/.pt/.pth/.pkl/.ckpt/.gguf/.msgpack/.h5/.onnx): 0. Directories: 0.

#### Safetensors headers — Qwen/Qwen2.5-0.5B-Instruct

| File | Header bytes N | Tensors | Dtypes (tensor count) | Parameters from shapes | 8 + N + data = listed size |
|---|---:|---:|---|---:|---|
| `model.safetensors` | 32,280 | 290 | {'BF16': 290} | 494,032,768 | 988,097,824 = 988,097,824: True |

All files: 290 tensors, dtypes {'BF16': 290}; parameters from shapes **494,032,768** (API record: 494,032,768; equal: True). Embedding and head tensors: {"model.embed_tokens.weight": {"file": "model.safetensors", "dtype": "BF16", "shape": [151936, 896]}}.

#### File list at `989aa7980e4cf806f80c7fef2b1adb7bc71aa306` — Qwen/Qwen2.5-1.5B-Instruct

| Path | Bytes | Class | SHA-256 (LFS oid, or computed if fetched) | git blob SHA-1 |
|---|---:|---|---|---|
| `.gitattributes` | 1,519 | **NOT on allowlist; not fetched, not loaded** | `— (not fetched; none at source)` | `a6344aac8c09253b3b630fb776ae94478aa0275b` |
| `LICENSE` | 11,343 | allowlisted: LICENSE | `832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e (computed)` | `6634c8cc3133b3848ec74b9f275acaaa1ea618ab` |
| `README.md` | 4,917 | **NOT on allowlist; not fetched, not loaded** | `— (not fetched; none at source)` | `b3327a17e2ffa52e0fd941a2810b18a9fd0e7d94` |
| `config.json` | 660 | allowlisted: config.json | `98d2ff8cc47488d08a2b0b3acf4eb99ef210779b42bd48605f6b8e36acdbf670 (computed)` | `f81ead14ab072d65a07817f83a3ee0e5a1890d10` |
| `generation_config.json` | 242 | allowlisted: generation_config.json | `e558847a8b4402616f1273797b015104dc266fe4b520056fca88823ba8f8ebe6 (computed)` | `dfc11073787daf1b0f9c0f1499487ab5f4c93738` |
| `merges.txt` | 1,671,839 | allowlisted: tokenizer | `— (not fetched; none at source)` | `20024bfe7c83998e9aeaf98a0cd6a2ce6306c2f0` |
| `model.safetensors` | 3,087,467,144 | allowlisted: weights | `dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee (LFS)` | `9127f71e7314df0064f469223749e5f237e06463` |
| `tokenizer.json` | 7,031,645 | allowlisted: tokenizer | `— (not fetched; none at source)` | `443909a61d429dff23010e5bddd28ff530edda00` |
| `tokenizer_config.json` | 7,305 | allowlisted: tokenizer | `5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583 (computed)` | `07bfe0640cb5a0037f9322287fbfc682806cf672` |
| `vocab.json` | 2,776,833 | allowlisted: tokenizer | `— (not fetched; none at source)` | `4783fe10ac3adce15ac8f358ef5462739852c569` |

Allowlisted bytes: **3,098,967,011** (weights 3,087,467,144; other allowlisted files 11,499,867). Not on the allowlist: `.gitattributes`, `README.md` (6,436 bytes). `.py` files: 0. Pickle-like files (.bin/.pt/.pth/.pkl/.ckpt/.gguf/.msgpack/.h5/.onnx): 0. Directories: 0.

#### Safetensors headers — Qwen/Qwen2.5-1.5B-Instruct

| File | Header bytes N | Tensors | Dtypes (tensor count) | Parameters from shapes | 8 + N + data = listed size |
|---|---:|---:|---|---:|---|
| `model.safetensors` | 38,528 | 338 | {'BF16': 338} | 1,543,714,304 | 3,087,467,144 = 3,087,467,144: True |

All files: 338 tensors, dtypes {'BF16': 338}; parameters from shapes **1,543,714,304** (API record: 1,543,714,304; equal: True). Embedding and head tensors: {"model.embed_tokens.weight": {"file": "model.safetensors", "dtype": "BF16", "shape": [151936, 1536]}}.

#### File list at `a09a35458c702b33eeacc393d103063234e8bc28` — Qwen/Qwen2.5-7B-Instruct

| Path | Bytes | Class | SHA-256 (LFS oid, or computed if fetched) | git blob SHA-1 |
|---|---:|---|---|---|
| `.gitattributes` | 1,519 | **NOT on allowlist; not fetched, not loaded** | `— (not fetched; none at source)` | `a6344aac8c09253b3b630fb776ae94478aa0275b` |
| `LICENSE` | 11,343 | allowlisted: LICENSE | `832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e (computed)` | `6634c8cc3133b3848ec74b9f275acaaa1ea618ab` |
| `README.md` | 6,240 | **NOT on allowlist; not fetched, not loaded** | `— (not fetched; none at source)` | `4e9536cebaeb5cac673952ad5d0eeae469900f81` |
| `config.json` | 663 | allowlisted: config.json | `7463bb0ea78315365e6c6b74de4e73bbcc8359dfb0c5a737584e077d42c0b03c (computed)` | `0178295f88afc3c7f279ed284f961f8c1be00654` |
| `generation_config.json` | 243 | allowlisted: generation_config.json | `3a8f9087e486054c8a4a08dae2e5a3ba62e23da212b5b8c08bc42cb983c3459f (computed)` | `0eb3c536657dcd12626e09eca4b6198c0cbcde1e` |
| `merges.txt` | 1,671,839 | allowlisted: tokenizer | `— (not fetched; none at source)` | `20024bfe7c83998e9aeaf98a0cd6a2ce6306c2f0` |
| `model-00001-of-00004.safetensors` | 3,945,441,440 | allowlisted: weights | `a1333e6293854747c481288ea83b348226af178dd565c49b6f9495ba1966aba7 (LFS)` | `5e68dcea92e3696ddd4e1d44d9b420a31fe5622c` |
| `model-00002-of-00004.safetensors` | 3,864,726,352 | allowlisted: weights | `f5d25a2772cb825164a2a2c0fb6d51a87e282abf21e4dd75bc5cfb3cd0ea6185 (LFS)` | `e07e23d4595678a717aaad11eef9bc22056c284a` |
| `model-00003-of-00004.safetensors` | 3,864,726,424 | allowlisted: weights | `8efdec4c1bc12317ae1a38dc42b595ce777738a64deea3fcb8a0a91381bcdfd5 (LFS)` | `114c07bb791bac8d2b32109b7729ef2f9a489dfe` |
| `model-00004-of-00004.safetensors` | 3,556,377,672 | allowlisted: weights | `1a72d403cdf0c1ec3cb7f289f17b394a01e64394c2e9b3c0f94dbce3faf879bd (LFS)` | `f4841c787f178938010ce784a3ec99e5568524b5` |
| `model.safetensors.index.json` | 27,752 | allowlisted: model.safetensors.index.json | `— (not fetched; none at source)` | `14d037fdda5a1311dcc0275003a7a370d84114e6` |
| `tokenizer.json` | 7,031,645 | allowlisted: tokenizer | `— (not fetched; none at source)` | `443909a61d429dff23010e5bddd28ff530edda00` |
| `tokenizer_config.json` | 7,305 | allowlisted: tokenizer | `5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583 (computed)` | `07bfe0640cb5a0037f9322287fbfc682806cf672` |
| `vocab.json` | 2,776,833 | allowlisted: tokenizer | `— (not fetched; none at source)` | `4783fe10ac3adce15ac8f358ef5462739852c569` |

Allowlisted bytes: **15,242,799,511** (weights 15,231,271,888; other allowlisted files 11,527,623). Not on the allowlist: `.gitattributes`, `README.md` (7,759 bytes). `.py` files: 0. Pickle-like files (.bin/.pt/.pth/.pkl/.ckpt/.gguf/.msgpack/.h5/.onnx): 0. Directories: 0.

#### Safetensors headers — Qwen/Qwen2.5-7B-Instruct

| File | Header bytes N | Tensors | Dtypes (tensor count) | Parameters from shapes | 8 + N + data = listed size |
|---|---:|---:|---|---:|---|
| `model-00001-of-00004.safetensors` | 9,368 | 82 | {'BF16': 82} | 1,972,716,032 | 3,945,441,440 = 3,945,441,440: True |
| `model-00002-of-00004.safetensors` | 11,080 | 97 | {'BF16': 97} | 1,932,357,632 | 3,864,726,352 = 3,864,726,352: True |
| `model-00003-of-00004.safetensors` | 11,152 | 97 | {'BF16': 97} | 1,932,357,632 | 3,864,726,424 = 3,864,726,424: True |
| `model-00004-of-00004.safetensors` | 7,232 | 63 | {'BF16': 63} | 1,778,185,216 | 3,556,377,672 = 3,556,377,672: True |

All files: 339 tensors, dtypes {'BF16': 339}; parameters from shapes **7,615,616,512** (API record: 7,615,616,512; equal: True). Embedding and head tensors: {"model.embed_tokens.weight": {"file": "model-00001-of-00004.safetensors", "dtype": "BF16", "shape": [152064, 3584]}, "lm_head.weight": {"file": "model-00004-of-00004.safetensors", "dtype": "BF16", "shape": [152064, 3584]}}.

#### File list at `645b8482494e31b6b752272bf7f7f273ef0f3caf` — zai-org/GLM-4-9B-0414

| Path | Bytes | Class | SHA-256 (LFS oid, or computed if fetched) | git blob SHA-1 |
|---|---:|---|---|---|
| `.gitattributes` | 1,569 | **NOT on allowlist; not fetched, not loaded** | `— (not fetched; none at source)` | `b362a683e5e6b20f5c7ddcddee82d27bb26d9e99` |
| `LICENSE` | 1,064 | allowlisted: LICENSE | `d08ac7b31e69ddf9845d56f2705325e69873f87b0b34b4bd53a3185428a784ae (computed)` | `cf2a38504aa4ec4e24fb6c606aee78c14918a78b` |
| `README.md` | 43,961 | **NOT on allowlist; not fetched, not loaded** | `— (not fetched; none at source)` | `7bfbb98627affba0086db49937ead6fdf7b0287d` |
| `chat_template.jinja` | 1,015 | allowlisted: chat_template.jinja | `db700f25fa300e53634c6fc78dee86b7fbd6d27e624edb855b18a4078c83a822 (computed)` | `fdd583731de8bdf1830d38a3e34f7cd8f80605dd` |
| `config.json` | 689 | allowlisted: config.json | `98794d8150da03ca7baec63208584810d01caf43427e376071c00e770f4b4fa7 (computed)` | `9ecfae699d5973828d1915369265c15f26c175df` |
| `generation_config.json` | 160 | allowlisted: generation_config.json | `56ee0be8c595f22a6a80a822096533e10455fcd1e859e0fc36a6e760088147fa (computed)` | `fad97f31b18ab9c97c65a0361061784c9b6e4b81` |
| `model-00001-of-00004.safetensors` | 4,984,283,160 | allowlisted: weights | `f428f8621a3b09c8dc85640d35b147fd52515c4de3eeed71a0bd24fe28a475e8 (LFS)` | `2a553138d4988d0afb4633d0dfd4fafc7db02eb1` |
| `model-00002-of-00004.safetensors` | 4,895,274,600 | allowlisted: weights | `5fe3a4f6c126a8f831df97dcd3436660b5e744f7307b84e8512d4847c369b359 (LFS)` | `7b7c38ca62b7d5edf9126de9845497b8afb9b7be` |
| `model-00003-of-00004.safetensors` | 4,895,274,616 | allowlisted: weights | `9716302a052d79c2750e3c98d34f4c4048871092831fc158cd89286513df83d9 (LFS)` | `d341f73c0c7144727c02fef16d298699f752d6b1` |
| `model-00004-of-00004.safetensors` | 4,025,786,080 | allowlisted: weights | `d81b5e2c294f5f2aecd6c82ae522f86a4ce25c00d24bab19bb41386ab6874de4 (LFS)` | `d9a3b2ebcc0f7972705a58017e58d346856aea3e` |
| `model.safetensors.index.json` | 43,614 | allowlisted: model.safetensors.index.json | `— (not fetched; none at source)` | `4249927b07765edc88b15824d344f46356be7089` |
| `special_tokens_map.json` | 601 | allowlisted: tokenizer | `— (not fetched; none at source)` | `582da4ad333feaaa0c427b4678a3e48447ea932f` |
| `tokenizer.json` | 19,966,496 | allowlisted: tokenizer | `76ebeac0d8bd7879ead7b43c16b44981f277e47225de2bd7de9ae1a6cc664a8c (LFS)` | `4d1dde37a2715c11628fc84bf571976f9f80eb69` |
| `tokenizer_config.json` | 4,170 | allowlisted: tokenizer | `e316474d867ad1f91165a12d90c73b27a7e0f9a1c9293831cca66c792bfe9a36 (computed)` | `b79e60cb8d3ae38f85f30f5740cab08f531749fa` |

Allowlisted bytes: **18,820,636,265** (weights 18,800,618,456; other allowlisted files 20,017,809). Not on the allowlist: `.gitattributes`, `README.md` (45,530 bytes). `.py` files: 0. Pickle-like files (.bin/.pt/.pth/.pkl/.ckpt/.gguf/.msgpack/.h5/.onnx): 0. Directories: 0.

#### Safetensors headers — zai-org/GLM-4-9B-0414

| File | Header bytes N | Tensors | Dtypes (tensor count) | Parameters from shapes | 8 + N + data = listed size |
|---|---:|---:|---|---:|---|
| `model-00001-of-00004.safetensors` | 14,352 | 125 | {'BF16': 125} | 2,492,134,400 | 4,984,283,160 = 4,984,283,160: True |
| `model-00002-of-00004.safetensors` | 18,016 | 156 | {'BF16': 156} | 2,447,628,288 | 4,895,274,600 = 4,895,274,600: True |
| `model-00003-of-00004.safetensors` | 18,032 | 156 | {'BF16': 156} | 2,447,628,288 | 4,895,274,616 = 4,895,274,616: True |
| `model-00004-of-00004.safetensors` | 9,944 | 86 | {'BF16': 86} | 2,012,888,064 | 4,025,786,080 = 4,025,786,080: True |

All files: 523 tensors, dtypes {'BF16': 523}; parameters from shapes **9,400,279,040** (API record: 9,400,279,040; equal: True). Embedding and head tensors: {"model.embed_tokens.weight": {"file": "model-00001-of-00004.safetensors", "dtype": "BF16", "shape": [151552, 4096]}, "lm_head.weight": {"file": "model-00004-of-00004.safetensors", "dtype": "BF16", "shape": [151552, 4096]}}.

#### Pre-fetch reads (bytes of model-repository files transferred in this verification)

| # | URL | Range | Bytes | SHA-256 of the bytes received |
|---:|---|---|---:|---|
| 1 | `https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775/LICENSE` | whole file | 11,343 | `832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e` |
| 2 | `https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775/config.json` | whole file | 659 | `18e18afcaccafade98daf13a54092927904649e1dd4eba8299ab717d5d94ff45` |
| 3 | `https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775/generation_config.json` | whole file | 242 | `e558847a8b4402616f1273797b015104dc266fe4b520056fca88823ba8f8ebe6` |
| 4 | `https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775/tokenizer_config.json` | whole file | 7,305 | `5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583` |
| 5 | `https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775/model.safetensors` | 0-7 | 8 | `a1d29c2f07258201978309aaa52cb7d46f5eea38c094ad9c22472f9544a6b365` |
| 6 | `https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/resolve/7ae557604adf67be50417f59c2c2f167def9a775/model.safetensors` | 8-32287 | 32,280 | `bd808652be103f0e4e29786b9aa8829e0f38607880486926c7246ee2de577a76` |
| 7 | `https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/resolve/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/LICENSE` | whole file | 11,343 | `832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e` |
| 8 | `https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/resolve/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/config.json` | whole file | 660 | `98d2ff8cc47488d08a2b0b3acf4eb99ef210779b42bd48605f6b8e36acdbf670` |
| 9 | `https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/resolve/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/generation_config.json` | whole file | 242 | `e558847a8b4402616f1273797b015104dc266fe4b520056fca88823ba8f8ebe6` |
| 10 | `https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/resolve/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/tokenizer_config.json` | whole file | 7,305 | `5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583` |
| 11 | `https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/resolve/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/model.safetensors` | 0-7 | 8 | `45e93f92e1af4b5d7a6c0eead8406f95f5bedb88727a979b90695f2af461b008` |
| 12 | `https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/resolve/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/model.safetensors` | 8-38535 | 38,528 | `eac4d0168b061b8290204e7b5fffebb8a9fc122137656d41bb60d24b95706948` |
| 13 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/LICENSE` | whole file | 11,343 | `832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e` |
| 14 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/config.json` | whole file | 663 | `7463bb0ea78315365e6c6b74de4e73bbcc8359dfb0c5a737584e077d42c0b03c` |
| 15 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/generation_config.json` | whole file | 243 | `3a8f9087e486054c8a4a08dae2e5a3ba62e23da212b5b8c08bc42cb983c3459f` |
| 16 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/tokenizer_config.json` | whole file | 7,305 | `5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583` |
| 17 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/model-00001-of-00004.safetensors` | 0-7 | 8 | `3ed0650a588f43d4fd8aa146d3cb763cd03f2659a3535384e63fe38a8b3516ae` |
| 18 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/model-00001-of-00004.safetensors` | 8-9375 | 9,368 | `3afb560369ab8160cae46cbd11dad701a835c20a3ad9dd4562d0b2696e445cae` |
| 19 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/model-00002-of-00004.safetensors` | 0-7 | 8 | `e729f73ddba926f7e942d9154661e5dfdff592b60f684995972dcbd7730b4aff` |
| 20 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/model-00002-of-00004.safetensors` | 8-11087 | 11,080 | `20e0d104bddf53b6cf4ec70ff5bc40fdaef61da779ed2f57527d6390bb6abc67` |
| 21 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/model-00003-of-00004.safetensors` | 0-7 | 8 | `072c11d76d7dc5f199a55cca35747f0e38733f3d054c733bce4ae26a28ba619e` |
| 22 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/model-00003-of-00004.safetensors` | 8-11159 | 11,152 | `7d4c92793e1771da420b91e721c5d6858076b06691f1bf1bca16b457ec8ed52a` |
| 23 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/model-00004-of-00004.safetensors` | 0-7 | 8 | `7f952f8c7729db53da09f44d063e248ec907c0d57ac7c2564fd38f421e37ab18` |
| 24 | `https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/resolve/a09a35458c702b33eeacc393d103063234e8bc28/model-00004-of-00004.safetensors` | 8-7239 | 7,232 | `ce6c55b46ee119c95277aa1dadfdb6031f130e44f6ead73f83280278ce92e896` |
| 25 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/LICENSE` | whole file | 1,064 | `d08ac7b31e69ddf9845d56f2705325e69873f87b0b34b4bd53a3185428a784ae` |
| 26 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/config.json` | whole file | 689 | `98794d8150da03ca7baec63208584810d01caf43427e376071c00e770f4b4fa7` |
| 27 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/generation_config.json` | whole file | 160 | `56ee0be8c595f22a6a80a822096533e10455fcd1e859e0fc36a6e760088147fa` |
| 28 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/tokenizer_config.json` | whole file | 4,170 | `e316474d867ad1f91165a12d90c73b27a7e0f9a1c9293831cca66c792bfe9a36` |
| 29 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/chat_template.jinja` | whole file | 1,015 | `db700f25fa300e53634c6fc78dee86b7fbd6d27e624edb855b18a4078c83a822` |
| 30 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/model-00001-of-00004.safetensors` | 0-7 | 8 | `f15c245423d5d12f5e4f8cfb4aa6e8eb269c6587ada8a1479d626e9419ceb6be` |
| 31 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/model-00001-of-00004.safetensors` | 8-14359 | 14,352 | `fa35c2b9c5f4baa874f9765ebbf89c566aa05b35c0667b7a36279c976f8feba5` |
| 32 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/model-00002-of-00004.safetensors` | 0-7 | 8 | `f86072c1a59d153fc1671e6b7f173720822f8b709f99fb4b83795ad9d7f9c68d` |
| 33 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/model-00002-of-00004.safetensors` | 8-18023 | 18,016 | `86bee0502803c07a7861b9bc7a85a20644a21f4b11b943a9fb4faf112866f198` |
| 34 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/model-00003-of-00004.safetensors` | 0-7 | 8 | `33e20711b01dbac83999ad7d69a548ca5c936d2a2cc666291bfd4e2ae6bf191c` |
| 35 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/model-00003-of-00004.safetensors` | 8-18039 | 18,032 | `8caf4ee8a7a9330c2f2d118b7c84ce47661f70579726a87fa8f069f2efc13f2b` |
| 36 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/model-00004-of-00004.safetensors` | 0-7 | 8 | `b0ba8b19389c4cce378d24043568e6790ebfdb7c36cf04e5598b985f1bd9fb57` |
| 37 | `https://huggingface.co/zai-org/GLM-4-9B-0414/resolve/645b8482494e31b6b752272bf7f7f273ef0f3caf/model-00004-of-00004.safetensors` | 8-9951 | 9,944 | `34b0622f674434505920a843d788dfa912310c4771e10f773216ccbea8660ad6` |

Total pre-fetch reads: **235,815 bytes** in 37 requests (of which `zai-org/GLM-4-9B-0414`: 67,474; the three Qwen repositories: 168,341). Response bodies only; HTTP headers and redirect bodies are not counted.

#### API and metadata JSON responses (not files of a model repository)

| Source log | Requests | Body bytes |
|---|---:|---:|
| `raw/api/fetch_log.tsv` | 8 | 36,517 |
| `raw/api/fetch_log_trees.tsv` | 4 | 7,238 |
| `raw/pypi/fetch_log.tsv` | 24 | 24,713,676 |
| `raw/github/fetch_log.tsv` | 58 | 3,046,570 |
| `raw/pypi/fetch_log_versions.tsv` (per-version PyPI JSON) | 27 | 952,289 |
| `raw/reference/apache_LICENSE-2.0.txt` (canonical licence text from apache.org, for comparison) | 1 | 11,358 |
| `raw/github/fetch_log_extra.tsv` (one raw source file) | 1 | 17,248 |

#### Ledger arithmetic (bytes)

| | With GLM (four models) | Without GLM (three Qwen models) |
|---|---:|---:|
| Already downloaded (ADR-0033 section 4.1) | 1,502,260,446 | 1,502,260,446 |
| Models, allowlisted files, from the listings read here | 38,162,000,477 | 19,341,364,212 |
| Python packages (ADR allowance 0.15 GB) | 150,000,000 | 150,000,000 |
| Datasets (ADR ceiling 1.00 GB) | 1,000,000,000 | 1,000,000,000 |
| **Planned cumulative total after M0** | 40,814,260,923 | 21,993,624,658 |
| **M0 ceiling = planned total + 1,000,000,000** | 41,814,260,923 | 22,993,624,658 |
| Left under 50,000,000,000 after the planned total | 9,185,739,077 | 28,006,375,342 |
| Left under the limit if M0 reaches its ceiling | 8,185,739,077 | 27,006,375,342 |
| Planned total if the pre-fetch reads are ruled to count | 40,814,496,738 | 21,993,792,999 |
| Planned total if pre-fetch reads and WikiText-2 (7,030,741; choice 14) both count | 40,821,527,479 | 22,000,823,740 |
