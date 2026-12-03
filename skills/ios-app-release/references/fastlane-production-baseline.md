# Fastlane Production Baseline

Use this reference when a repo needs a release-ready `fastlane/Fastfile` that can create the App Store Connect page, upload metadata, build a signed IPA, upload TestFlight, and report state.

## Required Inputs

Resolve these from the project first, then environment:

- `TEAM_ID`
- main app bundle ID
- scheme and workspace/project
- marketing version and build number
- SKU
- primary locale
- app name
- App Group IDs and ordinary capabilities
- restricted entitlements and extension bundle IDs

Expected credentials:

- Release automation must use the admin key only: `ASC_ADMIN_API_KEY_ID`, `ASC_ADMIN_ISSUER_ID`, and `ASC_ADMIN_API_KEY_PATH`.
- Do not fallback to ordinary `ASC_API_KEY_ID`, `ASC_ISSUER_ID`, `ASC_API_KEY_PATH`, or non-admin `APP_STORE_CONNECT_API_KEY_*` values for release lanes.
- Optional legacy portal fallback: `FASTLANE_USER` and `FASTLANE_SESSION` only for web-session-only endpoints such as Resolution Center diagnostics/reply publishing, first-subscription app-version attachment, or `produce` fallback.

Strip a leading `file:` prefix from key paths before passing them to Fastlane or `xcodebuild`.
Upload and signing lanes must fail early when `ASC_ADMIN_*` API-key credentials are missing. Avoid optional API-key helpers that return `nil` and never let `build_app` or `upload_to_testflight` depend on ordinary API keys or whatever local Xcode account happens to be signed in.

## Lane Shape

Create these lanes when absent:

- `validate_metadata`: check required metadata files and print app name.
- `create_or_find_app`: ensure bundle IDs/capabilities and ensure the iOS-only App Store Connect app record.
- `create_app_shell`: alias/sibling lane for the same shell creation step.
- `create_app_page`: run `create_or_find_app`, apply submission-safe App Store Connect defaults, upload metadata.
- `upload_metadata`: upload metadata without binary or screenshots.
- `upload_screenshots`: hard-replace App Store screenshots, then `deliver` with `overwrite_screenshots: true`, then read back unique checksums.
- `apply_app_name`: require `APP_NAME`, write `metadata/<locale>/name.txt`, upload metadata.
- `build_release_ipa`: run project generation if needed, archive/export App Store IPA.
- `beta`: build and upload to internal TestFlight.
- `setup_internal_testflight`: create/update internal group via Ruby REST script.
- `create_page_and_upload`: create page, build, upload.
- `submit_release_for_review`: sync full `fastlane/metadata` to ASC, assert storefront locales cover every local metadata locale, then submit the already-selected App Store version/build without re-uploading IPA or screenshots.
- `status`: print app id, app name, bundle id, SKU, version state, release type, and selected build id.

## App Store Connect App Creation

Use Connect API first:

```ruby
app = Spaceship::ConnectAPI::App.find(app_identifier)
Spaceship::ConnectAPI::App.create(
  name: app_name,
  version_string: version,
  sku: sku,
  primary_locale: primary_locale,
  bundle_id: app_identifier,
  platforms: [Spaceship::ConnectAPI::Platform::IOS]
) unless app
```

If Apple returns that `apps` does not allow `CREATE`, fall back to:

```ruby
produce(
  username: ENV["FASTLANE_USER"],
  app_identifier: app_identifier,
  app_name: app_name,
  app_version: version,
  sku: sku,
  platform: "ios",
  language: primary_locale,
  skip_devcenter: true
)
```

Only use the legacy `produce`/Developer Portal path when `FASTLANE_SESSION` is valid. If it is expired, report the session blocker and keep API-key operations intact.

Generated AppForge repos must also include:

- `scripts/create_app_store_shell.sh`, which loads ignored local env/secrets, requires `APPFORGE_APPROVED_ACTION=create_or_find_app`, and runs the app repo `create_or_find_app` lane.
- `build/appstore/app_shell_created.json` after success, containing at least bundle id, app name, SKU, version, primary locale, source (`connect_api`, `produce`, or `produce_forced`), app id when available, and timestamp.
- A regression guard: `create_or_find_app` must never be a UI-message-only placeholder.

