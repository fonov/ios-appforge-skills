---
name: ios-app-qa-fix
description: Use after an AppForge v3 internal TestFlight build when the user provides QA feedback as chat notes, screenshots, or narrated video. Normalizes feedback into qa_reviews/{id}/review.yaml, fixes app-specific issues, reruns affected gates and Golden Path when needed, and writes docs/qa_fix_report.md.
---

# iOS App QA Fix

## Role

Use this skill after TestFlight handoff when the user reports bugs or polish issues from testing a concrete app build. This is product QA, not App Store rejection handling.

## Intake

Accept chat notes, screenshots, or narrated video. Convert messy feedback into:

```text
qa_reviews/<id>/review.yaml
qa_reviews/<id>/review.md
docs/qa_fix_report.md
reports/appforge-gates/qa-fix-*.json
```

Ask only when an issue cannot be reproduced or classified from available evidence.

## Queue Schema

Each item needs:

- ID.
- Severity: `BLOCKER`, `P0`, `P1`, or `P2`.
- Area: `functional`, `ui`, `copy`, `asset`, `monetization`, `release`, or `performance`.
- Actual behavior.
- Expected behavior.
- Reproduction steps.
- Evidence.
- Owning skill.
- Affected contracts.
- Golden Path rerun decision.
- Verification commands.
- Status.

## Fix Loop

For each issue:

1. Reproduce or document why reproduction is not possible.
2. Patch the smallest coherent app-specific change.
3. Run targeted verification.
4. Run affected AppForge skill gate.
5. Rerun Golden Path if the issue touches launch, home/core route, primary action, persistence, monetization gating, or extension behavior needed by the product promise.
6. Update the queue item status.
7. Write `docs/qa_fix_report.md`.
8. **Optional Post-Patch Background TestFlight Upload**: When the repository provides `./Scripts/background_testflight.sh` or `fastlane ios beta_bg`, launch it in a detached background process (`nohup ... &`) after code/UI fixes and unit/smoke tests pass so a fresh TestFlight build uploads without blocking the final response.

For forked, cloned, or retargeted apps, compare against the source app before changing runtime code when the user says the flow worked upstream. Preserve approved UI, copy, metadata, and identity changes, but treat drift in entitlements, `Info.plist` permissions, app groups, local storage/model artifact paths, backend initialization, built-in registries, and delegate/provider wiring as likely regressions until proven intentional.

## Reusable Lessons

Record reusable patterns in the project's docs or skills repository when the issue reveals a systemic gap:

- repeated bug across apps;
- weak scaffold default;
- missing validator;
- CLI or workflow gap;
- Golden Path failed to prove core value;
- monetization branch confusion;
- release gate allowed bad state.

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml`, confirm `docs/qa_fix_report.md` and unit/Golden Path tests pass, and confirm all `evidence_files` exist before handing off.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
