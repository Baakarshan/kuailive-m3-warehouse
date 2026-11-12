CREATE TABLE spark_catalog.klm3_full_ads.ads_category_rank (
  period_id STRING COMMENT 'period_id',
  level INT COMMENT 'level',
  category_path STRING COMMENT 'category_path',
  view_count BIGINT COMMENT 'view_count',
  viewer_count BIGINT COMMENT 'viewer_count',
  watch_ms BIGINT COMMENT 'watch_ms',
  complete_play_count BIGINT COMMENT 'complete_play_count',
  complete_flag_count BIGINT COMMENT 'complete_flag_count',
  interaction_view_count BIGINT COMMENT 'interaction_view_count',
  interaction_valid_view_count BIGINT COMMENT 'interaction_valid_view_count')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/ads/ads_category_rank/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
