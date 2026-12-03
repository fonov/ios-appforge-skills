# Competitor Blueprint Start

Use this when the user starts a new iOS app from a competitor App Store URL plus a narrated walkthrough video.

## Inputs

Required:

- Competitor App Store URL.
- Local walkthrough video path with spoken narration.

Optional:

- Desired target app name or positioning.
- Localization preference.
- Monetization preference.

Do not require an App Store Connect URL for this stage. App Store Connect is checked later by `ios-app-subscription-setup` and `ios-app-release` after the new app exists.

## Approval Gate

Before sending any local video-derived audio or transcript to an external transcription/LLM API, get explicit user approval. Keep screenshots local; if external upload approval is missing, extract keyframes and OCR locally via `ffmpeg` / `tesseract` (for example using `scripts/bug_video_harvester.py` from `ios-app-ui-polish`) and mark blueprint confidence lower.

## Local Extraction Procedure

1. Extract scene-change keyframes, a contact sheet, and OCR text locally:
   ```bash
   python3 <path-to-ios-app-ui-polish>/scripts/bug_video_harvester.py \
     --video /path/to/walkthrough.mp4 \
     --output-dir /path/to/competitor_blueprint_output/harvest \
     --language eng
   ```
2. Extract audio (`ffmpeg -i /path/to/walkthrough.mp4 -vn -acodec pcm_s16le audio.wav`) and transcribe locally (e.g., `whisper`) or via an approved transcription API.
3. Synthesize the App Store metadata, extracted keyframes, OCR text, and transcript into `competitor_blueprint_output/`.

## Outputs

Treat these as source artifacts:

- `blueprint.json`: primary structured source.
- `blueprint.md`: human-readable summary.
- `IMPLEMENTATION_BACKLOG.md`: AppForge-ready implementation items.
- `DO_NOT_COPY_NOTES.md`: legal/product reinterpretation guard.
- `AGENTS.md`: folder-level handoff instructions.

Every representative screenshot should include OCR text or visual notes in `blueprint.json`.

## Handoff To Blueprint

When `competitor_blueprint_output/blueprint.json` exists:

- Feed it to `ios-app-blueprint-lite` before lower-confidence notes.
- Preserve user journeys, screen map, feature map, monetization signals, recommended skills, and implementation backlog.
- Convert every competitor observation into original product language.
- Carry `DO_NOT_COPY_NOTES.md` into the research dossier and blueprint design contract.
- Ask only for decisions that materially change the build, such as localization scope, target app name, or freemium model.

## Full Pipeline

After the blueprint:

`ios-app-forge` -> `ios-app-blueprint-lite` -> `ios-app-build` -> screen skills and subscription setup -> assets/localization as needed -> `ios-app-release`.
