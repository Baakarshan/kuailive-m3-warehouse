CREATE TABLE spark_catalog.klm3_dev_ads.ads_watch_distribution (
  period_id STRING,
  domain STRING,
  bucket STRING,
  view_count BIGINT)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_watch_distribution/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
