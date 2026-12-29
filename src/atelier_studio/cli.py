"""CLI entry point for generating synchronized Couture x Getty PPTX, URL, DOCX, PDF-HTML & MD."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil

from .doc_builder import build_editorial_docx, build_editorial_dossier_html, build_editorial_markdown
from .pptx_builder import build_couture_pptx
from .web_builder import build_exhibition_web


def generate_suite(spec_path: str | Path, palette_id: str, output_dir: str | Path) -> dict[str, Path]:
    """Generate all five artistic deliverable formats from one creative brief."""
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    artifacts = {
        "pptx": build_couture_pptx(spec, palette_id, out / "maison_presentation.pptx"),
        "web": build_exhibition_web(spec, palette_id, out / "index.html"),
        "docx": build_editorial_docx(spec, palette_id, out / "editorial_dossier.docx"),
        "dossier_html": build_editorial_dossier_html(spec, palette_id, out / "editorial_booklet.html"),
        "markdown": build_editorial_markdown(spec, palette_id, out / "editorial_publication.md"),
    }

    # Mirror interactive URL showcase to docs/index.html for GitHub Pages if at repo root
    repo_root = out.parent
    if (repo_root / "plugin.json").exists():
        docs = repo_root / "docs"
        docs.mkdir(parents=True, exist_ok=True)
        shutil.copy2(artifacts["web"], docs / "index.html")
        shutil.copy2(artifacts["dossier_html"], docs / "editorial_booklet.html")

    print("=== Maison Galliano x Getty Atelier — Suite Generated ===")
    for k, p in artifacts.items():
        print(f"  [{k:12s}] -> {p}")
    return artifacts


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Couture x Getty PPTX, URL, DOCX & Editorial Docs.")
    parser.add_argument("--spec", default="examples/maison_exhibition.json", help="Path to creative brief JSON.")
    parser.add_argument(
        "--palette",
        default="galliano-couture",
        choices=["galliano-couture", "getty-travertine", "beverly-regency"],
        help="Signature aesthetic house palette.",
    )
    parser.add_argument("--out", default="outputs", help="Output directory.")
    args = parser.parse_args()
    generate_suite(args.spec, args.palette, args.out)


if __name__ == "__main__":
    main()
