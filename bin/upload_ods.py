"""只上传已完成的 ODS，整目录上传成功后发布到 HDFS。"""

import json
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
BASE = "/warehouse/kuailive_m3/ods"


def hdfs(*args, check=True):
    return subprocess.run(
        ["docker", "compose", "exec", "-T", "namenode", "hdfs", "dfs", *args],
        cwd=R,
        text=True,
        capture_output=True,
        check=check,
    )


hdfs("-mkdir", "-p", BASE)
results = []
for folder in sorted((R / "data/staging/ods").iterdir()):
    marker = folder / "_manifest.json"
    if not marker.exists():
        continue
    local = json.loads(marker.read_text())
    dest = BASE + "/" + folder.name
    remote = hdfs("-cat", dest + "/_manifest.json", check=False)
    if remote.returncode == 0:
        assert json.loads(remote.stdout) == local, "HDFS 来源版本冲突: " + folder.name
        print("existing", folder.name, flush=True)
    else:
        staging = BASE + "/.incoming-" + folder.name
        hdfs("-mkdir", "-p", staging)
        hdfs("-put", "-f", "/opt/project/" + str(folder.relative_to(R)), staging)
        hdfs("-mv", staging + "/" + folder.name, dest)
        hdfs("-rmdir", staging)
        assert json.loads(hdfs("-cat", dest + "/_manifest.json").stdout) == local
        print("uploaded", folder.name, local["rows"], flush=True)
    results.append(
        {
            "source": folder.name,
            "rows": local["rows"],
            "source_revision": local["source_revision"],
            "path": dest,
        }
    )
(R / "manifests/hdfs-ods.json").write_text(json.dumps(results, indent=2))
