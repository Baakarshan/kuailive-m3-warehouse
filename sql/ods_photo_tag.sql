CREATE TABLE spark_catalog.klm3_full_ods.ods_photo_tag (
  photo_id STRING,
  first_level_category_name STRING,
  second_level_category_name STRING,
  third_level_category_name STRING,
  fourth_level_category_name STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/photo_tag'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
