import json
from pathlib import Path

from pyspark.sql import SparkSession

s = (
    SparkSession.builder.appName("KuaiLive-M3 环境验收")
    .enableHiveSupport()
    .getOrCreate()
)
s.sql("CREATE DATABASE IF NOT EXISTS klm3_smoke")
s.sql(
    "CREATE TABLE IF NOT EXISTS klm3_smoke.connectivity(id BIGINT) USING PARQUET PARTITIONED BY (event_date DATE) LOCATION 'hdfs://namenode:8020/warehouse/smoke/connectivity'"
)
s.sql(
    "INSERT OVERWRITE klm3_smoke.connectivity PARTITION (event_date='2026-03-04') SELECT CAST(1 AS BIGINT)"
)
rows = s.sql("SELECT * FROM klm3_smoke.connectivity").collect()
assert len(rows) == 1 and rows[0].id == 1
s.sql("SHOW PARTITIONS klm3_smoke.connectivity").show(truncate=False)
s.sql("SELECT * FROM klm3_smoke.connectivity").show()
Path("/opt/project/manifests/smoke.json").write_text(
    json.dumps(
        {
            "spark": s.version,
            "rows": len(rows),
            "hdfs_write": True,
            "hive_catalog": True,
            "partition_overwrite": True,
        },
        indent=2,
    )
)
s.stop()
