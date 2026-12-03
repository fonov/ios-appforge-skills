---
name: ios-app-ui-polish
description: Use when a SwiftUI iOS screen has visual defects, layout overlap, gesture instability, reference mismatch, simulator screenshot or screen recording feedback, focused UI polish requests, or release rescue for visually raw draft apps.
---

# iOS App UI Polish

## Overview

Use this skill for focused SwiftUI visual stabilization after a screen or flow exists. It is the heavier live-preview correction loop for screenshots, references, layout inspection, targeted tests, and simulator evidence.

Judge hierarchy, spacing, safe-area placement, motion, component family, and interaction density against the approved schema v5 design contract, selected direction, each screen's `design_acceptance`, and approved references. AppForge enforces accessibility/compliance without erasing deliberate product topology. Older schemas return `MIGRATION_REQUIRED`.

## Workflow

Require selected-direction and blueprint approval. Use `design.ui_kit.strategy`. Native `Button`, `Picker`, `Toggle`, `Slider`, `ProgressView`, custom layouts, shadows, existing components, and ComponentsKit can all be correct. Fail unsupported dependencies, undeclared palette use, inconsistent recipes, or screen-contract drift—not native controls merely for being native.

1. Collect the visual target: attached screenshot, simulator screenshot, screen recording, design reference, Figma/Stitch export, or written UI issue.
   - If the input is a bug video or screen recording, run the Bug Video Evidence subflow before choosing the owning SwiftUI boundary.
2. Inspect the existing SwiftUI implementation and identify the smallest screen/component boundary that owns the issue.
3. Start from the screen's declared `design_acceptance`: hierarchy, permitted component roles, states, interactions, navigation destinations, accessibility IDs, safe-area/overflow behavior, and visual evidence. Add issue-specific criteria without weakening the contract.
4. Make scoped UI changes that preserve the surrounding product flow.
   - Apply `mobile-ui-craft` when polishing tactile press states, blur-bridge CTAs, directional step transitions, expandable drawers, or 1:1 touch gestures within the approved contract.
5. Use simulator screenshots, hierarchy inspection, targeted tests, or accessibility identifiers when they help prove the specific fix.
6. Compare the updated screen against the target criteria and record the simulator/device state used for the check.
7. Verify every appearance and state required by `design.verification` and the screen contract, including onboarding, paywall, settings, Profile, Support, About, and custom screens.
8. Verify approved full-bleed and inset behavior without imposing a media-only rule; text and controls must remain readable, tappable, and safe.
   - Use `ui-break-test` (`#if DEBUG`-only adversarial tokens, RTL/BiDi, overflow, tall scripts) to stress-test card/list/header layouts before final visual sign-off.
9. Run the bundled contract-enforced polish gate before subjective review when screenshots are available.
   - Prefer `scripts/screenshot_static_qa.py` as the single deterministic entrypoint.
   - The gate always uses contract-aware lint for v5. It permits approved custom/native/reference-derived UI while continuing to block accessibility, safe-area, navigation, palette, state, and dependency violations.
   - Pipeline order: schema/design validation → optional design lint → optional build/tests → screenshot collection → contract-aware safe-area/inset and palette checks → OCR/semantic checks → unified report.
   - Hard checks block (`BLOCKED` / `FIX_REQUIRED`); soft checks are advisory with explicit rule IDs.
   - Side-inset checks use the screen's declared safe-area/inset behavior; full-bleed is not a failure when approved.
10. Run `scripts/design_lint_swiftui.sh` against the app repository and verify `scripts/screenshot_static_qa.py` passes. Multiple generic SwiftUI signals on a key screen require another iteration unless explicitly allowed by the selected direction.
11. Use model visual audit for hierarchy, distinctiveness, cheap-looking first-pass output, component-family coherence, visual artifacts, contrast, and reference mismatch.
12. Every key screen needs at least two recorded implement/screenshot/critique/improvement iterations. The first working version cannot receive final visual approval.
13. Return before/after evidence, changed files, verification commands, and remaining visual risks.
14. **Optional Post-Patch Background TestFlight Upload**: When the repository provides `./Scripts/background_testflight.sh` or `fastlane ios beta_bg`, launch it in a detached background process (`nohup ... &`) after UI polish changes pass verification so a fresh TestFlight build uploads without blocking the final response.

## Contract-Selected Surface Rule

Surface, elevation, border, material, glow, and shadow treatment come from `design.surfaces` and the screen contract.

- Permit flat, bordered, material, shadowed, luminous, or other approved treatments when contrast, hierarchy, performance, and accessibility remain correct.
- Fail effects that are undeclared, inconsistent across the component family, obscure content, reduce contrast, clip, overflow, or violate Reduce Motion.
- Do not transform an approved app into a universal anti-glow/card/border style.

