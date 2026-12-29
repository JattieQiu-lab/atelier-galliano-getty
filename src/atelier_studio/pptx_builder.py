"""Zero-dependency native OOXML PowerPoint (.pptx) generator with Couture x Getty layouts."""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape
import zipfile

from .tokens import AtelierPalette, get_palette

# Widescreen 16:9 slide dimensions in EMU (13.333 in x 7.5 in)
SLIDE_W = 12192000
SLIDE_H = 6858000


def _hex(color: str) -> str:
    return color.lstrip("#").upper()


def _rect_shape(
    sp_id: int,
    name: str,
    x: int,
    y: int,
    cx: int,
    cy: int,
    fill_hex: str | None = None,
    line_hex: str | None = None,
    line_w: int = 12700,
    fill_alpha: int | None = None,
) -> str:
    if fill_hex:
        alpha_xml = f'<a:alpha val="{fill_alpha}"/>' if fill_alpha is not None else ""
        fill_xml = f'<a:solidFill><a:srgbClr val="{_hex(fill_hex)}">{alpha_xml}</a:srgbClr></a:solidFill>'
    else:
        fill_xml = "<a:noFill/>"
    line_xml = (
        f'<a:ln w="{line_w}"><a:solidFill><a:srgbClr val="{_hex(line_hex)}"/></a:solidFill></a:ln>'
        if line_hex
        else '<a:ln><a:noFill/></a:ln>'
    )
    return f"""<p:sp>
  <p:nvSpPr><p:cNvPr id="{sp_id}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
    {fill_xml}
    {line_xml}
  </p:spPr>
</p:sp>"""


def _pic_shape(
    sp_id: int,
    name: str,
    rel_id: str,
    x: int,
    y: int,
    cx: int,
    cy: int,
    crop_l: int = 0,
    crop_t: int = 0,
    crop_r: int = 0,
    crop_b: int = 0,
) -> str:
    """DrawingML picture element with optional percentage crop (1000 = 1%)."""
    src_rect = (
        f'<a:srcRect l="{crop_l}" t="{crop_t}" r="{crop_r}" b="{crop_b}"/>'
        if any((crop_l, crop_t, crop_r, crop_b))
        else "<a:srcRect/>"
    )
    return f"""<p:pic>
  <p:nvPicPr>
    <p:cNvPr id="{sp_id}" name="{escape(name)}"/>
    <p:cNvPicPr><a:picLocks noChangeAspect="0"/></p:cNvPicPr>
    <p:nvPr/>
  </p:nvPicPr>
  <p:blipFill>
    <a:blip r:embed="{rel_id}"/>
    {src_rect}
    <a:stretch><a:fillRect/></a:stretch>
  </p:blipFill>
  <p:spPr>
    <a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
  </p:spPr>
</p:pic>"""


def _text_box(
    sp_id: int,
    name: str,
    x: int,
    y: int,
    cx: int,
    cy: int,
    paragraphs: list[dict],
    anchor: str = "t",
) -> str:
    p_xml_parts: list[str] = []
    for para in paragraphs:
        text = escape(str(para.get("text", "")))
        size_pt = int(para.get("size", 16) * 100)
        color = _hex(para.get("color", "#1E1D1B"))
        font = escape(para.get("font", "Georgia"))
        bold = ' b="1"' if para.get("bold") else ""
        italic = ' i="1"' if para.get("italic") else ""
        spc = f' spc="{int(para["tracking"])}"' if "tracking" in para else ""
        algn = para.get("align", "l")
        space_after = int(para.get("space_after", 6) * 100)

        p_xml_parts.append(
            f'<a:p><a:pPr algn="{algn}"><a:spcAft><a:spcPts val="{space_after}"/></a:spcAft></a:pPr>'
            f'<a:r><a:rPr lang="en-US" sz="{size_pt}"{bold}{italic}{spc}>'
            f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'<a:latin typeface="{font}"/>'
            f"</a:rPr><a:t>{text}</a:t></a:r></a:p>"
        )

    body = "".join(p_xml_parts)
    return f"""<p:sp>
  <p:nvSpPr><p:cNvPr id="{sp_id}" name="{escape(name)}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>
    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom>
    <a:noFill/><a:ln><a:noFill/></a:ln>
  </p:spPr>
  <p:txBody>
    <a:bodyPr wrap="square" lIns="91440" tIns="45720" rIns="91440" bIns="45720" anchor="{anchor}"/>
    <a:lstStyle/>
    {body}
  </p:txBody>
</p:sp>"""


