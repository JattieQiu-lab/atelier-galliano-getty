"""Procedural Watercolor & Ink-and-Wash Art Engine (inspired by Tyler Hobbs' generative watercolor algorithm).

Uses NumPy + Pillow to synthesize:
- Cold-press Arches cotton watercolor paper texture (multi-octave grain)
- Recursive polygon-subdivision wet-on-wet watercolor blooms with capillary pigment edges
- Hand-painted botanical fronds (Martinique banana leaves, Getty olive branches, Galliano silk florals)
- Architectural ink-and-wash arches & gold-leaf foil splatters
- Painterly photo-to-watercolor wash transfer with hand-feathered deckled paper margins
"""

from __future__ import annotations

import math
from pathlib import Path
import random

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps


def _hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def make_watercolor_paper(w: int, h: int, base_hex: str, seed: int = 1, strength: float = 0.055) -> Image.Image:
    """Generate tactile cold-press cotton watercolor paper with multi-scale organic fiber grain."""
    rng = np.random.default_rng(seed)
    base = np.array(_hex_rgb(base_hex), dtype=np.float32)

    # Fine tooth + medium cotton clouding + subtle horizontal laid fibers
    n_fine = rng.normal(0.0, 1.0, (h, w)).astype(np.float32)
    coarse_h, coarse_w = max(8, h // 16), max(8, w // 16)
    n_coarse = rng.normal(0.0, 1.0, (coarse_h, coarse_w)).astype(np.float32)
    coarse_img = Image.fromarray(((n_coarse - n_coarse.min()) / (np.ptp(n_coarse) + 1e-6) * 255).astype(np.uint8))
    coarse_up = np.array(coarse_img.resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0 - 0.5

    med_h, med_w = max(16, h // 4), max(16, w // 4)
    n_med = rng.normal(0.0, 1.0, (med_h, med_w)).astype(np.float32)
    med_img = Image.fromarray(((n_med - n_med.min()) / (np.ptp(n_med) + 1e-6) * 255).astype(np.uint8))
    med_up = np.array(med_img.resize((w, h), Image.Resampling.BICUBIC), dtype=np.float32) / 255.0 - 0.5

    grain = (0.35 * n_fine * 0.25 + 0.45 * med_up + 0.55 * coarse_up) * (255.0 * strength)
    arr = np.clip(base[None, None, :] + grain[:, :, None], 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def _deform_polygon(
    pts: list[tuple[float, float]],
    depth: int,
    variance: float,
    rng: random.Random,
) -> list[tuple[float, float]]:
    """Tyler Hobbs recursive edge-midpoint polygon deformation for authentic watercolor shapes."""
    cur = list(pts)
    for _ in range(depth):
        nxt: list[tuple[float, float]] = []
        n = len(cur)
        for i in range(n):
            x1, y1 = cur[i]
            x2, y2 = cur[(i + 1) % n]
            mx, my = 0.5 * (x1 + x2), 0.5 * (y1 + y2)
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy)
            if length > 1e-3:
                nx, ny = -dy / length, dx / length
                offset = rng.gauss(0.0, variance * length)
                mx += nx * offset
                my += ny * offset
            nxt.append((x1, y1))
            nxt.append((mx, my))
        cur = nxt
    return cur


def _regular_poly(cx: float, cy: float, rx: float, ry: float, sides: int, rng: random.Random) -> list[tuple[float, float]]:
    pts = []
    rot = rng.uniform(0.0, math.tau)
    for i in range(sides):
        ang = rot + math.tau * i / sides
        jitter = rng.uniform(0.82, 1.18)
        pts.append((cx + math.cos(ang) * rx * jitter, cy + math.sin(ang) * ry * jitter))
    return pts


def paint_watercolor_bloom(
    canvas: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color_hex: str,
    layers: int = 28,
    alpha_per_layer: int = 11,
    seed: int = 0,
    blur_radius: float = 3.5,
    wet_edge: bool = True,
) -> Image.Image:
    """Paint a multi-glazed wet-on-wet watercolor pigment bloom with optional capillary edge."""
    rng = random.Random(seed)
    rgb = _hex_rgb(color_hex)
    base_poly = _regular_poly(cx, cy, rx, ry, sides=9, rng=rng)
    base_deformed = _deform_polygon(base_poly, depth=3, variance=0.22, rng=rng)

    rgba = canvas.convert("RGBA")
    w, h = rgba.size

    # Accumulate translucent watercolor glazes on an overlay
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for k in range(layers):
        layer_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer_img)
        poly = _deform_polygon(base_deformed, depth=2, variance=0.16, rng=rng)
        # Subtle hue/luminance pigment granulation per glaze
        dr = rng.randint(-10, 10)
        dg = rng.randint(-10, 10)
        db = rng.randint(-10, 10)
        col = (
            max(0, min(255, rgb[0] + dr)),
            max(0, min(255, rgb[1] + dg)),
            max(0, min(255, rgb[2] + db)),
            alpha_per_layer,
        )
        draw.polygon(poly, fill=col)
        if wet_edge and k % 5 == 0:
            edge_col = (max(0, rgb[0] - 28), max(0, rgb[1] - 28), max(0, rgb[2] - 28), min(255, alpha_per_layer + 8))
            draw.line(poly + [poly[0]], fill=edge_col, width=2)
        overlay = Image.alpha_composite(overlay, layer_img)

    if blur_radius > 0:
        overlay = overlay.filter(ImageFilter.GaussianBlur(radius=blur_radius))

    return Image.alpha_composite(rgba, overlay).convert("RGB")


def paint_brush_ribbon(
    canvas: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    thickness: float,
    color_hex: str,
    seed: int = 1,
    layers: int = 22,
    alpha: int = 13,
) -> Image.Image:
    """Paint a sweeping horizontal or diagonal dry-brush watercolor ribbon."""
    rng = random.Random(seed)
    rgb = _hex_rgb(color_hex)
    rgba = canvas.convert("RGBA")
    w, h = rgba.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / length, dx / length

    steps = 12
    top_pts, bot_pts = [], []
    for i in range(steps + 1):
        t = i / steps
        px = x0 + dx * t
        py = y0 + dy * t
        # Tapered ends like a real sable watercolor brush
        taper = math.sin(math.pi * t) ** 0.55
        half_w = thickness * 0.5 * (0.35 + 0.65 * taper)
        wobble = math.sin(t * math.pi * 2.5 + seed) * thickness * 0.14
        top_pts.append((px + nx * (half_w + wobble), py + ny * (half_w + wobble)))
        bot_pts.append((px - nx * (half_w - wobble), py - ny * (half_w - wobble)))
    ribbon = top_pts + list(reversed(bot_pts))

    for _ in range(layers):
        layer_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer_img)
        poly = _deform_polygon(ribbon, depth=2, variance=0.14, rng=rng)
        draw.polygon(poly, fill=(rgb[0], rgb[1], rgb[2], alpha))
        overlay = Image.alpha_composite(overlay, layer_img)

    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=3.0))
    return Image.alpha_composite(rgba, overlay).convert("RGB")


