CREATE TABLE spark_catalog.klm3_full_dim.dim_user (
  user_id BIGINT COMMENT '????')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dim/dim_user/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
