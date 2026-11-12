"""KuaiLive-M3 离线分层加工入口。业务统计使用 Spark SQL，原始记录位置由流式接入程序生成。"""

import argparse
import datetime
import json
import sys
import time
import uuid
from pathlib import Path
from zoneinfo import ZoneInfo

from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

sys.path.insert(0, "/opt/project/src")
from warehouse.metrics import followup_frames

R = Path("/opt/project")
REV = json.loads((R / "config/source-manifest.json").read_text())["revision"]
CONTRACT = json.loads((R / "config/table-contracts.json").read_text())
DESCRIPTIONS = json.loads((R / "config/field-descriptions.json").read_text())
p = argparse.ArgumentParser()
p.add_argument("--profile", choices=["dev", "full"], default="dev")
p.add_argument(
    "--stage",
    choices=[
        "ingest",
        "profile",
        "model",
        "dwd",
        "dws",
        "ads",
        "validate",
        "publish",
        "all",
        "refresh",
        "quantiles",
    ],
    default="all",
)
p.add_argument("--start-date")
p.add_argument("--end-date")
a = p.parse_args()
RUN = (
    datetime.datetime.now(datetime.UTC).strftime("%Y%m%dT%H%M%SZ")
    + "-"
    + uuid.uuid4().hex[:6]
)
started = time.time()
quality = []
s = (
    SparkSession.builder.appName(f"KuaiLive-M3 {a.profile} {a.stage}")
    .enableHiveSupport()
    .getOrCreate()
)
s.sparkContext.setLogLevel("WARN")
s.conf.set("spark.sql.session.timeZone", "Asia/Shanghai")
s.conf.set("spark.sql.ansi.enabled", "false")
ROOT = f"hdfs://namenode:8020/warehouse/kuailive_m3/{a.profile}"
PRE = f"klm3_{a.profile}_"
counts = {}
for layer in ["ods", "dim", "dwd", "dws", "ads"]:
    s.sql(f"CREATE DATABASE IF NOT EXISTS {PRE}{layer}")


def layer_of(name):
    return "dim" if name.startswith("bridge_") else name.split("_")[0]


def ident(name):
    return PRE + layer_of(name) + "." + name


def read(name):
    return s.table(ident(name))


def source(name):
    return s.read.parquet(f"hdfs://namenode:8020/warehouse/kuailive_m3/ods/{name}")


def check(rule, actual, expected, table, blocking=True):
    ok = actual == expected
    quality.append(
        {
            "run_id": RUN,
            "table_name": table,
            "rule": rule,
            "actual": str(actual),
            "expected": str(expected),
            "passed": ok,
            "blocking": blocking,
        }
    )
    print("CHECK", table, rule, actual, expected, flush=True)
    if blocking and not ok:
        raise ValueError(f"{table} {rule}: {actual} != {expected}")


def save(df, name, partition=None):
    # 每个结果写到新路径，检查成功后再切换该表；完整页面发布另由 manifest 控制。
    path = f"{ROOT}/{layer_of(name)}/{name}/versions/{RUN}"
    if (
        partition == "event_date"
        and name.startswith("dwd_")
        and a.start_date
        and a.end_date
        and s.catalog.tableExists(ident(name))
    ):
        previous = read(name).filter(
            ~F.col("event_date").between(a.start_date, a.end_date)
        )
        # 先物化新分区，切断缓存与自适应查询在新旧分区合并时的执行依赖。
        selected_path = path + "_selected"
        df.write.mode("errorifexists").parquet(selected_path)
        replacement = s.read.parquet(selected_path)
        df = previous.unionByName(replacement, allowMissingColumns=True)
    df = df.persist()
    n = df.count()
    counts[name] = n
    write_df = (
        df.repartition(96, F.col(partition))
        if partition
        else (df.coalesce(1) if n < 100000 else df)
    )
    w = (
        write_df.write.mode("errorifexists")
        .option("compression", "snappy")
        .option("maxRecordsPerFile", 1000000)
    )
    if partition:
        w = w.partitionBy(partition)
    w.parquet(path)
    check("written_rows", s.read.parquet(path).count(), n, name)
    descriptions = {
        **DESCRIPTIONS,
        **{field["name"]: field["description"] for field in CONTRACT.get(name, [])},
    }
    cols = ", ".join(
        f"`{f.name}` {f.dataType.simpleString()} COMMENT '{descriptions.get(f.name, f.name).replace(chr(39), chr(39) + chr(39))}'"
        for f in df.schema.fields
        if f.name != partition
    )
    target = ident(name)
    temporary = target + "_stage_" + RUN.replace("-", "_")
    backup = target + "_previous_" + RUN.replace("-", "_")
    if partition:
        typ = df.schema[partition].dataType.simpleString()
        s.sql(
            f"CREATE TABLE {temporary} ({cols}) USING PARQUET PARTITIONED BY (`{partition}` {typ}) LOCATION '{path}'"
        )
        s.sql(f"MSCK REPAIR TABLE {temporary}")
    else:
        s.sql(f"CREATE TABLE {temporary} ({cols}) USING PARQUET LOCATION '{path}'")
    exists = s.catalog.tableExists(target)
    if exists:
        s.sql(f"ALTER TABLE {target} RENAME TO {backup}")
    try:
        s.sql(f"ALTER TABLE {temporary} RENAME TO {target}")
    except Exception:
        if exists:
            s.sql(f"ALTER TABLE {backup} RENAME TO {target}")
        raise
    if exists:
        s.sql(f"DROP TABLE {backup}")
    (R / "sql" / f"{name}.sql").write_text(
        s.sql(f"SHOW CREATE TABLE {ident(name)}").first()[0] + ";\n"
    )
    df.unpersist()
    print("TABLE", name, n, path, flush=True)
    return path


