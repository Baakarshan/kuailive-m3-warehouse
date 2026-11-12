"""绘制投屏用横向架构图，图题和解释由幻灯片承载。"""

import subprocess
from html import escape
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "artifacts/design/briefing"
R.mkdir(exist_ok=True)
B = "#3274A1"
O = "#D9824B"
P = "#8172B3"
I = "#243447"
G = "#A6B1BD"


class SVG:
    def __init__(self):
        self.a = []

    def text(self, x, y, s, size=26, color=I, bold=False):
        self.a.append(
            f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" fill="{color}" font-weight="{600 if bold else 400}">{escape(s)}</text>'
        )

    def box(self, x, y, w, h, title, lines, c=P):
        self.a.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#F8FAFC" stroke="{c}" stroke-width="2"/>'
        )
        self.text(x + w / 2, y + 43, title, 28, c, True)
        for i, l in enumerate(lines):
            self.text(x + w / 2, y + 86 + i * 36, l, 23)

    def path(self, x1, y1, x2, y2, label=""):
        self.a.append(
            f'<path d="M{x1},{y1} C{(x1 + x2) / 2},{y1} {(x1 + x2) / 2},{y2} {x2},{y2}" fill="none" stroke="{G}" stroke-width="2" marker-end="url(#a)"/>'
        )
        if label:
            self.text((x1 + x2) / 2, (y1 + y2) / 2 - 15, label, 21, "#536171")

    def save(self, n):
        p = R / (n + ".svg")
        p.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="600" viewBox="0 0 1440 600"><style>text{font-family:"PingFang SC","Noto Sans CJK SC",sans-serif}</style><defs><marker id="a" markerWidth="10" markerHeight="10" refX="3" refY="5" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L10,5 L0,10 L3,5 z" fill="#A6B1BD"/></marker></defs><rect width="100%" height="100%" fill="white"/>'
            + "".join(self.a)
            + "</svg>"
        )
        subprocess.run(
            ["rsvg-convert", "-w", "2880", "-o", str(p.with_suffix(".png")), str(p)],
            check=True,
        )
        subprocess.run(
            ["rsvg-convert", "-f", "pdf", "-o", str(p.with_suffix(".pdf")), str(p)],
            check=True,
        )


s = SVG()
for x, title, lines in [
    (250, "用户", ["dim_user", "user_id"]),
    (600, "日期", ["dim_date", "event_date"]),
    (950, "创作者", ["dim_author", "author_id"]),
]:
    s.box(x, 20, 240, 160, title, lines, P)
    s.a.append(
        f'<path d="M{x + 120},180 L{x + 120},245" fill="none" stroke="{P}" stroke-width="2"/>'
    )
s.a.append(
    f'<path d="M370,245 L1070,245 M525,245 L525,330 M915,245 L915,330" fill="none" stroke="{P}" stroke-width="2"/>'
)
s.text(720, 225, "共享维度", 22, P, True)
s.box(15, 330, 275, 170, "短视频维度", ["dim_photo", "photo_id"], B)
s.box(360, 330, 330, 170, "短视频播放事实", ["dwd_photo_play", "一次播放一行"], B)
s.box(750, 330, 330, 170, "直播观看事实", ["dwd_live_view", "一次观看一行"], O)
s.box(1150, 330, 275, 170, "直播场次维度", ["dim_live_room", "room_key"], O)
s.path(300, 415, 350, 415)
s.path(1140, 415, 1090, 415)
s.text(720, 570, "每次行为关联用户、日期、创作者及对应内容", 24, P, True)
s.save("model-relations")

from diagram_canvas import S

s = S("", 650)
s.fg = []
s.group(30, 30, 1380, 585, "", P, "#FCFCFE")
s.cube(90, 270, 1.6, P)
s.title(195, 400, "Spark", "计算与清洗")
s.rect(420, 70, 220, 135, "#FAF8FD", P)
s.cube(450, 94, 0.7, P)
s.t(535, 146, "Metastore", 25, True, P, "middle")
s.t(535, 183, "表与分区", 21, color="#64748B", anchor="middle")
s.db(1040, 65, 190, 120, P)
s.title(1135, 235, "MySQL", "保存元数据")
s.server(440, 380, 190, 115, B)
s.title(535, 540, "NameNode", "目录与块位置")
s.rect(1030, 380, 210, 115, "white", B, 8)
for row in range(2):
    for col in range(4):
        s.rect(1049 + col * 48, 400 + row * 40, 28, 26, "#DCE9F2", B, 2)
