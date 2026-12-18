import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class VerificationTests(unittest.TestCase):
    def test_draft_citations(self):
        catalog = json.loads((ROOT / "data/stark_documents.json").read_text(encoding="utf8"))
        sources = {url: (key, entry["models"]) for key, entry in catalog.items() for url in entry["pdfs"]}
        report = (ROOT / "DRAFT_VERIFICATION.md").read_text(encoding="utf8")
        for path in (ROOT / "reviews").glob("*/manifest.json"):
            m = json.loads(path.read_text(encoding="utf8"))
            if m["status"] != "draft":
                continue
            with self.subTest(slug=m["slug"]):
                self.assertIn(path.relative_to(ROOT).as_posix(), report)
                for step in m["frames"]:
                    if step.get("torque_source") != "manual":
                        self.assertNotIn("torque_url", step)
                        continue
                    url, page = step["torque_url"].split("#page=")
                    code, models = sources[url]
                    self.assertIn(m["source_family"], models)
                    self.assertEqual(page, re.search(r"\bp\. (\d+)", step["torque_reference"])[1])
                    if code.endswith("-manual"):
                        expected = {"MX": "mx-manual", "MX 1.2": "mx-1-2-manual", "EX": "ex-manual"}
                        self.assertEqual(code, expected[m["source_family"]])
                    else:
                        self.assertTrue(step["torque_reference"].startswith(code))
                    self.assertIn(step["torque_url"], report)

    def test_comparison_links(self):
        catalog = json.loads((ROOT / "data/stark_documents.json").read_text(encoding="utf8"))
        documents = {url for entry in catalog.values() for url in entry["pdfs"]}
        records = [json.loads(p.read_text(encoding="utf8")) for p in (ROOT / "reviews").glob("*/manifest.json")]
        videos = {r["video_url"].split("&")[0] for r in records}
        for line in (ROOT / "STARK_CONFLICTS.md").read_text(encoding="utf8").splitlines():
            if not line.startswith("| ") or line.startswith("| Item"):
                continue
            refs = re.findall(r"\((https://[^)]+)#page=\d+\)", line)
            clips = re.findall(r"\((https://[^)]+)&t=\d+s\)", line)
            self.assertTrue(refs and clips, line)
            self.assertLessEqual(set(refs), documents)
            self.assertLessEqual(set(clips), videos)
