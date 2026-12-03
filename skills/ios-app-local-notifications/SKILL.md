---
name: ios-app-local-notifications
description: Use when an iOS app needs local notification permission timing, delayed opt-in prompts, recurring reminders, notification categories/actions, localized notification copy, cancellation/rescheduling, or development menu testing hooks without remote push infrastructure.
---

# iOS App Local Notifications

## Overview

Add privacy-safe local notifications that invite users back after a meaningful action. This skill is for `UserNotifications` local reminders only, not APNs or server push.

Use this as an `ios-app-build` subflow when the prep handoff includes reminders, recurrence, habit loops, schedule-based return prompts, or notification testing needs.

## Required Inputs

- User job that justifies a reminder.
- Permission timing moment.
- Recurring action or schedule.
- Supported locales.
- Existing app settings/development menu structure.
- Any quiet hours, category/action, or cancellation requirements.

## Workflow

1. Read `docs/app_manifest.yaml`, `docs/stage_status.yaml`, `docs/notification_plan.yaml`, and the implementation handoff when present.
2. Define when permission can be requested. Prefer after a meaningful action or explicit reminder setup; do not ask on first launch.
3. Add or update a local notification coordinator with:
   - authorization status checks;
   - delayed prompt support;
   - recurring schedule creation;
   - cancellation and reschedule methods;
   - notification identifiers that can be safely replaced.
4. Add localized title/body/action labels.
5. Add Settings and Development Menu hooks for permission status, schedule test, and clear pending notifications.
6. Verify by scheduling a short-delay test notification in a debug/dev path and inspecting pending requests where practical.

## Guardrails

- Do not assume remote push/APNs.
- Do not request notification permission before the user understands the value.
- Do not schedule duplicate recurring notifications with unstable identifiers.
- Do not hardcode notification copy in one language for localized apps.
- Do not send sensitive personal data in notification content unless the product explicitly requires it and privacy docs cover it.

## Required Output

- Local notification coordinator.
- Permission trigger point.
- Recurring schedule plan.
- Localization keys and locale coverage status.
- Development Menu test hook.
- Verification notes.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off to another skill. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
