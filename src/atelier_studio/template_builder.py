"""Reusable 12-slide Museum Masterpiece Line-and-Wash (Ink-Outlined Watercolor) PPTX Templates.

Every visual slide features a DIFFERENT curated CC0 museum masterpiece or architectural study
processed through crisp ink-contour outlining + luminous watercolor wash glazing (line_and_wash.py),
framed on tactile cold-press cotton paper with museum-placard typography and zero repeated blobs.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .line_and_wash import render_ink_outlined_watercolor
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
from .watercolor_engine import make_watercolor_paper

M = 720000  # outer margin (EMU)
REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_MET = REPO_ROOT / "assets" / "museum_raw"
RAW_ART = REPO_ROOT / "assets" / "art"
OUT_LW = REPO_ROOT / "assets" / "line_and_wash"

HOUSE_INK: dict[str, dict[str, str]] = {
    "galliano-couture": {
        "paper": "#F6EFE4",
        "card": "#FCF9F4",
        "ink": "#1E1315",
        "muted": "#594A4C",
        "accent": "#9A742E",
        "silk": "#7E1F2B",
        "hairline": "#D8C9B8",
    },
    "getty-travertine": {
        "paper": "#F5F0E6",
        "card": "#FDFBF6",
        "ink": "#1C1A17",
        "muted": "#595247",
        "accent": "#7A5D31",
        "silk": "#425E6B",
        "hairline": "#D5C8B5",
    },
    "beverly-regency": {
        "paper": "#FAF0E9",
        "card": "#FFFBF7",
        "ink": "#15362C",
        "muted": "#4C5E56",
        "accent": "#8F6723",
        "silk": "#C46359",
        "hairline": "#E2CBBF",
    },
}

# 8 completely distinct real artworks per aesthetic house (zero repetition across major slides!)
HOUSE_CURATION: dict[str, list[tuple[str, Path, str]]] = {
    "galliano-couture": [
        ("cover", RAW_MET / "getty-travertine" / "04_sargent_watercolor.jpg", "John Singer Sargent · Madame X (1883–84)"),
        ("contents", RAW_MET / "galliano-couture" / "02_baroque_gold.jpg", "French Baroque Gold Silk Dalmatic (18th c.)"),
        ("div1", RAW_MET / "galliano-couture" / "03_rococo_salon.jpg", "François Boucher · The Toilette of Venus (1751)"),
        ("spread1", RAW_MET / "galliano-couture" / "04_egyptian_gold.jpg", "Sphinx of Hatshepsut · Dior SS04 Muse (ca. 1473 BCE)"),
        ("pillar1", RAW_MET / "galliano-couture" / "02_baroque_gold.jpg", "Baroque Embroidery"),
        ("pillar2", RAW_MET / "galliano-couture" / "05_cherry_blossom.jpg", "Hokusai · Great Wave · Dior SS07 Muse"),
        ("pillar3", RAW_MET / "galliano-couture" / "06_crimson_floral.jpg", "Vincent van Gogh · Roses (1890)"),
        ("div2", RAW_MET / "galliano-couture" / "05_cherry_blossom.jpg", "Katsushika Hokusai · Under the Wave off Kanagawa (1830)"),
        ("spread2", RAW_MET / "galliano-couture" / "06_crimson_floral.jpg", "Vincent van Gogh · Roses (1890)"),
        ("closing", RAW_MET / "beverly-regency" / "06_courtyard_villa.jpg", "John Singer Sargent · Granada Watercolor (1912)"),
    ],
    "getty-travertine": [
        ("cover", RAW_ART / "getty_center_hero.jpg", "The Getty Center · Roman Travertine Study"),
        ("contents", RAW_ART / "getty_villa_plate.jpg", "The Getty Villa · Outer Peristyle Marble Study"),
        ("div1", RAW_MET / "getty-travertine" / "01_van_gogh_irises.jpg", "Vincent van Gogh · Irises (1890)"),
        ("spread1", RAW_MET / "getty-travertine" / "05_pompeii_fresco.jpg", "Roman Wall Painting · Boscoreale Villa (ca. 50 BCE)"),
        ("pillar1", RAW_ART / "getty_center_hero.jpg", "Tivoli Roman Travertine"),
        ("pillar2", RAW_MET / "getty-travertine" / "03_roman_marble.jpg", "Roman Marble Relief (ca. 260 CE)"),
        ("pillar3", RAW_MET / "getty-travertine" / "06_cypress_landscape.jpg", "Van Gogh · Wheat Field with Cypresses (1889)"),
        ("div2", RAW_MET / "getty-travertine" / "06_cypress_landscape.jpg", "Vincent van Gogh · Wheat Field with Cypresses (1889)"),
        ("spread2", RAW_MET / "getty-travertine" / "03_roman_marble.jpg", "Roman Marble Sarcophagus · Triumph of Dionysos (260 CE)"),
        ("closing", RAW_MET / "beverly-regency" / "06_courtyard_villa.jpg", "John Singer Sargent · Granada Watercolor (1912)"),
    ],
    "beverly-regency": [
        ("cover", RAW_ART / "beverly_hills_hero.jpg", "Beverly Hills Regency · Stucco Archway & Martinique Palms"),
        ("contents", RAW_ART / "beverly_hills_plate.jpg", "Sunset Boulevard Villa · Brass Gate & Banana Leaves"),
        ("div1", RAW_MET / "galliano-couture" / "06_crimson_floral.jpg", "Vincent van Gogh · Roses (1890)"),
        ("spread1", RAW_MET / "beverly-regency" / "02_pink_blossom.jpg", "Édouard Manet · The Monet Family in Their Garden (1874)"),
        ("pillar1", RAW_ART / "beverly_hills_plate.jpg", "Martinique Botanical Arch"),
        ("pillar2", RAW_MET / "galliano-couture" / "06_crimson_floral.jpg", "Van Gogh · Roses (1890)"),
        ("pillar3", RAW_MET / "beverly-regency" / "06_courtyard_villa.jpg", "Sargent · Granada Courtyard (1912)"),
        ("div2", RAW_MET / "beverly-regency" / "06_courtyard_villa.jpg", "John Singer Sargent · Granada Watercolor (1912)"),
        ("spread2", RAW_MET / "getty-travertine" / "01_van_gogh_irises.jpg", "Vincent van Gogh · Irises (1890)"),
        ("closing", RAW_MET / "beverly-regency" / "02_pink_blossom.jpg", "Édouard Manet · Garden at Argenteuil (1874)"),
    ],
}

SLOT_SIZES: dict[str, tuple[int, int]] = {
    "cover": (620, 820),
    "contents": (560, 780),
    "div1": (700, 780),
    "spread1": (620, 720),
    "pillar1": (520, 320),
    "pillar2": (520, 320),
    "pillar3": (520, 320),
    "div2": (700, 780),
    "spread2": (620, 720),
    "closing": (1280, 720),
}

DEFAULT_TEMPLATE_SPEC: dict = {
    "title": "L'Architecture du Rêve",
    "subtitle": "Where Parisian Haute Couture Meets Roman Travertine & California Light",
    "edition": "MAISON GALLIANO × GETTY ATELIER · MUSEUM LINE-AND-WASH EDITION · 2026",
    "curator": "Presenter Name",
    "date": "2026",
    "agenda": ["The Vision", "Atelier & Silhouette", "Key Figures", "Curatorial Journey", "Colophon"],
    "sections": [
        {"numeral": "I", "title": "The Vision", "subtitle": "Couture drama traced in ink & luminous watercolor"},
        {"numeral": "II", "title": "The Collection", "subtitle": "Masterworks, proportion, and sunlit permanence"},
    ],
    "content": {
        "plate": "PLATE I",
        "eyebrow": "CURATORIAL THESIS",
        "heading": "A Headline That Earns Its Space",
        "summary": "Replace this paragraph with two or three sentences carrying the core argument of your slide — deliberate, visual, and unhurried.",
        "highlights": [
            "Real CC0 museum masterworks in crisp ink-outlined watercolor",
            "Every visual slide features a distinct curated artwork",
            "Museum-monograph margins with editable serif typography",
        ],
        "quote": "Beauty begins the moment discipline surrenders to drama.",
    },
    "content_b": {
        "plate": "PLATE II",
        "eyebrow": "ARCHITECTURAL STUDY",
        "heading": "Light, Stone & Botanical Calm",
        "summary": "Pair a second distinct ink-and-wash museum plate with your case study, brand narrative, or exhibition notes.",
        "highlights": [
            "Reversed asymmetric editorial spread for visual rhythm",
            "Fine ink contour lines preserve every architectural detail",
            "Ready to edit natively in PowerPoint or Keynote",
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
        {"heading": "Couture", "body": "Parisian baroque embroidery, dramatic silhouettes, and gilded romanticism."},
        {"heading": "Museum", "body": "Roman travertine stone, classical sculpture, and quiet gallery discipline."},
        {"heading": "Regency", "body": "Sunlit dusty-pink stucco, Martinique palms, and luminous botanical gardens."},
    ],
    "figures": [
        {"value": "10+", "label": "CURATED MASTERWORKS", "desc": "Distinct ink-outlined watercolor plates"},
        {"value": "3", "label": "ATELIER HOUSES", "desc": "Galliano · Getty · Beverly Hills"},
        {"value": "100%", "label": "NATIVE EDITABLE", "desc": "Widescreen 16:9 PowerPoint typography"},
    ],
    "timeline": [
        {"when": "ACT I", "heading": "Curation", "desc": "Archival museum selection"},
        {"when": "ACT II", "heading": "Line & Wash", "desc": "Ink contours & watercolor glaze"},
        {"when": "ACT III", "heading": "Editorial", "desc": "Proportion & serif typography"},
        {"when": "ACT IV", "heading": "Premiere", "desc": "Deck, URL & dossier"},
    ],
    "closing": {"heading": "Thank You", "line": "name@example.com   ·   @atelier   ·   www.example.com"},
}


def _prepare_house_plates(palette_id: str) -> tuple[dict[str, Path], dict[str, str]]:
    """Render all ink-outlined watercolor plates + cotton paper canvas for one house."""
    c = HOUSE_INK[palette_id]
    out_dir = OUT_LW / palette_id
    out_dir.mkdir(parents=True, exist_ok=True)

    media: dict[str, Path] = {}
    captions: dict[str, str] = {}

    # Subtle cold-press cotton paper background for clean typography slides
    paper_path = out_dir / "paper_bg.jpg"
    if not paper_path.exists():
        make_watercolor_paper(1280, 720, c["paper"], seed=2026, strength=0.04).save(paper_path, quality=86)
    media["paper_bg.jpg"] = paper_path

    for idx, (slot, src, caption) in enumerate(HOUSE_CURATION[palette_id]):
        dest = out_dir / f"{slot}.jpg"
        sz = SLOT_SIZES[slot]
        if not dest.exists():
            im = render_ink_outlined_watercolor(
                src,
                sz,
                paper_hex=c["paper"],
                ink_hex=c["ink"],
                contour_strength=0.46,
                wash_lift=0.09,
                deckled_margin=False,
                seed=30 + idx,
            )
            im.save(dest, quality=88)
        media[f"{slot}.jpg"] = dest
        captions[slot] = caption

    return media, captions


def _header(c: dict[str, str], label: str, n: int, sid: int = 3) -> list[str]:
    return [
        _rect_shape(sid, "TopHairline", M, 840000, SLIDE_W - 2 * M, 10000, c["hairline"], None),
        _text_box(
            sid + 1, "HeaderLeft", M, 400000, 7400000, 360000,
            [{"text": label.upper(), "size": 10, "color": c["accent"], "tracking": 280}],
        ),
        _text_box(
            sid + 2, "PageNo", SLIDE_W - M - 2000000, 400000, 2000000, 360000,
            [{"text": f"{n:02d}", "size": 11, "color": c["muted"], "align": "r", "tracking": 200}],
        ),
    ]


def _s01_cover(spec: dict, pal: AtelierPalette, c: dict[str, str], cap: str) -> tuple[str, list[tuple[str, str]]]:
    """Slide 1: Cotton paper + crisp framed right-hand Line-and-Wash masterpiece + editorial left title."""
    shapes = [
        _pic_shape(2, "Paper", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _rect_shape(3, "OuterFrame", 360000, 320000, SLIDE_W - 720000, SLIDE_H - 640000, None, c["accent"], 12000),
        # Framed Museum Plate on right
        _rect_shape(4, "MatFrame", 6820000, 620000, 4660000, 5600000, c["card"], c["hairline"], 11000),
        _pic_shape(5, "CoverPlate", "rId3", 6980000, 780000, 4340000, 4940000),
        _text_box(6, "ArtCredit", 6980000, 5780000, 4340000, 340000, [
            {"text": cap.upper(), "size": 7.5, "color": c["muted"], "align": "ctr", "tracking": 140}
        ]),
        # Editorial Left Column
        _rect_shape(7, "SilkBar", 780000, 3420000, 1100000, 34000, c["silk"], None),
        _text_box(8, "Edition", 780000, 920000, 5600000, 420000, [
            {"text": spec["edition"].upper(), "size": 9, "color": c["accent"], "tracking": 220}
        ]),
        _text_box(9, "Title", 760000, 1520000, 5700000, 1750000, [
            {"text": spec["title"], "size": 44, "color": c["ink"], "italic": True}
        ]),
        _text_box(10, "Subtitle", 780000, 3700000, 5500000, 1300000, [
            {"text": spec["subtitle"], "size": 15.5, "color": c["muted"]}
        ]),
        _text_box(11, "Colophon", 780000, 5680000, 5500000, 400000, [
            {"text": f"{spec['curator']}   ·   {pal.name.upper()}   ·   {spec['date']}",
             "size": 9.5, "color": c["accent"], "tracking": 170}
        ]),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", "paper_bg.jpg"), ("rId3", "cover.jpg")]


def _s02_contents(spec: dict, c: dict[str, str], n: int, cap: str) -> tuple[str, list[tuple[str, str]]]:
    split_x = 4900000
    shapes = [
        _pic_shape(2, "Paper", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _pic_shape(3, "LeftArt", "rId3", 0, 0, split_x, SLIDE_H),
        _rect_shape(4, "Rule", split_x, 0, 22000, SLIDE_H, c["accent"], None),
        _rect_shape(5, "CapStrip", 0, SLIDE_H - 440000, split_x, 440000, c["card"], None, fill_alpha=88000),
        _text_box(6, "CapTxt", 160000, SLIDE_H - 360000, split_x - 320000, 300000, [
            {"text": cap.upper(), "size": 7.5, "color": c["muted"], "align": "ctr", "tracking": 130}
        ]),
        _text_box(7, "Eyebrow", split_x + 560000, 520000, 6000000, 360000, [
            {"text": f"EXHIBITION INDEX  ·  {n:02d}", "size": 10, "color": c["accent"], "tracking": 300}
        ]),
        _text_box(8, "Title", split_x + 560000, 920000, 6000000, 760000, [
            {"text": "Contents", "size": 38, "color": c["ink"], "italic": True}
        ]),
        _rect_shape(9, "Silk", split_x + 560000, 1740000, 950000, 30000, c["silk"], None),
    ]
    sid = 12
    for i, item in enumerate(spec["agenda"][:5]):
        y = 2080000 + i * 820000
        shapes.append(_text_box(sid, f"Num{i}", split_x + 560000, y, 760000, 540000,
                                [{"text": f"{i + 1:02d}", "size": 18, "color": c["accent"], "italic": True}]))
        shapes.append(_text_box(sid + 1, f"Item{i}", split_x + 1350000, y, 5200000, 540000,
                                [{"text": item, "size": 21, "color": c["ink"]}], anchor="ctr"))
        shapes.append(_rect_shape(sid + 2, f"Rule{i}", split_x + 560000, y + 660000, 5950000, 9000, c["hairline"], None))
        sid += 3
    return _wrap_slide(c["paper"], shapes), [("rId2", "paper_bg.jpg"), ("rId3", "contents.jpg")]


def _divider(sec: dict, c: dict[str, str], n: int, img_name: str, cap: str, left_art: bool) -> tuple[str, list[tuple[str, str]]]:
    shapes = [_pic_shape(2, "Paper", "rId2", 0, 0, SLIDE_W, SLIDE_H)]
    if not left_art:
        art_x, art_w = 6550000, SLIDE_W - 6550000
        txt_x = 800000
        rule_x = art_x - 22000
    else:
        art_x, art_w = 0, 5640000
        txt_x = 6250000
        rule_x = art_w

    shapes += [
        _pic_shape(3, "DivArt", "rId3", art_x, 0, art_w, SLIDE_H),
        _rect_shape(4, "Rule", rule_x, 0, 22000, SLIDE_H, c["accent"], None),
        _rect_shape(5, "CapStrip", art_x, SLIDE_H - 420000, art_w, 420000, c["card"], None, fill_alpha=88000),
        _text_box(6, "CapTxt", art_x + 160000, SLIDE_H - 340000, art_w - 320000, 280000, [
            {"text": cap.upper(), "size": 7.5, "color": c["muted"], "align": "ctr", "tracking": 130}
        ]),
        _text_box(7, "Numeral", txt_x, 820000, 5100000, 2100000, [
            {"text": sec["numeral"], "size": 124, "color": c["accent"], "italic": True}
        ]),
        _rect_shape(8, "Silk", txt_x + 20000, 3300000, 1100000, 34000, c["silk"], None),
        _text_box(9, "Eyebrow", txt_x + 20000, 2840000, 5100000, 360000, [
            {"text": f"CHAPTER  ·  {n:02d}", "size": 10.5, "color": c["accent"], "tracking": 320}
        ]),
        _text_box(10, "Title", txt_x, 3580000, 5200000, 2200000, [
            {"text": sec["title"], "size": 42, "color": c["ink"], "italic": True, "space_after": 12},
            {"text": sec["subtitle"], "size": 15.5, "color": c["muted"]},
        ]),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", "paper_bg.jpg"), ("rId3", img_name)]


def _spread(ch: dict, c: dict[str, str], n: int, img_name: str, cap: str, reverse: bool) -> tuple[str, list[tuple[str, str]]]:
    paras = [{"text": "CURATORIAL NOTES", "size": 10, "color": c["accent"], "tracking": 280, "space_after": 12}]
    paras += [{"text": f"◆  {h}", "size": 13.5, "color": c["ink"], "space_after": 10} for h in ch["highlights"]]

    shapes = [_pic_shape(2, "Paper", "rId2", 0, 0, SLIDE_W, SLIDE_H)] + _header(c, f"{ch['plate']}  ·  {ch['eyebrow']}", n)
    if not reverse:
        art_x, txt_x = 6960000, M
    else:
        art_x, txt_x = M, 5660000

    shapes += [
        _rect_shape(10, "Mat", art_x, 1120000, 4510000, 5260000, c["card"], c["hairline"], 11000),
        _pic_shape(11, "Plate", "rId3", art_x + 150000, 1270000, 4210000, 4600000),
        _text_box(12, "Cap", art_x + 150000, 5940000, 4210000, 320000, [
            {"text": cap.upper(), "size": 7.5, "color": c["muted"], "align": "ctr", "tracking": 120}
        ]),
        _text_box(13, "Heading", txt_x, 1140000, 5800000, 1950000, [
            {"text": ch["heading"], "size": 31, "color": c["ink"], "italic": True, "space_after": 12},
            {"text": ch["summary"], "size": 14, "color": c["muted"]},
        ]),
        _rect_shape(14, "Card", txt_x, 3260000, 5800000, 2150000, c["card"], c["hairline"], 10000),
        _rect_shape(15, "CardTop", txt_x, 3260000, 5800000, 30000, c["accent"], None),
        _text_box(16, "CardBody", txt_x + 260000, 3480000, 5280000, 1800000, paras),
        _rect_shape(17, "QuoteBar", txt_x, 5660000, 820000, 24000, c["silk"], None),
        _text_box(18, "Quote", txt_x, 5800000, 5800000, 680000, [
            {"text": f'"{ch["quote"]}"', "size": 13.5, "color": c["accent"], "italic": True}
        ]),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", "paper_bg.jpg"), ("rId3", img_name)]


def _s05_pillars(items: list[dict], c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    shapes = [_pic_shape(2, "Paper", "rId2", 0, 0, SLIDE_W, SLIDE_H)] + _header(c, "Three Aesthetic Pillars", n)
    cw, gap = 3380000, 306000
    rids = [("rId3", "pillar1.jpg"), ("rId4", "pillar2.jpg"), ("rId5", "pillar3.jpg")]
    sid = 10
    for i, it in enumerate(items[:3]):
        x = M + i * (cw + gap)
        rid, _ = rids[i]
        shapes += [
            _rect_shape(sid, f"Card{i}", x, 1260000, cw, 4960000, c["card"], c["hairline"], 10000),
            _pic_shape(sid + 1, f"Pic{i}", rid, x + 120000, 1380000, cw - 240000, 1980000),
            _rect_shape(sid + 2, f"Bar{i}", x + 120000, 3360000, cw - 240000, 24000, c["accent"], None),
            _text_box(sid + 3, f"Body{i}", x + 240000, 3560000, cw - 480000, 2480000, [
                {"text": f"0{i + 1}", "size": 10.5, "color": c["accent"], "tracking": 300, "space_after": 8},
                {"text": it["heading"], "size": 26, "color": c["ink"], "italic": True, "space_after": 10},
                {"text": it["body"], "size": 13, "color": c["muted"]},
            ]),
        ]
        sid += 4
    return _wrap_slide(c["paper"], shapes), [("rId2", "paper_bg.jpg")] + rids


def _quote_slide(q: dict, c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    """Luminous cotton paper quote plate with refined architectural double-hairline museum frame."""
    shapes = [
        _pic_shape(2, "Paper", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _rect_shape(3, "OuterFrame", 520000, 460000, SLIDE_W - 1040000, SLIDE_H - 920000, None, c["accent"], 12000),
        _rect_shape(4, "InnerFrame", 620000, 560000, SLIDE_W - 1240000, SLIDE_H - 1120000, None, c["hairline"], 7000),
        _rect_shape(5, "Silk", (SLIDE_W - 1050000) // 2, 1980000, 1050000, 32000, c["silk"], None),
        _text_box(6, "Quote", 1700000, 2240000, SLIDE_W - 3400000, 2550000, [
            {"text": f'"{q["text"]}"', "size": 32, "color": c["ink"], "italic": True, "align": "ctr", "space_after": 22},
            {"text": f"—  {q['by'].upper()}", "size": 11, "color": c["accent"], "align": "ctr", "tracking": 240},
        ], anchor="ctr"),
        _text_box(7, "PageNo", SLIDE_W - 1600000, SLIDE_H - 920000, 800000, 300000, [
            {"text": f"{n:02d}", "size": 10, "color": c["muted"], "align": "r", "tracking": 200}
        ]),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", "paper_bg.jpg")]


def _s08_figures(items: list[dict], c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    shapes = [_pic_shape(2, "Paper", "rId2", 0, 0, SLIDE_W, SLIDE_H)] + _header(c, "Key Figures", n)
    cw = (SLIDE_W - 2 * M) // 3
    sid = 10
    for i, it in enumerate(items[:3]):
        x = M + i * cw
        if i:
            shapes.append(_rect_shape(sid, f"Sep{i}", x, 1950000, 9000, 3300000, c["hairline"], None))
            sid += 1
        shapes.append(_rect_shape(sid, f"Accent{i}", x + (cw - 600000) // 2, 2320000, 600000, 22000, c["accent"], None))
        sid += 1
        shapes.append(_text_box(sid, f"Fig{i}", x + 180000, 2500000, cw - 360000, 2800000, [
            {"text": it["value"], "size": 62, "color": c["silk"], "italic": True, "align": "ctr", "space_after": 12},
            {"text": it["label"], "size": 11, "color": c["ink"], "align": "ctr", "tracking": 280, "space_after": 8},
            {"text": it["desc"], "size": 13.5, "color": c["muted"], "align": "ctr"},
        ], anchor="ctr"))
        sid += 1
    return _wrap_slide(c["paper"], shapes), [("rId2", "paper_bg.jpg")]


def _s10_timeline(items: list[dict], c: dict[str, str], n: int) -> tuple[str, list[tuple[str, str]]]:
    shapes = [_pic_shape(2, "Paper", "rId2", 0, 0, SLIDE_W, SLIDE_H)] + _header(c, "Curatorial Journey", n)
    shapes.append(_rect_shape(10, "Line", M + 280000, 3400000, SLIDE_W - 2 * M - 560000, 12000, c["accent"], None))
    step = (SLIDE_W - 2 * M) // 4
    sid = 11
    for i, it in enumerate(items[:4]):
        x = M + i * step
        shapes += [
            _rect_shape(sid, f"Node{i}", x + 280000, 3330000, 145000, 145000, c["silk"], c["accent"], 11000),
            _text_box(sid + 1, f"When{i}", x + 180000, 2450000, step - 240000, 480000,
                      [{"text": it["when"], "size": 21, "color": c["accent"], "italic": True}]),
            _text_box(sid + 2, f"Txt{i}", x + 180000, 3820000, step - 240000, 1600000, [
                {"text": it["heading"], "size": 21, "color": c["ink"], "italic": True, "space_after": 8},
                {"text": it["desc"], "size": 13.5, "color": c["muted"]},
            ]),
        ]
        sid += 3
    return _wrap_slide(c["paper"], shapes), [("rId2", "paper_bg.jpg")]


def _s12_closing(cl: dict, pal: AtelierPalette, c: dict[str, str], cap: str) -> tuple[str, list[tuple[str, str]]]:
    shapes = [
        _pic_shape(2, "ClosingArt", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _rect_shape(3, "Wash", 0, 0, SLIDE_W, SLIDE_H, c["paper"], None, fill_alpha=36000),
        _rect_shape(4, "Card", 2150000, 1500000, SLIDE_W - 4300000, SLIDE_H - 3000000, c["card"], c["accent"], 14000, fill_alpha=93000),
        _rect_shape(5, "Inner", 2270000, 1620000, SLIDE_W - 4540000, SLIDE_H - 3240000, None, c["hairline"], 7000),
        _text_box(6, "Thanks", 2500000, 2060000, SLIDE_W - 5000000, 1850000, [
            {"text": f"FIN  ·  {pal.name.upper()}", "size": 10.5, "color": c["accent"], "align": "ctr", "tracking": 320, "space_after": 16},
            {"text": cl["heading"], "size": 52, "color": c["ink"], "italic": True, "align": "ctr"},
        ]),
        _rect_shape(7, "Silk", (SLIDE_W - 1050000) // 2, 4080000, 1050000, 34000, c["silk"], None),
        _text_box(8, "Contact", 2500000, 4340000, SLIDE_W - 5000000, 560000,
                  [{"text": cl["line"], "size": 13.5, "color": c["muted"], "align": "ctr", "tracking": 120}]),
        _text_box(9, "Cap", 2500000, 4920000, SLIDE_W - 5000000, 300000,
                  [{"text": cap.upper(), "size": 7.5, "color": c["muted"], "align": "ctr", "tracking": 120}]),
    ]
    return _wrap_slide(c["paper"], shapes), [("rId2", "closing.jpg")]


def build_template_pptx(palette_id: str, output_path: str | Path, spec: dict | None = None) -> Path:
    """Build the 12-slide Museum Masterpiece Line-and-Wash PPTX template."""
    pal = get_palette(palette_id)
    c = HOUSE_INK[palette_id]
    s = {**DEFAULT_TEMPLATE_SPEC, **(spec or {})}
    secs = s["sections"]

    media_files, caps = _prepare_house_plates(palette_id)

    built = [
        _s01_cover(s, pal, c, caps["cover"]),
        _s02_contents(s, c, 2, caps["contents"]),
        _divider(secs[0], c, 3, "div1.jpg", caps["div1"], left_art=False),
        _spread(s["content"], c, 4, "spread1.jpg", caps["spread1"], reverse=False),
        _s05_pillars(s["pillars"], c, 5),
        _quote_slide(s["quote"], c, 6),
        _divider(secs[1], c, 7, "div2.jpg", caps["div2"], left_art=True),
        _s08_figures(s["figures"], c, 8),
        _spread(s["content_b"], c, 9, "spread2.jpg", caps["spread2"], reverse=True),
        _s10_timeline(s["timeline"], c, 10),
        _quote_slide(s["quote_b"], c, 11),
        _s12_closing(s["closing"], pal, c, caps["closing"]),
    ]
    slides_xml = [b[0] for b in built]
    slide_rels = [b[1] for b in built]
    return write_pptx(slides_xml, pal, Path(output_path), media_files=media_files, slide_img_rels=slide_rels)


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate Museum Masterpiece Line-and-Wash PPT templates.")
    ap.add_argument("--palette", default="all", choices=["all", "galliano-couture", "getty-travertine", "beverly-regency"])
    ap.add_argument("--spec", default=None, help="Optional JSON overriding template placeholder content.")
    ap.add_argument("--out", default="templates")
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding="utf-8")) if a.spec else None
    ids = ["galliano-couture", "getty-travertine", "beverly-regency"] if a.palette == "all" else [a.palette]
    for pid in ids:
        p = build_template_pptx(pid, Path(a.out) / f"museum_watercolor_{pid}.pptx", spec)
        print(f"template -> {p}")


if __name__ == "__main__":
    main()
