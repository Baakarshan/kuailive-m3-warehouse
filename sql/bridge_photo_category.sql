CREATE TABLE spark_catalog.klm3_dev_dim.bridge_photo_category (
  photo_id BIGINT,
  category_key STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/dim/bridge_photo_category/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
