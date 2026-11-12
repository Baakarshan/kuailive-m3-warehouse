CREATE TABLE spark_catalog.klm3_full_dim.dim_author (
  author_id BIGINT COMMENT '?????',
  is_photo_author INT COMMENT '???????',
  is_live_author INT COMMENT '??????',
  gender STRING COMMENT '?????',
  age_segment STRING COMMENT '??????',
  fans_user_num STRING COMMENT '?????',
  source_record_id STRING COMMENT '??????',
  source_locator STRING COMMENT '??????',
  source_file STRING COMMENT '????',
  source_revision STRING COMMENT '????')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dim/dim_author/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
