CREATE TABLE spark_catalog.klm3_dev_ads.ads_watch_distribution (
  period_id STRING COMMENT 'period_id',
  domain STRING COMMENT 'domain',
  bucket STRING COMMENT 'bucket',
  view_count BIGINT COMMENT 'view_count')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_watch_distribution/versions/20261112T063319Z-a468cb'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
