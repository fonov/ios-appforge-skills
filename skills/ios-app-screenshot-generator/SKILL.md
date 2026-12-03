---
name: ios-app-screenshot-generator
description: Use only when the user explicitly asks to generate or regenerate final App Store screenshots. In AppForge v3 default release flow, screenshots are user-owned under fastlane/screenshots and this skill is not a required stage.
---

# iOS App Screenshot Generator

## Overview

Generate Fastlane-ready Apple App Store screenshots from real iOS UI screenshots only when final screenshot generation is explicitly requested. AppForge v3 does not generate final App Store screenshots by default; it validates a user-owned pack under `fastlane/screenshots`.

Use this instead of `ios-app-screenshot-prompts` when the user asks to generate, regenerate, export, validate, or place screenshot image files. For a default AppForge v3 TestFlight run, skip this skill.

## Workflow

1. Gather product truth: app name, metadata claims, accent color, supported locales, target device size, existing Fastlane screenshot path, and approved visual reference.
2. Search for existing generated screenshots, prompt packs, contact sheets, and real UI captures before regenerating. Reuse approved assets when they already match the requested app, locale, state, style, and dimensions.
3. Gather 100% real UI screenshots captured directly from a running iOS Simulator or physical device for every requested locale, state, and device family (for example iPhone with Dynamic Island and iPhone Duo).
   - **STRICT RULE — NEVER INVENT PHONE SCREENS:** Never draw, mock, synthesize, or hallucinate phone UI screens (whether via HTML/CSS, Python Pillow scripts, Figma/SVG mocks, or image-generation prompts without a real simulator screenshot). Every phone screen shown inside a final App Store screenshot MUST be a 100% real screenshot captured from the simulator or device in that exact locale and placed/generated 1:1 into the final App Store frame.
   - When localizing screenshots into another language (such as `zh-Hans`), first run the app in the simulator under that locale to capture the real localized UI screens, and then generate the final App Store screenshot in the exact same style as the approved reference locale (only translating the top marketing headline while keeping the real localized simulator screen 1:1 inside the device frame).
   - For AppForge preview source captures, prefer per-screen relaunch with launch arguments and parallel light/dark capture on separate simulator destinations when practical. This belongs to raw UI capture and does not replace this skill's final App Store PNG generation workflow.
4. Do not create or use repo-local custom scripts, HTML/CSS templates, or local CLI tools that generate App Store marketing screenshots by compositing, drawing, templating, or otherwise synthesizing the final PNGs outside this skill. Raw UI capture scripts and validation scripts are allowed. Final App Store screenshots must be generated natively via LLM Image Generation (`GenerateImage` / `gpt-image-2` / equivalent native image tool):
   - Pass the real simulator UI screenshot as an immutable reference image (`reference_image_paths`).
   - Optionally pass an approved App Store screenshot or style reference for layout, device framing, headline typography, and background mood.
   - Never redraw, translate, improve, or invent app UI. The source UI inside the phone frame must stay visually unchanged.
5. Choose the target App Store size:
   - Default to iPhone 6.5" `1242x2688` when the user does not specify a device class and the store/repo does not require another size.
   - For AppForge default release pipelines, use iPhone 6.5" `1242x2688` only; do not create 6.3" or 6.9" App Store screenshot uploads unless the user explicitly requests those display classes for the current release.
   - Use iPhone 6.9" `1320x2868` only when explicitly requested or already established by accepted screenshots outside the AppForge 6.5-only release path.
   - If existing accepted screenshots or the user specify another exact size, preserve it.