def common(df):
    for k, v in [("ingest_batch", REV[:12]), ("run_id", RUN), ("rule_version", "v1")]:
        df = df.withColumn(k, F.lit(v))
    return (
        df.withColumn("ingest_ts", F.current_timestamp())
        .withColumn("quality_flags", F.array().cast("array<string>"))
        .withColumn("is_duplicate_candidate", F.lit(False))
    )


def project_contract(df, name):
    for field in CONTRACT.get(name, []):
        k, t = field["name"], field["type"]
        if k not in df.columns:
            df = df.withColumn(k, F.lit(None).cast(t))
        else:
            df = df.withColumn(k, F.col(k).cast(t))
    return df


def selected(df):
    if a.profile == "dev" and "user_id" in df.columns:
        return df.join(read("dim_user").select("user_id"), ["user_id"], "left_semi")
    return df


def utc_time(df, column):
    typ = df.schema[column].dataType.simpleString()
    if typ == "timestamp":
        return df
    if typ == "timestamp_ntz":
        return df.withColumn(
            column,
            F.convert_timezone(
                F.lit("UTC"), F.lit("Asia/Shanghai"), F.col(column)
            ).cast("timestamp"),
        )
    return df.withColumn(
        column, F.to_timestamp(F.concat(F.col(column).cast("string"), F.lit("Z")))
    )


def normalize_ids(df):
    for k in ["user_id", "author_id", "photo_id", "live_id", "live_stream_id"]:
        if k in df.columns:
            df = df.withColumn(k, F.col(k).cast("long"))
    if "live_stream_id" in df.columns:
        df = df.withColumnRenamed("live_stream_id", "live_id")
    return df


def profile_sources():
    output = {}
    for f in json.loads((R / "config/source-manifest.json").read_text())["files"]:
        name = Path(f["path"]).stem
        df = source(name)
        df.createOrReplaceTempView("profile_source")
        ods_table = PRE + "ods.ods_" + name
        location = f"hdfs://namenode:8020/warehouse/kuailive_m3/ods/{name}"
        s.sql(
            f"CREATE TABLE IF NOT EXISTS {ods_table} USING PARQUET LOCATION '{location}'"
        )
        output[name] = {"rows": df.count(), "schema": df.schema.jsonValue()}
        if name == "user_id_set":
            check(
                "unique_source_user",
                df.count(),
                df.select("user_id").distinct().count(),
                name,
            )
        if name == "photo_interaction":
            output[name]["date_fields"] = [
                c for c in df.columns if c in ["p_date", "date", "event_date"]
            ]
        check(
            "ods_source_count",
            output[name]["rows"],
            json.loads((R / "data/staging/ods" / name / "_manifest.json").read_text())[
                "rows"
            ],
            ods_table,
        )
        for c in [
            "is_complete_play",
            "like_status_type",
            "is_auto_play",
            "is_share_success",
        ]:
            if c in df.columns:
                output[name][c] = [r.asDict() for r in df.groupBy(c).count().collect()]
        print("PROFILE", name, output[name]["rows"], flush=True)
    live = utc_time(
        source("live_interaction").withColumnRenamed(
            "live_play_start_timestamp", "start_ts"
        ),
        "start_ts",
    )
    mismatch = live.filter(
        F.col("start_ts").isNull()
        | F.col("p_date").isNull()
        | (F.date_format("start_ts", "yyyyMMdd") != F.col("p_date").cast("string"))
    ).count()
    check("UTC_to_Shanghai_partition_matches", mismatch, 0, "live_interaction")
    photo = (
        source("photo_play")
        .withColumnRenamed("enter_timestamp", "enter_ts")
        .withColumnRenamed("leave_timestamp", "leave_ts")
    )
    photo = utc_time(utc_time(photo, "enter_ts"), "leave_ts")
    for domain, detail, time_col in [
        ("live", live, "start_ts"),
        ("photo", photo, "enter_ts"),
    ]:
        dates = detail.select(F.to_date(time_col).alias("business_date"))
        coverage = dates.agg(
            F.min("business_date").alias("start"), F.max("business_date").alias("end")
        ).first()
        outside = dates.filter(
            F.col("business_date").isNull()
            | ~F.col("business_date").between("2026-03-04", "2026-03-31")
        ).count()
        valid_coverage = (
            dates.filter(F.col("business_date").between("2026-03-04", "2026-03-31"))
            .agg(
                F.min("business_date").alias("start"),
                F.max("business_date").alias("end"),
            )
            .first()
        )
        check("coverage_start", str(valid_coverage.start), "2026-03-04", domain)
        check("coverage_end", str(valid_coverage.end), "2026-03-31", domain)
        output[domain + "_coverage"] = {
            "raw_start": str(coverage.start),
            "raw_end": str(coverage.end),
            "outside_or_missing_date": outside,
            "analysis_start": str(valid_coverage.start),
            "analysis_end": str(valid_coverage.end),
        }
    output["source_revision"] = REV
    output["time_config"] = {
        "naive_source_timezone": "UTC",
        "business_timezone": "Asia/Shanghai",
        "full_partition_mismatch": mismatch,
        "coverage_start": "2026-03-04",
        "coverage_end_exclusive": "2026-04-01",
    }
    (R / "manifests/source-profiles.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2)
    )


