import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class VerificationTests(unittest.TestCase):
    def test_draft_citations(self):
        catalog = json.loads((ROOT / "data/stark_documents.json").read_text(encoding="utf8"))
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
                    # Multiple portal entries can point to the same file. Check the
                    # cited document and its model before resolving the download URL.
                    reference = step["torque_reference"]
                    if reference.startswith("EX owner manual"):
                        code = "ex-manual"
                    elif reference.startswith("MX"):
                        code = "mx-1-2-manual" if reference.startswith("MX 1.2") else "mx-manual"
                    else:
                        code = reference.split()[0]
                        self.assertEqual(url.rsplit("/", 1)[1], code + "_EN.pdf")
                    self.assertIn(url, catalog[code]["pdfs"])
                    self.assertIn(m["source_family"], catalog[code]["models"])
                    self.assertEqual(page, re.search(r"\bp\. (\d+)", reference)[1])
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
