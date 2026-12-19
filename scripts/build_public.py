"""Build only the reviewed publications for GitHub Pages. Legacy inputs stay in Git."""
from hashlib import sha256
import json
import re
from pathlib import Path

from build_workshop import ROOT, category, workshop


# Catalog-only exceptions require an individually reviewed joint, not just a shared SKU.
PART_JOINTS = {
    ("SEX1-HM-HR-80", "Horn to bracket using original panel bolt"): None,
    ("SEX1-HM-HR-80", "Kit bolt through panel and horn bracket"): None,
    ("STD-SC-0041", "Headlight module bolts"): None,
    ("STD-SC-0041", "Rear lamp bolts"): None,
    ("STD-SC-0038", "Upper guard pivot"): None,
    ("STD-SC-0003", "Lower guard screw on master cylinder"):
        "Handguard bottom mounting bolt on master cylinder",
}


def verify_setting(frame, models, documents, parts):
    source = frame.get("torque_source")
    if source is None:
        return  # workshop() separately rejects any unlabelled value.
    if source == "manual":
        url, _, page = frame["torque_url"].partition("#page=")
        if page.isdigit() and int(page) > 0 and any(
            row["pdfs"].get(url) and models.issubset(row["models"])
            for row in documents.values()
        ):
            return
    if source == "part" and models == {"EX"}:
        part = parts.get(frame.get("part_url"))
        key = (frame.get("torque_reference"), frame.get("component"))
        if (part and key in PART_JOINTS and key[0] == part["sku"]
                and models.issubset(part["models"]) and frame.get("mount") == PART_JOINTS[key]):
            setting = (part.get("mounts", {}).get(frame["mount"])
                       if frame.get("mount") else part.get("torque_nm"))
            if setting and setting == frame.get("torque_nm"):
                return
    raise ValueError(f"Unverified public setting: {frame.get('component')}")


def catalog():
    documents = json.loads((ROOT / "data/stark_documents.json").read_text(encoding="utf8"))
    parts = {row["url"]: row for row in json.loads(
        (ROOT / "data/stark_parts.json").read_text(encoding="utf8")).values()}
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
        models = set(m["applicable_models"])
        if m["source_family"] not in models:
            raise ValueError(f"Missing source model: {slug}")
        for frame in m["frames"]:
            verify_setting(frame, models, documents, parts)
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
    from build_illustrated import illustrated_catalog
    return {"tutorials": items, "illustrated": illustrated_catalog()}


if __name__ == "__main__":
    payload = catalog()
    (ROOT / "data/library.json").write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf8")
    print(len(payload["tutorials"]), "reviewed guides,", len(payload["illustrated"]), "unverified visual guides")
