"""追加开发记录并回读确认；正文使用 XML 文件。"""

import argparse
import json
import subprocess
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("file")
p.add_argument("--doc", default="BsFudgYySo1WGWxQWpKcSOmVnKd")
a = p.parse_args()


def call(args):
    r = subprocess.run(
        ["lark-cli", "docs", *args, "--as", "user"],
        text=True,
        capture_output=True,
        check=True,
    )
    d = json.loads(r.stdout)
    assert d.get("ok"), d
    assert d.get("data", {}).get("result") not in ["failed", "partial_success"], d
    assert not d.get("data", {}).get("warnings"), d
    return d


call(["+fetch", "--doc", a.doc, "--detail", "full"])
d = call(
    [
        "+update",
        "--doc",
        a.doc,
        "--command",
        "append",
        "--content",
        "@" + str(Path(a.file).resolve()),
    ]
)
print("written", d["data"].get("document", {}).get("revision_id"))
d = call(["+fetch", "--doc", a.doc, "--detail", "full"])
Path("docs/development/latest-feishu.json").write_text(
    json.dumps(d, ensure_ascii=False, indent=2)
)
print("verified", d["data"]["document"]["revision_id"])
