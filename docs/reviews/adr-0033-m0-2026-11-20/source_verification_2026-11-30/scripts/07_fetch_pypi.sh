#!/bin/sh
# Step 6a: PyPI JSON (metadata only; no package file is fetched, nothing is installed).
O=/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130
LOG=$O/raw/pypi/fetch_log.tsv
get() { # name url
  code=$(curl -sS --max-time 120 -o "$O/raw/pypi/$1" -w '%{http_code}\t%{size_download}' "$2")
  printf '%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$2" "$code" "$(shasum -a 256 "$O/raw/pypi/$1" | cut -d' ' -f1)" >> $LOG
}
for v in 4.51.2 4.51.3 4.57.1 4.57.6; do get transformers-$v.json https://pypi.org/pypi/transformers/$v/json; done
for p in tokenizers safetensors huggingface-hub numpy regex pyyaml packaging requests filelock tqdm fsspec typing-extensions hf-xet charset-normalizer idna urllib3 certifi jinja2 markupsafe torch; do
  get $p.index.json https://pypi.org/pypi/$p/json
done
cat $LOG
