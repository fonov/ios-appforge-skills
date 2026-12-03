---
name: ios-app-subscription-setup
description: Use when an iOS app needs App Store Connect auto-renewable subscription automation, Fastlane subscription lanes, StoreKit product setup, price/trial defaults, subscription availability, review notes, review screenshots, or verification of subscription metadata.
---

# iOS App Subscription Setup

## Overview

Set up a repeatable Fastlane CLI workflow for App Store Connect auto-renewable subscriptions. Use this as a reusable subflow from `ios-app-build` for subscription lanes/metadata/local alignment and from `ios-app-release` for App Store Connect subscription verification before TestFlight or App Store submission.

This skill is not applicable to `paid_upfront` apps. Paid-upfront products use App Store app-level pricing and must prove price/readback during release, but they must not create StoreKit subscription products, paywall screens, subscription review screenshots, or subscription metadata disclosures.

The monetization contract decides entitlement semantics. Do not infer a global Pro unlock from a product or model whose name contains `Pro`. Credit-based apps may expose every model to any user with sufficient credits. Support paid introductory offers (`PAY_AS_YOU_GO` or `PAY_UP_FRONT`) when explicitly configured; do not replace them with the default free trial. SALE badges and crossed-out regular prices must render only from real StoreKit eligibility and localized offer data.

## Defaults

Unless the app dossier or user explicitly says otherwise:

- Product: weekly auto-renewable subscription.
- Price: `$9.99/week`, using `USA` as the base territory.
- Introductory offer: `3-day` free trial, one period.
- Availability: all current App Store territories, plus `availableInNewTerritories=true`.
- Auth: App Store Connect API key env vars, preferring admin keys for mutation lanes:
  - `ASC_ADMIN_API_KEY_ID`
  - `ASC_ADMIN_ISSUER_ID`
  - `ASC_ADMIN_API_KEY_PATH`
  - fallback to `ASC_API_KEY_ID`, `ASC_ISSUER_ID`, `ASC_API_KEY_PATH`

## Workflow

1. Inspect the project:
   - `fastlane/Fastfile`, `fastlane/Appfile`, `fastlane/Deliverfile`
   - `fastlane/metadata/**`
   - StoreKit config, product ids, paywall copy, app bundle id
   - existing App Store Connect app and subscription state
2. Add or update a `fastlane ios setup_subscription` lane.
3. The lane must be idempotent and API-key based.
4. The lane must create or update:
   - subscription group
   - subscription product
   - subscription group localization
   - subscription localization with non-empty description, max 55 chars
   - app availability for all territories
   - subscription availability for all territories
   - subscription prices from the base territory price point and equalizations
   - introductory free trial offers for all territories
   - subscription `reviewNote`
   - subscription App Store review screenshot
   - subscription retention message (win-back / cancel flow) when the repository defines retention setup (e.g. adding the new `product_id` to `PRODUCT_IDS` in `fastlane/scripts/setup_retention_message.rb` and linking it)
   - subscription review submission readiness
5. Run the lane and verify App Store Connect state through API reads.
6. Update local docs and StoreKit config so local testing matches App Store Connect.
7. Report subscription group/product status, product id, trial/price, review note, review screenshot, Fastlane lane status, and verification result.

## Build And Release Integration

- From `ios-app-build`, prepare or update the `setup_subscription` lane, StoreKit config, review note, review screenshot path, and local documentation after product ids and paywall copy are stable.
- From `ios-app-release`, verify or run subscription setup before TestFlight or App Store submit when subscription metadata is missing or incomplete.
- For first subscriptions, prepare the subscription to `READY_TO_SUBMIT`, then add or run `attach_first_subscription_to_app_version` while the app version is editable. This lane must use `FASTLANE_USER` and a valid `FASTLANE_SESSION` because the observed working path is a private App Store Connect web endpoint, not the public API-key endpoint. Validate the existing session non-interactively first (`Spaceship::TunesClient#load_session_from_env` + `fetch_olympus_session` — never invoke `Spaceship::Tunes.login` or `fastlane spaceauth` silently inside an agent turn); if `FASTLANE_SESSION_REFRESH_REQUIRED` is returned, ask the developer for explicit confirmation before refreshing interactively.
- For subsequent subscriptions, prefer Apple's unified Review Submissions workflow (`POST /v1/reviewSubmissions` + `POST /v1/reviewSubmissionItems` targeting `subscriptionVersion` alongside `appStoreVersion` inside `release_version`) instead of calling deprecated standalone `POST /v1/subscriptionSubmissions` ahead of time. Leaving `subscriptionVersion` in `READY_TO_SUBMIT` / `PREPARE_FOR_SUBMISSION` lets `release_version` bundle the app binary and the new subscription in the same review package so the app cannot be approved ahead of the subscription. Use standalone `POST /v1/subscriptionSubmissions` only when intentionally reviewing a subscription independently while gating it off in app UI until `APPROVED`.
- **New subscription release guardrail (CRITICAL)**: A new subscription is **not complete** until (1) its retention message is linked (whenever the repo configures retention messages), AND (2) either its `subscriptionVersion` (`READY_TO_SUBMIT` / `PREPARE_FOR_SUBMISSION`) is bundled into the target release's `reviewSubmission` alongside `appStoreVersion` via `fastlane ios release_version`, or ASC already confirms `state == APPROVED` before exposing that `product_id` in production paywall/offer UI. Do **not** rely on `appStoreReviewDetail` notes to attach or trigger subscription review.
- Use App Store Connect mutation steps when credentials are available and the session intent includes subscription setup or release.
- Return a compact status that `ios-app-build`, `ios-app-forge`, and `ios-app-release` can place into their manifests.

