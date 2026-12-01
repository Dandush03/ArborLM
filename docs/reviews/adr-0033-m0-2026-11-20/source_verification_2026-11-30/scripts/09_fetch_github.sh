#!/bin/sh
# Step 6c: tagged source of the library, read from GitHub (API listings and raw files). No clone.
O=/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130
G=$O/raw/github; LOG=$G/fetch_log.tsv
get() { code=$(curl -sS --max-time 60 -o "$G/$1" -w '%{http_code}\t%{size_download}' "$2"); printf '%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$2" "$code" "$(shasum -a 256 "$G/$1" | cut -d' ' -f1)" >> $LOG; }
A=https://api.github.com/repos/huggingface/transformers
R=https://raw.githubusercontent.com/huggingface/transformers
for t in v4.51.2 v4.51.3 v4.57.1 v4.57.6; do
  get ref_tag_$t.json $A/git/ref/tags/$t
  get models_dir_$t.json "$A/contents/src/transformers/models?ref=$t"
  get glm4_dir_$t.json "$A/contents/src/transformers/models/glm4?ref=$t"
  get qwen2_dir_$t.json "$A/contents/src/transformers/models/qwen2?ref=$t"
done
for t in v4.51.2 v4.51.3 v4.57.1; do
  for f in models/glm4/modeling_glm4.py models/glm4/configuration_glm4.py models/glm4/__init__.py models/qwen2/modeling_qwen2.py models/qwen2/configuration_qwen2.py models/qwen2/tokenization_qwen2.py models/qwen2/tokenization_qwen2_fast.py models/auto/configuration_auto.py models/auto/modeling_auto.py models/auto/tokenization_auto.py tokenization_utils_base.py utils/hub.py dependency_versions_table.py; do
    get ${t}__$(echo $f | tr '/' '_') $R/$t/src/transformers/$f
  done
  get ${t}__setup.py $R/$t/setup.py
done
cat $LOG | cut -f2,3
