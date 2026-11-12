"""准备飞书幻灯片的逐页内容和原生图表 XML。"""

import json
from html import escape as e
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1]
out = R / ".lark-slides/plan/VEaxsD0julT1v8dlXgXcZYJFneh"
out.mkdir(parents=True, exist_ok=True)
v = json.loads((R / "data/publish/full/current.json").read_text())["version"]
base = R / "data/publish/full" / v
C = ["#3274A1", "#D9824B", "#8172B3"]
pages = []


def load(n):
    return pd.read_parquet(base / (n + ".parquet"))


def add(ch, title, explanation="", image=None, table=None, chart=None, big=None):
    pages.append(
        {
            "chapter": ch,
            "title": title,
            "explanation": explanation,
            "image": image,
            "table": table,
            "chart": chart,
            "big": big,
        }
    )


def img(ch, title, file, text=""):
    add(ch, title, text, image=file)


def tbl(ch, title, rows, text=""):
    add(ch, title, text, table=rows)


def chart(ch, title, cats, series, typ="line", text="", preview=None, unit=""):
    if typ == "bar":
        cats = list(reversed(cats))
        for ss in series:
            ss["values"] = list(reversed(ss["values"]))
    add(
        ch,
        title,
        text,
        image=preview,
        chart={"type": typ, "categories": cats, "series": series, "unit": unit},
    )


