import json
from collections import defaultdict
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_integrity import inspect_steps, stale_steps
from scan_playlists import compare
from validate_production_readiness import classify_findings, split_steps
from sources import existing_guide, video_id


class GuideIntegrity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)

    def test_video_id_with_playlist_suffix(self):
        key = "k-nXZX6ZC_s"
        self.assertEqual(video_id(f"https://www.youtube.com/watch?v={key}&list=p&index="), key)
        self.assertIsNone(video_id(f"https://example.com/watch?v={key}"))

    def test_skip_partial_and_renamed_guides(self):
        existing = self.path / "original"
        existing.mkdir()
        self.assertEqual(existing_guide(self.path, "original", "other"), "original")
        manifest = {"video_url": "https://www.youtube.com/watch?v=k-nXZX6ZC_s"}
        (existing / "manifest.json").write_text(json.dumps(manifest))
        self.assertEqual(existing_guide(self.path, "renamed", "k-nXZX6ZC_s"), "original")
        self.assertIsNone(existing_guide(self.path, "new", "different"))

    def test_unavailable_is_neither_new_nor_deleted(self):
        report = compare({"a": "old", "b": "title", "d": "gone"}, [
            {"id": "a", "title": "updated"}, {"id": "b", "title": None},
            {"id": "c", "title": "brand new"}, {"id": "e", "title": "[Private video]"},
        ])
        self.assertEqual(report["missing"], ["d"])
        self.assertEqual(report["unavailable"], ["b", "e"])
        self.assertEqual([x["id"] for x in report["new"]], ["c"])
        self.assertEqual([x["id"] for x in report["renamed"]], ["a"])
        self.assertEqual(compare({"a": "old"}, [None])["missing"], [])

    def test_frame_and_image_alignment(self):
        path = self.path / "assets/screenshots/frame.jpg"
        path.parent.mkdir(parents=True)
        text = "### 1. Start\n![Step](assets/screenshots/frame.jpg)"
        frames = [{"name": "frame", "timestamp": 0}]
        hashes = defaultdict(list)
        self.assertIn("invalid screenshot", next(inspect_steps(self.path, text, frames, hashes)))
        path.write_bytes(b"demo")
        self.assertEqual(list(inspect_steps(self.path, text, frames, hashes)), [])
        frames[0]["name"] = "wrong"
        self.assertIn("frame name", next(inspect_steps(self.path, text, frames, hashes)))
        self.assertEqual(len(next(iter(hashes.values()))), 2)
        self.assertIn("0 frames", next(inspect_steps(self.path, text, [], hashes)))

    def test_generic_procedure_checks_torque(self):
        guide = "## Procedure\n### 1. Tighten the second bolt\nSecure the second bolt."
        findings = classify_findings("fixture", guide, split_steps(guide))
        self.assertTrue(any("torque note" in f.message for f in findings))

    def test_pdf_heading_drift(self):
        page = Mock()
        page.extract_text.return_value = "1. First\nstep\n2. Previous"
        reader = Mock(pages=[page])
        self.assertEqual(list(stale_steps("### 1. First step\n### 2. Revised", reader)), ["2"])
