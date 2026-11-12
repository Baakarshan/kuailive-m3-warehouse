"""使用课程模板与固定发布结果生成报告。由文档工作区的 Python 执行。"""

import argparse
import json
import shutil
from copy import deepcopy
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

R = Path(__file__).resolve().parents[1]
TEMPLATE = R / "docs/templates/期末大作业文档模版.docx"
parser = argparse.ArgumentParser()
parser.add_argument("--profile", choices=["dev", "full"], default="full")
parser.add_argument("--output", default="deliverables/课程报告.docx")
args = parser.parse_args()
version = json.loads((R / "data/publish" / args.profile / "current.json").read_text())[
    "version"
]
base = R / "data/publish" / args.profile / version
out = R / args.output
out.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(TEMPLATE, out)
doc = Document(out)
for sect in doc.sections:
    grid = sect._sectPr.find(qn("w:docGrid"))
    if grid is not None:
        sect._sectPr.remove(grid)
# 模板仅在正文首面带页码，将同一页码域用于正文续页。
body_footer = doc.sections[1].footer
body_footer.is_linked_to_previous = False
for child in list(body_footer._element):
    body_footer._element.remove(child)
for child in doc.sections[1].first_page_footer._element:
    body_footer._element.append(deepcopy(child))
headings = {p.text: p for p in doc.paragraphs if p.text}
for name in ["Normal", "Title", "Heading 1", "Heading 2", "Heading 3", "Caption"]:
    if name not in doc.styles:
        doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    st = doc.styles[name]
    st.font.name = "Source Han Sans SC"
    st.font.color.rgb = RGBColor(0, 0, 0)
    st.element.get_or_add_rPr().get_or_add_rFonts().set(
        qn("w:eastAsia"), "Source Han Sans SC"
    )
normal = doc.styles["Normal"]
normal.font.size = Pt(11)
normal.paragraph_format.line_spacing = Pt(18)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.space_before = Pt(0)
for name, size in [
    ("Title", 22),
    ("Heading 1", 20),
    ("Heading 2", 14),
    ("Heading 3", 12),
    ("Caption", 9),
]:
    doc.styles[name].font.size = Pt(size)
    doc.styles[name].paragraph_format.keep_with_next = True
    doc.styles[name].paragraph_format.space_before = Pt(12)
    doc.styles[name].paragraph_format.space_after = Pt(8)
    doc.styles[name].paragraph_format.line_spacing = 1.15
    if name.startswith("Heading"):
        doc.styles[name].font.bold = True
cover = doc.paragraphs[0]
cover.text = "短视频与直播用户行为数仓系统\n的设计与实现"
cover.style = "Title"
cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
for row in doc.tables[0].rows[1:]:
    row.cells[0].text = "姓名与学号待填写"
    row.cells[1].text = "分工待填写"


def load(n):
    data = json.loads((R / ".build/presentation/data.json").read_text())
    assert data["version"] == version
    if n in data["tables"]:
        return pd.DataFrame(data["tables"][n])
    return pd.read_parquet(base / (n + ".parquet"))


def put(after, element):
    after.addnext(element)
    return element


cursor = None


def section(name):
    global cursor
    cursor = headings[name]._p


def para(text):
    global cursor
    p = doc.add_paragraph(text)
    p.paragraph_format.keep_together = True
    cursor = put(cursor, p._p)
    return p


def sub(text):
    p = para(text)
    p.style = "Heading 3"
    return p


def table(headers, rows):
    global cursor
    t = doc.add_table(rows=1, cols=len(headers))
    t.autofit = False
    for c, h in zip(t.rows[0].cells, headers):
        c.text = str(h)
    for values in rows:
        for c, v in zip(t.add_row().cells, values):
            c.text = str(v)
    widths = [3.25, 2.45] if len(headers) == 2 else [2.45, 1.6, 1.65]
    for column, width in zip(t.columns, widths):
        column.width = Inches(width)
    for i, row in enumerate(t.rows):
        cant = OxmlElement("w:cantSplit")
        row._tr.get_or_add_trPr().append(cant)
        for c, width in zip(row.cells, widths):
            c.width = Inches(width)
            tcPr = c._tc.get_or_add_tcPr()
            b = OxmlElement("w:tcBorders")
            for side in ["top", "left", "bottom", "right"]:
                el = OxmlElement("w:" + side)
                el.set(qn("w:val"), "single")
                el.set(qn("w:sz"), "4")
                el.set(qn("w:color"), "D9D9D9")
                b.append(el)
            tcPr.append(b)
            if i == 0:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "EAF1F7")
                tcPr.append(shade)
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = (i == 0) or (
                    len(t.rows) <= 9 and i < len(t.rows) - 1
                )
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.space_before = Pt(4)
                p.paragraph_format.line_spacing = Pt(14)
                for r in p.runs:
                    r.font.size = Pt(9)
                    r.font.name = "Source Han Sans SC"
                    r.bold = i == 0
    header = OxmlElement("w:tblHeader")
    t.rows[0]._tr.get_or_add_trPr().append(header)
    cursor = put(cursor, t._tbl)
    para("")