def dimensions():
    users = normalize_ids(source("user_id_set")).select("user_id").dropDuplicates()
    if a.profile == "dev":
        users = users.filter(
            F.pmod(F.xxhash64(F.col("user_id").cast("string")), F.lit(100)) < 10
        )
    save(users, "dim_user")
    authors = project_contract(normalize_ids(source("author_profile")), "dim_author")
    check(
        "unique_author",
        authors.count(),
        authors.select("author_id").distinct().count(),
        "dim_author",
    )
    save(authors, "dim_author")
    photos = normalize_ids(source("photo_meta")).withColumnRenamed(
        "duration", "duration_ms"
    )
    check(
        "unique_photo",
        photos.count(),
        photos.select("photo_id").distinct().count(),
        "dim_photo",
    )
    save(project_contract(photos, "dim_photo"), "dim_photo")
    rooms = (
        normalize_ids(source("live_room_meta"))
        .withColumnRenamed("start_timestamp", "start_ts")
        .withColumnRenamed("end_timestamp", "end_ts")
        .withColumnRenamed("live_duration", "live_duration_ms")
    )
    rooms = utc_time(utc_time(rooms, "start_ts"), "end_ts").withColumn(
        "room_key",
        F.sha2(
            F.concat_ws("|", F.col("live_id"), F.col("author_id"), F.col("start_ts")),
            256,
        ),
    )
    check(
        "unique_room_key",
        rooms.count(),
        rooms.select("room_key").distinct().count(),
        "dim_live_room",
    )
    save(project_contract(rooms, "dim_live_room"), "dim_live_room")
    tags = normalize_ids(source("photo_tag"))
    for i, old in enumerate(
        [
            "first_level_category_name",
            "second_level_category_name",
            "third_level_category_name",
            "fourth_level_category_name",
        ],
        1,
    ):
        tags = tags.withColumnRenamed(old, f"level_{i}").withColumn(
            f"level_{i}", F.coalesce(F.col(f"level_{i}"), F.lit("未知"))
        )
    tags = tags.withColumn(
        "category_key",
        F.sha2(F.to_json(F.struct(*[f"level_{i}" for i in range(1, 5)])), 256),
    )
    save(
        tags.select("category_key", *[f"level_{i}" for i in range(1, 5)]).distinct(),
        "dim_category",
    )
    save(tags.select("photo_id", "category_key").distinct(), "bridge_photo_category")
    dates = s.sql(
        "SELECT explode(sequence(DATE '2026-03-04',DATE '2026-03-31',INTERVAL 1 DAY)) event_date"
    )
    dates = dates.selectExpr(
        "*",
        "year(event_date) year",
        "month(event_date) month",
        "day(event_date) day",
        "weekday(event_date)+1 weekday",
        "CAST(date_trunc('week',event_date) AS DATE) week_start",
        "weekday(event_date)>=5 is_weekend",
    )
    save(dates, "dim_date")