def _wrap_slide(bg_hex: str, shapes: list[str]) -> str:
    return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
       xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
       xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:bg><p:bgPr><a:solidFill><a:srgbClr val="{_hex(bg_hex)}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
      {''.join(shapes)}
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>"""


def _cover_slide(spec: dict, pal: AtelierPalette) -> str:
    shapes = [
        # Outer gilded architectural frame
        _rect_shape(2, "OuterFrame", 420000, 360000, SLIDE_W - 840000, SLIDE_H - 720000, None, pal.accent, 14000),
        # Inner hairline border (Getty proportion)
        _rect_shape(3, "InnerFrame", 520000, 460000, SLIDE_W - 1040000, SLIDE_H - 920000, None, pal.hairline, 7000),
        # Galliano crimson/secondary silk ribbon bar
        _rect_shape(4, "SilkAccent", 920000, 2950000, 1400000, 42000, pal.accent_secondary, None),
        # Edition eyebrow
        _text_box(5, "Edition", 920000, 960000, 10200000, 420000, [
            {"text": spec.get("edition", "HAUTE COUTURE & ARCHITECTURAL EXHIBITION").upper(),
             "size": 11, "color": pal.accent, "tracking": 320, "font": pal.body_font}
        ]),
        # Monumental Display Title
        _text_box(6, "MainTitle", 900000, 1520000, 10400000, 1300000, [
            {"text": spec.get("title", "L'Architecture du Reve"),
             "size": 46, "color": pal.ink, "italic": True, "font": pal.display_font}
        ]),
        # Editorial Subtitle
        _text_box(7, "Subtitle", 920000, 3220000, 9600000, 1050000, [
            {"text": spec.get("subtitle", ""),
             "size": 20, "color": pal.muted, "font": pal.body_font}
        ]),
        # Curator & Atelier Colophon
        _text_box(8, "Colophon", 920000, 5600000, 10200000, 480000, [
            {"text": f"{spec.get('curator', 'Maison Galliano x Getty Atelier')}   |   {pal.name.upper()}   |   {spec.get('date', '2026')}",
             "size": 11, "color": pal.muted, "tracking": 180, "font": pal.body_font}
        ]),
    ]
    return _wrap_slide(pal.bg, shapes)


def _manifesto_slide(spec: dict, pal: AtelierPalette) -> str:
    shapes = [
        _rect_shape(2, "LeftPanel", 0, 0, 3950000, SLIDE_H, pal.surface, None),
        _rect_shape(3, "VerticalRule", 3950000, 720000, 22000, SLIDE_H - 1440000, pal.accent, None),
        _text_box(4, "SideLabel", 640000, 960000, 2800000, 1200000, [
            {"text": "PROLOGUE", "size": 11, "color": pal.accent, "tracking": 350},
            {"text": "Curatorial Manifesto", "size": 26, "color": pal.ink, "italic": True, "space_after": 12},
            {"text": pal.subtitle, "size": 12, "color": pal.muted},
        ]),
        _text_box(5, "ManifestoQuote", 4550000, 1650000, 6800000, 3400000, [
            {"text": f'"{spec.get("manifesto", "")}"', "size": 28, "color": pal.ink, "italic": True, "space_after": 22},
            {"text": f"— {spec.get('curator', 'Maison Galliano x Getty Atelier')}",
             "size": 13, "color": pal.accent, "tracking": 140},
        ], anchor="ctr"),
    ]
    return _wrap_slide(pal.bg, shapes)


def _chapter_slide(chapter: dict, idx: int, pal: AtelierPalette) -> str:
    highlights = chapter.get("highlights", [])
    bullet_paras = [
        {"text": "CURATORIAL NOTES", "size": 10, "color": pal.accent, "tracking": 300, "space_after": 14}
    ]
    for item in highlights:
        bullet_paras.append(
            {"text": f"◆  {item}", "size": 14, "color": pal.ink, "space_after": 12}
        )

    shapes = [
        # Top hairline header
        _rect_shape(2, "TopHairline", 720000, 860000, SLIDE_W - 1440000, 12000, pal.hairline, None),
        _text_box(3, "HeaderLeft", 720000, 420000, 6000000, 360000, [
            {"text": f"{chapter.get('plate', f'PLATE {idx}')}   ·   {chapter.get('eyebrow', '').upper()}",
             "size": 10, "color": pal.accent, "tracking": 280}
        ]),
        _text_box(4, "HeaderRight", 8600000, 420000, 2870000, 360000, [
            {"text": f"{idx:02d}", "size": 11, "color": pal.muted, "align": "r", "tracking": 200}
        ]),
        # Left editorial column
        _text_box(5, "ChapterTitle", 720000, 1260000, 5000000, 1600000, [
            {"text": chapter.get("heading", ""), "size": 32, "color": pal.ink, "italic": True, "space_after": 14},
            {"text": chapter.get("summary", ""), "size": 15, "color": pal.muted},
        ]),
        # Silk accent bar + Pull Quote on bottom left
        _rect_shape(6, "QuoteBar", 720000, 4680000, 900000, 28000, pal.accent_secondary, None),
        _text_box(7, "PullQuote", 720000, 4880000, 5000000, 1300000, [
            {"text": f'"{chapter.get("quote", "")}"', "size": 15, "color": pal.accent, "italic": True}
        ]),
        # Right Museum Placard Card
        _rect_shape(8, "PlacardCard", 6180000, 1260000, 5290000, 4860000, pal.surface, pal.hairline, 12700),
        _rect_shape(9, "PlacardAccent", 6180000, 1260000, 5290000, 48000, pal.accent, None),
        _text_box(10, "PlacardBody", 6520000, 1620000, 4600000, 4200000, bullet_paras),
    ]
    return _wrap_slide(pal.bg, shapes)


def _colophon_slide(spec: dict, pal: AtelierPalette) -> str:
    swatches = [
        ("PRIMARY", pal.bg),
        ("SURFACE", pal.surface),
        ("GOLD / BRONZE", pal.accent),
        ("COUTURE ACCENT", pal.accent_secondary),
        ("INK", pal.ink),
    ]
    shapes = [
        _rect_shape(2, "Frame", 520000, 460000, SLIDE_W - 1040000, SLIDE_H - 920000, None, pal.accent, 12700),
        _text_box(3, "ClosingTitle", 1000000, 1200000, 10200000, 1400000, [
            {"text": "FIN  ·  EXHIBITION COLOPHON", "size": 11, "color": pal.accent, "align": "ctr", "tracking": 340, "space_after": 16},
            {"text": spec.get("title", "Maison Galliano x Getty Atelier"), "size": 36, "color": pal.ink, "italic": True, "align": "ctr", "space_after": 10},
            {"text": pal.mood_note, "size": 14, "color": pal.muted, "align": "ctr"},
        ]),
    ]
    start_x = 1850000
    step_x = 1720000
    sid = 10
    for i, (label, hex_c) in enumerate(swatches):
        x = start_x + i * step_x
        shapes.append(_rect_shape(sid, f"Swatch{i}", x, 3780000, 1450000, 1050000, hex_c, pal.hairline, 12700))
        sid += 1
        shapes.append(_text_box(sid, f"SwatchLbl{i}", x, 4920000, 1450000, 520000, [
            {"text": label, "size": 9, "color": pal.accent, "align": "ctr", "tracking": 120, "space_after": 2},
            {"text": hex_c.upper(), "size": 10, "color": pal.muted, "align": "ctr"},
        ]))
        sid += 1
    return _wrap_slide(pal.bg, shapes)


def build_couture_pptx(spec: dict, palette_id: str, output_path: str | Path) -> Path:
    """Write a complete, native widescreen 16:9 PowerPoint (.pptx) deck."""
    pal = get_palette(palette_id)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    slides_xml: list[str] = [_cover_slide(spec, pal), _manifesto_slide(spec, pal)]
    for i, ch in enumerate(spec.get("chapters", []), start=1):
        slides_xml.append(_chapter_slide(ch, i, pal))
    slides_xml.append(_colophon_slide(spec, pal))
    return write_pptx(slides_xml, pal, out)


def write_pptx(
    slides_xml: list[str],
    pal: AtelierPalette,
    out: Path,
    media_files: dict[str, Path] | None = None,
    slide_img_rels: list[list[tuple[str, str]]] | None = None,
) -> Path:
    """Package pre-rendered slide XML strings (plus optional embedded images) into a .pptx archive."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    n_slides = len(slides_xml)
    media = media_files or {}
    img_rels = slide_img_rels or [[] for _ in range(n_slides)]

    slide_overrides = "\n".join(
        f'  <Override PartName="/ppt/slides/slide{i}.xml" '
        f'ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        for i in range(1, n_slides + 1)
    )
    content_types = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Default Extension="jpg" ContentType="image/jpeg"/>
  <Default Extension="png" ContentType="image/png"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
  <Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>
  <Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>
  <Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>
{slide_overrides}
</Types>"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
</Relationships>"""

    sld_id_list = "\n".join(
        f'    <p:sldId id="{255 + i}" r:id="rId{i + 1}"/>' for i in range(1, n_slides + 1)
    )
    pres_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
                xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
                xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>
  <p:sldIdLst>
{sld_id_list}
  </p:sldIdLst>
  <p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/>
  <p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>"""

    pres_rels_items = [
        '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
    ] + [
        f'  <Relationship Id="rId{i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>'
        for i in range(1, n_slides + 1)
    ]
    pres_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        + "\n".join(pres_rels_items)
        + "\n</Relationships>"
    )

    slide_master = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
             xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
             xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:spTree>
    <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
    <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
  </p:spTree></p:cSld>
  <p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>
  <p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>