def image(path, caption, width=5.7):
    global cursor
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.add_run().add_picture(str(R / path), width=Inches(width))
    cursor = put(cursor, p._p)
    c = para(caption)
    c.style = "Caption"
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.keep_with_next = False


source = json.loads((R / "manifests/ingest-summary.json").read_text())
insights = json.loads((R / ".build/presentation/data.json").read_text())["insights"]
pstat, lstat = insights["photo"], insights["live"]
quality = load("ads_quality_summary")
overview = load("ads_overview_day")
overlap = load("ads_cross_domain_period")
period = next(x for x in overlap.period_id if x.startswith("all:"))
users = overlap[(overlap.period_id == period) & (overlap.entity == "user_id")].iloc[0]
creators = overlap[
    (overlap.period_id == period) & (overlap.entity == "author_id")
].iloc[0]
follow = (
    load("ads_cross_domain_followup_day")
    .groupby("window_hours")[
        ["eligible_anchor_count", "matched_anchor_count", "censored_anchor_count"]
    ]
    .sum()
)

section("1.项目背景")
para(
    "短视频与直播共享用户和创作者，但播放、观看、曝光与互动记录的结构不同。内容运营需要在统一的时间和标识下比较两个场景，了解活跃变化、内容表现及观看顺序。"
)
para(
    "本项目使用 KuaiLive-M3 公开数据建设离线数仓，采用 Kimball 维度建模，将原始记录整理为行为明细、每日汇总和展示结果。保留用户、创作者、内容标识、来源记录和时间，为后续短视频到直播的跨域研究提供可复用数据。"
)
section("2.需求分析")
para(
    "系统面向课程实践中的内容运营分析。整体概况展示用户规模与观看趋势，用户行为展示时段和时长，内容与创作者页面支持类别排行，跨域页面比较重合群体与后续观看，质量页面追踪异常和关联差异。"
)
table(
    ["分析主题", "主要指标", "筛选维度"],
    [
        ["整体概况", "活跃用户、观看次数、观看时长", "日期、内容类型"],
        ["用户行为", "星期与小时分布、时长分布、分位数", "周期、内容类型"],
        ["内容与创作者", "观看次数、去重观众、互动观看比例", "创作者、类别层级"],
        ["跨域行为", "用户与创作者重合、24小时与7天后续观看", "起点日期、观察窗口"],
        ["数据质量", "来源对账、隔离记录、维度未关联", "数据表、检查规则"],
    ],
)
para(
    "交付包括可重跑的加工代码、完整表定义与数据字典、交互页面、质量结果、课程报告、答辩 PPT 和关键操作录屏。开发使用稳定哈希选出的固定用户子集，最终统计使用全部公开行为与元数据。"
)
section("3.概念设计")
para(
    "用户观看短视频或直播，创作者发布短视频并开播。视频类别通过关联表与短视频连接，支持一个视频对应多条分类路径。日期维度统一业务日期，用户和创作者作为两个场景共享的维度。"
)
image(Path("artifacts/design/entities.png"), "用户、内容与创作者的关系")
section("4.逻辑设计")
para(
    "短视频播放与直播观看分别建事实表，单行代表一次来源记录。曝光、点赞、评论和分享使用各自的事件粒度。问卷保留原答案与关联状态，短视频互动原始汇总保留来源粒度，其文件不含日期字段。"
)
table(
    ["事实表", "单行含义", "主要关联"],
    [
        ["dwd_photo_play", "一次短视频播放", "用户、视频、创作者、日期"],
        ["dwd_live_view", "一次直播观看", "用户、直播场次、创作者、日期"],
        ["dwd_live_exposure", "一次直播曝光", "用户、直播、日期"],
        ["dwd_live_like", "一条点赞事件", "用户、直播、日期"],
        ["dwd_live_comment", "一条评论", "用户、直播、创作者、日期"],
        ["dwd_live_share", "一条分享事件", "用户、直播、创作者、日期"],
        ["dwd_live_questionnaire", "一条原始问卷记录", "用户、直播、创作者"],
        ["dwd_photo_interaction_source", "一条来源互动汇总", "用户、视频、创作者"],
    ],
)
table(
    ["维度表", "标识", "主要内容"],
    [
        ["dim_user", "user_id", "公开用户集合"],
        ["dim_author", "author_id", "创作者档案与场景标记"],
        ["dim_photo", "photo_id", "视频属性与发布者"],
        ["dim_live_room", "room_key", "直播编号、创作者和时间区间"],
        ["dim_category", "category_key", "四级分类路径"],
        ["dim_date", "event_date", "日期、自然周、星期"],
        ["bridge_photo_category", "photo_id 与 category_key", "视频类别关联"],
    ],
)
para(
    "事实表保留 source_record_id、source_file、source_revision 和来源记录位置。来源记录编号由固定版本、文件名和记录位置生成，使一次重复观看仍然具有自己的编号。场次关联使用直播编号、创作者与观看开始时间，保存匹配状态。完整字段和类型见 artifacts/catalog/full-fields.csv 与 sql 目录。"
)
image(Path("artifacts/design/core-photo-model.png"), "短视频播放事实与维度关联")
image(Path("artifacts/design/core-live-model.png"), "直播观看事实与维度关联")
section("5.物理设计")
para(
    "HDFS 保存 ODS 和各层 Parquet 文件，Hive Metastore 保存数据库、字段、分区和文件位置，MySQL 承载 Metastore 元数据。Spark 通过 Metastore 找到表，再直接读写 HDFS。业务明细按北京时间的行为开始日期分区，汇总按统计日期分区。"
)
image(
    Path("artifacts/design/software-topology.png"),
    "软件组件与访问关系",
)
para(
    "Parquet 使用 Snappy 压缩，单文件最多 1,000,000 条记录，写入前按分区字段重分布。每次加工写入独立版本目录，写入数量检查通过后切换表登记。页面读取发布快照，阻断检查通过后原子更新 current.json。旧版本文件保留，便于追踪与恢复。"
)
section("6.系统实现")
section("6.1开发工具和部署平台")
para(
    "本机 Apple Silicon 计算环境通过 OrbStack 运行 Linux ARM64 容器。Spark 使用 local[6]，驱动内存 10 GB。HDFS NameNode、DataNode、Hive Metastore 和 MySQL 分别运行，数据卷保留服务重启后的文件和元数据。"
)
image(
    Path("artifacts/design/hardware-deployment.png"),
    "本机容器与持久化存储部署",
)
table(
    ["组件", "实际使用版本", "用途"],
    [
        ["Python", "3.11.16", "来源接入、编排、展示"],
        ["HDFS", "3.4.2", "分层文件存储"],
        ["Spark", "3.5.8", "SQL 加工与质量核对"],
        ["Hive Metastore", "3.1.3", "表与分区管理"],
        ["MySQL", "8.4.13", "Metastore 元数据"],
        ["Streamlit 与 Plotly", "uv.lock 锁定", "交互展示"],
        ["Matplotlib", "uv.lock 锁定", "报告与PPT图表"],
    ],
)
para(
    "PyCharm 打开独立 Git 项目，解释器使用项目 .venv。数据库连接查看 MySQL 中的 Hive 元数据，业务查询由 Spark SQL 完成。Compose、依赖锁文件、镜像摘要及运行包校验值共同记录环境。"
)
section("6.2 数据来源")
para(
    "数据来自 Hugging Face 的 imgkkk2004/KuaiLive-M3，固定版本 417923d442a793b3e92cc7e079dd4b73fe706c30。下载 15 个非嵌入文件，共 13,888,239,960 字节，逐文件验证 SHA256。业务分析区间为北京时间 2026 年 3 月 4 日至 31 日。"
)
table(["来源文件", "记录数"], [[x["file"], f"{x['rows']:,}"] for x in source])
para(
    "来源共 388,597,366 条记录，流式转换未发现解析失败。CSV 保留原字段，Parquet 保留原类型及行组位置。直播观看的 35,806,596 条记录按 UTC 解释并转为北京时间后，与来源 p_date 全部一致。"
)
image(Path("artifacts/figures/source-record-counts.png"), "公开行为来源的实际记录数")
section("6.3 ETL")
para(
    "接入程序下载并校验来源，逐批转换为 ODS Parquet，再上传 HDFS 临时目录。清单一致后发布 ODS，避免未传完的文件进入加工。DWD 统一标识类型、时区和计量单位，计算观看时长与业务日期，关联直播场次。"
)
para(
    "缺少关键标识、非法或倒置时间、负数指标以及超出观察区间的记录写入异常目录。异常记录保留原字段和原因。有效重复观看保留，内容相同的记录标记为重复候选。短视频元数据和创作者档案的覆盖差异保留在关联检查中。"
)
image(Path("artifacts/design/processing.png"), "来源接入、清洗与结果发布过程")
para(
    "Shell 入口启动 Spark，Python 编排各层任务，Spark DataFrame 与 SQL 完成关联、聚合和窗口计算。每次运行保存编号、输入输出数量、质量结果、耗时和容器资源采样。指定日期重跑只替换对应明细分区，再重算汇总和展示结果。"
)
cleaning_rows = []
for name in [
    "dwd_photo_play",
    "dwd_live_view",
    "dwd_live_exposure",
    "dwd_live_like",
    "dwd_live_comment",
    "dwd_live_share",
    "dwd_live_questionnaire",
    "dwd_photo_interaction_source",
]:
    checks = quality[quality.table_name == name]
    valid = checks[checks.rule == "written_rows"]
    isolated = checks[checks.rule == "quarantined_rows"]
    if not valid.empty and not isolated.empty:
        cleaning_rows.append(
            [
                name,
                f"{int(valid.iloc[0].actual):,}",
                f"{int(isolated.iloc[0].actual):,}",
            ]
        )
