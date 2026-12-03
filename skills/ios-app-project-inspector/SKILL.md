---
name: ios-app-project-inspector
description: Use when an iOS AppForge app repository is missing APPFORGE_CHECKLIST.yaml, has a stale checklist, or needs project status reconstructed from repository artifacts before implementation or release work.
---

# iOS App Project Inspector

## Overview

Restore the root readiness layer for an iOS app repository. This skill inspects existing app artifacts and evidence, recreates `APPFORGE_CHECKLIST.yaml` when missing or stale, regenerates `APPFORGE_CHECKLIST.md`, and leaves unknown readiness as `UNVERIFIED`.

## Workflow

1. Confirm the repository is an iOS AppForge-structured app repo. Accept any of these signals:
   - root `AGENTS.md` or `docs/app_blueprint_contract.yaml`;
   - `docs/app_manifest.yaml`;
   - Tuist or Fastlane files such as `Project.swift` or `fastlane/Fastfile`.
2. Read current status artifacts when present:
   - `APPFORGE_CHECKLIST.yaml`;
   - `docs/stage_status.yaml`;
   - `docs/app_manifest.yaml`;
   - `docs/feature_matrix.yaml`;
   - Fastlane metadata, screenshots, App Preview scenarios, StoreKit config, and Swift modules.
3. Infer completed stages only from concrete repository evidence (files, test outputs, Fastlane/ASC reports). Never mark a stage `PASS` or `DONE` from memory or intent alone.
4. If `APPFORGE_CHECKLIST.yaml` is missing, stale, or inconsistent with `docs/stage_status.yaml`, create or refresh `APPFORGE_CHECKLIST.yaml` and `APPFORGE_CHECKLIST.md` using the schema in `references/checklist-schema.yaml`.
5. Evaluate applicability rules from `references/checklist-schema.yaml` against `docs/app_manifest.yaml` and `docs/app_blueprint_contract.yaml` (e.g., mark monetization/subscription skills `SKIPPED` for `free_no_iap` / `paid_upfront` apps).
6. For the skill or stage that just completed, verify its `appforge-checklist.yaml` items and `evidence_files` directly from repository artifacts.
7. Set `global_readiness.blocking_skills` from applicable skills with `FIX_REQUIRED` or `BLOCKED`.
8. Report the exact next action as the first applicable skill whose status is not `PASS`, `BYPASSED`, `SKIPPED`, or an allowed `USER_OWNED` exception.

## Output

- Updated `APPFORGE_CHECKLIST.yaml`.
- Regenerated `APPFORGE_CHECKLIST.md`.
- A concise summary of current stage, global verdict, blocking skills, and next action.

## References

- Checklist schema: `references/checklist-schema.yaml`

## Self-Verification Gate

- Unknown or missing evidence must remain `UNVERIFIED`.
- Verify `APPFORGE_CHECKLIST.yaml` matches `references/checklist-schema.yaml` stage names, status values, and gate verdicts.
- Do not restructure an existing app repo into a new layout; only restore the status layer for repos that already follow the workflow artifacts.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
