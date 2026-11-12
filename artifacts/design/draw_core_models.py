"""为课程报告和投屏绘制两张核心事实表关联图。"""

import subprocess
from html import escape
from pathlib import Path

R = Path(__file__).resolve().parent
PURPLE = "#8172B3"
INK = "#243447"
for domain, title, color, fact, content, content_title, key, extra in [
    (
        "photo",
        "短视频播放的事实表与维度",
        "#3274A1",
        "dwd_photo_play",
        "dim_photo",
        "短视频",
        "photo_id",
        "watch_ms",
    ),
    (
        "live",
        "直播观看的事实表与维度",
        "#D9824B",
        "dwd_live_view",
        "dim_live_room",
        "直播场次",
        "room_key",
        "play_duration_ms",
    ),
]:
    shapes = []

    def text(x, y, value, size=20, fill=INK, weight=400, anchor="start", shapes=shapes):
        shapes.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>'
        )

    def box(x, y, w, name, table, rows, c, shapes=shapes, domain=domain, text=text):
        h = 70 + 34 * len(rows)
        shapes.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="{c}" stroke-width="1.6"/>'
        )
        shapes.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="65" fill="{"#F2EFF7" if c == PURPLE else "#F0F5F9" if domain == "photo" else "#FCF3EC"}" stroke="{c}" stroke-width="1.6"/>'
        )
        text(x + 12, y + 27, name, 23, c, 600)
        text(x + 12, y + 52, table, 18, c)
        for i, (flag, field) in enumerate(rows):
            yy = y + 65 + i * 34
            if i:
                shapes.append(
                    f'<path d="M{x},{yy} H{x + w}" stroke="#DDE4EC" stroke-width="1"/>'
                )
            text(x + 10, yy + 25, flag, 16, c, 600)
            text(x + 48, yy + 25, field, 19)

    text(450, 42, title, 28, weight=600, anchor="middle")
    # 连线在表框之前绘制，线端止于框外；标签用 1 与 N 表示关系基数。
    for d in [
        "M260,182 C275,182 275,321 285,321",
        "M260,432 C275,432 275,389 285,389",
        "M640,182 C625,182 625,355 615,355",
        "M640,412 C625,412 625,423 615,423",
    ]:
        shapes.append(
            f'<path d="{d}" fill="none" stroke="{PURPLE}" stroke-width="1.6"/>'
        )
    box(25, 100, 235, "用户", "dim_user", [("PK", "用户 user_id")], PURPLE)
    box(
        25,
        350,
        235,
        "日期",
        "dim_date",
        [("PK", "日期 event_date"), ("", "星期 weekday")],
        PURPLE,
    )
    box(640, 100, 235, "创作者", "dim_author", [("PK", "作者 author_id")], PURPLE)
    box(
        640,
        330,
        235,
        content_title,
        content,
        (
            [
                ("PK", "视频 photo_id"),
                ("FK", "作者 author_id"),
                ("", "时长 duration_ms"),
            ]
            if domain == "photo"
            else [
                ("PK", "场次 room_key"),
                ("FK", "作者 author_id"),
                ("", "开始 start_ts"),
                ("", "结束 end_ts"),
            ]
        ),
        color,
    )
    box(
        285,
        205,
        330,
        "短视频播放" if domain == "photo" else "直播观看",
        fact,
        [
            ("PK", "记录 source_record_id"),
            ("FK", "用户 user_id"),
            ("FK", "作者 author_id"),
            ("FK", "日期 event_date"),
            ("FK", ("视频 " if domain == "photo" else "场次 ") + key),
            ("", "毫秒 " + extra),
        ],
        color,
    )
    text(
        450,
        575,
        "PK 标识    FK 关联字段    维度到事实为 1:N（一对多）",
        18,
        anchor="middle",
    )
    text(
        450,
        615,
        "视频类别通过 bridge_photo_category 关联。"
        if domain == "photo"
        else "观看时间落入对应直播场次，保留关联结果。",
        20,
        color,
        anchor="middle",
    )
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="650" viewBox="0 0 900 650"><style>text{font-family:"PingFang SC","Source Han Sans SC",sans-serif}</style><rect width="900" height="650" fill="white"/>'
        + "".join(shapes)
        + "</svg>"
    )
    p = R / f"core-{domain}-model.svg"
    p.write_text(svg)
    subprocess.run(
        ["rsvg-convert", "-w", "1800", "-o", str(p.with_suffix(".png")), str(p)],
        check=True,
    )
    subprocess.run(
        ["rsvg-convert", "-f", "pdf", "-o", str(p.with_suffix(".pdf")), str(p)],
        check=True,
    )
    # 投屏版仅保留表关系区域，标题和图例由幻灯片承载。
    slide_svg = svg.replace(
        'height="650" viewBox="0 0 900 650"', 'height="460" viewBox="0 85 900 460"'
    )
    slide_path = R / f"core-{domain}-model-slides.svg"
    slide_path.write_text(slide_svg)
    subprocess.run(
        [
            "rsvg-convert",
            "-w",
            "1800",
            "-o",
            str(slide_path.with_suffix(".png")),
            str(slide_path),
        ],
        check=True,
    )
