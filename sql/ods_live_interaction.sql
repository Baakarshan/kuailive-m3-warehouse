CREATE TABLE spark_catalog.klm3_full_ods.ods_live_interaction (
  user_id STRING,
  author_id STRING,
  live_id STRING,
  live_play_start_timestamp STRING,
  live_play_end_timestamp STRING,
  p_date STRING,
  live_source_category STRING,
  enter_live_action STRING,
  is_auto_play STRING,
  is_follow_enter STRING,
  is_follow_leave STRING,
  play_duration STRING,
  like_cnt STRING,
  comment_cnt STRING,
  send_gift_cnt STRING,
  send_gift_num STRING,
  follow_author_cnt STRING,
  cancel_follow_author_cnt STRING,
  share_cnt STRING,
  report_live_cnt STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/live_interaction'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
