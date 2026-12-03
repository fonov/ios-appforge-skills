---
name: ios-app-growth-review-prompt
description: Use when an iOS app needs an in-app rating, review, feedback, or support prompt after a meaningful user action, including StoreKit review requests, custom pre-review modals, cooldowns, fallback feedback routes, localization, or dev/test triggers.
---

# iOS App Growth Review Prompt

## Overview

Build a reusable review/feedback flow that asks at the right moment, avoids spam, and gives dissatisfied users a support path instead of pushing them directly to App Store review.

Use this as an `ios-app-build` subflow when the prep handoff defines meaningful actions or when an app needs a reusable growth/review prompt.

## Required Inputs

- App meaningful actions and success moments.
- Current onboarding/paywall/core-flow state.
- Supported locales.
- Support URL or support email.
- Existing analytics/status hook style, if any.
- Existing development menu/testing hooks, if any.

## Workflow

1. Read `docs/app_manifest.yaml`, `docs/stage_status.yaml`, `docs/growth_hooks.yaml`, and the implementation handoff when present.
2. Identify one or more meaningful actions that prove user value. Do not trigger on first launch, first paywall view, or before the user has completed a useful action.
3. Add or update a review prompt coordinator with:
   - cooldown by date/count;
   - max prompt count;
   - app version gate when useful;
   - user satisfaction pre-prompt when requested;
   - StoreKit `requestReview` or `requestReview(in:)`;
   - fallback support/feedback route.
4. Add localized strings for modal title/body/actions and fallback feedback copy.
5. Add a dev/test trigger, preferably through the existing Development Menu.
6. Add analytics/status hooks only through a neutral protocol or no-op adapter unless the app already has a concrete analytics system.
7. Verify via simulator/manual trigger and confirm the prompt can be invoked without breaking navigation.

## Guardrails

- Do not request review before a meaningful success moment.
- Do not show repeated prompts without cooldown.
- Do not block core app usage behind review.
- Do not fake App Store review UI.
- Do not add a third-party analytics SDK just for this flow.
- Do not hardcode one locale only when the app has multiple locales.

## Required Output

- SwiftUI review prompt coordinator or reusable flow.
- Documented trigger points in `docs/growth_hooks.yaml` or the run report.
- Localization keys and locale coverage status.
- Dev/test trigger status.
- Verification notes.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off to another skill. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
