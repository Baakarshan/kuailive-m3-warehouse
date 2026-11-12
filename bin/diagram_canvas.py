import subprocess
from html import escape
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "artifacts/design"
INK = "#243447"
MUTED = "#64748B"
LINE = "#9AAABC"
BLUE = "#3274A1"
PURPLE = "#8172B3"
ORANGE = "#D9824B"


class S:
    def __init__(self, title, h):
        self.w = 1440
        self.h = h
        self.bg = []
        self.lines = []
        self.fg = []
        self.t(720, 43, title, 32, True, anchor="middle")

    def raw(self, s, layer="fg"):
        getattr(self, layer).append(s)

    def rect(self, x, y, w, h, fill="white", stroke=LINE, rx=8, dash=False, layer="fg"):
        self.raw(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"'
            + (' stroke-dasharray="7 5"' if dash else "")
            + "/>",
            layer,
        )

    def t(self, x, y, t, size=23, bold=False, color=INK, anchor="start"):
        self.raw(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{600 if bold else 400}" fill="{color}" text-anchor="{anchor}">{escape(str(t))}</text>'
        )

    def path(self, d, color=LINE, sw=1.8, arrow=False, dash=False, layer="lines"):
        self.raw(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'
            + (' marker-end="url(#a-' + color[1:] + ')"' if arrow else "")
            + (' marker-start="url(#a-' + color[1:] + ')"' if arrow == "both" else "")
            + (' stroke-dasharray="7 5"' if dash else "")
            + "/>",
            layer,
        )

    def circle(self, x, y, r, fill="white", stroke=LINE, layer="fg"):
        self.raw(
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>',
            layer,
        )

    def title(self, x, y, name, sub=None):
        self.t(x, y, name, 25, True, anchor="middle")
        if sub:
            self.t(x, y + 29, sub, 19, color=MUTED, anchor="middle")

    def group(self, x, y, w, h, title, color=PURPLE, fill="#FAF9FC"):
        self.rect(x, y, w, h, fill, color, 12, True, "bg")
        self.t(x + 19, y + 30, title, 22, True, color)

    def cube(self, x, y, scale=1, color=PURPLE):
        self.raw(
            f'<g transform="translate({x} {y}) scale({scale})"><path d="M0,12 L25,0 L50,12 L50,43 L25,56 L0,43 Z" fill="#F3F0F8" stroke="{color}" stroke-width="1.5"/><path d="M0,12 L25,25 L50,12 M25,25 L25,56" fill="none" stroke="{color}" stroke-width="1.5"/></g>'
        )

    def server(self, x, y, w=140, h=95, color=BLUE):
        self.rect(x, y, w, h, "#F7FAFC", color, 6)
        for yy in [y + 15, y + 42, y + 69]:
            self.rect(x + 10, yy, w - 20, 16, "white", color, 2)
            self.circle(x + w - 24, yy + 8, 2, color, color)

    def db(self, x, y, w=150, h=110, color=PURPLE):
        self.raw(
            f'<path d="M{x},{y + 20} L{x},{y + h - 20} C{x},{y + h + 5} {x + w},{y + h + 5} {x + w},{y + h - 20} L{x + w},{y + 20}" fill="#F3F0F8" stroke="{color}" stroke-width="1.7"/>'
        )
        for yy in [y + 20 + (h - 40) * i / 2 for i in range(3)]:
            self.raw(
                f'<path d="M{x},{yy} C{x},{yy + 24} {x + w},{yy + 24} {x + w},{yy}" fill="none" stroke="{color}" stroke-width="1.5"/>'
            )
        self.raw(
            f'<ellipse cx="{x + w / 2}" cy="{y + 20}" rx="{w / 2}" ry="20" fill="#F3F0F8" stroke="{color}" stroke-width="1.7"/>'
        )

    def page(self, x, y, w=74, h=92, color=BLUE, label=None):
        self.raw(
            f'<path d="M{x},{y} L{x + w - 18},{y} L{x + w},{y + 18} L{x + w},{y + h} L{x},{y + h} Z M{x + w - 18},{y} L{x + w - 18},{y + 18} L{x + w},{y + 18}" fill="white" stroke="{color}" stroke-width="1.6"/>'
        )
        if label:
            self.t(x + w / 2, y + h * 0.58, label, 18, True, color, anchor="middle")
        else:
            for i in range(3):
                self.path(
                    f"M{x + 14},{y + 34 + i * 15} L{x + w - 13},{y + 34 + i * 15}",
                    color,
                    1.4,
                    layer="fg",
                )

    def monitor(self, x, y, w=240, h=150, color=BLUE, chart=True):
        self.rect(x, y, w, h, "#FAFCFE", color, 9)
        self.path(
            f"M{x + w / 2},{y + h} L{x + w / 2},{y + h + 23} M{x + w / 2 - 40},{y + h + 24} L{x + w / 2 + 40},{y + h + 24}",
            color,
            3,
            layer="fg",
        )
        self.path(f"M{x + 1},{y + 25} L{x + w - 1},{y + 25}", color, 1.4, layer="fg")
        for i in range(3):
            self.circle(x + 13 + i * 13, y + 13, 3, color, color)
        if chart:
            for i, v in enumerate([29, 47, 33, 64, 48]):
                self.rect(x + 25 + i * 26, y + h - 20 - v, 17, v, "#DCE9F2", BLUE, 0)
            self.path(
                f"M{x + 25},{y + 66} C{x + 60},{y + 45} {x + 95},{y + 80} {x + 145},{y + 48} C{x + 160},{y + 38} {x + 190},{y + 60} {x + w - 18},{y + 38}",
                PURPLE,
                2.5,
                layer="fg",
            )

    def chip(self, x, y, w=120, h=110, label="ARM64"):
        for i in range(7):
            a = x + 14 + i * (w - 28) / 6
            b = y + 14 + i * (h - 28) / 6
            self.path(
                f"M{a},{y - 9} L{a},{y} M{a},{y + h} L{a},{y + h + 9} M{x - 9},{b} L{x},{b} M{x + w},{b} L{x + w + 9},{b}",
                MUTED,
                2,
                layer="fg",
            )
        self.rect(x, y, w, h, "#F4F1F8", PURPLE, 5)
        self.rect(x + 13, y + 13, w - 26, h - 26, "white", PURPLE, 3)
        self.t(x + w / 2, y + h / 2 + 7, label, 22, True, PURPLE, "middle")

    def ram(self, x, y, w=205):
        self.rect(x, y, w, 60, "#EEF4F8", BLUE, 3)
        for i in range(5):
            self.rect(x + 12 + i * 37, y + 12, 27, 31, "white", BLUE, 2)
        for i in range(18):
            self.path(
                f"M{x + 8 + i * 11},{y + 60} L{x + 8 + i * 11},{y + 68}",
                BLUE,
                3,
                layer="fg",
            )

    def ssd(self, x, y, w=205, h=90):
        self.rect(x, y, w, h, "#F4F7FA", MUTED, 8)
        self.rect(x + 19, y + 19, 54, 49, "white", MUTED, 3)
        self.t(x + w - 26, y + 49, "SSD", 25, True, MUTED, "end")
        for i in range(4):
            self.circle(
                x + 11 + (i % 2) * (w - 22),
                y + 10 + (i // 2) * (h - 20),
                2,
                "white",
                MUTED,
            )

    def save(self, name):
        colors = [LINE, BLUE, PURPLE, MUTED, ORANGE]
        defs = (
            "<defs>"
            + "".join(
                f'<marker id="a-{c[1:]}" markerWidth="10" markerHeight="10" refX="3" refY="5" orient="auto-start-reverse" markerUnits="userSpaceOnUse"><path d="M0,0 L10,5 L0,10 L3,5 z" fill="{c}"/></marker>'
                for c in colors
            )
            + "</defs>"
        )
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{self.h}" viewBox="0 0 1440 {self.h}"><style>text{{font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif}}</style>{defs}<rect width="1440" height="{self.h}" fill="white"/>'
            + "".join(self.bg + self.lines + self.fg)
            + "</svg>"
        )
        p = R / f"{name}.svg"
        p.write_text(svg)
        subprocess.run(
            ["rsvg-convert", "-w", "2160", "-o", str(R / f"{name}.png"), str(p)],
            check=True,
        )
        subprocess.run(
            ["rsvg-convert", "-f", "pdf", "-o", str(p.with_suffix(".pdf")), str(p)],
            check=True,
        )
