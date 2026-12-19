import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_films import build


class FilmDirectoryTests(unittest.TestCase):
    def test_directory_matches_sources(self):
        html = build()
        self.assertEqual(html, (ROOT / "films.html").read_text(encoding="utf8"))
        public = json.loads((ROOT / "data/library.json").read_text(encoding="utf8"))
        slugs = {item["slug"] for item in public["tutorials"]}
        files = list((ROOT / "reviews").glob("*/manifest.json"))
        self.assertIn(f"Browse all {len(files)} videos", (ROOT / "index.html").read_text(encoding="utf8"))
        self.assertEqual(html.count("Watch full video"), len(files))
        for path in files:
            m = json.loads(path.read_text(encoding="utf8"))
            slug = m["slug"]
            self.assertEqual(html.count(f'id="{slug}"'), 1)
            article = html.split(f'id="{slug}"')[1].split("</article>")[0]
            self.assertIn(m["video_url"], article)
            self.assertNotIn(".pdf", article)
            self.assertNotRegex(article.split('<p class="note">')[1].split('</p>')[0], r"\d|\bNm\b")
            self.assertIn("&amp;t=", article)
            if slug in slugs:
                self.assertIn("workshop.html?guide=" + slug, article)
            else:
                self.assertIn("Unverified guide", article)
                self.assertIn("workshop.html?guide=" + slug, article)
