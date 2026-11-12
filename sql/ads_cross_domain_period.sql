CREATE TABLE spark_catalog.klm3_dev_ads.ads_cross_domain_period (
  period_id STRING,
  photo_count BIGINT,
  live_count BIGINT,
  intersection_count BIGINT,
  union_count BIGINT,
  entity STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_cross_domain_period/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
