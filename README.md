# 短视频与直播用户行为数仓系统

使用 KuaiLive-M3 建设 ODS、DWD、DWS、ADS 和共享维度，完成内容运营分析与交互展示。设计基线为飞书《数据仓库》第 112 版，快照和附件保存在 `docs/baseline-v1`。项目为后续跨域推荐保留原始标识、时间和来源关系。

## 队友制作 PPT

[打开 PPT 制作材料](artifacts/ppt-materials/README.md)：包含全量汇总 CSV、按页画图数据、完整设计图、运营图表和35页发言稿。下载后可直接使用。原始数据与数仓持久化目录通过 `.gitignore` 留在本机。

## 本机环境

OrbStack 承载 Linux ARM64 容器，运行 HDFS 3.4.2、Spark 3.5.8、Hive Metastore 3.1.3 和 MySQL 8.4.13。Python 使用项目的 3.11 环境，依赖锁定在 `uv.lock`。镜像摘要、运行包官方校验值和服务信息保存在 `manifests`。

首次运行执行 `uv sync --frozen`，运行包通过 `.venv/bin/python bin/download_runtime.py` 下载，再运行 `.venv/bin/python bin/validate_runtime_downloads.py` 核对官方校验值，使用 `.venv/bin/python bin/download_runtime_wheels.py` 准备并核验 Linux ARM64 Python 依赖。复制 `.env.example` 为 `.env`，填写两个独立的本机 MySQL 密码，然后执行 `docker compose build spark` 和 `docker compose up -d`。

本机服务地址为 HDFS 管理页面 `http://127.0.0.1:9870`、MySQL `127.0.0.1:13306`、分析页面 `http://127.0.0.1:8501`。MySQL 的 `metastore` 库用于查看 Hive 元数据，业务数据由 Spark SQL 查询。PyCharm 使用 `.venv/bin/python` 解释器。执行 `.venv/bin/python bin/configure_ide.py` 从已校验的 Spark 发行包提取 Python 库，补齐编辑器中的 PySpark 类型解析；加工仍通过容器入口执行。

## 接入和加工

来源固定在 `config/source-manifest.json` 的仓库版本，下载 15 个非嵌入文件。执行 `.venv/bin/python bin/download_segmented.py` 下载，逐文件校验后保留在 `data/raw`。`.venv/bin/python bin/prepare_ods.py` 将来源转换为带记录位置和版本的 ODS Parquet，`bin/upload_ods.sh` 发布到 HDFS。

执行 `.venv/bin/python bin/run_pipeline.py --profile dev --stage all` 完成固定 10% 用户的加工。抽样使用用户编号的稳定哈希，入选用户保留完整行为。完整公开样本使用 `--profile full`。数据库分别以 `klm3_dev_` 和 `klm3_full_` 开头，表定义随运行导出到 `sql`。

`--stage` 可选 `profile`、`model`、`dwd`、`dws`、`ads`、`validate`、`publish` 和 `refresh`。DWD 重做指定日期时同时传入 `--start-date YYYY-MM-DD --end-date YYYY-MM-DD`，保留范围外已有分区，随后重算汇总和展示结果。使用 `--stage refresh` 可在同一任务内重做明细、汇总、验证和发布。运行日志在 `logs/pipeline-*.log`，输入输出数量、耗时和质量检查在 `manifests/run-*.json`，容器资源采样在 `manifests/execution-*.json`。

## 时间和质量检查

来源的无时区时间按 UTC 解释，业务日期和小时使用 Asia/Shanghai。直播开始时间与 `p_date` 在完整来源上逐条核对。跨域起点为每日用户观看同一创作者的首次有效短视频结束时间，统计严格晚于起点且在 24 小时或 7 天内的首次直播观看。可观察区间截止至北京时间 2026 年 4 月 1 日零时，观察不足单独计数。

ODS 保留记录位置和源版本。DWD 隔离缺少关键标识、非法时间和负数指标，保留有效重复观看，并标记内容相同的重复候选。维度缺失、场次关联冲突和跨层数量及时长对账写入质量结果。发布前执行验证，成功后切换 `data/publish/<profile>/current.json`，页面读取同一个发布目录。

## 展示和复核

执行 `bin/serve.sh` 打开整体概况、用户行为、内容与创作者、跨域行为和数据质量五个主题。人数按单日、自然周或完整区间重新去重。页面的创作者排行保留每个周期、每个域观看次数前 5,000 名，完整统计保存在数仓。

环境联通使用 `bin/spark.sh src/warehouse/smoke.py`，窗口边界使用 `bin/spark.sh tests/check_window_boundaries.py`，来源接入检查使用 `.venv/bin/pytest -q tests/test_ingestion.py`。`docker compose stop` 停止本项目服务，`docker compose up -d` 恢复服务和持久化数据。

## 开发记录

每次形成完整产物后提交 Git，飞书“开发过程”同步关键做法、验证结果和实际截图。截图在 `artifacts/screenshots`，统计图及矢量文件在 `artifacts/figures`。影响设计的修改集中记入 `docs/implementation-notes.md`。
