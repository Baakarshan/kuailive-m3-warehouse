CREATE TABLE spark_catalog.klm3_full_ods.ods_photo_meta (
  author_id BIGINT,
  photo_id BIGINT,
  duration DOUBLE,
  display_type BIGINT,
  cover_title STRING,
  video_texts STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/photo_meta'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
