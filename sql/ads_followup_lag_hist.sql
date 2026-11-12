CREATE TABLE spark_catalog.klm3_full_ads.ads_followup_lag_hist (
  lag_bucket STRING COMMENT 'lag_bucket',
  count BIGINT COMMENT 'count',
  window_hours INT COMMENT 'window_hours',
  anchor_date DATE)
USING PARQUET
PARTITIONED BY (anchor_date)
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/ads/ads_followup_lag_hist/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
