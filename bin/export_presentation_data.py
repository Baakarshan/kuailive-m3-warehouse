"""导出当前全量快照，供可编辑幻灯片使用。"""

import argparse
import json
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--profile", choices=["dev", "full"], default="full")
args = parser.parse_args()
version = json.loads((R / "data/publish" / args.profile / "current.json").read_text())[
    "version"
]
base = R / "data/publish" / args.profile / version
names = [
    "ads_overview_day",
    "ads_cross_domain_period",
    "ads_cross_domain_followup_day",
    "ads_quality_summary",
]
output = {
    "version": version,
    "profile": args.profile,
    "tables": {
        n: json.loads(
            pd.read_parquet(base / (n + ".parquet")).to_json(
                orient="records", date_format="iso"
            )
        )
        for n in names
    },
    "sources": json.loads((R / "manifests/ingest-summary.json").read_text()),
}
overview = pd.read_parquet(base / "ads_overview_day.parquet")
hourly = pd.read_parquet(base / "ads_hourly_activity.parquet")
creators = pd.read_parquet(base / "ads_creator_rank.parquet")
all_period = next(x for x in creators.period_id if x.startswith("all:"))
insights = {}
for domain in ["photo", "live"]:
    days = overview[overview.domain == domain]
    hours = hourly[hourly.domain == domain].groupby("event_hour").view_count.sum()
    peak = days.loc[days.viewer_count.idxmax()]
    top = (
        creators[(creators.period_id == all_period) & (creators.domain == domain)]
        .dropna(subset=["author_id"])
        .sort_values("view_count", ascending=False)
        .iloc[0]
    )
    insights[domain] = {
        "views": int(days.view_count.sum()),
        "watch_ms": int(days.watch_ms.sum()),
        "peak_date": str(peak.stat_date)[:10],
        "peak_users": int(peak.viewer_count),
        "peak_hour": int(hours.idxmax()),
        "peak_hour_daily_mean": float(hours.max() / days.stat_date.nunique()),
        "top_author": str(int(top.author_id)),
        "top_author_views": int(top.view_count),
    }
output["insights"] = insights
(R / ".build/presentation").mkdir(parents=True, exist_ok=True)
(R / ".build/presentation/data.json").write_text(
    json.dumps(output, ensure_ascii=False, indent=2)
)