def facts():
    time_config = json.loads((R / "manifests/source-profiles.json").read_text())[
        "time_config"
    ]
    assert time_config["full_partition_mismatch"] == 0
    specs = [
        (
            "photo_play",
            "dwd_photo_play",
            {"enter_timestamp": "enter_ts", "leave_timestamp": "leave_ts"},
            "enter_ts",
            "leave_ts",
        ),
        (
            "live_interaction",
            "dwd_live_view",
            {
                "live_play_start_timestamp": "start_ts",
                "live_play_end_timestamp": "end_ts",
                "p_date": "source_p_date",
                "play_duration": "play_duration_ms",
            },
            "start_ts",
            "end_ts",
        ),
        (
            "live_show",
            "dwd_live_exposure",
            {"show_timestamp": "show_ts"},
            "show_ts",
            None,
        ),
        ("live_like", "dwd_live_like", {"like_timestamp": "like_ts"}, "like_ts", None),
        (
            "live_comment",
            "dwd_live_comment",
            {"content": "comment_content"},
            "comment_ts",
            None,
        ),
        (
            "live_share",
            "dwd_live_share",
            {"share_timestamp": "share_ts"},
            "share_ts",
            None,
        ),
        (
            "live_questionnaire",
            "dwd_live_questionnaire",
            {
                "select_option": "select_option_raw",
                "second_select_option": "second_select_option_raw",
            },
            None,
            None,
        ),
        (
            "photo_interaction",
            "dwd_photo_interaction_source",
            {"comment_stay_duration": "comment_stay_duration_ms"},
            None,
            None,
        ),
    ]
    rooms = read("dim_live_room")
    rc = rooms.groupBy("live_id").count()
    unique = rooms.join(rc.filter("count=1").select("live_id"), "live_id")
    author_by_live = (
        rooms.groupBy("live_id")
        .agg(
            F.countDistinct("author_id").alias("_n"),
            F.first("author_id").alias("author_id"),
        )
        .filter("_n=1")
        .drop("_n")
    )
    for src, name, renames, start, end in specs:
        df = selected(normalize_ids(source(src)))
        for old, new in renames.items():
            df = df.withColumnRenamed(old, new)
        for field in CONTRACT.get(name, []):
            if field["name"] in df.columns and field["type"] in [
                "BIGINT",
                "INT",
                "DOUBLE",
            ]:
                df = df.withColumn(
                    field["name"], F.col(field["name"]).cast(field["type"])
                )
        if start:
            if src == "live_comment":
                df = df.withColumn(
                    "comment_ts", F.timestamp_millis(F.col("comment_ts").cast("long"))
                )
            else:
                df = utc_time(df, start)
            df = df.withColumn("event_date", F.to_date(start)).withColumn(
                "event_hour", F.hour(start)
            )
        if end:
            df = utc_time(df, end)
        if src == "photo_play":
            df = df.withColumn(
                "watch_ms", F.unix_millis("leave_ts") - F.unix_millis("enter_ts")
            )
        if src == "live_interaction":
            df = df.withColumn(
                "elapsed_ms", F.unix_millis("end_ts") - F.unix_millis("start_ts")
            )
            # 以直播编号和观看开始时刻匹配分段元数据，冲突保留为关联标记。
            rr = rooms.select(
                F.col("live_id").alias("r_live_id"),
                F.col("author_id").alias("r_author_id"),
                "room_key",
                F.col("start_ts").alias("r_start"),
                F.col("end_ts").alias("r_end"),
            )
            candidates = df.alias("v").join(
                rr,
                (F.col("v.live_id") == F.col("r_live_id"))
                & (F.col("v.author_id") == F.col("r_author_id"))
                & (F.col("v.start_ts") >= F.col("r_start"))
                & (F.col("r_end").isNull() | (F.col("v.start_ts") < F.col("r_end"))),
                "left",
            )
            window = Window.partitionBy("source_record_id")
            candidates = candidates.withColumn(
                "_matches", F.count("room_key").over(window)
            ).withColumn("_rn", F.row_number().over(window.orderBy("room_key")))
            df = (
                candidates.filter("_rn=1")
                .withColumn(
                    "room_key", F.when(F.col("_matches") == 1, F.col("room_key"))
                )
                .withColumn(
                    "room_link_status",
                    F.when(F.col("_matches") == 1, "matched")
                    .when(F.col("_matches") > 1, "ambiguous")
                    .otherwise("unmatched"),
                )
                .drop("r_live_id", "r_author_id", "r_start", "r_end", "_rn", "_matches")
            )
        if src == "live_like":
            df = df.join(author_by_live, "live_id", "left")
        if src == "live_questionnaire":
            df = df.withColumn(
                "select_options",
                F.split(F.regexp_replace("select_option_raw", r"[\[\]\"\s]", ""), ","),
            )
            df = df.withColumn(
                "second_select_options",
                F.split(
                    F.regexp_replace("second_select_option_raw", r"[\[\]\"\s]", ""), ","
                ),
            )
            df = df.withColumn(
                "response_status",
                F.when(F.col("select_option_raw").isNotNull(), "answered").otherwise(
                    "empty"
                ),
            )
            df = (
                df.join(
                    unique.select("live_id", F.col("author_id").alias("_author")),
                    "live_id",
                    "left",
                )
                .withColumn(
                    "link_status",
                    F.when(F.col("author_id") == F.col("_author"), "matched").otherwise(
                        "unmatched_or_ambiguous"
                    ),
                )
                .drop("_author")
            )
        if start and a.start_date and a.end_date:
            df = df.filter(F.col("event_date").between(a.start_date, a.end_date))
        payload = [c for c in df.columns if not c.startswith("source_")]
        df = df.withColumn(
            "_payload_hash",
            F.sha2(F.to_json(F.struct(*[F.col(c) for c in sorted(payload)])), 256),
        )
        df = df.withColumn(
            "_duplicate", F.count("*").over(Window.partitionBy("_payload_hash")) > 1
        )
        df = (
            common(df)
            .withColumn("is_duplicate_candidate", F.col("_duplicate"))
            .drop("_duplicate", "_payload_hash")
        )
        if "room_link_status" in df.columns:
            df = df.withColumn(
                "quality_flags",
                F.when(
                    F.col("room_link_status") != "matched",
                    F.array(F.concat(F.lit("room_"), F.col("room_link_status"))),
                ).otherwise(F.array().cast("array<string>")),
            )
        df = project_contract(df, name)
        reasons = [F.when(F.col("user_id").isNull(), "missing_user")]
        for key in ["photo_id"] if src.startswith("photo_") else ["live_id"]:
            reasons.append(F.when(F.col(key).isNull(), "missing_" + key))
        if start:
            reasons.append(F.when(F.col(start).isNull(), "invalid_start"))
            reasons.append(
                F.when(
                    ~F.to_date(start).between("2026-03-04", "2026-03-31"),
                    "outside_analysis_dates",
                )
            )
        if src == "live_interaction":
            reasons.append(
                F.when(F.col("play_duration_ms").isNull(), "missing_watch_duration")
            )
        if end:
            reasons.extend(
                [
                    F.when(F.col(end).isNull(), "invalid_end"),
                    F.when(F.col(end) < F.col(start), "end_before_start"),
                    F.when(
                        F.col(end) > F.to_timestamp(F.lit("2026-04-01T00:00:00+08:00")),
                        "end_after_observation",
                    ),
                ]
            )
        for c in df.columns:
            if c.endswith(("_cnt", "_ms", "_num")):
                reasons.append(F.when(F.col(c) < 0, "negative_" + c))
        bad = F.filter(F.array(*reasons), lambda x: x.isNotNull())
        df = df.withColumn("_errors", bad).persist()
        n = df.count()
        good = df.filter(F.size("_errors") == 0).drop("_errors")
        err = df.filter(F.size("_errors") > 0)
        ng = good.count()
        ne = err.count()
        duplicate_count = df.filter("is_duplicate_candidate").count()
        quality.append(
            {
                "run_id": RUN,
                "table_name": name,
                "rule": "duplicate_candidates_retained",
                "actual": str(duplicate_count),
                "expected": "reported",
                "passed": True,
                "blocking": False,
            }
        )
        scoped = start and a.start_date and a.end_date
        suffix = "_selected_dates" if scoped else ""
        # 日期重跑的检查单独命名，完整来源的清洗记录继续保留。
        quality[-1]["rule"] += suffix
        check("source_balance" + suffix, ng + ne, n, name)
        if ne:
            err.write.mode("overwrite").parquet(f"{ROOT}/quality/{RUN}/{name}")
        quality.append(
            {
                "run_id": RUN,
                "table_name": name,
                "rule": "quarantined_rows" + suffix,
                "actual": str(ne),
                "expected": "reported",
                "passed": True,
                "blocking": False,
            }
        )
        save(good, name, "event_date" if start else "ingest_batch")
        df.unpersist()


