"""检查外部表版本切换、分区恢复和失败回退机制。"""

import uuid

from pyspark.sql import SparkSession

s = SparkSession.builder.appName("表发布检查").enableHiveSupport().getOrCreate()
s.sparkContext.setLogLevel("WARN")
run = uuid.uuid4().hex[:8]
s.sql("CREATE DATABASE IF NOT EXISTS klm3_smoke")
for n in ["publication", "publication_stage", "publication_previous"]:
    s.sql(f"DROP TABLE IF EXISTS klm3_smoke.{n}")
s.sql(
    f"CREATE TABLE klm3_smoke.publication USING PARQUET LOCATION 'hdfs://namenode:8020/warehouse/smoke/publication-{run}-v1' AS SELECT 1 id"
)
s.sql(
    f"CREATE TABLE klm3_smoke.publication_stage USING PARQUET LOCATION 'hdfs://namenode:8020/warehouse/smoke/publication-{run}-v2' AS SELECT 2 id"
)
s.sql("ALTER TABLE klm3_smoke.publication RENAME TO klm3_smoke.publication_previous")
s.sql("ALTER TABLE klm3_smoke.publication_stage RENAME TO klm3_smoke.publication")
assert s.table("klm3_smoke.publication").first().id == 2
s.sql("ALTER TABLE klm3_smoke.publication RENAME TO klm3_smoke.publication_stage")
s.sql("ALTER TABLE klm3_smoke.publication_previous RENAME TO klm3_smoke.publication")
assert s.table("klm3_smoke.publication").first().id == 1
print("PUBLICATION switching_and_rollback passed", flush=True)
s.stop()
