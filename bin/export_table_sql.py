"""从 Spark 目录导出 ODS、DIM、DWD、DWS 和 ADS 的实际建表语句。"""

import argparse
import json
from pathlib import Path

from pyspark.sql import SparkSession

parser = argparse.ArgumentParser()
parser.add_argument("--profile", choices=["dev", "full"], default="full")
args = parser.parse_args()
root = Path("/opt/project")
spark = (
    SparkSession.builder.appName("导出完整建表 SQL").enableHiveSupport().getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")
tables = []
try:
    for layer in ["ods", "dim", "dwd", "dws", "ads"]:
        database = f"klm3_{args.profile}_{layer}"
        for table in spark.sql(f"SHOW TABLES IN {database}").collect():
            assert not table.isTemporary
            name = table.tableName
            assert "_stage_" not in name and "_previous_" not in name
            ddl = spark.sql(f"SHOW CREATE TABLE {database}.{name}").first()[0]
            (root / "sql" / f"{name}.sql").write_text(ddl + ";\n")
            tables.append(
                {"database": database, "table": name, "file": f"sql/{name}.sql"}
            )
    (root / "manifests" / f"table-sql-{args.profile}.json").write_text(
        json.dumps(tables, ensure_ascii=False, indent=2)
    )
    print("SQL_EXPORT", args.profile, len(tables), flush=True)
finally:
    spark.stop()