def watch():
    photo = read("dwd_photo_play")
    live = read("dwd_live_view")
    cnt = [
        "like_cnt",
        "comment_cnt",
        "send_gift_cnt",
        "follow_author_cnt",
        "cancel_follow_author_cnt",
        "share_cnt",
        "report_live_cnt",
    ]
    valid = F.lit(True)
    inter = F.lit(False)
    for c in cnt:
        valid = valid & F.col(c).isNotNull()
        inter = inter | (F.coalesce(F.col(c), F.lit(0)) > 0)
    pp = photo.select(
        "source_record_id",
        "user_id",
        "author_id",
        "photo_id",
        F.lit(None).cast("string").alias("room_key"),
        "event_date",
        "event_hour",
        F.col("enter_ts").alias("start_ts"),
        F.col("leave_ts").alias("end_ts"),
        "watch_ms",
        F.lit("photo").alias("domain"),
        F.when(F.col("is_complete_play") == 1, 1)
        .otherwise(0)
        .alias("complete_play_count"),
        F.when(F.col("is_complete_play").isin(0, 1), 1)
        .otherwise(0)
        .alias("complete_flag_count"),
        F.lit(0).alias("interaction_view_count"),
        F.lit(0).alias("interaction_valid_view_count"),
    )
    ll = live.select(
        "source_record_id",
        "user_id",
        "author_id",
        F.lit(None).cast("long").alias("photo_id"),
        "room_key",
        "event_date",
        "event_hour",
        "start_ts",
        "end_ts",
        F.col("play_duration_ms").alias("watch_ms"),
        F.lit("live").alias("domain"),
        F.lit(0).alias("complete_play_count"),
        F.lit(0).alias("complete_flag_count"),
        F.when(valid & inter, 1).otherwise(0).alias("interaction_view_count"),
        F.when(valid, 1).otherwise(0).alias("interaction_valid_view_count"),
    )
    return pp.unionByName(ll)


