"""Maison Galliano × Getty Atelier — Multi-Format Artistic Creative Engine."""

from .tokens import PALETTES, AtelierPalette, get_palette
from .pptx_builder import build_couture_pptx
from .doc_builder import build_editorial_docx, build_editorial_dossier_html, build_editorial_markdown
from .web_builder import build_exhibition_web

__all__ = [
    "PALETTES",
    "AtelierPalette",
    "get_palette",
    "build_couture_pptx",
    "build_editorial_docx",
    "build_editorial_dossier_html",
    "build_editorial_markdown",
    "build_exhibition_web",
]
__version__ = "1.0.0"
