---
name: ios-app-release-new-app
description: Use when creating the first App Store Connect page for an iOS app and preparing or submitting its first release, including metadata, screenshots, privacy, pricing, and first-subscription attachment. Do not use for shipping a new version of an app that already has an ASC record.
---

# iOS App Release New App

## Overview

First-time App Store Connect setup and first release train. Creates or finds the ASC app shell, applies page defaults, uploads metadata/screenshots, prepares subscriptions, and optionally submits for review when the user explicitly asks.

For a later marketing version of an existing app, use `ios-app-release-new-version` instead.

## Workflow

1. Inspect bundle id, scheme, Fastlane lanes, StoreKit products, and whether ASC already has the app. If the app already exists with a prior version train, stop and switch to `ios-app-release-new-version`.
2. Ensure production Fastlane baseline lanes exist. Shared baseline: `ios-app-release` (`references/fastlane-production-baseline.md`).
3. Create or find the ASC shell via `create_or_find_app` / `create_app_shell` Fastlane lane. Prefer `ASC_ADMIN_*`; fall back to `produce(skip_devcenter: true)` only after non-interactive `FASTLANE_SESSION` preflight. Write `build/appstore/app_shell_created.json`.
4. Apply submission-safe page defaults (below). Read back Vision Pro compatible-app availability as disabled for iPhone-only apps.
5. Prepare metadata under `fastlane/metadata/<locale>/`, screenshots under `fastlane/screenshots/<locale>/`, review notes, privacy, age rating, content rights, category, legal/support URLs.
6. **Mandatory metadata upload**: run `upload_metadata` / `create_app_page` / `prepare_app_store_release_draft` so every local `fastlane/metadata/<locale>` appears as an ASC App Info + version localization before binary submit. In-app `.lproj` translations alone do not create App Store storefront locales. Abort if ASC locale coverage is incomplete.
7. **Mandatory Legal & Support Site HTTP 200 Gate**: Deploy the app's support/legal pages and verify `HTTP 200` for your configured Privacy Policy, Terms of Use, and Support URLs BEFORE uploading metadata.
8. For subscription apps, run `ios-app-subscription-setup` readiness and attach the first subscription with `attach_first_subscription_to_app_version` (session-backed) before handing Submit to the user.
9. Derive the next build from ASC, archive, upload TestFlight when requested, set up the internal tester group, and prove `fastlane/internal-testflight-summary.json`.
10. Configure release type `AFTER_APPROVAL`. Submit only after metadata locale coverage is proven. Do not call `submit_for_review` unless the user explicitly asked in this turn.
11. Write `docs/release_readiness_report.md` and summarize version, build, state, release type, locale count, and remaining manual actions.

## Submission-Safe App Store Connect Defaults

- iOS-only page. Disable Apple Vision Pro compatible-app availability for iPhone-only apps and read it back. Use session-backed Iris `v1/apps/%{app_id}/iosAppToAppStoreOnVisionOsOptInSetting` when the public API omits the toggle.
- iPhone-only portrait unless the user requested another shape. If a prior live version was universal/iPad, keep that family for updates (ITMS 90101).
- All countries/territories. Free app + subscriptions via `ios-app-subscription-setup`, or paid-upfront with Paid Apps Agreement proven.
- Prefer `appPriceSchedules` for pricing; avoid deprecated `price_tier`.
- Privacy published (`DATA_NOT_COLLECTED` only when truly local-only). Full age-rating fields. Export compliance and content rights set and read back.
- Legal URLs: use your verified production domain (`https://yourdomain.com/privacy`, `https://yourdomain.com/terms`, support `https://yourdomain.com/support/<slug>`, email `support@yourdomain.com`). Never invent fake or placeholder domains.
- Descriptions (`fastlane/metadata/<locale>/description.txt` in EVERY locale): marketing-first; when subscriptions exist, MUST include subscription pricing/trial/auto-renewal disclosure AND functional clickable links to your Privacy Policy, Terms of Use (EULA), and Support URLs (Guideline 3.1.2).
- Reviewer defaults from `ios-app-build` (`references/fastlane-defaults/`), updated with your real developer contact info.
- Screenshot upload: hard-delete existing ASC sets before `deliver(overwrite_screenshots: true)`; prove unique `APP_IPHONE_65` checksums.
- **Product Page Header, Search Results Banner & Launch In-App Event**:
  - Generate and upload `fastlane/creative-assets/en-US/header_21x9_3840x1646.png` (`3840x1646`, `PRODUCT_PAGE_HEADER_ASSET`) and `fastlane/creative-assets/en-US/search_results_3x2_3840x2560.png` (`3840x2560`, `APP_STORE_SEARCH_RESULTS_ASSET`) via `fastlane ios upload_creative_assets` (`fastlane/scripts/asc_creative_assets.rb`).
  - Generate and upload a Launch `PREMIERE` In-App Event (`fastlane/in-app-events/launch_premiere.json` with `event_card_1920x1080.png` and `event_details_1080x1920.png`) via `fastlane ios sync_in_app_event` (`fastlane/scripts/asc_in_app_event.rb`).
  - Ensure `AppIcon-1024.png` is 100% edge-to-edge full-bleed with zero outer border or pre-baked squircle rim.

## Add For Review Gate

Before calling the version ready to submit, prove from ASC read-back: content rights, pricing, Vision Pro off (iPhone-only), privacy, age rating, category, URLs, selected build, screenshots, **full metadata locale coverage vs `fastlane/metadata/*`**, and first-subscription attachment when required.

## Shared References

- `ios-app-release` (`references/fastlane-production-baseline.md`)
- `ios-app-release` (`references/release-checklist.md`)
- `ios-app-release` (`references/internal-testflight-group-setup.md`)
- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist (and legal URLs return HTTP 200) before handing off. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
