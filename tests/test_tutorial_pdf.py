from io import BytesIO
from pathlib import Path
import unittest
from unittest.mock import patch

from pypdf import PdfReader
from reportlab.platypus import SimpleDocTemplate

from scripts.build_tutorial_pdf import frame_notes, parse_markdown


class PdfReviewTest(unittest.TestCase):
    def setUp(self):
        image = next((Path(__file__).resolve().parents[1] / "videos").glob("*/assets/screenshots/*.jpg"))
        self.guide = image.parent / "test-guide.md"
        self.markdown = f"### 1. Example\n![Step 1]({image.name})"
        self.frame = dict(name=image.stem,
                          timestamp=95.6, reviewed=True, torque_source="video",
                          annotation={"x": 0.49, "y": 0.52, "label": "Test"},
                          related=[{"url": "https://example.org/guide", "title": "A & B"}])
        self.manifest = dict(video_url="https://www.youtube.com/watch?v=example", frames=[self.frame])

    def render(self):
        stream = BytesIO()
        with patch.object(Path, "read_text", return_value=self.markdown):
            story = parse_markdown(self.guide, self.manifest)
        SimpleDocTemplate(stream).build(story)
        return PdfReader(stream)

    def test_reviewed_frame(self):
        doc = self.render()
        page, = [p for p in doc.pages if "Video-sourced" in p.extract_text()]
        self.assertIn("Test", page.extract_text())
        links = [a.get_object()["/A"]["/URI"] for a in page["/Annots"]]
        self.assertIn("https://www.youtube.com/watch?v=example&t=95s", links)
        self.assertIn("https://example.org/guide", links)

    def test_unreviewed_frame(self):
        self.frame["reviewed"] = False
        self.assertFalse(any("Watch at" in p.extract_text() for p in self.render().pages))

    def test_missing_manual_source(self):
        with self.assertRaisesRegex(ValueError, "reference"):
            frame_notes({"torque_source": "manual"}, "")

    def test_conflict(self):
        self.frame["torque_source"] = "unresolved"
        with self.assertRaisesRegex(ValueError, "Unresolved torque"):
            self.render()

    def test_invalid_marker(self):
        self.frame["annotation"]["y"] = -0.1
        with self.assertRaisesRegex(ValueError, "coordinates"):
            self.render()
