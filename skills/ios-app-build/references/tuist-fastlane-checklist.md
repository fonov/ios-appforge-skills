# Tuist And Fastlane Checklist

Use this when creating or modifying project infrastructure.

## Tuist

- `Project.swift` defines iOS app and module targets.
- `Workspace.swift` exists when the repo pattern uses it.
- `Tuist.swift` exists when generation options are needed.
- Development team can be provided by env or local ignored file when practical.
- Build flavors are explicit enough for debug/dev/release gating.
- Info.plist includes:
  - display name;
  - portrait-only orientations;
  - permission strings;
  - encryption declaration when appropriate;
  - build flavor config if used.
- Entitlements exist even when empty.
- StoreKit local config is included when subscriptions exist and should represent the default weekly auto-renewable subscription, product id `com.example.<appslug>.weekly`, $9.99/week, 3-day free trial, unless the dossier overrides it.

## Bundle Identifier And Signing

Use the standard project identity pattern unless the dossier contains a user-approved override:

- `bundlePrefix = "com.example.<appslug>"`.
- Main app bundle id: `"\(bundlePrefix).app"` -> `com.example.<appslug>.app`.
- Unit tests bundle id: `"\(bundlePrefix).tests"`.
- UI tests bundle id: `"\(bundlePrefix).uitests"`.
- Framework/module bundle id: `"\(bundlePrefix).\(name.lowercased())"`.
- Development Team ID: read from `TUIST_DEVELOPMENT_TEAM` env var or gitignored `Tuist/DevelopmentTeam` file.
- Propagate the resolved team into `DEVELOPMENT_TEAM` for all targets that require signing.

The `<appslug>` should be a short lowercase ASCII slug that follows clean naming conventions, such as `habitlog`, `scanpro`, or `focustimer`. If the best slug is unclear, mark it as `Needs decision` instead of inventing a brand-sensitive identifier.

## Subscription Product ID

Use the standard product id unless the dossier or existing App Store Connect setup provides an explicit override:

- Weekly subscription product id: `com.example.<appslug>.weekly`.
- Derive `<appslug>` from the same slug used in `bundlePrefix = "com.example.<appslug>"`.
- The subscription product id omits the `.app` suffix from the app bundle id.
- Use this same product id in `.storekit`, StoreKit product loading constants, paywall copy/review notes, and App Store metadata.
- If adapting an existing app with a different live product id, preserve the existing product id and mark it as an intentional override.

## Legal And Support Defaults

Use your real production legal and support URLs across code, paywall/settings links, and metadata:

- Privacy Policy: `https://yourdomain.com/privacy`
- Terms of Use: `https://yourdomain.com/terms`
- Support website/App Store support URL: `https://yourdomain.com/`
- Support email/contact link: `support@yourdomain.com`

In app UI, Contact Support should open a mail link like `mailto:support@yourdomain.com?subject=<encoded support subject>`. Prefer `URLComponents` or the existing project external-link helper instead of hand-building unsafe query strings.

## Fastlane

Fastlane ASC conventions:

- Credential helpers should read `ASC_API_KEY_ID`, `ASC_ISSUER_ID`, `ASC_API_KEY_PATH`.
- Admin-only lanes that mutate App Store Connect resources should prefer `ASC_ADMIN_API_KEY_ID`, `ASC_ADMIN_ISSUER_ID`, `ASC_ADMIN_API_KEY_PATH`.
- Do not call app-specific helper methods for subscriptions via `fastlane` CI actions; configure with direct Connect API calls in the lane implementation.

Subscription setup tasks to include when monetized:

- `setup_subscription` lane creates/updates:
  - subscription group
  - subscription product under that group
  - localization records
  - initial pricing and `3-day` introductory offer defaults
- Default subscription economics when not provided by dossier:
  - price `$9.99`
  - introductory offer: `3` days free
  - product id pattern `com.example.<appslug>.weekly`
- Document any explicit override in the dossier and keep generated `.storekit` and review metadata aligned with those values.

Prepare release files for `ios-app-release`:

