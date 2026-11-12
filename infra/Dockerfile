FROM eclipse-temurin:11-jre-jammy@sha256:fc9ca245d0e3c125085fd9d12c5cb4fa7aaa68f419ad0f035ef5f75bd37f90e2 AS java11
FROM eclipse-temurin:8-jre-jammy@sha256:d45d11aa59cf57aef150dec770f78a40b9f8ee0606b5f2fdf14730b9498c452a AS java8
FROM python:3.11-slim-bookworm@sha256:a83ba18aef0f865b1a4a611c2cf460fe446f2795673bbb9fe43be570439e3b39
COPY --from=java11 /opt/java/openjdk /opt/java11
COPY --from=java8 /opt/java/openjdk /opt/java8
ENV JAVA_HOME=/opt/java11 HADOOP_HOME=/opt/hadoop HIVE_HOME=/opt/hive SPARK_HOME=/opt/spark HADOOP_CONF_DIR=/opt/project/infra/hadoop PYSPARK_PYTHON=python3 PATH=/opt/java11/bin:/opt/hadoop/bin:/opt/hadoop/sbin:/opt/spark/bin:/opt/hive/bin:$PATH
COPY data/downloads/hadoop-3.4.2.tar.gz /tmp/hadoop.tar.gz
COPY data/downloads/spark-3.5.8-bin-hadoop3.tgz /tmp/spark.tgz
COPY data/downloads/apache-hive-3.1.3-bin.tar.gz /tmp/hive.tar.gz
RUN mkdir /opt/hadoop /opt/spark /opt/hive && tar xf /tmp/hadoop.tar.gz -C /opt/hadoop --strip-components=1 && tar xf /tmp/spark.tgz -C /opt/spark --strip-components=1 && tar xf /tmp/hive.tar.gz -C /opt/hive --strip-components=1 && rm /tmp/hadoop.tar.gz /tmp/spark.tgz /tmp/hive.tar.gz
COPY data/downloads/mysql-connector-j-8.4.0.jar /opt/hive/lib/
RUN cp /opt/spark/jars/commons-collections-3.2.2.jar /opt/hive/lib/
COPY data/downloads/python-runtime /tmp/python-runtime
RUN pip install --no-index --find-links=/tmp/python-runtime numpy==1.26.4 pandas==2.3.3 pyarrow==22.0.0 && rm -rf /tmp/python-runtime
WORKDIR /opt/project
