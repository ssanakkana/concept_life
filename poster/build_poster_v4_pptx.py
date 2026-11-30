#!/usr/bin/env python3
"""Build the simplified A1 Concept Life poster (v4) as an editable PPT.

Design rule: one hero figure, three supporting panels, one bottom strip.
Target: under ~250 words of body text, large type, generous whitespace.

Run from the repository root:
    uv run --with python-pptx --with pywin32 --with pillow python poster/build_poster_v4_pptx.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Mm, Pt

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "poster" / "assets"
OUT_PPTX = ROOT / "poster" / "poster_v4.pptx"
OUT_PDF = ROOT / "poster" / "poster_v4.pdf"
OUT_PNG = ROOT / "poster" / "poster_v4_preview.png"

FONT = "Microsoft YaHei"
INK = RGBColor(0xE8, 0xEE, 0xFB)
MUTED = RGBColor(0x9A, 0xA9, 0xC2)
CARD = RGBColor(0x0C, 0x18, 0x30)
LINE = RGBColor(0x26, 0x34, 0x4C)
VIOLET = RGBColor(0xA7, 0x8B, 0xFA)
CYAN = RGBColor(0x22, 0xD3, 0xEE)
MINT = RGBColor(0x34, 0xD3, 0x99)
AMBER = RGBColor(0xFB, 0xBF, 0x24)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK = RGBColor(0x0F, 0x17, 0x2A)


def set_run_font(run, size: float, color: RGBColor, bold: bool = False) -> None:
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    rpr.set("lang", "zh-CN")
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set("typeface", FONT)


def text(slide, x, y, w, h, content, size=10, color=INK, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.0):
    box = slide.shapes.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = content
    set_run_font(run, size, color, bold)
    return box


def rich(slide, x, y, w, h, runs, align=PP_ALIGN.LEFT, line_spacing=1.0):
    box = slide.shapes.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    for content, size, color, bold in runs:
        run = p.add_run()
        run.text = content
        set_run_font(run, size, color, bold)
    return box


def rect(slide, x, y, w, h, fill, line=None, radius=0.08,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE, line_width=0.7):
    s = slide.shapes.add_shape(shape, Mm(x), Mm(y), Mm(w), Mm(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(line_width)
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            s.adjustments[0] = radius
        except Exception:
            pass
    return s


def pic_fit(slide, name: str, x, y, w, h):
    path = ASSETS / name
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    nw, nh = iw * scale, ih * scale
    slide.shapes.add_picture(str(path), Mm(x + (w - nw) / 2), Mm(y + (h - nh) / 2),
                             width=Mm(nw), height=Mm(nh))


def panel(slide, x, y, w, h, kicker, title, accent, title_size=22, title_h=24):
    rect(slide, x, y, w, h, CARD, LINE, radius=0.055)
    rect(slide, x + 5, y, w - 10, 1.0, accent, None, shape=MSO_SHAPE.RECTANGLE)
    text(slide, x + 6, y + 5.5, w - 12, 4.5, kicker, 8.2, accent, True)
    text(slide, x + 6, y + 12, w - 12, title_h, title, title_size, WHITE, True, line_spacing=0.94)
    return x + 6, y + 12 + title_h, w - 12


def big_metric(slide, x, y, w, h, value, label, accent=WHITE):
    rect(slide, x, y, w, h, RGBColor(0x08, 0x13, 0x26), LINE, radius=0.12)
    text(slide, x + 4, y + 3.5, w - 8, 8, value, 25, accent, True, line_spacing=0.9)
    text(slide, x + 4, y + h - 8, w - 8, 5, label, 7.4, MUTED)


def build() -> None:
    prs = Presentation()
    prs.slide_width = Mm(594)
    prs.slide_height = Mm(841)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.shapes.add_picture(str(ASSETS / "ppt_bg.png"), 0, 0, width=prs.slide_width, height=prs.slide_height)

    # ---------------- header ----------------
    rect(slide, 14, 14, 566, 100, RGBColor(0x0B, 0x15, 0x28), RGBColor(0x2A, 0x3A, 0x55), radius=0.05)
    slide.shapes.add_picture(str(ASSETS / "logo_cl.png"), Mm(28), Mm(24), width=Mm(34), height=Mm(34))
    rich(slide, 72, 18, 320, 32, [("Concept ", 72, WHITE, True), ("Life", 72, CYAN, True)], line_spacing=0.9)
    text(slide, 72, 54, 330, 9, "Every concept has a life. We measure it.", 19, RGBColor(0xD9, 0xE4, 0xF7), True)
    text(slide, 72, 66, 330, 6, "从 42,460 篇论文中检测概念的兴起、爆发、衰退与替代", 10.5, RGBColor(0xAE, 0xBB, 0xD2))
    text(slide, 72, 78, 330, 8, "张涵宁 · 上海交通大学浦江国际学院 · AI3602 Data Mining · 2026 Fall", 8.6, MUTED)
    text(slide, 72, 88, 330, 6, "Acemap 42k 语料 · 时序挖掘 · 图结构 · 可解释 demo", 8.2, MUTED)

    stats = [("42,460", "papers"), ("10,957", "concepts"), ("3,003", "events"), ("1995–2023", "window")]
    for i, (val, lab) in enumerate(stats):
        sx = 400 + (i % 2) * 86
        sy = 24 + (i // 2) * 40
        rect(slide, sx, sy, 80, 38, RGBColor(0x08, 0x13, 0x26), LINE, radius=0.12)
        text(slide, sx + 4, sy + 4, 72, 10, val, 18, WHITE, True)
        text(slide, sx + 4, sy + 26, 72, 5, lab, 7.4, MUTED)

    # ---------------- hero ----------------
    rect(slide, 14, 124, 566, 370, CARD, LINE, radius=0.045)
    rect(slide, 14, 124, 566, 1.2, CYAN, None, shape=MSO_SHAPE.RECTANGLE)
    text(slide, 30, 137, 520, 5, "ONE CONCEPT'S LIFE  ·  TRANSFORMER", 9.2, CYAN, True)
    text(slide, 30, 145, 530, 18, "Birth → burst → peak, in one curve.", 30, WHITE, True, line_spacing=0.95)
    text(slide, 30, 168, 530, 9, "从 42,460 篇论文中，我们数到 969 篇 Transformer 论文：2015 年首次出现，2019 年爆发，2022 年达到峰值。", 11.5, RGBColor(0xB7, 0xC3, 0xD8))

    pic_fit(slide, "timeline_zoom.png", 30, 186, 530, 178)

    events = [
        ("BIRTH", "2015", "首次达到最少篇数", RGBColor(0x0E, 0xA5, 0xE9)),
        ("BURST", "2019", "份额异常上升", RGBColor(0xF5, 0x9E, 0x0B)),
        ("PEAK", "2022", "峰值占比 4.93%", RGBColor(0xEF, 0x44, 0x44)),
    ]
    for i, (lab, year, note, color) in enumerate(events):
        ex = 30 + i * 178
        rect(slide, ex, 374, 170, 48, RGBColor(0x08, 0x13, 0x26), LINE, radius=0.12)
        text(slide, ex + 5, 378, 160, 4, lab, 7.8, color, True)
        text(slide, ex + 5, 383, 80, 14, year, 25, WHITE, True)
        text(slide, ex + 5, 406, 160, 6, note, 8.2, MUTED)

    hero_metrics = [("969", "papers · 2015–2023"), ("4.93%", "peak share"), ("新兴型", "lifecycle cluster")]
    for i, (val, lab) in enumerate(hero_metrics):
        sx = 30 + i * 178
        rect(slide, sx, 430, 170, 26, RGBColor(0x08, 0x13, 0x26), LINE, radius=0.14)
        text(slide, sx + 5, 433, 75, 8, val, 16, MINT if i else WHITE, True)
        text(slide, sx + 80, 436, 86, 5, lab, 7.4, MUTED)
    text(slide, 30, 460, 530, 5, "曲线是“占当年论文总数的比例”，不是绝对篇数；2015 是语料中的 birth，不是现实世界的发明年。", 7.8, MUTED)

    # ---------------- support panels ----------------
    # question
    bx, by, bw = panel(slide, 14, 504, 180, 200, "THE QUESTION", "Search finds papers.\nWe want the life.", CYAN, 21, 28)
    questions = ["When is a concept born?", "When does it burst or peak?", "What might replace it?"]
    for i, q in enumerate(questions):
        text(slide, bx, by + 8 + i * 17, bw, 12, "0" + str(i + 1), 9, CYAN, True)
        text(slide, bx + 14, by + 6 + i * 17, bw - 14, 14, q, 12.5, INK, True, line_spacing=1.1)
    text(slide, bx, by + 62, bw, 6, "SEARCH / CONCEPT LIFE", 7.0, MUTED, True)
    rect(slide, bx, by + 69, 80, 32, RGBColor(0x08, 0x13, 0x26), LINE, radius=0.14)
    text(slide, bx + 4, by + 72, 72, 4, "SEARCH", 6.6, MUTED, True)
    text(slide, bx + 4, by + 77, 72, 8, "10 links", 13, MUTED, True)
    rect(slide, bx + 84, by + 69, 80, 32, RGBColor(0x08, 0x13, 0x26), LINE, radius=0.14)
    text(slide, bx + 88, by + 72, 72, 4, "CONCEPT LIFE", 6.6, CYAN, True)
    text(slide, bx + 88, by + 77, 72, 8, "1 story", 13, WHITE, True)
    text(slide, bx, by + 108, bw, 12, "A paper list is not a life story.", 11.5, WHITE, True)

    # map
    bx, by, bw = panel(slide, 202, 504, 190, 200, "THE MAP", "500 concepts,\n8 communities.", VIOLET, 21, 28)
    pic_fit(slide, "map_dark_focus.png", bx, by + 2, bw, 124)
    text(slide, bx, by + 134, bw, 6, "Co-occurrence graph; Louvain communities.", 8.4, MUTED)
    text(slide, bx, by + 143, bw, 6, "17,661 edges · modularity 0.328", 9.0, CYAN, True)

    # evidence
    bx, by, bw = panel(slide, 400, 504, 180, 200, "THE EVIDENCE", "Measured,\nnot asserted.", MINT, 21, 28)
    metrics = [("30/30", "golden-case checks"), ("0.60", "replacement P@10"), ("0.200", "trend P@10 · random 0.033")]
    for i, (val, lab) in enumerate(metrics):
        big_metric(slide, bx, by + 4 + i * 40, bw, 35, val, lab, MINT if i == 0 else WHITE)
    text(slide, bx, by + 130, bw, 8, "Candidates, not causality.", 9.4, AMBER, True)
    text(slide, bx, by + 141, bw, 8, "Time-split · 3 windows · 20 reviewed pairs.", 7.2, MUTED)

    # ---------------- bottom strip ----------------
    rect(slide, 14, 714, 566, 90, RGBColor(0x0B, 0x15, 0x28), LINE, radius=0.05)
    text(slide, 28, 722, 280, 4.5, "HOW IT WORKS", 8.2, CYAN, True)
    steps = ["Papers", "Lifecycle events", "Graph & communities", "Workbench"]
    for i, step in enumerate(steps):
        sx = 28 + i * 72
        rect(slide, sx, 733, 64, 34, RGBColor(0x08, 0x13, 0x26), LINE, radius=0.14)
        text(slide, sx + 3, 738, 58, 24, step, 8.8, INK, True, PP_ALIGN.CENTER, line_spacing=1.05)
        if i < len(steps) - 1:
            text(slide, sx + 64, 744, 8, 8, "→", 12, VIOLET, True, PP_ALIGN.CENTER)
    text(slide, 28, 773, 280, 6, "Detect → explain → predict, all offline.", 7.8, MUTED)

    text(slide, 322, 722, 110, 4.5, "DEMO", 8.2, CYAN, True)
    pic_fit(slide, "workbench_demo.png", 322, 731, 120, 64)
    text(slide, 322, 795, 120, 5, "5 workspaces · 100% offline", 7.4, MUTED)

    rect(slide, 470, 730, 42, 42, WHITE, None, radius=0.08)
    slide.shapes.add_picture(str(ASSETS / "repo_qr.png"), Mm(473), Mm(733), width=Mm(36), height=Mm(36))
    text(slide, 520, 732, 52, 5, "TRY IT", 8.0, CYAN, True)
    text(slide, 520, 739, 52, 22, "github.com/\nssanakkana/\nconcept_life", 6.6, MUTED, line_spacing=1.25)

    # ---------------- footer ----------------
    text(slide, 14, 814, 360, 6, "Search returns papers. Concept Life returns a story.", 9.6, WHITE, True)
    text(slide, 380, 814, 200, 6, "AI3602 · 2026 Fall · 张涵宁 · 上海交通大学", 7.2, MUTED, False, PP_ALIGN.RIGHT)

    prs.save(str(OUT_PPTX))
    print(f"saved {OUT_PPTX} ({OUT_PPTX.stat().st_size / 1024 / 1024:.2f} MB)")

    try:
        import win32com.client  # type: ignore

        app = win32com.client.Dispatch("PowerPoint.Application")
        app.Visible = 1
        pres = app.Presentations.Open(str(OUT_PPTX.resolve()), ReadOnly=True, Untitled=False, WithWindow=False)
        pres.SaveAs(str(OUT_PDF.resolve()), 32)
        pres.Slides(1).Export(str(OUT_PNG.resolve()), "PNG", 2245, 3179)
        pres.Close()
        app.Quit()
        print(f"saved {OUT_PDF} ({OUT_PDF.stat().st_size / 1024 / 1024:.2f} MB)")
        print(f"saved {OUT_PNG} ({OUT_PNG.stat().st_size / 1024 / 1024:.2f} MB)")
    except Exception as exc:  # pragma: no cover
        print(f"PPTX saved; PDF/PNG export skipped: {exc}")


if __name__ == "__main__":
    build()
