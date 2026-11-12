"""核对 Apache/Maven 官方发布校验值。"""

import hashlib
import json
from pathlib import Path

import requests

R = Path(__file__).resolve().parents[1]
items = json.loads((R / "manifests/runtime-downloads.json").read_text())
verified = []
for item in items:
    algorithms = (
        ["sha256", "sha1"] if item["file"].endswith(".jar") else ["sha512", "sha256"]
    )
    for algorithm in algorithms:
        url = item["url"] + "." + algorithm
        resp = requests.get(url, timeout=45)
        if resp.status_code == 404:
            continue
        resp.raise_for_status()
        h = hashlib.new(algorithm)
        with (R / "data/downloads" / item["file"]).open("rb") as f:
            for b in iter(lambda: f.read(8 * 1024 * 1024), b""):
                h.update(b)
        expected = "".join(resp.text.split()).lower()
        assert h.hexdigest() in expected, item["file"]
        verified.append(
            {
                "file": item["file"],
                "algorithm": algorithm,
                "checksum": h.hexdigest(),
                "source": url,
            }
        )
        break
    else:
        raise ValueError("No official checksum: " + item["file"])
print(verified)
(R / "manifests/runtime-checksums.json").write_text(json.dumps(verified, indent=2))
