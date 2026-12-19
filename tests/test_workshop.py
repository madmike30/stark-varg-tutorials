import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_workshop import build, workshop


class WorkshopTests(unittest.TestCase):
    def test_workshop_theme_is_available_offline(self):
        import re
        css = (ROOT / "assets/workshop.css").read_text(encoding="utf8")
        worker = (ROOT / "workshop-sw.js").read_text(encoding="utf8")
        manifest = json.loads((ROOT / "workshop.webmanifest").read_text(encoding="utf8"))
        self.assertEqual(manifest["theme_color"], "#0d0e10")
        resources = re.findall(r"url\((garage/[^)]+)\)", css)
        self.assertIn("garage/tomorrow.ttf", resources)
        for resource in resources:
            self.assertTrue((ROOT / "assets" / resource).is_file())
            self.assertIn('"assets/' + resource + '"', worker)

    def setUp(self):
        target = TemporaryDirectory()
        self.addCleanup(target.cleanup)
        self.folder = Path(target.name)
        images = self.folder / "assets/screenshots"
        images.mkdir(parents=True)
        self.image = images / "step_01_bolt.jpg"
        self.image.write_bytes(b"example")
        self.frame = dict(name=self.image.stem, title="Check bolt", timestamp=1, reviewed=True)
        self.manifest = dict(status="approved", preparation=["Prepare"], frames=[self.frame])

    def test_source_required(self):
        self.frame.update(body="Tighten to 15 Nm.")
        with self.assertRaises(ValueError):
            workshop(self.folder, self.manifest)
        self.frame.update(torque_source="manual", torque_reference="Section 1, page 2", component="Bolt", torque_nm=15)
        self.assertTrue(workshop(self.folder, self.manifest, True)["draft"])
        self.frame["torque_source"] = "unresolved"
        with self.assertRaises(ValueError):
            workshop(self.folder, self.manifest)

    def test_disputed_values_are_preview_only(self):
        self.frame.update(disputed=True, torque_source="manual", component="Bolt",
                          torque_reference="Table", torque_nm=5)
        self.assertTrue(workshop(self.folder, self.manifest, True)["draft"])
        with self.assertRaisesRegex(ValueError, "conflicting"):
            workshop(self.folder, self.manifest)

    def test_catalog_value_requires_a_stark_product(self):
        self.frame.update(torque_source="part", component="Bolt",
                          torque_reference="SKU", torque_nm=5, part_url="https://example.org")
        with self.assertRaisesRegex(ValueError, "part link"):
            workshop(self.folder, self.manifest, True)

    def test_image_change_invalidates_resume(self):
        initial = workshop(self.folder, self.manifest)["revision"]
        self.image.write_bytes(b"new example")
        self.assertNotEqual(initial, workshop(self.folder, self.manifest)["revision"])

    def test_review_and_geometry(self):
        self.frame["reviewed"] = False
        with self.assertRaises(ValueError):
            workshop(self.folder, self.manifest)
        self.frame.update(reviewed=True, annotation=dict(x=1.1, y=0.1, label="Bolt"))
        with self.assertRaises(ValueError):
            workshop(self.folder, self.manifest)

    def test_partial_procedure_is_preview_only(self):
        self.manifest.update(scope_limit="Bench only", status="draft")
        self.assertTrue(workshop(self.folder, self.manifest, True)["limited"])
        self.manifest["status"] = "approved"
        with self.assertRaisesRegex(ValueError, "Limited"):
            workshop(self.folder, self.manifest)

    def test_published_index(self):
        data = build()
        self.assertEqual(data, (ROOT/"data/workshop.json").read_text(encoding="utf8"))
        guides = json.loads(data)["tutorials"]
        self.assertTrue(any("drain" in g["keywords"] for g in guides))
        self.assertTrue(all(not g["guide"]["draft"] for g in guides if "guide" in g))
        for guide in guides:
            record = ROOT / "reviews" / guide["slug"] / "manifest.json"
            if record.is_file() and json.loads(record.read_text(encoding="utf8")).get("legacy_blocked") and "guide" not in guide:
                self.assertTrue(guide["blocked"])
        self.assertEqual(len(guides), len({g["slug"] for g in guides}))