def aggregate(df, keys):
    return df.groupBy(*keys).agg(
        F.count("*").alias("view_count"),
        F.countDistinct("user_id").alias("viewer_count"),
        F.sum("watch_ms").alias("watch_ms"),
        *[
            F.sum(c).alias(c)
            for c in [
                "complete_play_count",
                "complete_flag_count",
                "interaction_view_count",
                "interaction_valid_view_count",
            ]
        ],
    )


def daily():
    w = watch().withColumnRenamed("event_date", "stat_date").persist()
    for name, keys in [
        ("dws_domain_day", ["stat_date", "domain"]),
        ("dws_user_domain_day", ["stat_date", "domain", "user_id"]),
        ("dws_author_domain_day", ["stat_date", "domain", "author_id"]),
    ]:
        save(aggregate(w, keys), name, "stat_date")
    save(
        aggregate(w.filter("domain='photo'"), ["stat_date", "photo_id"]),
        "dws_photo_day",
        "stat_date",
    )
    save(
        aggregate(w.filter("domain='live'"), ["stat_date", "room_key"]),
        "dws_live_room_day",
        "stat_date",
    )
    bridge = read("bridge_photo_category")
    mapped = (
        w.filter("domain='photo'")
        .join(bridge, "photo_id", "inner")
        .dropDuplicates(["source_record_id", "category_key"])
    )
    save(
        aggregate(mapped, ["stat_date", "category_key"]),
        "dws_category_day",
        "stat_date",
    )
    w.unpersist()


def with_periods(w):
    # 每条观看展开为日、自然周、完整区间三个周期，再按周期去重。
    bounds = w.agg(
        F.min("event_date").alias("lo"), F.max("event_date").alias("hi")
    ).first()
    week_lo = F.greatest(
        F.to_date(F.date_trunc("week", "event_date")), F.lit(bounds.lo)
    )
    week_hi = F.least(
        F.date_add(F.to_date(F.date_trunc("week", "event_date")), 6), F.lit(bounds.hi)
    )
    return w.withColumn(
        "period_id",
        F.explode(
            F.array(
                F.concat_ws(
                    ":", F.lit("day"), F.col("event_date"), F.col("event_date")
                ),
                F.concat_ws(":", F.lit("week"), week_lo, week_hi),
                F.lit(f"all:{bounds.lo}:{bounds.hi}"),
            )
        ),
    )


def save_quantiles(periods):
    save(
        periods.groupBy("period_id", "domain").agg(
            F.expr("percentile(watch_ms,array(0.5,0.9,0.99))").alias("quantiles_ms")
        ),
        "ads_watch_quantiles",
    )


