"""汇总实际运行证据，生成课程验收说明。"""

import hashlib
import json
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((R / path).read_text())


version = read("data/publish/full/current.json")["version"]
base = R / "data/publish/full" / version
run = read(f"manifests/run-{version}.json")
assert run["success"] and run["profile"] == "full"
quality = pd.read_parquet(base / "ads_quality_summary.parquet")
assert not (quality.blocking & ~quality.passed).any()
freeze = read("docs/baseline-v1/manifest.json")
for name, expected in freeze["files"].items():
    assert (
        hashlib.sha256((R / "docs/baseline-v1" / name).read_bytes()).hexdigest()
        == expected
    )
sources = read("manifests/ingest-summary.json")
downloads = read("manifests/downloads.json")
assert len(sources) == len(downloads) == 15
assert len({x["source_revision"] for x in downloads}) == 1
sql = read("manifests/table-sql-full.json")
fields = pd.read_csv(R / "artifacts/catalog/full-fields.csv")
assert len(sql) == fields.table_name.nunique() == 46
assert fields.description.notna().all()
for entry in sql:
    assert (R / entry["file"]).is_file()
window = read("manifests/window-tests.json")
assert window["passed"] and len(window["cases"]) == 9
smoke = read("manifests/smoke-after-restart.json")
assert all(smoke[k] for k in ["hdfs_write", "hive_catalog", "partition_overwrite"])
before = read("manifests/fingerprint-dev-before.json")
after = read("manifests/fingerprint-dev-after.json")
assert {k: v for k, v in before.items() if k != "ads_watch_quantiles"} == {
    k: v for k, v in after.items() if k != "ads_watch_quantiles"
}
assert read("manifests/fingerprint-dev-exact-before.json") == read(
    "manifests/fingerprint-dev-exact-after.json"
)
assert (
    "PUBLICATION switching_and_rollback passed"
    in (R / "logs/table-publication-tests.log").read_text()
)
checks = {}
for file, profile, count in [
    ("dashboard-tests.json", "full", 5),
    ("dashboard-filter-tests.json", "full", 3),
]:
    entries = [x for x in read("manifests/" + file) if x["profile"] == profile]
    assert len(entries) == count and all(
        x["passed"] and x["version"] == version for x in entries
    )
    checks[file] = len(entries)
export = read("manifests/download-tests.json")
assert export["version"] == version and len(export["results"]) == 5
assert all(x["passed"] for x in export["results"])
for name in [
    "课程报告.docx",
    "课程报告.pdf",
    "答辩汇报.pptx",
    "关键操作-Spark执行.mp4",
    "关键操作-分析展示.mp4",
]:
    assert (R / "deliverables" / name).stat().st_size > 0
rows = sum(x["rows"] for x in sources)
record = {
    "version": version,
    "source_files": len(sources),
    "source_rows": rows,
    "tables": len(sql),
    "fields": len(fields),
    "quality_checks": len(quality),
    "blocking_failures": 0,
    "nonblocking_differences": int((~quality.blocking & ~quality.passed).sum()),
    "window_cases": len(window["cases"]),
    "pages": 5,
    "periods": 3,
    "csv_exports": 5,
    "baseline_revision": freeze["revision"],
    "passed": True,
}
(R / "manifests/final-acceptance.json").write_text(
    json.dumps(record, ensure_ascii=False, indent=2)
)
text = f"""# 验收与交付

本次验收使用完整公开样本，发布版本为 {version}，对应 manifests/run-{version}.json。飞书设计基线为第112版，正文、附件和校验值保存在 docs/baseline-v1，逐文件校验一致。

## 数据与分层

固定来源版本接入15个非嵌入文件，共{rows:,}条记录。原始文件与下载校验记录保留；ODS、DIM、DWD、DWS、ADS共46张表，{len(fields)}个字段均有中文说明。实际建表语句在 sql，字段字典在 artifacts/catalog/full-fields.csv，来源转换说明在 docs/data-mapping.md。

有效记录与隔离记录对账，事实编号唯一、各汇总层观看次数及时长一致。质量结果共{len(quality)}项，阻断失败0项，非阻断差异{record["nonblocking_differences"]}项。以下保留未关联与来源覆盖差异的实际数量。

|数据表|检查|实际数量|
|---|---|---:|
"""
for _, item in quality[(~quality.blocking) & (~quality.passed)].iterrows():
    text += f"|{item.table_name}|{item.rule}|{item.actual}|\n"
text += """
## 环境、重跑与窗口

HDFS读写、Hive目录、分区覆盖和服务重启恢复通过检查，证据为 manifests/smoke-before-restart.json 与 smoke-after-restart.json。表版本切换和回退检查见 logs/table-publication-tests.log。

固定用户开发集按指定日期覆盖重跑，明细与汇总业务数量和内容指纹一致。首次复核发现近似分位数有差异，改为精确percentile后，连续两次计算的全部业务指纹一致。四份指纹保存在 manifests/fingerprint-dev-*.json。全量来源与跨层对账由全量发布任务执行，日期重跑与重复计算验收在开发集完成。

跨域匹配覆盖同一时刻排除、24小时与7天右端包含、超出窗口、不同用户、不同作者、首次后续观看、观察不足和零分母9类边界，见 manifests/window-tests.json。

## 页面与导出

全量五个页面与ADS对照，完整区间、单日、自然周分别核对人数、次数、时长和跨域统计。浏览器实际下载整体概况、观看时段、创作者表现、后续直播观看和数据质量检查五份CSV，逐行与当前ADS快照一致。证据为 manifests/dashboard-tests.json、dashboard-filter-tests.json、download-tests.json，页面截图在 artifacts/screenshots，操作视频在 deliverables。

## 课程要求对应

|课程要求|实施内容|交付位置|
|---|---|---|
|行业真实数据与主流技术|KuaiLive-M3、HDFS、Spark、Hive Metastore与MySQL|config/source-manifest.json、docker-compose.yml、uv.lock|
|Kimball建模与设计过程|需求、概念关系、事实与维度、物理部署|课程报告第2至5章、artifacts/design|
|ODS-DWD-DWS-ADS分层|15个来源表、8张明细表、6张每日汇总表、10张ADS表；DIM提供7张维度及关联表|sql、artifacts/catalog、src/warehouse|
|多维分析和可视化|五个页面、周期与内容筛选、交互图表及CSV|app、data/publish/full|
|开发过程与实际演示|按完整改动记录，配查询、运行与页面截图|飞书“开发过程”、docs/development、artifacts/screenshots|
|报告、代码、PPT和录屏|同一发布版本生成报告与统计图，提供可编辑源文件|deliverables、artifacts/design、artifacts/figures/full|

## 使用与提交

解压交付包，在项目目录执行 uv sync --frozen 和 bin/serve.sh，即可读取附带的全量ADS快照展示。完整重建按 README 与 docs/runbook.md 执行，磁盘空间要求见 docs/storage.md。交付校验清单记录文件路径、字节数与SHA256。

报告和PPT中的姓名、学号及分工由小组填写，提交压缩包按成员姓名以连字符连接命名。小组最多四人。
"""
# 实际Compose文件名来自仓库。
compose = next(
    p.name
    for p in [R / "compose.yaml", R / "docker-compose.yml", R / "compose.yml"]
    if p.exists()
)
text = text.replace("docker-compose.yml", compose)
(R / "docs/acceptance.md").write_text(text)
print(json.dumps(record, ensure_ascii=False))
