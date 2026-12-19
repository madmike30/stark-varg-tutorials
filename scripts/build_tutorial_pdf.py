from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a PDF from a per-video tutorial markdown file.")
    parser.add_argument("video_dir", help="Path to a per-video workspace directory under videos/.")
    return parser.parse_args()


def build_styles():
    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="Body",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=15,
            spaceAfter=7,
        )
    )
    styles.add(
        ParagraphStyle(
            name="TitleCustom",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=20,
            leading=24,
            textColor=colors.HexColor("#111111"),
            spaceAfter=12,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Heading2Custom",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=19,
            textColor=colors.HexColor("#111111"),
            spaceBefore=8,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Heading3Custom",
            parent=styles["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=colors.HexColor("#222222"),
            spaceBefore=6,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SmallNote",
            parent=styles["BodyText"],
            fontName="Helvetica-Oblique",
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#444444"),
            spaceAfter=6,
        )
    )
    return styles


def md_to_para(text: str) -> str:
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`(.+?)`", r"<font name='Courier'>\1</font>", text)
    return text


def add_page_number(canvas, doc):
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawRightString(doc.pagesize[0] - 1.8 * cm, 1.2 * cm, f"Page {doc.page}")


class StepImage(Image):
    """Keep the source photo intact. PDF coordinates start at the lower left."""

    def __init__(self, path: Path, annotation: dict | None):
        super().__init__(str(path))
        self.annotation = annotation
        self.drawWidth = A4[0] - 4 * cm - 12  # Frame includes 6 pt padding on each side.
        self.drawHeight = self.drawWidth * self.imageHeight / self.imageWidth

    def draw(self):
        super().draw()
        if self.annotation is None:
            return
        x, y = self.annotation["x"], self.annotation["y"]
        label = self.annotation["label"].strip()
        canvas = self.canv
        width = canvas.stringWidth(label, "Helvetica-Bold", 11) + 18
        if not (0 <= x <= 1 and 0 <= y <= 1 and label and width <= self.drawWidth / 2 - 60):
            raise ValueError("Invalid annotation coordinates or oversized/empty label")
        direction = 1 if x < 0.5 else -1
        target = x * self.drawWidth
        level = (1 - y) * self.drawHeight
        baseline = min(self.drawHeight - 15, max(15, level))
        tip = target + direction * 7
        tail = tip + direction * 46
        left = tail if direction == 1 else tail - width
        canvas.saveState()
        canvas.setLineCap(1)
        for stroke, color in [(6, "#171512"), (3, "#ffde42")]:
            canvas.setLineWidth(stroke)
            canvas.setStrokeColor(colors.HexColor(color))
            canvas.line(tail, baseline, tip, level)
            for dy in (-6, 6):
                canvas.line(tip, level, tip + direction * 9, level + dy)
        canvas.setFillColor(colors.HexColor("#171512"))
        canvas.roundRect(left, baseline - 11, width, 22, 5, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 11)
        canvas.drawString(left + 9, baseline - 4, label)
        canvas.restoreState()


def pdf_link(url: str, label: str) -> str:
    if not url.startswith("https://"):
        raise ValueError("Expected HTTPS link")
    return f'<a href="{html.escape(url)}" color="#165787"><u>{html.escape(label)}</u></a>'


def frame_notes(frame: dict, video_url: str) -> str:
    notes = []
    source = frame.get("torque_source")
    if source:
        reference = frame.get("torque_reference", "").strip()
        if source == "manual" and not reference:
            raise ValueError("Manual torque needs a specific reference")
        description = {
            "manual": "Manual-matched",
            "video": "Video-sourced",
            "part": "Stark parts catalog",
        }[source]
        link = frame["part_url"] if source == "part" else frame.get("torque_url")
        citation = pdf_link(link, reference) if link else html.escape(reference)
        notes.append(f"<b>Torque source</b> - {description}" + (" - " + citation if citation else ""))
    if video_url:
        seconds = int(frame["timestamp"])
        if frame["timestamp"] < 0:
            raise ValueError("Negative timestamp")
        url = video_url.split("#")[0]
        separator = "&" if "?" in url else "?"
        notes.append(pdf_link(f"{url}{separator}t={seconds}s", f"Watch at {seconds // 60:02}:{seconds % 60:02}"))
    for item in frame.get("related", []):
        notes.append(pdf_link(item["url"], item["title"]))
    return "  |  ".join(notes)


def build_table(table_lines, styles):
    rows = []
    for idx, table_line in enumerate(table_lines):
        if idx == 1:
            continue
        parts = [md_to_para(cell.strip()) for cell in table_line.strip("|").split("|")]
        rows.append([Paragraph(part, styles["Body"]) for part in parts])
    table = Table(rows, colWidths=[9 * cm, 4 * cm], repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8edf3")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#111111")),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c7cfd9")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return table


def flush_kept_block(story, kept_block):
    if kept_block:
        story.append(KeepTogether(kept_block[:]))
        kept_block.clear()


