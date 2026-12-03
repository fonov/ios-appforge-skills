---
name: ios-app-home-quick-actions
description: Use when an iOS app needs Home Screen quick actions, UIApplicationShortcutItem setup, static or dynamic shortcuts, localized shortcut titles/subtitles, SwiftUI routing from launch shortcuts, retention/help actions, feedback actions, or simulator/device verification.
---

# iOS App Home Quick Actions

## Overview

Add reusable Home Screen quick actions that route users to useful app entry points and support retention/feedback without adding fragile app-specific shortcuts too early.

Use this as an `ios-app-build` subflow for production apps unless the app context explicitly says Home Screen quick actions are not useful.

## Required Inputs

- Primary app action or continue/resume destination.
- Feedback/support route.
- Retention/help destination.
- Supported locales.
- App launch routing architecture.
- Existing navigation state model.

## Default Actions

- `continue` or one app-specific primary action.
- `give_feedback`.
- One product-safe retention/help action, such as `open_today`, `add_entry`, `view_progress`, `open_tips`, `settings`, `help`, or `delete_warning`, chosen from the real app workflow.

## Workflow

1. Read `docs/app_manifest.yaml`, `docs/stage_status.yaml`, the implementation handoff, and existing app launch routing.
2. Choose static shortcuts for stable universal routes; choose dynamic shortcuts only when app state changes the available shortcut set.
3. Add shortcut definitions with localized title/subtitle strings.
4. Add a SwiftUI-compatible router that captures launch shortcut intent and routes after app state is ready.
5. Add fallback behavior when onboarding, paywall, or data loading blocks the target route.
6. Verify route handling through simulator/device where possible and document any manual verification gap.

## Guardrails

- Do not add novelty shortcuts that are not useful from the Home Screen.
- Do not route before app state/navigation is initialized.
- Do not hardcode user-facing shortcut strings in one language for localized apps.
- Do not add uninstall-prevention copy as a blind universal shortcut. A retention shortcut is allowed when it maps to a real help, support, backup/export, or delete-risk explanation screen for this app.
- Do not copy default shortcut labels blindly; check app references, onboarding jobs, and existing navigation before choosing shortcut titles.
- Do not add App Store review publishing or external service calls from quick actions.

## Retention / Delete-Warning Pattern

Use this pattern when the app has user-created local data, recordings, pets, habits, palettes, prompts, or other content that could be lost if the user deletes the app:

- `help`: title like `Need help with the app?`; route to help/support.
- `bugs_or_issues`: title like `Bugs or issues?`; route to feedback/support.
- `do_not_delete`: title like `Do not delete app!`; route to a short retention/help screen.
- `delete_warning`: title like `Delete Warning!`; subtitle should name the concrete data at risk, for example `All pets and care history will be lost`.

Keep this as a real utility pattern, not guilt copy. The destination should tell users what they lose, how to export/backup if available, and how to contact support.

## Required Output

- Shortcut definitions.
- App launch routing integration.
- Localization keys and locale coverage status.
- Verification notes.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml` and confirm all `evidence_files` exist before handing off to another skill. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
