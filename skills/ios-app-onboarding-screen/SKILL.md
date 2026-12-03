---
name: ios-app-onboarding-screen
description: "Use when designing, building, refactoring, or reviewing a SwiftUI iOS onboarding or first-run flow governed by an approved AppForge v5 visual direction."
---

# iOS App Onboarding Screen

## Overview

Build the onboarding declared by the approved v5 contract. The selected direction decides whether onboarding exists, its topology, media treatment, component language, motion, and CTA placement. Bundled layouts are optional examples only.

## Reference-First Override

Approved user decisions and references outrank reusable examples. When the contract says there is no onboarding, do not add one; a splash, automatic offer, permission primer, or daily reward remains its own route. StoreKit truth, safe-area behavior, Dynamic Type, VoiceOver, readable contrast, and 44-point targets remain mandatory.

## Workflow

Use the `design.ui_kit.strategy` and app-owned recipes declared by the contract. Native, app-owned custom, existing, and ComponentsKit controls are valid only when selected. Do not add ComponentsKit or force a full-bleed hero, cards, benefit rows, bottom fade, or fixed CTA as an unconditional dependency.

1. Require schema v5, selected-direction approval, and blueprint approval before product-screen SwiftUI. Inspect `design`, onboarding `design_acceptance`, first-run state, routes, permission timing, and current evidence. Older schemas return `MIGRATION_REQUIRED`.
2. Implement exactly the approved screen sequence and interaction model; one screen, multi-step, paged, conversational, setup-first, or no onboarding are all valid.
3. If the contract selects the bundled stretchy-hero example:
   - begin at the top edge with `TopSafeAreaBackground()` and no visible safe-area gap;
   - use `StretchyHeroBanner` with a named scroll `coordinateSpace`;
   - stretch on overscroll via `GeometryReader` + positive `minY`;
   - add a bottom fade from transparent to the app background;
   - do not overlay app names, subtitles, captions, or decorative text on the hero unless the user explicitly requests it;
   - generate hero assets with GPT Image 2.0 via `imagegen` and save light and dark hero variants into `.xcassets`.
4. If the contract selects the bundled hero/content example, its optional order is:
   - concise app/product title;
   - one short subtitle focused on the user value;
   - 3-4 benefit rows with SF Symbols or app-native icons;
   - fixed bottom Continue CTA in `safeAreaInset(edge: .bottom)`.
   - The fixed CTA's full visual rectangle must be tappable, including left/right edges. For custom `.plain` SwiftUI buttons, add `contentShape(Rectangle())` to the padded label and `contentShape(RoundedRectangle(...))` to the button/background container.
5. Follow the onboarding `design_acceptance` hierarchy, permitted component roles, states, interactions, navigation destinations, safe-area behavior, overflow policy, and evidence requirements. Full-bleed content is permitted when approved and when controls/text remain safe, readable, and accessible.
6. Route Continue through the app's real first-run path, usually paywall or setup, and persist completion through `@AppStorage` or the app's preference store.
   - Route according to the declared monetization and navigation contract. Never introduce a paywall path for `paid_upfront` or `free_no_iap` apps.
7. Add stable accessibility identifiers for UI tests and preserve existing identifiers where tests depend on them.
8. When generating a new hero, use your configured image generation tool (Antigravity `image-generator` subagent, Cursor `GenerateImage`, Codex `image_gen`, or the OpenAI Images API); save the chosen asset into the app's `.xcassets` folder and never reference an image only from a temporary generation path.
9. Verify every declared state and appearance, accessibility identifiers, Dynamic Type, VoiceOver order, Reduce Motion fallback, touch targets, safe areas, overflow, navigation, and screenshots before calling the flow complete.
10. When onboarding is a key screen, record at least two implement/simulator-screenshot/critique/improvement iterations. A working first pass is not final.

## Release-Ready Checklist

Before release handoff, verify onboarding on the smallest supported iPhone, the largest supported iPhone, and both light/dark appearances when supported:

- media and content follow the approved safe-area policy without accidental status-bar or home-indicator overlap;
- every required control remains visible, fully tappable across its visual rectangle, and does not cover required content;
- Continue routes according to monetization mode: subscription apps may route to paywall, while paid-upfront apps open the app directly and cannot show paywall, restore, trial, or upgrade paths;
- no onboarding text is clipped, overlapped, too low contrast, or resized by viewport width.

When a screenshot exists, run the deterministic UI polish gate (from `ios-app-ui-polish`) before release:

```bash
python3 scripts/screenshot_static_qa.py --image <onboarding-screenshot.png> --profile onboarding
```

Safe-area, clipped-text, overlap, and CTA coverage failures are release blockers.

## Reference Pattern

Read `references/stretchy-hero-pattern.md` or `references/gym-onboarding-pattern.md` only when the approved contract selects a compatible example. They are adapters, not canonical hierarchy.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off to another skill. Do not continue the pipeline when required checks fail unless an explicit `BYPASSED` or `USER_OWNED` exception is documented.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
