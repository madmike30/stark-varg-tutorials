"""Build visual evidence from a source video, without consulting legacy steps."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import cv2
import numpy as np
import pytesseract


def review(source, root):
    with source.open("rb") as stream:
        digest = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    target = root / source.stem / digest.hexdigest()[:16]
    target.mkdir(parents=True, exist_ok=True)
    report = target / "timeline.json"
    if report.exists():
        return
    cap = cv2.VideoCapture(str(source))
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or not cap.isOpened():
        raise ValueError(f"Unreadable source {source}")
    previous = None
    rows, sheet = [], []
    index = 0
    while cap.grab():
        index += 1
        if (index - 1) < round(len(rows) * fps / 2):
            continue
        ok, image = cap.retrieve()
        if not ok:
            raise ValueError(f"Decode failed at frame {index}")
        thumb = cv2.resize(image, (384, 216), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(thumb, cv2.COLOR_BGR2GRAY)
        seconds = round((index - 1) / fps, 3)
        row = dict(seconds=seconds, frame=index-1, sharpness=round(cv2.Laplacian(gray, cv2.CV_64F).var(), 1))
        # OCR is only a navigation aid. Retain the full frame for visual comparison.
        strip = image[int(image.shape[0] * .83):int(image.shape[0] * .97)]
        mask = cv2.inRange(strip, (173, 173, 173), (255, 255, 255))
        change = 1 if previous is None else cv2.absdiff(mask, previous).mean()
        if previous is None or change > 1.5 or len(rows) % 6 == 0:
            row["caption_candidate"] = pytesseract.image_to_string(255-mask, config="--psm 6").strip()
            previous = mask
        rows.append(row)
        cv2.rectangle(thumb,(0,0),(72,21),(0,0,0),-1)
        cv2.putText(thumb, f"{seconds:.1f}", (3,16), 0, .5, (0,255,255), 1, cv2.LINE_AA)
        sheet.append(thumb)
        if len(sheet) == 16:
            save_sheet(target, sheet, len(rows)-len(sheet))
            sheet = []
    expected = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    cap.release()
    if not rows or index + 1 < expected:
        raise ValueError(f"Incomplete decode {index}/{expected}")
    if sheet:
        save_sheet(target, sheet, len(rows)-len(sheet))
    report.write_text(json.dumps(dict(sha256=digest.hexdigest(), fps=fps, frames=index,
                                      samples=rows), indent=2), encoding="utf8")
    print(source.name, len(rows), "samples", flush=True)


def save_sheet(target, sheet, start):
    while len(sheet) < 16:
        sheet.append(np.zeros_like(sheet[0]))
    grid = np.vstack([np.hstack(sheet[i:i+4]) for i in range(0,16,4)])
    if not cv2.imwrite(str(target / f"sheet-{start:06}.jpg"), grid, [cv2.IMWRITE_JPEG_QUALITY, 92]):
        raise OSError(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    review(args.source, args.output)