- `Gemfile` at the repo root with `gem "fastlane"` so AppForge release lanes can run with `bundle exec fastlane`.
- `fastlane/Appfile`
- `fastlane/Fastfile`
- `fastlane/Deliverfile` when metadata upload is supported.
- `fastlane/metadata/en-US/name.txt`
- `fastlane/metadata/en-US/subtitle.txt`
- `fastlane/metadata/en-US/promotional_text.txt`
- `fastlane/metadata/en-US/description.txt`
- `fastlane/metadata/en-US/keywords.txt`
- `fastlane/metadata/en-US/release_notes.txt`
- `fastlane/metadata/en-US/privacy_url.txt`
- `fastlane/metadata/en-US/support_url.txt`
- review information when available.

Metadata folders match the dossier's localization decision.

Fastlane identity consistency:

- `fastlane/Appfile` should use `com.example.<appslug>.app`.
- `fastlane/Fastfile` constants or env defaults should use `com.example.<appslug>.app`.
- `fastlane/Deliverfile` should use the same app identifier.
- `fastlane/metadata/en-US/privacy_url.txt` should be `https://yourdomain.com/privacy`.
- `fastlane/metadata/en-US/support_url.txt` should be `https://yourdomain.com/`.
- Review notes and subscription notes should reference product id `com.example.<appslug>.weekly` unless the dossier preserves an existing id.
- Prefer `bundle exec fastlane ...` and `bundle exec ruby ...` when `Gemfile` exists; use plain `fastlane` only for older repos without Bundler setup.

## Build And Preview Verification

- Project generation command is recorded.
- Build command is recorded.
- When the user asks to build for a simulator, treat the request as a runnable simulator check: generate/build, install the built `.app` on the active booted simulator, launch it, and record the simulator/device used.
- Test command is recorded when tests exist or risk justifies them.
- Current design source is recorded before visual verification: design export, reference screenshot palette, Figma/Stitch file, or real app screenshot set.
- Light and dark app themes reflect the current design source before App Store asset prompts are generated.
- App icon generation/insertion and screenshot prompt docs are refreshed after theme, paywall, screen-order, App Store positioning, or reference-palette changes.
- First launch preview target is recorded.
- Core success flow preview target is recorded.
- Paywall/subscription preview target is recorded when subscriptions exist.
- Settings/legal preview target is recorded.
- Screenshot candidate preview targets are recorded.
- Compiler/build diagnostics are summarized by actionable file path and line when a build fails.
- Duplicate and case-conflicting paths are checked after file generation or renames.
- Final build artifact report includes commands, results, preview checkpoints, and remaining diagnostics.

## Safe Lanes

Release lanes to prepare:

- metadata validation.
- metadata upload lane with `submit_for_review: false`.
- TestFlight beta lane.

External App Store Connect actions are coordinated by `ios-app-release`, with subscription metadata verified through `ios-app-subscription-setup`:

- build-number increment.
- binary upload.
- metadata upload to App Store Connect.
- screenshot upload.
- subscription setup or verification.
- submit for review.

## Metadata Consistency

- App Store copy must match shipped v1 features.
- App Store copy is prepared for every locale in scope; use `en-US` only when the prep handoff explicitly chooses English-only.
- Paywall copy must match StoreKit product/trial/pricing decisions.
- StoreKit product ids in code, `.storekit`, metadata, and review notes must match exactly.
- Default subscription copy should describe $9.99/week after a 3-day free trial unless explicitly overridden.
- Review notes must explain paywall, restore, legal links, permissions, and demo account if needed.
- Required metadata review files should always be present:
  - `fastlane/metadata/review_information/first_name.txt`
  - `fastlane/metadata/review_information/last_name.txt`
  - `fastlane/metadata/review_information/email_address.txt`
  - `fastlane/metadata/review_information/phone_number.txt`
  - `fastlane/metadata/review_information/demo_user.txt`
  - `fastlane/metadata/review_information/demo_password.txt`
  - `fastlane/metadata/review_information/notes.txt`
  - `fastlane/metadata/copyright.txt`
- If these files are not provided by the dossier, seed them from `references/fastlane-defaults/` in `ios-app-build` skill.
