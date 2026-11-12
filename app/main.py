"""读取同一发布版本的 ADS 快照，展示公开样本内的运营分析。"""

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

R = Path(__file__).resolve().parents[1]
COLORS = {"photo": "#3274A1", "live": "#D9824B"}
PURPLE = "#8172B3"
st.set_page_config(page_title="短视频与直播行为分析", page_icon="📊", layout="wide")
st.markdown(
    """<style>.stApp{background:#fff} h1,h2,h3{color:#243447} [data-testid="stMetricValue"]{font-size:1.5rem!important} [data-testid="stMainBlockContainer"]{padding-top:3rem} [data-testid="stMetric"]{background:#f6f8fb;border-top:3px solid #8172B3;padding:16px;border-radius:5px} </style>""",
    unsafe_allow_html=True,
)
st.title("短视频与直播用户行为分析")
profile = st.sidebar.selectbox(
    "数据范围",
    ["full", "dev"],
    format_func=lambda x: "完整公开样本" if x == "full" else "固定 10% 用户",
)
pointer = R / "data/publish" / profile / "current.json"
if not pointer.exists():
    st.info("该范围的统计结果尚未发布。完成加工与验收后即可查看。")
    st.stop()
version = json.loads(pointer.read_text())["version"]
base = pointer.parent / version
manifest = json.loads((base / "manifest.json").read_text())
st.caption(
    f"KuaiLive-M3 公开样本  |  发布版本 {version}  |  数据源 {manifest['source_revision'][:12]}"
)


@st.cache_data
def load(version, profile, name):
    return pd.read_parquet(R / "data/publish" / profile / version / (name + ".parquet"))


def table(name):
    return load(version, profile, name)


def chart(fig):
    for trace in fig.data:
        trace.name = {
            "photo": "短视频",
            "live": "直播",
            "24": "24 小时",
            "168": "7 天",
        }.get(trace.name, trace.name)
    legend_title = (
        "观察窗口" if "观察窗口" in (fig.layout.legend.title.text or "") else "内容类型"
    )
    fig.update_layout(
        template="plotly_white",
        font={"family": "PingFang SC, Microsoft YaHei, sans-serif", "size": 15},
        margin={"l": 25, "r": 25, "t": 50, "b": 35},
        legend_title_text=legend_title,
    )
    if fig.layout.xaxis.title.text in ["日期", "起点日期"]:
        fig.update_xaxes(type="date", tickformat="%m-%d")
    if fig.layout.yaxis.title.text == "比例":
        fig.update_yaxes(tickformat=".1%")
    st.plotly_chart(fig, width="stretch")


page = st.sidebar.radio(
    "分析主题", ["整体概况", "用户行为", "内容与创作者", "跨域行为", "数据质量"]
)
overview = table("ads_overview_day")
overview["stat_date"] = pd.to_datetime(overview.stat_date)
periods = sorted(table("ads_cross_domain_period").period_id.unique())
kinds = {"完整区间": "all", "单日": "day", "自然周": "week"}
kind = st.sidebar.selectbox("统计周期", list(kinds))
choices = [x for x in periods if x.startswith(kinds[kind] + ":")]
period = st.sidebar.selectbox(
    "日期范围", choices, format_func=lambda x: " 至 ".join(x.split(":")[1:])
)
_, lo, hi = period.split(":")
q = overview[overview.stat_date.between(lo, hi)].sort_values(["domain", "stat_date"])
st.sidebar.caption("人数按所选周期重新去重；观察不足单独展示。")


def download(df, name):
    st.download_button(
        "下载当前结果",
        df.to_csv(index=False).encode("utf-8-sig"),
        name + ".csv",
        "text/csv",
    )


