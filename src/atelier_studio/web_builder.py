"""Interactive Luxury Exhibition URL Microsite + Couture Presentation Mode + Live Document Composer."""

from __future__ import annotations

import json
from pathlib import Path

from .tokens import PALETTES, get_palette


def build_exhibition_web(spec: dict, palette_id: str, output_path: str | Path) -> Path:
    """Write a breathtaking, zero-CDN interactive URL microsite & live couture deck studio."""
    pal = get_palette(palette_id)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    palettes_json = {
        pid: {
            "id": p.id,
            "name": p.name,
            "subtitle": p.subtitle,
            "bg": p.bg,
            "surface": p.surface,
            "surface_alt": p.surface_alt,
            "ink": p.ink,
            "muted": p.muted,
            "accent": p.accent,
            "accent_secondary": p.accent_secondary,
            "hairline": p.hairline,
            "mood_note": p.mood_note,
        }
        for pid, p in PALETTES.items()
    }

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{spec.get('title', 'Maison Galliano × Getty Atelier')}</title>
<style>
  :root {{
    --bg: {pal.bg};
    --surface: {pal.surface};
    --surface-alt: {pal.surface_alt};
    --ink: {pal.ink};
    --muted: {pal.muted};
    --accent: {pal.accent};
    --accent2: {pal.accent_secondary};
    --hairline: {pal.hairline};
    --serif: Didot, "Bodoni MT", "Cormorant Garamond", "Playfair Display", Georgia, "Times New Roman", serif;
    --sans: "Optima", "Gill Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: var(--serif);
    transition: background 0.55s ease, color 0.55s ease;
    overflow-x: hidden;
  }}

  /* Architectural Travertine Grid Overlay */
  body::before {{
    content: "";
    position: fixed; inset: 0; pointer-events: none; z-index: 0;
    background-image:
      linear-gradient(to right, rgba(200,162,82,0.045) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(200,162,82,0.035) 1px, transparent 1px);
    background-size: 96px 96px;
  }}

  /* Top Floating Atelier Navigation */
  nav.atelier-bar {{
    position: sticky; top: 0; z-index: 50;
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px;
    padding: 14px 36px;
    background: color-mix(in srgb, var(--bg) 88%, transparent);
    backdrop-filter: blur(14px);
    border-bottom: 1px solid var(--hairline);
  }}
  .brand-mark {{
    display: flex; align-items: center; gap: 12px;
    letter-spacing: 0.24em; text-transform: uppercase; font-size: 11px; color: var(--accent);
  }}
  .brand-diamond {{
    width: 10px; height: 10px; background: var(--accent); transform: rotate(45deg); display: inline-block;
  }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }}
  .pill {{
    border: 1px solid var(--hairline); background: transparent; color: var(--ink);
    padding: 7px 14px; font-family: var(--sans); font-size: 11px; letter-spacing: 0.14em;
    text-transform: uppercase; cursor: pointer; transition: all 0.25s ease;
  }}
  .pill:hover, .pill.active {{
    border-color: var(--accent); color: var(--accent);
    background: color-mix(in srgb, var(--accent) 11%, transparent);
  }}
  .pill.primary {{
    background: var(--accent2); border-color: var(--accent2); color: #FAF5EE;
  }}
  .pill.primary:hover {{ filter: brightness(1.12); color: #fff; }}

  /* Hero Exhibition Plate */
  .hero {{
    position: relative; z-index: 1;
    max-width: 1160px; margin: 48px auto 72px; padding: 72px 56px;
    border: 1px solid var(--hairline);
    background: linear-gradient(155deg, var(--surface) 0%, var(--bg) 100%);
    overflow: hidden;
  }}
  .hero::after {{
    content: ""; position: absolute; inset: 14px; border: 1px solid color-mix(in srgb, var(--accent) 40%, transparent);
    pointer-events: none;
  }}
  .arch-bg {{
    position: absolute; right: -20px; bottom: -30px; width: 420px; opacity: 0.18; pointer-events: none;
  }}
  .eyebrow {{
    font-family: var(--sans); font-size: 11px; letter-spacing: 0.32em;
    text-transform: uppercase; color: var(--accent); margin-bottom: 18px;
  }}
  .hero h1 {{
    font-size: clamp(2.6rem, 6vw, 4.7rem); font-weight: 400; font-style: italic;
    margin: 0 0 18px; line-height: 1.08; max-width: 820px;
  }}
  .hero .subtitle {{
    font-size: clamp(1.05rem, 2vw, 1.38rem); color: var(--muted);
    max-width: 680px; line-height: 1.65; margin-bottom: 34px;
  }}
  .silk-rule {{
    width: 110px; height: 3px; background: var(--accent2); margin: 28px 0;
  }}
  .manifesto-box {{
    max-width: 740px; padding-left: 24px; border-left: 2px solid var(--accent);
    font-style: italic; font-size: 1.24rem; line-height: 1.7; color: var(--ink);
  }}
  .hero-actions {{ margin-top: 38px; display: flex; flex-wrap: wrap; gap: 12px; }}

  /* Three Pillars Strip */
  .pillars {{
    position: relative; z-index: 1;
    max-width: 1160px; margin: 0 auto 72px;
    display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 22px;
  }}
  .pillar-card {{
    background: var(--surface); border: 1px solid var(--hairline); padding: 30px 28px;
    transition: transform 0.3s ease, border-color 0.3s ease;
  }}
  .pillar-card:hover {{ transform: translateY(-4px); border-color: var(--accent); }}
  .pillar-num {{ font-size: 11px; letter-spacing: 0.28em; color: var(--accent); font-family: var(--sans); }}
  .pillar-card h3 {{ font-size: 1.55rem; font-weight: 400; font-style: italic; margin: 10px 0 10px; }}
  .pillar-card p {{ color: var(--muted); font-size: 0.98rem; line-height: 1.68; margin: 0; }}

  /* Curated Exhibition Plates */
  .gallery {{
    position: relative; z-index: 1;
    max-width: 1160px; margin: 0 auto 84px; display: flex; flex-direction: column; gap: 40px;
  }}
  .plate {{
    display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 40px; align-items: stretch;
    border-top: 1px solid var(--hairline); padding-top: 40px;
  }}
  @media (max-width: 860px) {{ .plate {{ grid-template-columns: 1fr; }} .hero {{ padding: 42px 26px; }} }}
  .plate h2 {{ font-size: clamp(1.8rem, 3.2vw, 2.55rem); font-weight: 400; font-style: italic; margin: 10px 0 16px; }}
  .plate p.summary {{ color: var(--muted); font-size: 1.06rem; line-height: 1.75; }}
  .plate blockquote {{
    margin: 26px 0 0; padding-left: 18px; border-left: 2px solid var(--accent2);
    font-style: italic; color: var(--accent); font-size: 1.08rem;
  }}
  .placard {{
    background: var(--surface); border: 1px solid var(--hairline);
    border-top: 3px solid var(--accent); padding: 30px 32px;
    display: flex; flex-direction: column; justify-content: center;
  }}
  .placard ul {{ list-style: none; padding: 0; margin: 16px 0 0; }}
  .placard li {{
    padding: 10px 0 10px 22px; position: relative; border-bottom: 1px solid color-mix(in srgb, var(--hairline) 60%, transparent);
    font-size: 0.99rem; line-height: 1.55;
  }}
  .placard li:last-child {{ border-bottom: none; }}
  .placard li::before {{ content: "◆"; position: absolute; left: 0; top: 12px; color: var(--accent); font-size: 9px; }}

  /* Live Studio Composer */
  .studio {{
    position: relative; z-index: 1;
    max-width: 1160px; margin: 0 auto 88px; padding: 48px 44px;
    background: var(--surface); border: 1px solid var(--accent);
  }}
  .studio-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; margin-top: 22px; }}
  @media (max-width: 820px) {{ .studio-grid {{ grid-template-columns: 1fr; }} }}
  label {{
    display: block; font-family: var(--sans); font-size: 10px; letter-spacing: 0.22em;
    text-transform: uppercase; color: var(--accent); margin-bottom: 8px;
  }}
  input[type=text], textarea {{
    width: 100%; background: var(--bg); color: var(--ink); border: 1px solid var(--hairline);
    padding: 12px 14px; font-family: var(--serif); font-size: 15px; outline: none;
  }}
  input[type=text]:focus, textarea:focus {{ border-color: var(--accent); }}
  textarea {{ min-height: 92px; resize: vertical; }}
  .studio-actions {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 22px; }}

  /* Full-Screen Couture PPT Deck Overlay */
  .deck-overlay {{
    position: fixed; inset: 0; z-index: 100; background: var(--bg); color: var(--ink);
    display: none; flex-direction: column; justify-content: space-between; padding: 36px 56px;
  }}
  .deck-overlay.open {{ display: flex; }}
  .deck-stage {{
    flex: 1; display: flex; align-items: center; justify-content: center;
    max-width: 1060px; width: 100%; margin: 20px auto;
    border: 1px solid var(--hairline); background: var(--surface); padding: 54px 64px;
    position: relative;
  }}
  .deck-stage::after {{
    content: ""; position: absolute; inset: 12px; border: 1px solid color-mix(in srgb, var(--accent) 35%, transparent);
    pointer-events: none;
  }}
  .deck-nav {{ display: flex; justify-content: space-between; align-items: center; font-family: var(--sans); font-size: 12px; letter-spacing: 0.2em; color: var(--muted); }}

  footer {{
    position: relative; z-index: 1;
    border-top: 1px solid var(--hairline); padding: 36px 24px 56px; text-align: center;
    font-family: var(--sans); font-size: 11px; letter-spacing: 0.24em; text-transform: uppercase; color: var(--muted);
  }}
