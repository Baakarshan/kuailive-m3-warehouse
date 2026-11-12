CREATE TABLE spark_catalog.klm3_full_ads.ads_cross_domain_period (
  period_id STRING COMMENT 'period_id',
  photo_count BIGINT COMMENT 'photo_count',
  live_count BIGINT COMMENT 'live_count',
  intersection_count BIGINT COMMENT 'intersection_count',
  union_count BIGINT COMMENT 'union_count',
  entity STRING COMMENT 'entity')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/ads/ads_cross_domain_period/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
