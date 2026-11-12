"""打包代码、锁文件、运行证据与当前展示快照，生成逐文件校验清单。"""

import hashlib
import json
import subprocess
import zipfile
from pathlib import Path

R = Path(__file__).resolve().parents[1]
version = json.loads((R / "data/publish/full/current.json").read_text())["version"]
tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=R).decode().split("\0")
files = {R / name for name in tracked if name}
files |= set((R / "data/publish/full" / version).rglob("*"))
files.add(R / "data/publish/full/current.json")
files |= set((R / "deliverables").glob("*"))
for pattern in [
    "pipeline-*.log",
    "*tests.log",
    "dashboard-filters.log",
    "download-final-check.log",
    "fingerprint-*.log",
]:
    files |= set((R / "logs").glob(pattern))
files = sorted(
    p
    for p in files
    if p.is_file()
    and p != R / "deliverables/课程项目交付.zip"
    and p.name != "交付校验清单.json"
)
for p in files:
    relative = p.relative_to(R)
    assert (
        ".env" != relative.name
        and ".idea" not in relative.parts
        and ".venv" not in relative.parts
    )
records = []
for p in files:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    records.append(
        {
            "path": str(p.relative_to(R)),
            "bytes": p.stat().st_size,
            "sha256": h.hexdigest(),
        }
    )
manifest = R / "deliverables/交付校验清单.json"
manifest.write_text(
    json.dumps(
        {
            "version": version,
            "git_commit": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=R, text=True
            ).strip(),
            "files": records,
        },
        ensure_ascii=False,
        indent=2,
    )
)
archive = R / "deliverables/课程项目交付.zip"
with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in files + [manifest]:
        z.write(p, "kuailive-m3-warehouse/" + str(p.relative_to(R)))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
print(
    json.dumps(
        {
            "version": version,
            "files": len(files) + 1,
            "archive_bytes": archive.stat().st_size,
            "archive": str(archive),
        },
        ensure_ascii=False,
    )
)
