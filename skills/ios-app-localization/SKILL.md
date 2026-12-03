---
name: ios-app-localization
description: Use when adding or updating iOS app locales, App Store metadata locales, Google Play metadata for companion Android/Fastlane deliverables, StoreKit subscription localizations, localized screenshots, or multi-market launch localization packs.
---

# iOS App Localization

## Overview

Use this skill to add or update a market localization across app UI, App Store metadata, Google Play metadata, StoreKit products, screenshots, and locale QA.

## Workflow

1. Discover the current localization shape: fallback language, supported locales, metadata folders, screenshot folders, string resource format, StoreKit configuration, build system, release lane, and any Android/Google Play Fastlane metadata tree.
2. Normalize user-provided locale names before writing files. Treat shorthand such as `zh-Simple`, `zh-Simplified`, `zh_CN`, or "Simplified Chinese" as App Store `zh-Hans`; ask only when the shorthand is ambiguous.
3. Confirm locale mapping across surfaces before writing files. Examples: App Store `ja`, iOS `ja.lproj`, StoreKit `ja_JP`, Google Play `ja_JP`; App Store `ko`, iOS `ko.lproj`, StoreKit `ko_KR`, Google Play `ko_KR`; App Store `pt-BR`, Google Play `pt_BR`; App Store `zh-Hans`, Google Play `zh_CN`; App Store `hi`, Google Play `hi_IN`.
4. When localizing an existing App Store Connect app, read the current App Store metadata locale set from Fastlane metadata, App Store Connect lanes, or Spaceship/API output and align app UI locales to every supported store locale unless the user narrows the target.
5. Audit visible app strings before translation:
   - Scan SwiftUI views, UIKit bridges, widgets, watch targets, paywall/settings/onboarding flows, alerts, accessibility labels, and preview-only strings that ship.
   - Move user-facing literals into `Localizable.strings` or the existing String Catalog pattern for every supported locale.
   - Preserve technical identifiers, diagnostic IDs, file names, parser tokens, and protocol strings as non-localized implementation values.
6. Add or update product copy:
   - App Store metadata: name, subtitle, keywords, promotional text, description, release notes, support/privacy URLs.
   - Google Play metadata when present: title, short description, full description, release notes, and locale-specific screenshot folders.
   - App UI strings: onboarding, core flows, settings, paywall, alerts, errors, feedback prompts, growth review prompt modal, notification permission copy, Home quick action labels, accessibility labels, subscription/legal copy.
   - StoreKit localizations for subscription group and products.
7. Prepare localized screenshots using the repository's `fastlane/screenshots/<locale>/` conventions and the Android metadata convention when present.
8. For P2 reusable app features, verify localized surfaces for `ios-app-growth-review-prompt`, `ios-app-local-notifications`, and `ios-app-home-quick-actions` when those skills are in scope.
9. For generated localized screenshots, preserve the approved base screenshots exactly except localized marketing text. Generate one sample per locale first when the user asks for review before batch generation.
10. If using external image generation/editing from local screenshots, explicitly surface that the base screenshot will be uploaded to the image API and wait for approval when the runtime requires it. Do not work around a denied upload; provide metadata and prompt files as the offline fallback.
11. Validate locale coverage, metadata limits, StoreKit localization entries, screenshot dimensions, App Preview caption coverage, build output, and release readiness.

## Quality Bar

- Native market copy beats literal translation.
- The source/fallback language remains stable.
- Brand names, model names, file paths, diagnostic event IDs, parser tokens, and protocol strings stay consistent.
- Legal and subscription copy matches StoreKit and App Store metadata.
- App Store and Google Play copy can differ to fit platform limits, but claims, prices, trial terms, and privacy statements must stay aligned.
- Generated screenshots must keep the original UI/device mockup intact unless the user asks to redesign the screenshots.
- Locale QA reports screenshot or device-capture gaps as concrete release items.
- Fallback English copy should remain polished and natural; Japanese and Korean copy should read like native concise app UI when those markets are enabled.

## Validation

- Check App Store metadata limits for every locale before upload.
- Check Google Play title, short description, and full description limits when Android metadata is present.
- Confirm locale folders match Fastlane's expected locale codes.
- Confirm every supported App Store locale has matching app UI string coverage or a recorded fallback decision.
- Run a source scan for newly introduced user-facing literals in Swift, SwiftUI, widget, watch, and extension targets.
- Confirm each screenshot is the expected size, RGB/sRGB where required, and has no alpha if the target upload lane rejects alpha.
- Run the repository's metadata validation lane before upload when one exists.

## AppForge Control Plane Requirements

- Treat localization as an explicit AppForge stage when app status artifacts exist.
- Update localization status for UI strings, App Store metadata, StoreKit products, and screenshots.
- Produce a localization report and update `docs/stage_status.yaml` with gate verdict, blockers, and next action.
- Keep machine-readable status in repository artifacts. Summarize the outcome, verification, blocker, and next action in normal prose.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml`, verify localization key/placeholder parity and `plutil -lint` pass, and confirm all `evidence_files` exist before handing off. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
