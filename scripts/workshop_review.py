"""Create a source and fastener audit for the editor, not a service manual."""
import json
from pathlib import Path
import re
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


def clean(value):
    return " ".join(str(value).replace("|", "/").split())


def report():
    docs = json.loads((ROOT / "data/stark_documents.json").read_text(encoding="utf8"))
    catalog = json.loads((ROOT / "data/workshop.json").read_text(encoding="utf8"))["tutorials"]
    tally = Counter()
    table, fasteners, holds = [], [], []
    for item in catalog:
        slug = item["slug"]
        path = ROOT / "reviews" / slug / "manifest.json"
        review = json.loads(path.read_text(encoding="utf8")) if path.is_file() else {}
        status = review.get("status", "pending")
        if review.get("publication_blocked"):
            status = "blocked"
        tally[status] += 1
        model = " / ".join(review.get("applicable_models") or [item["source_family"] if "source_family" in item else item["applicability_label"]])
        title = f'[{clean(item["title"])}]({item["video_url"]})'
        if status == "approved":
            title = f'[{clean(review["title"])}]({item["video_url"]})'
        frames = review.get("frames", [])
        evidence = f"[{status}](reviews/{slug}/manifest.json)" if review else status
        if review.get("scope_limit"):
            tally["limited"] += 1
            evidence += " (limited)"
            holds.append(f'| {model} | {title} | {clean(review["remaining_hold"])} | {evidence} |')
        count = len(frames) if status in {"draft", "approved"} else "—"
        table.append(f"| {model} | {title} | {evidence} | {count} |")
        if status == "blocked":
            reason = review.get("block_reason") or review.get("review_blockers") or review.get("preparation", ["Unresolved source discrepancy"])[0]
            refs = [f"[{i}]({url})" for i, url in enumerate(review.get("references", []),1) if isinstance(url,str) and url.startswith("https://")]
            holds.append(f'| {model} | {title} | {clean(reason)} | {" ".join(refs)} |')
            continue
        if not review:
            continue
        tally["steps"] += len(frames)
        for i, f in enumerate(frames,1):
            tally["annotations"] += int(bool(f.get("annotation")))
            tally["reference"] += int(bool(f.get("reference_view")))
            if "torque_nm" not in f:
                continue
            ref = f["torque_reference"]
            match = re.search(r"\d\d\.\d{3}\.\d\d", ref)
            key = match[0] if match else {"MX":"mx-manual","MX 1.2":"mx-1-2-manual","EX":"ex-manual"}.get(model)
            time = int(f["timestamp"])
            url = item["video_url"].split("&")[0] + f"&t={time}s"
            if f["torque_source"] == "part":
                ref = f'[Stark {clean(ref)}]({f["part_url"]})'
                tally["part"] += 1
            elif f["torque_source"] == "video":
                ref = "Video only. Confirm with Stark"
                tally["video"] += 1
            else:
                tally["manual"] += 1
                doc = docs.get(key, {})
                page = re.search(r"\bp\.\s*(\d+)",ref)
                pdf = next(iter(doc.get("pdfs", {})), "")
                if pdf:
                    ref = f"[{clean(ref)}]({pdf}" + (f"#page={page[1]}" if page else "") + ")"
            if f.get("disputed"):
                ref += " (conflicting sources, excluded from lookup)"
            fasteners.append(f'| {model} | {clean(review["title"] if status == "approved" else item["title"])} | [{i}]({url}) | {clean(f["component"])} | {f["torque_nm"]} | {ref} |')
    lines = [
        "# Workshop editorial audit", "",
        "Review evidence only. Do not use these tables as service instructions. Blocked entries have no approved procedure. Sampled observations in a blocked timeline are not a complete list of actions.", "",
        f'{len(table)} videos. {tally["draft"]} drafts, {tally["blocked"]} blocked, {tally["pending"]} pending, {tally["approved"]} approved.', "",
        f'{tally["steps"]} draft and approved steps, {tally["annotations"]} annotations and {tally["reference"]} partial or reference views. Torque entries by source include {tally["manual"]} manual references, {tally["part"]} parts catalog references and {tally["video"]} video-only references.', "",
        "The [source snapshot](data/stark_documents.json) records the manufacturer portal model tags and PDF hashes. Cross-model applicability requires separate evidence. Earlier readiness reports describe the legacy library only.", "",
        "See [all publication decisions](PUBLICATION_REVIEW.md), the [conflict comparison](STARK_CONFLICTS.md) and [draft verification](DRAFT_VERIFICATION.md) for model-specific findings.", "",
        f'{tally["limited"]} of the drafts are limited reviews. Their remaining holds are included below. All limited reviews are excluded from torque search.', "",
        "## Holds and limited reviews", "", "| Model | Video | Reason for review | References |", "|---|---|---|---|", *holds, "",
        "## Reviewed fasteners", "", "Values below include unpublished records. Verify the exact fastener, stage and model. A temporary setting must never be used as the final setting.", "",
        "| Model | Procedure | Step and video | Fastener | Nm | Evidence |", "|---|---|---:|---|---:|---|", *fasteners, "",
        "## All videos", "", "| Model | Source | Review | Steps |", "|---|---|---|---:|", *table, "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    content = report()
    (ROOT/"WORKSHOP_REVIEW.md").write_text(content,encoding="utf8")
    print("\n".join(content.splitlines()[4:7]))