s.title(1135, 540, "DataNode", "Parquet 数据块")
s.path("M280,280 C330,280 330,140 406,140", P, 2, True)
s.t(330, 195, "查表", 21, color=P, anchor="middle")
s.path("M655,135 L1024,135", P, 2, True)
s.t(830, 112, "读写元数据", 22, color=P, anchor="middle")
s.path("M280,370 C330,370 330,438 426,438", B, 2, True)
s.t(340, 425, "查位置", 21, color=B, anchor="middle")
s.path(
    "M280,445 C310,580 330,594 700,594 L1270,594 C1320,594 1315,440 1254,440",
    B,
    2.5,
    True,
)
s.t(835, 581, "直接读写数据块", 23, True, B, "middle")
s.save("briefing/software")
# 硬件图保留物理设备、容器分组和内存条，底部挂载细节留给开发文档。
s = S("", 640)
s.fg = []
s.chip(70, 90, 140, 115, "ARM64")
s.title(140, 260, "Apple Silicon")
s.ram(40, 330, 205)
s.title(140, 445, "48 GB 内存")
s.ssd(50, 490, 185, 80)
s.group(310, 35, 1100, 560, "OrbStack Linux ARM64", P, "#FBFAFD")
names = [
    ("Spark", "14 GiB"),
    ("Metastore", "2 GiB"),
    ("MySQL", "2 GiB"),
    ("NameNode", "1 GiB"),
    ("DataNode", "2 GiB"),
]
for i, (name, mem) in enumerate(names):
    x = 335 + i * 212
    s.cube(x + 57, 160, 1.6, P if i < 3 else B)
    s.t(x + 97, 315, name, 24, True, anchor="middle")
    s.t(x + 97, 354, mem, 24, color="#64748B", anchor="middle")
s.t(360, 450, "容器内存预算 24 GiB", 27, True)
s.t(1260, 450, "预留 3 GiB", 24, color="#64748B", anchor="middle")
x = 360
for value, c in zip(
    [14, 2, 2, 1, 2, 3], [P, "#A294C8", "#BDB2D9", B, "#70A0BF", "#E7EDF2"]
):
    w = 1000 * value / 24
    s.rect(x, 485, w, 40, c, "white", 0)
    x += w
s.path("M225,160 C255,160 260,185 294,185", P, 2, True)
s.path("M253,365 C268,365 270,475 294,475", P, 2, True)
s.save("briefing/hardware")
s = S("", 600)
s.fg = []
s.page(45, 185, 100, 125, B, "SQL")
s.t(95, 355, "PySpark", 25, True, P, "middle")
s.t(95, 398, "加工任务", 23, color="#64748B", anchor="middle")
s.group(240, 55, 330, 490, "读取与局部聚合", P, "#FBFAFD")
for i in range(6):
    x = 275 + (i % 2) * 145
    y = 160 + (i // 2) * 115
    s.rect(x, y, 110, 75, "#EAE5F3", P, 7)
    s.t(x + 55, y + 46, "Task " + str(i + 1), 24, True, P, "middle")
s.group(675, 55, 300, 490, "按键重分布", B, "#F8FBFD")
for i in range(3):
    s.rect(715, 170 + i * 110, 220, 65, "white", B, 5)
    s.t(825, 212 + i * 110, "user_id 分组", 24, color=B, anchor="middle")
s.rect(1090, 145, 290, 300, "white", P, 10)
for i, v in enumerate([70, 160, 110, 200]):
    s.rect(1120 + i * 58, 405 - v, 35, v, "#D8D1E8", P, 0)
s.t(1235, 510, "最终聚合结果", 26, True, P, "middle")
s.path("M160,260 C190,260 200,270 225,270", B, 2, True)
for i in range(3):
    s.path(
        f"M580,{207 + i * 110} C620,{207 + i * 110} 630,{202 + i * 110} 663,{202 + i * 110}",
        B,
        2,
        True,
    )
for i in range(3):
    s.path(f"M985,{202 + i * 110} C1025,{202 + i * 110} 1035,300 1078,300", P, 2, True)
s.save("briefing/development-tools")
s = S("", 600)
s.fg = []
for x, name, sub, col in [
    (30, "来源接入", "校验文件", B),
    (325, "ODS", "保存原始字段", B),
    (620, "DWD", "清洗行为明细", P),
    (915, "DWS", "按日期聚合", P),
    (1210, "ADS", "展示结果", O),
]:
    s.page(x + 25, 160, 110, 135, col, name)
    s.t(x + 80, 350, sub, 24, True, col, "middle")
for x in [175, 470, 765, 1060]:
    s.path(f"M{x},235 L{x + 155},235", P, 2, True)
s.db(645, 425, 120, 85, O)
s.t(900, 480, "异常记录保留原值与原因", 25, color=O, anchor="middle")
s.path("M700,310 C700,350 705,360 705,413", O, 2, True)
s.t(100, 95, "文件校验", 24, True, B, "middle")
s.t(700, 95, "类型与时间统一", 24, True, P, "middle")
s.t(1290, 95, "跨层对账", 24, True, O, "middle")
s.save("briefing/etl")
