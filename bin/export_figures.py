"""导出独立统计图；标题、结论和数据说明由文档承载。"""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap

R = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument("--profile", default="full")
p.add_argument("--slides", action="store_true")
a = p.parse_args()
v = json.loads((R / "data/publish" / a.profile / "current.json").read_text())["version"]
base = R / "data/publish" / a.profile / v
out = R / "artifacts/figures" / a.profile
if a.slides:
    out = out / "slides"
out.mkdir(parents=True, exist_ok=True)
C = {"photo": "#3274A1", "live": "#D9824B"}
N = {"photo": "短视频", "live": "直播"}
plt.rcParams.update(
    {
        "font.sans-serif": ["PingFang SC", "Arial Unicode MS"],
        "font.size": 17,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.edgecolor": "#CDD3DB",
        "axes.labelcolor": "#394655",
        "xtick.color": "#526171",
        "ytick.color": "#526171",
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "axes.titleweight": "bold",
        "axes.titlepad": 16,
    }
)


def load(n):
    return pd.read_parquet(base / (n + ".parquet"))


def canvas(size=(13, 5.5)):
    f, ax = plt.subplots(figsize=size, layout="constrained")
    return f, ax


def finish(f, name):
    for ax in f.axes:
        if ax.get_visible():
            ax.tick_params(length=0, pad=10)
    for ext in ["png", "svg", "pdf"]:
        f.savefig(out / (name + "." + ext), dpi=240, facecolor="white")
    svg = out / (name + ".svg")
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")
    plt.close(f)


d = load("ads_overview_day")
d.stat_date = pd.to_datetime(d.stat_date)
for metric, div, label, name in [
    ("viewer_count", 10000, "活跃用户（万人）", "daily-users"),
    ("view_count", 10000, "观看次数（万次）", "daily-views"),
    ("watch_ms", 3600000000, "观看时长（千小时）", "daily-watch"),
]:
    f, ax = canvas()
    for domain, domain_color in C.items():
        q = d[d.domain == domain].sort_values("stat_date")
        ax.plot(q.stat_date, q[metric] / div, color=domain_color, lw=3, label=N[domain])
    ax.set_ylim(bottom=0)
    ax.set_ylabel(label, labelpad=16)
    ax.grid(axis="y", color="#EDF0F4")
    ax.legend(frameon=False, ncol=2, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=4))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    finish(f, name)
# 旧报告入口也读取新图。
import shutil

for ext in ["png", "svg", "pdf"]:
    shutil.copy2(out / f"daily-users.{ext}", out / f"daily-activity.{ext}")
h = load("ads_hourly_activity")
h.event_date = pd.to_datetime(h.event_date)
h["weekday"] = h.event_date.dt.dayofweek
for domain, domain_color in C.items():
    q = (
        h[h.domain == domain]
        .pivot_table(
            index="weekday", columns="event_hour", values="view_count", aggfunc="mean"
        )
        .reindex(index=range(7), columns=range(24))
        .fillna(0)
        / 10000
    )
    f, ax = canvas((13, 5.1))
    im = ax.imshow(
        q,
        aspect="auto",
        cmap=LinearSegmentedColormap.from_list(domain, ["#F7F9FC", domain_color]),
        vmin=0,
    )
    ax.set_yticks(range(7), ["周一", "周二", "周三", "周四", "周五", "周六", "周日"])
    ax.set_xticks(range(0, 24, 2), [f"{x}时" for x in range(0, 24, 2)])
    ax.spines[["bottom", "left"]].set_visible(False)
    cb = f.colorbar(im, ax=ax, shrink=0.85, pad=0.025)
    cb.set_label("日均观看次数（万次）", labelpad=15)
    cb.outline.set_visible(False)
    finish(f, f"hourly-{domain}")
for ext in ["png", "svg", "pdf"]:
    shutil.copy2(out / f"hourly-photo.{ext}", out / f"hourly-activity.{ext}")
