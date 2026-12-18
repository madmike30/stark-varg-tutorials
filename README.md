# Stark Varg Tutorials

Live website: https://madmike30.github.io/stark-varg-tutorials/

If you just want the workshop library, use the website above. This README stays as the project/source overview.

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

[Editorial status and evidence](WORKSHOP_REVIEW.md) covers the public library and additional manufacturer videos. The earlier readiness reports describe the legacy exports. Structural validation cannot establish the correct torque or model.

### Recommended languages

Use Python for footage review, source comparison, extraction and PDF export. Use static HTML, JavaScript and CSS for the phone reader. Keep action metadata in JSON and generate Markdown and PDF from the same reviewed sequence. The static reader works with GitHub Pages.

### Review and export

1. Run `python scripts/scan_playlists.py` and `python scripts/scan_documents.py`. The latter compares English document hashes and embedded video IDs against `data/stark_documents.json`. The scheduled source comparison saves reports. It never publishes content.
2. Keep the original video outside Git. Run `python scripts/review_video.py SOURCE.mp4 EVIDENCE_DIR` for a timestamped contact sheet and caption candidates. This is visual evidence, never an automatic procedure. Check timed subtitles separately where available. Confirm the exact action and compare adjacent frames.
3. Record the source hash, model, preparation, distinct workshop steps and checks in `reviews/SLUG/manifest.json`. Use `draft` for an editorial export. A blocked record is an evidence index and may cover only a sample. Resolve conflicting instructions before changing its status. Add arrow coordinates only after verifying the target on the uncropped frame.
4. Run `python scripts/build_draft.py reviews/SLUG/manifest.json SOURCE.mp4 tmp/review-run`. Choose a fresh directory per revision. Source mismatches stop the export. Run `python scripts/render_pdf_pages.py tmp/review-run/SLUG` and inspect every page, screenshot and label. Do not replace a published guide with a candidate.
5. Use `python scripts/build_workshop.py` and `python scripts/workshop_review.py` for the public catalog and audit. Preview a separate export with `python scripts/build_workshop.py --preview tmp/review-run --output tmp/preview/data/workshop.json` in a local copy of the site with draft assets under `videos/SLUG/`. Only approved guides belong in the public reader. Drafts must never enter the published data.
6. Run `python scripts/remote_check.py` from the checkout for the committed revision on the isolated SSH runner. It runs `python -B -m unittest discover -s tests` and `python -B scripts/check_integrity.py`. Use `--strict` on the integrity check to include legacy review warnings in the exit status.

The review tools use Python 3.12+, OpenCV, pypdf, pypdfium2, imageio, Pillow, pytesseract, ReportLab, yt-dlp and Tesseract. Preview the reader over localhost or HTTPS. Screen wake lock is opt-in and released when leaving a guide. Local favorites and progress remain on the device. Re-download a guide after its revision changes.


## Library

Original MX procedures are marked `MX`.

MX 1.2-derived procedures are marked `MX 1.2 / EX` where the same service steps apply to both bikes.

### Stark VARG MX Tutorials

