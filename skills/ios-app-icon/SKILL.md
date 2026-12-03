---
name: ios-app-icon
description: Use when installing deterministic AppForge placeholder icons or when the user explicitly asks to create, generate, install, or refresh a final iOS app icon from blueprint/product context, brand context, design language, App Store metadata, or project assets.
---

# iOS App Icon

## Overview

For AppForge v3, a deterministic placeholder icon is acceptable before TestFlight and is a warning, not a blocker. Use the creative generation workflow only when the user explicitly wants a final icon or replacement asset.

## Workflow

1. Gather context from `docs/app_blueprint_contract.yaml`, current app theme/tokens, App Store metadata, brand docs, existing assets, screenshots, and user constraints.
2. Identify the target: primary App Store icon, in-app alternate icon, marketing icon concept, or variant exploration.
3. Verify current primary platform documentation when the user asks for current Apple rules or year-specific requirements.
4. Use the current app theme or latest approved visual source as the palette source; refresh the prompt after redesigns, theme changes, paywall redesigns, or reference-palette changes.
5. Convert context into concise creative direction: audience, tone, symbol, composition, style, palette, and concept boundaries.
6. For final-icon requests, produce concept variants when useful, then choose or recommend one final prompt. For default TestFlight readiness, install or validate the deterministic placeholder and report it as a warning.
7. Use `imagegen` built-in tool by default to generate the selected icon source image, picking the best native tool for the current runtime environment:
   - **Antigravity:** invoke the `image-generator` subagent (`invoke_subagent` with `TypeName: "image-generator"`).
   - **Cursor:** use the native `GenerateImage` tool.
   - **Codex:** use the built-in `image_gen` tool.
   - **CLI fallback / no built-in image tool:** call the OpenAI Images API (`gpt-image-1` or preferred image model) or your local image-generation CLI.
8. Inspect the generated image for silhouette clarity, App Store fit, text artifacts, watermark artifacts, alpha/background, and small-size readability.
9. Move or copy the selected generated image from its generated location (e.g., the subagent output path in Antigravity or `$CODEX_HOME/generated_images/...` in Codex) into the current project.
10. Install the icon into the app asset catalog using the existing project pattern, usually `Assets.xcassets/AppIcon.appiconset` or the target-specific app icon set.
11. Generate required icon renditions or preserve the 1024x1024 source plus `Contents.json` according to the project's build settings and asset catalog pattern.
12. Verify the project references the app icon set and report the final prompt, saved source path, installed asset path, and validation result.

## Imagegen Use

Use the `imagegen` skill for bitmap generation. Follow its built-in mode by default. For project-bound icons, copy the final output into the workspace and keep the project reference pointed at the workspace asset.

## Output Shape

- **Prompt**: one cohesive block with asset name, context, symbol, composition, style, palette, and production constraints.
- **Guardrails**: exclusions and failure modes that protect the concept.
- **Imagegen result**: generation mode, selected output path, and any iteration notes.
- **Project insertion**: asset catalog path, source filename, generated renditions, and target reference status.
- **Validation**: 1024x1024 source, opaque background, no alpha, no watermark, no unintended text, central safe area, and small-size silhouette check.
- **Rationale**: short explanation of why the concept fits the product.

## App Icon Rules

- Generate a raw square source asset.
- Use `1024x1024 px`, `1:1`, full-bleed opaque background, no alpha channel.
- The source image must be edge-to-edge square artwork only. Do not generate rounded corners, a rounded-square app icon mockup, an inset plate, a border, an outline, a bevel, or any baked mask. Apple applies the rounded app icon mask at install/display time.
- Keep important foreground content inside a central safe area so iOS system masking preserves it.
- Prefer one memorable symbol with a strong silhouette.
- Use text or letterforms only when brand identity depends on them.

## Reference

Use `references/app-icon-asset-insertion.md` when installing the generated icon into a project.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml`, confirm the 1024x1024 opaque AppIcon PNG and `Contents.json` exist in `.xcassets`, and verify the project builds cleanly before handing off.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
