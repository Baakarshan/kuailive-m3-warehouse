CREATE TABLE spark_catalog.klm3_dev_dwd.dwd_live_comment (
  user_id BIGINT COMMENT '????',
  live_id BIGINT COMMENT '??????',
  author_id BIGINT COMMENT '????',
  comment_content STRING COMMENT '????',
  comment_ts TIMESTAMP COMMENT '????',
  source_record_id STRING COMMENT '??????',
  source_locator STRING COMMENT '??????',
  source_file STRING COMMENT '????',
  source_revision STRING COMMENT '????',
  event_hour INT COMMENT 'event_hour',
  ingest_batch STRING COMMENT '????',
  run_id STRING COMMENT '????',
  rule_version STRING COMMENT '??????',
  ingest_ts TIMESTAMP COMMENT '????',
  quality_flags ARRAY<STRING> COMMENT '??????',
  is_duplicate_candidate BOOLEAN COMMENT '??????',
  event_date DATE)
USING PARQUET
PARTITIONED BY (event_date)
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/dwd/dwd_live_comment/versions/20261112T063319Z-a468cb'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