add(
    "",
    "短视频与直播用户行为数仓系统",
    "设计与实现  KuaiLive-M3",
    big=[["2.19万", "活跃用户"], ["1.47亿", "有效观看"]],
)
add(
    "1.项目背景",
    "将两类观看行为整理为统一的数据基础",
    "保留用户、创作者、内容和时间关联，支持内容运营分析与后续跨域研究。",
    big=[["28天", "观察区间"], ["15份", "来源文件"], ["3.89亿", "来源记录"]],
)
tbl(
    "2.需求分析",
    "从运营问题确定分析内容",
    [
        ["分析主题", "需要回答的问题"],
        ["整体概况", "用户有多少，观看量如何变化？"],
        ["用户行为", "用户在何时看，每次看多久？"],
        ["内容与创作者", "哪些类别、创作者获得更多观看？"],
        ["跨域行为", "看过短视频后，是否观看同一创作者直播？"],
        ["数据质量", "数据是否完整，异常能否追踪？"],
    ],
)
img(
    "3.概念设计",
    "两个场景共享用户、创作者和日期",
    "artifacts/design/briefing/model-relations.png",
    "短视频关联视频元数据；直播观看按开始时间关联直播场次。",
)
tbl(
    "4.逻辑设计",
    "事实表按真实业务粒度拆分",
    [
        ["事实表", "一行代表什么"],
        ["短视频播放", "一次播放记录"],
        ["直播观看", "一次观看记录"],
        ["直播曝光", "一次曝光记录"],
        ["点赞 / 评论 / 分享", "一条对应互动事件"],
        ["直播问卷", "一条原始问卷回答"],
        ["短视频互动原始汇总", "一条来源汇总记录"],
    ],
    "共8张行为事实表；有效重复观看保留独立记录。",
)
tbl(
    "4.逻辑设计",
    "共享维度连接两域行为",
    [
        ["维度或关联表", "标识", "主要属性"],
        ["用户", "user_id", "公开用户集合"],
        ["创作者", "author_id", "档案、场景标记"],
        ["短视频", "photo_id", "时长、显示类型、发布者"],
        ["直播场次", "room_key", "直播、主播、起止时间"],
        ["日期", "event_date", "年月日、星期、自然周"],
        ["类别", "category_key", "四级分类路径"],
        ["视频类别关联", "photo_id + category_key", "视频与分类路径"],
    ],
    "完整字段与类型见报告字段表；中文说明覆盖全部461个字段。",
)
img(
    "5.物理设计",
    "计算、元数据与文件存储分别承担职责",
    "artifacts/design/briefing/software.png",
    "Spark 执行加工，Hive 管理表信息，HDFS 保存各层 Parquet。",
)
img(
    "6.系统实现",
    "6.1开发工具和部署平台",
    "artifacts/design/briefing/hardware.png",
    "本机容器内存预算24 GiB，Spark使用6个执行线程。",
)
img(
    "6.系统实现",
    "开发、计算与展示形成完整链路",
    "artifacts/design/briefing/development-tools.png",
    "SQL与PySpark完成加工，Streamlit支持交互分析，独立图表用于报告。",
)
src = json.loads((R / "manifests/ingest-summary.json").read_text())
mapping = {
    "photo_play": "短视频播放",
    "live_interaction": "直播观看",
    "live_show": "直播曝光",
    "live_like": "直播点赞",
    "live_comment": "直播评论",
    "live_share": "直播分享",
    "photo_interaction": "短视频汇总",
}
ss = sorted(
    [x for x in src if x["file"].split(".")[0] in mapping],
    key=lambda x: x["rows"],
    reverse=True,
)
chart(
    "6.系统实现",
    "6.2 数据来源",
    [mapping[x["file"].split(".")[0]] for x in ss],
    [
        {
            "name": "来源记录",
            "values": [round(x["rows"] / 10000, 2) for x in ss],
            "color": C[0],
        }
    ],
    "bar",
    "KuaiLive-M3：2026年3月4日至31日，15个文件约13.89 GB。",
    unit="万条",
)
img(
    "6.系统实现",
    "6.3 ETL",
    "artifacts/design/briefing/etl.png",
    "原始记录留存；异常记录保留原因；时间统一为北京时间。",
)
tbl(
    "6.系统实现",
    "6.4 数据分层",
    [
        ["层次", "内容", "作用"],
        ["ODS", "15个来源表", "保留原字段与来源位置"],
        ["DWD", "8张行为事实表", "清洗类型、时间和关联"],
        ["DIM", "6张维度表和1张关联表", "提供一致的维度属性"],
        ["DWS", "6张每日汇总表", "复用用户、内容、创作者汇总"],
        ["ADS", "10张展示结果表", "输出趋势、排行与质量结果"],
    ],
    "共46张表，按行为日期分区保存明细和每日汇总。",
)
tbl(
    "6.系统实现",
    "6.5 KPI",
    [
        ["指标", "计算方法"],
        ["活跃用户", "周期内有效观看用户去重"],
        ["观看次数 / 时长", "有效记录计数 / 时长求和"],
        ["完整播放比例", "完整播放数 ÷ 播放标记有效数"],
        ["互动观看比例", "有互动观看数 ÷ 互动字段有效观看数"],
        ["重合比例", "两域交集人数 ÷ 并集人数"],
        ["后续直播观看比例", "匹配起点数 ÷ 可完整观察起点数"],
    ],
    "单日、自然周和完整区间的人数分别去重。",
)
add(
    "7.多维分析与可视化",
    "公开样本累计产生1.47亿次有效观看",
    "2026年3月4日至31日；短视频占观看次数的75.6%。",
    big=[["2.19万", "活跃用户"], ["1.47亿", "有效观看"], ["352.2万", "观看小时"]],
)
d = load("ads_overview_day")
days = sorted(d.stat_date.unique())
cats = [pd.Timestamp(x).strftime("%d") for x in days]
for col, div, title, preview, unit, text in [
    (
        "viewer_count",
        10000,
        "两域日活跃用户保持在约2万人",
        "daily-users",
        "万人",
        "短视频单日活跃峰值2.06万人，直播为2.01万人。",
    ),
    (
        "view_count",
        10000,
        "短视频观看量高于直播",
        "daily-views",
        "万次",
        "累计短视频播放1.11亿次，直播观看3580.7万次。",
    ),
]:
    series = [
        {
            "name": name,
            "values": [
                round(
                    float(d[(d.domain == domain) & (d.stat_date == day)].iloc[0][col])
                    / div,
                    3,
                )
                for day in days
            ],
            "color": C[i],
        }
        for i, (domain, name) in enumerate([("photo", "短视频"), ("live", "直播")])
    ]
    chart(
        "7.多维分析与可视化",
        title,
        cats,
        series,
        text=text,
        preview=f"artifacts/figures/full/{preview}.png",
        unit=unit,
    )
