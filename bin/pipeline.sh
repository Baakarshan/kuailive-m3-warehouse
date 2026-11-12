#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
stage=""
args=("$@")
for ((i=0;i<${#args[@]};i++)); do if [ "${args[$i]}" = "--stage" ]; then stage="${args[$((i+1))]}"; fi; done
if [ "$stage" = "ingest" ]; then
  uv run python bin/prepare_ods.py
  exec ./bin/upload_ods.sh
fi
./bin/spark.sh src/warehouse/pipeline.py "$@"
