"""从 Metastore 导出实际表字段与中文说明。"""

import argparse
import csv
import json
from pathlib import Path

import pymysql

R = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument("--profile", choices=["dev", "full"], default="dev")
a = p.parse_args()
env = dict(
    line.split("=", 1)
    for line in (R / ".env").read_text().splitlines()
    if "=" in line and not line.startswith("#")
)
conn = pymysql.connect(
    host="127.0.0.1",
    port=13306,
    user="hive",
    password=env["MYSQL_PASSWORD"],
    database="metastore",
    cursorclass=pymysql.cursors.DictCursor,
)
with conn.cursor() as c:
    c.execute(
        "SELECT d.NAME AS database_name,t.TBL_NAME AS table_name,c.COLUMN_NAME AS field_name,c.TYPE_NAME AS field_type,c.INTEGER_IDX AS position FROM TBLS t JOIN DBS d ON t.DB_ID=d.DB_ID JOIN SDS sd ON sd.SD_ID=t.SD_ID JOIN COLUMNS_V2 c ON c.CD_ID=sd.CD_ID WHERE d.NAME LIKE %s ORDER BY d.NAME,t.TBL_NAME,c.INTEGER_IDX",
        ("klm3_" + a.profile + "_%",),
    )
    rows = list(c.fetchall())
    c.execute(
        "SELECT d.NAME AS database_name,t.TBL_NAME AS table_name,k.PKEY_NAME AS field_name,k.PKEY_TYPE AS field_type,k.INTEGER_IDX AS position FROM TBLS t JOIN DBS d ON t.DB_ID=d.DB_ID JOIN PARTITION_KEYS k ON k.TBL_ID=t.TBL_ID WHERE d.NAME LIKE %s ORDER BY d.NAME,t.TBL_NAME,k.INTEGER_IDX",
        ("klm3_" + a.profile + "_%",),
    )
    partitions = list(c.fetchall())
conn.close()
contract = json.loads((R / "config/table-contracts.json").read_text())
descriptions = json.loads((R / "config/field-descriptions.json").read_text())
descriptions.update(
    json.loads((R / "config/derived-field-descriptions.json").read_text())
)
for row in rows + partitions:
    field = next(
        (
            f
            for f in contract.get(row["table_name"], [])
            if f["name"] == row["field_name"]
        ),
        {},
    )
    row["description"] = field.get("description") or descriptions.get(
        row["field_name"], ""
    )
    row["rule"] = field.get("rule", "")
    row["partition"] = row in partitions
missing = sorted({r["field_name"] for r in rows + partitions if not r["description"]})
assert not missing, f"字段缺少中文说明：{missing}"
folder = R / "artifacts/catalog"
folder.mkdir(parents=True, exist_ok=True)
with (folder / (a.profile + "-fields.csv")).open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "database_name",
            "table_name",
            "field_name",
            "field_type",
            "position",
            "description",
            "rule",
            "partition",
        ],
    )
    writer.writeheader()
    writer.writerows(rows + partitions)
print("导出字段", len(rows + partitions))