if page == "整体概况":
    overlap = table("ads_cross_domain_period")
    u = overlap[(overlap.period_id == period) & (overlap.entity == "user_id")].iloc[0]
    c = st.columns(4)
    c[0].metric("活跃用户", f"{int(u.union_count):,}")
    c[1].metric("观看次数", f"{int(q.view_count.sum()):,}")
    c[2].metric("观看时长（小时）", f"{q.watch_ms.sum() / 3600000:,.1f}")
    c[3].metric("两域共同用户", f"{int(u.intersection_count):,}")
    chart(
        px.line(
            q,
            x="stat_date",
            y="viewer_count",
            color="domain",
            color_discrete_map=COLORS,
            markers=True,
            title="两域每日活跃用户",
            labels={
                "stat_date": "日期",
                "viewer_count": "用户数",
                "domain": "内容类型",
            },
        )
    )
    c = st.columns(2)
    with c[0]:
        chart(
            px.line(
                q,
                x="stat_date",
                y="view_count",
                color="domain",
                color_discrete_map=COLORS,
                title="每日观看次数",
                labels={"stat_date": "日期", "view_count": "次数"},
            )
        )
    with c[1]:
        chart(
            px.line(
                q.assign(hours=q.watch_ms / 3600000),
                x="stat_date",
                y="hours",
                color="domain",
                color_discrete_map=COLORS,
                title="每日观看总时长",
                labels={"stat_date": "日期", "hours": "小时"},
            )
        )
    download(q, "整体概况")
elif page == "用户行为":
    hourly = table("ads_hourly_activity")
    hourly["event_date"] = pd.to_datetime(hourly.event_date)
    hourly = hourly[hourly.event_date.between(lo, hi)]
    hourly["weekday"] = hourly.event_date.dt.dayofweek
    for domain, label in [("photo", "短视频"), ("live", "直播")]:
        h = hourly[hourly.domain == domain]
        grid = (
            h.pivot_table(
                index="weekday",
                columns="event_hour",
                values="view_count",
                aggfunc="mean",
            )
            .reindex(index=range(7), columns=range(24), fill_value=0)
            .fillna(0)
        )
        grid.index = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        chart(
            px.imshow(
                grid,
                aspect="auto",
                color_continuous_scale=["#f3f5fa", COLORS[domain]],
                title=label + "星期与小时平均观看次数",
                labels={"x": "小时", "y": "星期", "color": "平均次数"},
            )
        )
    distpath = base / "ads_watch_distribution.parquet"
    if distpath.exists():
        d = pd.read_parquet(distpath)
        d = d[d.period_id == period]
        chart(
            px.bar(
                d,
                x="bucket",
                y="view_count",
                color="domain",
                barmode="group",
                color_discrete_map=COLORS,
                title="观看时长分布",
                category_orders={"bucket": sorted(d.bucket.unique())},
                labels={"bucket": "观看时长", "view_count": "次数"},
            )
        )
    qtable = table("ads_watch_quantiles")
    qtable = qtable[qtable.period_id == period].copy()
    st.subheader("观看时长分位数")
    quantiles = (
        pd.DataFrame(
            qtable.quantiles_ms.tolist(),
            index=qtable.index,
            columns=["中位数（秒）", "90% 分位数（秒）", "99% 分位数（秒）"],
        )
        / 1000
    )
    quantiles.insert(
        0, "内容类型", qtable.domain.map({"photo": "短视频", "live": "直播"})
    )
    st.dataframe(quantiles, hide_index=True, width="stretch")
    download(hourly, "观看时段")
