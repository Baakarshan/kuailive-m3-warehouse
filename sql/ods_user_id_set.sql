CREATE TABLE spark_catalog.klm3_full_ods.ods_user_id_set (
  user_id STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/user_id_set'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
