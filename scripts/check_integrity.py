"""Read-only structural checks for the published workshop library."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re

from pypdf import PdfReader
from pypdf.errors import PdfReadError

from build_site_data import metadata_from_manifest
from sources import PLAYLISTS, video_id

ROOT = Path(__file__).resolve().parents[1]


def inspect_steps(directory, text, frames, images):
    blocks = re.split(r"(?m)^###\s+(\d+)\.", text)[1:]
    count = len(blocks) // 2
    if not count or count != len(frames):
        yield f"{count} steps vs {len(frames)} frames"
    for index, (number, body) in enumerate(zip(blocks[::2], blocks[1::2]), 1):
        if int(number) != index:
            yield f"expected step {index}, found {number}"
        links = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", body)
        if len(links) != 1:
            yield f"step {index}: expected one screenshot, got {len(links)}"
            continue
        path = directory / links[0]
        if path.parent != directory / "assets/screenshots" or not path.is_file() or not path.stat().st_size:
            yield f"step {index}: invalid screenshot {links[0]}"
            continue
        images[sha256(path.read_bytes()).hexdigest()].append(f"{directory.name}:{index}")
        if index <= len(frames):
            frame = frames[index - 1]
            if frame["name"] != path.stem:
                yield f"step {index}: frame name differs from screenshot"
            if not isinstance(frame["timestamp"], (float, int)) or not 0 <= frame["timestamp"] < float("inf"):
                yield f"step {index}: invalid timestamp"


def stale_steps(text, reader):
    def normalize(value):
        return re.sub(r"[^a-z0-9]", "", value.lower())

    content = normalize(" ".join(page.extract_text() for page in reader.pages))
    for number, heading in re.findall(r"(?m)^### (\d+)\. (.+)$", text):
        if normalize(f"{number}. {heading}") not in content:
            yield number


def audit(root):
    issues, warnings = [], []
    images = defaultdict(list)
    items = json.loads((root / "data/tutorials.json").read_text(encoding="utf-8-sig"))["tutorials"]
    catalog = {item["slug"]: item for item in items}
    if not catalog or len(items) != len(catalog):
        issues.append("empty catalog or duplicate slug")
    folders = {p.name for p in (root / "videos").iterdir() if p.is_dir() and not p.name.startswith("_")}
    for slug in sorted(folders ^ catalog.keys()):
        issues.append(f"{slug}: missing catalog entry or directory")
    for slug in sorted(folders & catalog.keys()):
        directory = root / "videos" / slug
        item = catalog[slug]
        try:
            m = json.loads((directory / "manifest.json").read_text(encoding="utf-8-sig"))
            text = (directory / "tutorial.md").read_text(encoding="utf-8-sig")
            expected = metadata_from_manifest(m)
            if "applicable_models" not in m:
                warnings.append(f"{slug}: inferred model mapping")
            if not any(all(expected[k] == p[k] for k in expected) for p in PLAYLISTS):
                issues.append(f"{slug}: inconsistent model mapping")
            if f'Applicable models: `{expected["applicability_label"]}`' not in text:
                issues.append(f"{slug}: model label differs in Markdown")
            expected.update(slug=m["slug"], video_url=m["video_url"], pdf_url=f"videos/{slug}/{m['pdf_output']}")
            for key, value in expected.items():
                if item.get(key) != value:
                    issues.append(f"{slug}: catalog mismatch for {key}")
            if not video_id(m["video_url"]):
                issues.append(f"{slug}: invalid video URL")
            issues.extend(f"{slug}: {issue}" for issue in inspect_steps(directory, text, m["frames"], images))
            with (directory / m["pdf_output"]).open("rb") as pdf:
                missing = list(stale_steps(text, PdfReader(pdf)))
                if missing:
                    issues.append(f"{slug}: missing PDF headings {missing}")
        except (OSError, KeyError, ValueError, TypeError, PdfReadError) as exc:
            issues.append(f"{slug}: {exc}")
    for locations in images.values():
        if len(locations) > 1:
            warnings.append("identical image: " + ", ".join(locations))
    return issues, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="Fail on review warnings too")
    args = parser.parse_args()
    issues, warnings = audit(ROOT)
    for issue in issues:
        print("ERROR", issue)
    for warning in warnings:
        print("REVIEW", warning)
    print(f"{len(issues)} errors, {len(warnings)} review warnings")
    return int(bool(issues or (args.strict and warnings)))


if __name__ == "__main__":
    raise SystemExit(main())
