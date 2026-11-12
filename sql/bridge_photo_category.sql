CREATE TABLE spark_catalog.klm3_full_dim.bridge_photo_category (
  photo_id BIGINT COMMENT '????',
  category_key STRING COMMENT '???')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dim/bridge_photo_category/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
