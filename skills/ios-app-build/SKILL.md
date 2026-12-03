---
name: ios-app-build
description: Use when building or adapting a production-ready SwiftUI iOS app from an approved AppForge v5 unified app contract and selected visual direction.
---

# iOS App Build

## Overview

Build the production iOS app from the approved AppForge v5 unified contract and authoritative app-specific visual direction. This skill owns implementation, project structure, core flows, conditional StoreKit/paywall work, metadata, milestone preview checkpoints, Golden Path readiness, and rigorous verification.

For new AppForge v5 apps, do not require or generate legacy prepare files. If `schema_version` is not 5, stop strict work with `MIGRATION_REQUIRED`; do not silently translate legacy visual fields.

## Required Inputs

- `docs/app_blueprint.md`
- `docs/app_blueprint_contract.yaml`
- `docs/app_manifest.yaml`, generated from the blueprint contract.
- `docs/golden_path.yaml`
- `docs/theme-tokens.json`
- Design artifact, export, Figma/Stitch URL, screenshots, or detailed screen description.
- App name, app slug, supported locales, support/legal values, and Team ID when the blueprint overrides defaults.
- Canonical App Store review metadata seed (`references/fastlane-defaults/*`) when dossier-level overrides are missing.

## Workflow

The approved contract is the visual and interaction authority. Before product-screen SwiftUI, require completed visual research, three distinct directions, explicit selected-direction approval, and blueprint approval. Read `design.ui_kit.strategy` before adding dependencies: `native`, `custom`, and `existing` use app-owned seams; only explicit `componentskit` may add ComponentsKit, its installer, wrappers, and package dependency. Native controls and custom layouts need no exception marker when they implement the contract.

Approved user decisions and references control screen topology, navigation sequence, density, spacing relationships, motion, and component language. Reusable layouts are examples only. Never replace an approved design with a generic AppForge baseline. Accessibility, platform safety, truthful StoreKit data, state correctness, and release gates still apply.

1. Inspect `docs/app_blueprint_contract.yaml`, `docs/app_manifest.yaml`, `docs/golden_path.yaml`, `docs/theme-tokens.json`, localization scope, and design artifacts.
2. Inspect existing repo structure when adapting a project: Tuist files, modules, tests, docs, Fastlane, StoreKit config, assets, and app resources.
3. Confirm the implementation map: modules, screens, services, persistence, subscriptions, settings, dev tools, review flow, metadata, and verification.
4. Implement in small verified slices:
   - Tuist/project skeleton.
   - Repository instructions: create `AGENTS.md` at the repo root for every new app repository. If the project uses localization, the file must state that every new user-facing string must be added to every supported locale before the change is complete.
   - Do not ship functional stubs. If the platform API, local persistence, or deterministic demo state can be implemented in this run, build it. If not, mark the feature as blocked or `Needs decision` in AppForge artifacts instead of presenting it as done.
   - Core models, services, persistence, and app preferences.
   - Generate `docs/theme-tokens.json` and SwiftUI semantic theme tokens from `design.palette`; implement typography, spacing, surface, motion, and component recipes without inventing a cross-app look.
   - App-owned UI-kit components selected by `design.ui_kit.strategy`; do not add unsupported dependencies or create a global visual component layer.
   - Implement every screen's `design_acceptance`, including hierarchy, permitted roles, states, interactions, routes, accessibility IDs, safe-area/overflow behavior, and visual evidence.
   - Apply `mobile-ui-craft` for tactile press feedback, interruptible state transitions, choreography, and 1:1 gestures within the approved design contract.
   - Swift Charts surfaces for repeated numeric, trend, score, usage, timer, tracker, finance, health, or history data unless the product handoff explicitly excludes charts.
   - StoreKit/subscriptions and `ios-app-paywall-screen` paywall only when `monetization.storekit_required` or `monetization.paywall_required` is true.
   - App Store Connect subscription setup using `ios-app-subscription-setup` only when the blueprint mode is `freemium_subscription`.
   - Monetization gating exactly from `monetization.mode`; `paid_upfront` apps must not show paywall, restore, manage subscription, free trial, fake Pro unlock, or subscription status UI.
   - Onboarding using `ios-app-onboarding-screen` only when present in the contract; its topology is contract-driven.
   - Settings, Profile, Support, About, and Paywall placement exactly as declared; no fixed settings order or subscription-card-first requirement.
   - Review/feedback flow.
   - Growth review prompt using `ios-app-growth-review-prompt` when meaningful actions exist.
   - Local notifications using `ios-app-local-notifications` when recurrence, reminders, or return loops are in scope.
   - Home Screen quick actions using `ios-app-home-quick-actions` for production apps unless the product context says they are not useful.
   - Fastlane metadata files and release-ready project configuration.
   - Localization resources using `ios-app-localization` during build when the prep handoff names more than one locale or the repo already ships localized apps.
   - Deterministic placeholder icon/images are acceptable before TestFlight and are warnings, not blockers.
   - Do not generate final App Store screenshots during default build. Final screenshots are user-owned under `fastlane/screenshots` and validated before App Store release.
   - Focused tests or smoke checks that match the implementation risk.