d = load("ads_creator_rank")
period = next(x for x in d.period_id if x.startswith("all:"))
for domain, domain_color in C.items():
    q = (
        d[(d.period_id == period) & (d.domain == domain)]
        .nlargest(8, "view_count")
        .sort_values("view_count")
    )
    f, ax = canvas((13, 5.5))
    bars = ax.barh(
        q.author_id.astype(str), q.view_count / 10000, color=domain_color, height=0.58
    )
    ax.bar_label(bars, fmt="%.1f", padding=8, fontsize=17)
    ax.set_xlim(0, max(q.view_count) / 10000 * 1.18)
    ax.set_xlabel("观看次数（万次）", labelpad=14)
    ax.set_ylabel("匿名创作者 ID", labelpad=18)
    ax.grid(axis="x", color="#EDF0F4")
    ax.set_axisbelow(True)
    finish(f, f"creators-{domain}")
for ext in ["png", "svg", "pdf"]:
    shutil.copy2(out / f"creators-photo.{ext}", out / f"creator-ranking.{ext}")
d = load("ads_category_rank")
q = (
    d[(d.period_id == period) & (d.level == 1)]
    .nlargest(8, "view_count")
    .sort_values("view_count")
)
f, ax = canvas()
bars = ax.barh(q.category_path, q.view_count / 10000, color=C["photo"], height=0.58)
ax.bar_label(bars, fmt="%.0f", padding=8)
ax.set_xlim(0, max(q.view_count) / 10000 * 1.18)
ax.set_xlabel("观看次数（万次）")
ax.grid(axis="x", color="#EDF0F4")
ax.set_axisbelow(True)
finish(f, "category-ranking")
d = load("ads_watch_distribution")
f, ax = canvas()
cats = sorted(d.bucket.unique())
xx = list(range(len(cats)))
for i, domain in enumerate(C):
    q = (
        d[(d.period_id == period) & (d.domain == domain)]
        .set_index("bucket")
        .reindex(cats)
    )
    vals = q.view_count / q.view_count.sum() * 100
    bars = ax.bar(
        [x + (i - 0.5) * 0.36 for x in xx],
        vals,
        width=0.34,
        color=domain_color,
        label=N[domain],
    )
    ax.bar_label(bars, fmt="%.1f%%", padding=5, fontsize=14)
ax.set_xticks(xx, [x[3:] for x in cats])
ax.set_ylabel("观看记录占比（%）")
ax.set_ylim(0, 80)
ax.legend(frameon=False, ncol=2)
ax.grid(axis="y", color="#EDF0F4")
ax.set_axisbelow(True)
finish(f, "watch-distribution")
d = load("ads_cross_domain_followup_day")
d.anchor_date = pd.to_datetime(d.anchor_date)
f, ax = canvas()
for hours, col, label in [(24, "#8172B3", "24小时"), (168, "#3274A1", "7天")]:
    q = d[(d.window_hours == hours) & (d.eligible_anchor_count > 0)].sort_values(
        "anchor_date"
    )
    ax.plot(q.anchor_date, q.followup_ratio * 100, lw=3, color=col, label=label)
ax.set_ylabel("后续直播观看比例（%）")
ax.set_ylim(0, 5)
ax.grid(axis="y", color="#EDF0F4")
ax.legend(frameon=False, ncol=2)
ax.xaxis.set_major_locator(mdates.DayLocator(interval=4))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
finish(f, "cross-domain-followup")
f, ax = canvas((10, 5))
q = d.groupby("window_hours")[["matched_anchor_count", "eligible_anchor_count"]].sum()
vals = q.matched_anchor_count / q.eligible_anchor_count * 100
bars = ax.bar(["24小时", "7天"], vals, color=["#8172B3", "#3274A1"], width=0.42)
ax.bar_label(
    bars, labels=[f"{x:.2f}%" for x in vals], padding=12, fontsize=30, weight="bold"
)
ax.set_ylim(0, 5)
ax.set_ylabel("后续直播观看比例（%）")
ax.grid(axis="y", color="#EDF0F4")
ax.set_axisbelow(True)
finish(f, "followup-comparison")
(out / "manifest.json").write_text(
    json.dumps(
        {
            "version": v,
            "profile": a.profile,
            "figures": [x.stem for x in out.glob("*.png")],
            "title_and_explanation": "文档与幻灯片中单独设置",
        },
        ensure_ascii=False,
        indent=2,
    )
)
print(out)
