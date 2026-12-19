"""Build only the reviewed publications for GitHub Pages. Legacy inputs stay in Git."""
from hashlib import sha256
import json
import re
from pathlib import Path

from build_workshop import ROOT, category, workshop


def catalog():
    items = []
    root = ROOT / "guides"
    reviews = ROOT / "reviews"
    for directory in sorted(root.iterdir()):
        if not directory.is_dir():
            raise ValueError(f"Unexpected file in guides: {directory}")
        slug = directory.name
        m = json.loads((reviews / slug / "manifest.json").read_text(encoding="utf8"))
        if m["slug"] != slug or m.get("legacy_blocked") or m.get("scope_limit"):
            raise ValueError(f"Not eligible for publication: {slug}")
        if m["status"] != "approved" or not m.get("editorial_review"):
            raise ValueError(f"Editorial approval required: {slug}")
        if any(f.get("torque_source") not in (None, "manual") for f in m["frames"]):
            raise ValueError(f"Manual torque sources required: {slug}")
        g = workshop(directory, m)
        pdf = directory / m["pdf_output"]
        expected = {pdf, directory / "tutorial.md"}
        expected.update(directory / "assets/screenshots" / image for image in g["images"])
        if expected != {p for p in directory.rglob("*") if p.is_file()}:
            raise ValueError(f"Missing or extra guide files: {slug}")
        digest = sha256(g["revision"].encode())
        for file in (directory / "tutorial.md", pdf):
            digest.update(file.read_bytes())
        g["revision"] = digest.hexdigest()[:16]
        title = m["title"].split(" - Stark VARG")[0].removesuffix(" - Original MX")
        words = " ".join(f["title"] + " " + f["body"] for f in g["steps"])
        items.append(dict(slug=slug, title=title, full_title=m["title"],
                          source_family=m["source_family"], applicable_models=m["applicable_models"],
                          applicability_label=m["applicability_label"], category=category(title),
                          keywords=" ".join(sorted(set(re.findall("[a-z]{3,}", words.lower())))),
                          pdf_url=pdf.relative_to(ROOT).as_posix(), video_url=m["video_url"], guide=g))
    slugs = {i["slug"] for i in items}
    for i in items:
        for step in i["guide"]["steps"]:
            for other in step.get("related", []):
                if other.get("slug") and other["slug"] not in slugs:
                    raise ValueError(f"Unpublished dependency: {other['slug']}")
    if not items:
        raise ValueError("No public guides")
    return {"tutorials": items}


if __name__ == "__main__":
    payload = catalog()
    (ROOT / "data/library.json").write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8")
    print(len(payload["tutorials"]), "public guides")
