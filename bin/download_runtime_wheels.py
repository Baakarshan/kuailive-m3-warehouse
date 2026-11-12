"""按已锁定的 wheel 名称与校验值准备 Linux ARM64 Python 依赖。"""

import hashlib
import json
from pathlib import Path

import requests

R = Path(__file__).resolve().parents[1]
items = json.loads((R / "manifests/runtime-python-wheels.json").read_text())
out = R / "data/downloads/python-runtime"
out.mkdir(parents=True, exist_ok=True)
verified = []
for item in items:
    package, version = item["file"].split("-")[:2]
    response = requests.get(
        f"https://pypi.org/pypi/{package}/{version}/json", timeout=45
    )
    response.raise_for_status()
    official = next(x for x in response.json()["urls"] if x["filename"] == item["file"])
    assert official["digests"]["sha256"] == item["sha256"], item["file"]
    target = out / item["file"]
    if not target.exists():
        temp = target.with_suffix(".part")
        with requests.get(official["url"], stream=True, timeout=120) as r:
            r.raise_for_status()
            with temp.open("wb") as f:
                for chunk in r.iter_content(8 * 1024 * 1024):
                    f.write(chunk)
        temp.replace(target)
    assert hashlib.sha256(target.read_bytes()).hexdigest() == item["sha256"], item[
        "file"
    ]
    verified.append({**item, "url": official["url"], "verified": True})
    print("verified", item["file"], flush=True)
(R / "manifests/runtime-python-official-checks.json").write_text(
    json.dumps(verified, indent=2)
)
