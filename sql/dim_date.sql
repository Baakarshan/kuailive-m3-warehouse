CREATE TABLE spark_catalog.klm3_dev_dim.dim_date (
  event_date DATE,
  year INT,
  month INT,
  day INT,
  weekday INT,
  week_start DATE,
  is_weekend BOOLEAN)
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/dim/dim_date/versions/20261112T055622Z-e8a5e0'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