- [Bleeding the Cooling System (MX)](videos/bleeding-the-cooling-system-stark-varg/output/pdf/bleeding-the-cooling-system-stark-varg.pdf)
- [Gear Oil Change (MX)](videos/gear-oil-change-stark-varg/output/pdf/gear-oil-change-stark-varg.pdf)
- [How to CHARGE (MX)](videos/how-to-charge-the-stark-varg/output/pdf/how-to-charge-the-stark-varg.pdf)
- [How to DISENGAGE (MX)](videos/how-to-disengage-the-stark-varg/output/pdf/how-to-disengage-the-stark-varg.pdf)
- [How to ENGAGE (MX)](videos/how-to-engage-the-stark-varg/output/pdf/how-to-engage-the-stark-varg.pdf)
- [How to SHUTDOWN (MX)](videos/how-to-shutdown-the-stark-varg/output/pdf/how-to-shutdown-the-stark-varg.pdf)
- [How to TURN OFF (MX)](videos/how-to-turn-off-the-stark-varg/output/pdf/how-to-turn-off-the-stark-varg.pdf)
- [How to TURN ON (MX)](videos/how-to-turn-on-the-stark-varg/output/pdf/how-to-turn-on-the-stark-varg.pdf)
- [How to UPDATE the Stark VARG Software (MX)](videos/how-to-update-the-stark-varg-software/output/pdf/how-to-update-the-stark-varg-software.pdf)
- [How to Unbox (MX)](videos/how-to-unbox-the-stark-varg-mx/output/pdf/how-to-unbox-the-stark-varg-mx.pdf)
- [Remove and Install Battery (MX)](videos/remove-and-install-battery-stark-varg/output/pdf/remove-and-install-battery-stark-varg.pdf)
- [Remove and Install Brake Pedal (MX)](videos/remove-and-install-brake-pedal-stark-varg/output/pdf/remove-and-install-brake-pedal-stark-varg.pdf)
- [Remove and Install Charging Port (MX)](videos/remove-and-install-charging-port-stark-varg/output/pdf/remove-and-install-charging-port-stark-varg.pdf)
- [Remove and Install Control Switch (MX)](videos/remove-and-install-control-switch-stark-varg/output/pdf/remove-and-install-control-switch-stark-varg.pdf)
- [Remove and Install Docking Station (MX)](videos/remove-and-install-docking-station-stark-varg/output/pdf/remove-and-install-docking-station-stark-varg.pdf)
- [Remove and Install Foot Brake (MX)](videos/remove-and-install-foot-brake-stark-varg/output/pdf/remove-and-install-foot-brake-stark-varg.pdf)
- [Remove and Install Foot Brake Master Cylinder (MX)](videos/remove-and-install-foot-brake-master-cylinder-stark-varg/output/pdf/remove-and-install-foot-brake-master-cylinder-stark-varg.pdf)
- [Remove and Install Forks (MX)](videos/remove-and-install-forks-stark-varg/output/pdf/remove-and-install-forks-stark-varg.pdf)
- [Remove and Install Front Brake Assembly (MX)](videos/remove-and-install-front-brake-assembly-stark-varg/output/pdf/remove-and-install-front-brake-assembly-stark-varg.pdf)
- [Remove and Install Front Brake Caliper (MX)](videos/remove-and-install-front-brake-caliper-stark-varg/output/pdf/remove-and-install-front-brake-caliper-stark-varg.pdf)
- [Remove and Install Front Brake Line Bracket (MX)](videos/remove-and-install-front-brake-line-bracket-stark-varg/output/pdf/remove-and-install-front-brake-line-bracket-stark-varg.pdf)
- [Remove and Install Front Fender (MX)](videos/remove-and-install-front-fender-stark-varg/output/pdf/remove-and-install-front-fender-stark-varg.pdf)
- [Remove and Install Front Number Plate (MX)](videos/remove-and-install-front-number-plate-stark-varg/output/pdf/remove-and-install-front-number-plate-stark-varg.pdf)
- [Remove and Install Front Wheel (MX)](videos/remove-and-install-front-wheel-stark-varg/output/pdf/remove-and-install-front-wheel-stark-varg.pdf)
- [Remove and Install Hand Brake Master Cylinder (MX)](videos/remove-and-install-hand-brake-master-cylinder-stark-varg/output/pdf/remove-and-install-hand-brake-master-cylinder-stark-varg.pdf)
- [Remove and Install Handlebar (MX)](videos/remove-and-install-handlebar-stark-varg/output/pdf/remove-and-install-handlebar-stark-varg.pdf)
- [Remove and Install Pull Rod (MX)](videos/remove-and-install-pull-rod-stark-varg/output/pdf/remove-and-install-pull-rod-stark-varg.pdf)
- [Remove and Install Rear Mud Flap (MX)](videos/remove-and-install-rear-mud-flap-stark-varg/output/pdf/remove-and-install-rear-mud-flap-stark-varg.pdf)
- [Remove and Install Rear Shock (MX)](videos/remove-and-install-rear-shock-stark-varg/output/pdf/remove-and-install-rear-shock-stark-varg.pdf)
- [Remove and Install Rear Wheel (MX)](videos/remove-and-install-rear-wheel-stark-varg/output/pdf/remove-and-install-rear-wheel-stark-varg.pdf)
- [Remove and Install Rocker Arm (MX)](videos/remove-and-install-rocker-arm-stark-varg/output/pdf/remove-and-install-rocker-arm-stark-varg.pdf)
- [Remove and Install Side Stand (MX)](videos/remove-and-install-side-stand-stark-varg/output/pdf/remove-and-install-side-stand-stark-varg.pdf)
- [Remove and Install Skid Plate (MX)](videos/remove-and-install-skid-plate-stark-varg/output/pdf/remove-and-install-skid-plate-stark-varg.pdf)
- [Remove and Install Spoiler Assembly (MX)](videos/remove-and-install-spoiler-assembly-stark-varg/output/pdf/remove-and-install-spoiler-assembly-stark-varg.pdf)
- [Remove and Install Stark Phone (MX)](videos/remove-and-install-stark-phone-stark-varg/output/pdf/remove-and-install-stark-phone-stark-varg.pdf)
- [Remove and Install Swingarm - Stark Future (MX)](videos/remove-and-install-swingarm-stark-future/output/pdf/remove-and-install-swingarm-stark-future.pdf)
- [Remove and Install Throttle (MX)](videos/remove-and-install-throttle-stark-varg/output/pdf/remove-and-install-throttle-stark-varg.pdf)
- [Remove and Install Top Steering Bearing (MX)](videos/remove-and-install-top-steering-bearing-stark-varg/output/pdf/remove-and-install-top-steering-bearing-stark-varg.pdf)
- [Remove and Install VCU (MX)](videos/remove-and-install-vcu-stark-varg/output/pdf/remove-and-install-vcu-stark-varg.pdf)
- [Remove and Install left Side Plate (MX)](videos/remove-and-install-left-side-plate-stark-varg/output/pdf/remove-and-install-left-side-plate-stark-varg.pdf)
- [Remove and Install right Side Plate (MX)](videos/remove-and-install-right-side-plate-stark-varg/output/pdf/remove-and-install-right-side-plate-stark-varg.pdf)
- [Remove and Install the Power Train Unit (MX)](videos/remove-and-install-the-power-train-unit-stark-varg/output/pdf/remove-and-install-the-power-train-unit-stark-varg.pdf)
- [Remove and installing chain (MX)](videos/remove-and-installing-chain/output/pdf/remove-and-installing-chain.pdf)

