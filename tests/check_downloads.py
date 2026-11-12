"""将浏览器实际下载的五份 CSV 与当前 ADS 快照对照。"""

import hashlib
import json
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1]
version = json.loads((R / "data/publish/full/current.json").read_text())["version"]
base = R / "data/publish/full" / version


def load(name):
    return pd.read_parquet(base / (name + ".parquet"))


period = next(
    p for p in load("ads_cross_domain_period").period_id if p.startswith("all:")
)
_, lo, hi = period.split(":")
overview = load("ads_overview_day")
overview.stat_date = pd.to_datetime(overview.stat_date)
overview = overview[overview.stat_date.between(lo, hi)].sort_values(
    ["domain", "stat_date"]
)
hourly = load("ads_hourly_activity")
hourly.event_date = pd.to_datetime(hourly.event_date)
hourly = hourly[hourly.event_date.between(lo, hi)]
hourly["weekday"] = hourly.event_date.dt.dayofweek
creators = load("ads_creator_rank")
creators = creators[
    (creators.period_id == period) & (creators.domain == "photo")
].copy()
creators["互动观看比例"] = creators.interaction_view_count.div(
    creators.interaction_valid_view_count.replace(0, float("nan"))
)
follow = load("ads_cross_domain_followup_day")
follow.anchor_date = pd.to_datetime(follow.anchor_date)
follow = follow[follow.anchor_date.between(lo, hi)].sort_values(
    ["window_hours", "anchor_date"]
)
follow["观察窗口"] = follow.window_hours.map({24: "24 小时", 168: "7 天"})
expected = {
    "整体概况": overview,
    "观看时段": hourly,
    "创作者表现": creators,
    "后续直播观看": follow,
    "数据质量检查": load("ads_quality_summary"),
}
results = []
for name, frame in expected.items():
    path = R / ".build/downloads" / (name + ".csv")
    actual = pd.read_csv(path)
    # 按 CSV 规则序列化期望值，统一日期、空值和数值文本的表示。
    from io import StringIO

    reference = pd.read_csv(StringIO(frame.to_csv(index=False)))
    pd.testing.assert_frame_equal(actual, reference, check_dtype=False)
    results.append(
        {
            "file": name + ".csv",
            "rows": len(actual),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "passed": True,
        }
    )
(R / "manifests/download-tests.json").write_text(
    json.dumps(
        {"version": version, "period": period, "results": results},
        ensure_ascii=False,
        indent=2,
    )
)
print(json.dumps(results, ensure_ascii=False))
