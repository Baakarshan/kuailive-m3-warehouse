"""验证 Parquet NTZ 与文本 UTC 解析得到同一绝对时刻。"""

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

s = SparkSession.builder.appName("时间转换一致性").getOrCreate()
s.sparkContext.setLogLevel("WARN")
x = s.sql("SELECT CAST('2026-03-03 16:00:00.123456' AS TIMESTAMP_NTZ) raw")
r = x.select(
    F.unix_micros(
        F.to_timestamp(F.concat(F.col("raw").cast("string"), F.lit("Z")))
    ).alias("string_path"),
    F.unix_micros(
        F.convert_timezone(F.lit("UTC"), F.lit("Asia/Shanghai"), F.col("raw")).cast(
            "timestamp"
        )
    ).alias("native_path"),
).first()
assert r.string_path == r.native_path, r
print("TIMESTAMP conversion_consistency passed", flush=True)
s.stop()
