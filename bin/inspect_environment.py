"""保存版本、平台与服务信息，不读取凭据。"""

import datetime
import json
import platform
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]


def run(*args):
    return subprocess.check_output(args, text=True, cwd=R).strip()


result = {
    "checked_at": datetime.datetime.now(datetime.UTC).isoformat(),
    "host_architecture": platform.machine(),
    "python": platform.python_version(),
    "docker": run("docker", "--version"),
    "compose": run("docker", "compose", "version"),
    "services": [
        json.loads(x)
        for x in run("docker", "compose", "ps", "--format", "json").splitlines()
    ],
    "runtime_image": run(
        "docker", "image", "inspect", "klm3-runtime:v1", "--format", "{{.Id}}"
    ),
    "mysql_image": run(
        "docker",
        "image",
        "inspect",
        "mysql:8.4",
        "--format",
        "{{.Architecture}} {{json .RepoDigests}}",
    ),
}
(R / "manifests/environment.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2)
)
print("环境清单已保存")