5. When the approved design source changes, update the v5 contract and obtain approval before implementation or asset prompts:
   - Record approved references and decisions in top-level `design` and the affected `design_acceptance` blocks; do not revive a parallel app-theme brief.
   - Regenerate and check semantic light/dark palette tokens before treating the UI as stable.
   - Regenerate and reinstall the app icon after final theme, paywall, screen order, or App Store positioning changes when the icon depends on that visual direction.
   - Regenerate screenshot prompt docs after final theme, paywall, screen order, or App Store positioning changes.
6. Seed Fastlane App Store metadata defaults before release preparation:
   - Ensure Fastlane-capable repos include a root `Gemfile` with `gem "fastlane"` so release and App Review commands can run through `bundle exec fastlane`. Use plain `fastlane` only as a fallback for older repos that lack a Gemfile.
   - Treat this skill's `references/fastlane-defaults/` files as the template source for reviewer contact defaults and copyright. Project scaffolding and release repair work must populate real project contact values instead of leaving generic placeholders unconfigured.
   - Ensure `fastlane/metadata/en-US/*` exists from dossier values.
   - Ensure canonical review/copyright files exist:
     - `fastlane/metadata/review_information/first_name.txt`
     - `fastlane/metadata/review_information/last_name.txt`
     - `fastlane/metadata/review_information/email_address.txt`
     - `fastlane/metadata/review_information/phone_number.txt`
     - `fastlane/metadata/review_information/demo_user.txt`
     - `fastlane/metadata/review_information/demo_password.txt`
     - `fastlane/metadata/review_information/notes.txt`
     - `fastlane/metadata/copyright.txt`
   - If a value is missing in the repo, copy it from `references/fastlane-defaults` in this skill:
     - `references/fastlane-defaults/review_information/*`
     - `references/fastlane-defaults/copyright.txt`
   - Keep dossier-specific files as source of truth for app-specific reviewer notes, but use the canonical contact defaults unless the user explicitly overrides them.
   - Suggested implementation:
     - `mkdir -p fastlane/metadata/review_information`
     - `cp -n "$(dirname "$0")/../references/fastlane-defaults/review_information/"*.txt fastlane/metadata/review_information/`
     - `cp -n "$(dirname "$0")/../references/fastlane-defaults/copyright.txt" fastlane/metadata/`
7. Run preview checkpoints at meaningful milestones: first launch, core success flow, paywall/subscription flow, settings/legal flow, and screenshot candidate screens.
   - For every key screen, critique the first simulator capture, improve it, and capture a second iteration. The first compiling UI is not final.
   - Run deterministic UI checks from `ios-app-ui-polish` (`design_lint_swiftui.sh` and `screenshot_static_qa.py`) and audit key screens for generic Form/card/default-button patterns; iterate if clustered generic patterns violate the selected contract.
   - For onboarding, paywall, and settings milestones, include light and dark appearance checks when the app supports both themes.
   - For screenshot candidate screens, prefer per-screen relaunch with launch arguments over tap-heavy UI navigation when speed and stability matter.
   - Capture light and dark variants in parallel on separate simulator destinations when practical, then run deterministic screenshot checks before model visual audit.
   - If the user asks to build for a simulator, complete the runnable simulator loop: build, install on the active booted simulator, launch, and report the simulator/device.
   - Run `ui-break-test` (`#if DEBUG`-only extreme strings, RTL/BiDi, overflow, and 99% boundary states) on screens with cards, lists, headers, or localized multi-line metadata.
8. Use a bounded build-fix loop when project generation, build, or tests fail:
   - Extract actionable compiler lines with file path, line number, symbol, and diagnostic.
   - Inspect only the files that own those diagnostics.
   - Patch the smallest coherent fix.
   - Re-run the same command and record the result.
   - Stop after three unsuccessful fix attempts with the remaining diagnostics and next action.
