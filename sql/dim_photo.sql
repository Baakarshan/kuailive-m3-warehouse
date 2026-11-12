CREATE TABLE spark_catalog.klm3_dev_dim.dim_photo (
  author_id BIGINT,
  photo_id BIGINT,
  duration_ms BIGINT,
  display_type INT,
  cover_title STRING,
  video_texts STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/dim/dim_photo/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
