CREATE TABLE spark_catalog.klm3_full_dim.dim_photo (
  author_id BIGINT COMMENT '?????',
  photo_id BIGINT COMMENT '????',
  duration_ms BIGINT COMMENT '????',
  display_type INT COMMENT '????',
  cover_title STRING COMMENT '????',
  video_texts STRING COMMENT '????',
  source_record_id STRING COMMENT '??????',
  source_locator STRING COMMENT '??????',
  source_file STRING COMMENT '????',
  source_revision STRING COMMENT '????')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dim/dim_photo/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