table(["明细表", "有效记录", "隔离记录"], cleaning_rows)
section("6.4 数据分层")
table(
    ["层次", "内容", "作用"],
    [
        ["ODS", "15 个来源表", "保留原字段、来源版本与位置"],
        ["DWD", "8 张行为事实表", "统一类型、时间并隔离异常"],
        ["DIM", "6 张维度表与类别关联表", "提供共享标识与属性"],
        ["DWS", "6 张每日汇总表", "按域、用户、创作者、内容汇总"],
        ["ADS", "页面与质量统计", "输出趋势、排行、跨域和对账结果"],
    ],
)
para(
    "DWS 按日期聚合观看次数、去重观众数、观看时长、完整播放和互动观看记录。ADS 针对单日、自然周和完整区间重新计算去重人数，避免累加每日人数。类别排行先按观看编号和当前层级的类别路径去重，防止同一视频多条标签路径重复计数。"
)
section("6.5 KPI")
table(
    ["指标", "计算方法"],
    [
        ["活跃用户", "所选周期内有有效观看的不同用户数"],
        ["观看次数", "有效短视频播放记录数加直播观看记录数"],
        ["观看时长", "短视频离开与进入时间差，加直播来源 play_duration"],
        ["完整播放比例", "完整播放标记为1的次数除以有效0或1标记次数"],
        ["互动观看比例", "直播任一互动次数大于0的观看数除以互动字段有效的观看数"],
        ["重合比例", "两域交集人数除以两域并集人数"],
        ["后续直播观看比例", "完整观察窗口内匹配的起点数除以完整观察起点数"],
    ],
)
para(
    "跨域起点为每日同一用户观看同一创作者的首次有效短视频结束时间。匹配严格晚于起点、且不超过24小时或7天的首次有效直播观看。观察截止至北京时间4月1日零时，窗口不足的起点单独计数。全部统计描述公开样本。"
)
section("7.多维分析与可视化")
para(
    f"报告与页面共用发布版本 {version}。完整区间内活跃用户 {int(users.union_count):,} 人，观看 {int(overview.view_count.sum()):,} 次，累计观看时长 {overview.watch_ms.sum() / 3600000:,.1f} 小时。两域共同用户 {int(users.intersection_count):,} 人，共同创作者 {int(creators.intersection_count):,} 人。"
)
if args.profile == "full":
    image(
        Path("artifacts/screenshots/14-full-overview.png"), "完整公开样本的交互展示页面"
    )