def ads():
    w = watch().persist()
    w.createOrReplaceTempView("watch_detail")
    save(read("dws_domain_day"), "ads_overview_day", "stat_date")
    hourly = aggregate(w, ["event_date", "event_hour", "domain"])
    grid = (
        read("dim_date")
        .select("event_date")
        .crossJoin(s.range(24).select(F.col("id").cast("int").alias("event_hour")))
        .crossJoin(s.createDataFrame([("photo",), ("live",)], ["domain"]))
    )
    hourly = grid.join(hourly, ["event_date", "event_hour", "domain"], "left").fillna(0)
    save(hourly, "ads_hourly_activity", "event_date")
    periods = with_periods(w).persist()
    creators = aggregate(periods, ["period_id", "domain", "author_id"])
    save(creators, "ads_creator_rank")
    tagged = (
        periods.filter("domain='photo'")
        .join(read("bridge_photo_category"), "photo_id")
        .join(read("dim_category"), "category_key")
    )
    paths = [
        F.struct(
            F.lit(level).alias("level"),
            F.concat_ws(
                " / ", *[F.col(f"level_{i}") for i in range(1, level + 1)]
            ).alias("category_path"),
        )
        for level in range(1, 5)
    ]
    category_views = (
        tagged.withColumn("_category", F.explode(F.array(*paths)))
        .withColumn("level", F.col("_category.level"))
        .withColumn("category_path", F.col("_category.category_path"))
        .drop("_category")
        .dropDuplicates(["source_record_id", "period_id", "level", "category_path"])
    )
    save(
        aggregate(category_views, ["period_id", "level", "category_path"]),
        "ads_category_rank",
    )
    overlaps = []
    for entity in ["user_id", "author_id"]:
        e = (
            periods.select("period_id", "domain", entity)
            .filter(F.col(entity).isNotNull())
            .distinct()
            .groupBy("period_id", entity)
            .agg(F.collect_set("domain").alias("domains"))
        )
        overlaps.append(
            e.groupBy("period_id")
            .agg(
                F.sum(F.when(F.array_contains("domains", "photo"), 1).otherwise(0))
                .cast("long")
                .alias("photo_count"),
                F.sum(F.when(F.array_contains("domains", "live"), 1).otherwise(0))
                .cast("long")
                .alias("live_count"),
                F.sum(F.when(F.size("domains") == 2, 1).otherwise(0))
                .cast("long")
                .alias("intersection_count"),
                F.count("*").alias("union_count"),
            )
            .withColumn("entity", F.lit(entity))
        )
    save(overlaps[0].unionByName(overlaps[1]), "ads_cross_domain_period")
    # 时长分布与分位数使用同一观看明细，每次观看只落入一个区间。
    b = periods.withColumn(
        "bucket",
        F.when(F.col("watch_ms") < 10000, "01 0–10秒")
        .when(F.col("watch_ms") < 60000, "02 10–60秒")
        .when(F.col("watch_ms") < 300000, "03 1–5分钟")
        .when(F.col("watch_ms") < 1800000, "04 5–30分钟")
        .otherwise("05 30分钟以上"),
    )
    save(
        b.groupBy("period_id", "domain", "bucket").agg(
            F.count("*").alias("view_count")
        ),
        "ads_watch_distribution",
    )
    save_quantiles(periods)
    periods.unpersist()
    # 起点日期由短视频结束时刻确定；直播按同一用户和创作者匹配。
    anchor = (
        w.filter("domain='photo' AND watch_ms>0 AND author_id IS NOT NULL")
        .withColumn("anchor_date", F.to_date("end_ts"))
        .groupBy("user_id", "author_id", "anchor_date")
        .agg(F.min("end_ts").alias("anchor_ts"))
    )
    lv = w.filter("domain='live' AND watch_ms>0 AND author_id IS NOT NULL").select(
        "user_id", "author_id", F.col("start_ts").alias("live_ts")
    )
    end = datetime.datetime(
        2026, 4, 1, tzinfo=ZoneInfo("Asia/Shanghai")
    )  # 经来源覆盖检查后固定为公开区间右开端点。
    totals, hist, matched = followup_frames(anchor, lv, end)
    save(totals, "ads_cross_domain_followup_day", "anchor_date")
    save(hist, "ads_followup_lag_hist", "anchor_date")
    matched.unpersist()
    w.unpersist()


def validate():
    for name, key, dim in [
        ("dwd_photo_play", "photo_id", "dim_photo"),
        ("dwd_photo_play", "author_id", "dim_author"),
        ("dwd_live_view", "author_id", "dim_author"),
        ("dwd_live_view", "live_id", "dim_live_room"),
    ]:
        detail = read(name)
        unmatched = detail.join(
            read(dim).select(key).distinct(), [key], "left_anti"
        ).count()
        check("unmatched_" + key, unmatched, 0, name, blocking=False)
    for domain, name in [("photo", "dwd_photo_play"), ("live", "dwd_live_view")]:
        actual = (
            read("dws_domain_day")
            .filter(F.col("domain") == domain)
            .agg(F.sum("view_count"))
            .first()[0]
        )
        check("daily_record_balance", actual, read(name).count(), name)
        field = "watch_ms" if domain == "photo" else "play_duration_ms"
        expected = read(name).agg(F.sum(field)).first()[0]
        actual = (
            read("dws_domain_day")
            .filter(F.col("domain") == domain)
            .agg(F.sum("watch_ms"))
            .first()[0]
        )
        check("daily_duration_balance", actual, expected, name)
    for domain, detail_name, summaries in [
        (
            "photo",
            "dwd_photo_play",
            ["dws_user_domain_day", "dws_author_domain_day", "dws_photo_day"],
        ),
        (
            "live",
            "dwd_live_view",
            ["dws_user_domain_day", "dws_author_domain_day", "dws_live_room_day"],
        ),
    ]:
        expected = read(detail_name).count()
        for summary in summaries:
            data = read(summary)
            if "domain" in data.columns:
                data = data.filter(F.col("domain") == domain)
            check(
                "record_balance_" + domain,
                data.agg(F.sum("view_count")).first()[0],
                expected,
                summary,
            )
        hourly = read("ads_hourly_activity").filter(F.col("domain") == domain)
        check(
            "hourly_record_balance",
            hourly.agg(F.sum("view_count")).first()[0],
            expected,
            detail_name,
        )
        dist = read("ads_watch_distribution").filter(
            (F.col("domain") == domain) & F.col("period_id").startswith("all:")
        )
        check(
            "duration_bucket_balance",
            dist.agg(F.sum("view_count")).first()[0],
            expected,
            detail_name,
        )
    for name in [
        "dwd_photo_play",
        "dwd_live_view",
        "dwd_live_exposure",
        "dwd_live_like",
        "dwd_live_comment",
        "dwd_live_share",
        "dwd_live_questionnaire",
        "dwd_photo_interaction_source",
    ]:
        stats = (
            read(name)
            .agg(
                F.count("*").alias("rows"),
                F.countDistinct("source_record_id").alias("unique_rows"),
            )
            .first()
        )
        check("unique_source_record_id", stats.unique_rows, stats.rows, name)
    check(
        "hourly_calendar_coverage",
        read("ads_hourly_activity").count(),
        28 * 24 * 2,
        "ads_hourly_activity",
    )
    d = read("ads_cross_domain_followup_day")
    check(
        "valid_window_counts",
        d.filter(
            "matched_anchor_count>eligible_anchor_count OR eligible_anchor_count<0 OR censored_anchor_count<0"
        ).count(),
        0,
        "ads_cross_domain_followup_day",
    )

    histogram = (
        read("ads_followup_lag_hist")
        .groupBy("anchor_date", "window_hours")
        .agg(F.sum("count").alias("hist_count"))
    )
    balance = d.join(histogram, ["anchor_date", "window_hours"], "left").fillna(
        {"hist_count": 0}
    )
    check(
        "lag_histogram_balance",
        balance.filter("matched_anchor_count != hist_count").count(),
        0,
        "ads_cross_domain_followup_day",
    )