</style>
</head>
<body>

<nav class="atelier-bar">
  <div class="brand-mark"><span class="brand-diamond"></span> MAISON GALLIANO &times; GETTY ATELIER</div>
  <div class="controls">
    <button class="pill" data-pal="galliano-couture">Galliano Couture</button>
    <button class="pill" data-pal="getty-travertine">Getty Travertine</button>
    <button class="pill" data-pal="beverly-regency">Beverly Hills Regency</button>
    <button class="pill primary" id="btnOpenDeck">Launch Couture Deck (PPT)</button>
  </div>
</nav>

<header class="hero">
  <svg class="arch-bg" viewBox="0 0 360 360" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M40 340 L40 160 A140 140 0 0 1 320 160 L320 340" stroke="currentColor" stroke-width="1.5"/>
    <path d="M76 340 L76 165 A104 104 0 0 1 284 165 L284 340" stroke="currentColor" stroke-width="1"/>
    <path d="M90 250 C140 190, 220 190, 270 250" stroke="currentColor" stroke-width="2.2"/>
    <line x1="20" y1="340" x2="340" y2="340" stroke="currentColor" stroke-width="1.5"/>
  </svg>
  <div class="eyebrow" id="heroEdition"></div>
  <h1 id="heroTitle"></h1>
  <div class="subtitle" id="heroSubtitle"></div>
  <div class="silk-rule"></div>
  <div class="manifesto-box" id="heroManifesto"></div>
  <div class="hero-actions">
    <button class="pill primary" id="btnHeroDeck">Enter Presentation Mode</button>
    <a class="pill" href="#composer" style="text-decoration:none;">Open Live Document &amp; URL Composer</a>
    <a class="pill" href="https://github.com/JattieQiu-lab/atelier-galliano-getty" target="_blank" style="text-decoration:none;">Plugin &amp; PPTX / DOCX Source</a>
  </div>
