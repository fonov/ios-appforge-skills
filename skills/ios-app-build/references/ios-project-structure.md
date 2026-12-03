# iOS Project Structure

Use this as the default build target unless the dossier specifies a simpler structure.

## Platform Defaults

- SwiftUI.
- iOS 17+.
- iPhone/iOS-only.
- Portrait-only.
- Locale scope comes from `docs/app_blueprint_contract.yaml` and `docs/app_manifest.yaml`. Use English-only only when the blueprint explicitly chooses it; otherwise create and maintain localized string resources from the first shipped UI slice.
- Tuist-generated project.
- StoreKit 2 for subscriptions when monetized.
- Standard app identity defaults unless explicitly overridden: bundle prefix `com.example.<appslug>`, app bundle id `com.example.<appslug>.app`, Team ID from `TUIST_DEVELOPMENT_TEAM` (or `Tuist/DevelopmentTeam`), privacy `https://yourdomain.com/privacy`, terms `https://yourdomain.com/terms`, support email `support@yourdomain.com`.
- Standard subscription product id unless explicitly overridden: `com.example.<appslug>.weekly`.

## Module Baseline

- `Modules/App`: app entry, root navigation, environment wiring, launch configuration, app runtime, dev store.
- `Modules/Core`: models, app configuration, metadata, storage protocols, business policies, review prompt store.
- `Modules/ProductUI`: app-owned semantic tokens and the selected product-specific UI kit. It may expose behavioral seams, but must not become a cross-product visual library.
- `Modules/Subscriptions`: StoreKit 2 product loading, purchase, restore, entitlement snapshot/cache, paywall support.
- `Modules/Onboarding`: first-run onboarding flow.
- `Modules/Paywall`: paywall screen or typealias to shared subscription paywall.
- `Modules/Settings`: settings screen implemented through `ios-app-settings-screen`; dev/debug menu is release-gated.
- Feature modules: one module per core app surface or domain.

## App Shell

The root app should coordinate:

- Onboarding seen state.
- Paywall presentation.
- Core flow routing.
- Settings presentation.
- Subscription entitlement injection.
- Dev/debug store injection only in debug/dev builds.
- Review prompt flow after first successful meaningful action.
- User-facing copy routed through the project's localization system whenever more than one locale is in scope.
- Standard legal/support links and bundle identifiers derived from the shared app configuration.

## Data And Services

Prefer:

- Simple local persistence for v1.
- Protocols only where there is a real boundary: subscriptions, storage, backend sync, permissions, export/share.
- Tests for policies and state transitions.

Avoid:

- Account systems unless required.
- Backend services unless the dossier requires them.
- Heavy runtime/capabilities unless marked `Custom implementation`.
- Large generic abstractions before the core flow works.