image(
    Path(f"artifacts/figures/{args.profile}/daily-activity.png"),
    "每日活跃用户与观看时长",
)
para(
    f"短视频占有效观看次数的 {pstat['views'] / (pstat['views'] + lstat['views']):.1%}，直播占累计观看时长的 {lstat['watch_ms'] / (pstat['watch_ms'] + lstat['watch_ms']):.1%}。短视频的单日活跃峰值出现在 {pstat['peak_date']}，为 {pstat['peak_users']:,} 人；直播峰值出现在 {lstat['peak_date']}，为 {lstat['peak_users']:,} 人。两域的观看规模与时间投入可分别用于安排运营资源。"
)
image(
    Path(f"artifacts/figures/{args.profile}/hourly-activity.png"),
    "星期与小时的平均观看次数",
)
para(
    f"按北京时间统计，短视频观看次数最多的小时为 {pstat['peak_hour']} 时，日均 {pstat['peak_hour_daily_mean']:,.0f} 次；直播为 {lstat['peak_hour']} 时，日均 {lstat['peak_hour_daily_mean']:,.0f} 次。热力图同时保留星期差异，支持比较工作日与周末的观看节奏。"
)
image(
    Path(f"artifacts/figures/{args.profile}/creator-ranking.png"),
    "完整区间内的创作者排行",
)
para(
    f"短视频创作者 {pstat['top_author']} 的有效观看次数为 {pstat['top_author_views']:,}，占该域 {pstat['top_author_views'] / pstat['views']:.2%}；直播创作者 {lstat['top_author']} 的观看次数为 {lstat['top_author_views']:,}，占该域 {lstat['top_author_views'] / lstat['views']:.2%}。排行反映公开样本中的内容集中程度，页面可进一步比较去重观众与互动表现。"
)
for hours, label in [(24, "24小时"), (168, "7天")]:
    x = follow.loc[hours]
    para(
        f"{label}窗口共有 {int(x.eligible_anchor_count):,} 个完整观察起点，匹配 {int(x.matched_anchor_count):,} 个，后续直播观看比例为 {x.matched_anchor_count / x.eligible_anchor_count:.2%}，观察不足 {int(x.censored_anchor_count):,} 个。"
    )
