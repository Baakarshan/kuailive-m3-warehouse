import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parents[1]
spec = [
    (
        "hadoop-3.4.2.tar.gz",
        "https://archive.apache.org/dist/hadoop/common/hadoop-3.4.2/hadoop-3.4.2.tar.gz",
    ),
    (
        "spark-3.5.8-bin-hadoop3.tgz",
        "https://archive.apache.org/dist/spark/spark-3.5.8/spark-3.5.8-bin-hadoop3.tgz",
    ),
    (
        "apache-hive-3.1.3-bin.tar.gz",
        "https://archive.apache.org/dist/hive/hive-3.1.3/apache-hive-3.1.3-bin.tar.gz",
    ),
    (
        "mysql-connector-j-8.4.0.jar",
        "https://repo.maven.apache.org/maven2/com/mysql/mysql-connector-j/8.4.0/mysql-connector-j-8.4.0.jar",
    ),
]


def download(item):
    name, url = item
    p = R / "data/downloads" / name
    if not p.exists():
        q = p.with_suffix(p.suffix + ".part")
        subprocess.run(
            [
                "curl",
                "-fL",
                "--retry",
                "4",
                "--retry-all-errors",
                "--connect-timeout",
                "20",
                "--max-time",
                "3600",
                "-C",
                "-",
                "-sS",
                "-o",
                str(q),
                url,
            ],
            check=True,
        )
        q.replace(p)
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    print(name, p.stat().st_size, sha, flush=True)
    return {"file": name, "url": url, "sha256": sha, "bytes": p.stat().st_size}


with ThreadPoolExecutor(max_workers=3) as pool:
    r = list(pool.map(download, spec))
(R / "manifests/runtime-downloads.json").write_text(json.dumps(r, indent=2))
