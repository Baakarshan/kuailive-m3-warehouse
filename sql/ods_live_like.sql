CREATE TABLE spark_catalog.klm3_full_ods.ods_live_like (
  user_id STRING,
  live_id STRING,
  like_timestamp STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/live_like'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
