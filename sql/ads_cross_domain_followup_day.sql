CREATE TABLE spark_catalog.klm3_full_ads.ads_cross_domain_followup_day (
  eligible_anchor_count BIGINT COMMENT '?????????',
  matched_anchor_count BIGINT COMMENT '??????????',
  censored_anchor_count BIGINT COMMENT '????????',
  window_hours INT COMMENT '???????',
  followup_ratio DOUBLE COMMENT '????????',
  anchor_date DATE)
USING PARQUET
PARTITIONED BY (anchor_date)
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/ads/ads_cross_domain_followup_day/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
