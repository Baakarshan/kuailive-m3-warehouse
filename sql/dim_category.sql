CREATE TABLE spark_catalog.klm3_full_dim.dim_category (
  category_key STRING COMMENT '???',
  level_1 STRING COMMENT '????',
  level_2 STRING COMMENT '????',
  level_3 STRING COMMENT '????',
  level_4 STRING COMMENT '????')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dim/dim_category/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