9. Check for duplicate or case-conflicting paths before final verification when files were generated or renamed.
10. For localized apps, use `ios-app-localization` as an integrated build subflow. Run a key-parity check across every supported `Localizable.strings` file, verify placeholder parity for format strings such as `%@`, lint each file with `plutil -lint`, and source-scan for shipped Swift/SwiftUI literals that key parity cannot catch. Do not leave newly added user-facing strings in only one locale, and never allow a raw fallback key such as `paywall.price_cadence` to reach UI or screenshots.
11. Build real user flows where the dossier and design are clear. Do not leave functional stubs behind; mark unclear UI, blocked platform behavior, or unresolved business areas as blockers or `Needs decision` in the final report.
12. Run the repository's appropriate build/test checks and report exact results.
13. **Post-Task Non-Blocking Background TestFlight Delivery**: When the repository has an App Store Connect app and exposes `./Scripts/background_testflight.sh` or `fastlane ios beta_bg`, launch it in a detached background process (`nohup ... &`) immediately after code/resource changes and passing smoke tests. Never wait for or poll the TestFlight archive/upload before returning your final response to the user.

## App Store Asset Readiness

Prepare only the build-side asset baseline during default v5 build:

- App icon: deterministic placeholder before TestFlight is acceptable and non-blocking.
- In-app images: deterministic vector placeholders before TestFlight are acceptable and non-blocking.
- Final App Store screenshots: user-owned and not generated by default. Validate them later under `fastlane/screenshots/<locale>/` before App Store release.
- Generate prompt packs or final screenshots only when the user explicitly requests that release-asset workflow.

## Build Artifact Report

Finish with a compact build artifact report:

- App/project identity: app name, slug, bundle id, scheme, Team ID when available.
- Implemented milestones and skipped or deferred milestones.
- Build/test commands and results.
- Preview checkpoints and simulator evidence when captured.
- Build-fix loop status and remaining diagnostics.
- Duplicate/case-conflicting path check status.
- App Store asset status: placeholder warnings, user-owned screenshot state, and whether any explicit release-asset workflow was requested.
- Paywall status, subscription setup status, generated icon path, AppIcon asset insertion status, and release handoff status for `ios-app-release`.
- Growth review prompt status, local notification status, Home quick action status, App Preview automation readiness when videos are in scope, missing preview accessibility identifiers, and next release asset action.

## Standard Project Identity Defaults

Use these defaults for new apps when the dossier leaves them open:

- Supported devices/orientation: iPhone-only, portrait-only. Do not add iPad support, universal app destinations, landscape, or upside-down orientations unless the dossier or user explicitly requires it.
- Privacy Policy URL: `https://yourdomain.com/privacy`
- Terms of Use URL: `https://yourdomain.com/terms`
- App Store support URL: `https://yourdomain.com/`
- Support email: `support@yourdomain.com`
- Bundle prefix: `com.example.<appslug>`
- Main app bundle id: `com.example.<appslug>.app`
- Development Team ID: read from `TUIST_DEVELOPMENT_TEAM` or `Tuist/DevelopmentTeam`
- Weekly subscription product id: `com.example.<appslug>.weekly`

## Fastlane Metadata Defaults

Default metadata seeds are stored in:

- `references/fastlane-defaults/review_information/`
- `references/fastlane-defaults/copyright.txt`

Use them from scaffold, build, and release repair when the dossier doesn't provide explicit values (and replace placeholders with real developer details before release). Required Fastlane reviewer fields should never be omitted:
- `review_information/first_name.txt`: `<YOUR_FIRST_NAME>` (default placeholder `Jane`)
- `review_information/last_name.txt`: `<YOUR_LAST_NAME>` (default placeholder `Doe`)
- `review_information/email_address.txt`: `review@yourdomain.com`
- `review_information/phone_number.txt`: `+15550100199`
- `review_information/demo_user.txt`: blank
- `review_information/demo_password.txt`: blank
- `review_information/notes.txt`
- `copyright.txt`: `2026 <YOUR_NAME_OR_COMPANY>`

The default `notes.txt` must stay generic and must not contain a real app's product id, feature limits, or permissions. Each app repo owns its final reviewer notes.

## App Store Screenshots

For AppForge v5, final App Store screenshots are user-owned release assets. Default root:

```text
fastlane/screenshots/<locale>/screen_NN.png
```

Do not use `fastlane/app-store-artwork` as the default source of truth. Fastlane may still stage disposable upload output under `fastlane/build/`.

## Reference Loading

- Checklist contract: `references/appforge-checklist.yaml`

- Use `references/ios-project-structure.md` for module structure.
- Use `references/tuist-fastlane-checklist.md` for Tuist, Info.plist, StoreKit, Fastlane, metadata, and signing.
- Use `references/onboarding-paywall-settings-patterns.md` for app shell, onboarding, paywall, and review flow.
- Use `references/dev-tools-checklist.md` for debug/dev tools.

## Expected App Baseline