## DS-Enforced Polish Gate

Use the bundled gate for repeatable UI polish validation before optional AI vision review.

### Pipeline order

1. Load DS contract from `references/ds-validation-contract.yaml`, with optional overrides from `APP_FORGE_CONFIG.json` `ui_polish` block or `--profile`.
2. Optional design lint: `scripts/design_lint_swiftui.sh` against `--app-repo`.
3. Optional build/tests: execute `--test-command` list or `ui_polish.test_commands` when `--run-tests` is set.
4. Screenshot collection and verification: dimensions, alpha, manifest coverage.
5. Contract-aware safe-area/inset audit, including approved full-bleed exceptions (`--audit-insets`).
6. OCR + DS semantic checks: required text, forbidden placeholders, paywall disclosure patterns.
7. Unified JSON report with `hard_failures`, `soft_findings`, `blocked_reasons`, and `rule_id` per issue.
8. Model visual audit only when deterministic checks are insufficient.

### Severity contract

| Verdict | Exit | Meaning |
| --- | --- | --- |
| `PASS` | 0 | No hard failures; soft findings allowed |
| `FIX_REQUIRED` | 1 | Hard DS/screenshot violations (dimensions, alpha, insets, placeholders, lint) |
| `BLOCKED` | 2 | Missing screenshots directory content or failed build/test command |

Hard checks (default): schema v5 contract and selected-direction approval, `DS-SIZE`, `DS-ALPHA`, `DS-INSET`, `DS-REQ-TEXT` (when OCR available), `DS-PLACEHOLDER`, `DS-LINT-TOKENS`, `DS-PAYWALL-DISCLOSURE`, and contract-declared palette/state/navigation/accessibility evidence.

Soft checks (default): `DS-INSET-SKIP`, `DS-REQ-TEXT` when OCR unavailable, `DS-MANIFEST-MISSING` (promoted to hard in `--strictness strict`).

### Minimum evidence

- Screen state recorded (appearance, feature state, simulator/device).
- Before screenshot or explicit reason capture was impossible.
- After simulator screenshot evidence for the fixed state.
- Deterministic checks output (`SCREENSHOT_STATIC_QA.json` or equivalent).
- Design lint result when `--design-lint` is enabled.
- Light and dark simulator appearances when the app supports both themes.

### Gate command

```bash
python3 scripts/screenshot_static_qa.py \
  --app-repo <app-repo> \
  --screenshots-dir <screenshots> \
  --output-report <SCREENSHOT_STATIC_QA.json> \
  --design-lint \
  --run-tests \
  --test-command "<build-or-test-command>" \
  --audit-insets \
  --manifest <screenshot-manifest.json> \
  --strictness standard
```

Control-plane repos may delegate through their local wrapper, which forwards to this bundled script.

## Bug Video Evidence

Use this subflow when the user attaches or references a `.mov`, `.mp4`, or other screen recording that shows a bug in the current app. This is for existing-app bug evidence, not competitor/reference research; competitor walkthroughs with App Store context still route through `ios-app-forge`.

1. Run the bundled bug-video harvester to probe metadata, extract scene-change keyframes, build a contact sheet, and capture optional OCR text:
   - Command: `python3 scripts/bug_video_harvester.py --video <video-path> --output-dir <qa-output-dir> --language eng`.
   - If the screen recording contains spoken QA narration, extract audio (`ffmpeg -i <video> -vn -acodec pcm_s16le <qa-output-dir>/audio.wav`) and transcribe it locally (e.g., Whisper) or via an approved transcription API before mapping narration to frames.
2. Before editing code, inspect `<qa-output-dir>/contact_sheet.jpg`, `frames/`, `ocr/`, `metadata/bug_video_evidence.json`, and any transcript.
3. Build or refine a compact bug map:
   - observed screens and timestamps or frame ids;
   - spoken QA evidence from transcript segments when available;
   - visible defects;
   - likely owning SwiftUI boundaries;
   - suspected data/model/presentation cause when the video shows wrong content, grouping, or state;
   - concrete acceptance criteria for the fix.
4. Use the extracted frames and transcript-aligned notes as before-evidence in the normal Live Preview Correction Loop.
5. After the fix, reproduce the relevant flow in Simulator and capture still screenshots or a short recording in the same appearance/state. Verify light and dark appearances when the app supports both or when the bug video was recorded under a specific system appearance.

Minimum bug-video output:

- video path, extracted frame paths, contact sheet path, metadata JSON path, and transcript summary when available;
- bug list with visible evidence;
- spoken evidence when available;
- root-cause hypothesis tied to code boundaries;
- fix acceptance criteria;
- after evidence or a clear blocker.

## Release Rescue Evidence