</p:sldMaster>"""

    master_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>
</Relationships>"""

    slide_layout = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"
             xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
             xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank">
  <p:cSld name="Blank"><p:spTree>
    <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
    <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
  </p:spTree></p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sldLayout>"""

    layout_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>
</Relationships>"""

    slide_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
</Relationships>"""

    theme_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="{escape(pal.name)}">
  <a:themeElements>
    <a:clrScheme name="{escape(pal.name)}">
      <a:dk1><a:srgbClr val="{_hex(pal.ink)}"/></a:dk1>
      <a:lt1><a:srgbClr val="{_hex(pal.bg)}"/></a:lt1>
      <a:dk2><a:srgbClr val="{_hex(pal.muted)}"/></a:dk2>
      <a:lt2><a:srgbClr val="{_hex(pal.surface)}"/></a:lt2>
      <a:accent1><a:srgbClr val="{_hex(pal.accent)}"/></a:accent1>
      <a:accent2><a:srgbClr val="{_hex(pal.accent_secondary)}"/></a:accent2>
      <a:accent3><a:srgbClr val="9A7B4F"/></a:accent3>
      <a:accent4><a:srgbClr val="184237"/></a:accent4>
      <a:accent5><a:srgbClr val="D4726A"/></a:accent5>
      <a:accent6><a:srgbClr val="5A6B78"/></a:accent6>
      <a:hlink><a:srgbClr val="{_hex(pal.accent)}"/></a:hlink>
      <a:folHlink><a:srgbClr val="{_hex(pal.accent_secondary)}"/></a:folHlink>
    </a:clrScheme>
    <a:fontScheme name="AtelierSerif">
      <a:majorFont><a:latin typeface="Georgia"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont>
      <a:minorFont><a:latin typeface="Georgia"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont>
    </a:fontScheme>
    <a:fmtScheme name="AtelierFmt">
      <a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>
      <a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln><a:ln w="28575"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>
      <a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>
      <a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>
    </a:fmtScheme>
  </a:themeElements>
</a:theme>"""

    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("ppt/presentation.xml", pres_xml)
        zf.writestr("ppt/_rels/presentation.xml.rels", pres_rels)
        zf.writestr("ppt/slideMasters/slideMaster1.xml", slide_master)
        zf.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", master_rels)
        zf.writestr("ppt/slideLayouts/slideLayout1.xml", slide_layout)
        zf.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", layout_rels)
        zf.writestr("ppt/theme/theme1.xml", theme_xml)
        for media_name, src_path in media.items():
            zf.writestr(f"ppt/media/{media_name}", Path(src_path).read_bytes())
        for i, s_xml in enumerate(slides_xml, start=1):
            zf.writestr(f"ppt/slides/slide{i}.xml", s_xml)
            rels_lines = [
                '  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
            ]
            for rid, media_name in img_rels[i - 1]:
                rels_lines.append(
                    f'  <Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{media_name}"/>'
                )
            s_rels = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                + "\n".join(rels_lines)
                + "\n</Relationships>"
            )
            zf.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", s_rels)

    return out
