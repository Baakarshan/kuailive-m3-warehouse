"""跨域观察窗口。输入为有效观看生成的起点和有效直播开始时间。"""

from pyspark.sql import functions as F


def followup_frames(anchor, live, coverage_end):
    matched = (
        anchor.alias("a")
        .join(
            live.alias("l"),
            (F.col("a.user_id") == F.col("l.user_id"))
            & (F.col("a.author_id") == F.col("l.author_id"))
            & (F.col("l.live_ts") > F.col("a.anchor_ts"))
            & (F.col("l.live_ts") <= F.col("a.anchor_ts") + F.expr("INTERVAL 7 DAYS")),
            "left",
        )
        .groupBy("a.user_id", "a.author_id", "anchor_date", "anchor_ts")
        .agg(F.min("live_ts").alias("first_live_ts"))
        .withColumn(
            "lag_ms", F.unix_millis("first_live_ts") - F.unix_millis("anchor_ts")
        )
        .persist()
    )
    totals = []
    hist = []
    for hours in [24, 168]:
        m = matched.withColumn(
            "eligible",
            F.col("anchor_ts") + F.expr(f"INTERVAL {hours} HOURS")
            <= F.lit(coverage_end),
        ).withColumn(
            "matched",
            F.col("first_live_ts").isNotNull() & (F.col("lag_ms") <= hours * 3600000),
        )
        t = (
            m.groupBy("anchor_date")
            .agg(
                F.sum(F.col("eligible").cast("long")).alias("eligible_anchor_count"),
                F.sum((F.col("eligible") & F.col("matched")).cast("long")).alias(
                    "matched_anchor_count"
                ),
                F.sum((~F.col("eligible")).cast("long")).alias("censored_anchor_count"),
            )
            .withColumn("window_hours", F.lit(hours))
            .withColumn(
                "followup_ratio",
                F.when(
                    F.col("eligible_anchor_count") > 0,
                    F.col("matched_anchor_count") / F.col("eligible_anchor_count"),
                ),
            )
        )
        totals.append(t)
        h = (
            m.filter("eligible AND matched")
            .withColumn(
                "lag_bucket",
                F.when(F.col("lag_ms") <= 3600000, "0–1小时")
                .when(F.col("lag_ms") <= 21600000, "1–6小时")
                .when(F.col("lag_ms") <= 86400000, "6–24小时")
                .otherwise("1–7天"),
            )
            .groupBy("anchor_date", "lag_bucket")
            .count()
            .withColumn("window_hours", F.lit(hours))
        )
        hist.append(h)
    return totals[0].unionByName(totals[1]), hist[0].unionByName(hist[1]), matched
