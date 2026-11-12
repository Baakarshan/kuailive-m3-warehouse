CREATE TABLE spark_catalog.klm3_dev_ads.ads_quality_summary (
  actual STRING,
  blocking BOOLEAN,
  expected STRING,
  passed BOOLEAN,
  rule STRING,
  run_id STRING,
  table_name STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_quality_summary/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
