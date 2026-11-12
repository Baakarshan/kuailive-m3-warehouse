"""全量直播来源时间与业务分区核对。"""

import json
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

s = SparkSession.builder.appName("直播来源日期核对").getOrCreate()
s.sparkContext.setLogLevel("WARN")
d = s.read.parquet("hdfs://namenode:8020/warehouse/kuailive_m3/ods/live_interaction")
t = F.to_timestamp(F.concat(F.col("live_play_start_timestamp"), F.lit("Z")))
x = d.withColumn("instant", t).agg(
    F.count("*").alias("rows"),
    F.sum(
        F.when(
            F.col("instant").isNull()
            | F.col("p_date").isNull()
            | (F.date_format("instant", "yyyyMMdd") != F.col("p_date")),
            1,
        ).otherwise(0)
    ).alias("mismatch"),
)
r = x.first().asDict()
assert r["rows"] == 35806596 and r["mismatch"] == 0, r
Path("/opt/project/manifests/live-time-full-check.json").write_text(
    json.dumps(r, indent=2)
)
print(r, flush=True)
s.stop()
