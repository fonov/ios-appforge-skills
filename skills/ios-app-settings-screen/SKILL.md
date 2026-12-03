---
name: ios-app-settings-screen
description: Use when designing, building, refactoring, or reviewing contract-driven SwiftUI Settings, Profile, Support, About, subscription state, permissions, legal destinations, or development tooling.
---

# iOS App Settings Screen

## Overview

Build the Settings-related screens declared by an approved AppForge v5 contract and selected visual direction. Settings, Profile, Support, About, subscription state, permissions, legal links, and version information may be combined or separated in any approved topology. There is no standardized section order, UIKit-like Form mandate, card-first layout, or centered footer requirement.

## Workflow

Use `design.ui_kit.strategy` and each screen's app-owned semantic component roles. Native `Form`, `List`, `Section`, `Button`, `Toggle`, `Picker`, `Slider`, app-owned custom layouts, an existing system, and ComponentsKit are valid when contract-aligned. Only explicit `componentskit` may add that dependency.

1. Require schema v5, selected-direction approval, and blueprint approval. Gather `design`, every relevant `design_acceptance`, StoreKit entitlement model, legal/support/permission requirements, routes, and the implementation. Older schemas return `MIGRATION_REQUIRED`.
2. Identify the app-specific settings list: preferences, toggles, pickers, feature limits, permission recovery entries, privacy controls, and read-only metrics.
   - If the app has HealthKit entitlements, include a reviewer-visible HealthKit disclosure or permissions row that names HealthKit, lists the health data categories used, explains permission timing, and states read/write behavior.
3. Build the approved screen topology and ordering. Do not move Profile, Support, About, legal, subscription, or version content into Settings unless the navigation contract places it there.
4. Use StoreKit entitlement state as the source of truth for free vs Pro subscription UI.
5. Route upgrade CTA to the dedicated paywall screen implemented with `ios-app-paywall-screen`.
6. Route restore purchases through the subscription service.
7. Route manage subscriptions through the project's App Store subscription management helper or StoreKit/App Store URL helper.
8. Use the approved design tokens and component recipes plus existing URL, mail, review, permission, and StoreKit helpers.
9. Build `Development Menu` as a dedicated debug/dev screen reached from the settings row. Include Pro mode override, restart onboarding, reset app state, and app-specific debug tools.
10. Read `references/settings-pattern.md` only as an optional adapter/example. Its former order, subscription card, and footer are not normative.
11. Verify each declared state and appearance, support/legal/permission actions, monetization truth, dev routing/gating, version source, navigation, accessibility, safe areas, overflow, and per-screen evidence.
12. When Settings is a key screen, record two simulator screenshot/critique/improvement iterations and run the generic-UI evaluation. Native `Form` is allowed when selected; an undeclared default grouped-form treatment is not.

## Release-Ready Checklist

Before release handoff, validate settings in the app's actual monetization mode:

- `free + subscription/IAP`: truthful subscription state, applicable upgrade/restore/manage actions, legal/support access, and entitlement transitions are present in the approved accessible surface and route.
- `paid-upfront`: subscription state, Restore Purchases, Manage Subscriptions, Upgrade, trial, paywall, and Pro upsell UI are forbidden; all paid features are available by default.
- support/legal destinations open the intended URLs or mail composer, development destinations are debug/dev gated, and any displayed version/build uses shipped bundle values.
- apps with HealthKit entitlements expose the HealthKit disclosure in Settings; reviewer notes alone are not enough for release readiness.
- no setting, surface, footer, or action is clipped, overlapped, hidden under safe areas, too low contrast, or unreachable by assistive technology.

When a screenshot exists, run the deterministic UI polish gate (from `ios-app-ui-polish`) before release:

```bash
python3 scripts/screenshot_static_qa.py --image <settings-screenshot.png> --profile settings
```

Monetization-mode mismatches and static QA failures are release blockers.

## Contract-Driven Placement

- Place subscription state as a card, banner, header, row, inline status, or another approved accessible surface.
- Place app-specific settings, support, legal, permissions, Profile, About, and version/build according to the declared navigation and screen contracts.
- Keep required support/legal destinations discoverable when applicable.
- Keep Development tooling in debug/dev builds only, regardless of where the contract places its entry point.

## Subscription Action Rules

- Free state shows upgrade CTA and `Restore Purchases`.
- Pro state shows `Manage Subscriptions`.
- Restore Purchases and Manage Subscriptions are mutually exclusive.
- Free and paid subscription state must be perceivable, truthful, and internally consistent in the contract-selected surface.
- Upgrade, restore, and manage actions follow the approved hierarchy and remain accessible; no icon, centering, or card treatment is universal.
- Do not repeat conflicting entitlement status across Settings/Profile/Support/About surfaces.
- `Contact Us` should open a mail composer with the support recipient prefilled; do not show the support email as a trailing settings value unless explicitly requested.
- The app version uses the contract-selected placement and shipped bundle values.
- When using native `Form` rows with custom cards, keep enough row inset/padding so rounded card borders are not clipped by the list row.

## Output

Report the settings structure, subscription state behavior, app-specific settings, support/legal actions, dev gating strategy, version/build source, changed files, and verification results.

## AppForge Control Plane Requirements

- Development Menu must include `Clear Data` and `Install Demo Data` actions for debug/dev builds when the app has local data.
- Demo data must be app-specific and locale-aware enough to support screenshots, previews, and manual QA for each supported locale.
- Clear Data must clear local app data, preferences, onboarding state, review prompt state, and debug overrides according to the app's reset service.
- Keep machine-readable status in repository artifacts. Summarize the outcome, verification, blocker, and next action in normal prose.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off to another skill. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
