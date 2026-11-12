CREATE TABLE spark_catalog.klm3_dev_dws.dws_category_day (
  category_key STRING COMMENT 'category_key',
  view_count BIGINT COMMENT 'view_count',
  viewer_count BIGINT COMMENT 'viewer_count',
  watch_ms BIGINT COMMENT 'watch_ms',
  complete_play_count BIGINT COMMENT 'complete_play_count',
  complete_flag_count BIGINT COMMENT 'complete_flag_count',
  interaction_view_count BIGINT COMMENT 'interaction_view_count',
  interaction_valid_view_count BIGINT COMMENT 'interaction_valid_view_count',
  stat_date DATE)
USING PARQUET
PARTITIONED BY (stat_date)
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/dws/dws_category_day/versions/20261112T063319Z-a468cb'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
