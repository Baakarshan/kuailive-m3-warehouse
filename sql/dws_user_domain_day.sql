CREATE TABLE spark_catalog.klm3_full_dws.dws_user_domain_day (
  domain STRING COMMENT 'domain',
  user_id BIGINT COMMENT '???? ID???????? ID???????? ID?',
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
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dws/dws_user_domain_day/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
