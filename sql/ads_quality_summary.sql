CREATE TABLE spark_catalog.klm3_full_ads.ads_quality_summary (
  actual STRING COMMENT 'actual',
  blocking BOOLEAN COMMENT 'blocking',
  expected STRING COMMENT 'expected',
  passed BOOLEAN COMMENT 'passed',
  rule STRING COMMENT 'rule',
  run_id STRING COMMENT '????',
  table_name STRING COMMENT 'table_name')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/full/ads/ads_quality_summary/versions/20261112T065055Z-dc613c'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