### Stark VARG MX 1.2 / EX Shared Tutorials

- [How To Bleed The Cooling System (MX 1.2 / EX)](videos/how-to-bleed-the-cooling-system-stark-varg-mx-1-2/output/pdf/how-to-bleed-the-cooling-system-stark-varg-mx-1-2.pdf)
- [How To Gear Oil Change (MX 1.2 / EX)](videos/how-to-gear-oil-change-stark-varg-mx-1-2/output/pdf/how-to-gear-oil-change-stark-varg-mx-1-2.pdf)
- [How to Rear Brake Calliper Maintenance (MX 1.2 / EX)](videos/how-to-rear-brake-calliper-maintenance-stark-varg-mx-1-2/output/pdf/how-to-rear-brake-calliper-maintenance-stark-varg-mx-1-2.pdf)
- [How to remove and install the VCU (MX 1.2 / EX)](videos/how-to-remove-and-install-the-vcu-on-your-stark-varg-mx1-2/output/pdf/how-to-remove-and-install-the-vcu-on-your-stark-varg-mx-1-2.pdf)
- [Remove and Install Brake Pedal (MX 1.2 / EX)](videos/remove-and-install-brake-pedal-stark-varg-mx-1-2/output/pdf/remove-and-install-brake-pedal-stark-varg-mx-1-2.pdf)
- [Remove and Install Carbon Fiber Spoiler (MX 1.2 / EX)](videos/remove-and-install-carbon-fiber-spoiler-stark-varg-mx-1-2/output/pdf/remove-and-install-carbon-fiber-spoiler-stark-varg-mx-1-2.pdf)
- [Remove and Install Chain (MX 1.2 / EX)](videos/remove-and-install-chain-stark-varg-mx-1-2/output/pdf/remove-and-install-chain-stark-varg-mx-1-2.pdf)
- [Remove and Install Control Switch (MX 1.2 / EX)](videos/remove-and-install-control-switch-stark-varg-mx-1-2/output/pdf/remove-and-install-control-switch-stark-varg-mx-1-2.pdf)
- [Remove and Install Countershaft Replacement (MX 1.2 / EX)](videos/remove-and-install-countershaft-replacement-stark-varg-mx-1-2/output/pdf/remove-and-install-countershaft-replacement-stark-varg-mx-1-2.pdf)
- [Remove and Install Docking Station (MX 1.2 / EX)](videos/remove-and-install-docking-station-stark-varg-mx-1-2/output/pdf/remove-and-install-docking-station-stark-varg-mx-1-2.pdf)
- [Remove and Install Footbrake (MX 1.2 / EX)](videos/remove-and-install-footbrake-stark-varg-mx-1-2/output/pdf/remove-and-install-footbrake-stark-varg-mx-1-2.pdf)
- [Remove and Install Footpegs (MX 1.2 / EX)](videos/remove-and-install-footpegs-stark-varg-mx-1-2/output/pdf/remove-and-install-footpegs-stark-varg-mx-1-2.pdf)
- [Remove and Install Front Brake (MX 1.2 / EX)](videos/remove-and-install-front-brake-stark-varg-mx-1-2/output/pdf/remove-and-install-front-brake-stark-varg-mx-1-2.pdf)
- [Remove and Install Front Brake Caliper (MX 1.2 / EX)](videos/remove-and-install-front-brake-caliper-stark-varg-mx-1-2/output/pdf/remove-and-install-front-brake-caliper-stark-varg-mx-1-2.pdf)
- [Remove and Install Front Brake Master Cylinder (MX 1.2 / EX)](videos/remove-and-install-front-brake-master-cylinder-stark-varg-mx-1-2/output/pdf/remove-and-install-front-brake-master-cylinder-stark-varg-mx-1-2.pdf)
- [Remove and Install Front Number Plate (MX 1.2 / EX)](videos/remove-and-install-front-number-plate-stark-varg-mx-1-2/output/pdf/remove-and-install-front-number-plate-stark-varg-mx-1-2.pdf)
- [Remove and Install Front Sprocket (MX 1.2 / EX)](videos/remove-and-install-front-sprocket-stark-varg-mx-1-2/output/pdf/remove-and-install-front-sprocket-stark-varg-mx-1-2.pdf)
- [Remove and Install Front Wheel (MX 1.2 / EX)](videos/remove-and-install-front-wheel-stark-varg-mx-1-2/output/pdf/remove-and-install-front-wheel-stark-varg-mx-1-2.pdf)
- [Remove and Install Handlebar (MX 1.2 / EX)](videos/remove-and-install-handlebar-stark-varg-mx-1-2/output/pdf/remove-and-install-handlebar-stark-varg-mx-1-2.pdf)
- [Remove and Install Left Side Plate (MX 1.2 / EX)](videos/remove-and-install-left-side-plate-stark-varg-mx-1-2/output/pdf/remove-and-install-left-side-plate-stark-varg-mx-1-2.pdf)
- [Remove and Install Mud Flap (MX 1.2 / EX)](videos/remove-and-install-mud-flap-stark-varg-mx-1-2/output/pdf/remove-and-install-mud-flap-stark-varg-mx-1-2.pdf)
- [Remove and Install Pull Rod (MX 1.2 / EX)](videos/remove-and-install-pull-rod-stark-varg-mx-1-2/output/pdf/remove-and-install-pull-rod-stark-varg-mx-1-2.pdf)
- [Remove and Install Radiator (MX 1.2 / EX)](videos/remove-and-install-radiator-stark-varg-mx-1-2/output/pdf/remove-and-install-radiator-stark-varg-mx-1-2.pdf)
- [Remove and Install Rear Brake Master Cylinder (MX 1.2 / EX)](videos/remove-and-install-rear-brake-master-cylinder-stark-varg-mx-1-2/output/pdf/remove-and-install-rear-brake-master-cylinder-stark-varg-mx-1-2.pdf)
- [Remove and Install Rear Fender (MX 1.2 / EX)](videos/remove-and-install-rear-fender-stark-varg-mx-1-2/output/pdf/remove-and-install-rear-fender-stark-varg-mx-1-2.pdf)
- [Remove and Install Rear Hand Brake (MX 1.2 / EX)](videos/remove-and-install-rear-hand-brake-stark-varg-mx-1-2/output/pdf/remove-and-install-rear-hand-brake-stark-varg-mx-1-2.pdf)
- [Remove and Install Rear Shock (MX 1.2 / EX)](videos/remove-and-install-rear-shock-stark-varg-mx-1-2/output/pdf/remove-and-install-rear-shock-stark-varg-mx-1-2.pdf)
- [Remove and Install Rear Wheel (MX 1.2 / EX)](videos/remove-and-install-rear-wheel-stark-varg-mx-1-2/output/pdf/remove-and-install-rear-wheel-stark-varg-mx-1-2.pdf)
- [Remove and Install Rockerarm (MX 1.2 / EX)](videos/remove-and-install-rockerarm-stark-varg-mx-1-2/output/pdf/remove-and-install-rockerarm-stark-varg-mx-1-2.pdf)
- [Remove and Install Side Stand (MX 1.2 / EX)](videos/remove-and-install-side-stand-stark-varg-mx-1-2/output/pdf/remove-and-install-side-stand-stark-varg-mx-1-2.pdf)
- [Remove and Install Skidplate (MX 1.2 / EX)](videos/remove-and-install-skidplate-stark-varg-mx-1-2/output/pdf/remove-and-install-skidplate-stark-varg-mx-1-2.pdf)
- [Remove and Install Spoiler (MX 1.2 / EX)](videos/remove-and-install-spoiler-stark-varg-mx-1-2/output/pdf/remove-and-install-spoiler-stark-varg-mx-1-2.pdf)
- [Remove and Install Subframe (MX 1.2 / EX)](videos/remove-and-install-subframe-stark-varg-mx-1-2/output/pdf/remove-and-install-subframe-stark-varg-mx-1-2.pdf)
- [Remove and Install Swingarm (MX 1.2 / EX)](videos/remove-and-install-swingarm-stark-varg-mx-1-2/output/pdf/remove-and-install-swingarm-stark-varg-mx-1-2.pdf)
- [Remove and Install The Arkenstone Phone (MX 1.2 / EX)](videos/remove-and-install-the-arkenstone-phone-stark-varg-mx-1-2/output/pdf/remove-and-install-the-arkenstone-phone-stark-varg-mx-1-2.pdf)
- [Remove and Install The Forks (MX 1.2 / EX)](videos/remove-and-install-the-forks-stark-varg-mx-1-2/output/pdf/remove-and-install-the-forks-stark-varg-mx-1-2.pdf)
- [Remove and Install The Right Side Plate (MX 1.2 / EX)](videos/remove-and-install-the-right-side-plate-stark-varg-mx-1-2/output/pdf/remove-and-install-the-right-side-plate-stark-varg-mx-1-2.pdf)
- [Remove and Install Throttle (MX 1.2 / EX)](videos/remove-and-install-throttle-stark-varg-mx-1-2/output/pdf/remove-and-install-throttle-stark-varg-mx-1-2.pdf)
- [Remove and Install Water Pump (MX 1.2 / EX)](videos/remove-and-install-water-pump-stark-varg-mx-1-2/output/pdf/remove-and-install-water-pump-stark-varg-mx-1-2.pdf)
- [Remove and Install Wiring Harness (MX 1.2 / EX)](videos/remove-and-install-wiring-harness-stark-varg-mx-1-2/output/pdf/remove-and-install-wiring-harness-stark-varg-mx-1-2.pdf)