def paint_gold_leaf_flecks(
    canvas: Image.Image,
    x_range: tuple[int, int],
    y_range: tuple[int, int],
    count: int = 45,
    gold_hex: str = "#D4AF63",
    seed: int = 9,
) -> Image.Image:
    """Scatter delicate 24k gold-leaf flecks and watercolor droplets."""
    rng = random.Random(seed)
    rgb = _hex_rgb(gold_hex)
    rgba = canvas.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    for _ in range(count):
        cx = rng.uniform(*x_range)
        cy = rng.uniform(*y_range)
        r = rng.uniform(1.5, 6.5) ** 1.15
        poly = _regular_poly(cx, cy, r, r * rng.uniform(0.55, 1.3), sides=6, rng=rng)
        alpha = rng.randint(95, 210)
        draw.polygon(poly, fill=(rgb[0], rgb[1], rgb[2], alpha))

    return Image.alpha_composite(rgba, overlay).convert("RGB")


def paint_botanical_frond(
    canvas: Image.Image,
    origin: tuple[float, float],
    angle_deg: float,
    length: float,
    leaf_color_hex: str,
    ink_hex: str,
    leaf_pairs: int = 7,
    style: str = "olive",
    seed: int = 3,
) -> Image.Image:
    """Paint an ink-and-wash botanical branch (olive / Martinique banana leaf / silk floral)."""
    rng = random.Random(seed)
    rgb = _hex_rgb(leaf_color_hex)
    ink = _hex_rgb(ink_hex)
    rgba = canvas.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    rad = math.radians(angle_deg)
    ox, oy = origin
    # Gentle curved stem
    stem_pts = []
    for i in range(18):
        t = i / 17.0
        bend = math.sin(t * math.pi) * length * 0.08
        sx = ox + math.cos(rad) * (length * t) - math.sin(rad) * bend
        sy = oy + math.sin(rad) * (length * t) + math.cos(rad) * bend
        stem_pts.append((sx, sy))

    # Paint translucent watercolor leaflets
    for p in range(1, leaf_pairs + 1):
        t = p / (leaf_pairs + 0.8)
        idx = min(len(stem_pts) - 1, int(t * (len(stem_pts) - 1)))
        sx, sy = stem_pts[idx]
        scale = math.sin(math.pi * t) ** 0.55
        for side in (-1, 1):
            l_ang = rad + side * math.radians(48 if style == "banana" else 36) + rng.uniform(-0.08, 0.08)
            l_len = length * (0.28 if style == "banana" else 0.16) * (0.55 + 0.55 * scale)
            l_wid = l_len * (0.34 if style == "banana" else 0.28)
            # Almond leaf polygon
            pts = []
            for k in range(12):
                u = k / 11.0
                along = l_len * u
                across = math.sin(math.pi * u) * l_wid
                pts.append((sx + math.cos(l_ang) * along - math.sin(l_ang) * across,
                            sy + math.sin(l_ang) * along + math.cos(l_ang) * across))
            for k in range(11, -1, -1):
                u = k / 11.0
                along = l_len * u
                across = -math.sin(math.pi * u) * l_wid * 0.72
                pts.append((sx + math.cos(l_ang) * along - math.sin(l_ang) * across,
                            sy + math.sin(l_ang) * along + math.cos(l_ang) * across))
            # Multi-pass translucent glaze per leaf
            for _ in range(3):
                jitter_poly = [(x + rng.uniform(-2, 2), y + rng.uniform(-2, 2)) for x, y in pts]
                draw.polygon(jitter_poly, fill=(rgb[0], rgb[1], rgb[2], rng.randint(42, 72)))
            # Delicate botanical vein line
            vx = sx + math.cos(l_ang) * l_len * 0.85
            vy = sy + math.sin(l_ang) * l_len * 0.85
            draw.line([(sx, sy), (vx, vy)], fill=(ink[0], ink[1], ink[2], 95), width=1)

    # Ink stem on top
    draw.line(stem_pts, fill=(ink[0], ink[1], ink[2], 145), width=2)
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=0.6))
    return Image.alpha_composite(rgba, overlay).convert("RGB")


