CREATE TABLE spark_catalog.klm3_full_ods.ods_live_share (
  user_id STRING,
  live_id STRING,
  author_id STRING,
  share_timestamp STRING,
  is_share_success STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/live_share'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
