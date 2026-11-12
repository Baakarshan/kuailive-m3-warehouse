CREATE TABLE spark_catalog.klm3_dev_ads.ads_creator_rank (
  period_id STRING,
  domain STRING,
  author_id BIGINT,
  view_count BIGINT,
  viewer_count BIGINT,
  watch_ms BIGINT,
  complete_play_count BIGINT,
  complete_flag_count BIGINT,
  interaction_view_count BIGINT,
  interaction_valid_view_count BIGINT)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_creator_rank/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
