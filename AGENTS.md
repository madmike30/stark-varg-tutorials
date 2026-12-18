# Stark Videos Workspace Guidance

## Purpose

This workspace is used to turn official Stark Future tutorial videos into technical, step-by-step documentation with screenshots and PDF exports.

## Default Deliverables

- A markdown tutorial for the target video.
- A PDF export of that tutorial.
- A screenshot set stored under `assets/screenshots/`.
- Reproducible helper scripts under `scripts/`.
- A dedicated per-video folder under `videos/<slug>/`.

## Tutorial Standard

- Organize each guide around useful workshop actions. Keep removal and installation equally clear. Do not turn every hand movement into a numbered step.
- Group equivalent fasteners sharing a location, tool, setting and phase. State how many there are. Include routine tool positioning, support, and alignment in the action they serve.
- Preserve separate steps when order matters. Examples include releasing a loaded part, temporary versus final torque, a new setting, checking alignment, and testing brakes.
- Use one concise title and a short instruction with the important details. Keep source observations and camera movements in review notes.
- Use the same action boundaries for Markdown, PDF and Workshop. Keep raw timestamps as evidence independently from displayed step counts.
- Before publishing, walk the whole procedure. Remove redundant steps and make sure the remaining sequence is complete and practical with gloves on.

## Screenshot Standard

- Every step needs a clear screenshot.
- Do not use only milestone screenshots.
- Prefer one dedicated screenshot per step, named by step number.
- Extract screenshots from timestamps that clearly show the exact fastener, part, or alignment action described in the step.
- Extract from a verified source video. Check adjacent frames and on-screen captions. A caption timestamp alone does not prove that the action is visible.
- Add a short label and an arrow when the part can be identified. Mark partial views and operations absent from the film. Never point at an inferred fastener.

## Torque Standard

- Check the current Stark technical portal, service procedure and owner manual by model, version, component, fastener and tightening phase. Record document ID, page, date or revision, and video time.
- If official sources disagree, record the exact conflict in reviews/<slug>/manifest.json, mark publication_blocked and keep the procedure out of the reader, live PDF links and torque search until resolved.
- When a torque value is found in a public Stark manual, use that value and identify it as manual-matched.
- When a value is only stated in the official video and not clearly named in the public manual, keep it but mark it as video-sourced.
- Put torque values in bold inside the relevant steps.

## Verification Standard

- Verify that every step in the tutorial has a matching screenshot reference.
- Verify that the PDF renders cleanly after rebuild.
- Prefer a rendered image contact sheet or page preview for quick visual QA.

## File Conventions

- Each video gets its own folder under `videos/<slug>/`.
- Store the tutorial markdown as `videos/<slug>/tutorial.md`.
- Store the source video under `videos/<slug>/source/`.
- Store manuals and reference documents under `videos/<slug>/references/`.
- Store step screenshots under `videos/<slug>/assets/screenshots/`.
- Store the screenshot contact sheet under `videos/<slug>/assets/contact-sheet.jpg`.
- Store final PDFs under `videos/<slug>/output/pdf/`.
- Store rendered PDF QA pages under `videos/<slug>/tmp/pdfs/`.
- Keep reusable extraction and export scripts under the repo-level `scripts/`.
- Drive shared scripts from `videos/<slug>/manifest.json` instead of hardcoded filenames.
