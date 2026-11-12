CREATE TABLE spark_catalog.klm3_full_ods.ods_author_profile (
  author_id STRING,
  is_photo_author STRING,
  is_live_author STRING,
  gender STRING,
  age_segment STRING,
  fans_user_num STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/author_profile'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
