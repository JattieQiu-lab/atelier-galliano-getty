"""Reusable 10-layout Couture x Getty PowerPoint TEMPLATE (cover, agenda, dividers, pillars, figures, timeline...)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .pptx_builder import (
    SLIDE_H,
    SLIDE_W,
    _cover_slide,
    _rect_shape,
    _text_box,
    _wrap_slide,
    write_pptx,
)
from .tokens import AtelierPalette, get_palette

M = 720000  # outer margin (EMU)

DEFAULT_TEMPLATE_SPEC: dict = {
    "title": "Your Presentation Title",
    "subtitle": "A one-line promise that frames the whole deck",
    "edition": "BRAND NAME · PRESENTATION · 2026",
    "curator": "Presenter Name",
    "date": "2026",
    "agenda": ["Vision", "Collection", "Numbers", "Journey", "Next Steps"],
    "sections": [
        {"numeral": "I", "title": "The Vision", "subtitle": "Why this matters now"},
        {"numeral": "II", "title": "The Collection", "subtitle": "What we are building"},
    ],
    "content": {
        "plate": "PLATE I", "eyebrow": "KEY MESSAGE", "heading": "A Headline That Earns Its Space",
        "summary": "Replace this paragraph with two or three sentences that carry the argument of the slide.",
        "highlights": ["First supporting point", "Second supporting point", "Third supporting point"],
        "quote": "One memorable line the audience will repeat.",
    },
    "quote": {"text": "Elegance is the discipline of leaving only what is essential.", "by": "Name, Title"},
    "pillars": [
        {"heading": "Craft", "body": "Describe the first pillar of your story in a short, confident paragraph."},
        {"heading": "Place", "body": "Describe the second pillar of your story in a short, confident paragraph."},
        {"heading": "Light", "body": "Describe the third pillar of your story in a short, confident paragraph."},
    ],
    "figures": [
        {"value": "92%", "label": "METRIC ONE", "desc": "What this number means"},
        {"value": "3.4x", "label": "METRIC TWO", "desc": "What this number means"},
        {"value": "128", "label": "METRIC THREE", "desc": "What this number means"},
    ],
    "timeline": [
        {"when": "Q1", "heading": "Discover", "desc": "Research and direction"},
        {"when": "Q2", "heading": "Design", "desc": "Concepts and prototypes"},
        {"when": "Q3", "heading": "Deliver", "desc": "Production and launch"},
        {"when": "Q4", "heading": "Evolve", "desc": "Measure and refine"},
    ],
    "closing": {"heading": "Thank You", "line": "name@example.com   ·   @handle   ·   www.example.com"},
}


def _header(pal: AtelierPalette, label: str, n: int, sid: int = 2) -> list[str]:
    return [
        _rect_shape(sid, "TopHairline", M, 860000, SLIDE_W - 2 * M, 12000, pal.hairline, None),
        _text_box(sid + 1, "HeaderLeft", M, 420000, 7000000, 360000,
                  [{"text": label.upper(), "size": 10, "color": pal.accent, "tracking": 280}]),
        _text_box(sid + 2, "PageNo", SLIDE_W - M - 2000000, 420000, 2000000, 360000,
                  [{"text": f"{n:02d}", "size": 11, "color": pal.muted, "align": "r", "tracking": 200}]),
    ]


def _agenda(spec: dict, pal: AtelierPalette, n: int) -> str:
    shapes = _header(pal, "Contents", n)
    shapes.append(_text_box(10, "Title", M, 1300000, 4200000, 1800000, [
        {"text": "Contents", "size": 40, "color": pal.ink, "italic": True, "space_after": 12},
        {"text": pal.subtitle, "size": 12, "color": pal.muted},
    ]))
    shapes.append(_rect_shape(11, "Silk", M, 3300000, 900000, 36000, pal.accent_secondary, None))
    sid = 20
    for i, item in enumerate(spec["agenda"][:6]):
        y = 1300000 + i * 800000
        shapes.append(_text_box(sid, f"Num{i}", 5200000, y, 900000, 600000,
                                [{"text": f"{i + 1:02d}", "size": 20, "color": pal.accent, "italic": True}]))
        shapes.append(_text_box(sid + 1, f"Item{i}", 6150000, y, 5300000, 600000,
                                [{"text": item, "size": 22, "color": pal.ink}], anchor="ctr"))
        shapes.append(_rect_shape(sid + 2, f"Rule{i}", 5200000, y + 700000, SLIDE_W - M - 5200000, 9000, pal.hairline, None))
        sid += 3
    return _wrap_slide(pal.bg, shapes)


def _divider(sec: dict, pal: AtelierPalette, n: int) -> str:
    shapes = [
        _rect_shape(2, "Panel", 0, 0, 5200000, SLIDE_H, pal.surface, None),
        _rect_shape(3, "Rule", 5200000, 720000, 22000, SLIDE_H - 1440000, pal.accent, None),
        _text_box(4, "Numeral", 400000, 1500000, 4500000, 3400000,
                  [{"text": sec["numeral"], "size": 140, "color": pal.accent, "italic": True, "align": "ctr"}],
                  anchor="ctr"),
        _rect_shape(5, "Silk", 5900000, 3000000, 1100000, 40000, pal.accent_secondary, None),
        _text_box(6, "Eyebrow", 5900000, 2200000, 5600000, 400000,
                  [{"text": f"CHAPTER  ·  {n:02d}", "size": 11, "color": pal.accent, "tracking": 320}]),
        _text_box(7, "Title", 5900000, 3200000, 5600000, 1400000,
                  [{"text": sec["title"], "size": 40, "color": pal.ink, "italic": True, "space_after": 10},
                   {"text": sec["subtitle"], "size": 16, "color": pal.muted}]),
    ]
    return _wrap_slide(pal.bg, shapes)


def _content(ch: dict, pal: AtelierPalette, n: int) -> str:
    paras = [{"text": "KEY POINTS", "size": 10, "color": pal.accent, "tracking": 300, "space_after": 14}]
    paras += [{"text": f"◆  {h}", "size": 14, "color": pal.ink, "space_after": 12} for h in ch["highlights"]]
    shapes = _header(pal, f"{ch['plate']}  ·  {ch['eyebrow']}", n) + [
        _text_box(10, "Heading", M, 1260000, 5000000, 1800000, [
            {"text": ch["heading"], "size": 32, "color": pal.ink, "italic": True, "space_after": 14},
            {"text": ch["summary"], "size": 15, "color": pal.muted}]),
        _rect_shape(11, "QuoteBar", M, 3780000, 900000, 28000, pal.accent_secondary, None),
        _text_box(12, "Quote", M, 3980000, 5000000, 1000000,
                  [{"text": f'"{ch["quote"]}"', "size": 15, "color": pal.accent, "italic": True}]),
        _rect_shape(13, "Card", 6180000, 1260000, 5290000, 3700000, pal.surface, pal.hairline, 12700),
        _rect_shape(14, "CardTop", 6180000, 1260000, 5290000, 48000, pal.accent, None),
        _text_box(15, "CardBody", 6520000, 1620000, 4600000, 3100000, paras),
    ]
    return _wrap_slide(pal.bg, shapes)


def _quote(q: dict, pal: AtelierPalette, n: int) -> str:
    shapes = [
        _rect_shape(2, "Frame", 520000, 460000, SLIDE_W - 1040000, SLIDE_H - 920000, None, pal.accent, 12700),
        _rect_shape(3, "Silk", (SLIDE_W - 1100000) // 2, 1500000, 1100000, 40000, pal.accent_secondary, None),
        _text_box(4, "Quote", 1500000, 1800000, SLIDE_W - 3000000, 3000000,
                  [{"text": f'"{q["text"]}"', "size": 34, "color": pal.ink, "italic": True, "align": "ctr", "space_after": 24},
                   {"text": f'—  {q["by"]}', "size": 13, "color": pal.accent, "align": "ctr", "tracking": 200}],
                  anchor="ctr"),
    ]
    return _wrap_slide(pal.bg, shapes)


def _pillars(items: list[dict], pal: AtelierPalette, n: int) -> str:
    shapes = _header(pal, "Three Pillars", n)
    cw, gap = 3400000, 276000
    sid = 10
    for i, it in enumerate(items[:3]):
        x = M + i * (cw + gap)
        shapes += [
            _rect_shape(sid, f"Card{i}", x, 1800000, cw, 3700000, pal.surface, pal.hairline, 12700),
            _rect_shape(sid + 1, f"Top{i}", x, 1800000, cw, 48000, pal.accent, None),
            _text_box(sid + 2, f"Body{i}", x + 260000, 2150000, cw - 520000, 3100000, [
                {"text": f"{i + 1:02d}", "size": 12, "color": pal.accent, "tracking": 300, "space_after": 14},
                {"text": it["heading"], "size": 28, "color": pal.ink, "italic": True, "space_after": 14},
                {"text": it["body"], "size": 14, "color": pal.muted}]),
        ]
        sid += 3
    return _wrap_slide(pal.bg, shapes)


def _figures(items: list[dict], pal: AtelierPalette, n: int) -> str:
    shapes = _header(pal, "Key Figures", n)
    cw = (SLIDE_W - 2 * M) // 3
    sid = 10
    for i, it in enumerate(items[:3]):
        x = M + i * cw
        if i:
            shapes.append(_rect_shape(sid, f"Sep{i}", x, 1700000, 9000, 3900000, pal.hairline, None))
            sid += 1
        shapes.append(_text_box(sid, f"Fig{i}", x + 200000, 1900000, cw - 400000, 3600000, [
            {"text": it["value"], "size": 64, "color": pal.accent, "italic": True, "align": "ctr", "space_after": 10},
            {"text": it["label"], "size": 11, "color": pal.ink, "align": "ctr", "tracking": 300, "space_after": 8},
            {"text": it["desc"], "size": 13, "color": pal.muted, "align": "ctr"}], anchor="ctr"))
        sid += 1
    return _wrap_slide(pal.bg, shapes)


def _timeline(items: list[dict], pal: AtelierPalette, n: int) -> str:
    shapes = _header(pal, "Journey", n)
    shapes.append(_rect_shape(10, "Line", M + 300000, 3500000, SLIDE_W - 2 * M - 600000, 14000, pal.accent, None))
    step = (SLIDE_W - 2 * M) // 4
    sid = 11
    for i, it in enumerate(items[:4]):
        x = M + i * step
        shapes += [
            _rect_shape(sid, f"Node{i}", x + 300000, 3430000, 150000, 150000, pal.accent_secondary, None),
            _text_box(sid + 1, f"When{i}", x + 200000, 2700000, step - 300000, 500000,
                      [{"text": it["when"], "size": 24, "color": pal.accent, "italic": True}]),
            _text_box(sid + 2, f"Txt{i}", x + 200000, 3900000, step - 300000, 1800000, [
                {"text": it["heading"], "size": 20, "color": pal.ink, "italic": True, "space_after": 8},
                {"text": it["desc"], "size": 13, "color": pal.muted}]),
        ]
        sid += 3
    return _wrap_slide(pal.bg, shapes)


def _closing(c: dict, pal: AtelierPalette, n: int) -> str:
    shapes = [
        _rect_shape(2, "Frame", 520000, 460000, SLIDE_W - 1040000, SLIDE_H - 920000, None, pal.accent, 14000),
        _rect_shape(3, "Inner", 620000, 560000, SLIDE_W - 1240000, SLIDE_H - 1120000, None, pal.hairline, 7000),
        _text_box(4, "Thanks", 1000000, 2000000, SLIDE_W - 2000000, 2200000, [
            {"text": "FIN", "size": 11, "color": pal.accent, "align": "ctr", "tracking": 340, "space_after": 16},
            {"text": c["heading"], "size": 54, "color": pal.ink, "italic": True, "align": "ctr", "space_after": 16}]),
        _rect_shape(5, "Silk", (SLIDE_W - 1100000) // 2, 4150000, 1100000, 40000, pal.accent_secondary, None),
        _text_box(6, "Contact", 1000000, 4400000, SLIDE_W - 2000000, 600000,
                  [{"text": c["line"], "size": 14, "color": pal.muted, "align": "ctr", "tracking": 120}]),
    ]
    return _wrap_slide(pal.bg, shapes)


def build_template_pptx(palette_id: str, output_path: str | Path, spec: dict | None = None) -> Path:
    """Build the 12-slide reusable template deck for one aesthetic house."""
    pal = get_palette(palette_id)
    s = {**DEFAULT_TEMPLATE_SPEC, **(spec or {})}
    secs = s["sections"]
    slides = [
        _cover_slide(s, pal),
        _agenda(s, pal, 2),
        _divider(secs[0], pal, 3),
        _content(s["content"], pal, 4),
        _pillars(s["pillars"], pal, 5),
        _quote(s["quote"], pal, 6),
        _divider(secs[1], pal, 7),
        _figures(s["figures"], pal, 8),
        _content(s["content"], pal, 9),
        _timeline(s["timeline"], pal, 10),
        _quote(s["quote"], pal, 11),
        _closing(s["closing"], pal, 12),
    ]
    return write_pptx(slides, pal, Path(output_path))


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate the Couture x Getty PPT template.")
    ap.add_argument("--palette", default="all", choices=["all", "galliano-couture", "getty-travertine", "beverly-regency"])
    ap.add_argument("--spec", default=None, help="Optional JSON overriding template placeholder content.")
    ap.add_argument("--out", default="templates")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8")) if a.spec else None
    ids = ["galliano-couture", "getty-travertine", "beverly-regency"] if a.palette == "all" else [a.palette]
    for pid in ids:
        p = build_template_pptx(pid, Path(a.out) / f"template_{pid}.pptx", spec)
        print(f"template -> {p}")


if __name__ == "__main__":
    main()
