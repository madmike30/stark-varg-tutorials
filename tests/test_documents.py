import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import scan_documents as scan
from sources import PLAYLISTS


class Documents(unittest.TestCase):
    def test_public_coverage_includes_document_only_and_illustrated_guides(self):
        published = scan.published_video_ids()
        manifests = list((scan.ROOT / "reviews").glob("*/manifest.json"))
        expected = [scan.video_id(json.loads(p.read_text(encoding="utf-8"))["video_url"]) for p in manifests]
        self.assertCountEqual(published, expected)
        self.assertTrue({"0Ssr0jnhGEU", "wnhEzmKqg8I"} <= published)

    def test_snapshot_integrity(self):
        records = json.loads(scan.BASELINE.read_text(encoding="utf-8"))
        for row in records.values():
            for url, digest in row["pdfs"].items():
                self.assertRegex(url, r"^https://assets\.starkfuture\.com/[^?#]+$")
                self.assertRegex(digest, r"^[0-9a-f]{64}$")
        for playlist in PLAYLISTS:
            self.assertTrue(any(playlist["source_family"] in r["models"]
                                and playlist["manual_url"] in r["pdfs"] for r in records.values()))

    def test_stable_ids_and_content_changes(self):
        base = {"name": "A", "models": ["EX"], "videos": ["known", "other"]}
        old = {"a": dict(base, pdfs={"same": "before"}), "b": {}}
        new = {"a": dict(base, pdfs={"same": "after"}), "c": dict(base, pdfs={}, videos=[])}
        report = scan.compare(old, new, {"known"})
        self.assertEqual(report["added"], ["c"])
        self.assertEqual(report["removed"], ["b"])
        self.assertEqual(report["changed"], {"a": ["pdfs"]})
        self.assertEqual(report["uncatalogued_videos"][0]["video_id"], "other")

    @patch("scan_documents.urlopen")
    def test_pages_and_sanitization(self, fetch):
        def page(code):
            row = {"code": code, "name": "A", "products": [next(iter(scan.MODELS))],
                   "contents": [{"language": "en", "type": "text",
                                 "url": "https://assets.starkfuture.com/a+b.pdf?version=2"}]}
            return io.BytesIO(json.dumps({"totalPages": 2, "total": 2, "data": [row]}).encode())

        fetch.side_effect = [page("one"), page("two")]
        docs = scan.catalog()
        self.assertEqual(sorted(docs), ["one", "two"])
        self.assertEqual(docs["one"]["pdfs"], ["https://assets.starkfuture.com/a%2Bb.pdf"])
        fetch.side_effect = [page("one"), page("one")]
        with self.assertRaises(ValueError):
            scan.catalog()

    @patch("scan_documents.urlopen")
    def test_invalid_pdf_is_not_hashed(self, fetch):
        fetch.return_value = io.BytesIO(b"unexpected html")
        with self.assertRaises(ValueError):
            scan.pdf_hash("https://assets.starkfuture.com/file.pdf")
