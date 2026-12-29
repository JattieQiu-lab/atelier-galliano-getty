# Maison Galliano × Getty Atelier (`atelier-galliano-getty`)

> **Haute Couture × Architectural Museum Creative Skill, Antigravity Plugin & Multi-Format Studio**
> Fusing **John Galliano's Christian Dior Couture Drama**, **The Getty Center's Roman Travertine Architecture (Los Angeles)**, and **Beverly Hills Hollywood Regency Glamour**.

- **Live Interactive URL Exhibition & Studio Composer**: https://jattieqiu-lab.github.io/atelier-galliano-getty/
- **Zero-Dependency Engine**: Pure Python 3 standard library — generates native **`.pptx`**, **interactive URL microsites (`index.html`)**, native **`.docx`**, **print-ready editorial PDF booklets (`editorial_booklet.html`)**, and **curated Markdown (`.md`)** from a single JSON creative brief.

---

## Three Signature Aesthetic Houses

| Aesthetic House | Palette ID | Signature Colors | Inspiration |
| :--- | :--- | :--- | :--- |
| **Galliano Atelier** | `galliano-couture` | Obsidian `#120D0E` · Gold `#C8A252` · Crimson `#8E2430` · Parchment `#F5ECE0` | John Galliano's Christian Dior Haute Couture theatrical chiaroscuro & silk drama |
| **Getty Travertine** | `getty-travertine` | Roman Travertine `#F4EFE6` · Bronze `#9A7B4F` · Charcoal `#1E1D1B` | Richard Meier's Getty Center in Los Angeles — sunlight, stone geometry, quiet permanence |
| **Beverly Hills Regency** | `beverly-regency` | Blush Plaster `#F7EAE3` · Palm Emerald `#16352C` · Brass `#C49A52` · Coral `#C9645B` | Old-money Beverly Hills villa glamour & botanical warmth |

---

## What This Skill / Plugin Generates

1. **Native PowerPoint Deck (`outputs/maison_presentation.pptx`)** — Widescreen 16:9 OOXML `.pptx` with gilded architectural framing, crimson silk accents, museum-placard two-column plates, pull quotes, and a palette swatch colophon. Opens directly in PowerPoint, Keynote, and WPS.
2. **Interactive URL Showcase & Presentation (`docs/index.html` / `outputs/index.html`)** — Dual-mode editorial scroll + full-screen keyboard-driven Couture Presentation Mode (`←`/`→`), live 3-palette switcher, and an in-browser **Live Composer Studio** that exports custom HTML/PDF booklets and Markdown.
3. **Native Word Editorial Dossier (`outputs/editorial_dossier.docx`)** — Styled OOXML `.docx` with serif display typography, travertine-shaded manifesto callout, and crimson/gold editorial hairlines.
4. **Print-Ready Museum Booklet (`outputs/editorial_booklet.html`)** — `@page` print CSS with drop caps and curatorial typography for instant Save-as-PDF export.
5. **Antigravity Plugin & AI Skill (`plugin.json`, `skills/atelier-galliano-getty/SKILL.md`)** — Ready to drop into Antigravity as an art-direction skill for any future PPT, web page, or document request.

---

## Reusable PPT Template (12 slides × 3 aesthetic houses)

Ready-to-edit templates in [`templates/`](templates): `template_galliano-couture.pptx`, `template_getty-travertine.pptx`, `template_beverly-regency.pptx`.
Layouts: Cover · Contents · Chapter Divider ×2 · Key Message + Placard ×2 · Three Pillars · Quote ×2 · Key Figures · Timeline · Thank-You.
Fill them with your own text in PowerPoint, or regenerate with custom content:

```bash
PYTHONPATH=src python -m atelier_studio.template_builder --palette all --out templates
```

## Quick Start

```bash
# Run unit & OOXML integrity tests
PYTHONPATH=src python -m unittest discover -s tests -v

# Generate all 5 formats from a creative brief
PYTHONPATH=src python -m atelier_studio.cli \
  --spec examples/maison_exhibition.json \
  --palette galliano-couture \
  --out outputs
```

Switch `--palette` to `getty-travertine` or `beverly-regency` for instant house transformation.

## License

MIT
