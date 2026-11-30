#!/bin/sh
# Step 1: model API records and commit lists. Plain HTTPS, curl default User-Agent, no token.
O=/Users/daniellaloush/dandush03/ArborLM/experiments/_scratch/m0_source_verification_20261130
LOG=$O/raw/api/fetch_log.tsv
for repo in Qwen/Qwen2.5-0.5B-Instruct Qwen/Qwen2.5-1.5B-Instruct Qwen/Qwen2.5-7B-Instruct zai-org/GLM-4-9B-0414; do
  n=$(echo $repo | tr '/' '__')
  for pair in "model|https://huggingface.co/api/models/$repo" "commits|https://huggingface.co/api/models/$repo/commits/main"; do
    kind=${pair%%|*}; url=${pair#*|}
    out=$O/raw/api/${n}.${kind}.json
    code=$(curl -sS --max-time 60 -D $O/raw/api/${n}.${kind}.headers.txt -o $out -w '%{http_code}\t%{size_download}' "$url")
    printf '%s\t%s\t%s\t%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$url" "$code" "$(shasum -a 256 $out | cut -d' ' -f1)" >> $LOG
  done
done
cat $LOG
