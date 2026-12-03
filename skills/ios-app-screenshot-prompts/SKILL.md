---
name: ios-app-screenshot-prompts
description: Use when creating prompt-only App Store screenshot prompt packs from iOS app research, real UI screenshots, ASO metadata, product dossier, design brief, or visual references. Use ios-app-screenshot-generator instead when the user asks to generate actual image files.
---

# iOS App Screenshot Prompts

## Overview

Turn product context and real app UI screenshots into a reusable App Store screenshot prompt pack. The output should preserve shipped UI while giving image models a stable series style.

This skill is prompt-only. When the user asks to generate, regenerate, export, validate, or place actual PNG screenshots for App Store Connect, use `ios-app-screenshot-generator`.

## Workflow

1. Gather context: `ios-app-forge` research, product dossier, App Store metadata, current design source, brand docs, current UI screenshots, supported locales, and current screenshot rules.
2. Load references as needed:
   - `references/screenshot-rulebook.md` for visual rules.
   - `references/output-template.md` for the prompt document structure.
3. Choose a 4-7 screenshot series:
   - Screen 1: strongest value hook.
   - Screens 2-3: strongest workflow and differentiator.
   - Later screens: trust, customization, premium value, settings, or daily use.
4. Define the visual system: canvas, export format, background, accent colors, typography hierarchy, phone geometry, badge style, and folding icon style.
5. Match the visual system to the current app theme or latest approved reference palette.
6. Write the prompt pack with a master prompt, per-screen prompt, source screenshot path, badge, headline, subtitle, folding icon, visual direction, and guardrail prompt text.
7. Validate against product truth: app name, colors, supported features, monetization, privacy claims, source screenshot paths, and output resolution.

## Retheme Prompt Rule

When the task is a variant/retheme of an existing App Store screenshot set, write edit prompts against the original approved screenshot files. The prompt must require preserving composition, phone frame, layout, text, typography, spacing, screenshot order, and featured UI exactly, and changing only the requested theme variable such as gold-to-silver or warm-to-graphite accents. Do not ask the model to redesign, regenerate layout, translate UI, or create new marketing scenes unless the user explicitly rejects the source set.

## Output Rules

- Use one screenshot to express one idea.
- Use real UI as the hero.
- Match claims to shipped app behavior and App Store metadata.
- Make headlines outcome-focused.
- Use one visual accent system across the series.
- Use exactly one folding icon per screenshot.
- Preserve exact requested image dimensions when regenerating a single screenshot.
- Regenerate the prompt pack after visual redesigns, theme changes, paywall redesigns, screenshot-order changes, or ASO positioning changes.

## Common Source Files

- `docs/product-dossier.md`
- `docs/app-store-metadata.md`
- `docs/stitch-design-brief.md`
- `docs/reference-design-brief.md`
- `docs/implementation-plan.md`
- `fastlane/metadata/*`
- `fastlane/screenshots/*`
- exported UI screenshots such as `screen.png`
- design exports or screenshots from Figma, Stitch, Xcode previews, or the simulator

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off to another skill. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
