"""Reusable 12-slide Couture x Getty x Beverly Hills PowerPoint TEMPLATE with embedded fine-art photography."""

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

M = 720000  # outer margin (EMU)
ART_DIR = Path(__file__).resolve().parents[2] / "assets" / "art"

DEFAULT_TEMPLATE_SPEC: dict = {
    "title": "L'Architecture du Rêve",
    "subtitle": "Where Haute Couture Drama Meets Roman Travertine & California Light",
    "edition": "MAISON GALLIANO × GETTY ATELIER · PRESENTATION · 2026",
    "curator": "Presenter Name",
    "date": "2026",
    "agenda": ["The Vision", "Atelier & Silhouette", "Key Figures", "Curatorial Journey", "Colophon"],
    "sections": [
        {"numeral": "I", "title": "The Vision", "subtitle": "Dramatic tension framed in timeless stone"},
        {"numeral": "II", "title": "The Collection", "subtitle": "Craft, proportion, and sunlit permanence"},
    ],
    "content": {
        "plate": "PLATE I",
        "eyebrow": "CURATORIAL THESIS",
        "heading": "A Headline That Earns Its Space",
        "summary": "Replace this paragraph with two or three sentences that anchor the narrative of the slide — crisp, deliberate, and unhurried.",
        "highlights": [
            "Sculptural silhouette & editorial focal point",
            "Generous architectural negative space",
            "Restrained baroque gold & silk accents",
        ],
        "quote": "Beauty begins the moment discipline surrenders to drama.",
    },
    "quote": {
        "text": "Elegance is the discipline of leaving only what moves the room.",
        "by": "Maison Galliano × Getty Atelier",
    },
    "pillars": [
        {"heading": "Couture", "body": "Theatrical chiaroscuro, bias-cut silk tension, and gilded embroidery from Dior's Galliano era."},
        {"heading": "Travertine", "body": "Sun-washed Italian limestone geometry and quiet museum clarity from The Getty Center."},
        {"heading": "Regency", "body": "Dusty-pink stucco, Martinique emerald palms, and polished brass from Beverly Hills."},
    ],
    "figures": [
        {"value": "94%", "label": "AUDIENCE RECALL", "desc": "Measured across editorial story decks"},
        {"value": "3.8×", "label": "VISUAL DEPTH", "desc": "Full-bleed photography & gallery grid"},
        {"value": "12", "label": "CURATED PLATES", "desc": "Ready-to-edit widescreen layouts"},
    ],
    "timeline": [
        {"when": "ACT I", "heading": "Research", "desc": "Archival motifs & palette"},
        {"when": "ACT II", "heading": "Silhouette", "desc": "Editorial layout & framing"},
        {"when": "ACT III", "heading": "Atelier", "desc": "Photography & typography"},
        {"when": "ACT IV", "heading": "Premiere", "desc": "Deck, URL & dossier"},
    ],
    "closing": {"heading": "Thank You", "line": "name@example.com   ·   @atelier   ·   www.example.com"},
}


def _header(pal: AtelierPalette, label: str, n: int, sid: int = 2) -> list[str]:
    return [
        _rect_shape(sid, "TopHairline", M, 840000, SLIDE_W - 2 * M, 11000, pal.hairline, None),
        _text_box(
            sid + 1, "HeaderLeft", M, 400000, 7200000, 360000,
            [{"text": label.upper(), "size": 10, "color": pal.accent_text, "tracking": 280}],
        ),
        _text_box(
            sid + 2, "PageNo", SLIDE_W - M - 2000000, 400000, 2000000, 360000,
            [{"text": f"{n:02d}", "size": 11, "color": pal.muted, "align": "r", "tracking": 200}],
        ),
    ]


