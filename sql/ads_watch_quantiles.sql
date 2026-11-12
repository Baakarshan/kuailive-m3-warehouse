CREATE TABLE spark_catalog.klm3_dev_ads.ads_watch_quantiles (
  period_id STRING COMMENT 'period_id',
  domain STRING COMMENT 'domain',
  quantiles_ms ARRAY<DOUBLE> COMMENT 'quantiles_ms')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_watch_quantiles/versions/20261112T064711Z-4a4181'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