Add a non-mutating session preflight lane and helper scripts when absent:

```ruby
lane :check_fastlane_session do
  require "spaceship"
  UI.user_error!("FASTLANE_SESSION_REFRESH_REQUIRED: FASTLANE_USER is missing") if ENV["FASTLANE_USER"].to_s.empty?
  UI.user_error!("FASTLANE_SESSION_REFRESH_REQUIRED: FASTLANE_SESSION is missing") if ENV["FASTLANE_SESSION"].to_s.empty?
  client = Spaceship::TunesClient.new
  client.load_session_from_env
  client.fetch_olympus_session
  UI.success("FASTLANE_SESSION_VALID")
rescue => e
  UI.user_error!("FASTLANE_SESSION_REFRESH_REQUIRED: #{e.class}: #{e.message}")
end
```

Before `produce`, App Privacy upload fallback, Resolution Center diagnostics/reply publishing, or first-subscription app-version attachment, run `check_fastlane_session` non-interactively. Never invoke `Spaceship::Tunes.login` or `fastlane spaceauth` silently during an automated agent turn because it triggers unsolicited Apple 2FA alerts. If the check fails, ask the developer for explicit confirmation to run `fastlane spaceauth` interactively, store the new session only in ignored local env/CI secrets/Keychain, and retry the preflight. Never ask the user to paste an Apple ID password into chat.

Generated app Fastfiles must not leave `fetch_reviews` as a placeholder. Add a read-only `fetch_reviews` lane that uses `FASTLANE_USER`/`FASTLANE_SESSION`, logs in with `Spaceship::ConnectAPI.login(use_tunes: true)`, fetches recent `reviewSubmissions` with `appStoreVersionForReview,items`, reads Resolution Center threads/messages/rejection reasons, and writes masked local diagnostics to `docs/app_review/latest_review_diagnostics.{md,json}` before any fix planning.

Generated app Fastfiles must not leave `publish_review_response` as a placeholder. Add a mutating, approval-gated lane that requires a valid `FASTLANE_SESSION`, creates the approved reply draft on the active App Review/Resolution Center thread, publishes it through the private Iris `createFromDraftMessage` flow, and writes masked read-back evidence under `docs/app_review/` or `build/appstore/`. A lane that only prints `UI.message`, writes a local markdown file, or returns success without an App Store Connect read-back is not release automation.

Generated app Fastfiles must also make final App Review submit build-explicit and resubmission-safe:

- `submit_release_for_review` must use the intended selected build number, either from a `build_number:` option or from the current App Store version's selected build readback.
- Final submit must sync metadata first (or call the shared metadata sync helper), then may pass `skip_binary_upload: true`, `skip_screenshots: true`, and `skip_metadata: true` only for the final submit `deliver` call after sync+locale assertion already succeeded. Never submit with stale/missing ASC storefront locales.
- Before final `submit_for_review`, call an explicit `ensure_content_rights_declaration!` helper that patches and reads back `contentRightsDeclaration` from `submission_information_hash`. Use `USES_THIRD_PARTY_CONTENT` when the app displays, accesses, or bundles licensed third-party content; otherwise use `DOES_NOT_USE_THIRD_PARTY_CONTENT`.
- For a rejected version with an existing `UNRESOLVED_ISSUES` review submission, do not create a new review submission through plain `deliver` first. Fetch `v1/reviewSubmissions/{id}/items?include=appStoreVersion`, find rejected items for the selected App Store version, `PATCH v1/reviewSubmissionItems/{item_id}` with `attributes: { resolved: true }`, call `submit_for_review` on the same review submission, and write `build/appstore/review_resubmission_readback.json`.
- After submit or resubmit, read back `WAITING_FOR_REVIEW` and verify the selected build is unchanged.

Never add Apple Vision / visionOS to a new app page unless the user explicitly asks for it. For iPhone-only AppForge apps, always disable by default the App Store Connect setting that makes compatible iPhone/iPad apps available on Apple Vision Pro, then read it back before reporting the page ready. Treat a missing read-back as a release blocker, not a warning. Use the public `appAvailabilityV2` field if Apple exposes one; otherwise use the session-backed Iris relationship `v1/apps/%{app_id}/iosAppToAppStoreOnVisionOsOptInSetting`, or an override from `APPFORGE_VISION_PRO_AVAILABILITY_ENDPOINT`, with a valid `FASTLANE_SESSION`. Do not silently leave the compatible-app toggle enabled.