def publish():
    failed_checks = (
        read("ads_quality_summary").filter("blocking AND NOT passed").count()
    )
    if failed_checks:
        raise ValueError(f"存在 {failed_checks} 项阻断检查失败")
    base = R / "data/publish" / a.profile / RUN
    base.mkdir(parents=True)
    names = [
        "ads_overview_day",
        "ads_hourly_activity",
        "ads_creator_rank",
        "ads_category_rank",
        "ads_cross_domain_period",
        "ads_cross_domain_followup_day",
        "ads_followup_lag_hist",
        "ads_quality_summary",
        "ads_watch_distribution",
        "ads_watch_quantiles",
        "dim_category",
    ]
    for name in names:
        df = read(name)
        if name == "ads_creator_rank":
            df = (
                df.withColumn(
                    "_rank",
                    F.row_number().over(
                        Window.partitionBy("period_id", "domain").orderBy(
                            F.desc("view_count"), F.asc("author_id")
                        )
                    ),
                )
                .filter("_rank<=5000")
                .drop("_rank")
            )
        df.toPandas().to_parquet(base / (name + ".parquet"), index=False)
    manifest = {
        "version": RUN,
        "profile": a.profile,
        "source_revision": REV,
        "tables": names,
        "created_at": datetime.datetime.now(datetime.UTC).isoformat(),
        "scope": "公开样本",
        "periods": ["day", "week", "all"],
    }
    (base / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2)
    )
    pointer = base.parent / "current.json"
    tmp = base.parent / ".current.tmp"
    tmp.write_text(json.dumps({"version": RUN}))
    tmp.replace(pointer)


success = False
try:
    if bool(a.start_date) != bool(a.end_date):
        raise ValueError("start-date 与 end-date 需同时提供")
    if a.start_date and a.start_date > a.end_date:
        raise ValueError("日期范围倒置")
    if a.stage in ["profile", "all"]:
        profile_sources()
    if a.stage in ["model", "all"]:
        dimensions()
    if a.stage in ["dwd", "all", "refresh"]:
        facts()
    if a.stage in ["dws", "all", "refresh"]:
        daily()
    if a.stage in ["ads", "all", "refresh"]:
        ads()
    if a.stage == "quantiles":
        save_quantiles(with_periods(watch()))
    if a.stage in ["validate", "publish", "all", "refresh"]:
        validate()
    if quality:
        current_quality = s.createDataFrame(quality)
        if s.catalog.tableExists(ident("ads_quality_summary")):
            previous_quality = read("ads_quality_summary").join(
                current_quality.select("table_name", "rule").distinct(),
                ["table_name", "rule"],
                "left_anti",
            )
            current_quality = previous_quality.unionByName(current_quality)
        save(current_quality, "ads_quality_summary")
    if a.stage in ["publish", "all", "refresh"]:
        publish()
    success = True
finally:
    (R / "manifests" / f"run-{RUN}.json").write_text(
        json.dumps(
            {
                "run_id": RUN,
                "profile": a.profile,
                "stage": a.stage,
                "start_date": a.start_date,
                "end_date": a.end_date,
                "success": success,
                "tables": counts,
                "quality": quality,
                "seconds": round(time.time() - started, 2),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    s.stop()
