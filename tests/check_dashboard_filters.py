"""将真实 ADS 与三种统计周期的页面指标、明细表逐项对照。"""

import json
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

R = Path(__file__).resolve().parents[1]
results = []
for profile in ["dev", "full"]:
    pointer = R / "data/publish" / profile / "current.json"
    if not pointer.exists():
        continue
    version = json.loads(pointer.read_text())["version"]
    base = pointer.parent / version
    overview = pd.read_parquet(base / "ads_overview_day.parquet")
    overview.stat_date = pd.to_datetime(overview.stat_date)
    overlap = pd.read_parquet(base / "ads_cross_domain_period.parquet")
    follow = pd.read_parquet(base / "ads_cross_domain_followup_day.parquet")
    follow.anchor_date = pd.to_datetime(follow.anchor_date)
    quantiles = pd.read_parquet(base / "ads_watch_quantiles.parquet")
    for kind in ["完整区间", "单日", "自然周"]:
        app = AppTest.from_file(str(R / "app/main.py"), default_timeout=60).run()
        app.sidebar.selectbox[0].set_value(profile).run()
        app.sidebar.selectbox[1].set_value(kind).run()
        # 最后一个日期覆盖观察不足与区间末端。
        prefix = {"完整区间": "all:", "单日": "day:", "自然周": "week:"}[kind]
        choices = sorted(p for p in overlap.period_id.unique() if p.startswith(prefix))
        app.sidebar.selectbox[2].set_value(choices[-1]).run()
        period = app.sidebar.selectbox[2].value
        _, lo, hi = period.split(":")
        data = overview[overview.stat_date.between(lo, hi)]
        users = overlap[
            (overlap.period_id == period) & (overlap.entity == "user_id")
        ].iloc[0]
        assert app.metric[0].value == f"{int(users.union_count):,}"
        assert app.metric[1].value == f"{int(data.view_count.sum()):,}"
        assert app.metric[2].value == f"{data.watch_ms.sum() / 3600000:,.1f}"
        app.sidebar.radio[0].set_value("用户行为").run()
        actual = app.dataframe[0].value
        expected = quantiles[quantiles.period_id == period]
        for _, row in expected.iterrows():
            name = "短视频" if row.domain == "photo" else "直播"
            values = (
                actual[actual["内容类型"] == name].iloc[0, 1:].to_numpy(dtype=float)
            )
            assert (values == row.quantiles_ms / 1000).all()
        app.sidebar.radio[0].set_value("跨域行为").run()
        counts = (
            follow[follow.anchor_date.between(lo, hi)]
            .groupby("window_hours")[["eligible_anchor_count", "matched_anchor_count"]]
            .sum()
        )
        for i, hours in enumerate([24, 168]):
            row = counts.loc[hours]
            expected_value = (
                f"{row.matched_anchor_count / row.eligible_anchor_count:.2%}"
                if row.eligible_anchor_count
                else "无可观察记录"
            )
            assert app.metric[8 + i].value == expected_value
        app.sidebar.radio[0].set_value("内容与创作者").run()
        for domain in ["photo", "live"]:
            next(s for s in app.selectbox if s.label == "内容类型").set_value(
                domain
            ).run()
            shown = app.dataframe[0].value
            expected = pd.read_parquet(base / "ads_creator_rank.parquet")
            expected = expected[
                (expected.period_id == period) & (expected.domain == domain)
            ]
            assert len(shown) == len(expected)
            assert shown["观看次数"].sum() == expected.view_count.sum()
        assert not app.exception, [e.message for e in app.exception]
        results.append(
            {"profile": profile, "version": version, "period": period, "passed": True}
        )
(R / "manifests/dashboard-filter-tests.json").write_text(
    json.dumps(results, ensure_ascii=False, indent=2)
)
print(json.dumps(results, ensure_ascii=False))
