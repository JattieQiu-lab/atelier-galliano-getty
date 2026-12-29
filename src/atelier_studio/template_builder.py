"""Reusable 12-slide Watercolor Couture x Getty x Beverly Hills PowerPoint TEMPLATE.

Every single slide features its OWN unique procedural watercolor artwork (14 distinct
hand-painted watercolor plates per deck — zero repeated images across slides).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .pptx_builder import (
    SLIDE_H,
    SLIDE_W,
    _pic_shape,
    _rect_shape,
    _text_box,
    _wrap_slide,
    write_pptx,
)
from .tokens import AtelierPalette, get_palette
from .watercolor_engine import generate_deck_watercolor_pack

M = 720000  # outer margin (EMU)
REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_ART_DIR = REPO_ROOT / "assets" / "art"
WC_BASE_DIR = REPO_ROOT / "assets" / "watercolor"

# Watercolor-on-cotton-paper editorial ink specifications (high-contrast & luminous)
WC_INK: dict[str, dict[str, str]] = {
    "galliano-couture": {
        "paper": "#F6EFE4",
        "card": "#FCF8F2",
        "ink": "#201417",
        "muted": "#5A4A4C",
        "accent": "#9A742E",
        "silk": "#7E1F2B",
        "hairline": "#D8C9B8",
    },
    "getty-travertine": {
        "paper": "#F5F0E6",
        "card": "#FCF9F3",
        "ink": "#1C1A17",
        "muted": "#595247",
        "accent": "#7A5D31",
        "silk": "#496573",
        "hairline": "#D5C8B5",
    },
    "beverly-regency": {
        "paper": "#FAF0E9",
        "card": "#FFFAF6",
        "ink": "#15362C",
        "muted": "#4C5E56",
        "accent": "#8F6723",
        "silk": "#C46359",
        "hairline": "#E2CBBF",
    },
}

DEFAULT_TEMPLATE_SPEC: dict = {
    "title": "L'Architecture du Rêve",
    "subtitle": "Where Parisian Couture Romance Meets Roman Travertine & California Light",
    "edition": "MAISON GALLIANO × GETTY ATELIER · WATERCOLOR EDITION · 2026",
    "curator": "Presenter Name",
    "date": "2026",
    "agenda": ["The Vision", "Atelier & Silhouette", "Key Figures", "Curatorial Journey", "Colophon"],
    "sections": [
        {"numeral": "I", "title": "The Vision", "subtitle": "Dramatic romance painted on cotton paper"},
        {"numeral": "II", "title": "The Collection", "subtitle": "Architectural grace & botanical light"},
    ],
    "content": {
        "plate": "PLATE I",
        "eyebrow": "CURATORIAL THESIS",
        "heading": "A Headline That Earns Its Space",
        "summary": "Replace this paragraph with two or three sentences that anchor the narrative of the slide — luminous, poetic, and unhurried.",
        "highlights": [
            "Unique hand-painted watercolor wash on every slide",
            "Generous museum-monograph negative space",
            "Delicate serif typography & gilded accents",
        ],
        "quote": "Beauty begins the moment discipline surrenders to drama.",
    },
    "content_b": {
        "plate": "PLATE II",
        "eyebrow": "ARCHITECTURAL STUDY",
        "heading": "Light, Stone & Botanical Calm",
        "summary": "Pair a second distinct watercolor vignette with your supporting narrative, case study, or visual lookbook notes.",
        "highlights": [
            "Distinct watercolor illustration — never repeated",
            "Balanced editorial two-column gallery proportion",
            "Ready to edit directly in PowerPoint or Keynote",
        ],
        "quote": "Space is the frame that turns a thought into an artifact.",
    },
    "quote": {
        "text": "Elegance is the discipline of leaving only what moves the room.",
        "by": "Maison Galliano × Getty Atelier",
    },
    "quote_b": {
        "text": "Color is sunlight held gently inside wet cotton paper.",
        "by": "Curatorial Monograph",
    },
    "pillars": [
        {"heading": "Couture", "body": "Crimson silk washes, baroque gold flecks, and poetic Parisian romance."},
        {"heading": "Travertine", "body": "Tivoli ochre limestone, Pacific slate washes, and Mediterranean olive ink."},
        {"heading": "Regency", "body": "Martinique emerald banana leaves, blush plaster, and Beverly Hills brass."},
    ],
    "figures": [
        {"value": "14", "label": "UNIQUE PLATES", "desc": "Distinct watercolor artworks per deck"},
        {"value": "3", "label": "ATELIER HOUSES", "desc": "Galliano · Getty · Beverly Hills"},
        {"value": "100%", "label": "EDITABLE TEXT", "desc": "Native 16:9 PowerPoint typography"},
    ],
    "timeline": [
        {"when": "ACT I", "heading": "Palette", "desc": "Pigments & cotton paper"},
        {"when": "ACT II", "heading": "Wash", "desc": "Wet-on-wet organic blooms"},
        {"when": "ACT III", "heading": "Ink & Gold", "desc": "Botanical & arch linework"},
        {"when": "ACT IV", "heading": "Premiere", "desc": "Deck, URL & dossier"},
    ],
    "closing": {"heading": "Thank You", "line": "name@example.com   ·   @atelier   ·   www.example.com"},
}


def _header(c: dict[str, str], label: str, n: int, sid: int = 2) -> list[str]:
    return [
        _rect_shape(sid, "TopHairline", M, 840000, SLIDE_W - 2 * M, 10000, c["hairline"], None),
        _text_box(
            sid + 1, "HeaderLeft", M, 400000, 7200000, 360000,
            [{"text": label.upper(), "size": 10, "color": c["accent"], "tracking": 280}],
        ),
        _text_box(
            sid + 2, "PageNo", SLIDE_W - M - 2000000, 400000, 2000000, 360000,
            [{"text": f"{n:02d}", "size": 11, "color": c["muted"], "align": "r", "tracking": 200}],
        ),
    ]


def _s01_cover(spec: dict, pal: AtelierPalette, c: dict[str, str]) -> tuple[str, list[tuple[str, str]]]:
    shapes = [
        _pic_shape(2, "CoverWC", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _rect_shape(3, "OuterFrame", 380000, 340000, SLIDE_W - 760000, SLIDE_H - 680000, None, c["accent"], 12000),
        _rect_shape(4, "SilkBar", 820000, 3360000, 1150000, 36000, c["silk"], None),
        _text_box(5, "Edition", 820000, 920000, 5800000, 440000, [
            {"text": spec["edition"].upper(), "size": 9.5, "color": c["accent"], "tracking": 240}
        ]),
        _text_box(6, "Title", 800000, 1560000, 5900000, 1650000, [
            {"text": spec["title"], "size": 45, "color": c["ink"], "italic": True}
        ]),
        _text_box(7, "Subtitle", 820000, 3640000, 5400000, 1280000, [
            {"text": spec["subtitle"], "size": 16, "color": c["muted"]}
        ]),
        _text_box(8, "Colophon", 820000, 5660000, 5600000, 420000, [
            {"text": f"{spec['curator']}   ·   {pal.name.upper()}   ·   {spec['date']}",
             "size": 10, "color": c["accent"], "tracking": 180}
        ]),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", "s01_cover.jpg")]


def _s02_contents(spec: dict, c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    split_x = 4950000
    shapes = [
        _pic_shape(2, "BotanicalStrip", "rId2", 0, 0, split_x, SLIDE_H),
        _rect_shape(3, "Rule", split_x, 0, 18000, SLIDE_H, c["hairline"], None),
        _text_box(4, "Eyebrow", split_x + 560000, 520000, 6000000, 360000, [
            {"text": f"EXHIBITION INDEX  ·  {n:02d}", "size": 10, "color": c["accent"], "tracking": 300}
        ]),
        _text_box(5, "Title", split_x + 560000, 920000, 6000000, 760000, [
            {"text": "Contents", "size": 38, "color": c["ink"], "italic": True}
        ]),
        _rect_shape(6, "Silk", split_x + 560000, 1740000, 950000, 30000, c["silk"], None),
    ]
    sid = 10
    for i, item in enumerate(spec["agenda"][:5]):
        y = 2080000 + i * 820000
        shapes.append(_text_box(sid, f"Num{i}", split_x + 560000, y, 760000, 540000,
                                [{"text": f"{i + 1:02d}", "size": 18, "color": c["accent"], "italic": True}]))
        shapes.append(_text_box(sid + 1, f"Item{i}", split_x + 1350000, y, 5200000, 540000,
                                [{"text": item, "size": 21, "color": c["ink"]}], anchor="ctr"))
        shapes.append(_rect_shape(sid + 2, f"Rule{i}", split_x + 560000, y + 660000, 5950000, 9000, c["hairline"], None))
        sid += 3
    return _wrap_slide(c["paper"], shapes), [("rId2", "s02_contents.jpg")]


def _s03_div1(sec: dict, c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    shapes = [
        _pic_shape(2, "Div1WC", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _text_box(3, "Numeral", 800000, 900000, 4800000, 2100000, [
            {"text": sec["numeral"], "size": 124, "color": c["accent"], "italic": True}
        ]),
        _rect_shape(4, "Silk", 820000, 3360000, 1100000, 34000, c["silk"], None),
        _text_box(5, "Eyebrow", 820000, 2900000, 5400000, 360000, [
            {"text": f"CHAPTER  ·  {n:02d}", "size": 10.5, "color": c["accent"], "tracking": 320}
        ]),
        _text_box(6, "Title", 800000, 3640000, 5600000, 2100000, [
            {"text": sec["title"], "size": 42, "color": c["ink"], "italic": True, "space_after": 12},
            {"text": sec["subtitle"], "size": 16, "color": c["muted"]},
        ]),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", "s03_div1.jpg")]


def _spread(ch: dict, c: dict[str, str], n: int, img_name: str, reverse: bool) -> tuple[str, list[tuple[str, str]]]:
    paras = [{"text": "CURATORIAL NOTES", "size": 10, "color": c["accent"], "tracking": 280, "space_after": 12}]
    paras += [{"text": f"◆  {h}", "size": 13.5, "color": c["ink"], "space_after": 10} for h in ch["highlights"]]

    shapes = _header(c, f"{ch['plate']}  ·  {ch['eyebrow']}", n)
    if not reverse:
        shapes += [
            _text_box(10, "Heading", M, 1140000, 5800000, 1950000, [
                {"text": ch["heading"], "size": 31, "color": c["ink"], "italic": True, "space_after": 12},
                {"text": ch["summary"], "size": 14, "color": c["muted"]},
            ]),
            _rect_shape(11, "Card", M, 3260000, 5800000, 2150000, c["card"], c["hairline"], 10000),
            _rect_shape(12, "CardTop", M, 3260000, 5800000, 32000, c["accent"], None),
            _text_box(13, "CardBody", M + 260000, 3480000, 5280000, 1800000, paras),
            _rect_shape(14, "QuoteBar", M, 5660000, 820000, 24000, c["silk"], None),
            _text_box(15, "Quote", M, 5800000, 5800000, 680000, [
                {"text": f'"{ch["quote"]}"', "size": 13.5, "color": c["accent"], "italic": True}
            ]),
            _pic_shape(16, "WCPlate", "rId2", 6980000, 1100000, 4490000, 5260000),
        ]
    else:
        shapes += [
            _pic_shape(10, "WCPlate", "rId2", M, 1100000, 4490000, 5260000),
            _text_box(11, "Heading", 5660000, 1140000, 5810000, 1950000, [
                {"text": ch["heading"], "size": 31, "color": c["ink"], "italic": True, "space_after": 12},
                {"text": ch["summary"], "size": 14, "color": c["muted"]},
            ]),
            _rect_shape(12, "Card", 5660000, 3260000, 5810000, 2150000, c["card"], c["hairline"], 10000),
            _rect_shape(13, "CardTop", 5660000, 3260000, 5810000, 32000, c["accent"], None),
            _text_box(14, "CardBody", 5920000, 3480000, 5280000, 1800000, paras),
            _rect_shape(15, "QuoteBar", 5660000, 5660000, 820000, 24000, c["silk"], None),
            _text_box(16, "Quote", 5660000, 5800000, 5810000, 680000, [
                {"text": f'"{ch["quote"]}"', "size": 13.5, "color": c["accent"], "italic": True}
            ]),
        ]
    return _wrap_slide(c["paper"], shapes), [("rId2", img_name)]


def _s05_pillars(items: list[dict], c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    """Slide 5: Three cards, each with its OWN unique watercolor botanical painting (rId2, rId3, rId4)."""
    shapes = _header(c, "Three Aesthetic Pillars", n)
    cw, gap = 3380000, 306000
    rids = [("rId2", "s05a_pillar.jpg"), ("rId3", "s05b_pillar.jpg"), ("rId4", "s05c_pillar.jpg")]
    sid = 10
    for i, it in enumerate(items[:3]):
        x = M + i * (cw + gap)
        rid, _ = rids[i]
        shapes += [
            _rect_shape(sid, f"Card{i}", x, 1320000, cw, 4800000, c["card"], c["hairline"], 10000),
            _pic_shape(sid + 1, f"WC{i}", rid, x, 1320000, cw, 1550000),
            _rect_shape(sid + 2, f"Bar{i}", x, 2870000, cw, 28000, c["accent"], None),
            _text_box(sid + 3, f"Body{i}", x + 260000, 3100000, cw - 520000, 2750000, [
                {"text": f"0{i + 1}", "size": 11, "color": c["accent"], "tracking": 300, "space_after": 10},
                {"text": it["heading"], "size": 27, "color": c["ink"], "italic": True, "space_after": 12},
                {"text": it["body"], "size": 13.5, "color": c["muted"]},
            ]),
        ]
        sid += 4
    return _wrap_slide(c["paper"], shapes), rids


def _quote_slide(q: dict, c: dict[str, str], img_name: str) -> tuple[str, list[tuple[str, str]]]:
    shapes = [
        _pic_shape(2, "QuoteWC", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _rect_shape(3, "Frame", 560000, 480000, SLIDE_W - 1120000, SLIDE_H - 960000, None, c["accent"], 11000),
        _rect_shape(4, "Silk", (SLIDE_W - 1050000) // 2, 1950000, 1050000, 32000, c["silk"], None),
        _text_box(5, "Quote", 1800000, 2180000, SLIDE_W - 3600000, 2650000, [
            {"text": f'"{q["text"]}"', "size": 32, "color": c["ink"], "italic": True, "align": "ctr", "space_after": 22},
            {"text": f"—  {q['by'].upper()}", "size": 11, "color": c["accent"], "align": "ctr", "tracking": 240},
        ], anchor="ctr"),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", img_name)]


def _s07_div2(sec: dict, c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    shapes = [
        _pic_shape(2, "Div2WC", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _text_box(3, "Numeral", 5750000, 900000, 5600000, 2100000, [
            {"text": sec["numeral"], "size": 124, "color": c["accent"], "italic": True}
        ]),
        _rect_shape(4, "Silk", 5800000, 3360000, 1100000, 34000, c["silk"], None),
        _text_box(5, "Eyebrow", 5800000, 2900000, 5400000, 360000, [
            {"text": f"CHAPTER  ·  {n:02d}", "size": 10.5, "color": c["accent"], "tracking": 320}
        ]),
        _text_box(6, "Title", 5780000, 3640000, 5600000, 2100000, [
            {"text": sec["title"], "size": 42, "color": c["ink"], "italic": True, "space_after": 12},
            {"text": sec["subtitle"], "size": 16, "color": c["muted"]},
        ]),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", "s07_div2.jpg")]


def _s08_figures(items: list[dict], c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    shapes = [_pic_shape(2, "FigWC", "rId2", 0, 0, SLIDE_W, SLIDE_H)] + _header(c, "Key Figures", n, sid=3)
    cw = (SLIDE_W - 2 * M) // 3
    sid = 10
    for i, it in enumerate(items[:3]):
        x = M + i * cw
        if i:
            shapes.append(_rect_shape(sid, f"Sep{i}", x, 2000000, 9000, 3200000, c["hairline"], None))
            sid += 1
        shapes.append(_text_box(sid, f"Fig{i}", x + 180000, 2100000, cw - 360000, 3100000, [
            {"text": it["value"], "size": 64, "color": c["silk"], "italic": True, "align": "ctr", "space_after": 10},
            {"text": it["label"], "size": 11, "color": c["ink"], "align": "ctr", "tracking": 280, "space_after": 8},
            {"text": it["desc"], "size": 13.5, "color": c["muted"], "align": "ctr"},
        ], anchor="ctr"))
        sid += 1
    return _wrap_slide(c["paper"], shapes), [("rId2", "s08_figures.jpg")]


def _s10_timeline(items: list[dict], c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    shapes = [_pic_shape(2, "TimeWC", "rId2", 0, 0, SLIDE_W, SLIDE_H)] + _header(c, "Curatorial Journey", n, sid=3)
    shapes.append(_rect_shape(10, "Line", M + 280000, 3280000, SLIDE_W - 2 * M - 560000, 12000, c["accent"], None))
    step = (SLIDE_W - 2 * M) // 4
    sid = 11
    for i, it in enumerate(items[:4]):
        x = M + i * step
        shapes += [
            _text_box(sid, f"When{i}", x + 180000, 2240000, step - 240000, 480000,
                      [{"text": it["when"], "size": 21, "color": c["accent"], "italic": True}]),
            _text_box(sid + 1, f"Txt{i}", x + 180000, 3780000, step - 240000, 1600000, [
                {"text": it["heading"], "size": 21, "color": c["ink"], "italic": True, "space_after": 8},
                {"text": it["desc"], "size": 13.5, "color": c["muted"]},
            ]),
        ]
        sid += 2
    return _wrap_slide(c["paper"], shapes), [("rId2", "s10_timeline.jpg")]


def _s12_closing(cl: dict, pal: AtelierPalette, c: dict[str, str]) -> tuple[str, list[tuple[str, str]]]:
    shapes = [
        _pic_shape(2, "CloseWC", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _rect_shape(3, "Frame", 520000, 440000, SLIDE_W - 1040000, SLIDE_H - 880000, None, c["accent"], 12000),
        _text_box(4, "Thanks", 2200000, 2250000, SLIDE_W - 4400000, 1850000, [
            {"text": f"FIN  ·  {pal.name.upper()}", "size": 10.5, "color": c["accent"], "align": "ctr", "tracking": 320, "space_after": 16},
            {"text": cl["heading"], "size": 52, "color": c["ink"], "italic": True, "align": "ctr"},
        ]),
        _rect_shape(5, "Silk", (SLIDE_W - 1050000) // 2, 4220000, 1050000, 34000, c["silk"], None),
        _text_box(6, "Contact", 2200000, 4480000, SLIDE_W - 4400000, 560000,
                  [{"text": cl["line"], "size": 13.5, "color": c["muted"], "align": "ctr", "tracking": 120}]),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", "s12_closing.jpg")]


def build_template_pptx(palette_id: str, output_path: str | Path, spec: dict | None = None) -> Path:
    """Build the 12-slide watercolor editorial PPTX template with 14 unique watercolor plates."""
    pal = get_palette(palette_id)
    c = WC_INK[palette_id]
    s = {**DEFAULT_TEMPLATE_SPEC, **(spec or {})}
    secs = s["sections"]

    wc_dir = WC_BASE_DIR / palette_id
    if not (wc_dir / "s12_closing.jpg").exists():
        generate_deck_watercolor_pack(palette_id, wc_dir, RAW_ART_DIR)

    built = [
        _s01_cover(s, pal, c),
        _s02_contents(s, c, 2),
        _s03_div1(secs[0], c, 3),
        _spread(s["content"], c, 4, "s04_plate_a.jpg", reverse=False),
        _s05_pillars(s["pillars"], c, 5),
        _quote_slide(s["quote"], c, "s06_quote1.jpg"),
        _s07_div2(secs[1], c, 7),
        _s08_figures(s["figures"], c, 8),
        _spread(s["content_b"], c, 9, "s09_plate_b.jpg", reverse=True),
        _s10_timeline(s["timeline"], c, 10),
        _quote_slide(s["quote_b"], c, "s11_quote2.jpg"),
        _s12_closing(s["closing"], pal, c),
    ]
    slides_xml = [b[0] for b in built]
    slide_rels = [b[1] for b in built]

    media_names = [
        "s01_cover.jpg", "s02_contents.jpg", "s03_div1.jpg", "s04_plate_a.jpg",
        "s05a_pillar.jpg", "s05b_pillar.jpg", "s05c_pillar.jpg", "s06_quote1.jpg",
        "s07_div2.jpg", "s08_figures.jpg", "s09_plate_b.jpg", "s10_timeline.jpg",
        "s11_quote2.jpg", "s12_closing.jpg",
    ]
    media_files = {name: wc_dir / name for name in media_names}
    return write_pptx(slides_xml, pal, Path(output_path), media_files=media_files, slide_img_rels=slide_rels)


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate the Watercolor Couture x Getty x Beverly Hills PPT templates.")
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
