CREATE TABLE spark_catalog.klm3_full_dim.dim_live_room (
  author_id BIGINT COMMENT '????',
  live_id BIGINT COMMENT '??????',
  live_name STRING COMMENT '????',
  start_ts TIMESTAMP COMMENT '??????',
  end_ts TIMESTAMP COMMENT '??????',
  live_duration_ms BIGINT COMMENT '????',
  source_record_id STRING COMMENT '??????',
  source_locator STRING COMMENT '??????',
  source_file STRING COMMENT '????',
  source_revision STRING COMMENT '????',
  room_key STRING COMMENT '???')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dim/dim_live_room/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
