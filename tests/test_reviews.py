import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from sources import video_id
from workshop_review import report


class ReviewTests(unittest.TestCase):
    def test_evidence_inventory(self):
        catalog = json.loads((ROOT/"data/workshop.json").read_text(encoding="utf8"))["tutorials"]
        sources = {item["slug"]: item for item in catalog}
        for path in sorted((ROOT/"reviews").glob("*/manifest.json")):
            m = json.loads(path.read_text(encoding="utf8"))
            slug = path.parent.name
            with self.subTest(guide=slug):
                self.assertEqual(m["slug"], slug)
                self.assertRegex(m["source_sha256"], "^[0-9a-f]{64}$")
                self.assertEqual(video_id(m["video_url"]), video_id(sources[slug]["video_url"]))
                if m["status"] == "blocked":
                    self.assertTrue(m["publication_blocked"])
                    self.assertTrue(m["block_reason"])
                    self.assertNotIn("guide", sources[slug])
                    continue
                self.assertIn(m["status"], ["approved", "draft"])
                self.assertTrue(m["preparation"])
                self.assertTrue(m["critical_checks"])
                self.assertTrue(m["frames"])
                self.assertEqual(len({f["timestamp"] for f in m["frames"]}),len(m["frames"]))
                for i,f in enumerate(m["frames"],1):
                    self.assertTrue(f["name"].startswith(f"step_{i:02}_"))
                    self.assertIs(f["reviewed"],True)
                    self.assertTrue(f["title"] and f["body"])
                    self.assertGreaterEqual(f["timestamp"],0)
                    if f.get("torque_nm") or re.search(r"\d\s*N\s*m\b",str(f),re.I):
                        self.assertIn(f["torque_source"], ["manual","video","part"])
                        self.assertTrue(f["torque_reference"] and f["component"])
                        self.assertIn(f"**{f['torque_nm']} Nm**",f["body"])
                    if "annotation" in f:
                        a = f["annotation"]
                        self.assertTrue(a["label"] and all(0 <= a[k] <= 1 for k in ["x","y"]))

    def test_parts_and_exceptions(self):
        parts = json.loads((ROOT/"data/stark_parts.json").read_text(encoding="utf8"))
        by_url = {part["url"]: part for part in parts.values()}
        for path in (ROOT/"reviews").glob("*/manifest.json"):
            m = json.loads(path.read_text(encoding="utf8"))
            for f in m["frames"]:
                if f.get("torque_source") == "part":
                    part = by_url[f["part_url"]]
                    self.assertIn(m["source_family"], part["models"])
                    setting = part["mounts"][f["mount"]] if "mount" in f else part["torque_nm"]
                    self.assertEqual(setting, f["torque_nm"])
                    self.assertIn(part["sku"], f["torque_reference"])
                if f.get("disputed"):
                    self.assertIn("conflict", f["body"].lower())
                    self.assertTrue(any("#page=" in r["url"] or r["url"] in by_url for r in f["related"]))

    def test_limited_review_boundaries(self):
        index = json.loads((ROOT/"data/workshop.json").read_text(encoding="utf8"))
        by_slug = {item["slug"]: item for item in index["tutorials"]}
        report = (ROOT/"RECHECK_43.md").read_text(encoding="utf8")
        for path in (ROOT/"reviews").glob("*/manifest.json"):
            m = json.loads(path.read_text(encoding="utf8"))
            if not m.get("scope_limit"):
                continue
            with self.subTest(slug=m["slug"]):
                self.assertTrue(m["remaining_hold"])
                self.assertEqual(m["status"], "draft")
                self.assertIn(m["scope_limit"], m["preparation"][0])
                self.assertIn(path.relative_to(ROOT).as_posix(), report)
                self.assertTrue(by_slug[m["slug"]]["blocked"])
                self.assertNotIn("guide", by_slug[m["slug"]])

    def test_review_report_is_current(self):
        self.assertEqual(report(), (ROOT/"WORKSHOP_REVIEW.md").read_text(encoding="utf8"))