def paint_architectural_arch_ink(
    canvas: Image.Image,
    cx: float,
    bottom_y: float,
    radius: float,
    pillar_h: float,
    ink_hex: str,
    alpha: int = 120,
) -> Image.Image:
    """Draw a delicate Getty / Regency architectural ink-and-wash double arch."""
    ink = _hex_rgb(ink_hex)
    rgba = canvas.convert("RGBA")
    overlay = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    for dr, width in ((0, 2), (-radius * 0.14, 1)):
        r = radius + dr
        top_y = bottom_y - pillar_h
        col = (ink[0], ink[1], ink[2], alpha)
        draw.line([(cx - r, bottom_y), (cx - r, top_y)], fill=col, width=width)
        draw.line([(cx + r, bottom_y), (cx + r, top_y)], fill=col, width=width)
        draw.arc([cx - r, top_y - r, cx + r, top_y + r], start=180, end=360, fill=col, width=width)
    draw.line([(cx - radius * 1.28, bottom_y), (cx + radius * 1.28, bottom_y)], fill=(ink[0], ink[1], ink[2], alpha), width=2)
    return Image.alpha_composite(rgba, overlay).convert("RGB")


def photo_to_watercolor_vignette(
    src_path: Path,
    target_size: tuple[int, int],
    paper_hex: str,
    tint_hex: str | None = None,
    seed: int = 5,
) -> Image.Image:
    """Convert an architectural/sculpture image into a soft hand-painted watercolor vignette on paper."""
    w, h = target_size
    im = Image.open(src_path).convert("RGB")
    # Center-crop to target aspect ratio
    src_ratio = im.width / im.height
    dst_ratio = w / h
    if src_ratio > dst_ratio:
        nw = int(im.height * dst_ratio)
        left = (im.width - nw) // 2
        im = im.crop((left, 0, left + nw, im.height))
    else:
        nh = int(im.width / dst_ratio)
        top = (im.height - nh) // 2
        im = im.crop((0, top, im.width, top + nh))
    im = im.resize((w, h), Image.Resampling.LANCZOS)

    # 1. Painterly pigment simplification (repeated median + gentle smoothing)
    painted = im.filter(ImageFilter.MedianFilter(size=7))
    painted = painted.filter(ImageFilter.SMOOTH_MORE)
    painted = ImageEnhance.Color(painted).enhance(1.18)
    painted = ImageEnhance.Contrast(painted).enhance(1.06)

    # 2. Extract delicate ink-and-wash edges
    edges = ImageOps.grayscale(im).filter(ImageFilter.FIND_EDGES)
    edges = ImageOps.invert(edges)
    edges = ImageEnhance.Contrast(edges).enhance(1.3)
    edges_arr = np.array(edges, dtype=np.float32) / 255.0
    # Blend faint graphite/sepia ink contours (0.82..1.0)
    edge_factor = 0.80 + 0.20 * edges_arr[:, :, None]

    # 3. Multiply with cold-press paper grain
    paper = make_watercolor_paper(w, h, paper_hex, seed=seed, strength=0.06)
    p_arr = np.array(painted, dtype=np.float32) * edge_factor
    if tint_hex:
        t_rgb = np.array(_hex_rgb(tint_hex), dtype=np.float32)
        p_arr = p_arr * 0.84 + t_rgb[None, None, :] * 0.16
    paper_arr = np.array(paper, dtype=np.float32)
    # Soft watercolor paper absorption
    blended = np.clip(p_arr * (0.90 + 0.10 * (paper_arr / 255.0)), 0, 255).astype(np.uint8)
    wc_img = Image.fromarray(blended, mode="RGB")

    # 4. Organic feathered deckled watercolor mask around the edges
    rng = random.Random(seed + 99)
    mask = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask)
    inset_x, inset_y = w * 0.08, h * 0.08
    rect_pts = [
        (inset_x, inset_y), (w * 0.5, inset_y * 0.85), (w - inset_x, inset_y),
        (w - inset_x * 0.85, h * 0.5), (w - inset_x, h - inset_y),
        (w * 0.5, h - inset_y * 0.85), (inset_x, h - inset_y), (inset_x * 0.85, h * 0.5),
    ]
    organic_frame = _deform_polygon(rect_pts, depth=3, variance=0.14, rng=rng)
    draw.polygon(organic_frame, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=min(w, h) * 0.035))

    return Image.composite(wc_img, paper, mask)


