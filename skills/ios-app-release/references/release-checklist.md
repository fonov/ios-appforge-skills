# iOS App Release Checklist

## Release Channel

- Release channel is explicit: internal TestFlight, external TestFlight, or App Store submit.
- Release intent is explicit: metadata upload, screenshot/video upload, binary upload, beta review, App Review submission, or diagnostics.
- Release artifact manifest records version, build, bundle id, scheme, Fastlane lane, locales, screenshots/videos, StoreKit products, subscription state, icon upload state, metadata upload state, TestFlight build, App Review submission state, credentials status, ITMS/deliver status, and remaining manual actions.

## Fastlane And Identity

- App identifier matches the main app bundle ID.
- Fastlane `Appfile`, `Deliverfile`, metadata paths, screenshot paths, and release lanes point at the same app.
- App Store Connect API key environment variables or configured credentials are available.
- Version and build number match the intended release train.
- Upload lanes derive the next build from App Store Connect for the target version, not from a local temp-file counter.
- Release signing/provisioning fails early when API-key credentials are missing; it does not silently depend on local Xcode Accounts.

## Metadata

- Locale folders contain name, subtitle, promotional text, description, keywords, release notes, privacy URL, and support URL where applicable.
- **Guideline 3.1.2 Mandatory Gate**: For any app with auto-renewable subscriptions, `fastlane/metadata/<locale>/description.txt` in EVERY locale (`en-US`, `ru`, etc.) MUST explicitly include:
  - Subscription title, billing period, price, and free-trial terms.
  - Auto-renewal disclosure (charged to Apple ID at confirmation, renews automatically unless canceled at least 24 hours before period end).
  - Functional clickable links to BOTH your real Privacy Policy URL and Terms of Use (EULA) URL, plus your Support URL.
- **Legal & Support Site HTTP 200 Gate**: Before uploading metadata, deploy your product support/legal pages and verify `HTTP 200` on your configured Privacy Policy, Terms of Use, and Support URLs.
- **No Fake Domains**: Never use invented or unverified domains in metadata or Swift code (`PaywallView`, `SettingsView`).
- Subscription copy matches StoreKit products and paywall copy.
- Review information describes login/account status, demo access, subscriptions, restore purchases, legal links, third-party providers, backend usage, and permissions.

## App Store Connect Page Defaults

- App page is iOS-only unless Apple Vision / visionOS support was explicitly requested.
- Apple Vision Pro compatible-app availability is disabled by default for iPhone-only apps and the disabled state is read back from App Store Connect before the page is reported ready.
- App availability is set for all countries/territories.
- App price schedule is set to free using the current `appPriceSchedules` API, not deprecated `price_tier` behavior.
- Primary category is present.
- Age rating config includes all current required Apple fields.
- App Privacy answers are published; local-only apps can use `DATA_NOT_COLLECTED`.
- Privacy policy URL and support URL are present and reachable.

## Subscription Readiness

- Monetized apps include `ios-app-subscription-setup` status before TestFlight/App Store submission.
- Subscription group, product, price, trial, availability, review note, and review screenshot are present or the blocking App Store Connect message is recorded.
- Product ids match code, `.storekit`, paywall UI, metadata, review notes, and App Store Connect.

## Screenshots And Preview Videos

- Screenshot folders are grouped by App Store locale.
- Preview videos sit with screenshots for the matching locale and device class.
- File names match the repository's Fastlane convention.
- Assets open locally and represent shipped app behavior.

## Binary And TestFlight

- Project generation/build command succeeds with the release configuration.
- Signing assets resolve through the repository's established Fastlane flow.
- The archive uses the intended scheme, configuration, bundle identifier, version, and build number.
- The Xcode project build number was bumped consistently across app and extension targets before archive.
- TestFlight upload reports the uploaded build number and processing status when available.
- Internal TestFlight setup lane was run after upload or after processing completed.
- `fastlane/internal-testflight-summary.json` exists and proves internal group id/name, `has_access_to_all_builds=true`, `group_testers > 0`, and `assigned_build.version` equals the uploaded build number with `processing_state=VALID`.
- Internal TestFlight report includes tester count, assigned build id/number/state, group-visible builds, and smoke notes.
- External TestFlight report includes beta review readiness and external tester group readiness.

## App Review And Submission

- Submission uses the prepared build.
- Manual release/manual phased release setting matches the requested release strategy.
- Automatic release after approval is verified as `release_type=AFTER_APPROVAL` when that is the requested release strategy.
- App Store version status is recorded after submission, including marketing version, selected build when available, `app_version_state`, and `release_type`.
- App Review notes and contact information are present.
- ITMS or deliver failures are classified with the exact blocking message and next action.
- App Store submit report includes release setting, privacy/subscription state, and submission status.

## Fastlane Release-State Lane

Use a small read-only lane when App Store Connect state must be proven after submission:

```ruby
def app_store_release_version(version:)
  app = Spaceship::ConnectAPI::App.find(app_identifier)
  UI.user_error!("Could not find App Store Connect app for #{app_identifier}") unless app

  app.get_app_store_versions(
    filter: { platform: Spaceship::ConnectAPI::Platform::IOS },
    includes: "build"
  ).find { |app_store_version| app_store_version.version_string == version }
end
```

Validate the lane with `ruby -c fastlane/Fastfile`, then run it with the target version and record the printed state.
