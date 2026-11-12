"""使用项目 Spark 环境执行课程演示中的业务查询。"""

import argparse
from pathlib import Path

from pyspark.sql import SparkSession

p = argparse.ArgumentParser()
p.add_argument("--profile", choices=["dev", "full"], default="full")
a = p.parse_args()
s = SparkSession.builder.appName("内容运营 SQL 查询").enableHiveSupport().getOrCreate()
s.sparkContext.setLogLevel("WARN")
try:
    queries = (
        Path("/opt/project/examples/operations.sql")
        .read_text()
        .replace("{profile}", a.profile)
    )
    for query in queries.split(";"):
        if query.strip():
            print(query.strip(), flush=True)
            s.sql(query).show(60, truncate=False)
finally:
    s.stop()
