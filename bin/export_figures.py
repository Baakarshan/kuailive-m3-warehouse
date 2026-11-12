"""从固定发布快照生成报告和 PPT 共用的统计图。"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, FuncFormatter
import pandas as pd

R = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument("--profile", choices=["dev", "full"], default="full")
p.add_argument("--slides", action="store_true")
a = p.parse_args()
version = json.loads((R / "data/publish" / a.profile / "current.json").read_text())[
    "version"
]
base = R / "data/publish" / a.profile / version
out = R / "artifacts/figures" / a.profile
if a.slides:
    out = out / "slides"
SIZE = (14, 6.1) if a.slides else (9.5, 7)
out.mkdir(parents=True, exist_ok=True)
C = {"photo": "#3274A1", "live": "#D9824B"}
N = {"photo": "短视频", "live": "直播"}
plt.rcParams.update(
    {
        "font.sans-serif": ["PingFang SC", "Arial Unicode MS", "DejaVu Sans"],
        "font.size": 18 if a.slides else 14,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#cbd2da",
        "axes.labelcolor": "#243447",
        "xtick.color": "#536171",
        "ytick.color": "#536171",
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
    }
)


def load(name):
    return pd.read_parquet(base / (name + ".parquet"))


def finish(fig, name, title):
    fig.suptitle(
        title,
        x=0.07,
        y=0.96,
        ha="left",
        fontsize=26 if a.slides else 22,
        weight="bold",
        color="#243447",
    )
    fig.text(
        0.07,
        0.025,
        f"KuaiLive-M3 公开样本    发布版本 {version}",
        fontsize=14 if a.slides else 10,
        color="#718096",
    )
    for ax in fig.axes:
        if ax.xaxis.converter is not None and isinstance(
            ax.xaxis.converter, mdates._SwitchableDateConverter
        ):
            ax.xaxis.set_major_locator(mdates.DayLocator(interval=5))
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    for ext in ["png", "svg", "pdf"]:
        fig.savefig(out / (name + "." + ext), dpi=180, facecolor="white")
    plt.close(fig)


d = load("ads_overview_day")
d.stat_date = pd.to_datetime(d.stat_date)
f, axes = plt.subplots(2, 1, figsize=SIZE, sharex=True)
f.subplots_adjust(left=0.1, right=0.94, top=0.85, bottom=0.12, hspace=0.25)
for domain in ["photo", "live"]:
    q = d[d.domain == domain].sort_values("stat_date")
    axes[0].plot(q.stat_date, q.viewer_count, color=C[domain], label=N[domain], lw=2)
    axes[1].plot(
        q.stat_date, q.watch_ms / 3600000, color=C[domain], label=N[domain], lw=2
    )
for ax, label in zip(axes, ["每日活跃用户", "观看时长（小时）"]):
    ax.set_ylabel(label)
    ax.grid(axis="y", color="#edf0f4")
    ax.legend(frameon=False, ncol=2, loc="upper left")
finish(f, "daily-activity", "短视频与直播的每日活跃和观看时长")
h = load("ads_hourly_activity")
h.event_date = pd.to_datetime(h.event_date)
h["weekday"] = h.event_date.dt.dayofweek
f, axes = plt.subplots(1 if a.slides else 2, 2 if a.slides else 1, figsize=SIZE)
if a.slides:
    f.subplots_adjust(left=0.07, right=0.92, top=0.78, bottom=0.20, wspace=0.55)
else:
    f.subplots_adjust(left=0.1, right=0.89, top=0.83, bottom=0.13, hspace=0.6)
from matplotlib.colors import LinearSegmentedColormap

for ax, domain in zip(axes, ["photo", "live"]):
    q = (
        h[h.domain == domain]
        .pivot_table(
            index="weekday", columns="event_hour", values="view_count", aggfunc="mean"
        )
        .reindex(index=range(7), columns=range(24))
        .fillna(0)
    )
    image = ax.imshow(
        q,
        aspect="auto",
        cmap=LinearSegmentedColormap.from_list(domain, ["#f4f6fa", C[domain]]),
    )
    ax.set_yticks(range(7), ["周一", "周二", "周三", "周四", "周五", "周六", "周日"])
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlabel("小时")
    ax.set_title(N[domain], loc="left", pad=12)
    f.colorbar(image, ax=ax, fraction=0.025, pad=0.025, label="平均观看次数")
finish(f, "hourly-activity", "一周内的观看时段分布")
d = load("ads_creator_rank")
period = next(x for x in d.period_id if x.startswith("all:"))
f, axes = plt.subplots(1, 2, figsize=SIZE)
if a.slides:
    f.subplots_adjust(left=0.12, right=0.96, top=0.78, bottom=0.20, wspace=0.75)
else:
    f.subplots_adjust(left=0.17, right=0.94, top=0.83, bottom=0.15, wspace=0.9)
for ax, domain in zip(axes, ["photo", "live"]):
    q = (
        d[(d.period_id == period) & (d.domain == domain)]
        .nlargest(10, "view_count")
        .sort_values("view_count")
    )
    ax.barh(q.author_id.astype(str), q.view_count, color=C[domain], height=0.6)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, pos: f"{value / 10000:g}"))
    ax.set_xlabel("观看次数（万次）")
    ax.set_ylabel("创作者编号")
    ax.set_title(N[domain], loc="left")
    ax.grid(axis="x", color="#edf0f4")
    ax.set_axisbelow(True)
finish(f, "creator-ranking", "完整区间内的创作者观看次数排行")
d = load("ads_cross_domain_followup_day")
d.anchor_date = pd.to_datetime(d.anchor_date)
f, axes = plt.subplots(
    1 if a.slides else 2, 2 if a.slides else 1, figsize=SIZE, sharex=True
)
if a.slides:
    f.subplots_adjust(left=0.07, right=0.96, top=0.78, bottom=0.20, wspace=0.4)
else:
    f.subplots_adjust(left=0.1, right=0.94, top=0.84, bottom=0.12, hspace=0.3)
for hours, color, label in [(24, "#8172B3", "24 小时"), (168, "#3274A1", "7 天")]:
    q = d[d.window_hours == hours].sort_values("anchor_date")
    axes[0].plot(q.anchor_date, q.followup_ratio * 100, lw=2, color=color, label=label)
    axes[1].plot(q.anchor_date, q.censored_anchor_count, lw=2, color=color, label=label)
axes[0].set_ylabel("比例（%）" if a.slides else "后续直播观看比例（%）")
axes[1].set_ylabel("起点数" if a.slides else "观察不足的起点数")
if a.slides:
    axes[0].set_title("完整观察起点的后续观看比例", loc="left", pad=12)
    axes[1].set_title("观察不足的起点", loc="left", pad=12)
for ax in axes:
    ax.grid(axis="y", color="#edf0f4")
    ax.legend(frameon=False, ncol=2, loc="upper left")
finish(f, "cross-domain-followup", "观看同一创作者短视频后的直播行为")
summary = {
    "profile": a.profile,
    "layout": "slides" if a.slides else "report",
    "version": version,
    "output": str(out.relative_to(R)),
    "figures": [
        "daily-activity",
        "hourly-activity",
        "creator-ranking",
        "cross-domain-followup",
    ],
}
(out / "manifest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
print(summary)
