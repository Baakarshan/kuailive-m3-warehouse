CREATE TABLE spark_catalog.klm3_full_ads.ads_hourly_activity (
  event_hour INT COMMENT 'event_hour',
  domain STRING COMMENT 'domain',
  view_count BIGINT COMMENT 'view_count',
  viewer_count BIGINT COMMENT 'viewer_count',
  watch_ms BIGINT COMMENT 'watch_ms',
  complete_play_count BIGINT COMMENT 'complete_play_count',
  complete_flag_count BIGINT COMMENT 'complete_flag_count',
  interaction_view_count BIGINT COMMENT 'interaction_view_count',
  interaction_valid_view_count BIGINT COMMENT 'interaction_valid_view_count',
  event_date DATE)
USING PARQUET
PARTITIONED BY (event_date)
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/ads/ads_hourly_activity/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