- SwiftUI app, iOS 17+, iPhone-only, portrait-only by default.
- Tuist-generated project.
- Repo-root `AGENTS.md` with the all-locales localization rule whenever localization exists.
- Modules follow product boundaries. Reuse engineering modules such as `Core` or `Subscriptions`; do not predeclare a global `SharedUI` visual library or screens absent from the contract.
- App shell topology comes from the route and screen contracts; onboarding, paywall, and settings are conditional.
- StoreKit 2 subscription support with restore, legal links, entitlement state, and feature gates.
- Settings screen implemented through `ios-app-settings-screen`.
- Growth review prompt implemented through `ios-app-growth-review-prompt` when meaningful actions exist.
- Local notifications implemented through `ios-app-local-notifications` when reminder/return loops are in scope.
- Home Screen quick actions implemented through `ios-app-home-quick-actions` unless explicitly not applicable.
- Dev/debug tooling available in development builds.
- Fastlane metadata files prepared for `ios-app-release`.
- App icon generated and installed from current product/design/UI context.
- App Store screenshot prompt docs prepared from current product/design/UI context.
- Preview checkpoints and build artifact report prepared from the milestone checklist.
- Approved schema v5 design contract, selected direction, app-owned UI kit, and compiled semantic tokens, with obsolete visual handoffs removed or superseded.
- Contract-selected accessible transient feedback for brief non-blocking validation and operation messages, following `references/transient-feedback-pattern.md` only as an adapter example.

## Transient Feedback Scaffold Default

Reuse transient-feedback queueing, accessibility announcements, and state semantics as engineering behavior. Its visual presentation must be defined by the app contract; do not scaffold one cross-product toast appearance. Keep StoreKit pending/cancel/error states, permission prompts, destructive confirmations, and terminal recovery failures in platform-coherent blocking or dedicated states.

## Integrated Build Subflows

Use these subflows during production app build:

- `ios-app-paywall-screen`: production StoreKit-backed paywall UI, restore/legal links, trial copy, and dedicated paywall presentation.
- `ios-app-onboarding-screen`: contract-driven first-run flow with required state, navigation, safe-area, and accessibility verification.
- `ios-app-localization`: integrated UI, StoreKit, metadata, screenshot, and source-scan localization checks during build when multiple locales are in scope; standalone later for market expansion.
- `ios-app-subscription-setup`: Fastlane lane, App Store Connect subscription metadata, subscription review note, review screenshot path, local StoreKit alignment, and setup verification.
- `ios-app-settings-screen`: contract-driven Settings/Profile/Support/About structure with truthful monetization state, applicable support/legal/permission behavior, debug gating, and accessibility.
- `ios-app-growth-review-prompt`: cooldown-gated StoreKit review prompt, custom pre-review modal, support/feedback fallback, localized copy, and dev trigger.
- `ios-app-local-notifications`: local notification permission timing, recurring reminders, localized notification copy, cancellation/reschedule behavior, and Development Menu test hooks.
- `ios-app-home-quick-actions`: localized Home Screen quick actions, app launch routing, primary/feedback/retention actions, and fallback behavior when app state is not ready.
- `ios-app-icon`: final icon prompt, `imagegen` generation, workspace asset save, AppIcon catalog insertion, and icon validation.
- `ios-app-screenshot-prompts`: localized App Store screenshot prompt pack from real UI screens, screen order, ASO positioning, and current claims.
External App Store Connect mutations run only when valid credentials are available and the user has asked for setup or release actions in the current session. Otherwise prepare the lanes, metadata, screenshots, and manifest so `ios-app-release` can complete the external step.

## Final Response

Include what was built, paywall/subscription status, settings screen status, generated icon path and AppIcon insertion status, App Store asset prompt docs prepared, build artifact report, changed files, verification commands/results, placeholders or `Needs decision` items, and the next release step when relevant.

After a completed app task, run the repository's build/test suite and capture changed-screen evidence before reporting completion; if the repository configures a background TestFlight lane (`./Scripts/background_testflight.sh` or `fastlane ios beta_bg`), trigger it without blocking the response.

## AppForge Control Plane Requirements

- Do not begin production implementation unless the blueprint is user-approved and status artifacts (`docs/app_manifest.yaml`, `docs/stage_status.yaml`) show the app is ready, or the user explicitly approves bypassing that gate.
- Read `docs/app_manifest.yaml`, `docs/stage_status.yaml`, and the implementation handoff before changing app code when they exist.
- Update `docs/stage_status.yaml`, create a run report, update `docs/feature_matrix.yaml` when features changed, and audit scope and feature completeness against the blueprint after implementation slices.
- Keep machine-readable status in repository artifacts. Summarize the outcome, verification, blocker, and next action in normal prose.

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml`, confirm all `evidence_files` exist, and ensure unit/UI/Golden Path tests and deterministic UI checks pass before handing off to another skill. Continue only on pass, or after recording a structured `BYPASSED`/`USER_OWNED` exception allowed by this skill's checklist contract.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
