#!/bin/bash
set -euo pipefail
case "$1" in
namenode)
  if [ ! -f /var/hdfs/name/current/VERSION ]; then hdfs namenode -format -nonInteractive; fi
  exec hdfs namenode ;;
datanode) exec hdfs datanode ;;
metastore)
  export JAVA_HOME=/opt/java8
  export PATH="$JAVA_HOME/bin:$PATH"
  export HADOOP_CLIENT_OPTS="-Xmx1024m"
  mkdir -p /tmp/hiveconf
  cp /opt/project/infra/hadoop/*.xml /tmp/hiveconf/
  python3 - <<'PY'
import os,pathlib
s=pathlib.Path('/opt/project/infra/hive/hive-site.xml').read_text().replace('ENV_PASSWORD',os.environ['MYSQL_PASSWORD'])
pathlib.Path('/tmp/hiveconf/hive-site.xml').write_text(s)
PY
  export HIVE_CONF_DIR=/tmp/hiveconf
  python3 - <<'READY'
import socket,time
for _ in range(60):
    try:
        with socket.create_connection(("mysql",3306),timeout=2):
            break
    except OSError:
        time.sleep(2)
else:
    raise RuntimeError("MySQL 3306 未就绪")
READY
  if ! /opt/hive/bin/schematool -dbType mysql -info; then /opt/hive/bin/schematool -dbType mysql -initSchema; fi
  exec /opt/hive/bin/hive --service metastore ;;
spark) exec sleep infinity ;;
*) exec "$@" ;;
esac
