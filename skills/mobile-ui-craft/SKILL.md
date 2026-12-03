---
name: mobile-ui-craft
description: Design and craft tactile mobile UI polish, responsive micro-interactions, interruptible state-driven animations, screen choreography, and 1:1 touch gestures for SwiftUI and Jetpack Compose. Use when creating or refining interactive screens, buttons, cards, toasts, drawers, wizards, or drag gestures; do not use for backend APIs, CLI tooling, database migrations, or non-UI scripts.
---

# Mobile UI Craft

Deliver crisp, responsive, tactile interaction craft on iOS (SwiftUI) and Android (Jetpack Compose) without breaking the product's visual identity.

## Non-Negotiable Guardrails

1. **Defer to the Approved Design Contract**: Never override approved colors, typography, surfaces, or screen topology (`design_acceptance` / Material 3 theme tokens). Apply this skill to interaction quality, motion, elevation, and gesture physics inside that contract.
2. **Respect Motion Accessibility**: Honor `@Environment(\.accessibilityReduceMotion)` (SwiftUI) and `ValueAnimator.areAnimatorsEnabled()` / `Settings.Global.ANIMATOR_DURATION_SCALE` (Compose). Replace spatial translations and blurs with instant swaps or short `120–140ms` opacity fades when reduced motion is enabled.
3. **Never Animate High-Frequency Input**: Text typing, active scroll ticks, scrubbers, and live 1:1 drag updates must apply immediately without wrapping state changes in timed easing curves.
4. **Zero Heavy Dependencies**: Implement everything with native SwiftUI / Compose Foundation & Material 3 primitives.

## Route by Task (Read Only Relevant References)

Do not load every reference file up front. Open only the module(s) that match the UI slice you are building or polishing:

| Task / Slice | Reference to Read | Core Scope |
|---|---|---|
| Buttons, CTAs, cards, shadows, toasts, feedback | [references/design-eng.md](references/design-eng.md) | `0.97` press scale, `2pt` blur-bridge CTAs, layered shadows + inset pitfalls, asymmetric toasts |
| Drawers, chips, presets, aspect-ratio, button morphs | [references/animate.md](references/animate.md) | Decision gate, interruptible `150–200ms` state-driven motion, top-anchored expansion |
| Multi-part entrances, wizard steps, completion states | [references/choreograph.md](references/choreograph.md) | `Static -> Lead -> Support -> Decoration` cascade (`<300ms`), directional `ZStack` step swaps |
| Dismiss sheets/players, step swipes, swipeable toasts | [references/gestures.md](references/gestures.md) | 1:1 tracking, rubber-band, distance+velocity dismissal, axis-locking, slider/hitbox guards |

## Verification Checklist

For non-trivial UI work, audit against these invariants before marking done:

| Element | Before (Generic Default) | After (Mobile UI Craft) | Why |
|---|---|---|---|
| Tactile Press | `.opacity(0.68)` washed-out tap | `scale(0.97)` + `brightness(-0.04)` at `160ms` | Preserves color richness and feels physical |
| Card Depth | Flat `1pt` border / clipped shadow | Dual-layer soft shadow + hairline gradient stroke | Separates hierarchy without heavy outlines |
| Motion | Linear/default springs fighting re-taps | Interruptible `(0.23, 1, 0.32, 1)` `150–240ms` | Rapid re-taps redirect cleanly without snaps |
| Gestures | Threshold-only pop or scroll conflicts | 1:1 tracking + velocity flick + axis/child locks | Matches thumb physics and never blocks sliders |
