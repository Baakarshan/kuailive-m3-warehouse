# PPT 制作材料

先打开 `presentation/答辩发言稿.md` 对照35页结构，再从 `figures` 取图、从 `data/chart-ready` 取画图数据。CSV 使用 Excel 可识别的 UTF-8 编码，完整汇总表位于 `data/ads`。本材料包可以独立下载使用。

当前在线文件：[开发文档](https://bqjzl1v768o.feishu.cn/wiki/KBgwwGz5pitmq7kCnzkca3Xbn5f)、[开发过程](https://bqjzl1v768o.feishu.cn/wiki/QS7kwyMQ7iGXnxkRqrwc9IEsnjb)、[35页汇报PPT](https://bqjzl1v768o.feishu.cn/wiki/Yry2wlKK9i7JVRk83PZcILuzn2f)。飞书访问权限沿用文档原有设置。`presentation` 中的 XML 与预览保存本轮制作的35页快照；在线文件后续修改时以在线版为准。

## 选文件

| PPT 页面 | 内容 | 数据或图片 |
|---|---|---|
| 4—5 | 总体架构、事实与维度 | `figures/design/architecture`、`entities` |
| 8—11 | 完整业务表关系 | `figures/design/complete-business-model` |
| 12—14 | 软件部署、硬件、Spark机制 | `figures/design/software-topology`、`hardware-deployment`、`spark-runtime` |
| 15 | 原始来源数量 | `figures/analysis/source-record-counts`；原始来源清单见项目 `manifests/ingest-summary.json` |
| 16 | ETL | `figures/design/processing` |
| 18—22 | 分层加工依赖 | `figures/design/warehouse-table-lineage` |
| 24 | 整体指标 | `data/chart-ready/整体指标.csv` |
| 25—26 | 日活、每日观看次数 | `data/chart-ready/每日活跃与观看.csv` |
| 27—28 | 短视频与直播热力图 | `data/chart-ready/短视频时段热力图.csv`、`直播时段热力图.csv` |
| 29 | 观看时长分布 | `data/chart-ready/观看时长分布.csv` |
| 30 | 一级类别排行与观看深度 | `data/chart-ready/一级类别表现.csv` |
| 31 | 创作者覆盖与互动 | `data/chart-ready/创作者散点图.csv`；`figures/analysis/creator-coverage-interaction` |
| 32 | 直播入口 | `data/chart-ready/直播入口对比.csv`；`figures/analysis/live-entry-comparison` |
| 33 | 24小时与7天后续观看 | `data/chart-ready/后续直播观看_共同分母.csv`；`figures/analysis/followup-common-window` |
| 34 | 数据质量 | `data/ads/ads_quality_summary.csv` |

图片优先用 SVG，适合放大和编辑；软件兼容性不足时使用 PNG。两张完整长图同时保留全图与PPT中的局部放大展示，按字段原样讲解。短视频用蓝色 `#3274A1`、直播用橙色 `#D9824B`、共享部分用紫色 `#8172B3`。

## 数据说明

统计覆盖北京时间2026年3月4日至31日，来源固定为 KuaiLive-M3 版本 `417923d442a793b3e92cc7e079dd4b73fe706c30`，数仓发布版本为 `20261112T065055Z-dc613c`。数据集用户经过活跃筛选，短视频行为经过下采样，结果描述公开样本。

`data/ads` 保留全部11份发布表，包含10张ADS表和类别维度，共享列名与行数见 `data/ads-manifest.json`。这些是完整发布结果；创作者排行原表按各周期、各域保留观看次数前5000名。`data/完整字段字典.csv` 描述数仓字段。

`data/revised` 是内容运营修订时补算的数据，包括直播入口、创作者正向互动和共同观察窗口。`data/chart-ready` 已筛选当前PPT所用范围并转换部分显示单位，可直接用于画图。

人数按周期去重，不能将每日人数相加得到月人数。`watch_ms` 为毫秒，除以1000得到秒，除以3600000得到小时。`domain=photo` 为短视频，`domain=live` 为直播；`period_id=all:2026-03-04:2026-03-31` 为整个观察期。

列名含“百分数”的数据直接显示为数值百分比，例如1.74表示1.74%；`ratio`、`positive_ratio`、`complete_ratio` 等原始比例为0—1，使用Excel百分比格式。每个视频可关联多个类别，类别次数不能直接相加作为全站观看次数。

直播正向互动指观看期间发生点赞、评论、分享、赠礼或关注，分母为这五个字段完整的观看。创作者散点图使用观察期观看次数前5000名直播创作者，并筛选至少100次互动字段完整观看；横轴使用对数刻度。后续直播对比共用约6029.9万个每日用户—创作者起点，24小时为1.74%，7天为3.99%；起点采用两窗口都可完整观察的日期。

## 复核与重新导出

直接做PPT只需这些CSV和图片。重新导出ADS时，在项目已存在完整发布数据的机器执行 `.venv/bin/python bin/export_ppt_data.py`。`analysis/analyze.py` 保留三项补算的SQL与对账，运行需要原始来源文件；画图脚本为 `analysis/draw.py`。

仓库中的 `deliverables/答辩汇报.pptx` 与 `artifacts/presentation/feishu` 保留此前25页版本。当前35页使用本目录的快照、预览和发言稿。