def generate_deck_watercolor_pack(palette_id: str, out_dir: Path, raw_art_dir: Path) -> dict[str, Path]:
    """Generate 12 COMPLETELY UNIQUE watercolor artworks for one 12-slide presentation deck."""
    out_dir.mkdir(parents=True, exist_ok=True)

    # Curated watercolor pigment palettes per house (always rich watercolor on fine cotton paper!)
    schemes = {
        "galliano-couture": {
            "paper": "#F6EFE4",       # Antique Dior parchment cotton paper!
            "primary": "#7E1F2B",     # Galliano crimson velvet silk wash
            "secondary": "#2A2338",   # Nocturnal Marchesa Casati midnight plum-indigo
            "gold": "#C8A04A",        # 24k baroque gold leaf
            "accent": "#B56A57",      # Warm antique rose-ochre
            "ink": "#2C1E20",
            "botanical": "olive",
            "photo_a": "getty_villa_plate.jpg",
            "photo_b": "getty_center_hero.jpg",
        },
        "getty-travertine": {
            "paper": "#F5F0E6",       # Sun-washed Roman travertine cotton paper
            "primary": "#B59668",     # Warm Tivoli travertine ochre wash
            "secondary": "#567482",   # Pacific coastal slate-blue reflecting pool
            "gold": "#9A7B4F",        # Museum bronze
            "accent": "#6E7F5E",      # Getty Villa Mediterranean olive green
            "ink": "#352F28",
            "botanical": "olive",
            "photo_a": "getty_center_hero.jpg",
            "photo_b": "getty_villa_plate.jpg",
        },
        "beverly-regency": {
            "paper": "#FAF0E9",       # Beverly Hills Hotel sunlit blush cotton paper
            "primary": "#1F5A47",     # Martinique emerald banana-leaf wash
            "secondary": "#D98A7E",   # Sunset dusty-pink terracotta blush
            "gold": "#C59B48",        # Champagne brass leaf
            "accent": "#487B5E",      # Tropical palm sap green
            "ink": "#183B30",
            "botanical": "banana",
            "photo_a": "beverly_hills_plate.jpg",
            "photo_b": "beverly_hills_hero.jpg",
        },
    }
    sc = schemes[palette_id]
    files: dict[str, Path] = {}

    # 1. Cover (16:9) — Dramatic right-side wet-on-wet watercolor blooms + architectural arch + botanical + gold leaf
    c1 = make_watercolor_paper(1280, 720, sc["paper"], seed=101)
    c1 = paint_watercolor_bloom(c1, 980, 340, 310, 260, sc["primary"], layers=30, alpha_per_layer=9, seed=11)
    c1 = paint_watercolor_bloom(c1, 860, 490, 250, 200, sc["secondary"], layers=26, alpha_per_layer=8, seed=12)
    c1 = paint_watercolor_bloom(c1, 1110, 170, 210, 170, sc["gold"], layers=22, alpha_per_layer=8, seed=13)
    c1 = paint_architectural_arch_ink(c1, 980, 620, 170, 260, sc["ink"], alpha=105)
    c1 = paint_botanical_frond(c1, (1180, 670), -122, 420, sc["accent"], sc["ink"], 8, sc["botanical"], seed=14)
    c1 = paint_gold_leaf_flecks(c1, (720, 1220), (80, 640), count=55, gold_hex=sc["gold"], seed=15)
    p1 = out_dir / "s01_cover.jpg"
    c1.save(p1, quality=88)
    files["s01"] = p1

    # 2. Contents Left Botanical Strip (vertical 520x720)
    c2 = make_watercolor_paper(520, 720, sc["paper"], seed=102)
    c2 = paint_watercolor_bloom(c2, 240, 340, 230, 310, sc["secondary"], layers=26, alpha_per_layer=9, seed=21)
    c2 = paint_watercolor_bloom(c2, 310, 520, 190, 200, sc["primary"], layers=24, alpha_per_layer=9, seed=22)
    c2 = paint_botanical_frond(c2, (80, 690), -64, 560, sc["accent"], sc["ink"], 9, sc["botanical"], seed=23)
    c2 = paint_botanical_frond(c2, (440, 70), 125, 360, sc["primary"], sc["ink"], 6, sc["botanical"], seed=24)
    c2 = paint_gold_leaf_flecks(c2, (40, 480), (40, 680), count=40, gold_hex=sc["gold"], seed=25)
    p2 = out_dir / "s02_contents.jpg"
    c2.save(p2, quality=88)
    files["s02"] = p2

    # 3. Chapter I Divider (16:9) — Diagonal cascading wet-on-wet silk/stone veil
    c3 = make_watercolor_paper(1280, 720, sc["paper"], seed=103)
    c3 = paint_brush_ribbon(c3, 680, -40, 1260, 740, 380, sc["primary"], seed=31, layers=24, alpha=10)
    c3 = paint_watercolor_bloom(c3, 1020, 240, 260, 220, sc["gold"], layers=22, alpha_per_layer=9, seed=32)
    c3 = paint_architectural_arch_ink(c3, 980, 640, 195, 290, sc["ink"], alpha=110)
    c3 = paint_gold_leaf_flecks(c3, (740, 1240), (60, 660), count=35, gold_hex=sc["gold"], seed=33)
    p3 = out_dir / "s03_div1.jpg"
    c3.save(p3, quality=88)
    files["s03"] = p3

    # 4. Editorial Spread I — Framed Watercolor Painting A (unique subject!)
    c4 = photo_to_watercolor_vignette(raw_art_dir / sc["photo_a"], (640, 760), sc["paper"], sc["gold"], seed=41)
    p4 = out_dir / "s04_plate_a.jpg"
    c4.save(p4, quality=88)
    files["s04"] = p4

    # 5. Three Pillars — 3 COMPLETELY DIFFERENT watercolor medallions/headers (480x220 each)
    pillar_specs = [
        ("s05a", sc["primary"], sc["gold"], 51, "olive"),
        ("s05b", sc["secondary"], sc["accent"], 52, sc["botanical"]),
        ("s05c", sc["accent"], sc["primary"], 53, "banana"),
    ]
    for key, col_a, col_b, sd, bstyle in pillar_specs:
        cp = make_watercolor_paper(480, 220, sc["paper"], seed=sd)
        cp = paint_watercolor_bloom(cp, 170, 115, 170, 95, col_a, layers=24, alpha_per_layer=10, seed=sd + 10)
        cp = paint_watercolor_bloom(cp, 330, 105, 140, 85, col_b, layers=20, alpha_per_layer=9, seed=sd + 20)
        cp = paint_botanical_frond(cp, (40, 195), -24, 340, col_a, sc["ink"], 6, bstyle, seed=sd + 30)
        cp = paint_gold_leaf_flecks(cp, (40, 440), (20, 200), count=22, gold_hex=sc["gold"], seed=sd + 40)
        pp = out_dir / f"{key}_pillar.jpg"
        cp.save(pp, quality=88)
        files[key] = pp

    # 6. Quote I (16:9) — Soft ethereal watercolor halo behind centered quotation
    c6 = make_watercolor_paper(1280, 720, sc["paper"], seed=106)
    c6 = paint_watercolor_bloom(c6, 640, 360, 430, 230, sc["secondary"], layers=26, alpha_per_layer=7, seed=61, blur_radius=7.0)
    c6 = paint_watercolor_bloom(c6, 520, 300, 260, 160, sc["gold"], layers=20, alpha_per_layer=7, seed=62, blur_radius=6.0)
    c6 = paint_watercolor_bloom(c6, 780, 410, 240, 150, sc["primary"], layers=20, alpha_per_layer=6, seed=63, blur_radius=6.0)
    c6 = paint_gold_leaf_flecks(c6, (220, 1060), (140, 580), count=45, gold_hex=sc["gold"], seed=64)
    p6 = out_dir / "s06_quote1.jpg"
    c6.save(p6, quality=88)
    files["s06"] = p6

    # 7. Chapter II Divider (16:9) — Left watercolor wash column + botanical arch
    c7 = make_watercolor_paper(1280, 720, sc["paper"], seed=107)
    c7 = paint_watercolor_bloom(c7, 260, 360, 290, 340, sc["secondary"], layers=28, alpha_per_layer=9, seed=71)
    c7 = paint_watercolor_bloom(c7, 180, 520, 240, 210, sc["accent"], layers=24, alpha_per_layer=9, seed=72)
    c7 = paint_botanical_frond(c7, (60, 690), -68, 560, sc["primary"], sc["ink"], 8, sc["botanical"], seed=73)
    c7 = paint_gold_leaf_flecks(c7, (50, 500), (60, 660), count=40, gold_hex=sc["gold"], seed=74)
    p7 = out_dir / "s07_div2.jpg"
    c7.save(p7, quality=88)
    files["s07"] = p7

    # 8. Key Figures (16:9) — Sweeping horizontal dry-brush watercolor stroke across center
    c8 = make_watercolor_paper(1280, 720, sc["paper"], seed=108)
    c8 = paint_brush_ribbon(c8, 70, 370, 1210, 350, 220, sc["gold"], seed=81, layers=22, alpha=8)
    c8 = paint_brush_ribbon(c8, 120, 410, 1160, 380, 140, sc["primary"], seed=82, layers=18, alpha=6)
    c8 = paint_gold_leaf_flecks(c8, (120, 1160), (240, 500), count=38, gold_hex=sc["gold"], seed=83)
    p8 = out_dir / "s08_figures.jpg"
    c8.save(p8, quality=88)
    files["s08"] = p8

    # 9. Editorial Spread II — Framed Watercolor Painting B (DIFFERENT subject from Slide 4!)
    c9 = photo_to_watercolor_vignette(raw_art_dir / sc["photo_b"], (640, 760), sc["paper"], sc["accent"], seed=91)
    p9 = out_dir / "s09_plate_b.jpg"
    c9.save(p9, quality=88)
    files["s09"] = p9

    # 10. Timeline (16:9) — Soft lower-horizon watercolor wash + 4 hand-painted pigment node blooms
    c10 = make_watercolor_paper(1280, 720, sc["paper"], seed=110)
    c10 = paint_brush_ribbon(c10, 0, 660, 1280, 640, 160, sc["secondary"], seed=1001, layers=20, alpha=8)
    node_cols = [sc["primary"], sc["gold"], sc["accent"], sc["secondary"]]
    for i, ncol in enumerate(node_cols):
        nx = 185 + i * 300
        c10 = paint_watercolor_bloom(c10, nx, 345, 36, 36, ncol, layers=18, alpha_per_layer=14, seed=1010 + i, blur_radius=2.0)
    c10 = paint_gold_leaf_flecks(c10, (100, 1180), (540, 700), count=32, gold_hex=sc["gold"], seed=1020)
    p10 = out_dir / "s10_timeline.jpg"
    c10.save(p10, quality=88)
    files["s10"] = p10

    # 11. Quote II (16:9) — Top-left & bottom-right corner botanical watercolor blooms
    c11 = make_watercolor_paper(1280, 720, sc["paper"], seed=111)
    c11 = paint_watercolor_bloom(c11, 130, 110, 230, 190, sc["primary"], layers=24, alpha_per_layer=9, seed=111)
    c11 = paint_botanical_frond(c11, (20, 20), 34, 340, sc["accent"], sc["ink"], 6, sc["botanical"], seed=112)
    c11 = paint_watercolor_bloom(c11, 1150, 610, 250, 200, sc["secondary"], layers=24, alpha_per_layer=9, seed=113)
    c11 = paint_botanical_frond(c11, (1260, 700), -146, 360, sc["primary"], sc["ink"], 6, sc["botanical"], seed=114)
    c11 = paint_gold_leaf_flecks(c11, (40, 340), (40, 260), count=20, gold_hex=sc["gold"], seed=115)
    c11 = paint_gold_leaf_flecks(c11, (940, 1240), (460, 680), count=20, gold_hex=sc["gold"], seed=116)
    p11 = out_dir / "s11_quote2.jpg"
    c11.save(p11, quality=88)
    files["s11"] = p11

    # 12. Closing (16:9) — Grand centered watercolor arch & botanical wreath + gold leaf
    c12 = make_watercolor_paper(1280, 720, sc["paper"], seed=112)
    c12 = paint_watercolor_bloom(c12, 640, 360, 380, 270, sc["gold"], layers=24, alpha_per_layer=7, seed=121, blur_radius=6.0)
    c12 = paint_watercolor_bloom(c12, 340, 520, 220, 170, sc["primary"], layers=22, alpha_per_layer=8, seed=122)
    c12 = paint_watercolor_bloom(c12, 940, 200, 220, 170, sc["secondary"], layers=22, alpha_per_layer=8, seed=123)
    c12 = paint_architectural_arch_ink(c12, 640, 635, 290, 260, sc["ink"], alpha=90)
    c12 = paint_botanical_frond(c12, (260, 640), -58, 320, sc["accent"], sc["ink"], 6, sc["botanical"], seed=124)
    c12 = paint_botanical_frond(c12, (1020, 640), -122, 320, sc["accent"], sc["ink"], 6, sc["botanical"], seed=125)
    c12 = paint_gold_leaf_flecks(c12, (260, 1020), (100, 620), count=50, gold_hex=sc["gold"], seed=126)
    p12 = out_dir / "s12_closing.jpg"
    c12.save(p12, quality=88)
    files["s12"] = p12

    return files
