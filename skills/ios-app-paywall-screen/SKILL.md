---
name: ios-app-paywall-screen
description: Use when building or refactoring a SwiftUI StoreKit paywall governed by an approved AppForge v5 visual direction.
---

# iOS App Paywall Screen

## Overview

Use this skill when an approved v5 contract includes in-app monetization. The paywall's layout, component family, surfaces, plan topology, close behavior, motion, and navigation come from its selected direction and `design_acceptance`; there is no universal card or footer presentation.

This skill applies to in-app monetization only: auto-renewable subscriptions, non-consumable unlocks, or other StoreKit purchase flows. For `paid_upfront` apps where the App Store price unlocks the whole app and there is no in-app purchase, this skill is not applicable and should be skipped by AppForge checklists.

## Design Authority

Approved user decisions, the selected direction, references, top-level `design`, and the paywall's `design_acceptance` outrank reusable examples. ComponentsKit is used only when `design.ui_kit.strategy: componentskit`; native, custom, and existing component systems are equally valid. Do not override StoreKit-derived price/eligibility, legal and restore access, explicit dismissal, readable renewal/cadence copy, accessibility, safe areas, state correctness, or App Review truth. A plan named `Pro` does not imply a global entitlement when the blueprint uses credit-based access.

## Workflow

1. Require schema v5, selected-direction approval, and blueprint approval before paywall SwiftUI. Inspect `design`, paywall `design_acceptance`, StoreKit loading, entitlement flow, legal helpers, navigation, states, and tests. Older schemas return `MIGRATION_REQUIRED`.
2. Preserve purchase, restore, and entitlement business logic unless the user asks for billing behavior changes.
3. Implement the declared hierarchy and permitted component roles. A plan may be a card, list row, carousel, comparison table, inline offer, or another approved accessible surface. Hero, centered copy, badge, price alignment, CTA icon, trust row, close side, scrolling, and footer arrangement are contract decisions.
4. Present and dismiss the paywall according to the approved navigation model. Explicit close/continue/purchase/restore routes must be coherent and must not bypass required purchase logic.
5. Derive visible pricing, billing period, renewal, trial, and eligibility from StoreKit `Product` data when available; use known configured fallbacks while products load and never raw technical loading/debug copy.
7. Name subscription choices with the entitlement tier, not only the billing interval. Use labels such as `Weekly Pro`, `Monthly Pro`, or `Yearly Pro`; avoid bare labels such as `Weekly` when the product grants Pro access. Keep App Store Connect subscription localization, local StoreKit config, app localization keys, App Review notes, and the visible paywall label synchronized.
8. When purchase-critical trial, price, billing period, or renewal copy is present, make it prominent, high-contrast, and unambiguous in the approved hierarchy. The recurring billed price must be the most emphasized price; avoid duplicate disclosure blocks when the required information is already complete.
11. Keep trial copy truthful across paywall UI, App Store metadata, App Store Connect subscription metadata, and App Review notes.
    - Do not render a switch, toggle, segmented control, checkbox, or similar control that appears to add, remove, enable, disable, or configure a free trial. App Review treats this as confusing for auto-renewable subscriptions. A free trial must be presented as fixed offer copy derived from StoreKit, not as a user-configurable option.
12. Use stable identifiers where the current test suite relies on them.
13. Route purchase and restore outcomes through the contract-selected accessible state/feedback pattern. Do not render raw technical status text.
    - Do not show technical product loading/debug strings such as `StoreKit product loaded`, `StoreKit product is not configured`, or raw StoreKit error class names as normal paywall body text. Keep them in logs or map them to user-facing alert/error copy.
14. Success motion is optional, must be contract-selected, and must honor Reduce Motion. Dismiss only at the approved state transition.
15. Verify every declared appearance and state, Dynamic Type, VoiceOver order, touch targets, safe areas, overflow, close/purchase/legal controls, and navigation.
16. For release or App Review rescue work, capture a real simulator screenshot of the final paywall, update the subscription review screenshot asset if one exists, and upload or verify it in App Store Connect before submitting.
17. When Paywall is a key screen, record two screenshot/critique/improvement iterations and pass the generic-UI evaluation. StoreKit truth may not be weakened to improve the visual score.

## Hard App Review Gates

A paywall is not release-ready if any of these are true:

