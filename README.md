# Stark Varg Tutorials

Live website: https://madmike30.github.io/stark-varg-tutorials/

Use only the [reviewed library](https://madmike30.github.io/stark-varg-tutorials/) and its matching PDFs. Independent editorial references, without physical testing or manufacturer endorsement. Files under videos/ and older offline bundles are superseded research material and may contain incorrect settings. Discard prior downloads, especially both Workshop-76b and Workshop-21b, and download current copies from the site.

Garage-friendly Stark VARG service tutorials converted from the official Stark Future video playlists into step-by-step markdown guides and printable PDFs.

## Source Material

These tutorials are derived from videos published on Stark Future's official YouTube playlists.

- Original MX playlist: https://www.youtube.com/playlist?list=PLkap5aPwLLRBoeCpkpNh-ayt6BO0oiq2y
- MX 1.2 playlist: https://www.youtube.com/playlist?list=PLkap5aPwLLRBqClumfq428p7DvfueeWdW
- EX playlist: https://www.youtube.com/playlist?list=PLkap5aPwLLRCEirHu95EHvDsCDujl3ia_

## Copyright and Attribution

Stark VARG, Stark Future, the official manuals, and the original video content remain the property of their respective owners.

This repository does not claim ownership of Stark's source material. It only organizes publicly available official video guidance into a more workshop-friendly reference format and links back to official sources where possible.

## Why This Library Exists

Watching a video while working on the bike is awkward when your hands are dirty, the bike is on a stand, and the step you need is buried in a long clip. This library turns each official video into a workshop document that is easier to use next to the bike.

Each tutorial is built to be practical in the garage:

- Group identical fasteners while preserving changes in torque, order, alignment and safety.
- A clear screenshot for every step so the visual reference stays close to the instruction.
- Removal and installation broken apart so reassembly is easier to follow.
- Torque values called out in the relevant steps when they are available.
- A PDF version for phone, tablet, laptop, or printed bench use.

## Disclaimer

This repository is an unofficial convenience conversion of Stark Future's original video content into written guides and PDFs. It is provided for general guidance only.

By using this repository, you accept full responsibility for any maintenance, inspection, assembly, torque verification, riding, damage, injury, or loss connected to its use. Always refer to official Stark documentation and use your own judgment before working on the bike. No warranty or liability is assumed for accuracy, completeness, interpretation, or results.

## Workshop review

[Publication decisions for the 82 previously withheld recordings](PUBLICATION_REVIEW.md) identify the exact task boundaries and outstanding blockers. The public library has 98 illustrated guides. The 38 reviewed references have distinct scopes. The remaining 60 are unverified visual guides with local uncertainty notes, not service specifications. Four cover inventory only. Three cover work on detached assemblies. These do not establish assembly, road readiness or safe vehicle access. Previously downloaded legacy bundles remain superseded.

Only manufacturer manual settings with an applicable model tag are eligible for Torque Finder. The four EX tasks with catalog-only settings must match the reviewed joint, OEM listing, SKU, model and value in the publication check. They show the source directly on the relevant step and are excluded from Torque Finder. Public assets live under guides/. Standalone previews under tmp/ are for editorial use only.

[Editorial status and evidence](WORKSHOP_REVIEW.md) covers the public library and additional manufacturer videos. The earlier readiness reports describe the legacy exports. Structural validation cannot establish the correct torque or model.

### Recommended languages

Use Python for footage review, source comparison, extraction and PDF export. Use static HTML, JavaScript and CSS for the phone reader. Keep action metadata in JSON and generate Markdown and PDF from the same reviewed sequence. The static reader works with GitHub Pages.

### Review and export

1. Run `python scripts/scan_playlists.py` and `python scripts/scan_documents.py`. The latter compares English document hashes and embedded video IDs against `data/stark_documents.json`. The scheduled source comparison saves reports. It never publishes content.
2. Keep the original video outside Git. Run `python scripts/review_video.py SOURCE.mp4 EVIDENCE_DIR` for a timestamped contact sheet and caption candidates. This is visual evidence, never an automatic procedure. Check timed subtitles separately where available. Confirm the exact action and compare adjacent frames.
3. Record the source hash, model, preparation, distinct workshop steps and checks in `reviews/SLUG/manifest.json`. Use `draft` for an editorial export. A blocked record is an evidence index and may cover only a sample. Resolve conflicting instructions before changing its status. Add arrow coordinates only after verifying the target on the uncropped frame.
4. Run `python scripts/build_draft.py reviews/SLUG/manifest.json SOURCE.mp4 tmp/review-run`. Choose a fresh directory per revision. Source mismatches stop the export. Run `python scripts/render_pdf_pages.py tmp/review-run/SLUG` and inspect every page, screenshot and label. Do not replace a published guide with a candidate.
5. Use `python scripts/build_workshop.py` and `python scripts/workshop_review.py` for the editorial inventory and audit. Run `python scripts/capture_illustrated.py SOURCE_DIRECTORY` against the verified videos, then `python scripts/build_illustrated.py` to rebuild the visual reference PDFs, Markdown and frame sets. Each row in `scripts/illustrated.json` uses the original one-based manifest frame number, heading, observation and uncertainty. Check the selected image after any timeline change. Original MX exports use the action area to exclude disputed captions. Run `python scripts/build_public.py` followed by `python scripts/build_films.py` to regenerate both catalogs. Only reviewed procedures may contribute to Torque Finder. GitHub Pages excludes the legacy and review trees using _config.yml. Preview a separate export with `python scripts/build_workshop.py --preview tmp/review-run --output tmp/preview/data/workshop.json` for editorial inspection only. Use `python scripts/bundle_workshop.py tmp/review-run tmp/private.html` for visual review. Only approved guides belong in the public reader. Drafts must never enter the published data.
6. Run `python scripts/remote_check.py` from the checkout for the committed revision on the isolated SSH runner. It runs `python -B -m unittest discover -s tests` and `python -B scripts/check_integrity.py`. Use `--strict` on the integrity check to include legacy review warnings in the exit status.

The review tools use Python 3.12+, OpenCV, pypdf, pypdfium2, imageio, Pillow, pytesseract, ReportLab, yt-dlp and Tesseract. Preview the reader over localhost or HTTPS. Screen wake lock is opt-in and released when leaving a guide. Local favorites and progress remain on the device. Re-download a guide after its revision changes.


### Source verification

See [draft findings](DRAFT_VERIFICATION.md) for the image review and [source discrepancies](STARK_CONFLICTS.md) for timestamped differences. Review records preserve the findings at intake. Use the comparison for later corrections to model applicability.

To generate private evidence for held videos run `python scripts/build_evidence.py reviews tmp/review-sources tmp/held-evidence` with the reviewed MP4 files. Use the slug as the filename for original MX and the YouTube ID for later models. Each video must match its recorded SHA-256. Use a fresh output folder. Observation indexes are chronological and intentionally excluded from Workshop and the public library. A repeated image or a partial observation cannot establish a missing operation. Never infer a service setting from a similar part.
