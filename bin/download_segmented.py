import hashlib
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

R = Path(__file__).resolve().parents[1]
spec = json.loads((R / "config/source-manifest.json").read_text())
rev = spec["revision"]
folder = R / "data/raw" / rev
folder.mkdir(parents=True, exist_ok=True)
(R / "manifests").mkdir(exist_ok=True)
pending = [f for f in spec["files"] if not (folder / f["path"]).exists()]
tasks = []
for f in pending:
    dest = folder / f["path"]
    part = Path(str(dest) + ".part")
    offset = part.stat().st_size if part.exists() else 0
    f["prefix"] = offset
    for start in range(offset, f["size"], 32 * 1024 * 1024):
        tasks.append((f, start, min(start + 32 * 1024 * 1024 - 1, f["size"] - 1)))


def fetch(t):
    f, start, end = t
    dest = folder / (f["path"] + f".range-{start}")
    size = end - start + 1
    if dest.exists() and dest.stat().st_size == size:
        return t
    url = f"https://huggingface.co/datasets/{spec['repo']}/resolve/{rev}/{f['path']}?download=true&range_start={start}"
    for attempt in range(5):
        try:
            with requests.get(
                url,
                headers={"Range": f"bytes={start}-{end}"},
                stream=True,
                timeout=(20, 90),
            ) as resp:
                resp.raise_for_status()
                assert resp.status_code == 206 and resp.headers.get(
                    "Content-Range", ""
                ).startswith(f"bytes {start}-"), resp.status_code
                with dest.open("wb") as fh:
                    for data in resp.iter_content(1024 * 1024):
                        fh.write(data)
            assert dest.stat().st_size == size
            print("chunk", f["path"], start, end, flush=True)
            return t
        except Exception as e:
            if attempt == 4:
                raise
            print("retry", f["path"], start, type(e).__name__, flush=True)
            time.sleep(2**attempt)


def assemble(f):
    dest = folder / f["path"]
    part = Path(str(dest) + ".part")
    with part.open("ab") as out:
        for _, start, end in [t for t in tasks if t[0] is f]:
            chunk = folder / (f["path"] + f".range-{start}")
            with chunk.open("rb") as inp:
                for b in iter(lambda: inp.read(8 * 1024 * 1024), b""):
                    out.write(b)
            chunk.unlink()
    assert part.stat().st_size == f["size"]
    h = hashlib.sha256()
    with part.open("rb") as fh:
        for b in iter(lambda: fh.read(8 * 1024 * 1024), b""):
            h.update(b)
    actual = h.hexdigest()
    assert actual == f.get("lfs", {}).get("oid", actual)
    part.replace(dest)
    result = {
        "file": f["path"],
        "bytes": f["size"],
        "sha256": actual,
        "source_revision": rev,
    }
    (R / "manifests" / f"download-{f['path']}.json").write_text(
        json.dumps(result, indent=2)
    )
    print("VERIFIED", f["path"], flush=True)


remaining = {f["path"]: sum(1 for t in tasks if t[0] is f) for f in pending}
for f in pending:
    if remaining[f["path"]] == 0:
        assemble(f)
with ThreadPoolExecutor(max_workers=24) as pool:
    futures = [pool.submit(fetch, t) for t in tasks]
    for fut in as_completed(futures):
        f, _, _ = fut.result()
        remaining[f["path"]] -= 1
        if remaining[f["path"]] == 0:
            assemble(f)
