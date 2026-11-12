# 验收与交付

本次验收使用完整公开样本，发布版本为 20261112T065055Z-dc613c，对应 manifests/run-20261112T065055Z-dc613c.json。飞书设计基线为第112版，正文、附件和校验值保存在 docs/baseline-v1，逐文件校验一致。

## 数据与分层

固定来源版本接入15个非嵌入文件，共388,597,366条记录。原始文件与下载校验记录保留；ODS、DIM、DWD、DWS、ADS共46张表，461个字段均有中文说明。实际建表语句在 sql，字段字典在 artifacts/catalog/full-fields.csv，来源转换说明在 docs/data-mapping.md。

有效记录与隔离记录对账，事实编号唯一、各汇总层观看次数及时长一致。质量结果共107项，阻断失败0项，非阻断差异2项。以下保留未关联与来源覆盖差异的实际数量。

|数据表|检查|实际数量|
|---|---|---:|
|dwd_photo_play|unmatched_photo_id|17945|
|dwd_photo_play|unmatched_author_id|937263|

## 环境、重跑与窗口

HDFS读写、Hive目录、分区覆盖和服务重启恢复通过检查，证据为 manifests/smoke-before-restart.json 与 smoke-after-restart.json。表版本切换和回退检查见 logs/table-publication-tests.log。

固定用户开发集按指定日期覆盖重跑，明细与汇总业务数量和内容指纹一致。首次复核发现近似分位数有差异，改为精确percentile后，连续两次计算的全部业务指纹一致。四份指纹保存在 manifests/fingerprint-dev-*.json。全量来源与跨层对账由全量发布任务执行，日期重跑与重复计算验收在开发集完成。

跨域匹配覆盖同一时刻排除、24小时与7天右端包含、超出窗口、不同用户、不同作者、首次后续观看、观察不足和零分母9类边界，见 manifests/window-tests.json。

## 页面与导出

全量五个页面与ADS对照，完整区间、单日、自然周分别核对人数、次数、时长和跨域统计。浏览器实际下载整体概况、观看时段、创作者表现、后续直播观看和数据质量检查五份CSV，逐行与当前ADS快照一致。证据为 manifests/dashboard-tests.json、dashboard-filter-tests.json、download-tests.json，页面截图在 artifacts/screenshots，操作视频在 deliverables。

## 课程要求对应

|课程要求|实施内容|交付位置|
|---|---|---|
|行业真实数据与主流技术|KuaiLive-M3、HDFS、Spark、Hive Metastore与MySQL|config/source-manifest.json、compose.yaml、uv.lock|
|Kimball建模与设计过程|需求、概念关系、事实与维度、物理部署|课程报告第2至5章、artifacts/design|
|ODS-DWD-DWS-ADS分层|15个来源表、8张明细表、6张每日汇总表、10张ADS表；DIM提供7张维度及关联表|sql、artifacts/catalog、src/warehouse|
|多维分析和可视化|五个页面、周期与内容筛选、交互图表及CSV|app、data/publish/full|
|开发过程与实际演示|按完整改动记录，配查询、运行与页面截图|飞书“开发过程”、docs/development、artifacts/screenshots|
|报告、代码、PPT和录屏|同一发布版本生成报告与统计图，提供可编辑源文件|deliverables、artifacts/design、artifacts/figures/full|

## 使用与提交

解压交付包，在项目目录执行 uv sync --frozen 和 bin/serve.sh，即可读取附带的全量ADS快照展示。完整重建按 README 与 docs/runbook.md 执行，磁盘空间要求见 docs/storage.md。交付校验清单记录文件路径、字节数与SHA256。

报告和PPT中的姓名、学号及分工由小组填写，提交压缩包按成员姓名以连字符连接命名。小组最多四人。