### Stark VARG EX Tutorials

- [How to remove and install the Foot Brake Sensor (EX)](videos/how-to-remove-and-install-the-foot-brake-sensor-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-foot-brake-sensor-on-your-stark-varg-ex.pdf)
- [How to remove and install the Front Brake Sensor (EX)](videos/how-to-remove-and-install-the-front-brake-sensor-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-front-brake-sensor-on-your-stark-varg-ex.pdf)
- [How to remove and install the Front Indicators (EX)](videos/how-to-remove-and-install-the-front-indicators-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-front-indicators-on-your-stark-varg-ex.pdf)
- [How to remove and install the Hand Guards (EX)](videos/how-to-remove-and-install-the-hand-guards-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-hand-guards-on-your-stark-varg-ex.pdf)
- [How to remove and install the Hand Rear Brake Sensor (EX)](videos/how-to-remove-and-install-the-hand-rear-brake-sensor-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-hand-rear-brake-sensor-on-your-stark-varg-ex.pdf)
- [How to remove and install the Head Light (EX)](videos/how-to-remove-and-install-the-head-light-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-head-light-on-your-stark-varg-ex.pdf)
- [How to remove and install the Horn (EX)](videos/how-to-remove-and-install-the-horn-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-horn-on-your-stark-varg-ex.pdf)
- [How to remove and install the License Plate Holder (EX)](videos/how-to-remove-and-install-the-license-plate-holder-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-license-plate-holder-on-your-stark-varg-ex.pdf)
- [How to remove and install the Rear Brake Disc Protector (EX)](videos/how-to-remove-and-install-the-rear-brake-disc-protector-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-rear-brake-disc-protector-on-your-stark-varg-ex.pdf)
- [How to remove and install the Rear Indicators (EX)](videos/how-to-remove-and-install-the-rear-indicators-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-rear-indicators-on-your-stark-varg-ex.pdf)
- [How to remove and install the Steering Locker Barrel (EX)](videos/how-to-remove-and-install-the-steering-locker-barrel-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-steering-locker-barrel-on-your-stark-varg-ex.pdf)
- [How to remove and install the Tail Light (EX)](videos/how-to-remove-and-install-the-tail-light-on-your-stark-varg-ex/output/pdf/how-to-remove-and-install-the-tail-light-on-your-stark-varg-ex.pdf)
- [How to unbox (EX)](videos/how-to-unbox-the-stark-varg-ex/output/pdf/how-to-unbox-the-stark-varg-ex.pdf)

For a standalone offline review copy run `python scripts/bundle_workshop.py tmp/compact tmp/Workshop.html`. Only rebuilt drafts matching the review records are embedded. Keep the file private. Manufacturer links still need a connection.

### Source verification

See [draft findings](DRAFT_VERIFICATION.md) for the image review and [source discrepancies](STARK_CONFLICTS.md) for timestamped differences. Review records preserve the findings at intake. Use the comparison for later corrections to model applicability.

To generate private evidence for held videos run `python scripts/build_evidence.py reviews tmp/review-sources tmp/held-evidence` with the reviewed MP4 files. Use the slug as the filename for original MX and the YouTube ID for later models. Each video must match its recorded SHA-256. Use a fresh output folder. Observation indexes are chronological and intentionally excluded from Workshop and the public library. A repeated image or a partial observation cannot establish a missing operation. Never infer a service setting from a similar part.