elif page == "内容与创作者":
    creators = table("ads_creator_rank")
    creators = creators[creators.period_id == period].copy()
    creators["互动观看比例"] = creators.interaction_view_count.div(
        creators.interaction_valid_view_count.replace(0, float("nan"))
    )
    domain = st.selectbox(
        "内容类型",
        ["photo", "live"],
        format_func=lambda x: "短视频" if x == "photo" else "直播",
    )
    c = creators[creators.domain == domain]
    top = c.nlargest(20, "view_count").sort_values("view_count")
    top["author_id"] = top.author_id.astype(str)
    chart(
        px.bar(
            top,
            x="view_count",
            y="author_id",
            orientation="h",
            title="创作者观看次数排行",
            color_discrete_sequence=[COLORS[domain]],
            labels={"view_count": "次数", "author_id": "创作者编号"},
        )
    )
    if domain == "live":
        eligible = c[(c.interaction_valid_view_count >= 30) & c["互动观看比例"].notna()]
        chart(
            px.scatter(
                eligible,
                x="viewer_count",
                y="互动观看比例",
                hover_data=["author_id", "view_count"],
                title="创作者观众规模与互动",
                color_discrete_sequence=[COLORS[domain]],
                labels={"viewer_count": "去重观众数"},
            )
        )
    else:
        ranks = table("ads_category_rank")
        level = st.selectbox("类别层级", [1, 2, 3, 4])
        ranks = ranks[(ranks.period_id == period) & (ranks.level == level)]
        top = ranks.nlargest(15, "view_count").sort_values("view_count")
        chart(
            px.bar(
                top,
                x="view_count",
                y="category_path",
                orientation="h",
                title="类别观看次数排行",
                color_discrete_sequence=[COLORS["photo"]],
                labels={"view_count": "次数", "category_path": "类别路径"},
            )
        )
    st.caption("页面提供每个周期观看次数前 5,000 名创作者，完整结果保存在数仓。")
    display_creators = c.copy()
    display_creators["domain"] = display_creators.domain.map(
        {"photo": "短视频", "live": "直播"}
    )
    st.dataframe(
        display_creators.rename(
            columns={
                "period_id": "统计周期",
                "domain": "内容类型",
                "author_id": "创作者编号",
                "view_count": "观看次数",
                "viewer_count": "去重观众数",
                "watch_ms": "观看时长（毫秒）",
                "complete_play_count": "完整播放次数",
                "complete_flag_count": "完整播放标记有效次数",
                "interaction_view_count": "有互动观看次数",
                "interaction_valid_view_count": "互动标记有效观看次数",
            }
        ),
        hide_index=True,
        width="stretch",
    )
    download(c, "创作者表现")
elif page == "跨域行为":
    overlap = table("ads_cross_domain_period")
    overlap = overlap[overlap.period_id == period]
    for entity, label in [("user_id", "用户"), ("author_id", "创作者")]:
        row = overlap[overlap.entity == entity].iloc[0]
        c = st.columns(4)
        c[0].metric("短视频" + label, f"{int(row.photo_count):,}")
        c[1].metric("直播" + label, f"{int(row.live_count):,}")
        c[2].metric("共同" + label, f"{int(row.intersection_count):,}")
        c[3].metric(
            label + "重合比例",
            f"{row.intersection_count / row.union_count:.2%}"
            if row.union_count
            else "无记录",
        )
    follow = table("ads_cross_domain_followup_day")
    follow["anchor_date"] = pd.to_datetime(follow.anchor_date)
    follow = follow[follow.anchor_date.between(lo, hi)]
    total = follow.groupby("window_hours")[
        ["eligible_anchor_count", "matched_anchor_count", "censored_anchor_count"]
    ].sum()
    c = st.columns(2)
    for col, hours in zip(c, [24, 168]):
        if hours in total.index:
            row = total.loc[hours]
            col.metric(
                "24 小时后续观看比例" if hours == 24 else "7 天后续观看比例",
                f"{row.matched_anchor_count / row.eligible_anchor_count:.2%}"
                if row.eligible_anchor_count
                else "无可观察记录",
            )
            col.caption(
                f"完整观察 {int(row.eligible_anchor_count):,}  匹配 {int(row.matched_anchor_count):,}  观察不足 {int(row.censored_anchor_count):,}"
            )
    follow = follow.sort_values(["window_hours", "anchor_date"])
    follow["观察窗口"] = follow.window_hours.map({24: "24 小时", 168: "7 天"})
    chart(
        px.line(
            follow,
            x="anchor_date",
            y="followup_ratio",
            color="观察窗口",
            color_discrete_map={"24 小时": PURPLE, "7 天": COLORS["photo"]},
            markers=True,
            title="每日短视频起点的后续直播观看比例",
            labels={
                "anchor_date": "起点日期",
                "followup_ratio": "比例",
                "window_hours": "窗口（小时）",
            },
        )
    )
    hist = table("ads_followup_lag_hist")
    hist["anchor_date"] = pd.to_datetime(hist.anchor_date)
    hist = hist[hist.anchor_date.between(lo, hi)]
    hist = hist.groupby(["window_hours", "lag_bucket"], as_index=False)["count"].sum()
    hist["观察窗口"] = hist.window_hours.map({24: "24 小时", 168: "7 天"})
    chart(
        px.bar(
            hist,
            x="lag_bucket",
            y="count",
            color="观察窗口",
            color_discrete_map={"24 小时": PURPLE, "7 天": COLORS["photo"]},
            barmode="group",
            title="首次后续直播观看间隔",
            category_orders={"lag_bucket": ["0–1小时", "1–6小时", "6–24小时", "1–7天"]},
            labels={"lag_bucket": "间隔", "count": "起点数"},
        )
    )
    download(follow, "后续直播观看")
