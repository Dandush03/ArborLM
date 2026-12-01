#!/bin/sh
# Step 2: recursive file listing at the pinned 40-character revision.
O=/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130
LOG=$O/raw/api/fetch_log_trees.tsv
while read repo sha; do
  n=$(echo $repo | tr '/' '_')
  url="https://huggingface.co/api/models/$repo/tree/$sha?recursive=true"
  out=$O/raw/api/${n}.tree.${sha}.json
  code=$(curl -sS --max-time 60 -D $O/raw/api/${n}.tree.headers.txt -o $out -w '%{http_code}\t%{size_download}' "$url")
  printf '%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$url" "$code" "$(shasum -a 256 $out | cut -d' ' -f1)" >> $LOG
done <<LIST
Qwen/Qwen2.5-0.5B-Instruct 7ae557604adf67be50417f59c2c2f167def9a775
Qwen/Qwen2.5-1.5B-Instruct 989aa7980e4cf806f80c7fef2b1adb7bc71aa306
Qwen/Qwen2.5-7B-Instruct a09a35458c702b33eeacc393d103063234e8bc28
zai-org/GLM-4-9B-0414 645b8482494e31b6b752272bf7f7f273ef0f3caf
LIST
cat $LOG
grep -il '^link:' $O/raw/api/*.tree.headers.txt
