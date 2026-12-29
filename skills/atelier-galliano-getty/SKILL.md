---
name: atelier-galliano-getty
description: Haute Couture & Museum-Grade creative direction skill fusing John Galliano (Dior era) theatrical romanticism, Beverly Hills Regency villa glamour, and Los Angeles Getty Center travertine architecture. Use when designing luxury PPTX slide decks, interactive URL exhibition microsites, editorial DOCX dossiers, print-ready PDF booklets, or curated artistic documents.
---

# Maison Galliano × Getty Atelier — Creative Direction & Artifact Generator

Use this skill whenever the user asks for an artistic, luxury, museum-grade, or editorial **PowerPoint deck (`.pptx`)**, **interactive web URL showcase (`index.html`)**, **Word document (`.docx`)**, **print-ready booklet (`dossier.html`)**, or **curated Markdown publication (`editorial.md`)** instead of generic corporate or dry engineering templates.

## The Three Aesthetic Pillars

1. **John Galliano for Christian Dior (*Haute Couture Drama*)**
   - Chiaroscuro luxury: obsidian velvet (`#120D0E`), antique silk parchment (`#F5ECE0`), crimson couture (`#7A1C24`), burnished baroque gold (`#C8A252`).
   - Compositional language: poetic bilingual titles, romantic editorial serifs, gold hairline rules, asymmetric tension, theatrical pull-quotes, numbered runway/plate labels (`PLATE I`, `ACTE II`).
2. **The Getty Center & Getty Villa, Los Angeles (*Architectural Travertine*)**
   - Sun-washed Roman travertine (`#F3EDE2`), honed limestone (`#E5DAC7`), architectural charcoal (`#1E1D1B`), museum bronze (`#9A7B4F`).
   - Compositional language: generous California daylight negative space, disciplined architectural gridlines, curatorial museum wall placards, quiet permanence.
3. **Beverly Hills Hollywood Regency (*Sunlit Villa Glamour*)**
   - Blush stucco plaster (`#F7E8E1`), botanical palm emerald (`#184237`), sunset terracotta coral (`#D4726A`), champagne brass (`#C9A461`).
   - Compositional language: arched motifs, warm coastal optimism, old-money botanical elegance, crisp brass geometry.

## Editorial Rules (Non-Negotiable)

- **Never use generic slide bullet soup or neon tech-startup gradients.** Every slide and page must breathe with ≥ 35% intentional negative space, serif display headlines, tracked uppercase eyebrows (`0.22em` letter-spacing), and hairline dividers.
- **Treat every output like an exhibition catalogue or couture lookbook**: open with a monumental cover plate, sequence content into curated *Acts / Galleries* (`01 — PROLOGUE`, `02 — SILHOUETTE`, etc.), elevate key insights into museum pull-quotes, and close with an editorial colophon.
- **Support instant palette switching** across `galliano-couture`, `getty-travertine`, and `beverly-regency`.

## Reusable 12-slide PPT template

For a blank, fill-in-yourself deck (cover, contents, dividers, key message, pillars, quotes, figures, timeline, thank-you) run:

```bash
PYTHONPATH=src python -m atelier_studio.template_builder --palette all --out templates
```

Pre-built files live in `templates/template_<palette>.pptx`. Pass `--spec my.json` to override placeholder text (keys as in `DEFAULT_TEMPLATE_SPEC`).

## Running the Generator CLI

Generate a complete synchronized artifact suite (native `.pptx`, interactive URL `index.html`, native `.docx`, print-ready `dossier.html`, and `editorial.md`) from any JSON creative brief:

```bash
PYTHONPATH=src python -m atelier_studio.cli \
  --spec examples/maison_exhibition.json \
  --palette galliano-couture \
  --out outputs
```

### Creative Brief JSON Schema (`spec.json`)

```json
{
  "title": "L'Architecture du Rêve",
  "subtitle": "Where Haute Couture Meets Roman Travertine & Beverly Hills Light",
  "edition": "AUTUMN — WINTER EXHIBITION · LOS ANGELES & PARIS",
  "curator": "Maison Galliano × Getty Atelier",
  "date": "2026",
  "manifesto": "Luxury is not excess; it is the exact tension between dramatic romance and timeless architectural stone.",
  "chapters": [
    {
      "plate": "PLATE I",
      "eyebrow": "GALLIANO COUTURE",
      "heading": "Theatrical Silk & Chiaroscuro",
      "summary": "Inspired by late-1990s Parisian ateliers where bias-cut velvet met historical romance.",
      "highlights": [
        "High-contrast obsidian velvet paired with burnished baroque gold hairlines",
        "Asymmetric editorial typography anchored by classical serif display titles",
        "Narrative pacing structured like a couture runway sequence"
      ],
      "quote": "Beauty begins the moment discipline surrenders to drama."
    }
  ]
}
```
