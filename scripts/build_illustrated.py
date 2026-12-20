"""Build limited illustrated guides from selected, source-bound observations."""
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
WARNING = "Unverified guide. Use for visual reference only. Follow the matching Stark service or owner manual over the video."
STOP = "Stop at unresolved stages. Confirm the exact hardware and the complete procedure with current Stark documentation before work."


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf8"))


# Additional occlusions found in the selected exports, by original frame index.
# A caption crop alone is not evidence of a hidden action.
PARTIAL_VIEWS = {
    "how-to-remove-and-install-the-foot-brake-sensor-on-your-stark-varg-ex": {13},
    "how-to-remove-and-install-the-front-brake-sensor-on-your-stark-varg-ex": {8},
    "remove-and-install-handlebar-stark-varg-mx-1-2": {4},
    "remove-and-install-rear-hand-brake-stark-varg-mx-1-2": {12},
    "remove-and-install-subframe-stark-varg-mx-1-2": {18, 21, 31, 33},
    "remove-and-install-battery-stark-varg": {31, 34},
    "remove-and-install-charging-port-stark-varg": {8},
    "remove-and-install-control-switch-stark-varg": {1, 5},
    "remove-and-install-vcu-stark-varg": {14, 19},
    "remove-and-install-forks-stark-varg": {2, 3, 4},
    "remove-and-install-the-power-train-unit-stark-varg": {14, 26},
    "remove-and-installing-chain": {1},
}


def records():
    from build_films import held_films
    from build_workshop import category

    manual = load("scripts/manual_instructions.json")
    references = load("scripts/source_references.json")
    titles = held_films()
    content = load("scripts/illustrated.json")
    versions = load("scripts/fitted_versions.json")
    if set(content) != set(titles) or set(versions) != set(titles):
        raise ValueError("Illustrated guides and held procedures differ")
    for slug, stages in content.items():
        model, title, note = titles[slug]
        m = load(f"reviews/{slug}/manifest.json")
        if m["status"] not in ("draft", "blocked") or model != m["source_family"]:
            raise ValueError(slug)
        steps = []
        fit = versions[slug]
        if not fit.strip():
            raise ValueError(f"Missing fitted version at {slug}")
        for stage in stages:
            index, heading, body, uncertainty = stage[:4]
            verified = stage[4] if len(stage) == 5 else ""
            if len(stage) > 5 or (verified and not verified.strip()):
                raise ValueError((slug, index))
            if not 1 <= index <= len(m["frames"]) or not heading or not body:
                raise ValueError((slug, index))
            f = m["frames"][index-1]
            if re.search(r"\b\d+(?:\.\d+)?\s*(?:N[ .·]?m|mm|seconds?|°C)\b", " ".join((body, uncertainty, verified, fit)), re.I):
                raise ValueError(f"Unsupported setting at {slug} {index}")
            label, sep, message = uncertainty.partition(" · ")
            if uncertainty and (not sep or not message.strip() or label not in {
                "Source conflict", "Safety stop", "Missing specification", "Safety check"
            }):
                raise ValueError(f"Invalid service notice at {slug} {index}")
            if message.startswith("reference:"):
                entry = references[message.removeprefix("reference:")]
                if (label not in {"Source conflict", "Missing specification"}
                        or [slug, index] not in entry["targets"]
                        or not entry["text"].startswith("Stop before tightening")):
                    raise ValueError(f"Unsafe source comparison at {slug} {index}")
                message = entry["text"]
            safety = label == "Safety check"
            uncertainty = "" if safety else message
            catalog = ""
            matched = verified.startswith("manual:")
            if matched:
                entry = manual[verified.split(":", 1)[1]]
                if [slug, index] not in entry["targets"]:
                    raise ValueError(f"Wrong manual target at {slug} {index}")
                verified = entry["text"]
                if entry.get("source") == "catalog":
                    if not uncertainty or not body.startswith("Check fitted version · "):
                        raise ValueError(f"Catalog reference requires local checks at {slug} {index}")
                    catalog, verified = verified, ""
            # Preserve the raw dispute. Only a frame-bound manual match with a
            # local hardware check can replace its unresolved warning.
            scoped = matched and body.startswith("Check fitted version · ")
            if f.get("disputed") and not (uncertainty or scoped):
                raise ValueError(f"Missing local warning at {slug} {index}")
            steps.append(dict(timestamp=f["timestamp"], title=heading, body=body,
                              uncertainty=uncertainty, verified_instruction=verified, section="Reference",
                              reference_view=bool(f.get("reference_view") or not f.get("body")
                                                  or index in PARTIAL_VIEWS.get(slug, ()))))
            if label:
                steps[-1]["notice_label"] = label
                if safety:
                    steps[-1]["safety_check"] = message
            if catalog:
                steps[-1]["catalog_reference"] = catalog
        if not any(s["uncertainty"] or s["verified_instruction"] for s in steps):
            raise ValueError(f"Missing source notes at {slug}")
        guide = dict(draft=True, limited=True, preparation=[note, "Check fitted version · " + fit, STOP], checks=[STOP],
                     steps=steps, images=[f"step_{n+1:02}.jpg" for n in range(len(steps))])
        if model == "MX":
            guide["preparation"].append("Original MX images are cropped to exclude on-screen instructions.")
        item = dict(slug=slug, title=title, full_title=f"{model} {title}", source_family=model,
                    applicable_models=[model], applicability_label=model, category=category(title),
                    video_url=m["video_url"], pdf_url=f"illustrated/{slug}/output/pdf/{slug}.pdf",
                    keywords=" ".join(s["title"] for s in steps), guide=guide, illustrated=True)
        yield item, m["source_sha256"]


