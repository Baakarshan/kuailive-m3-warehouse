CREATE TABLE spark_catalog.klm3_full_ods.ods_live_room_meta (
  author_id BIGINT,
  live_id BIGINT,
  live_name STRING,
  start_timestamp TIMESTAMP_NTZ,
  end_timestamp TIMESTAMP_NTZ,
  live_duration DOUBLE,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/live_room_meta'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