</header>

<section class="pillars">
  <article class="pillar-card">
    <div class="pillar-num">01 &middot; PARIS HAUTE COUTURE</div>
    <h3>Galliano Theatrical Drama</h3>
    <p>Obsidian velvet chiaroscuro, crimson silk tension, burnished baroque gold hairlines, and poetic romantic storytelling inspired by Dior's golden couture era.</p>
  </article>
  <article class="pillar-card">
    <div class="pillar-num">02 &middot; LOS ANGELES ARCHITECTURE</div>
    <h3>The Getty Roman Travertine</h3>
    <p>Sun-washed limestone geometry, calm museum-placard typography, disciplined negative space, and enduring California hilltop clarity.</p>
  </article>
  <article class="pillar-card">
    <div class="pillar-num">03 &middot; BEVERLY HILLS REGENCY</div>
    <h3>Sunlit Villa Glamour</h3>
    <p>Botanical palm emerald, warm blush stucco plaster, champagne brass trim, and effortless old-money editorial radiance.</p>
  </article>
</section>

<main class="gallery" id="galleryRoot"></main>

<section class="studio" id="composer">
  <div class="eyebrow">LIVE ATELIER COMPOSER &middot; EXPORT URL / PRINT BOOKLET / MARKDOWN</div>
  <h2 style="font-size:2rem;font-weight:400;font-style:italic;margin:6px 0 8px;">Compose Your Own Couture Deck or Editorial Document</h2>
  <p style="color:var(--muted);margin:0;">Edit the creative brief below to live-update the exhibition above, switch between the three aesthetic houses, or export a print-ready HTML/PDF booklet and Markdown manuscript immediately.</p>
  <div class="studio-grid">
    <div>
      <label for="inTitle">Title</label>
      <input id="inTitle" type="text" />
    </div>
    <div>
      <label for="inEdition">Edition / Eyebrow</label>
      <input id="inEdition" type="text" />
    </div>
    <div>
      <label for="inSubtitle">Subtitle</label>
      <textarea id="inSubtitle"></textarea>
    </div>
    <div>
      <label for="inManifesto">Curatorial Manifesto</label>
      <textarea id="inManifesto"></textarea>
    </div>
  </div>
  <div class="studio-actions">
    <button class="pill primary" id="btnApply">Apply Live Preview</button>
    <button class="pill" id="btnExportHtml">Download Styled Editorial HTML (Print-to-PDF)</button>
    <button class="pill" id="btnExportMd">Download Curated Markdown (.md)</button>
  </div>
