CREATE TABLE spark_catalog.klm3_dev_ads.ads_cross_domain_period (
  period_id STRING COMMENT 'period_id',
  photo_count BIGINT COMMENT 'photo_count',
  live_count BIGINT COMMENT 'live_count',
  intersection_count BIGINT COMMENT 'intersection_count',
  union_count BIGINT COMMENT 'union_count',
  entity STRING COMMENT 'entity')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_cross_domain_period/versions/20261112T063319Z-a468cb'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
