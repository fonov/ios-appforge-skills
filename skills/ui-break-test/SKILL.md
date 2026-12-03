---
name: ui-break-test
description: Adversarial mobile layout stress-testing for SwiftUI and Jetpack Compose using DEBUG-only extreme text, RTL/BiDi, overflow, and edge-state fixtures. Use during UI QA, layout polish, localization/RTL audits, card/list/paywall/header verification, or when asked to break-test UI; do not use for unit business logic, backend APIs, or Release-visible UI.
---

# UI Break Test

Expose truncation, clipping, RTL/BiDi bugs, header crowding, and clamping issues before users hit them in production by injecting deterministic **DEBUG-only** worst-case data profiles.

## Strict Safety Invariants

1. **DEBUG-Only Isolation**: All stress fixtures, developer toggles, and stress buttons **must** be wrapped in `#if DEBUG` (iOS) or `BuildConfig.DEBUG` / `debug/` source set (Android). Zero code, strings, or icons may ship in Release builds.
2. **Zero Telemetry Pollution**: Stress fixtures must stay local — never emit stress events to Firebase/GA4/backend funnels or submit synthetic payloads to real APIs.
3. **Detail-View Parity**: Every synthetic list/card stress item that can be tapped open must also supply fallback status/job/detail data under `#if DEBUG` so tapping a stress item tests the detail screen rather than crashing on missing state.

## Six Adversarial Stress Profiles

Include all six profiles when stress-testing lists, cards, headers, paywalls, or localization:

| # | Profile | Realistic Input Pattern | Bugs It Catches |
|---|---|---|---|
| 1 | **Long Unbreakable Token** | German compound (`Donaudampfschifffahrtsgesellschaftskapitaensmuetze2026`), long URL, or unbroken email | Horizontal overflow, missing `lineLimit` / `minimumScaleFactor`, header button collisions |
| 2 | **RTL / BiDi Mix** | Arabic/Hebrew mixed with Latin brand + digits (`إعلان ذكي Pro 2026 — إطلاق الحملة الجديدة الآن`) | Inverted chevrons, flipped progress/numbers, overlapping trailing badges in RTL |
| 3 | **Minimal `"X"` & Empty `0`** | Single-char title `"X"` + empty collection (`0` items) | Collapsed card height, awkward badge centering, unstyled empty state |
| 4 | **Metadata & Numeric Overflow** | 90-char unbroken `#hashtag`, max badges/variants (`4/4`), large counters (`999,999`) | Wrapping pill bars, truncated counters, multi-badge collisions |
| 5 | **Boundary Status** | `99%` interrupted task, failed error banner, max-length duration | Silent rounding/clamping (e.g., `99%` clamped to `95%`), missing error actions |
| 6 | **Tall / Dense Scripts + Dynamic Type** | Thai / Devanagari (`สร้างวิดีโอ... ✨ विज्ञापन...`) + CJK under Accessibility XL font | Top/bottom ascender/vowel/matra clipping (`fixedSize` / `lineHeight` bugs) |

## Workflow & Defect Report

1. Read [references/stress-fixtures-patterns.md](references/stress-fixtures-patterns.md) when adding or updating a `#if DEBUG` stress fixture provider or Dev Menu toggle.
2. Toggle stress fixtures ON in the Simulator/Emulator (and check both light/dark + Accessibility large font or RTL when in scope).
3. Record every visual failure using the table below, fix the underlying layout constraint (never shorten fixture data to hide a bug), and re-verify:

```markdown
| Component | Stress Profile | Observed Break | Root Cause & Fix |
|---|---|---|---|
```
