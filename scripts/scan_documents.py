"""Audit public English Stark documents and linked videos. No PDF files are saved.

Run python scripts/scan_documents.py to compare with the checked-in snapshot.
Use --snapshot tmp/current.json to also save a candidate snapshot for review.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit
from urllib.request import urlopen

from sources import video_id

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "data/stark_documents.json"
API = "https://starkfuture.com/api/technical-documents"
MODELS = {
    "37dac47d-6cf5-4d96-9dc8-43328cc7717c": "MX",
    "13dac47d-6cf5-4d96-9dc8-43328cc77136": "MX 1.2",
    "45dac47d-6cf5-4d96-9dc8-43328cc7712a": "EX",
    "5082a739-23c7-443a-bc07-494717b218cc": "SM",
}


def catalog():
    result = {}
    page = 1
    while True:
        with urlopen(f"{API}?limit=100&page={page}", timeout=45) as response:
            data = json.load(response)
        for row in data["data"]:
            code = row["code"]
            if not code or code in result:
                raise ValueError(f"invalid or duplicate document code {code}")
            entry = {
                "name": row["name"],
                "models": sorted(MODELS[key] for key in row["products"]),
                "videos": [],
                "pdfs": [],
            }
            for item in row["contents"]:
                if item["language"] != "en":
                    continue
                url = item["url"]
                if item["type"] == "video" and video_id(url):
                    entry["videos"].append(video_id(url))
                elif item["type"] == "text" and url.startswith("https://assets.starkfuture.com/"):
                    # The asset host treats unescaped plus signs as spaces.
                    clean = urlsplit(url)._replace(query="", fragment="").geturl()
                    entry["pdfs"].append(clean.replace("+", "%2B"))
                else:
                    raise ValueError(f"unexpected source for {code}")
            if not entry["pdfs"] and not entry["videos"]:
                raise ValueError(f"no English source for {code}")
            entry["videos"].sort()
            result[code] = entry
        if page >= data["totalPages"]:
            if not result or len(result) != data["total"]:
                raise ValueError("partial document list")
            return result
        page += 1


def pdf_hash(url):
    with urlopen(url, timeout=90) as response:
        prefix = response.read(5)
        if prefix != b"%PDF-":
            raise ValueError(f"expected PDF at {url}")
        digest = hashlib.sha256(prefix)
        size = len(prefix)
        while chunk := response.read(256 * 1024):
            digest.update(chunk)
            size += len(chunk)
        if size != int(response.headers.get("Content-Length", size)):
            raise ValueError(f"incomplete PDF at {url}")
    return digest.hexdigest()


def read_hash(url):
    try:
        return pdf_hash(url)
    except (OSError, ValueError) as exc:
        print(f"Unavailable PDF {url}: {exc}", file=sys.stderr)
        return None


def snapshot():
    documents = catalog()
    urls = sorted({url for row in documents.values() for url in row["pdfs"]})
    with ThreadPoolExecutor(max_workers=3) as pool:
        hashes = dict(zip(urls, pool.map(read_hash, urls)))
    for row in documents.values():
        row["pdfs"] = {url: hashes[url] for url in sorted(row["pdfs"])}
    return documents


def compare(old, current, known):
    changes = {}
    for code in sorted(current.keys() & old.keys()):
        before, after = old[code], current[code]
        fields = [key for key in after if after[key] != before.get(key)]
        if fields:
            changes[code] = sorted(fields)
    return {
        "total": len(current),
        "unavailable": sorted(code for code, row in current.items() if None in row["pdfs"].values()),
        "added": sorted(current.keys() - old.keys()),
        "removed": sorted(old.keys() - current.keys()),
        "changed": changes,
        "uncatalogued_videos": [
            {"code": code, "models": row["models"], "video_id": key}
            for code, row in sorted(current.items()) for key in row["videos"] if key not in known
        ],
    }


def published_video_ids():
    library = json.loads((ROOT / "data/library.json").read_text(encoding="utf-8"))
    return {video_id(row["video_url"]) for group in ("tutorials", "illustrated") for row in library[group]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Save a new candidate file without overwriting")
    args = parser.parse_args()
    try:
        old = json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}
        known = published_video_ids()
        current = snapshot()
        report = compare(old, current, known)
        if args.snapshot:
            args.snapshot.parent.mkdir(parents=True, exist_ok=True)
            with args.snapshot.open("x", encoding="utf-8", newline="\n") as output:
                json.dump(current, output, indent=2, sort_keys=True)
                output.write("\n")
        print(json.dumps(report, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Document scan incomplete: {exc}", file=sys.stderr)
        return 2
    return 2 if report["unavailable"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
