import json
import re
from urllib.parse import parse_qs, urlsplit

PLAYLISTS = [
    {
        "url": "https://www.youtube.com/playlist?list=PLkap5aPwLLRBoeCpkpNh-ayt6BO0oiq2y",
        "label": "mx-original",
        "title": "Stark VARG MX Tutorials",
        "manual_name": "Stark-VARG-MX-Tutorials-And-Technical",
        "manual_url": "https://starkfuture.com/en-IL/tutorials-and-technical",
        "source_family": "MX",
        "applicability_label": "MX",
        "applicable_models": ["MX"],
    },
    {
        "url": "https://www.youtube.com/playlist?list=PLkap5aPwLLRBqClumfq428p7DvfueeWdW",
        "label": "mx-1-2-shared",
        "title": "Stark VARG MX 1.2 / EX Shared Tutorials",
        "manual_name": "Stark-VARG-MX-1.2-Owners-Manual-ENG-2025-07.pdf",
        "manual_url": "https://assets.starkfuture.com/technical-documents/Stark-VARG-MX-1.2-Owners-Manual-ENG-2025-07.pdf",
        "source_family": "MX 1.2",
        "applicability_label": "MX 1.2 / EX",
        "applicable_models": ["MX 1.2", "EX"],
    },
    {
        "url": "https://www.youtube.com/playlist?list=PLkap5aPwLLRCEirHu95EHvDsCDujl3ia_",
        "label": "ex",
        "title": "Stark VARG EX Tutorials",
        "manual_name": "Stark-VARG-EX-Owners-Manual-ENG-2025-02.pdf",
        "manual_url": "https://assets.starkfuture.com/technical-documents/Stark%2BVARG%2BEX%2BOwners%2BManual%2BENG%2B2025-02.pdf",
        "source_family": "EX",
        "applicability_label": "EX",
        "applicable_models": ["EX"],
    },
]


def video_id(url):
    parsed = urlsplit(url)
    if parsed.hostname in {"www.youtube.com", "youtube.com", "m.youtube.com"} and parsed.path == "/watch":
        key = parse_qs(parsed.query).get("v", [""])[0]
    elif parsed.hostname == "youtu.be":
        key = parsed.path.lstrip("/")
    else:
        return None
    return key if re.fullmatch(r"[a-zA-Z0-9_-]{11}", key) else None


def available(entry):
    return bool(entry and entry.get("id") and entry.get("title")
                and entry["title"].lower() not in {"[private video]", "[deleted video]"}
                and entry.get("availability") in (None, "public", "unlisted"))


def existing_guide(videos, slug, key):
    if (videos / slug).exists():
        return slug
    for path in videos.glob("*/manifest.json"):
        manifest = json.loads(path.read_text(encoding="utf-8-sig"))
        if video_id(manifest["video_url"]) == key:
            return path.parent.name
    return None
