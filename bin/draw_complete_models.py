"""从实际字段字典生成完整实体表图和关系图。"""

import subprocess
from html import escape
from pathlib import Path

import pandas as pd

R = Path(__file__).resolve().parents[1]
out = R / "artifacts/design/complete"
out.mkdir(exist_ok=True)
d = pd.read_csv(R / "artifacts/catalog/full-fields.csv").fillna("")
names = {
    "dwd_photo_play": "短视频播放事实表",
    "dwd_live_view": "直播观看事实表",
    "dim_photo": "短视频维度表",
    "dim_live_room": "直播场次维度表",
    "dim_author": "创作者维度表",
    "dim_date": "日期维度表",
    "dim_user": "用户维度表",
    "dim_category": "类别维度表",
    "bridge_photo_category": "视频类别关联表",
    "dwd_live_like": "直播点赞事实表",
    "dwd_live_comment": "直播评论事实表",
    "dwd_live_share": "直播分享事实表",
    "dwd_live_exposure": "直播曝光事实表",
    "dwd_live_questionnaire": "直播问卷事实表",
    "dwd_photo_interaction_source": "短视频原始汇总事实表",
}


def render(name, svg):
    p = out / (name + ".svg")
    p.write_text(svg)
    for ext in ["png", "pdf"]:
        args = ["rsvg-convert", str(p), "-o", str(p.with_suffix("." + ext))]
        if ext == "png":
            args += ["-w", "2400"]
        else:
            args += ["-f", "pdf"]
        subprocess.run(args, check=True)


def table(n, x, y, w):
    import textwrap

    q = d[d.table_name == n]
    col = "#3274A1" if "photo" in n else "#D9824B" if "live" in n else "#8172B3"
    rows = []
    for r in q.itertuples():
        desc = textwrap.wrap(
            r.description, 20, break_long_words=True, break_on_hyphens=False
        ) or [""]
        rows.append((r, desc, max(36, len(desc) * 24 + 12)))
    h = 104 + sum(row[2] for row in rows)
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="{col}" stroke-width="2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="64" fill="{col}"/>',
        f'<text x="{x + w / 2}" y="{y + 27}" text-anchor="middle" font-size="22" font-weight="600" fill="white">{names[n]}</text>',
        f'<text x="{x + w / 2}" y="{y + 51}" text-anchor="middle" font-size="17" fill="white">{n}</text>',
    ]
    for offset, label in [(12, "字段"), (w * 0.40, "类型"), (w * 0.57, "中文含义")]:
        parts.append(
            f'<text x="{x + offset}" y="{y + 90}" font-size="17" fill="#536171">{label}</text>'
        )
    yy = y + 104
    for i, (r, desc, rh) in enumerate(rows):
        if i % 2 == 0:
            parts.append(
                f'<rect x="{x + 1}" y="{yy}" width="{w - 2}" height="{rh}" fill="#F6F8FA"/>'
            )
        for offset, val in [(12, r.field_name), (w * 0.40, r.field_type)]:
            parts.append(
                f'<text x="{x + offset}" y="{yy + 25}" font-size="16" fill="#243447">{escape(str(val))}</text>'
            )
        for j, line in enumerate(desc):
            parts.append(
                f'<text x="{x + w * 0.57}" y="{yy + 25 + j * 24}" font-size="17" fill="#243447">{escape(line)}</text>'
            )
        yy += rh
    return "".join(parts), h


for n in names:
    b, h = table(n, 25, 25, 1000)
    render(
        n,
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="{h + 50}" viewBox="0 0 1050 {h + 50}"><style>text{{font-family:"PingFang SC","Noto Sans CJK SC",sans-serif}}</style><rect width="100%" height="100%" fill="white"/>{b}</svg>',
    )
# 关系概览使用实体分组，不在此重复全部字段。
boxes = [
    ("dim_user", "用户维度", 40, 40, 240, 150, ["user_id"]),
    ("dim_date", "日期维度", 40, 270, 240, 150, ["event_date"]),
    ("dim_author", "创作者维度", 40, 500, 240, 150, ["author_id"]),
    (
        "dwd_photo_play",
        "短视频播放",
        420,
        130,
        330,
        200,
        ["source_record_id", "user_id   author_id", "photo_id   event_date"],
    ),
    (
        "dwd_live_view",
        "直播观看",
        420,
        420,
        330,
        200,
        ["source_record_id", "user_id   author_id", "room_key   event_date"],
    ),
    ("dim_photo", "短视频维度", 890, 40, 300, 150, ["photo_id"]),
    (
        "bridge_photo_category",
        "视频类别关联",
        890,
        270,
        300,
        150,
        ["photo_id   category_key"],
    ),
    ("dim_live_room", "直播场次维度", 890, 500, 300, 150, ["room_key"]),
    ("dim_category", "类别维度", 890, 730, 300, 150, ["category_key"]),
]
parts = []
for x1, y1, x2, y2 in [
    (280, 115, 420, 205),
    (280, 115, 420, 475),
    (280, 345, 420, 240),
    (280, 345, 420, 510),
    (280, 575, 420, 275),
    (280, 575, 420, 545),
    (750, 205, 890, 115),
    (1040, 190, 1040, 270),
    (1040, 420, 1040, 730),
    (750, 510, 890, 575),
]:
    parts.append(
        f'<path d="M{x1},{y1} C{(x1 + x2) / 2},{y1} {(x1 + x2) / 2},{y2} {x2},{y2}" fill="none" stroke="#A7AFBC" stroke-width="2"/>'
    )
for n, cn, x, y, w, h, fields in boxes:
    color = "#3274A1" if "photo" in n else "#D9824B" if "live" in n else "#8172B3"
    parts.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="white" stroke="{color}" stroke-width="2"/><rect x="{x}" y="{y}" width="{w}" height="45" fill="{color}"/><text x="{x + w / 2}" y="{y + 31}" text-anchor="middle" fill="white" font-size="22">{cn}</text><text x="{x + w / 2}" y="{y + 77}" text-anchor="middle" fill="#243447" font-size="18">{n}</text>'
    )
    for i, f in enumerate(fields):
        parts.append(
            f'<text x="{x + w / 2}" y="{y + 111 + i * 31}" text-anchor="middle" font-size="19" fill="#536171">{f}</text>'
        )
render(
    "entity-relations",
    '<svg xmlns="http://www.w3.org/2000/svg" width="1230" height="920" viewBox="0 0 1230 920"><style>text{font-family:"PingFang SC","Noto Sans CJK SC",sans-serif}</style><rect width="100%" height="100%" fill="white"/>'
    + "".join(parts)
    + "</svg>",
)
print(out)
