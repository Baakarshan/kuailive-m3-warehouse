CREATE TABLE spark_catalog.klm3_dev_dim.dim_author (
  author_id BIGINT,
  is_photo_author INT,
  is_live_author INT,
  gender STRING,
  age_segment STRING,
  fans_user_num STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/dim/dim_author/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