img(
    "7.多维分析与可视化",
    "短视频观看在晚间更集中",
    "artifacts/figures/full/hourly-photo.png",
    "21时日均观看25.8万次，为全天最高；每格表示对应星期和小时的日均次数。",
)
img(
    "7.多维分析与可视化",
    "直播同样在21时达到观看高峰",
    "artifacts/figures/full/hourly-live.png",
    "21时日均观看11.8万次；可结合星期分布安排开播和活动时段。",
)
d = load("ads_watch_distribution")
period = next(x for x in d.period_id if x.startswith("all:"))
cats = sorted(d.bucket.unique())
series = []
for i, (dom, name) in enumerate([("photo", "短视频"), ("live", "直播")]):
    q = d[(d.period_id == period) & (d.domain == dom)].set_index("bucket").reindex(cats)
    series.append(
        {
            "name": name,
            "values": list((q.view_count / q.view_count.sum() * 100).round(2)),
            "color": C[i],
        }
    )
chart(
    "7.多维分析与可视化",
    "用相同时间区间比较单次观看",
    [x[3:] for x in cats],
    series,
    "column",
    "两类场景均以10秒以内的观看记录占比最高。",
    "artifacts/figures/full/watch-distribution.png",
    "%",
)
d = load("ads_category_rank")
q = d[(d.period_id == period) & (d.level == 1)].nlargest(8, "view_count")
chart(
    "7.多维分析与可视化",
    "短视频内容类别的观看分布",
    list(q.category_path),
    [
        {
            "name": "观看次数",
            "values": list((q.view_count / 10000).round(1)),
            "color": C[0],
        }
    ],
    "bar",
    "同一视频可关联不同类别，各类别分别统计。",
    "artifacts/figures/full/category-ranking.png",
    "万次",
)
d = load("ads_creator_rank")
for i, (dom, name) in enumerate([("photo", "短视频"), ("live", "直播")]):
    q = d[(d.period_id == period) & (d.domain == dom)].nlargest(8, "view_count")
    chart(
        "7.多维分析与可视化",
        name + "创作者观看排行",
        list(q.author_id.astype(str)),
        [
            {
                "name": "观看次数",
                "values": list((q.view_count / 10000).round(2)),
                "color": C[i],
            }
        ],
        "bar",
        "横向比较观看次数；纵轴为匿名创作者ID。",
        f"artifacts/figures/full/creators-{dom}.png",
        "万次",
    )
