---
name: ios-app-blueprint-lite
description: Use for AppForge v5 new-app planning after product and visual research and before any product-screen SwiftUI implementation.
---

# iOS App Blueprint Lite

## Role

Use this skill after `ios-app-forge` source capture and before build work for a new AppForge v5 app. It turns product research, visual research, three divergent design directions, the user's selected direction, monetization, and constraints into the unified app contract.

Do not generate legacy prepare files for new v5 apps. Schema v1-v4 projects remain inspectable, but strict build, theme, UI-polish, and release work return `MIGRATION_REQUIRED` until explicitly migrated or re-blueprinted as v5.

## Inputs

- User idea or research dossier.
- App Store / Google Play / competitor walkthrough artifacts when present.
- Monetization preference when known.
- Approved visual references, identity direction, palette, or existing design system when known.
- Special constraints and non-copy boundaries.

## Outputs

Create or update:

```text
docs/app_blueprint.md
docs/app_blueprint_contract.yaml
docs/golden_path.yaml
docs/blueprint_gate_report.json
reports/appforge-gates/blueprint-check.json
docs/stage_status.yaml
```

The machine-readable contract must use `schema_version: 5`, top-level `design` (not `theme`), and exactly one monetization mode:

```text
free_no_iap
paid_upfront
freemium_subscription
freemium_non_consumable
consumable_iap
```

## Required Decisions

Lock these before implementation:

- Development mode: `appforge_native` or `reference_first`.
- Product promise.
- Primary user and core job.
- V1 in/out of scope.
- Screen map and route IDs.
- Required accessibility IDs.
- Monetization branch.
- Visual research sources, category clichés, and non-copy boundaries.
- Exactly three substantially different visual directions. Each direction defines identity principles, typography, palette, geometry, component language, navigation, imagery, motion, and key-screen concepts. A palette swap is not a separate direction.
- One selected direction with explicit user approval, approval timestamp, and rationale. Keep approval false in autonomous mode unless that mode was explicitly requested.
- Identity principles and prohibited generic/copy patterns.
- Semantic light/dark palettes and token names.
- Typography, spacing, density, surfaces, radii, and elevation.
- App-owned UI-kit strategy (`native`, `custom`, `existing`, or `componentskit`) and semantic component recipes.
- Motion, feedback, gesture, interaction, navigation, and platform conventions.
- Dynamic Type, contrast, VoiceOver, Reduce Motion, minimum touch target, safe-area, and overflow rules.
- Verification states, appearances, and screenshot expectations.
- Key screens and a minimum of two implement/screenshot/critique/improvement iterations before visual completion.
- Asset policy.
- Exactly one Golden Path.

Every screen, including Settings, Profile, Support, Paywall, About, and Onboarding when present, must include `design_acceptance` with hierarchy/layout intent, permitted component roles, states, interactions, navigation destinations, accessibility IDs, safe-area behavior, overflow behavior, and visual evidence. Screen topology and presentation are app decisions: do not inject fixed card, footer, section-order, full-bleed, or reusable screen patterns unless the approved contract selects them.

Approved user decisions, the selected direction, and approved references outrank AppForge examples. Reusable patterns and ComponentsKit are optional adapters. The contract must still enforce coherent navigation, platform behavior, StoreKit/legal/permission truth when applicable, state correctness, accessibility, safe areas, and rigorous build/test/screenshot verification.

Do not implement product-screen SwiftUI until `design.visual_research.status=complete`, three direction signatures are distinct, `design.selected_direction.approved_by_user=true`, and the blueprint is approved. The neutral scaffold shell is not a visual implementation.

For `reference_first`, encode which reference artifacts govern flow, layout, motion, and interaction density. Generic AppForge screen patterns are fallback guidance only. Do not convert a reference rebuild into a standard AppForge layout when the observed behavior is clear. Keep compliance, accessibility, StoreKit truth, security, and non-copy boundaries mandatory.

## Gate

Validate `docs/app_blueprint_contract.yaml` against `references/app_blueprint_contract.schema.yaml` and confirm all required sections (`app`, `product`, `monetization`, `navigation`, `screens`, `design`, `golden_path`) are complete.

`approved_by_user` must remain `false` until the user explicitly approves the blueprint. After approval, do not change product meaning, monetization, screen map, asset policy, or Golden Path without a new blueprint approval.

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm `docs/app_blueprint_contract.yaml`, `docs/app_blueprint.md`, and `docs/golden_path.yaml` are synchronized before handing off to another skill.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
