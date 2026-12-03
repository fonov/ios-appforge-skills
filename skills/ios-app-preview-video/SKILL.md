---
name: ios-app-preview-video
description: Use when an iOS app needs automated App Store Preview videos, simulator screen recording, XCUITest-driven preview scenarios, burned-in localized captions, ffmpeg export, Fastlane app-previews output, or validation against Apple preview video constraints.
---

# iOS App Preview Video

## Overview

Generate App Store Preview videos from real simulator UI when videos are explicitly in scope. This skill is optional and standalone by default; it is not a default build or release gate. The automated path uses XCUITest to drive the scenario, `simctl recordVideo` to capture the screen, and `ffmpeg` to burn localized captions into the final preview file.

Use this from `ios-app-release` only when App Preview videos are explicitly requested, required, or already proven manually for this app, and with `ios-app-localization` when locale-specific captions or demo data are needed for requested preview videos.

## Required Inputs

- `docs/app_preview_scenarios.yaml`.
- Built app that can run on simulator.
- `PreviewUITests` target or equivalent XCUITest scenario driver.
- Locale-aware demo data setup/reset hook.
- Stable accessibility identifiers for each scenario step.
- Caption copy for each target locale.
- Fastlane `fastlane/app-previews/<locale>/` output folder.

## Workflow

1. Read `docs/app_manifest.yaml`, `docs/stage_status.yaml`, `docs/app_preview_scenarios.yaml`, release handoff, and localization scope.
2. Confirm each preview scenario has:
   - scenario id;
   - locale;
   - target device;
   - duration budget between 15 and 30 seconds;
   - XCUITest name;
   - required accessibility identifiers;
   - caption timeline or caption keys.
   - locale-specific demo data values for visible in-app text, or an explicit decision that the footage is language-neutral.
3. Present the scenario/storyboard for user approval before recording. Do not record or upload from an unapproved App Store Preview scenario.
4. Build/install the app on the target simulator.
5. Reset/install locale-aware demo data through debug/test-only hooks.
6. Start recording:
   - `xcrun simctl io booted recordVideo --codec=h264 <raw-output.mov>`
7. Run the XCUITest preview scenario and stop recording when it completes.
8. Burn captions/subtitles with `ffmpeg` using a deterministic filter or ASS/SRT overlay.
9. Export `.mp4` or `.mov` into `fastlane/app-previews/<locale>/`.
10. Validate:
   - 15-30 second duration;
   - max 30 fps;
   - supported container/codec;
   - expected dimensions/device class;
   - file size below Apple limit;
   - real app UI, not generated/fake UI;
   - visible demo text matches the target locale when localized previews are requested;
   - Fastlane output location.
11. Show the local video to the user and get explicit video approval before any App Store Connect upload or replacement.

## Guardrails

- Do not use AI-generated fake UI as source footage.
- Do not make preview videos a blocker for App Store submission unless the user explicitly requested them or a concrete release requirement makes them necessary.
- Do not depend on manual recording as the default workflow.
- Do not use coordinate tapping as the primary automation path.
- Do not record production user data.
- Do not hardcode English event titles, notes, sample records, or other visible demo text in localized preview scenarios unless the locale is English or the text is intentionally language-neutral.
- Do not upload App Preview videos unless the current run explicitly approves that exact local video after the user has reviewed it.
- Do not combine scenario approval, video approval, and App Store Connect upload approval into one implicit approval. Treat them as separate gates.
- Do not skip validation before release handoff.

## Required Output

- Updated `docs/app_preview_scenarios.yaml`.
- Generated preview video files when execution is requested.
- Caption/copy map per locale.
- Validation report.
- Fastlane upload handoff.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off to another skill. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
