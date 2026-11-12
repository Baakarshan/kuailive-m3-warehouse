"""为业务结果生成可复核指纹，忽略运行时间等追踪字段。"""

import argparse
import json
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

p = argparse.ArgumentParser()
p.add_argument("--profile", default="dev")
p.add_argument("--label", required=True)
p.add_argument("--compare")
a = p.parse_args()
s = SparkSession.builder.appName("重跑结果核对").enableHiveSupport().getOrCreate()
s.sparkContext.setLogLevel("WARN")
root = Path("/opt/project/manifests")
results = {}
for layer in ["dim", "dwd", "dws", "ads"]:
    database = f"klm3_{a.profile}_{layer}"
    for row in s.sql(f"SHOW TABLES IN {database}").collect():
        if row.tableName == "ads_quality_summary":
            continue
        df = s.table(database + "." + row.tableName)
        fields = sorted(
            c for c in df.columns if c not in ["run_id", "ingest_ts", "ingest_batch"]
        )
        result = (
            df.agg(
                F.count("*").alias("rows"),
                F.sum(
                    F.xxhash64(*[F.col(c) for c in fields]).cast("decimal(38,0)")
                ).alias("content_hash"),
            )
            .first()
            .asDict()
        )
        results[row.tableName] = {k: str(v) for k, v in result.items()}
        print(row.tableName, results[row.tableName], flush=True)
path = root / f"fingerprint-{a.profile}-{a.label}.json"
path.write_text(json.dumps(results, indent=2))
if a.compare:
    previous = json.loads(
        (root / f"fingerprint-{a.profile}-{a.compare}.json").read_text()
    )
    assert previous == results, {
        k: (previous.get(k), v) for k, v in results.items() if previous.get(k) != v
    }
    print("REPRODUCIBILITY passed", flush=True)
s.stop()
