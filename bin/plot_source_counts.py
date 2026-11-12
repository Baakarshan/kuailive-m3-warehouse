"""来源记录规模，按文件类别分组，不合并为行为人数。"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(__file__).resolve().parents[1]
items = json.loads((R / "manifests/ingest-summary.json").read_text())
counts = {Path(x["file"]).stem: x["rows"] for x in items}
plt.rcParams.update(
    {
        "font.sans-serif": ["PingFang SC", "Arial Unicode MS", "DejaVu Sans"],
        "font.size": 13,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
    }
)
labels = [
    ("photo_play", "短视频播放", "#3274A1"),
    ("live_show", "直播曝光", "#D9824B"),
    ("photo_interaction", "短视频互动汇总", "#3274A1"),
    ("live_like", "直播点赞", "#D9824B"),
    ("live_interaction", "直播观看", "#D9824B"),
    ("live_comment", "直播评论", "#D9824B"),
    ("live_share", "直播分享", "#D9824B"),
    ("live_questionnaire", "直播问卷", "#D9824B"),
]
f, ax = plt.subplots(figsize=(12, 7))
f.subplots_adjust(left=0.18, right=0.86, top=0.78, bottom=0.17)
vals = [counts[k] / 1e6 for k, _, _ in labels]
ax.barh([v for _, v, _ in labels], vals, color=[c for _, _, c in labels], height=0.6)
ax.invert_yaxis()
ax.set_xlim(0, 125)
ax.grid(axis="x", color="#e9ecf2")
ax.set_axisbelow(True)
ax.tick_params(axis="y", length=0, pad=12)
ax.set_xlabel("来源记录数（百万条）", labelpad=12)
for i, (k, _, _) in enumerate(labels):
    ax.text(
        vals[i] + 1.4, i, f"{counts[k]:,}", va="center", fontsize=12, color="#243447"
    )
f.text(
    0.07,
    0.92,
    "公开数据的行为与问卷记录规模",
    fontsize=22,
    weight="bold",
    color="#243447",
)
f.text(0.07, 0.855, "15 个来源文件   13.89 GB   固定版本 417923d442a7", color="#718096")
f.text(
    0.07,
    0.055,
    "每一条代表对应来源的记录，互动汇总与观看明细分别统计。",
    fontsize=12,
    color="#718096",
)
for ext in ["png", "svg", "pdf"]:
    f.savefig(
        R / "artifacts/figures" / ("source-record-counts." + ext),
        dpi=180,
        facecolor="white",
    )