## Submission-Safe Defaults

Before App Review submission, ensure these are set:

- App availability: all countries/territories.
- App price: free app, with subscriptions/IAP configured separately.
- App privacy: published `DATA_NOT_COLLECTED` when the app is local-only and has no developer-collected data.
- Age rating: all required fields present in `app_rating_config.json`.
- Primary category: set from product context.
- Review info: contact, notes, privacy/support links, subscription location and restore location when applicable.
- Compliance: `export_compliance_uses_encryption: false` and `content_rights_contains_third_party_content: false` unless true for the app; patch/read back App Store Connect `contentRightsDeclaration` before review submission.

Use Fastlane's `deliver` for category, age rating, metadata, review info, build selection, content rights, and final submit. Do not rely on Fastlane 2.234 `price_tier` for newly-created apps; it can call deprecated pricing relationships.

### Free App Pricing With Current API

Use this helper pattern after `asc_api_key` has set `Spaceship::ConnectAPI.token`:

```ruby
def ensure_free_app_price_schedule(bundle_id:, base_territory: "USA")
  app = Spaceship::ConnectAPI::App.find(bundle_id)
  UI.user_error!("Could not find App Store Connect app for #{bundle_id}") unless app

  client = Spaceship::ConnectAPI.client.tunes_request_client
  schedule = client.get(
    "v1/apps/#{app.id}/appPriceSchedule?include=manualPrices&limit[manualPrices]=50"
  ).body.fetch("data")

  current_manual_prices = schedule.dig("relationships", "manualPrices", "data") || []
  already_free = current_manual_prices.any? do |price|
    begin
      price_id = JSON.parse(Base64.decode64(price.fetch("id")))
      price_id["t"] == base_territory && price_id["p"] == "10000"
    rescue JSON::ParserError, KeyError
      false
    end
  end
  return UI.success("Free app price schedule is already set") if already_free

  points = client.get(
    "v1/apps/#{app.id}/appPricePoints?filter[territory]=#{base_territory}&limit=200&fields[appPricePoints]=customerPrice"
  ).body.fetch("data")
  free_point = points.find { |point| point.dig("attributes", "customerPrice").to_s == "0.0" }
  UI.user_error!("Could not find a free #{base_territory} app price point for #{bundle_id}") unless free_point

  placeholder_id = "${free-price-#{base_territory.downcase}}"
  client.post(
    "v1/appPriceSchedules",
    {
      data: {
        type: "appPriceSchedules",
        relationships: {
          app: { data: { type: "apps", id: app.id } },
          baseTerritory: { data: { type: "territories", id: base_territory } },
          manualPrices: { data: [{ type: "appPrices", id: placeholder_id }] }
        }
      },
      included: [
        {
          type: "appPrices",
          id: placeholder_id,
          relationships: {
            appPricePoint: { data: { type: "appPricePoints", id: free_point.fetch("id") } }
          }
        }
      ]
    }
  )
  UI.success("Set free app price schedule for #{bundle_id}")
end
```

### Privacy Details

For local-only apps, create `fastlane/metadata/app_privacy_details.json` or an app-specific equivalent:

```json
[
  {
    "data_protections": [
      "DATA_NOT_COLLECTED"
    ]
  }
]
```

Upload it before submit:

```ruby
upload_app_privacy_details_to_app_store(
  username: ENV.fetch("FASTLANE_USER"),
  app_identifier: app_identifier,
  json_path: privacy_json_path
)
```

If `FASTLANE_SESSION` is missing or expired, report that App Privacy could not be published automatically and keep the release blocked until the privacy answers are completed.

### Age Rating Config

Create `fastlane/metadata/app_rating_config.json` or an app-specific equivalent. Start with this conservative template and change fields only when product context requires it:

