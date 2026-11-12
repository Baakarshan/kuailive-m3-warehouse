#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
for folder in data/staging/ods/*; do
  [ -f "$folder/_manifest.json" ] || { echo "接入未完成: $folder"; exit 1; }
  name=$(basename "$folder")
  docker compose exec -T namenode hdfs dfs -mkdir -p /warehouse/kuailive_m3/ods
  docker compose exec -T namenode hdfs dfs -put -f "/opt/project/$folder" /warehouse/kuailive_m3/ods/
done
