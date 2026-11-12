CREATE TABLE spark_catalog.klm3_full_ods.ods_photo_play (
  user_id BIGINT,
  photo_id BIGINT,
  author_id DOUBLE,
  enter_timestamp TIMESTAMP_NTZ,
  leave_timestamp TIMESTAMP_NTZ,
  enter_play_type STRING,
  is_complete_play BIGINT,
  like_status_type BIGINT,
  is_follow_before_play BIGINT,
  is_follow_after_play BIGINT,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/photo_play'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
