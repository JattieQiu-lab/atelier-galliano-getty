"""Editorial document generators: native Word (.docx), Print-Ready Booklet (.html), and Markdown (.md)."""

from __future__ import annotations

from html import escape as html_esc
from pathlib import Path
from xml.sax.saxutils import escape as xml_esc
import zipfile

from .tokens import get_palette


def _hex(c: str) -> str:
    return c.lstrip("#").upper()


def _w_para(
    text: str,
    size_pt: float = 11.5,
    color: str = "1E1D1B",
    italic: bool = False,
    bold: bool = False,
    align: str = "left",
    space_before: int = 0,
    space_after: int = 160,
    shade_hex: str | None = None,
    border_left_hex: str | None = None,
) -> str:
    jc = f'<w:jc w:val="{align}"/>'
    spacing = f'<w:spacing w:before="{space_before}" w:after="{space_after}" w:line="320" w:lineRule="auto"/>'
    shd = f'<w:shd w:val="clear" w:color="auto" w:fill="{_hex(shade_hex)}"/>' if shade_hex else ""
    bdr = (
        f'<w:pBdr><w:left w:val="single" w:sz="18" w:space="12" w:color="{_hex(border_left_hex)}"/></w:pBdr>'
        if border_left_hex
        else ""
    )
    sz = int(size_pt * 2)
    b_tag = "<w:b/>" if bold else ""
    i_tag = "<w:i/>" if italic else ""
    return (
        f"<w:p><w:pPr>{jc}{spacing}{shd}{bdr}</w:pPr>"
        f'<w:r><w:rPr><w:rFonts w:ascii="Georgia" w:hAnsi="Georgia"/>'
        f'{b_tag}{i_tag}<w:color w:val="{_hex(color)}"/><w:sz w:val="{sz}"/></w:rPr>'
        f'<w:t xml:space="preserve">{xml_esc(text)}</w:t></w:r></w:p>'
    )


def build_editorial_docx(spec: dict, palette_id: str, output_path: str | Path) -> Path:
    """Write a native OOXML Word (.docx) editorial dossier styled in Couture x Getty typography."""
    pal = get_palette(palette_id)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    # For Word print pages (white paper), keep text legible with dark ink & palette accent colors
    ink_print = "1E1D1B"
    muted_print = "686156"
    callout_fill = "F4EFE6"

    paras: list[str] = [
        _w_para(spec.get("edition", "EXHIBITION DOSSIER").upper(), 9.5, pal.accent, align="center", space_after=120),
        _w_para(spec.get("title", "L'Architecture du Reve"), 28, ink_print, italic=True, align="center", space_after=120),
        _w_para(spec.get("subtitle", ""), 12.5, muted_print, align="center", space_after=320),
        _w_para(
            f'"{spec.get("manifesto", "")}"',
            13,
            ink_print,
            italic=True,
            space_before=120,
            space_after=320,
            shade_hex=callout_fill,
            border_left_hex=pal.accent_secondary,
        ),
    ]

    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        paras.append(
            _w_para(
                f"{ch.get('plate', f'PLATE {idx}')}  ·  {ch.get('eyebrow', '').upper()}",
                9.5,
                pal.accent,
                bold=True,
                space_before=280,
                space_after=80,
            )
        )
        paras.append(_w_para(ch.get("heading", ""), 19, ink_print, italic=True, space_after=140))
        paras.append(_w_para(ch.get("summary", ""), 11.5, ink_print, space_after=180))
        for item in ch.get("highlights", []):
            paras.append(_w_para(f"◆   {item}", 11, muted_print, space_after=100))
        if ch.get("quote"):
            paras.append(
                _w_para(
                    f'"{ch["quote"]}"',
                    11.5,
                    pal.accent_secondary,
                    italic=True,
                    space_before=120,
                    space_after=240,
                    border_left_hex=pal.accent,
                )
            )

    paras.append(
        _w_para(
            f"Curated by {spec.get('curator', 'Maison Galliano x Getty Atelier')}  ·  {pal.name}  ·  {spec.get('date', '2026')}",
            9.5,
            muted_print,
            align="center",
            space_before=360,
            space_after=0,
        )
    )

    doc_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {''.join(paras)}
    <w:sectPr>
      <w:pgSz w:w="12240" w:h="15840"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440"/>
    </w:sectPr>
  </w:body>
