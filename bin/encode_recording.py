"""按浏览器录屏帧时间戳编码真实操作视频。"""

import argparse
import json
import subprocess
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("directory", type=Path)
p.add_argument("output", type=Path)
a = p.parse_args()
frames = json.loads((a.directory / "frames.json").read_text())
assert len(frames) > 1
lines = []
for i, frame in enumerate(frames):
    duration = (
        frames[i + 1]["timestamp"] - frame["timestamp"] if i + 1 < len(frames) else 2
    )
    lines += ["file '" + frame["file"] + "'", "duration " + str(max(0.04, duration))]
lines += ["file '" + frames[-1]["file"] + "'"]
(a.directory / "concat.txt").write_text("\n".join(lines))
a.output.parent.mkdir(parents=True, exist_ok=True)
subprocess.run(
    [
        "/opt/homebrew/bin/ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(a.directory / "concat.txt"),
        "-vf",
        "pad=ceil(iw/2)*2:ceil(ih/2)*2",
        "-r",
        "25",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(a.output),
    ],
    check=True,
)