- Subscription title is only a billing interval such as `Weekly` instead of an entitlement-aware label such as `Weekly Pro`.
- Product title, trial copy, exact price, billing cadence, or renewal-critical text uses `.secondary`, muted theme colors, low opacity, tiny footnote styling, grey-on-grey contrast, or any styling that could look hidden from App Review.
- Charge cadence is missing from the visible offer or appears only in legal copy.
- The billed amount is not the most prominent pricing element (Guideline 3.1.2(c)). The recurring billed price must be the largest/most emphasized price on the screen. Free-trial, introductory, "X% OFF", per-day, or other calculated pricing must be subordinate in size and emphasis to the billed amount, even when both use primary/high-contrast color. A free-trial label rendered larger than the billed price (for example a big `3-DAY FREE TRIAL` over a smaller `$6.99 per week`) fails this gate.
- The paywall includes a toggle, switch, segmented control, checkbox, or similar control to add, remove, enable, disable, or configure a free trial. Free trials must be shown as fixed StoreKit offer copy for the selected subscription.
- App Store Connect subscription localization, local `.storekit` display name, app localization, and visible paywall title disagree.
- Terms of Use, Privacy Policy, or Restore are missing or not discoverable from the paywall.
- **Forbidden / Invented Legal Domains**: Legal URLs on the paywall or settings screen MUST use your real production domain (for example `https://yourdomain.com/privacy` and `https://yourdomain.com/terms`). Never invent or hardcode fake/unregistered domains or leave placeholder URLs in shipped code.
- A release task lacks a current real-device/simulator screenshot of the final paywall after the last UI change.

## Release-Ready Checklist

Before release or App Review handoff, validate the final paywall with the app's actual StoreKit products and a current screenshot. A paywall is release-ready only when:

- visible product title, trial, exact price, billing cadence, renewal-critical copy, Terms, Privacy, and Restore are present and readable;
- purchase, cancel, pending, error, restore success, restore-not-found, and restore-error states are routed through native alerts;
- the close/continue route matches the app's monetization model and cannot bypass required purchase logic in subscription apps;
- no copy implies a free offer unless StoreKit actually provides a free trial or free product;
- no text, price, legal link, CTA, close control, or approved offer surface is clipped, overlapped, hidden under safe areas, or too low contrast.

When a screenshot or simulator capture exists, run the deterministic UI polish gate (from `ios-app-ui-polish`) before release:

```bash
python3 scripts/screenshot_static_qa.py --image <paywall-screenshot.png> --profile paywall
```

Treat any static QA failure on clipped text, unsafe insets, low contrast, missing price/cadence, or missing legal/restore controls as a release blocker.

## Layout Boundary

AppForge does not provide a default paywall composition. Card, comparison, editorial, immersive, list, sheet, or another topology is selected by the app contract. Load `references/pattern.md` only when that named legacy example is explicitly selected; never use it to fill an undecided visual direction.

## Purchase And Restore Feedback

- Show purchase and restore outcomes with the contract-selected accessible feedback component, not raw inline technical status text.
- Inline product-load UI is still allowed for loading, retry, and unavailable product states. That is not purchase/restore action feedback.
- Update entitlement state in the StoreKit layer before presenting a success alert.
- Dismiss the paywall only after the approved success acknowledgment/transition.
- Keep the paywall open after cancel, not-found, pending, and error alerts.

Share purchase-state semantics and entitlement updates, not alert appearance or copy. The app contract defines localized presentation for success, cancellation, pending, error, restore success, restore-not-found, and restore-error states.

Do not dismiss purchase/restore success silently or render errors inline in the footer.

## Optional Success Confetti Adapter

- Use this adapter only when the design contract selects celebratory motion. It is never an unconditional dependency.
- One supported example is [ConfettiSwiftUI](https://github.com/simibac/ConfettiSwiftUI) (simibac fork).
- Add the package through SPM: `https://github.com/simibac/ConfettiSwiftUI.git`, pin `from: "1.0.0"`.
- Link ConfettiSwiftUI to the shared subscriptions/paywall module, not to each paywall screen separately.
- Start confetti when the success alert appears for purchase or restore. Do not trigger confetti for cancel, pending, not-found, or error outcomes.
- Keep the native success alert. Do not replace it with confetti-only auto-dismiss.
- Do not add confetti sound on paywall.
- Skip confetti when `UIAccessibility.isReduceMotionEnabled` is true.
- Keep confetti in the shared `paywallActionAlert(_:onClose:)` modifier. Do not duplicate `.confettiCannon` inside individual paywall views.

## Regression Notes

- A paywall fails polish when purchase-critical copy is duplicated or visually contradictory across approved surfaces.
- A paywall fails App Review readiness when free-trial participation looks user-configurable; represent StoreKit eligibility as truthful fixed offer information in the selected visual language.

## Reference

For reusable SwiftUI snippets and layout details, read `references/pattern.md`.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off to another skill. Do not continue the pipeline when required checks fail unless an explicit `BYPASSED` or `USER_OWNED` exception is documented.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
