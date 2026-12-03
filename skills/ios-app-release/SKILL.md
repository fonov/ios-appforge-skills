---
name: ios-app-release
description: Use when an iOS release intent is ambiguous between first App Store Connect setup and shipping a new version of an existing app, or for shared release diagnostics such as ITMS triage and Fastlane session refresh. Prefer ios-app-release-new-app or ios-app-release-new-version when the job is already clear.
---

# iOS App Release

## Overview

Router for AppForge iOS release work. Choose one specialized skill and hand off. Do not recreate App Store Connect page setup or version-bump automation here.

## Routing

1. Inspect whether App Store Connect already has an app record for the bundle id, and whether a live or previously submitted version exists.
2. Route by intent:
   - **First app / no ASC page / first release train** → `ios-app-release-new-app`
   - **Existing ASC app / new marketing version / What's New / attach new IAP** → `ios-app-release-new-version`
   - **Draft broken / rescue before either path** → run release rescue classification below, then route to the matching specialized skill or a repair skill
3. Shared diagnostics only (session refresh, ITMS triage, reading release state) may stay in this skill. Prefer the specialized skill when the user wants an upload or submit.

## Release Rescue Mode

Classify before external mutations:

- `DRAFT_BROKEN` → repair UI/features/paywall/metadata first (`ios-app-ui-polish`, build/QA skills, `ios-app-subscription-setup`)
- `DRAFT_RELEASE_CANDIDATE` → continue to `ios-app-release-new-app` or `ios-app-release-new-version`
- `BLOCKED` → report credential/ASC/legal blocker
- `WAITING_REVIEW` or `LIVE` → report status; for a new train use `ios-app-release-new-version`

## Shared Invariants

- Use `ASC_ADMIN_*` for App Store Connect API reads/writes; do not fall back to ordinary `ASC_API_KEY_*` or local Xcode Accounts.
- Always execute App Store Connect and TestFlight operations via the repository's Fastlane lanes (`fastlane ios release_version`, `fastlane ios beta`, `fastlane ios metadata`, `fastlane ios setup_internal_testflight`); never write or run ad-hoc manual `xcodebuild archive` / `xcrun altool` shell scripts by hand.
- Derive the next build number from App Store Connect, never from a local temp counter.
- Default release type is `AFTER_APPROVAL`. Do not press Submit for Review unless the user explicitly asked in the current turn.
- **Mandatory Legal & Support Site Invariants (Guideline 3.1.2 Prevention)**:
  1. Every app's support page (`https://yourdomain.com/support/<slug>`), Privacy Policy (`https://yourdomain.com/privacy`), and Terms of Use (`https://yourdomain.com/terms`) MUST be deployed and verified to return `HTTP 200` BEFORE uploading metadata to App Store Connect.
  2. Every `fastlane/metadata/<locale>/description.txt` for subscription apps MUST include both your real Privacy Policy URL and Terms of Use (EULA) URL alongside the full subscription pricing, free-trial, and auto-renewal disclosure in every localized description.
  3. Never invent or hardcode fake/unverified domains anywhere in metadata or Swift code (`PaywallView`, `SettingsView`). Only use your verified production domain.
- **Mandatory App Store Creative Assets & Launch Event Invariants**:
  1. Every app icon (`AppIcon-1024.png`) MUST be 100% full-bleed `1024x1024` edge-to-edge without outer white/gray margins or pre-baked inner squircle borders.
  2. Every app release MUST generate and upload via `fastlane/scripts/asc_creative_assets.rb` (when configured):
     - **Product Page Header (`PRODUCT_PAGE_HEADER_ASSET`)**: `fastlane/creative-assets/en-US/header_21x9_3840x1646.png` (`3840x1646`, 21:9 aspect ratio)
     - **App Store Search Results (`APP_STORE_SEARCH_RESULTS_ASSET`)**: `fastlane/creative-assets/en-US/search_results_3x2_3840x2560.png` (`3840x2560`, 3:2 aspect ratio)
  3. Every app launch or major update MUST create/update an **In-App Event (`PREMIERE` or `MAJOR_UPDATE`)** via `fastlane/scripts/asc_in_app_event.rb` (when configured) with `EVENT_CARD` (`1920x1080`, 16:9) and `EVENT_DETAILS_PAGE` (`1080x1920`, 9:16).
  4. For foldable `iPhone Duo` apps, the App Store `name.txt` MUST include `"Duo"` (`<= 30` chars) and `description.txt` MUST open with `"... — built for iPhone Duo."` and include a `"MADE FOR IPHONE DUO"` feature section.
- Before web-session-only actions, validate your existing `FASTLANE_SESSION` non-interactively first (for example via `Spaceship::TunesClient#load_session_from_env` + `fetch_olympus_session`); **never** call `Spaceship::Tunes.login` or `fastlane spaceauth` silently inside an automated agent turn because it triggers unsolicited Apple 2FA alerts. Ask the developer for explicit confirmation before refreshing an expired session, and never ask for an Apple ID password in chat.
- Shared procedures: `references/fastlane-production-baseline.md`, `references/release-checklist.md`, `references/internal-testflight-group-setup.md`.

## References

- Checklist contract: `references/appforge-checklist.yaml`
- New app: `ios-app-release-new-app` (`SKILL.md`)
- New version: `ios-app-release-new-version` (`SKILL.md`)

## Self-Verification Gate

After production work that stays on this router (diagnostics only), verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off. When work was handed to a specialized skill, that skill's gate applies instead.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