d = load("ads_cross_domain_followup_day")
q = d.groupby("window_hours")[["eligible_anchor_count", "matched_anchor_count"]].sum()
vals = list((q.matched_anchor_count / q.eligible_anchor_count * 100).round(2))
chart(
    "7.多维分析与可视化",
    "7天内后续直播观看比例为3.99%",
    ["24小时", "7天"],
    [{"name": "后续直播观看比例", "values": vals, "color": C[2]}],
    "column",
    "24小时内为1.76%，7天内为3.99%；分母为可完整观察相应窗口的每日起点。",
    "artifacts/figures/full/followup-comparison.png",
    "%",
)
tbl(
    "7.多维分析与可视化",
    "数据质量检查与展示结果一致",
    [
        ["检查项目", "结果"],
        ["来源加载与跨层对账", "通过"],
        ["质量检查", "107项，阻断失败0项"],
        ["异常追踪", "隔离12.65万条，保留原因"],
        ["元数据覆盖", "视频未关联1.79万条；创作者未关联93.73万条"],
        ["时间窗口边界", "9项检查通过"],
        ["五页展示与CSV", "与ADS结果一致"],
    ],
    "质量页面集中展示异常记录与来源覆盖差异。",
)
add(
    "8.结语",
    "完成从真实数据到分析展示的数仓实践",
    "用户、创作者、内容和时间关联可供后续跨域项目复用。",
    big=[["46张", "分层数据表"], ["5页", "交互展示"], ["107项", "质量检查"]],
)
# 先保存规划，再输出 XML。
plan = {
    "presentation_goal": "说明数仓设计、实施与公开样本分析结果",
    "audience": "课程答辩教师与同学",
    "theme_style": "白底、大图、思源黑体、蓝橙紫语义配色",
    "visual_system": {
        "background_strategy": "统一白底",
        "motif": "大标题与单一主视觉，说明置于图外",
        "color_roles": {"primary": C[0], "secondary": C[1], "accent": C[2]},
    },
    "typography_constraints": {
        "title_max_lines": 2,
        "body_max_lines_per_box": 2,
        "footer_max_lines": 0,
        "long_text_handling": "移到备注或完整报告",
    },
    "verification_plan": {
        "check_background_consistency": True,
        "check_text_fit": True,
        "check_visual_focus": True,
        "check_asset_rendering": True,
    },
    "slides": [],
}
for i, p in enumerate(pages, 1):
    item = {
        "page": i,
        "title": p["title"],
        "key_message": p["explanation"] or p["title"],
        "layout_type": "big-number"
        if p["big"]
        else "chart-analysis"
        if p["chart"]
        else "table"
        if p["table"]
        else "diagram",
        "visual_focus": "占主区域的大图或原生图表",
        "asset_need": {
            "asset_type": "chart" if p["chart"] else "diagram",
            "purpose": "解释本页内容",
            "fallback_if_missing": "使用项目真实数据和可编辑源文件重新导出",
        },
        "text_density": "low",
        "speaker_intent": p["explanation"],
    }
    if p["chart"]:
        item["chart_contract"] = {
            "required": True,
            "render_as": "native_chart",
            "chart_type": p["chart"]["type"],
            "data_source": "user_provided",
            "data_series_required": True,
            "placeholder_label_required": False,
            "manual_shape_fallback_allowed": False,
        }
    plan["slides"].append(item)