def illustrated_catalog():
    items = []
    for item, source_hash in records():
        g = item["guide"]
        folder = ROOT / "illustrated" / item["slug"]
        files = [ROOT / item["pdf_url"], folder / "tutorial.md",
                 *(folder / "assets/screenshots" / name for name in g["images"])]
        if set(files) != {p for p in folder.rglob("*") if p.is_file()}:
            raise ValueError(f"Incomplete illustrated guide {folder}")
        digest = hashlib.sha256((source_hash + json.dumps(item, sort_keys=True)).encode())
        for path in files:
            digest.update(path.read_bytes())
        g["revision"] = digest.hexdigest()[:16]
        items.append(item)
    return items


def publish(item, source_hash):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.utils import simpleSplit
    from reportlab.lib.pagesizes import A4

    g = item["guide"]
    pdf = ROOT / item["pdf_url"]
    folder = pdf.parents[2]
    images = folder / "assets/screenshots"
    images.mkdir(parents=True, exist_ok=True)
    pdf.parent.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(str(pdf), pagesize=A4, invariant=True)
    canvas.setTitle(item["full_title"] + " | Unverified visual guide")
    md = ["# " + item["full_title"], WARNING, *g["preparation"]]

    def text(y, words, size, color="#17191D", font="Helvetica", width=515):
        canvas.setFillColor(color)
        canvas.setFont(font, size)
        for line in simpleSplit(words, font, size, width):
            canvas.drawString(40, y, line)
            y -= size * 1.25
        return y

    for n, (step, name) in enumerate(zip(g["steps"], g["images"]), 1):
        source = ROOT / "tmp/verified-frames" / item["slug"] / source_hash / (str(step["timestamp"]) + ".jpg")
        shutil.copyfile(source, images / name)
        t = int(step["timestamp"])
        url = item["video_url"] + f"&t={t}s"
        stamp = f"Stark video  {t//60:02}:{t%60:02}"
        if item["source_family"] == "MX":
            stamp += "  /  Cropped frame"
        title = f"{n}. {step['title']}"
        md += ["## " + title, f"![{step['title']}](assets/screenshots/{name})", step["body"]]
        canvas.setFillColor("#14171A")
        canvas.rect(0, 787, A4[0], 55, stroke=0, fill=1)
        text(808, f"VARG   /   {item['source_family']}     •     UNVERIFIED VISUAL GUIDE", 12, "#FFDB18", "Helvetica-Bold")
        canvas.setFillColorRGB(1, 1, 1)
        canvas.drawRightString(555, 808, f"{n}  /  {len(g['steps'])}")
        y = text(755, item["title"], 17, font="Helvetica-Bold")
        if y < 703:
            raise ValueError(item["title"])
        text(697, title, 20, font="Helvetica-Bold")
        canvas.drawImage(str(images / name), 40, 378, width=515, height=290, preserveAspectRatio=True)
        y = 350
        if n == 1:
            y = text(y, g["preparation"][1], 12, "#334155", "Helvetica-Bold") - 6
        y = text(y, step["body"], 14)
        if step.get("catalog_reference"):
            reference = "Stark parts catalog only · " + step["catalog_reference"]
            md.append("**" + reference + "**")
            y = text(y-5, reference, 12, "#334155", "Helvetica-Bold")
        if step["verified_instruction"]:
            instruction = "Verified instruction · " + step["verified_instruction"]
            md.append("**" + instruction + "**")
            y = text(y-5, instruction, 12, "#164836", "Helvetica-Bold")
        if step["reference_view"]:
            md.append("Partial view. The full action is not visible.")
            y = text(y-5, md[-1], 11, "#795311", "Helvetica-Bold")
        if step.get("notice_label"):
            label = step["notice_label"]
            message = step["uncertainty"] or step["safety_check"]
            md.append(f"**{label}** — {message}")
            color = "#762B0D" if step["uncertainty"] else "#233640"
            y = text(y-10, label, 11, color, "Helvetica-Bold")
            y = text(y-4, message, 13, color)
        if y < 143:
            raise ValueError((item["slug"], n, y))
        md.append(f"[{stamp}]({url})")
        text(122, stamp, 12, "#145C88", "Helvetica-Bold")
        canvas.linkURL(url, (38, 116, 200, 139))
        text(91, WARNING, 11, font="Helvetica-Bold")
        text(53, g["preparation"][0], 10, "#474E56")
        canvas.showPage()
    canvas.save()
    (folder / "tutorial.md").write_text("\n\n".join(md + [STOP]) + "\n", encoding="utf8")


if __name__ == "__main__":
    for item, source_hash in records():
        publish(item, source_hash)
    items = illustrated_catalog()
    print(len(items), "illustrated guides", sum(len(i["guide"]["steps"]) for i in items), "pages")