</section>

<div class="deck-overlay" id="deckOverlay">
  <div class="deck-nav">
    <span id="deckCounter">SLIDE 01 / 06</span>
    <span>USE &larr; / &rarr; ARROWS &middot; ESC TO CLOSE</span>
    <button class="pill" id="btnCloseDeck">Close Deck</button>
  </div>
  <div class="deck-stage" id="deckStage"></div>
  <div class="deck-nav">
    <button class="pill" id="btnPrev">&larr; Previous Plate</button>
    <span id="deckThemeName"></span>
    <button class="pill primary" id="btnNext">Next Plate &rarr;</button>
  </div>
</div>

<footer>
  Maison Galliano &times; Getty Atelier &middot; Antigravity Creative Skill &amp; Multi-Format Engine (PPTX &middot; URL &middot; DOCX &middot; Editorial PDF)
</footer>

<script>
const PALETTES = {json.dumps(palettes_json)};
let SPEC = {json.dumps(spec)};
let activePalId = {json.dumps(pal.id)};
let deckIdx = 0;

function applyPalette(id) {{
  activePalId = id;
  const p = PALETTES[id];
  const r = document.documentElement.style;
  r.setProperty("--bg", p.bg);
  r.setProperty("--surface", p.surface);
  r.setProperty("--surface-alt", p.surface_alt);
  r.setProperty("--ink", p.ink);
  r.setProperty("--muted", p.muted);
  r.setProperty("--accent", p.accent);
  r.setProperty("--accent2", p.accent_secondary);
  r.setProperty("--hairline", p.hairline);
  document.querySelectorAll("[data-pal]").forEach(b => b.classList.toggle("active", b.dataset.pal === id));
  document.getElementById("deckThemeName").textContent = p.name.toUpperCase();
}}

