"""Build an isolated guide from independently authored, source-bound actions."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import cv2
from pypdf import PdfReader

from build_workshop import ROOT, workshop
from extract_frames import build_contact_sheet


def write_tutorial(out, m):
    lines = ["# " + m["title"], "Source video: " + m["video_url"],
             "Applicable models: " + m["applicability_label"], "## Preparation",
             "\n".join("- " + text for text in m["preparation"])]
    section = None
    for n, frame in enumerate(m["frames"], 1):
        if frame.get("section", "Procedure") != section:
            section = frame.get("section", "Procedure")
            lines.append("## " + section)
        lines.extend([f"### {n}. {frame['title']}", frame["body"]])
        if frame.get("reference_view"):
            lines.append("Note: Reference view. The footage does not show this action in full.")
        lines.append(f"![Step {n}](assets/screenshots/{frame['name']}.jpg)")
    lines.extend(["## Critical checks", "\n".join("- " + text for text in m["critical_checks"])])
    (out / "tutorial.md").write_text("\n\n".join(lines) + "\n", encoding="utf8")


def build(manifest_path, source, destination):
    m = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    if m["status"] not in ("draft", "approved") or m["slug"] != manifest_path.parent.name:
        raise ValueError("Expected a reviewed manifest named for this guide")
    with source.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != m["source_sha256"]:
            raise ValueError("Different video revision. Review the timeline again.")
    out = (destination / m["slug"]).resolve()
    if not out.is_relative_to((ROOT / "tmp").resolve()):
        raise ValueError("Review output must remain in tmp/")
    if m["pdf_output"] != f"output/pdf/{m['slug']}.pdf" or m["tutorial_markdown"] != "tutorial.md":
        raise ValueError("Unexpected artifact path")
    images = out / "assets/screenshots"
    images.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(manifest_path, out / "manifest.json")
    cap = cv2.VideoCapture(str(source))
    fps = cap.get(cv2.CAP_PROP_FPS)
    photos, hashes = [], set()
    for n, frame in enumerate(m["frames"], 1):
        name = frame["name"]
        if Path(name).name != name or not name.startswith(f"step_{n:02}_"):
            raise ValueError(f"Unexpected step name {name}")
        cap.set(cv2.CAP_PROP_POS_FRAMES, round(frame["timestamp"] * fps))
        ok, image = cap.read()
        path = images / (name + ".jpg")
        if not ok or not cv2.imwrite(str(path), image, [cv2.IMWRITE_JPEG_QUALITY, 95]):
            raise ValueError(f"Frame extraction failed at step {n}")
        digest = hashlib.sha256(path.read_bytes()).digest()
        if digest in hashes:
            raise ValueError(f"Identical frame at step {n}. Check the footage.")
        hashes.add(digest)
        photos.append(path)
    cap.release()
    write_tutorial(out, m)
    build_contact_sheet(photos, out / "assets/contact-sheet.jpg")
    workshop(out, m, draft=m["status"] == "draft")
    subprocess.run([sys.executable, str(ROOT / "scripts/build_tutorial_pdf.py"), str(out)], check=True)
    pdf = PdfReader(out / m["pdf_output"])
    count = sum(len(page.images) for page in pdf.pages)
    if count != len(photos):
        raise ValueError("PDF image count mismatch")
    print(m["slug"], count, "photos", len(pdf.pages), "pages")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("video", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    build(args.manifest, args.video, args.destination)
