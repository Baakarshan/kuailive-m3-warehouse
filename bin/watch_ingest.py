"""对已完整下载的文件逐个接入，保留失败日志。"""

import json
import subprocess
import time
from pathlib import Path

R = Path(__file__).resolve().parents[1]
spec = json.loads((R / "config/source-manifest.json").read_text())
pending = list(spec["files"])
while pending:
    for f in pending[:]:
        p = R / "data/raw" / spec["revision"] / f["path"]
        if p.exists() and p.stat().st_size == f["size"]:
            subprocess.run(
                [
                    str(R / ".venv/bin/python"),
                    str(R / "bin/prepare_ods.py"),
                    "--file",
                    f["path"],
                ],
                check=True,
            )
            pending.remove(f)
    if pending:
        time.sleep(15)
print("All ODS files prepared", flush=True)
