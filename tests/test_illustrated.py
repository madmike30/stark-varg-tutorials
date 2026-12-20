import json
from pathlib import Path
import unittest

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


class IllustratedTests(unittest.TestCase):
    def test_all_sources_and_local_warnings(self):
        data = json.loads((ROOT / "data/library.json").read_text(encoding="utf8"))
        service = {i["slug"] for i in data["tutorials"]}
        illustrated = {i["slug"] for i in data["illustrated"]}
        self.assertFalse(service & illustrated)
        self.assertEqual(service | illustrated, {p.parent.name for p in (ROOT / "reviews").glob("*/manifest.json")})
        for item in data["illustrated"]:
            g = item["guide"]
            self.assertTrue(item["illustrated"] and g["draft"] and g["limited"])
            self.assertTrue(any(s["uncertainty"] or s["verified_instruction"] for s in g["steps"]))
            pdf = PdfReader(ROOT / item["pdf_url"])
            md = (ROOT / "illustrated" / item["slug"] / "tutorial.md").read_text(encoding="utf8")
            fit = g["preparation"][1]
            self.assertTrue(fit.startswith("Check fitted version · "))
            self.assertIn(fit, md)
            for n, (step, name, page) in enumerate(zip(g["steps"], g["images"], pdf.pages, strict=True)):
                with self.subTest(slug=item["slug"], photo=name):
                    self.assertNotIn("torque_nm", step)
                    self.assertIn(step["body"], md)
                    self.assertIn(name, md)
                    self.assertEqual(len(page.images), 1)
                    text = " ".join(page.extract_text().split())
                    self.assertIn("UNVERIFIED VISUAL GUIDE", text)
                    self.assertEqual("Unresolved specification" in text, bool(step["uncertainty"]))
                    self.assertEqual("Check fitted version" in text, n == 0)
                    if n == 0:
                        self.assertIn(fit, text)
                    verified = step["verified_instruction"]
                    self.assertEqual("Verified instruction" in text, bool(verified))
                    if verified:
                        self.assertIn("Verified instruction · " + verified, md)
                        self.assertIn(verified, text)
                    if step["uncertainty"]:
                        self.assertIn("**Unresolved specification** — " + step["uncertainty"], md)
                    self.assertEqual("Partial view." in text, step["reference_view"])
                    for key in ("title", "body", "uncertainty"):
                        self.assertIn(" ".join(step[key].split()), text)
                    link = page["/Annots"][0].get_object()["/A"]["/URI"]
                    self.assertEqual(link, item["video_url"] + "&t=" + str(int(step["timestamp"])) + "s")