function renderExhibition() {{
  document.getElementById("heroEdition").textContent = SPEC.edition;
  document.getElementById("heroTitle").textContent = SPEC.title;
  document.getElementById("heroSubtitle").textContent = SPEC.subtitle;
  document.getElementById("heroManifesto").textContent = `"${{SPEC.manifesto}}"`;
  inTitle.value = SPEC.title;
  inEdition.value = SPEC.edition;
  inSubtitle.value = SPEC.subtitle;
  inManifesto.value = SPEC.manifesto;

  const root = document.getElementById("galleryRoot");
  root.innerHTML = SPEC.chapters.map((ch, idx) => `
    <article class="plate">
      <div>
        <div class="eyebrow">${{ch.plate}} &middot; ${{ch.eyebrow}}</div>
        <h2>${{ch.heading}}</h2>
        <p class="summary">${{ch.summary}}</p>
        <blockquote>&ldquo;${{ch.quote}}&rdquo;</blockquote>
      </div>
      <div class="placard">
        <div class="eyebrow" style="margin-bottom:4px;">CURATORIAL SPECIFICATIONS &middot; 0${{idx+1}}</div>
        <ul>${{ch.highlights.map(h => `<li>${{h}}</li>`).join("")}}</ul>
      </div>
    </article>
  `).join("");
}}

