"""Extract footage and a timestamp index for held videos. These are never service guides."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import cv2
from PIL import Image, ImageDraw


def source_path(record, sources):
    video = parse_qs(urlsplit(record["video_url"]).query)["v"][0]
    return sources / ((record["slug"] if record.get("source_family", "MX") == "MX" else video) + ".mp4")


def build(record, source, destination):
    if record["status"] != "blocked":
        raise ValueError("Only publication holds can be exported here")
    slug = record["slug"]
    if Path(slug).name != slug or slug in (".", ".."):
        raise ValueError("Invalid slug")
    with source.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != record["source_sha256"]:
            raise ValueError(f"Source mismatch for {slug}")
    cap = cv2.VideoCapture(str(source))
    fps, count = cap.get(cv2.CAP_PROP_FPS), int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if fps <= 0 or not count:
        raise ValueError(f"Unreadable footage for {slug}")
    folder = destination / slug
    photos = folder / "assets/screenshots"
    photos.mkdir(parents=True, exist_ok=False)
    frames = sorted(enumerate(record["frames"], 1), key=lambda pair: pair[1]["timestamp"])
    title = record.get("source_family", "MX") + "  /  " + slug.replace("-", " ").title()
    reason = record["block_reason"]
    lines = ["# Evidence only - " + title, "**Do not use for service.** " + reason, record["video_url"],
             "Source SHA-256 " + record["source_sha256"], "## Documents"]
    lines.extend(str(url) for url in record.get("references", []))
    lines.append("## Observations in video order")
    seen = {}
    sheet = Image.new("RGB", (960, 160 * ((len(frames)+3)//4)), "white")
    draw = ImageDraw.Draw(sheet)
    for j, (index, frame) in enumerate(frames):
        t = frame["timestamp"]
        position = round(t * fps)
        if not 0 <= position < count:
            raise ValueError(f"Outside video at {slug} {index} {t}")
        cap.set(cv2.CAP_PROP_POS_FRAMES, position)
        ok, image = cap.read()
        if not ok:
            raise ValueError(f"Decode failed at {slug} {index}")
        path = photos / f"observation_{index:03}.jpg"
        if image.shape[1] > 960:
            image = cv2.resize(image, (960, round(960*image.shape[0]/image.shape[1])), interpolation=cv2.INTER_AREA)
        if not cv2.imwrite(str(path), image, [cv2.IMWRITE_JPEG_QUALITY, 91]):
            raise IOError(path)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        label = f"{int(t)//60:02}:{int(t)%60:02}   /   {frame['title']}"
        if digest in seen:
            label += f" (same view as {seen[digest]})"
        seen[digest] = index
        link = record["video_url"].split("&")[0] + f"&t={int(t)}s"
        lines.extend([f"### [{label}]({link})", f"![{label}]({path.relative_to(folder).as_posix()})"])
        sx, sy = j % 4 * 240, j // 4 * 160
        with Image.open(path) as pic:
            pic.thumbnail((238, 135))
            sheet.paste(pic, (sx, sy))
        draw.text((sx+4, sy+137), f"{index:03}   {t:.2f} s", fill="black")
    cap.release()
    sheet.save(folder / "assets/contact-sheet.jpg", quality=88)
    (folder / "evidence.md").write_text("\n\n".join(lines)+"\n", encoding="utf8")
    result = dict(source=record["source_sha256"], observations=len(frames), distinct=len(seen))
    (folder/"verified.json").write_text(json.dumps(result), encoding="utf8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reviews", type=Path)
    parser.add_argument("sources", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    cv2.setNumThreads(1)
    for manifest in sorted(args.reviews.glob("*/manifest.json")):
        record = json.loads(manifest.read_text(encoding="utf8"))
        if record["status"] == "blocked":
            print(record["slug"], build(record, source_path(record, args.sources), args.destination), flush=True)