image(
    Path(f"artifacts/figures/{args.profile}/cross-domain-followup.png"),
    "同一创作者的后续直播观看及观察不足情况",
)
para(
    f"质量结果共 {len(quality):,} 项，阻断检查失败 {int((quality.blocking & ~quality.passed).sum())} 项。维度关联差异、隔离记录和重复候选分别保存。页面支持周期筛选、图表交互与 CSV 导出，图表的 PNG、SVG 和 PDF 从同一快照生成。"
)
para(
    "环境读写、分区覆盖与重启恢复通过实际服务检查。跨域窗口覆盖同一时刻、右端包含、超出窗口和观察不足等9项边界。固定用户开发集的指定日期重跑与连续精确分位数计算通过业务指纹核对。全量来源加载、事实编号唯一和跨层数量及时长检查由发布任务逐项执行，页面与下载结果另与 ADS 对照。"
)
section("8.结语")
para(
    "本项目完成 KuaiLive-M3 的真实数据接入、维度建模、分层加工和内容运营展示。来源版本、异常原因、关联差异与发布结果形成可追踪链路，跨层对账和窗口边界检查支持结果复核。后续项目可从保留的用户、创作者、内容和时间关联开展跨域研究。"
)
sub("参考资料").paragraph_format.page_break_before = True
for text in [
    "KuaiLive-M3 数据集：https://huggingface.co/datasets/imgkkk2004/KuaiLive-M3",
    "Hadoop 3.4.2 文档：https://hadoop.apache.org/docs/r3.4.2/",
    "Spark 3.5.8 文档：https://spark.apache.org/docs/3.5.8/",
    "Hive 官方文档：https://hive.apache.org/docs/latest/",
    "Kimball 维度建模：https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/",
    "离线数仓参考：https://www.cnblogs.com/ttzzyy/p/13255841.html",
    "课程任务书、课程文档模板与全球电动汽车数据分析汇报PPT。",
]:
    reference = para(text)
    reference.paragraph_format.line_spacing = Pt(14)
    reference.paragraph_format.space_after = Pt(3)
    for run in reference.runs:
        run.font.size = Pt(9)
# 去除模板标题内遗留字体覆盖，保留包内既有页脚和其他部件。
all_paragraphs = list(doc.paragraphs) + [
    p for t in doc.tables for row in t.rows for c in row.cells for p in c.paragraphs
]
for p in all_paragraphs:
    snap = OxmlElement("w:snapToGrid")
    snap.set(qn("w:val"), "0")
    p._p.get_or_add_pPr().append(snap)
    for r in p.runs:
        r.font.name = "Source Han Sans SC"
        r.font.color.rgb = RGBColor(0, 0, 0)
        r._element.get_or_add_rPr().get_or_add_rFonts().set(
            qn("w:eastAsia"), "Source Han Sans SC"
        )
doc.core_properties.title = "短视频与直播用户行为数仓系统的设计与实现"
doc.core_properties.subject = "KuaiLive-M3 课程报告"
doc.save(out)
print(out)