def _photo_cover(spec: dict, pal: AtelierPalette) -> tuple[str, list[tuple[str, str]]]:
    """Slide 1: Full-bleed hero artwork with subtle frosted left veil & gilded editorial framing."""
    is_dark = pal.id == "galliano-couture"
    veil_alpha = 42000 if is_dark else 64000
    shapes = [
        _pic_shape(2, "HeroArt", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        # Soft editorial veil over left 49% so serif text reads effortlessly over travertine/stucco/velvet
        _rect_shape(3, "LeftVeil", 0, 0, 5950000, SLIDE_H, pal.bg, None, fill_alpha=veil_alpha),
        # Outer gilded couture frame
        _rect_shape(4, "OuterFrame", 380000, 340000, SLIDE_W - 760000, SLIDE_H - 680000, None, pal.accent, 14000),
        _rect_shape(5, "InnerFrame", 460000, 420000, SLIDE_W - 920000, SLIDE_H - 840000, None, pal.hairline, 7000),
        # Silk accent bar
        _rect_shape(6, "SilkBar", 820000, 3320000, 1150000, 40000, pal.accent_secondary, None),
        _text_box(7, "Edition", 820000, 920000, 5000000, 450000, [
            {"text": spec["edition"].upper(), "size": 9.5, "color": pal.accent_text, "tracking": 260}
        ]),
        _text_box(8, "Title", 800000, 1550000, 5100000, 1650000, [
            {"text": spec["title"], "size": 44, "color": pal.ink, "italic": True}
        ]),
        _text_box(9, "Subtitle", 820000, 3600000, 4900000, 1300000, [
            {"text": spec["subtitle"], "size": 16, "color": pal.ink if not is_dark else pal.muted}
        ]),
        _text_box(10, "Colophon", 820000, 5650000, 5000000, 420000, [
            {"text": f"{spec['curator']}   ·   {pal.name.upper()}   ·   {spec['date']}",
             "size": 10, "color": pal.accent_text, "tracking": 180}
        ]),
    ]
    return _wrap_slide(pal.bg, shapes), [("rId2", "hero.jpg")]


def _editorial_agenda(spec: dict, pal: AtelierPalette, n: int) -> tuple[str, list[tuple[str, str]]]:
    """Slide 2: Full-bleed vertical art plate on left 41% + numbered couture contents on right."""
    split_x = 4950000
    shapes = [
        _pic_shape(2, "LeftArt", "rId2", 0, 0, split_x, SLIDE_H),
        _rect_shape(3, "GoldEdge", split_x, 0, 26000, SLIDE_H, pal.accent, None),
        _text_box(4, "Eyebrow", split_x + 560000, 520000, 6000000, 360000, [
            {"text": f"EXHIBITION INDEX  ·  {n:02d}", "size": 10, "color": pal.accent_text, "tracking": 300}
        ]),
        _text_box(5, "Title", split_x + 560000, 920000, 6000000, 760000, [
            {"text": "Contents", "size": 38, "color": pal.ink, "italic": True}
        ]),
        _rect_shape(6, "Silk", split_x + 560000, 1740000, 950000, 32000, pal.accent_secondary, None),
    ]
    sid = 10
    for i, item in enumerate(spec["agenda"][:5]):
        y = 2080000 + i * 820000
        shapes.append(_text_box(sid, f"Num{i}", split_x + 560000, y, 760000, 540000,
                                [{"text": f"{i + 1:02d}", "size": 18, "color": pal.accent_text, "italic": True}]))
        shapes.append(_text_box(sid + 1, f"Item{i}", split_x + 1350000, y, 5200000, 540000,
                                [{"text": item, "size": 21, "color": pal.ink}], anchor="ctr"))
        shapes.append(_rect_shape(sid + 2, f"Rule{i}", split_x + 560000, y + 660000, 5950000, 9000, pal.hairline, None))
        sid += 3
    return _wrap_slide(pal.bg, shapes), [("rId2", "plate.jpg")]


def _photo_divider(sec: dict, pal: AtelierPalette, n: int) -> tuple[str, list[tuple[str, str]]]:
    """Slides 3 & 7: Monumental asymmetric chapter divider with vertical art panel on right."""
    photo_x = 6900000
    shapes = [
        _pic_shape(2, "RightArt", "rId2", photo_x, 0, SLIDE_W - photo_x, SLIDE_H),
        _rect_shape(3, "GoldRule", photo_x - 26000, 0, 26000, SLIDE_H, pal.accent, None),
        # Oversized subtle numeral watermark
        _text_box(4, "Numeral", 760000, 760000, 5400000, 2200000, [
            {"text": sec["numeral"], "size": 124, "color": pal.accent, "italic": True}
        ]),
        _rect_shape(5, "Silk", 820000, 3250000, 1100000, 38000, pal.accent_secondary, None),
        _text_box(6, "Eyebrow", 820000, 2800000, 5400000, 360000, [
            {"text": f"CHAPTER  ·  {n:02d}", "size": 10.5, "color": pal.accent_text, "tracking": 320}
        ]),
        _text_box(7, "Title", 800000, 3550000, 5500000, 2200000, [
            {"text": sec["title"], "size": 42, "color": pal.ink, "italic": True, "space_after": 12},
            {"text": sec["subtitle"], "size": 16, "color": pal.muted},
        ]),
    ]
    return _wrap_slide(pal.bg, shapes), [("rId2", "plate.jpg")]


def _editorial_spread(ch: dict, pal: AtelierPalette, n: int, reverse: bool = False) -> tuple[str, list[tuple[str, str]]]:
    """Slides 4 & 9: Magazine spread pairing framed vertical art plate with curatorial placard & pull-quote."""
    paras = [{"text": "CURATORIAL NOTES", "size": 10, "color": pal.accent_text, "tracking": 280, "space_after": 12}]
    paras += [{"text": f"◆  {h}", "size": 13.5, "color": pal.ink, "space_after": 10} for h in ch["highlights"]]

    shapes = _header(pal, f"{ch['plate']}  ·  {ch['eyebrow']}", n)
    if not reverse:
        # Left text + placard; Right framed vertical gallery photograph
        shapes += [
            _text_box(10, "Heading", M, 1140000, 5800000, 1950000, [
                {"text": ch["heading"], "size": 31, "color": pal.ink, "italic": True, "space_after": 12},
                {"text": ch["summary"], "size": 14, "color": pal.muted},
            ]),
            _rect_shape(11, "Card", M, 3260000, 5800000, 2150000, pal.surface, pal.hairline, 11000),
            _rect_shape(12, "CardTop", M, 3260000, 5800000, 38000, pal.accent, None),
            _text_box(13, "CardBody", M + 260000, 3480000, 5280000, 1800000, paras),
            _rect_shape(14, "QuoteBar", M, 5660000, 820000, 26000, pal.accent_secondary, None),
            _text_box(15, "Quote", M, 5800000, 5800000, 680000, [
                {"text": f'"{ch["quote"]}"', "size": 13.5, "color": pal.accent_text, "italic": True}
            ]),
            # Right framed museum plate
            _rect_shape(16, "ArtFrame", 6980000, 1140000, 4490000, 5180000, pal.surface, pal.accent, 12700),
            _pic_shape(17, "ArtPlate", "rId2", 7120000, 1280000, 4210000, 4900000),
        ]
    else:
        # Left framed gallery photograph; Right editorial narrative + placard
        shapes += [
            _rect_shape(10, "ArtFrame", M, 1140000, 4490000, 5180000, pal.surface, pal.accent, 12700),
            _pic_shape(11, "ArtPlate", "rId2", M + 140000, 1280000, 4210000, 4900000),
            _text_box(12, "Heading", 5660000, 1140000, 5810000, 1950000, [
                {"text": ch["heading"], "size": 31, "color": pal.ink, "italic": True, "space_after": 12},
                {"text": ch["summary"], "size": 14, "color": pal.muted},
            ]),
            _rect_shape(13, "Card", 5660000, 3260000, 5810000, 2150000, pal.surface, pal.hairline, 11000),
            _rect_shape(14, "CardTop", 5660000, 3260000, 5810000, 38000, pal.accent, None),
            _text_box(15, "CardBody", 5920000, 3480000, 5280000, 1800000, paras),
            _rect_shape(16, "QuoteBar", 5660000, 5660000, 820000, 26000, pal.accent_secondary, None),
            _text_box(17, "Quote", 5660000, 5800000, 5810000, 680000, [
                {"text": f'"{ch["quote"]}"', "size": 13.5, "color": pal.accent_text, "italic": True}
            ]),
        ]
    return _wrap_slide(pal.bg, shapes), [("rId2", "plate.jpg")]


def _pillars(items: list[dict], pal: AtelierPalette, n: int) -> tuple[str, list[tuple[str, str]]]:
    """Slide 5: Three museum cards topped with distinct cropped art header ribbons."""
    shapes = _header(pal, "Three Aesthetic Pillars", n)
    cw, gap = 3380000, 306000
    crops = [(0, 20000, 55000, 20000), (28000, 15000, 28000, 25000), (55000, 20000, 0, 20000)]
    sid = 10
    for i, it in enumerate(items[:3]):
        x = M + i * (cw + gap)
        cl, ct, cr, cb = crops[i]
        shapes += [
            _rect_shape(sid, f"Card{i}", x, 1320000, cw, 4800000, pal.surface, pal.hairline, 11000),
            _pic_shape(sid + 1, f"Strip{i}", "rId2", x, 1320000, cw, 1380000, cl, ct, cr, cb),
            _rect_shape(sid + 2, f"Bar{i}", x, 2700000, cw, 34000, pal.accent, None),
            _text_box(sid + 3, f"Body{i}", x + 260000, 2960000, cw - 520000, 2900000, [
                {"text": f"0{i + 1}", "size": 11, "color": pal.accent_text, "tracking": 300, "space_after": 10},
                {"text": it["heading"], "size": 27, "color": pal.ink, "italic": True, "space_after": 12},
                {"text": it["body"], "size": 13.5, "color": pal.muted},
            ]),
        ]
        sid += 4
    return _wrap_slide(pal.bg, shapes), [("rId2", "hero.jpg")]


def _photo_quote(q: dict, pal: AtelierPalette, n: int) -> tuple[str, list[tuple[str, str]]]:
    """Slides 6 & 11: Full-bleed atmospheric photograph behind a translucent frosted museum plaque."""
    shapes = [
        _pic_shape(2, "BgArt", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        # Soft full-bleed dim/tint wash
        _rect_shape(3, "Wash", 0, 0, SLIDE_W, SLIDE_H, pal.bg, None, fill_alpha=45000),
        # Centered translucent plaque
        _rect_shape(4, "Plaque", 1550000, 1450000, SLIDE_W - 3100000, SLIDE_H - 2900000, pal.surface, pal.accent, 14000, fill_alpha=90000),
        _rect_shape(5, "Inner", 1670000, 1570000, SLIDE_W - 3340000, SLIDE_H - 3140000, None, pal.hairline, 7000),
        _rect_shape(6, "Silk", (SLIDE_W - 1000000) // 2, 2020000, 1000000, 34000, pal.accent_secondary, None),
        _text_box(7, "Quote", 2100000, 2240000, SLIDE_W - 4200000, 2600000, [
            {"text": f'"{q["text"]}"', "size": 30, "color": pal.ink, "italic": True, "align": "ctr", "space_after": 22},
            {"text": f"—  {q['by'].upper()}", "size": 11, "color": pal.accent_text, "align": "ctr", "tracking": 240},
        ], anchor="ctr"),
    ]
    return _wrap_slide(pal.bg, shapes), [("rId2", "hero.jpg")]


def _figures(items: list[dict], pal: AtelierPalette, n: int) -> tuple[str, list[tuple[str, str]]]:
    """Slide 8: Architectural top panoramic art ribbon + 3 monumental italic metrics."""
    shapes = _header(pal, "Key Figures", n)
    shapes += [
        _pic_shape(10, "Banner", "rId2", M, 1140000, SLIDE_W - 2 * M, 1280000, 0, 25000, 0, 35000),
        _rect_shape(11, "BannerLine", M, 2420000, SLIDE_W - 2 * M, 32000, pal.accent, None),
    ]
    cw = (SLIDE_W - 2 * M) // 3
    sid = 15
    for i, it in enumerate(items[:3]):
        x = M + i * cw
        if i:
            shapes.append(_rect_shape(sid, f"Sep{i}", x, 2900000, 9000, 3100000, pal.hairline, None))
            sid += 1
        shapes.append(_text_box(sid, f"Fig{i}", x + 180000, 3000000, cw - 360000, 2900000, [
            {"text": it["value"], "size": 60, "color": pal.accent_text, "italic": True, "align": "ctr", "space_after": 10},
            {"text": it["label"], "size": 10.5, "color": pal.ink, "align": "ctr", "tracking": 280, "space_after": 8},
            {"text": it["desc"], "size": 13, "color": pal.muted, "align": "ctr"},
        ], anchor="ctr"))
        sid += 1
    return _wrap_slide(pal.bg, shapes), [("rId2", "hero.jpg")]


def _timeline(items: list[dict], pal: AtelierPalette, n: int) -> tuple[str, list[tuple[str, str]]]:
    """Slide 10: Editorial 4-act horizontal journey framed with bottom architectural photo strip."""
    shapes = _header(pal, "Curatorial Journey", n)
    shapes.append(_rect_shape(10, "Line", M + 260000, 3050000, SLIDE_W - 2 * M - 520000, 14000, pal.accent, None))
    step = (SLIDE_W - 2 * M) // 4
    sid = 11
    for i, it in enumerate(items[:4]):
        x = M + i * step
        shapes += [
            _rect_shape(sid, f"Node{i}", x + 260000, 2975000, 155000, 155000, pal.accent_secondary, pal.accent, 11000),
            _text_box(sid + 1, f"When{i}", x + 180000, 2260000, step - 240000, 480000,
                      [{"text": it["when"], "size": 21, "color": pal.accent_text, "italic": True}]),
            _text_box(sid + 2, f"Txt{i}", x + 180000, 3420000, step - 240000, 1600000, [
                {"text": it["heading"], "size": 20, "color": pal.ink, "italic": True, "space_after": 8},
                {"text": it["desc"], "size": 13, "color": pal.muted},
            ]),
        ]
        sid += 3
    # Architectural bottom panoramic ribbon
    shapes += [
        _rect_shape(sid, "BotRule", M, 5260000, SLIDE_W - 2 * M, 24000, pal.accent, None),
        _pic_shape(sid + 1, "BotArt", "rId2", M, 5284000, SLIDE_W - 2 * M, 980000, 0, 45000, 0, 15000),
    ]
    return _wrap_slide(pal.bg, shapes), [("rId2", "hero.jpg")]


def _photo_closing(c: dict, pal: AtelierPalette, n: int) -> tuple[str, list[tuple[str, str]]]:
    """Slide 12: Full-bleed closing photography with inset frosted couture colophon card."""
    shapes = [
        _pic_shape(2, "ClosingArt", "rId2", 0, 0, SLIDE_W, SLIDE_H),
        _rect_shape(3, "Wash", 0, 0, SLIDE_W, SLIDE_H, pal.bg, None, fill_alpha=42000),
        _rect_shape(4, "Card", 2100000, 1500000, SLIDE_W - 4200000, SLIDE_H - 3000000, pal.surface, pal.accent, 14000, fill_alpha=92000),
        _rect_shape(5, "Inner", 2220000, 1620000, SLIDE_W - 4440000, SLIDE_H - 3240000, None, pal.hairline, 7000),
        _text_box(6, "Thanks", 2500000, 2100000, SLIDE_W - 5000000, 1850000, [
            {"text": f"FIN  ·  {pal.name.upper()}", "size": 10.5, "color": pal.accent_text, "align": "ctr", "tracking": 320, "space_after": 16},
            {"text": c["heading"], "size": 52, "color": pal.ink, "italic": True, "align": "ctr"},
        ]),
        _rect_shape(7, "Silk", (SLIDE_W - 1050000) // 2, 4120000, 1050000, 36000, pal.accent_secondary, None),
        _text_box(8, "Contact", 2500000, 4380000, SLIDE_W - 5000000, 560000,
                  [{"text": c["line"], "size": 13.5, "color": pal.muted, "align": "ctr", "tracking": 120}]),
    ]
    return _wrap_slide(pal.bg, shapes), [("rId2", "hero.jpg")]


def build_template_pptx(palette_id: str, output_path: str | Path, spec: dict | None = None) -> Path:
    """Build the 12-slide luxury editorial PPTX template with embedded fine-art photography."""
    pal = get_palette(palette_id)
    s = {**DEFAULT_TEMPLATE_SPEC, **(spec or {})}
    secs = s["sections"]

    built = [
        _photo_cover(s, pal),
        _editorial_agenda(s, pal, 2),
        _photo_divider(secs[0], pal, 3),
        _editorial_spread(s["content"], pal, 4, reverse=False),
        _pillars(s["pillars"], pal, 5),
        _photo_quote(s["quote"], pal, 6),
        _photo_divider(secs[1], pal, 7),
        _figures(s["figures"], pal, 8),
        _editorial_spread(s["content"], pal, 9, reverse=True),
        _timeline(s["timeline"], pal, 10),
        _photo_quote(s["quote"], pal, 11),
        _photo_closing(s["closing"], pal, 12),
    ]
    slides_xml = [b[0] for b in built]
    slide_rels = [b[1] for b in built]

    media_files = {
        "hero.jpg": ART_DIR / pal.hero_art,
        "plate.jpg": ART_DIR / pal.plate_art,
    }
    return write_pptx(slides_xml, pal, Path(output_path), media_files=media_files, slide_img_rels=slide_rels)


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate the Couture x Getty x Beverly Hills PPT template.")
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
