CREATE TABLE spark_catalog.klm3_full_ods.ods_live_room_set (
  live_id STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/live_room_set'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
