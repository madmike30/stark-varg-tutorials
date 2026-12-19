"""Extract review images only from matching original recordings."""
import hashlib
import json
from pathlib import Path
import sys

import cv2
from build_evidence import source_path

cv2.setNumThreads(1)
selection = json.loads(Path("scripts/illustrated.json").read_text(encoding="utf8"))
for p in sorted(Path("reviews").glob("*/manifest.json")):
    m = json.loads(p.read_text(encoding="utf8"))
    if m["status"] == "approved":
        continue
    if len(sys.argv) > 2 and sys.argv[2] not in (m["source_family"], m["slug"]):
        continue
    source = source_path(m, Path(sys.argv[1]))
    with source.open("rb") as fp:
        if hashlib.file_digest(fp, "sha256").hexdigest() != m["source_sha256"]:
            raise ValueError(f"Source mismatch for {p}")
    out = Path("tmp/verified-frames") / m["slug"] / m["source_sha256"]
    out.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(source))
    fps = cap.get(cv2.CAP_PROP_FPS)
    selected = [m["frames"][row[0]-1] for row in selection[m["slug"]]]
    for f in sorted(selected, key=lambda f: f["timestamp"]):
        path = out / (str(f["timestamp"]) + ".jpg")
        cap.set(cv2.CAP_PROP_POS_FRAMES, round(f["timestamp"] * fps))
        ok, img = cap.read()
        if not ok:
            raise ValueError(path)
        # The original MX films include service captions in the video raster.
        # Extract the action area only. The update film uses upper captions.
        if m["source_family"] == "MX":
            h = img.shape[0]
            if m["slug"] == "how-to-update-the-stark-varg-software":
                img = img[round(h * .30):round(h * .80)]
            else:
                img = img[:round(h * .76)]
                if m["slug"] == "bleeding-the-cooling-system-stark-varg":
                    if f["timestamp"] == 40:
                        img = img[:, round(img.shape[1]*.39):]
                    elif f["timestamp"] == 50:
                        img = img[:round(h*.68)]
                    elif f["timestamp"] == 75:
                        img = img[:, :round(img.shape[1]*.54)]
        if img.shape[1] > 1080:
            img = cv2.resize(img, (1080, round(img.shape[0]*1080/img.shape[1])), interpolation=cv2.INTER_AREA)
        if not cv2.imwrite(str(path), img, [cv2.IMWRITE_JPEG_QUALITY, 89]):
            raise OSError(path)
    cap.release()
    print(m["slug"], len(selected), flush=True)
