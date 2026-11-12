"""执行加工并保存日志、退出码与容器资源采样。"""

import datetime
import json
import subprocess
import sys
import time
from pathlib import Path

R = Path(__file__).resolve().parents[1]
run_id = datetime.datetime.now(datetime.UTC).strftime("%Y%m%dT%H%M%SZ")
log = R / "logs" / ("pipeline-" + run_id + ".log")
started = time.monotonic()
samples = []
with log.open("w") as out:
    process = subprocess.Popen(
        [str(R / "bin/pipeline.sh"), *sys.argv[1:]],
        cwd=R,
        stdout=out,
        stderr=subprocess.STDOUT,
    )
    while process.poll() is None:
        stats = subprocess.run(
            ["docker", "stats", "--no-stream", "--format", "{{json .}}"],
            cwd=R,
            text=True,
            capture_output=True,
            check=False,
        )
        samples.append(
            {
                "seconds": round(time.monotonic() - started, 1),
                "containers": [
                    json.loads(line)
                    for line in stats.stdout.splitlines()
                    if line.strip()
                    and json.loads(line).get("Name", "").startswith("klm3-")
                ],
            }
        )
        time.sleep(5)
result = {
    "started_at": run_id,
    "arguments": sys.argv[1:],
    "exit_code": process.returncode,
    "seconds": round(time.monotonic() - started, 2),
    "log": str(log.relative_to(R)),
    "resource_samples": samples,
}
(R / "manifests" / ("execution-" + run_id + ".json")).write_text(
    json.dumps(result, ensure_ascii=False, indent=2)
)
print(
    json.dumps(
        {k: v for k, v in result.items() if k != "resource_samples"}, ensure_ascii=False
    )
)
sys.exit(process.returncode)
