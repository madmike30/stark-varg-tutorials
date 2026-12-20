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
                    label = step.get("notice_label")
                    check = step.get("safety_check")
                    self.assertEqual(bool(check), label == "Safety check")
                    self.assertEqual(bool(step["uncertainty"]), label in {
                        "Safety stop", "Source conflict", "Missing specification"
                    })
                    if item["slug"] == "remove-and-install-rear-brake-master-cylinder-stark-varg-mx-1-2" and n == 4:
                        self.assertEqual(label, "Safety stop")
                    if label:
                        message = step["uncertainty"] or check
                        self.assertIn(label, text)
                        self.assertIn(message, text)
                        self.assertIn(f"**{label}** — {message}", md)
                    self.assertEqual("Check fitted version" in text, n == 0 or step["body"].startswith("Check fitted version · "))
                    if n == 0:
                        self.assertIn(fit, text)
                    reference = step.get("catalog_reference")
                    self.assertEqual("Stark parts catalog only" in text, bool(reference))
                    if reference:
                        self.assertTrue(step["body"].startswith("Check fitted version · "))
                        self.assertTrue(step["uncertainty"])
                        self.assertFalse(step["verified_instruction"])
                        self.assertIn(reference, text)
                        self.assertIn(reference, md)
                    verified = step["verified_instruction"]
                    self.assertEqual("Verified instruction" in text, bool(verified))
                    if verified:
                        self.assertIn("Verified instruction · " + verified, md)
                        self.assertIn(verified, text)
                    self.assertEqual("Partial view." in text, step["reference_view"])
                    for key in ("title", "body", "uncertainty"):
                        self.assertIn(" ".join(step[key].split()), text)
                    link = page["/Annots"][0].get_object()["/A"]["/URI"]
                    self.assertEqual(link, item["video_url"] + "&t=" + str(int(step["timestamp"])) + "s")

    def test_source_comparisons_stay_in_their_warning(self):
        refs = json.loads((ROOT / "scripts/source_references.json").read_text(encoding="utf8"))
        stages = json.loads((ROOT / "scripts/illustrated.json").read_text(encoding="utf8"))
        data = json.loads((ROOT / "data/library.json").read_text(encoding="utf8"))
        used = {key: [] for key in refs}
        for guide in data["illustrated"]:
            slug = guide["slug"]
            for raw, step in zip(stages[slug], guide["guide"]["steps"], strict=True):
                if " · reference:" not in raw[3]:
                    continue
                label, key = raw[3].split(" · reference:")
                used[key].append([slug, raw[0]])
                self.assertIn(label, ("Source conflict", "Missing specification"))
                self.assertEqual(label, step["notice_label"])
                self.assertEqual(step["uncertainty"], refs[key]["text"])
                self.assertTrue(step["uncertainty"].startswith("Stop before tightening"))
                self.assertNotIn("Selected reference:", step["verified_instruction"])
        for key, targets in used.items():
            self.assertTrue(targets)
            self.assertCountEqual(targets, refs[key]["targets"])

    def test_scoped_manual_targets(self):
        def load(name):
            return json.loads((ROOT / name).read_text(encoding="utf8"))

        stages = load("scripts/illustrated.json")
        manual = load("scripts/manual_instructions.json")
        self.assertEqual(len(manual["rk-520mxu"]["targets"]), 5)
        self.assertIn("UCT2100(50)", manual["rk-520mxu"]["text"])
        assigned = {key: [] for key in manual}
        for slug, steps in stages.items():
            frames = load(f"reviews/{slug}/manifest.json")["frames"]
            for index, _, body, warning, *extra in steps:
                key = extra[0][7:] if extra and extra[0].startswith("manual:") else None
                if key:
                    assigned[key].append([slug, index])
                if frames[index - 1].get("disputed") and not warning:
                    self.assertTrue(key and body.startswith("Check fitted version · "), (slug, index))
                    self.assertIn("Stop", body)
        for key, targets in assigned.items():
            self.assertCountEqual(targets, manual[key]["targets"], key)
        self.assertEqual(len(assigned["hand-clamp"]), 8)
        self.assertEqual(len(assigned["mx-seat"]), 2)
        self.assertEqual(len(assigned["mx12-seat"] + assigned["mx12-seat-panel"]), 9)
        self.assertEqual(len(assigned["mx-front-slider"]), 2)
        self.assertEqual(len(assigned["mx12-lower-fender"]), 1)
        self.assertEqual(len(assigned["brembo-catalog"]), 3)
        for key, targets in assigned.items():
            if manual[key].get("source") == "catalog":
                for slug, index in targets:
                    stage = next(s for s in stages[slug] if s[0] == index)
                    self.assertTrue(stage[3], (slug, index))
