"""Verification suite for Maison Galliano x Getty Atelier plugin & multi-format generators."""

import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

from atelier_studio import PALETTES, get_palette
from atelier_studio.cli import generate_suite

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestAtelierPluginAndGenerators(unittest.TestCase):
    def test_plugin_manifest_and_skill_valid(self) -> None:
        manifest = json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "atelier-galliano-getty")
        self.assertTrue((REPO_ROOT / manifest["logo"]).exists())
        self.assertEqual(len(manifest["suggestedPrompts"]), 3)

        skill_md = REPO_ROOT / "skills" / "atelier-galliano-getty" / "SKILL.md"
        self.assertTrue(skill_md.exists())
        text = skill_md.read_text(encoding="utf-8")
        self.assertIn("name: atelier-galliano-getty", text)
        self.assertIn("Galliano", text)
        self.assertIn("Getty", text)
        self.assertIn("Beverly Hills", text)

    def test_all_three_palettes_registered(self) -> None:
        self.assertEqual(set(PALETTES.keys()), {"galliano-couture", "getty-travertine", "beverly-regency"})
        for pid in PALETTES:
            p = get_palette(pid)
            self.assertTrue(p.bg.startswith("#"))
            self.assertTrue(p.accent.startswith("#"))

    def test_generate_suite_produces_valid_pptx_docx_web_and_md(self) -> None:
        spec_path = REPO_ROOT / "examples" / "maison_exhibition.json"
        with tempfile.TemporaryDirectory() as tmp:
            arts = generate_suite(spec_path, "galliano-couture", tmp)

            # 1. Verify native OOXML PPTX archive & XML well-formedness
            with zipfile.ZipFile(arts["pptx"], "r") as zf:
                names = set(zf.namelist())
                self.assertIn("ppt/presentation.xml", names)
                self.assertIn("ppt/slides/slide1.xml", names)
                self.assertIn("ppt/slides/slide6.xml", names)
                for n in names:
                    if n.endswith(".xml") or n.endswith(".rels"):
                        ET.fromstring(zf.read(n))

            # 2. Verify native OOXML DOCX archive & XML well-formedness
            with zipfile.ZipFile(arts["docx"], "r") as zf:
                names = set(zf.namelist())
                self.assertIn("word/document.xml", names)
                doc_root = ET.fromstring(zf.read("word/document.xml"))
                self.assertIn("document", doc_root.tag)

            # 3. Verify interactive URL showcase HTML contains all 3 palettes & deck mode
            web_html = arts["web"].read_text(encoding="utf-8")
            self.assertIn("galliano-couture", web_html)
            self.assertIn("getty-travertine", web_html)
            self.assertIn("beverly-regency", web_html)
            self.assertIn("Launch Couture Deck", web_html)

            # 4. Verify print booklet HTML & curated Markdown
            self.assertIn("@page", arts["dossier_html"].read_text(encoding="utf-8"))
            self.assertIn("# L'Architecture du Rêve", arts["markdown"].read_text(encoding="utf-8"))


class TestTemplate(unittest.TestCase):
    def test_template_has_12_valid_slides_for_each_palette(self) -> None:
        from atelier_studio.template_builder import build_template_pptx

        with tempfile.TemporaryDirectory() as tmp:
            for pid in PALETTES:
                p = build_template_pptx(pid, Path(tmp) / f"{pid}.pptx")
                with zipfile.ZipFile(p) as zf:
                    slides = [n for n in zf.namelist() if n.startswith("ppt/slides/slide")]
                    self.assertEqual(len(slides), 12)
                    for n in zf.namelist():
                        if n.endswith((".xml", ".rels")):
                            ET.fromstring(zf.read(n))


if __name__ == "__main__":
    unittest.main()
