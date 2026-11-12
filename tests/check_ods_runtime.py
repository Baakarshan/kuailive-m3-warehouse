"""用已接入的真实数据检查 Spark 时间读取与 HDFS Parquet。"""

import json
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

s = SparkSession.builder.appName("ODS 真实数据检查").getOrCreate()
s.sparkContext.setLogLevel("WARN")
root = "hdfs://namenode:8020/warehouse/kuailive_m3/ods/"
room = s.read.parquet(root + "live_room_meta")
n = room.count()
assert n == 6564013
assert room.select("live_id").distinct().count() == n
# Arrow 的无时区时间戳在 Spark 中保持 NTZ；显式按来源 UTC 转换。
assert room.schema["start_timestamp"].dataType.simpleString() == "timestamp_ntz"
x = (
    room.select("start_timestamp")
    .limit(1)
    .withColumn(
        "instant",
        F.to_timestamp(F.concat(F.col("start_timestamp").cast("string"), F.lit("Z"))),
    )
    .first()
)
result = {
    "rows": n,
    "unique_live_ids": n,
    "source_timestamp_type": "timestamp_ntz",
    "source_time": str(x.start_timestamp),
    "converted_time": str(x.instant),
    "passed": True,
}
Path("/opt/project/manifests/ods-runtime-tests.json").write_text(
    json.dumps(result, indent=2)
)
print(result, flush=True)
s.stop()
