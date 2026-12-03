# Core Pipeline Prompt Examples

Use these as reusable prompt shapes when a user asks how to invoke the AppForge skills.

## Full App Pipeline

```text
Use ios-app-forge to research this competitor and plan an original production SwiftUI subscription app from it: <App Store or Google Play URL>. Create the research dossier and a schema v5 blueprint with visual research, three substantially different design directions, an explicit user-selected direction, an app-owned UI kit, per-screen acceptance criteria, StoreKit/legal requirements, localization scope, Golden Path, and release gates. Do not copy the competitor identity or impose a generic AppForge layout. Do not write product SwiftUI before direction approval.
```

## Full App Pipeline From Competitor Walkthrough

```text
Use ios-app-forge to start a new production SwiftUI subscription app from this competitor App Store URL and narrated walkthrough video: <App Store URL> + <local video path>. Compile the competitor blueprint first, then create the research dossier and schema v5 blueprint. Research and compare three substantially different visual directions before the user approves one. Make the selected design and per-screen acceptance authoritative for onboarding, paywall, settings, and every other screen while preserving StoreKit, legal, accessibility, and verification gates. Do not require an App Store Connect URL at the start.
```

## Prep Only

```text
For a legacy pre-v5 app idea, use ios-app-blueprint-lite to re-blueprint it as schema v5 instead of creating a schema adapter. Ask only for decisions that materially change the product or selected design.
```

## Build From Existing Handoff

```text
Use ios-app-build to implement the approved schema v5 docs/app_blueprint_contract.yaml. Follow design.ui_kit.strategy, the selected direction, and every screen's design_acceptance; use native, custom, existing, or ComponentsKit only as selected. Implement conditional StoreKit/legal/permissions requirements, localization, state behavior, navigation, and at least two screenshot/critique iterations for key screens.
```

## Localization Expansion

```text
Use ios-app-localization to add Japanese and Korean to this app across UI strings, App Store metadata, StoreKit products, screenshots, and source-scan validation. Keep product identifiers, URLs, diagnostics, and accessibility identifiers unchanged.
```

## Release Handoff

```text
Use ios-app-release to prepare TestFlight/App Store submission for this iOS app. Verify App Store Connect state, subscription metadata, Fastlane metadata, screenshots, review information, release notes, ITMS/deliver errors, and final build/archive status.
```