## Reference Pattern

Load [references/fastlane-subscription-pattern.md](references/fastlane-subscription-pattern.md) when implementing or repairing the lane. It records the working endpoint sequence, required relationships, common failure modes, and verification checks.

## Required Review Metadata

Set a subscription review note that tells App Review exactly how to test the subscription. Include:

- no login/demo account if the app has none
- where the paywall is reachable
- product id
- restore purchase location
- what Pro unlocks
- permissions and privacy notes that affect testing

Example:

```text
No login or demo account is required. To test the subscription, launch the app, open the paywall from any Pro-gated action or Settings, choose Start 3-Day Trial, and complete the sandbox StoreKit purchase for product <PRODUCT_ID>. Restore Purchases is available on the paywall and in Settings. Pro unlocks <FEATURES>. Optional permissions are <PERMISSIONS>.
```

Also upload a valid subscription review screenshot. This is a raw App Review evidence screenshot of the real paywall/subscription UI captured from Simulator or device; it is not product-page artwork and must not be beautified, framed, or generated as marketing creative. Prefer a real paywall screenshot at an accepted App Store screenshot size such as `1242x2688` PNG. Keep this file separate from product-page App Store screenshots so screenshot upload lanes do not publish the paywall-only review image as an app screenshot. Default path:

```text
fastlane/subscription-review.png
```

## App Store Description Legal Gate

For every supported Fastlane metadata locale, `fastlane/metadata/<locale>/description.txt` must include:

- the app's own functional Terms of Use/EULA URL from product config/site metadata, such as `AppConfiguration.termsURL`; use Apple's standard EULA URL only when the product explicitly uses Apple's standard EULA instead of an app-owned terms page;
- subscription wording for the auto-renewable product;
- auto-renewal wording;
- trial/offer wording when the product has a configured trial, such as the AppForge default 3-day free trial.

This is a hard gate for subscription apps. Do not upload metadata or submit for App Review while any locale is missing the legal link or subscription disclosure.

## Verification

After running `fastlane ios setup_subscription`, verify:

- app availability: 175 territories available and `availableInNewTerritories=true`
- subscription availability: 175 territories available and `availableInNewTerritories=true`
- prices: 175 subscription prices; `USA` price is `$9.99` unless overridden
- introductory offers: 175 offers; each is `THREE_DAYS` + `FREE_TRIAL` + `numberOfPeriods=1`
- subscription localization description is non-empty
- subscription review screenshot `assetDeliveryState.state=COMPLETE`
- subscription `reviewNote` is non-empty
- every active subscription `product_id` has its retention message linked when the repository configures retention messages (confirm `retention/summary.json` and ASC `retentionMessage` relationship)
- subscription state is `READY_TO_SUBMIT` when all required metadata is present; after app-version attachment, the web API may still show `READY_TO_SUBMIT` plus `submitWithNextAppStoreVersion=true`
- first-subscription app-version attachment is verified with `attach_first_subscription_to_app_version`, or subsequent-subscription API submission status is printed
- session-backed first-subscription attachment is blocked early with `FASTLANE_SESSION_REFRESH_REQUIRED` when the Apple ID session is missing or expired

## Common Failures

- `MISSING_METADATA` after price/trial setup usually means missing subscription availability, blank localization description, missing/failed review screenshot, or missing review note.
- `IMAGE_INCORRECT_DIMENSIONS` means the review screenshot must be regenerated to a valid App Store screenshot size.
- `Provided DateRange overlaps` for introductory offers means the lane failed to read existing offers with the `territory` relationship included.
- `POST /v1/subscriptionPrices` can fail for first prices; use `PATCH /v1/subscriptions/{id}` with inline `subscriptionPrices`.
- Old `Spaceship::Tunes` IAP edit paths are deprecated and can 404 for subscriptions. Prefer official Connect API endpoints.
- `POST /v1/subscriptionSubmissions` is for subsequent subscription submissions. For the first app-version association, use the session-backed private App Store Connect web endpoint `POST /iris/v1/subscriptionSubmissions` through `attach_first_subscription_to_app_version`; no-op if `submitWithNextAppStoreVersion=true`.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml`, verify App Store Connect read-backs and `fastlane/subscription-review.png` exist, and confirm `.storekit` product IDs match before handing off to another skill. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
