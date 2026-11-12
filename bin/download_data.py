"""固定源版本、断点续传并校验公开原始文件。"""

import concurrent.futures
import hashlib
import json
import subprocess
import time
from pathlib import Path

R = Path(__file__).resolve().parents[1]
spec = json.loads((R / "config/source-manifest.json").read_text())
out = R / "data/raw" / spec["revision"]
out.mkdir(parents=True, exist_ok=True)


def download(f):
    name = f["path"]
    dest = out / name
    expected = f.get("lfs", {}).get("oid")
    start = time.time()
    if not (dest.exists() and dest.stat().st_size == f["size"]):
        url = f"https://huggingface.co/datasets/{spec['repo']}/resolve/{spec['revision']}/{name}?download=true"
        tmp = dest.with_suffix(dest.suffix + ".part")
        subprocess.run(
            [
                "curl",
                "--fail",
                "--location",
                "--retry",
                "5",
                "--retry-all-errors",
                "--connect-timeout",
                "25",
                "--max-time",
                "7200",
                "--continue-at",
                "-",
                "--silent",
                "--show-error",
                "--output",
                str(tmp),
                url,
            ],
            check=True,
        )
        assert tmp.stat().st_size == f["size"], name
        tmp.replace(dest)
    h = hashlib.sha256()
    with dest.open("rb") as fh:
        for chunk in iter(lambda: fh.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    actual = h.hexdigest()
    assert not expected or expected == actual, (name, "checksum mismatch")
    result = {
        "file": name,
        "bytes": dest.stat().st_size,
        "sha256": actual,
        "seconds": round(time.time() - start, 2),
        "source_revision": spec["revision"],
    }
    (R / "manifests" / f"download-{name}.json").write_text(json.dumps(result, indent=2))
    print(json.dumps(result), flush=True)
    return result


with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
    results = list(pool.map(download, spec["files"]))
(R / "manifests/downloads.json").write_text(json.dumps(results, indent=2))
print(
    "Verified",
    len(results),
    "files",
    sum(f["bytes"] for f in results),
    "bytes",
    flush=True,
)
