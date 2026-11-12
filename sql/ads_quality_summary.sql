CREATE TABLE spark_catalog.klm3_dev_ads.ads_quality_summary (
  table_name STRING COMMENT 'table_name',
  rule STRING COMMENT 'rule',
  actual STRING COMMENT 'actual',
  blocking BOOLEAN COMMENT 'blocking',
  expected STRING COMMENT 'expected',
  passed BOOLEAN COMMENT 'passed',
  run_id STRING COMMENT '????')
USING PARQUET
LOCATION 'hdfs://namenode:8020/warehouse/kuailive_m3/dev/ads/ads_quality_summary/versions/20261112T064849Z-8a7cd5'
TBLPROPERTIES (
  'bucketing_version' = '2')
;
