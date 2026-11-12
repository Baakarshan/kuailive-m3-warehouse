CREATE TABLE spark_catalog.klm3_full_ods.ods_live_comment (
  live_stream_id STRING,
  user_id STRING,
  author_id STRING,
  content STRING,
  comment_ts STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/live_comment'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
