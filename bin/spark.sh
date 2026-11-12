#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
docker compose exec -T namenode hdfs dfsadmin -safemode wait >/dev/null
docker compose exec -T spark python3 - <<'READY'
import socket, time
for attempt in range(60):
    try:
        with socket.create_connection(("metastore", 9083), timeout=2):
            break
    except OSError:
        time.sleep(2)
else:
    raise RuntimeError("Metastore 9083 未就绪")
READY
docker compose exec -T spark /opt/spark/bin/spark-submit --master 'local[6]' --driver-memory 10g --conf spark.sql.shuffle.partitions=96 --conf spark.sql.adaptive.enabled=true --conf spark.sql.session.timeZone=Asia/Shanghai --conf spark.sql.hive.metastore.version=3.1.3 --conf spark.sql.hive.metastore.jars=path --conf 'spark.sql.hive.metastore.jars.path=file:///opt/hive/lib/*' --conf spark.hadoop.hive.metastore.uris=thrift://metastore:9083 "$@"
