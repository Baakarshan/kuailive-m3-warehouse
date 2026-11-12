CREATE TABLE spark_catalog.klm3_full_ods.ods_live_questionnaire (
  author_id STRING,
  live_stream_id STRING,
  user_id STRING,
  select_option STRING,
  second_select_option STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/live_questionnaire'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