function buildSlides() {{
  const slides = [
    `<div style="text-align:center;max-width:780px;">
       <div class="eyebrow">${{SPEC.edition}}</div>
       <h1 style="font-size:clamp(2.4rem,5vw,4rem);font-weight:400;font-style:italic;margin:14px 0;">${{SPEC.title}}</h1>
       <div style="width:90px;height:3px;background:var(--accent2);margin:24px auto;"></div>
       <p style="color:var(--muted);font-size:1.2rem;line-height:1.6;">${{SPEC.subtitle}}</p>
     </div>`,
    `<div style="max-width:760px;">
       <div class="eyebrow">PROLOGUE &middot; CURATORIAL MANIFESTO</div>
       <p style="font-size:clamp(1.5rem,3vw,2.2rem);font-style:italic;line-height:1.5;margin:18px 0;">&ldquo;${{SPEC.manifesto}}&rdquo;</p>
       <div style="color:var(--accent);letter-spacing:0.2em;font-size:12px;text-transform:uppercase;">&mdash; ${{SPEC.curator}}</div>
     </div>`
  ];
  SPEC.chapters.forEach((ch, idx) => {{
    slides.push(`
      <div style="width:100%;display:grid;grid-template-columns:1fr 1fr;gap:38px;align-items:center;">
        <div>
          <div class="eyebrow">${{ch.plate}} &middot; ${{ch.eyebrow}}</div>
          <h2 style="font-size:2.2rem;font-weight:400;font-style:italic;margin:8px 0 14px;">${{ch.heading}}</h2>
          <p style="color:var(--muted);line-height:1.7;">${{ch.summary}}</p>
          <p style="font-style:italic;color:var(--accent);margin-top:20px;">&ldquo;${{ch.quote}}&rdquo;</p>
        </div>
        <div style="border-left:1px solid var(--hairline);padding-left:30px;">
          <div class="eyebrow">HIGHLIGHTS &middot; 0${{idx+1}}</div>
          <ul style="list-style:none;padding:0;line-height:1.8;">${{ch.highlights.map(h => `<li style="margin-bottom:10px;">&#9670; ${{h}}</li>`).join("")}}</ul>
        </div>
      </div>`);
  }});
  return slides;
}}

function renderSlide() {{
  const slides = buildSlides();
  deckIdx = (deckIdx + slides.length) % slides.length;
  document.getElementById("deckStage").innerHTML = slides[deckIdx];
  document.getElementById("deckCounter").textContent = `SLIDE 0${{deckIdx + 1}} / 0${{slides.length}}`;
}}

function downloadFile(filename, content, mime) {{
  const blob = new Blob([content], {{type: mime}});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
}}

document.querySelectorAll("[data-pal]").forEach(btn => btn.onclick = () => applyPalette(btn.dataset.pal));
btnOpenDeck.onclick = btnHeroDeck.onclick = () => {{ deckOverlay.classList.add("open"); renderSlide(); }};
btnCloseDeck.onclick = () => deckOverlay.classList.remove("open");
btnPrev.onclick = () => {{ deckIdx--; renderSlide(); }};
btnNext.onclick = () => {{ deckIdx++; renderSlide(); }};
window.addEventListener("keydown", e => {{
  if (!deckOverlay.classList.contains("open")) return;
  if (e.key === "ArrowRight" || e.key === " ") {{ deckIdx++; renderSlide(); }}
  if (e.key === "ArrowLeft") {{ deckIdx--; renderSlide(); }}
  if (e.key === "Escape") deckOverlay.classList.remove("open");
}});

btnApply.onclick = () => {{
  SPEC.title = inTitle.value.trim() || SPEC.title;
  SPEC.edition = inEdition.value.trim() || SPEC.edition;
  SPEC.subtitle = inSubtitle.value.trim() || SPEC.subtitle;
  SPEC.manifesto = inManifesto.value.trim() || SPEC.manifesto;
  renderExhibition();
}};

btnExportMd.onclick = () => {{
  btnApply.click();
  const p = PALETTES[activePalId];
  const md = [
    `# ${{SPEC.title}}`, `### ${{SPEC.subtitle}}`, "",
    `> *“${{SPEC.manifesto}}”*`, "",
    ...SPEC.chapters.flatMap(ch => [
      `## ${{ch.plate}} · ${{ch.heading}}`, ch.summary, "",
      ...ch.highlights.map(h => `- ◆ ${{h}}`), "", `> *“${{ch.quote}}”*`, ""
    ]),
    `---`, `*Curated with Maison Galliano × Getty Atelier (${{p.name}})*`
  ].join("\\n");
  downloadFile("editorial-publication.md", md, "text/markdown;charset=utf-8");
}};

btnExportHtml.onclick = () => {{
  btnApply.click();
  const p = PALETTES[activePalId];
  const doc = `<!DOCTYPE html><html><head><meta charset="UTF-8"><title>${{SPEC.title}}</title>
  <style>body{{font-family:Georgia,serif;background:#FAF7F1;color:#1E1D1B;max-width:760px;margin:48px auto;padding:48px;border:1px solid #D4C7B4;line-height:1.75;}}
  h1{{font-style:italic;font-size:40px;font-weight:400;}} blockquote{{border-left:3px solid ${{p.accent_secondary}};padding-left:18px;font-style:italic;}}
  .ey{{color:${{p.accent}};font-size:11px;letter-spacing:0.25em;text-transform:uppercase;}}</style></head><body>
  <div class="ey">${{SPEC.edition}}</div><h1>${{SPEC.title}}</h1><p>${{SPEC.subtitle}}</p>
  <blockquote>"${{SPEC.manifesto}}"</blockquote>
  ${{SPEC.chapters.map(c => `<hr><div class="ey">${{c.plate}} · ${{c.eyebrow}}</div><h2><i>${{c.heading}}</i></h2><p>${{c.summary}}</p><ul>${{c.highlights.map(h=>`<li>${{h}}</li>`).join("")}}</ul><blockquote>"${{c.quote}}"</blockquote>`).join("")}}
  </body></html>`;
  downloadFile("editorial-booklet.html", doc, "text/html;charset=utf-8");
}};

applyPalette(activePalId);
renderExhibition();
</script>
</body>
</html>
"""
    out.write_text(html, encoding="utf-8")
    return out
