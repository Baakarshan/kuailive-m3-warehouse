CREATE TABLE spark_catalog.klm3_dev_dim.dim_category (
  category_key STRING,
  level_1 STRING,
  level_2 STRING,
  level_3 STRING,
  level_4 STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/dim/dim_category/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
