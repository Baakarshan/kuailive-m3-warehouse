"""从已校验的 Spark 发行包提取 Python 库，供 PyCharm 解析容器任务代码。"""

import sysconfig
import tarfile
from pathlib import Path

R = Path(__file__).resolve().parents[1]
archive = R / "data/downloads/spark-3.5.8-bin-hadoop3.tgz"
folder = R / "data/ide-libraries"
folder.mkdir(parents=True, exist_ok=True)
paths = []
with tarfile.open(archive, "r:gz") as tar:
    for member in tar:
        if "/python/lib/" in member.name and member.name.endswith(".zip"):
            target = folder / Path(member.name).name
            source = tar.extractfile(member)
            assert source is not None
            target.write_bytes(source.read())
            paths.append(str(target))
assert len(paths) == 2
pth = Path(sysconfig.get_paths()["purelib"]) / "kuailive-spark-ide.pth"
pth.write_text("\n".join(paths) + "\n")
print("PyCharm 代码解析路径：", pth)
