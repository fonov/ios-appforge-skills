---
name: ios-app-retarget
description: Use when retargeting an existing iOS app from one domain to another while preserving its architecture, runtime behavior, entitlements, permissions, navigation shape, onboarding, paywall, settings, StoreKit pattern, screenshot flow, and feature archetype instead of rebuilding a new app from scratch.
---

# iOS App Retarget

Use this skill when a source app should become a target app with the same product archetype and architecture, but different identity, domain content, copy, metadata, sample data, and localization references.

## Required Inputs

- source_app
- target_app
- source_repo
- target_repo or target branch
- source archetype
- target domain
- target `app_manifest.yaml`
- elements to preserve
- elements to replace

## Preserve By Default

- architecture
- runtime backend and initialization behavior
- entitlements, app groups, capabilities, and `Info.plist` privacy permissions
- local persistence, downloaded asset, model, and cache paths
- built-in registries, providers, and feature wiring
- navigation shape
- onboarding structure
- paywall structure
- settings structure
- screenshot generation flow
- StoreKit pattern
- feature archetype

## Replace By Default

- app name
- bundle id
- domain entities
- copy
- App Store metadata
- icon direction
- screenshot text
- sample data
- localization references

## Forbidden Behavior

- Do not create unrelated new architecture.
- Do not create a second app inside the same repo unless explicitly requested.
- Do not delete source app logic without approval.
- Do not remove entitlements, privacy usage strings, app group identifiers, local network/Bonjour entries, built-in registries, backend delegates, or model/storage paths unless the retarget plan explicitly approves that functional change.
- Do not reinterpret retargeting as new app creation.
- Do not include real existing app names in reusable docs or evals.

## Upstream Parity Check

When the target repo is a fork or UI retarget of a working source app:

1. Diff the target against the source before changing runtime code.
2. Classify differences as `identity`, `copy`, `visual`, `metadata`, or `runtime`.
3. Treat `runtime` differences as suspicious unless the retarget plan requested them.
4. Before release or QA handoff, prove that source-critical runtime paths still work: launch, primary action, persistence, extension/app group sharing, permissions, backend initialization, and downloaded large assets or model artifacts.
5. If a user reports "this worked upstream", start from the source implementation and revert only the unintended runtime drift, not the approved visual or product-identity changes.

## Required Audits

- Scope-drift audit against the retarget plan (`identity`, `copy`, `visual`, `metadata`, `runtime`)
- Feature-completeness audit against `docs/feature_matrix.yaml`

## Required Outputs

- target `app_manifest.yaml`
- retarget plan
- `feature_matrix.yaml`
- upstream parity notes in `docs/retarget_plan.md` or `docs/qa_fix_report.md` when the target is a fork
- `run_report.md`
- `stage_status.yaml`

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml`, confirm all `evidence_files` exist, and verify the build and Golden Path tests pass before handing off to another skill. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