6. Create or update a prompt pack in `docs/` using `references/gpt-image-2-app-store-prompt.md`.
7. Generate one English approval sample first when style is not already approved. Continue to batch generation only after the sample has the correct Apple iPhone frame, readable headline/subtitle/badge, real app accent color, approved icon style, and unchanged source UI.
8. Generate screenshots natively with LLM Image Generation, selecting the best native image tool for the active environment:
   - **Antigravity:** invoke the `image-generator` subagent (`invoke_subagent` with `TypeName: "image-generator"`), passing the real UI capture path and any approved style reference path in the prompt brief.
   - **Cursor:** prefer the native `GenerateImage` tool with `reference_image_paths` set to the real UI capture and any approved style reference.
   - **Codex:** use the built-in `image_gen` tool (after loading the reference UI capture into context).
   - **OpenAI API / CLI path:** call the OpenAI Images API (`gpt-image-1` or preferred image model) when that path is required or no built-in tool is available.
   Do not fall back to local screenshot composers or template engines.
9. Save final PNGs as `fastlane/screenshots/<locale>/screen_01.png` by default for AppForge v3. Legacy repos may still document another source, but do not introduce `fastlane/app-store-artwork` as the v3 default.
10. Validate every output with `scripts/validate_appstore_screenshots.py`.

## Visual Rules

- Output must look like a polished Apple App Store iPhone screenshot, not Android, web, social, or generic mobile marketing.
- Place the real UI screenshot inside a huge, straight, flat, front-facing iPhone frame.
- Use one small top-left badge, one large readable two-line headline, one readable subtitle, and exactly one small top-right accent icon.
- Use the app's real accent color and a restrained background. Do not invent a red/green/purple palette when the app has a different accent.
- Match the accent icon to the approved reference or app category; do not invent a mismatched support/profile/app icon.
- Do not add hands, people, stock photos, extra floating cards, multiple phones, stickers, second icons, fake dashboards, or background illustrations.
- Preserve the source UI exactly: text, dates, charts, buttons, icons, colors, layout, spacing, and localization must remain unchanged.
- Export PNG, RGB/sRGB, no transparency, no alpha.

## References

- Checklist contract: `references/appforge-checklist.yaml`

- Read `references/gpt-image-2-app-store-prompt.md` when writing generation prompts.
- Read `references/screenshot-generation-workflow.md` when creating a batch plan or deciding output paths.

## Validation

Run the validator after generation:

```bash
python3 scripts/validate_appstore_screenshots.py \
  --root fastlane/screenshots \
  --locales en-US,hi,ja,ko,pt-BR,zh-Hans \
  --count 4 \
  --width 1242 \
  --height 2688
```

Report locale completeness, dimensions, PNG color type, and any files that must be regenerated.

## AppForge Control Plane Requirements

- Determine 4-5 primary app scenarios from the manifest, feature matrix, shipped UI, and App Store metadata before generating screenshots.
- Use localized source UI screenshots for localized App Store screenshots; do not ask the image model to translate app UI.
- When retargeting or recoloring an already accepted App Store screenshot set, treat the existing screenshot artwork as the immutable source of truth. Preserve layout, text, composition, device framing, screenshot order, and featured UI one-to-one; change only the explicitly requested variable such as accent color. For color-variant editions of an existing app, edit/recolor the original artwork through the image model instead of redesigning screenshots from scratch.
- Use the configured image generation model from your environment when available; do not hardcode model choice as an immutable workflow rule.
- Never add app-repo screenshot generation scripts, HTML/CSS templates, or local CLI generators that replace the native LLM Image Generation workflow (`GenerateImage` / image model with real UI reference screenshots).
- Save outputs into `fastlane/screenshots` as the durable v3 source, then let Fastlane stage a clean upload directory when needed. Validate dimensions, PNG format, RGB/sRGB, and no alpha.
- Keep app screenshots separate from subscription review screenshots. Do not save `subscription-review.png` into an app screenshot upload staging directory, and do not upload paywall-only subscription review screenshots as product-page screenshots.
- Keep machine-readable status in repository artifacts. Summarize the outcome, verification, blocker, and next action in normal prose.

## Self-Verification Gate

After production work for this skill, run `scripts/validate_appstore_screenshots.py`, verify every `severity: required` item in `references/appforge-checklist.yaml`, and confirm all `evidence_files` exist before handing off to another skill. Continue only on `PASS`, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
