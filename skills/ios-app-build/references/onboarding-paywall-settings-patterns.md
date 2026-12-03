# Contract-Driven Screen Adapters

The approved schema v5 top-level `design`, selected visual direction, app-owned `ui_kit`, navigation map, and per-screen `design_acceptance` blocks are authoritative. The examples below may fill implementation details only when compatible; they never impose a universal AppForge look, section order, card/footer treatment, or component kit.

## Onboarding

- Implement onboarding only when the contract includes it.
- Follow the declared screen count, hierarchy, media treatment, component roles, motion, interaction model, safe-area policy, states, routes, and screenshot evidence.
- Persist completion through the app's preference store and keep any paywall/permission transition consistent with the monetization and capabilities contract.
- A full-bleed hero, benefit list, and fixed Continue CTA are optional examples.

## Paywall

Use `ios-app-paywall-screen` only when in-app monetization is applicable. Layout and surfaces are contract-driven; StoreKit price/period/trial truth, billed-price prominence, purchase/restore states, Terms, Privacy, Restore, explicit navigation, accessibility, and App Review evidence remain mandatory.

## Settings, Profile, Support, And About

Use `ios-app-settings-screen` for the contract-selected topology. Subscription state can be a card, banner, header, row, or another approved accessible surface. Settings order, support/legal placement, Development entry, and version/build presentation are not fixed. HealthKit and other permission disclosures, legal/support discoverability, debug gating, and truthful entitlement state remain mandatory where applicable.

## Feedback

Use the interaction contract's accessible state and feedback patterns. A bottom toast or ComponentsKit snackbar is an optional adapter for brief non-blocking messages; StoreKit pending/error, permissions, destructive confirmation, and terminal recovery require an appropriate blocking or dedicated state.

## Verification

- Compile and check `design.palette` through stable theme tooling.
- Run contract-aware static lint without blanket native-control bans.
- Exercise loading, loaded, empty, error, monetization, and permission states declared by each screen.
- Verify Dynamic Type, VoiceOver, Reduce Motion, contrast, 44-point touch targets, safe areas, clipping/overflow, and navigation.
- Capture the declared screenshots and run deterministic checks before model visual audit for hierarchy and component-family consistency.