(out / "slide_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))
(out / "content.json").write_text(json.dumps(pages, ensure_ascii=False, indent=2))


def color(c):
    return "rgb(" + ",".join(str(int(c[i : i + 2], 16)) for i in [1, 3, 5]) + ")"


def text(x, y, w, h, s, size=20, c="#243447", bold=False, align="left"):
    return f'<shape type="text" topLeftX="{x}" topLeftY="{y}" width="{w}" height="{h}"><content fontFamily="思源黑体" fontSize="{size}" color="{color(c)}" bold="{str(bold).lower()}" wrap="true" autoFit="normal-auto-fit" lineSpacing="multiple:1.2" textAlign="{align}"><p>{e(s)}</p></content></shape>'


def chartxml(q):
    # 飞书横条图按数组顺序自上而下排列，本地 PPT 按相反方向排列。
    categories = q["categories"]
    data_series = q["series"]
    if q["type"] == "bar":
        categories = list(reversed(categories))
        data_series = [
            {**series, "values": list(reversed(series["values"]))}
            for series in data_series
        ]
    axis_max = ""
    if q["type"] == "line" and q["unit"] == "万人":
        axis_max = ' min="0" max="3"'
    elif q["type"] == "line" and q["unit"] == "万次":
        axis_max = ' min="0" max="500"'
    elif len(categories) == 2 and categories == ["24小时", "7天"]:
        axis_max = ' min="0" max="5"'
    grid = '<chartGridLine color="rgb(235,239,244)"/>'
    x_grid = grid if q["type"] == "bar" else ""
    y_grid = "" if q["type"] == "bar" else grid
    col = "".join(f'<color value="{color(s["color"])}"/>' for s in q["series"])
    f = (
        '<chartField name="类别">'
        + ",".join(e(str(x)) for x in categories)
        + "</chartField>"
    )
    series = "".join(
        '<chartField name="'
        + e(x["name"])
        + '">'
        + ",".join(str(v) for v in x["values"])
        + "</chartField>"
        for x in data_series
    )
    return (
        f'<chart topLeftX="60" topLeftY="132" width="840" height="318"><chartPlotArea><chartPlot type="{q["type"]}"><chartExtra/></chartPlot><chartAxes><chartAxis type="x">{x_grid}<chartLabel fontSize="14"/></chartAxis><chartAxis type="y" position="left"{axis_max}>{y_grid}<chartLabel fontSize="14"/></chartAxis></chartAxes></chartPlotArea>'
        + (
            '<chartLegend position="top" fontSize="16"/>'
            if len(q["series"]) > 1
            else ""
        )
        + f'<chartData><dim1>{f}</dim1><dim2>{series}</dim2></chartData><chartStyle><chartBackground color="rgb(255,255,255)"/><chartColorTheme>{col}</chartColorTheme></chartStyle></chart>'
    )


for i, p in enumerate(pages, 1):
    body = text(48, 28, 864, 22, p["chapter"], 13, "#64748B") if p["chapter"] else ""
    body += text(48, 65, 864, 62, p["title"], 30, bold=True)
    if p["big"]:
        for j, (val, label) in enumerate(p["big"]):
            width = 864 / len(p["big"])
            x = 48 + j * width
            body += text(x, 215, width, 90, val, 54, C[j], True, "center") + text(
                x, 312, width, 40, label, 22, align="center"
            )
    elif p["chart"]:
        body += chartxml(p["chart"])
        body += text(62, 110, 160, 22, p["chart"]["unit"], 15, "#64748B")
    elif p["table"]:
        rows = p["table"]
        w = 864
        h = 300 if len(rows) < 8 else 328
        cw = [w / len(rows[0])] * len(rows[0])
        rh = h / len(rows)
        body += (
            f'<table topLeftX="48" topLeftY="136" width="{w}" height="{h}"><colgroup>'
            + "".join(f'<col width="{c}"/>' for c in cw)
            + "</colgroup>"
        )
        for n, row in enumerate(rows):
            body += f'<tr height="{rh}">'
            for cell in row:
                body += (
                    '<td><fill><fillColor color="'
                    + ("rgb(235,240,246)" if n == 0 else "rgb(255,255,255)")
                    + '"/></fill><content fontSize="17" fontFamily="思源黑体" color="rgb(36,52,71)" textAlign="center" verticalAlign="middle" wrap="true" autoFit="normal-auto-fit" lineSpacing="multiple:1.2"><p>'
                    + e(str(cell))
                    + "</p></content></td>"
                )
            body += "</tr>"
        body += "</table>"
    elif p["image"]:
        from PIL import Image

        im = Image.open(R / p["image"])
        w = min(864, 320 * im.width / im.height)
        h = w * im.height / im.width
        body += f'<img src="@./{p["image"]}" topLeftX="{(960 - w) / 2:.2f}" topLeftY="136" width="{w:.2f}" height="{h:.2f}"/>'
    if p["explanation"]:
        body += text(48, 477, 864, 43, p["explanation"], 18, "#536171")
    xml = (
        '<slide xmlns="https://www.larkoffice.com/sml/2.0"><style><fill><fillColor color="rgb(255,255,255)"/></fill></style><data>'
        + body
        + '</data><note><content fontSize="16"><p>'
        + e("数据来源：KuaiLive-M3公开样本。" + p["explanation"])
        + "</p></content></note></slide>"
    )
    (out / f"page-{i:02}.xml").write_text(xml)
print(len(pages), out)