else:
    quality = table("ads_quality_summary")
    cards = st.columns(3)
    cards[0].metric(
        "阻断检查失败数", len(quality[(quality.blocking) & (~quality.passed)])
    )
    quarantined = quality[quality.rule == "quarantined_rows"].copy()
    quarantined["隔离记录数"] = pd.to_numeric(
        quarantined.actual, errors="coerce"
    ).fillna(0)
    cards[1].metric("隔离记录数", f"{int(quarantined['隔离记录数'].sum()):,}")
    cards[2].metric("质量检查项", f"{len(quality):,}")
    if not quarantined.empty:
        chart(
            px.bar(
                quarantined.sort_values("隔离记录数"),
                x="隔离记录数",
                y="table_name",
                orientation="h",
                title="各明细表的隔离记录",
                color_discrete_sequence=["#BF5B5A"],
                labels={"table_name": "数据表"},
            )
        )
    display_quality = quality.copy()
    rule_names = {
        "written_rows": "写入数量核对",
        "source_balance": "有效记录与隔离记录对账",
        "quarantined_rows": "隔离记录数",
        "duplicate_candidates_retained": "保留的重复候选记录",
        "unique_source_record_id": "来源记录编号唯一",
        "daily_record_balance": "每日观看次数对账",
        "daily_duration_balance": "每日观看时长对账",
        "hourly_record_balance": "小时观看次数对账",
        "duration_bucket_balance": "时长区间次数对账",
        "hourly_calendar_coverage": "日期与小时覆盖",
        "valid_window_counts": "跨域窗口数量检查",
        "lag_histogram_balance": "后续观看间隔数量对账",
        "unique_author": "创作者编号唯一",
        "unique_photo": "短视频编号唯一",
        "unique_room_key": "直播场次键唯一",
        "unique_source_user": "来源用户编号唯一",
        "UTC_to_Shanghai_partition_matches": "北京时间与来源日期一致",
        "coverage_start": "观察开始日期",
        "coverage_end": "观察结束日期",
        "unmatched_photo_id": "未关联短视频元数据",
        "unmatched_author_id": "未关联创作者元数据",
        "unmatched_live_id": "未关联直播元数据",
        "record_balance_photo": "短视频汇总次数对账",
        "record_balance_live": "直播汇总次数对账",
    }
    display_quality["rule"] = display_quality.rule.map(lambda x: rule_names.get(x, x))
    st.dataframe(
        display_quality.rename(
            columns={
                "run_id": "运行编号",
                "table_name": "数据表",
                "rule": "检查规则",
                "actual": "实际值",
                "expected": "预期值",
                "passed": "通过",
                "blocking": "阻断检查",
            }
        ),
        hide_index=True,
        width="stretch",
    )
    download(quality, "数据质量检查")
    with st.expander("发布版本"):
        st.json(manifest)
