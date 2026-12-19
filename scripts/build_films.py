"""Publish source chapters separately from executable Workshop procedures."""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf8")


def chapters(record):
    # Select topic landmarks in film order. No draft actions, overlays or settings.
    topics = (
        "battery", "charger", "charging port", "switch", "connector", "harness",
        "wiring", "cable", "foam", "cover", "seat", "spoiler", "side panel",
        "number plate", "fender", "subframe", "side plate", "frame", "bracket",
        "throttle", "grip", "handlebar", "lever", "clamp", "master cylinder",
        "hose", "reservoir", "caliper", "pedal", "bleeder", "disc", "wheel",
        "axle", "fork", "bearing", "shock", "rocker", "swingarm", "chain",
        "sprocket", "shaft", "radiator", "pump", "coolant", "drain", "cap",
        "stand", "spring", "link", "sensor", "motor", "seal", "update", "display",
        "indicator", "lock", "barrel", "mount", "guard", "washer", "bolt",
    )
    seen = set()
    marks = []
    for frame in sorted(record["frames"], key=lambda f: f["timestamp"]):
        title = frame.get("title", "").lower().replace("calliper", "caliper")
        for topic in topics:
            if re.search(r"\b" + topic + r"s?\b", title):
                if topic not in seen:
                    marks.append((int(frame["timestamp"]), topic.capitalize()))
                    seen.add(topic)
                break
    if not marks:
        marks = [(int(record["frames"][0]["timestamp"]), "Source footage")]
    return marks


def held_films():
    notes = json.loads(read("scripts/film_notes.json"))
    held = {}
    for row in read("PUBLICATION_REVIEW.md").split("## Withheld tasks")[1].splitlines():
        if row.startswith("| ") and "](reviews/" in row:
            _, model, film, reason, link, _ = [s.strip() for s in row.split("|")]
            slug = link.split("reviews/")[1].split("/")[0]
            held[slug] = (model, film[1:film.index("]")], notes.get(slug, reason))
    return held


def build():
    held = held_films()
    guides = {i["slug"]: i for i in json.loads(read("data/library.json"))["tutorials"]}
    records = [json.loads(p.read_text(encoding="utf8")) for p in (ROOT / "reviews").glob("*/manifest.json")]
    if set(held) & set(guides) or set(held) | set(guides) != {m["slug"] for m in records}:
        raise ValueError("Each recording must appear exactly once")
    html = read("index.html").split("<body>")[0].replace(
        "Stark VARG Workshop | Illustrated guides", "Stark VARG | All source videos")
    html = re.sub(r"  <script .*?</script>\n", "", html)
    lines = [html, '<body><main class="wrap" id="library">',
             '<a class="brand" href="./"><b>VARG</b> <em>/</em> Workshop</a>',
             f'<h2>All {len(records)} videos</h2>',
             '<p class="note">Browse Stark footage by model. Unverified guides are for visual reference only. '
             'Sequences may be incomplete. Do not use disputed values or video chapters as service instructions.</p>',
             '<ul class="link-list">']
    models = sorted({m["source_family"] for m in records})
    for i, model in enumerate(models):
        lines.append(f'<li><a href="#model-{i}">{escape(model)}</a></li>')
    lines.append('</ul>')
    for i, model in enumerate(models):
        lines.append(f'<h2 id="model-{i}">{escape(model)}</h2>')
        group = [m for m in records if m["source_family"] == model]
        lines.append('<section class="info-grid">')
        for m in sorted(group, key=lambda r: r["slug"]):
            slug = m["slug"]
            url = escape(m["video_url"])
            guide = guides.get(slug)
            if guide:
                title = guide["title"]
                note = "Workshop covers only the named task. Check preparation and exclusions before starting."
                if m.get("excluded_procedure"):
                    note = {
                        "remove-and-install-control-switch-stark-varg-mx-1-2": "Switch only. Number plate access remains unverified because fixing specifications conflict.",
                        "remove-and-install-footbrake-stark-varg-mx-1-2": "Connected cylinder only. The full conversion, bracket and pedal stop settings are unverified.",
                        "remove-and-install-rear-fender-stark-varg-mx-1-2": "Assembled lower fender only. Seat and spoiler access remain unverified.",
                    }.get(slug, "Limited task only. The full film procedure remains unverified. Check the guide exclusions.")
                status = "Workshop guide"
            else:
                family, title, note = held[slug]
                if family != model:
                    raise ValueError(slug)
                status = "Unverified guide"
            lines.extend([f'<article class="info-block" id="{escape(slug)}">',
                          f'<small>{escape(model)} · {status}</small>',
                          f'<h2>{escape(title)}</h2>', f'<p class="note">{escape(note)}</p>',
                          '<ul class="link-list">', f'<li><a href="{url}">Watch full video</a></li>'])
            if guide:
                lines.append(f'<li><a href="workshop.html?guide={slug}&amp;step=0">Open guide</a></li>')
            else:
                lines.append(f'<li><a href="workshop.html?guide={slug}&amp;step=0">Open unverified guide</a></li>')
            for seconds, topic in chapters(m):
                lines.append(f'<li><a href="{url}&amp;t={seconds}s">{seconds//60:02}:{seconds%60:02} · {topic}</a></li>')
            lines.append('</ul></article>')
        lines.append('</section>')
    lines.append('<ul class="link-list"><li><a href="#library">Back to models</a></li></ul></main></body></html>')
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    (ROOT / "films.html").write_text(build(), encoding="utf8")
