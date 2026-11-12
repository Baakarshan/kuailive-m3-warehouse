CREATE TABLE spark_catalog.klm3_full_dwd.dwd_live_questionnaire (
  live_id BIGINT COMMENT '??????',
  author_id BIGINT COMMENT '????',
  user_id BIGINT COMMENT '?????',
  select_option_raw STRING COMMENT '???????',
  second_select_option_raw STRING COMMENT '???????',
  source_record_id STRING COMMENT '??????',
  source_locator STRING COMMENT '??????',
  source_file STRING COMMENT '????',
  source_revision STRING COMMENT '????',
  select_options ARRAY<STRING> COMMENT '?????',
  second_select_options ARRAY<STRING> COMMENT '?????',
  response_status STRING COMMENT '??????',
  link_status STRING COMMENT '??????',
  run_id STRING COMMENT '????',
  rule_version STRING COMMENT '??????',
  ingest_ts TIMESTAMP COMMENT '????',
  quality_flags ARRAY<STRING> COMMENT '??????',
  is_duplicate_candidate BOOLEAN COMMENT '??????',
  ingest_batch STRING)
USING PARQUET
PARTITIONED BY (ingest_batch)
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dwd/dwd_live_questionnaire/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
