"""仅用于自动化测试的边界记录，不进入课程分析数据。"""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, "/opt/project/src")
from pyspark.sql import SparkSession

from warehouse.metrics import followup_frames

s = SparkSession.builder.appName("跨域窗口边界检查").getOrCreate()
s.sparkContext.setLogLevel("WARN")
zone = ZoneInfo("Asia/Shanghai")
t = datetime(2026, 3, 4, 12, tzinfo=zone)
end = datetime(2026, 4, 1, tzinfo=zone)
anchors = [(i, 10, t.date(), t) for i in range(1, 7)] + [
    (7, 10, datetime(2026, 3, 31).date(), datetime(2026, 3, 31, 12, tzinfo=zone))
]
live = [
    (1, 10, t),
    (1, 10, t + timedelta(hours=24)),
    (2, 10, t + timedelta(days=7)),
    (3, 10, t + timedelta(days=7, milliseconds=1)),
    (4, 99, t + timedelta(hours=1)),
    (99, 10, t + timedelta(hours=1)),
    (5, 10, t + timedelta(hours=1)),
    (5, 10, t + timedelta(hours=2)),
    (7, 10, datetime(2026, 3, 31, 13, tzinfo=zone)),
]
a = s.createDataFrame(
    anchors, "user_id long,author_id long,anchor_date date,anchor_ts timestamp"
)
l = s.createDataFrame(live, "user_id long,author_id long,live_ts timestamp")
totals, hist, matched = followup_frames(a, l, end)
rows = {(str(r.anchor_date), r.window_hours): r.asDict() for r in totals.collect()}
assert rows[("2026-03-04", 24)]["eligible_anchor_count"] == 6
assert rows[("2026-03-04", 24)]["matched_anchor_count"] == 2
assert rows[("2026-03-04", 168)]["matched_anchor_count"] == 3
assert rows[("2026-03-31", 24)]["eligible_anchor_count"] == 0
assert rows[("2026-03-31", 24)]["censored_anchor_count"] == 1
assert rows[("2026-03-31", 24)]["followup_ratio"] is None
assert matched.filter("user_id=1").first().lag_ms == 86400000
assert matched.filter("user_id=5").first().lag_ms == 3600000
result = {
    "test": "window_boundaries",
    "passed": True,
    "cases": [
        "same_time_excluded",
        "24h_inclusive",
        "7d_inclusive",
        "outside_window",
        "different_author",
        "different_user",
        "first_subsequent_view",
        "censoring",
        "zero_denominator",
    ],
}
Path("/opt/project/manifests/window-tests.json").write_text(
    json.dumps(result, indent=2)
)
print(json.dumps(result), flush=True)
matched.unpersist()
s.stop()
