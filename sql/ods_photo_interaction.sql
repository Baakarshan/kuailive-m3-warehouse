CREATE TABLE spark_catalog.klm3_full_ods.ods_photo_interaction (
  user_id STRING,
  photo_id STRING,
  author_id STRING,
  show_cnt STRING,
  complete_play_cnt STRING,
  play_progress STRING,
  like_cnt STRING,
  cancel_like_cnt STRING,
  direct_comment_cnt STRING,
  reply_comment_cnt STRING,
  comment_stay_duration STRING,
  follow_cnt STRING,
  cancel_follow_cnt STRING,
  share_cnt STRING,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/ods/photo_interaction'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
