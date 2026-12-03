---
name: ios-app-release-new-version
description: Use when shipping a new App Store marketing version for an existing iOS app already in App Store Connect, including version bump, smoke tests, binary upload, What's New, new subscription/IAP attachment, and review submit with AFTER_APPROVAL. Do not use for first-time ASC page creation.
---

# iOS App Release New Version

## Overview

Automated version release for an app that already has an App Store Connect record. Does **not** reconfigure the ASC page: leave privacy, age rating, category, Vision Pro availability, app price, territories, and screenshots alone unless the user explicitly asks to change one of them.

Default release type is automatic after Apple approval (`AFTER_APPROVAL`), not phased rollout.

## Required Fastlane Lane

Ensure the app repo exposes `release_version` (or an equivalent documented alias) that:

1. Reads current ASC versions and the latest build for the app. Next build = latest ASC build + 1 (not a local temp counter).
2. Aborts if another version is `WAITING_FOR_REVIEW` or `IN_REVIEW` (Apple allows one review train).
3. Sets the requested marketing version on all app/extension targets, runs smoke tests, then archives. Test failure stops the lane.
4. Uploads the binary. Creates the ASC app version if missing.
5. **Mandatory metadata sync**: upload the full `fastlane/metadata/<locale>/` tree (name, subtitle, description, keywords, URLs, promotional text, What's New) before submit. Do not treat metadata as optional or What's-New-only. In-app `.lproj` strings do not create App Store storefront locales.
6. After metadata upload, prove ASC version localizations cover every local metadata locale (except known unsupported folders such as `fil`). Abort submit on missing locales.
7. Selects the build, sets export compliance, sets `releaseType=AFTER_APPROVAL`. Screenshots stay untouched unless the user explicitly asks to replace them.
8. Reads subscription/IAP state. Before releasing a paywall/special-offer `product_id`, verify every active product referenced by app code or remote config is either already `APPROVED` or ready (with its retention message linked if configured) in `PREPARE_FOR_SUBMISSION` / `READY_TO_SUBMIT` so `release_version` bundles its `subscriptionVersion` via `POST /v1/reviewSubmissionItems` into the **same `reviewSubmission`** alongside `appStoreVersion`. Never call legacy `POST /v1/subscriptionSubmissions` during `configure` (it puts the subscription into a separate `WAITING_FOR_REVIEW` queue and triggers `409` on unified `reviewSubmissionItems`), do **not** add subscription-review requests in `appStoreReviewDetail` notes, never duplicate an already-submitted product, and **never** blindly cancel an unrelated open `reviewSubmission` (such as an independent Custom Product Pages submission in `WAITING_FOR_REVIEW`).
9. Submits for review **only** when `SUBMIT_FOR_REVIEW=1` AND the user has explicitly instructed to submit in the current turn — never auto-submit without explicit approval. After submit, read back version, build, state, release type, locale count, attached subscription items, and What's New.

## Workflow

1. Confirm ASC already has the app. If not, switch to `ios-app-release-new-app`.
2. Confirm marketing version and full metadata locales are prepared under `fastlane/metadata/*/` (not only `release_notes.txt`).
3. Run smoke via the repo's test lane (AppForge apps: prefer `bundle exec fastlane ios tests` or the documented equivalent). Do not weaken render/speech/timeline tests.
4. Run `bundle exec fastlane ios release_version` with `ASC_VERSION_STRING`, optional `SUBMIT_FOR_REVIEW`, and `ASC_ADMIN_*` credentials. The release path must sync metadata to ASC and fail closed if storefront locales are incomplete. Never write or run ad-hoc manual `xcodebuild archive` / `xcrun altool` shell scripts by hand; if `Fastfile` needs adjustment (such as syncing `build/DerivedData/SourcePackages` after `tuist generate` or accepting `ASC_BUILD_NUMBER`), update `fastlane/Fastfile` and run the lane.
5. For session-backed steps (first-subscription attach / Iris), preflight non-interactively using `Spaceship::TunesClient#load_session_from_env` + `fetch_olympus_session` (never invoke `Spaceship::Tunes.login` or `fastlane spaceauth` silently inside an agent turn). If the session is expired (`FASTLANE_SESSION_REFRESH_REQUIRED`), ask the developer for explicit confirmation before refreshing interactively.
6. Update `docs/release_readiness_report.md` with version, build, state, release type, attached products, and remaining manual actions.
7. Summarize the outcome. Do not claim submitted while ASC still shows a draft or missing selected build.
8. **Post-Task Non-Blocking Background TestFlight Delivery (`beta_bg`)**: For routine post-feature or post-fix TestFlight builds (where App Store Review submission is not requested), use `./Scripts/background_testflight.sh` (`fastlane ios beta_bg`) to auto-bump `CURRENT_PROJECT_VERSION` and upload to TestFlight in a detached background process (`nohup ... &`) without blocking the final response.

## Subscriptions And IAP

- Bundle new subsequent subscriptions into the **same `reviewSubmission`** as the app version (`POST /v1/reviewSubmissionItems` referencing `subscriptionVersion` while still in `PREPARE_FOR_SUBMISSION` / `READY_TO_SUBMIT`), after linking retention messages when configured.
- Do **not** fire deprecated standalone `POST /v1/subscriptionSubmissions` during `configure` or `setup_subscriptions`: splitting them into a separate queue allows the app version to pass review ahead of the subscription and blocks unified `reviewSubmissionItems` attachment with `409`.
- First-ever subscription on an app still needs the session-backed attachment flow (`submitWithNextAppStoreVersion=true`) from `ios-app-subscription-setup` alongside the first app version.
- Do **not** write manual subscription-approval notes into `appStoreReviewDetail` notes (they have no effect). Skip products already `WAITING_FOR_REVIEW` or `APPROVED`, and never cancel unrelated pending `reviewSubmissions` (e.g., Custom Product Pages) when preparing an app version release.

## Shared References

- `ios-app-release` (`references/fastlane-production-baseline.md`)
- `ios-app-release` (`references/release-checklist.md`)
- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
