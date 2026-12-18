"""Compare official playlist metadata against local sources. Never writes guides."""
import json
import subprocess
from pathlib import Path
import re

from build_site_data import metadata_from_manifest
from sources import PLAYLISTS, available, video_id

ROOT = Path(__file__).resolve().parents[1]


def fetch(url):
    proc = subprocess.run(
        ["yt-dlp", "--ignore-config", "--flat-playlist", "--dump-single-json",
         "--abort-on-error", "--socket-timeout", "20", "--retries", "2", url],
        check=True, capture_output=True, timeout=180,
    )
    info = json.loads(proc.stdout)
    rows = info["entries"]
    if not rows or (info.get("playlist_count") or 0) > len(rows):
        raise ValueError("incomplete playlist")
    return rows


def compare(local, rows):
    result = {"new": [], "unavailable": [], "renamed": [], "missing": []}
    seen = set()
    for row in rows:
        key = (row or {}).get("id")
        if key:
            seen.add(key)
        if not available(row):
            result["unavailable"].append(key)
        elif key not in local:
            result["new"].append({"id": key, "title": row["title"]})
        elif row["title"].strip() != local[key].strip():
            result["renamed"].append({"id": key, "before": local[key], "now": row["title"]})
    if None not in result["unavailable"]:
        result["missing"] = sorted(set(local) - seen)
    return result


def scan():
    results = {}
    incomplete = False
    catalog = {p: json.loads(p.read_text(encoding="utf-8-sig")) for p in (ROOT / "videos").glob("*/manifest.json")}
    for playlist in PLAYLISTS:
        family = playlist["source_family"]
        local = {}
        for path, manifest in catalog.items():
            if metadata_from_manifest(manifest)["source_family"] != family:
                continue
            text = (path.parent / manifest["tutorial_markdown"]).read_text(encoding="utf-8-sig")
            match = re.search(r"Source video: `([^`]+)`", text)
            local[video_id(manifest["video_url"])] = match[1] if match else manifest["title"]
        try:
            rows = fetch(playlist["url"])
            results[family] = {"entries": len(rows), **compare(local, rows)}
            incomplete |= None in results[family]["unavailable"]
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as error:
            results[family] = {"error": str(error)}
            incomplete = True
    print(json.dumps(results, indent=2))
    return 2 if incomplete else 0


if __name__ == "__main__":
    raise SystemExit(scan())
