import json
from pathlib import Path
import sys
import unittest

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_public import catalog


class PublicLibraryTests(unittest.TestCase):
    def test_release(self):
        data = catalog()
        self.assertEqual(data, json.loads((ROOT / "data/library.json").read_text(encoding="utf8")))
        exclusions = (ROOT / "_config.yml").read_text(encoding="utf8").splitlines()
        for path in ("videos", "reviews", "data/tutorials.json", "data/workshop.json"):
            self.assertIn("  - " + path, exclusions)
        self.assertFalse((ROOT / ".nojekyll").exists())
        for item in data["tutorials"]:
            slug = item["slug"]
            guide = item["guide"]
            with self.subTest(slug=slug):
                self.assertFalse(guide["draft"] or guide["limited"])
                self.assertEqual(item["pdf_url"], f"guides/{slug}/output/pdf/{slug}.pdf")
                md = (ROOT / "guides" / slug / "tutorial.md").read_text(encoding="utf8")
                self.assertNotIn("DRAFT", md)
                for step, image in zip(guide["steps"], guide["images"], strict=True):
                    self.assertIn(step["body"], md)
                    self.assertIn("(assets/screenshots/" + image + ")", md)
                pdf = PdfReader(ROOT / item["pdf_url"])
                self.assertEqual(sum(len(p.images) for p in pdf.pages), len(guide["steps"]))
                for page in pdf.pages:
                    text = page.extract_text()
                    self.assertIn("Independent reference", text)
                    self.assertNotIn("DRAFT", text)

    def test_homepage_assets(self):
        import re
        html = (ROOT / "index.html").read_text(encoding="utf8")
        self.assertIn('id="library"', html)
        self.assertIn('id="tutorial-list"', html)
        self.assertNotIn('videos/', html)
        css = (ROOT / "assets/site.css").read_text(encoding="utf8")
        self.assertNotRegex(css, r"(?m)(?:^|,)article[,{]")
        for asset in re.findall(r'(?:src|href)="(assets/[^"?]+)', html):
            self.assertTrue((ROOT / asset).is_file(), asset)
        script = (ROOT / "assets/site.js").read_text(encoding="utf8")
        self.assertIn('fetch("data/library.json")', script)
        self.assertNotIn("data/tutorials.json", script)
