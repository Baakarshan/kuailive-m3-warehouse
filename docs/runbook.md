# 运行与复核

项目根目录执行 `uv sync --frozen` 安装 Python 3.11 依赖。交付包包含当前全量 ADS 快照，执行 `bin/serve.sh` 后在 `http://127.0.0.1:8501` 查看五个主题。页面读取快照，演示时可以独立运行。课程报告和 PPT 的成员与分工由小组填写。

本机数仓由 OrbStack 运行。执行 `docker compose up -d` 启动服务，`docker compose stop` 停止服务；MySQL 和 HDFS 的持久化文件保存在 `data/runtime`。Spark 运行期间使用 `http://127.0.0.1:4040` 查看作业，HDFS 管理页面为 `http://127.0.0.1:9870`。PyCharm 的解释器为项目 `.venv/bin/python`，MySQL 连接使用 `127.0.0.1:13306`、用户 hive、数据库 metastore，密码由本机 `.env` 提供。

完整重建从 README 的环境步骤开始，准备已锁定版本的运行包和镜像。执行 `.venv/bin/python bin/download_segmented.py` 下载固定源版本，接着运行 `.venv/bin/python bin/prepare_ods.py` 与 `bin/upload_ods.sh`。`.venv/bin/python bin/run_pipeline.py --profile full --stage all` 依次构建维度、明细、汇总与展示结果，并在质量检查通过后发布。运行日志和资源采样记录在 `logs` 与 `manifests`。网络需要代理时，通过 `HTTPS_PROXY`、`HTTP_PROXY` 指定本机可用端口。

单独重算使用 `--stage dws` 或 `--stage ads`。指定日期重跑使用 `--stage refresh --start-date 2026-03-10 --end-date 2026-03-10`，该操作覆盖目标日期的明细并重算汇总。加工失败时，页面继续读取上次发布快照；检查对应日志后重新执行失败层次，成功后运行 `--stage publish` 完成验证与发布。每次结果写入新目录，表登记切换失败会恢复原登记。

开发集保留固定哈希抽出的完整用户行为。`tests/check_reproducibility.py` 对业务字段计算数量和哈希，忽略运行编号与接入时间，支持重跑前后比较。`tests/check_window_boundaries.py` 覆盖24小时、7天和观察不足。`tests/check_dashboard.py`、`tests/check_dashboard_filters.py` 使用 ADS 核对五个页面和三类周期。浏览器实际导出的五份 CSV 放入 `.build/downloads` 后，可运行 `tests/check_downloads.py` 再次对账。

完整字段与类型见 `artifacts/catalog/full-fields.csv`，实际建表 SQL 在 `sql`。来源字段转换及约束见 `config/table-contracts.json` 和 `src/warehouse/pipeline.py`。设计图、统计图与截图分别在 `artifacts/design`、`artifacts/figures/full`、`artifacts/screenshots`，其中 SVG 和绘图脚本用于后续编辑。飞书开发过程的本地副本保存在 `docs/development`。

表定义导出执行 `bin/spark.sh bin/export_table_sql.py --profile full`，字段字典导出执行 `.venv/bin/python bin/export_catalog.py --profile full`。前者从实际 Spark 目录导出全部 46 张表的 DDL，后者从 Metastore 导出字段、类型、分区与中文说明。来源到明细的主要转换见 `docs/data-mapping.md`。

提交课程网站前，填写报告封面的姓名、学号与分工，以及 PPT 的成员信息；交付压缩包按老师要求改为各成员姓名，用连字符连接。小组最多四人。

课堂演示可执行 bin/spark.sh bin/query_warehouse.py --profile full，直接查询每日趋势、两域重合和观察窗口结果。SQL保存在 examples/operations.sql，可在 PyCharm 中阅读和修改。查询输出与页面读取同一组ADS表。
