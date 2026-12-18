"""Generate Workshop search data. Only explicit reviewed sources can supply instructions."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
from build_site_data import build_dataset, ROOT
from sources import video_id


def category(title):
    for label, pattern in [
        ("Brakes", "brake|caliper|calliper"),
        ("Wheels & suspension", "wheel|fork|shock|swingarm|steering|tire|tyre"),
        ("Power & electronics", "charge|battery|switch|wire|phone|vcu|software|dock"),
        ("Motor & drivetrain", "motor|oil|chain|sprocket|cooling"),
        ("Body & controls", "plate|cover|seat|stand|guard|foot|handle|grip|plastic"),
    ]:
        if re.search(pattern, title, re.I):
            return label
    return "General"


def workshop(directory, manifest, draft=False):
    if manifest.get("publication_blocked") or manifest.get("status") == "blocked":
        raise ValueError("Guide blocked by conflicting sources")
    if manifest.get("scope_limit") and (not draft or manifest.get("status") != "draft"):
        raise ValueError("Limited review cannot be published")
    if not draft and manifest.get("status") != "approved":
        raise ValueError("Review approval required")
    steps = manifest["frames"]
    if not steps or not manifest.get("preparation"):
        raise ValueError("Preparation and steps are required")
    images = []
    digest = sha256(json.dumps(manifest, sort_keys=True).encode())
    for frame in steps:
        name = frame["name"]
        if not re.fullmatch(r"[\w.-]+", name) or not frame.get("title") or frame.get("reviewed") is not True:
            raise ValueError(f"Unreviewed action {name}")
        if not isinstance(frame.get("timestamp"), (int, float)) or frame["timestamp"] < 0:
            raise ValueError(f"Invalid time for {name}")
        path = directory / "assets/screenshots" / (name + ".jpg")
        digest.update(path.read_bytes())
        images.append(path.name)
        annotation = frame.get("annotation")
        if annotation and not (annotation["label"] and all(0 <= annotation[k] <= 1 for k in ("x","y"))):
            raise ValueError(f"Invalid annotation for {name}")
        if frame.get("disputed") and not draft:
            raise ValueError(f"Resolve conflicting specifications before publication for {name}")
        source = frame.get("torque_source")
        if source or frame.get("torque_nm") or re.search(r"\d\s*N\s*m\b", str(frame), re.I):
            if source not in ("manual", "video", "part") or not frame.get("torque_reference"):
                raise ValueError(f"Unresolved torque for {name}")
            if source == "part" and not frame.get("part_url", "").startswith("https://starkfuture.com/parts-and-accessories/product/"):
                raise ValueError(f"Missing Stark part link for {name}")
            if not frame.get("component") or not isinstance(frame.get("torque_nm"), (int,float)) or frame["torque_nm"] <= 0:
                raise ValueError(f"Missing fastener or value for {name}")
    return dict(steps=steps, limited=bool(manifest.get("scope_limit")), images=images, references=manifest.get("references", []), preparation=manifest["preparation"], checks=manifest.get("critical_checks", []),
                revision=digest.hexdigest()[:12], draft=draft)


def build(preview=None):
    items = build_dataset()
    add_unboxing_sources(items)
    for item in items:
        slug = item["slug"]
        folder = ROOT / "videos" / slug
        draft = preview is not None and (preview / slug / "manifest.json").is_file()
        if draft:
            folder = preview / slug
        if item.get("video_only") and not draft:
            item["blocked"] = True
            continue
        m = json.loads((folder / "manifest.json").read_text(encoding="utf-8-sig"))
        text = (folder / "tutorial.md").read_text(encoding="utf-8-sig")
        review_path = ROOT / "reviews" / slug / "manifest.json"
        if review_path.is_file():
            evidence = json.loads(review_path.read_text(encoding="utf8"))
            item["blocked"] = bool(evidence.get("publication_blocked") or evidence.get("status") == "blocked")
            if not draft and m.get("status") != "approved" and evidence.get("legacy_blocked"):
                item["blocked"] = True
            if draft:
                if m != evidence:
                    raise ValueError(f"Rebuild outdated draft {slug}")
                for key in ("applicability_label", "applicable_models", "video_url"):
                    item[key] = m[key]
                item["full_title"] = m["title"]
                if m.get("scope_limit"):
                    item["title"] = m["title"].split(" - Stark VARG")[0]
                item.pop("video_only", None)
        item["category"] = category(item["title"])
        item["keywords"] = " ".join(sorted(set(re.findall(r"[a-z]{3,}", re.sub(r"!\[.*?\]\(.*?\)", "", text).lower()))))
        if not item.get("blocked") and (draft or m.get("status") == "approved"):
            item["guide"] = workshop(folder, m, draft)
            if draft:
                item["pdf_url"] = f"videos/{slug}/{m['pdf_output']}"
    return json.dumps({"tutorials": items}, ensure_ascii=False, separators=(",", ":"))


def add_unboxing_sources(items):
    sources = json.loads((ROOT / "data/stark_documents.json").read_text(encoding="utf8"))
    known = {video_id(i["video_url"]) for i in items}
    for code, doc in sources.items():
        for video in doc["videos"]:
            if video in known or not code.endswith("-unboxing"):
                continue
            label = " / ".join(doc["models"])
            title = "Unboxing " + label
            items.append(dict(slug=code, title=title, full_title=title, category="General",
                              applicable_models=doc["models"], applicability_label=label,
                              keywords="unboxing assembly setup", video_only=True,
                              video_url="https://www.youtube.com/watch?v=" + video))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", type=Path, help="Root containing draft folders for an isolated preview site")
    parser.add_argument("--output", type=Path, default=ROOT / "data/workshop.json")
    args = parser.parse_args()
    if args.preview and not args.output.resolve().is_relative_to((ROOT / "tmp").resolve()):
        parser.error("Preview output must stay under tmp/")
    args.output.write_text(build(args.preview), encoding="utf8")
