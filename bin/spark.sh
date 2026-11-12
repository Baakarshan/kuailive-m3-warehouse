#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose exec -T spark /opt/spark/bin/spark-submit --master 'local[6]' --driver-memory 10g --conf spark.sql.shuffle.partitions=96 --conf spark.sql.adaptive.enabled=true --conf spark.sql.session.timeZone=Asia/Shanghai --conf spark.sql.hive.metastore.version=3.1.3 --conf spark.sql.hive.metastore.jars=path --conf 'spark.sql.hive.metastore.jars.path=file:///opt/hive/lib/*' --conf spark.hadoop.hive.metastore.uris=thrift://metastore:9083 "$@"
