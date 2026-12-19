"""Create a standalone review copy from rebuilt, evidence-matched guides."""
import argparse
import base64
import json
from pathlib import Path
from build_workshop import ROOT, build


def bundle(directory, output):
    if not output.resolve().is_relative_to((ROOT / "tmp").resolve()):
        raise ValueError("Keep previews under tmp/")
    items = [i for i in json.loads(build(directory))["tutorials"] if i.get("guide", {}).get("draft")]
    if not items:
        raise ValueError("No rebuilt drafts")
    files = {}
    for item in items:
        folder = directory / item["slug"]
        for name in item["guide"]["images"]:
            photo = folder / "assets/screenshots" / name
            files["videos/" + photo.relative_to(directory).as_posix()] = base64.b64encode(photo.read_bytes()).decode()
        pdf = folder / "output/pdf" / (item["slug"] + ".pdf")
        files[item["pdf_url"]] = base64.b64encode(pdf.read_bytes()).decode()
    data = json.dumps(dict(tutorials=items, files=files), separators=(",", ":")).replace("<", "\\u003c")
    css = (ROOT / "assets/workshop.css").read_text(encoding="utf8")
    for name, mime in (("tomorrow.ttf", "font/ttf"), ("search.svg", "image/svg+xml"),
                       ("file-text.svg", "image/svg+xml"), ("menu.svg", "image/svg+xml")):
        encoded = base64.b64encode((ROOT / "assets/garage" / name).read_bytes()).decode()
        css = css.replace(f"url(garage/{name})", f"url(data:{mime};base64,{encoded})")
    js = (ROOT / "assets/workshop.js").read_text(encoding="utf8")
    html = (ROOT / "workshop.html").read_text(encoding="utf8")
    html = html.replace('<link rel="manifest" href="workshop.webmanifest">', "")
    html = html.replace('<link rel="stylesheet" href="assets/workshop.css">', f"<style>{css}</style>")
    html = html.replace('<script defer src="assets/workshop.js"></script>', "")
    with output.open("x", encoding="utf8") as file:
        file.write(html.replace("</body>", f"<script>window.preview={data};</script><script>{js}</script></body>"))
    print(len(items), "drafts,", len(files), "embedded files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    bundle(args.directory, args.output)