When this skill is invoked from portfolio triage or release rescue, collect broken UI evidence before changing code and simulator screenshot evidence after the fix. A draft app cannot move from `DRAFT_BROKEN` to `DRAFT_RELEASE_CANDIDATE` on written claims alone.

Minimum release rescue output:

- affected screen or flow;
- visible defect and acceptance criteria;
- before screenshot, attached reference, or explicit reason a before capture was impossible;
- after simulator screenshot evidence for the fixed state;
- light and dark appearance result when the app supports both themes;
- deterministic checks and model visual audit result when screenshot evidence is available;
- next release skill or blocker.

## Live Preview Correction Loop

Use this sequence for focused UI defects:

1. Screenshot/reference.
   - For bug videos, use extracted keyframes/contact sheet/OCR as the reference.
2. Visible acceptance criteria.
3. Owning SwiftUI boundary.
4. Scoped patch.
5. Simulator screenshot evidence.
6. Written critique against the selected direction and generic-risk contract.
7. Improvement patch and second screenshot for key screens.
8. Deterministic checks (`scripts/design_lint_swiftui.sh` and `scripts/screenshot_static_qa.py`).
9. Model visual audit for hierarchy, distinctiveness, and reference mismatch.
10. Before/after notes.

## Toast And Transient Feedback

Use the contract-selected accessible feedback pattern for short, non-blocking validation and operation feedback. `ToastCenter`, `ToastBanner`, and a ComponentsKit snackbar are optional adapters. Any transient pattern must queue safely when needed, use semantic severity, respect safe areas, announce through VoiceOver, and support required actions. See `references/transient-feedback-pattern.md`.

Do not convert StoreKit pending/cancel/error states, permission prompts, destructive confirmations, or terminal failures that require recovery into toasts. Keep those as system alerts, confirmation dialogs, or dedicated error screens.

## Common Targets

- Overlapping controls or clipped content.
- Layout mismatch against a reference screenshot.
- Excessive height, padding, card size, or visual weight.
- Broken safe-area behavior.
- Onboarding hero images that start below the top safe area, crop awkwardly, or make text hard to read.
- Full-bleed media fixes that accidentally remove body/CTA horizontal insets.
- Pinned CTA/footer layouts that need compact content above them on current Pro-size iPhones.
- Bottom sheets, swipe rows, scroll handoff, and gesture conflicts.
- Text truncation, unreadable controls, and unstable dynamic content.
- Visual buttons whose full painted rectangle is not tappable; custom `.plain` SwiftUI buttons need an explicit `contentShape` over the padded label/container.
- UI state mismatch across loading, empty, free, Pro, error, and populated states.
- Paywall pricing/cadence prominence, legal/restore access, component-family consistency, and contract-selected close/navigation behavior.
- Settings or related screens that drift from their approved contract or show inconsistent monetization state.
- Settings blocks, cards, or grouped rows that blend into the screen background because light surfaces sit on light backgrounds or dark surfaces sit on dark backgrounds without enough color, material, or border contrast.
- Production editor/preview screens showing internal diagnostic labels such as confidence scores, raw render state, imported count service messages, or persistent save/export status text.
- High-frequency preview controls such as crop/trim sliders that synchronously re-render large images and make the app appear frozen.
- Transient save/import/export results rendered as body text instead of toast/alert feedback.
- Card systems that rely on white glow, white shadow, or bright borders to separate dark surfaces instead of using distinct semantic background tiers.

## Optional Onboarding Adapter

Use this example only when compatible with the onboarding `design_acceptance`; it is not a cross-app mandate:

1. Use a top hero/banner with an explicit aspect ratio and predictable crop or generated asset.
2. Let the hero extend from the top edge when the visual design calls for a full-bleed header.
3. Use a solid or theme-consistent background behind text when a decorative image reduces readability.
4. Keep title, subtitle, and benefit rows compact enough for the smallest supported current iPhone.
5. Pin the primary CTA with `safeAreaInset(edge: .bottom)` or the project's established footer pattern.
6. Verify the screen with at least one tall Pro-size simulator and one smaller supported iPhone when layout risk is high.
7. Verify light and dark appearances when the app supports both themes.

## Reference

Use `references/visual-qa-checklist.md` when the task requires a structured visual QA pass.
Use `references/ds-validation-contract.yaml` as the machine-readable DS validation contract.
Use `references/transient-feedback-pattern.md` when validation or operation feedback is part of the polish scope.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, run `scripts/screenshot_static_qa.py` (with `--design-lint` and `--audit-insets` when applicable), verify every `severity: required` item in `references/appforge-checklist.yaml`, and confirm all `evidence_files` exist before handing off to another skill. Continue only on `PASS`, or after recording an allowed exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
