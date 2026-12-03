# iOS Settings Adapter Examples

This reference contains optional implementation adapters. The approved schema v5 `design` contract, selected visual direction, navigation map, and each screen's `design_acceptance` are authoritative. Do not preserve any example ordering, card, footer, or UIKit-like presentation when it conflicts with the contract.

## Contract-Driven Topology

Settings, Profile, Support, About, permissions, subscription state, and version information may be one screen or several routes. The contract decides titles, ordering, grouping, density, surfaces, component roles, and interactions.

Required behavior remains discoverable where applicable:

- app-specific preferences and privacy controls;
- truthful StoreKit entitlement state and upgrade/restore/manage actions;
- Privacy Policy, Terms of Use, Contact Us, and Rate App;
- permission recovery or disclosures, including HealthKit when used;
- debug/dev tooling excluded from release builds;
- shipped version/build values when the product exposes them.

## Subscription State Adapters

Use StoreKit entitlement state as the source of truth. The visual surface may be a card, banner, header, row, inline status, or another approved accessible component.

Free state normally exposes the approved upgrade action and Restore Purchases. An entitled state normally exposes Manage Subscriptions. Restore and manage actions must not contradict the current entitlement state. `paid_upfront` and `free_no_iap` apps must not show subscription, trial, paywall, upgrade, restore, or manage-subscription UI.

No icon, centering, card width, badge, or section position is mandatory. State must remain perceivable, high-contrast, Dynamic Type-safe, VoiceOver-readable, and internally consistent.

## Support, Legal, And Permissions

Use contract-provided values, falling back to shared organizational defaults only when the blueprint leaves them open. Prefer existing URL, mail, review, permission, and StoreKit helpers. Build mail links with percent-encoding or `URLComponents`.

Do not show the support email as a trailing value unless the contract requests visible contact details; `Contact Us` should open the native mail composer with the recipient prefilled. Required legal/support destinations can live in Settings, Profile, Support, About, or another approved route.

Apps with HealthKit entitlements must expose reviewer-visible disclosure or permission recovery UI that names HealthKit, identifies used data categories, explains timing, and states read/write behavior.

## Development Tools

Expose development tooling only in debug/dev builds. Its route and layout are contract-driven. When local data exists, provide Clear Data and Install Demo Data. Reset behavior must clear the app-owned local data, preferences, onboarding/review state, and debug overrides defined by the reset service. Demo data must be app-specific and locale-aware enough for previews and QA.

Verify the release configuration cannot reach development routes.

## Version Information

If displayed, source version/build from `CFBundleShortVersionString` and `CFBundleVersion` or the existing app-info helper. Footer, row, About detail, Profile metadata, or another approved placement are all valid.

## Acceptance Checklist

- Schema v5, the selected visual direction, app-owned `ui_kit`, and relevant `design_acceptance` blocks were read before implementation.
- Screen topology, component roles, ordering, navigation destinations, states, and interactions match the contract.
- Monetization state and actions match the manifest and StoreKit entitlement.
- Required support, legal, permission, and version destinations remain discoverable.
- Development tooling is inaccessible in release builds.
- Dynamic Type, VoiceOver, Reduce Motion, contrast, 44-point targets, safe areas, overflow, and clipping pass.
- Required light/dark states and per-screen screenshots exist and pass deterministic plus qualitative review.
