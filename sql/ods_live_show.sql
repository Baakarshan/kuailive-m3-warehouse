CREATE TABLE spark_catalog.klm3_full_ods.ods_live_show (
  live_id BIGINT,
  user_id BIGINT,
  author_id BIGINT,
  show_timestamp TIMESTAMP_NTZ,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/live_show'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
