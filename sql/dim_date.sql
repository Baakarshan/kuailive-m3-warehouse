CREATE TABLE spark_catalog.klm3_full_dim.dim_date (
  event_date DATE COMMENT '????',
  year INT COMMENT '??',
  month INT COMMENT '??',
  day INT COMMENT '?',
  weekday INT COMMENT '??',
  week_start DATE COMMENT '?????',
  is_weekend BOOLEAN COMMENT '????')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/dim/dim_date/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