```json
{
  "advertising": false,
  "ageAssurance": false,
  "alcoholTobaccoOrDrugUseOrReferences": "NONE",
  "contests": "NONE",
  "gambling": false,
  "gamblingSimulated": "NONE",
  "gunsOrOtherWeapons": "NONE",
  "healthOrWellnessTopics": false,
  "horrorOrFearThemes": "NONE",
  "lootBox": false,
  "matureOrSuggestiveThemes": "NONE",
  "medicalOrTreatmentInformation": "NONE",
  "messagingAndChat": false,
  "parentalControls": false,
  "profanityOrCrudeHumor": "NONE",
  "sexualContentGraphicAndNudity": "NONE",
  "sexualContentOrNudity": "NONE",
  "unrestrictedWebAccess": false,
  "userGeneratedContent": false,
  "violenceCartoonOrFantasy": "NONE",
  "violenceRealistic": "NONE",
  "violenceRealisticProlongedGraphicOrSadistic": "NONE"
}
```

Pass it to `deliver` with `app_rating_config_path:` and pass a non-empty `primary_category:`. Use `automatic_release: true` only when the requested release mode is auto-release after approval.

## Signing And Build

Before archiving for TestFlight or App Store submission, resolve the next build number from App Store Connect for the target marketing version:

```ruby
latest = latest_testflight_build_number(
  api_key: api_key,
  app_identifier: app_identifier,
  version: version,
  initial_build_number: current_project_build.to_i
)
next_build = [latest.to_i, current_project_build.to_i].max + 1
increment_build_number(build_number: next_build.to_s, xcodeproj: xcodeproj)
```

Do not use local temp-file counters for upload lanes; a missing temp file can reset to build `1` and collide with existing App Store Connect builds.

For `build_app`, prefer API-key provisioning over local Xcode Accounts:

```ruby
xcargs = [
  "-allowProvisioningUpdates",
  "-authenticationKeyPath #{key_path.shellescape}",
  "-authenticationKeyID #{key_id.shellescape}",
  "-authenticationKeyIssuerID #{issuer_id.shellescape}",
  "DEVELOPMENT_TEAM=#{team_id}"
].join(" ")

build_app(
  workspace: workspace,
  scheme: scheme,
  configuration: "Release",
  clean: true,
  export_method: "app-store",
  output_directory: "build",
  output_name: "#{scheme}.ipa",
  include_bitcode: false,
  xcargs: xcargs,
  export_options: {
    signingStyle: "automatic",
    teamID: team_id,
    manageAppVersionAndBuildNumber: false,
    uploadSymbols: true
  }
)
```

Do not also pass the same auth flags through `export_xcargs`; Fastlane can duplicate them during export.

## Upload

Use:

```ruby
upload_to_testflight(
  api_key: api_key,
  app_identifier: app_identifier,
  ipa: ipa_path,
  skip_waiting_for_build_processing: true,
  distribute_external: false,
  uses_non_exempt_encryption: false,
  changelog: "Internal TestFlight build."
)
```

If `skip_waiting_for_build_processing` still waits for the build to appear to apply a changelog, let the lane finish unless the user asks to stop.

## Internal TestFlight Group

After upload, run a Ruby script lane — do not call `Spaceship::ConnectAPI::BetaGroup.create`:

```ruby
ENV["TESTFLIGHT_BUILD_NUMBER"] = BUILD_NUMBER
sh("ruby fastlane/scripts/setup_internal_testflight.rb")
```

Copy the implementation from `references/internal-testflight-group-setup.md` into `fastlane/scripts/setup_internal_testflight.rb`.

## Name Fallback

On name rejection:

- Quote the exact App Store Connect error.
- Research current App Store names before proposing replacements.
- Offer up to 10 options.
- After selection, run `APP_NAME="Chosen Name" fastlane ios apply_app_name`, then rerun creation/upload.

## ITMS Triage Patterns

- `No profiles`: add `xcodebuild` auth-key flags or fix signing credentials.
- `profile doesn't include entitlement`: either request/approve the entitlement or remove the entitlement and any embedded extension requiring it.
- `Invalid extension ... must be ExtensionKit`: convert that extension to ExtensionKit or remove it from embedded release targets.
- `Missing Entitlement ... expected because app uses extension`: remove the extension from the app bundle for a temporary release, or restore the entitlement for the real release.