def parse_markdown(markdown_path: Path, manifest: dict):
    if manifest.get("publication_blocked") or manifest.get("status") == "blocked":
        raise ValueError("Review blocked by conflicting sources")
    if manifest.get("scope_limit") and manifest.get("status") != "draft":
        raise ValueError("Limited review cannot be published")
    text = markdown_path.read_text(encoding="utf-8-sig")
    frames = {}
    for frame in manifest.get("frames", []):
        if frame.get("disputed") and manifest.get("status") != "draft":
            raise ValueError("Conflicting specification in a non-draft PDF")
        if frame.get("torque_source") == "unresolved":
            # Summary tables and original images can also expose disputed values.
            raise ValueError("Unresolved torque - resolve conflicting evidence before PDF export")
        if frame.get("reviewed") is True:
            if frame["name"] in frames:
                raise ValueError("Duplicate reviewed frame name")
            frames[frame["name"]] = frame
    lines = text.splitlines()
    story = []
    styles = build_styles()
    kept_block = []
    block_kind = None
    i = 0

    while i < len(lines):
        line = lines[i].rstrip()

        if not line:
            i += 1
            continue

        if line.startswith("# "):
            flush_kept_block(story, kept_block)
            block_kind = None
            story.append(Paragraph(md_to_para(line[2:]), styles["TitleCustom"]))
            link = manifest.get("video_url", "")
            if link:
                story.append(
                    Paragraph(
                        f"Video link: <a href=\"{html.escape(link, quote=True)}\">{html.escape(link)}</a>",
                        styles["SmallNote"],
                    )
                )
            i += 1
            continue

        if line.startswith("## "):
            if not (manifest.get("status") in ("draft", "approved") and line == "## Critical checks" and block_kind == "step"):
                flush_kept_block(story, kept_block)
            block_kind = "section"
            if story:
                story.append(Spacer(1, 0.15 * cm))
            kept_block.append(Paragraph(md_to_para(line[3:]), styles["Heading2Custom"]))
            i += 1
            continue

        if line.startswith("### "):
            if block_kind == "step":
                flush_kept_block(story, kept_block)
            kept_block.append(Paragraph(md_to_para(line[4:]), styles["Heading3Custom"]))
            block_kind = "step"
            i += 1
            continue

        if line.startswith("!["):
            match = re.search(r"\((.+?)\)", line)
            if match:
                path = markdown_path.parent / match.group(1)
                frame = frames.get(path.stem, {})
                if frame:
                    notes = frame_notes(frame, manifest.get("video_url", ""))
                    if notes:
                        kept_block.append(Paragraph(notes, styles["SmallNote"]))
                kept_block.append(StepImage(path, frame.get("annotation")))
                kept_block.append(Spacer(1, 0.25 * cm))
                if block_kind is None:
                    block_kind = "step"
            i += 1
            continue

        if line.startswith("|"):
            table_lines = []
            while i < len(lines) and lines[i].startswith("|"):
                table_lines.append(lines[i])
                i += 1
            kept_block.append(build_table(table_lines, styles))
            kept_block.append(Spacer(1, 0.25 * cm))
            if block_kind is None:
                block_kind = "section"
            continue

        if line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:].strip())
                i += 1
            for item in items:
                kept_block.append(Paragraph(md_to_para(f"- {item}"), styles["Body"]))
            kept_block.append(Spacer(1, 0.05 * cm))
            if block_kind is None:
                block_kind = "section"
            continue

        paragraph_lines = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|##|###|!\[|\||- )", lines[i]):
            paragraph_lines.append(lines[i].strip())
            i += 1

        text = " ".join(paragraph_lines)
        style = (
            styles["SmallNote"]
            if text.startswith("Source video:") or text.startswith("Applicable models:") or text.startswith("Note:")
            else styles["Body"]
        )
        kept_block.append(Paragraph(md_to_para(text), style))
        if block_kind is None:
            block_kind = "section"

    flush_kept_block(story, kept_block)
    return story


def main():
    args = parse_args()
    video_dir = Path(args.video_dir).resolve()
    manifest = json.loads((video_dir / "manifest.json").read_text(encoding="utf-8-sig"))
    markdown_path = video_dir / manifest["tutorial_markdown"]
    pdf_path = video_dir / manifest["pdf_output"]

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title=manifest["title"],
        author="OpenAI Codex",
    )
    story = parse_markdown(markdown_path, manifest)
    def footer(canvas, document):
        add_page_number(canvas, document)
        if manifest.get("status") == "draft":
            canvas.setFont("Helvetica-Bold", 9)
            canvas.drawString(2 * cm, 1.2 * cm, "DRAFT  /  REVIEW REQUIRED BEFORE SERVICE")

        elif manifest.get("status") == "approved":
            canvas.setFont("Helvetica", 8)
            canvas.drawString(2 * cm, 1.2 * cm, "Independent reference  /  Verify model and hardware against current Stark instructions")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    main()
