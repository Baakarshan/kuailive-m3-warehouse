CREATE TABLE spark_catalog.klm3_dev_ads.ads_cross_domain_followup_day (
  eligible_anchor_count BIGINT,
  matched_anchor_count BIGINT,
  censored_anchor_count BIGINT,
  window_hours INT,
  followup_ratio DOUBLE,
  anchor_date DATE)
USING PARQUET
PARTITIONED BY (anchor_date)
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_cross_domain_followup_day/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