</w:document>"""

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("word/document.xml", doc_xml)

    return out


def build_editorial_markdown(spec: dict, palette_id: str, output_path: str | Path) -> Path:
    """Write a curated editorial Markdown publication with typographic hierarchy."""
    pal = get_palette(palette_id)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "---",
        f'title: "{spec.get("title", "")}"',
        f'curator: "{spec.get("curator", "")}"',
        f'palette: "{pal.name} ({pal.id})"',
        f'edition: "{spec.get("edition", "")}"',
        "---",
        "",
        f"*{spec.get('edition', '').upper()}*",
        "",
        f"# {spec.get('title', '')}",
        f"### {spec.get('subtitle', '')}",
        "",
        f"> *“{spec.get('manifesto', '')}”*",
        "",
        "---",
        "",
    ]

    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        lines.extend([
            f"#### {ch.get('plate', f'PLATE {idx}')} · {ch.get('eyebrow', '').upper()}",
            f"## {ch.get('heading', '')}",
            "",
            ch.get("summary", ""),
            "",
        ])
        for item in ch.get("highlights", []):
            lines.append(f"- ◆ {item}")
        if ch.get("quote"):
            lines.extend(["", f"> *“{ch['quote']}”*"])
        lines.extend(["", "---", ""])

    lines.extend([
        f"**Palette Direction**: `{pal.name}` — {pal.subtitle}",
        f"**Swatches**: `{pal.bg}` · `{pal.surface}` · `{pal.accent}` · `{pal.accent_secondary}` · `{pal.ink}`",
    ])
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def build_editorial_dossier_html(spec: dict, palette_id: str, output_path: str | Path) -> Path:
    """Write a print-ready museum booklet HTML (File -> Print -> Save PDF)."""
    pal = get_palette(palette_id)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    chapters_html = []
    for idx, ch in enumerate(spec.get("chapters", []), start=1):
        items = "".join(f"<li>{html_esc(h)}</li>" for h in ch.get("highlights", []))
        chapters_html.append(f"""
        <section class="plate">
          <div class="eyebrow">{html_esc(ch.get('plate', f'PLATE {idx}'))} &middot; {html_esc(ch.get('eyebrow', '').upper())}</div>
          <h2>{html_esc(ch.get('heading', ''))}</h2>
          <p class="dropcap">{html_esc(ch.get('summary', ''))}</p>
          <ul class="curatorial">{items}</ul>
          <blockquote>&ldquo;{html_esc(ch.get('quote', ''))}&rdquo;</blockquote>
        </section>""")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>{html_esc(spec.get('title', 'Editorial Dossier'))}</title>
<style>
  @page {{ size: A4; margin: 22mm 20mm; }}
  body {{
    margin: 0; padding: 48px 24px; background: #EFE9DF; color: #1E1D1B;
    font-family: Didot, "Bodoni MT", Georgia, "Times New Roman", serif;
    line-height: 1.72;
  }}
  .page {{
    max-width: 780px; margin: 0 auto; background: #FAF7F1;
    border: 1px solid #D4C7B4; padding: 64px 68px;
    box-shadow: 0 24px 60px rgba(18,13,14,0.12);
  }}
  .print-btn {{
    display: inline-block; margin-bottom: 24px; padding: 9px 18px;
    border: 1px solid {pal.accent}; background: transparent; color: #1E1D1B;
    font-family: inherit; letter-spacing: 0.16em; text-transform: uppercase;
    font-size: 11px; cursor: pointer;
  }}
  @media print {{ body {{ background: #fff; padding: 0; }} .page {{ box-shadow: none; border: none; padding: 0; }} .print-btn {{ display: none; }} }}
  .eyebrow {{ color: {pal.accent}; font-size: 11px; letter-spacing: 0.28em; text-transform: uppercase; }}
  h1 {{ font-size: 42px; font-weight: 400; font-style: italic; margin: 14px 0 8px; line-height: 1.15; }}
  .sub {{ color: #686156; font-size: 17px; margin-bottom: 32px; }}
  .manifesto {{
    border-left: 3px solid {pal.accent_secondary}; background: #F4EFE6;
    padding: 20px 26px; font-style: italic; font-size: 19px; margin: 32px 0 44px;
  }}
  .plate {{ border-top: 1px solid #D4C7B4; padding-top: 32px; margin-top: 34px; page-break-inside: avoid; }}
  h2 {{ font-size: 27px; font-weight: 400; font-style: italic; margin: 8px 0 14px; }}
  .dropcap::first-letter {{
    float: left; font-size: 52px; line-height: 0.85; padding-right: 10px;
    color: {pal.accent_secondary}; font-style: italic;
  }}
  .curatorial {{ list-style: none; padding-left: 0; margin: 18px 0; }}
  .curatorial li {{ padding: 6px 0 6px 20px; position: relative; color: #3A352F; }}
  .curatorial li::before {{ content: "◆"; position: absolute; left: 0; color: {pal.accent}; font-size: 10px; top: 9px; }}
  blockquote {{ margin: 20px 0 0; padding-left: 18px; border-left: 2px solid {pal.accent}; font-style: italic; color: {pal.accent_secondary}; }}
  footer {{ margin-top: 48px; padding-top: 18px; border-top: 1px solid #D4C7B4; font-size: 11px; letter-spacing: 0.18em; text-transform: uppercase; color: #686156; text-align: center; }}
</style>
</head>
<body>
  <div class="page">
    <button class="print-btn" onclick="window.print()">Print / Export Museum PDF</button>
    <div class="eyebrow">{html_esc(spec.get('edition', ''))}</div>
    <h1>{html_esc(spec.get('title', ''))}</h1>
    <div class="sub">{html_esc(spec.get('subtitle', ''))}</div>
    <div class="manifesto">&ldquo;{html_esc(spec.get('manifesto', ''))}&rdquo;</div>
    {''.join(chapters_html)}
    <footer>{html_esc(spec.get('curator', ''))} &middot; {html_esc(pal.name)} &middot; {html_esc(spec.get('date', '2026'))}</footer>
  </div>
</body>
</html>"""
    out.write_text(html, encoding="utf-8")
    return out
