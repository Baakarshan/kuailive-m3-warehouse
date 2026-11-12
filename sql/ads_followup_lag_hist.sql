CREATE TABLE spark_catalog.klm3_dev_ads.ads_followup_lag_hist (
  lag_bucket STRING,
  count BIGINT,
  window_hours INT,
  anchor_date DATE)
USING PARQUET
PARTITIONED BY (anchor_date)
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_followup_lag_hist/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
