"""Fine-Art Line-and-Wash (Ink-Outlined Watercolor) Processor for Real Museum Masterpieces.

Transforms high-resolution museum paintings, couture plates, sculptures, and botanicals into
crisp ink-outlined watercolor illustrations (钢笔淡彩 / 水彩勾线) on cold-press cotton paper:
  1. Multi-scale Sobel + Difference-of-Gaussians (DoG) delicate ink contour extraction
  2. Edge-preserving luminous watercolor wash glazing (soft pigment blending + paper lift)
  3. Subtle cold-press cotton paper grain absorption
  4. Clean museum matting or organic hand-feathered deckled watercolor edges
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from .watercolor_engine import make_watercolor_paper


def _hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _crop_and_resize(im: Image.Image, target_size: tuple[int, int]) -> Image.Image:
    w, h = target_size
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
    return im.resize((w, h), Image.Resampling.LANCZOS)


def render_ink_outlined_watercolor(
    src_path: Path,
    target_size: tuple[int, int],
    paper_hex: str = "#F5F0E6",
    ink_hex: str = "#2C221E",
    contour_strength: float = 0.72,
    wash_lift: float = 0.12,
    deckled_margin: bool = False,
    seed: int = 7,
) -> Image.Image:
    """Apply crisp ink-contour outlining + luminous watercolor wash glazing to a real artwork."""
    w, h = target_size
    orig = _crop_and_resize(Image.open(src_path).convert("RGB"), (w, h))

    # 1. Luminous Watercolor Pigment Wash (soften canvas/photo noise, keep rich brushstrokes & color)
    wash = orig.filter(ImageFilter.MedianFilter(size=5))
    wash = wash.filter(ImageFilter.SMOOTH)
    wash = ImageEnhance.Color(wash).enhance(1.16)
    wash = ImageEnhance.Contrast(wash).enhance(1.05)

    wash_arr = np.array(wash, dtype=np.float32)
    paper = make_watercolor_paper(w, h, paper_hex, seed=seed, strength=0.045)
    paper_arr = np.array(paper, dtype=np.float32)

    # Blend watercolor wash slightly toward luminous cotton paper (translucent pigment feel)
    wc_arr = wash_arr * (1.0 - wash_lift) + paper_arr * wash_lift
    # Multiply subtle paper tooth into highlights
    wc_arr = wc_arr * (0.92 + 0.08 * (paper_arr / 255.0))

    # 2. Crisp Fine-Art Ink Contour Outlining (Sobel gradient + Difference of Gaussians)
    gray = ImageOps.grayscale(orig)
    g1 = np.array(gray.filter(ImageFilter.GaussianBlur(radius=0.8)), dtype=np.float32)
    g2 = np.array(gray.filter(ImageFilter.GaussianBlur(radius=2.2)), dtype=np.float32)

    # Sobel gradient magnitude on smooth luminance
    gx = np.zeros_like(g1)
    gy = np.zeros_like(g1)
    gx[:, 1:-1] = (g1[:, 2:] - g1[:, :-2]) * 0.5
    gy[1:-1, :] = (g1[2:, :] - g1[:-2, :]) * 0.5
    grad = np.hypot(gx, gy)
    grad_norm = np.clip((grad - 6.0) / 34.0, 0.0, 1.0)

    # Fine dark-side DoG pen lines (captures delicate embroidery, petals, stone joints)
    dog = np.clip((g2 - g1 - 2.2) / 14.0, 0.0, 1.0)

    # Combined smooth anti-aliased ink line mask in [0, 1]
    line_mask = np.clip(0.65 * grad_norm + 0.55 * dog, 0.0, 1.0) ** 1.15
    line_mask = line_mask * contour_strength

    # Composite hand-inked contour lines in warm sepia / obsidian / emerald ink over the watercolor wash
    ink_rgb = np.array(_hex_rgb(ink_hex), dtype=np.float32)[None, None, :]
    out_arr = wc_arr * (1.0 - line_mask[:, :, None]) + ink_rgb * line_mask[:, :, None]
    out_img = Image.fromarray(np.clip(out_arr, 0, 255).astype(np.uint8), mode="RGB")

    if not deckled_margin:
        return out_img

    # Optional soft feathered watercolor fade into paper at the edges
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = np.minimum(xx, w - 1 - xx) / (w * 0.075)
    dy = np.minimum(yy, h - 1 - yy) / (h * 0.075)
    edge_alpha = np.clip(np.minimum(dx, dy), 0.0, 1.0)
    edge_alpha = edge_alpha * edge_alpha * (3.0 - 2.0 * edge_alpha)
    final_arr = out_arr * edge_alpha[:, :, None] + paper_arr * (1.0 - edge_alpha[:, :, None])
    return Image.fromarray(np.clip(final_arr, 0, 255).astype(np.uint8), mode="RGB")
