CREATE TABLE spark_catalog.klm3_full_dwd.dwd_photo_interaction_source (
  user_id BIGINT COMMENT '????',
  photo_id BIGINT COMMENT '????',
  author_id BIGINT COMMENT '?????',
  show_cnt BIGINT COMMENT '????',
  complete_play_cnt BIGINT COMMENT '??????',
  play_progress DOUBLE COMMENT '??????',
  like_cnt BIGINT COMMENT '????',
  cancel_like_cnt BIGINT COMMENT '??????',
  direct_comment_cnt BIGINT COMMENT '??????',
  reply_comment_cnt BIGINT COMMENT '??????',
  comment_stay_duration_ms BIGINT COMMENT '???????',
  follow_cnt BIGINT COMMENT '????',
  cancel_follow_cnt BIGINT COMMENT '??????',
  share_cnt BIGINT COMMENT '??????',
  source_record_id STRING COMMENT '??????',
  source_locator STRING COMMENT '??????',
  source_file STRING COMMENT '????',
  source_revision STRING COMMENT '????',
  run_id STRING COMMENT '????',
  rule_version STRING COMMENT '??????',
  ingest_ts TIMESTAMP COMMENT '????',
  quality_flags ARRAY<STRING> COMMENT '??????',
  is_duplicate_candidate BOOLEAN COMMENT '??????',
  ingest_batch STRING)
USING PARQUET
PARTITIONED BY (ingest_batch)
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dwd/dwd_photo_interaction_source/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
