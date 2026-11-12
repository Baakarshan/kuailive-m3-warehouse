import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parents[1]
d = json.loads((R / "manifests/timezone-sample.json").read_text())
plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["PingFang SC", "Arial Unicode MS", "DejaVu Sans"],
        "font.size": 14,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
    }
)
f, ax = plt.subplots(figsize=(12, 5.8))
f.subplots_adjust(left=0.18, right=0.92, bottom=0.22, top=0.78)
labels = ["原始时间减 8 小时", "原始时间直接取日期", "原始时间加 8 小时"]
values = [100 * d["partition_matches"][str(x)] for x in [-8, 0, 8]]
ax.barh(labels, values, height=0.48, color=["#C5CBD5", "#C5CBD5", "#8172B3"])
ax.invert_yaxis()
ax.set_xlim(0, 110)
ax.set_xticks([0, 25, 50, 75, 100])
ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
ax.set_xlabel("与来源日期 p_date 一致的记录比例", labelpad=14)
ax.set_axisbelow(True)
ax.grid(axis="x", color="#E9ECF2", linewidth=0.8)
ax.tick_params(axis="y", length=0, pad=14)
for i, v in enumerate(values):
    ax.text(v + 1.5, i, f"{v:.2f}%", va="center", fontweight="bold", color="#243447")
f.text(
    0.08,
    0.92,
    "来源时间与业务日期的对应关系",
    fontsize=23,
    fontweight="bold",
    color="#243447",
)
f.text(
    0.08,
    0.85,
    "live_interaction.csv   前 200,000 条解析记录",
    fontsize=13,
    color="#718096",
)
f.text(
    0.08,
    0.055,
    "原始无时区时间按 UTC 解释，转换到 Asia/Shanghai 后生成业务日期。",
    fontsize=12,
    color="#718096",
)
for ext in ["png", "svg", "pdf"]:
    f.savefig(
        R / "artifacts/figures" / ("source-timezone-check." + ext),
        dpi=180,
        facecolor="white",
    )
