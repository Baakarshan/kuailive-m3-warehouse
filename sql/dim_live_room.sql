CREATE TABLE spark_catalog.klm3_dev_dim.dim_live_room (
  author_id BIGINT,
  live_id BIGINT,
  live_name STRING,
  start_ts TIMESTAMP,
  end_ts TIMESTAMP,
  live_duration_ms BIGINT,
  source_record_id STRING,
  source_locator STRING,
  source_file STRING,
  source_revision STRING,
  room_key STRING)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/dim/dim_live_room/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
