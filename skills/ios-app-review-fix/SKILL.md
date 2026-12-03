---
name: ios-app-review-fix
description: Use when an iOS app has been rejected, needs App Store Review / Resolution Center diagnostics, requires a Fastlane web-session refresh, needs a planned fix for Apple reviewer feedback, or must be rebuilt, uploaded, and resubmitted to App Review through AppForge gates.
---

# iOS App Review Fix

## Overview

Use this skill for the full AppForge App Store Review rejection loop. It coordinates Fastlane session refresh, Resolution Center evidence, implementation planning, targeted fixes through existing AppForge skills, build/upload, approval-gated resubmission, and durable AppForge lessons.

This is an orchestration skill. Do not duplicate release, subscription, UI polish, localization, screenshot, or build-fix workflows here; route to the owning AppForge skill after the rejection is understood.

## Required Gates

- Start by inspecting the dirty worktree. Preserve useful existing work before new edits unless the user explicitly says otherwise.
- Do not change code, metadata, screenshots, App Store Connect state, or Fastlane secrets before the implementation plan is approved.
- Ask for Apple 2FA confirmation explicitly from the developer only after a non-interactive session check confirms `FASTLANE_SESSION` is missing or expired. Never invoke `Spaceship::Tunes.login` or `fastlane spaceauth` silently inside an agent turn.
- Store refreshed `FASTLANE_SESSION` only in ignored local env files, CI secrets, or Keychain. Never commit it, print it, or send it through chat.
- Treat every App Store Connect mutation as approval-gated. Final `Submit for Review` requires explicit approval after upload/readiness evidence, even when the fix plan was approved earlier.
- If App Review requires a reviewer reply instead of a new binary, draft the reply and stop for approval before publishing.

## Workflow

1. Establish release context:
   - Read `AGENTS.md`, AppForge docs/status files, Fastlane lanes, metadata, version/build, bundle id, supported locales, subscription/paywall state, screenshots, and release reports.
   - Run `git status --short` and identify unrelated dirty work separately from the rejection fix.
   - Use `ios-app-release` for general release state and release rescue rules.

2. Prepare App Store Connect access:
   - Prefer App Store Connect API keys for normal reads and release automation.
   - Use `FASTLANE_USER`/`FASTLANE_SESSION` only for web-session-only operations such as Resolution Center diagnostics, App Privacy fallback, first-subscription attachment, private Iris endpoints, or `produce` fallback.
   - Before any web-session-only action, run `bundle exec fastlane ios check_fastlane_session` (using non-interactive `Spaceship::TunesClient` session validation) when present.
   - Run session-backed Fastlane commands through the user's login shell when possible, for example `zsh -lic 'cd <repo> && bundle exec fastlane ios check_fastlane_session'`, and outside restrictive sandboxes when Keychain access is needed.
   - If the check reports `FASTLANE_SESSION_REFRESH_REQUIRED`, do **not** run `Spaceship::Tunes.login` or `fastlane spaceauth` silently. Ask the developer for explicit confirmation before triggering an interactive Apple 2FA refresh, wait or continue non-session work, and re-run the session check once refreshed.
   - Do not ask the user to paste an Apple ID password into chat. If Fastlane prompts for a password in Codex, stop that run and retry through login zsh/Keychain or ask the user to run the refresh locally.

3. Read the rejection:
   - Query App Store Connect state and the latest App Review / Resolution Center message with existing lanes or read-only diagnostics helpers.
   - Capture exact reviewer issue category, affected version/build, rejection date/time when available, message summary, screenshots/attachments if available, and whether Apple expects a binary change, metadata change, reviewer reply, or manual account action.
   - For copycat, impersonation, or confusing-brand complaints, audit local Fastlane metadata and live App Store Connect localized fields before concluding the issue is only literal text; preserve a Resolution Center reply path asking Apple to identify the confusing field when the user keeps the disputed name.
   - If automation cannot access Resolution Center, stop with the exact credential/session blocker and the safest manual copy/paste request.

4. Classify and route:
   - Metadata/legal/review notes: `ios-app-release`, `ios-app-localization` when locale text changes.
   - Subscription/IAP/paywall/review screenshot: `ios-app-subscription-setup` and `ios-app-paywall-screen`.
   - Privacy/compliance/content rights/pricing/category/age rating: `ios-app-release`.
   - HealthKit entitlement or permission clarity: `ios-app-settings-screen` for a reviewer-visible HealthKit disclosure, plus `ios-app-release` for reviewer notes and metadata.
   - Privacy permission pre-prompts: ensure custom CTA copy is neutral, such as "Continue" or "Next", and does not reuse system-style permission wording such as "Allow Contacts"; state local-only data handling explicitly in reviewer notes when Apple asks.
   - Screenshots/App Store artwork: `ios-app-screenshot-generator` or `ios-app-screenshot-prompts` only when screenshot work is explicitly in scope.
   - Binary/build/signing/ITMS: `build-fix` and `ios-app-release`.
   - UI/feature behavior visible to Apple: `ios-app-ui-polish`, `ultraqa`, or the relevant feature skill.
   - Device family/orientation/iPad/Vision Pro availability: `ios-app-release`.
   - Repeated or systemic workflow gap: record an improvement note for your skills/templates repo after the app-specific fix is understood.

5. Produce an implementation plan and stop:
   - Summarize the Apple complaint in plain language.
   - State the root cause hypothesis, files or App Store settings likely affected, owning skills, verification commands, App Store Connect actions, and expected evidence.
   - Include whether a new build is required.
   - Do not implement until the user approves the plan.

6. Implement after approval:
   - Keep edits scoped to the approved rejection fix.
   - Update every supported locale when user-facing App Store or app strings change.
   - Keep product identifiers, URLs, accessibility identifiers, diagnostics, and intentionally branded names unchanged unless explicitly requested.
   - Update AppForge artifacts such as `docs/stage_status.yaml`, `docs/release_readiness_report.md`, feature matrix, run reports, and release approval packets when applicable.

7. Verify and resubmit:
   - Run the repo's release/build/test gates needed for the fix.
   - For UI, paywall, onboarding, settings, screenshots, or reviewer-visible flows, capture simulator or asset evidence when practical.
   - Upload a new build only when required; otherwise upload metadata/settings only.
   - When the approved plan includes a Resolution Center reviewer reply, publish it through a real session-backed `publish_review_response` lane that creates the draft, calls the private Iris publish action, and reads back evidence. Treat `UI.message`-only or local-draft-only lanes as placeholders that must be fixed before reporting the reply as published.
   - Re-read App Store Connect state after upload/metadata changes.
   - Stop for final approval before `Submit for Review`; after approval, submit and read back version/build state, selected build, release type, and submission status.

8. Preserve lessons:
   - Create or update a compact case diary inside the repository under `docs/review_lessons/`.
   - If the rejection reveals a reusable workflow or template gap, update the smallest owning skill/template instead of relying on chat memory.
   - Record the lesson in the run report and case diary; summarize it in normal prose.

## Required Output

For planning stops, summarize the app, version, rejection, expected action, planned changes, verification, App Store Connect actions, and approval requirement in prose.

For completed runs, summarize changed artifacts, rejection resolution, verification, App Store Connect state, lessons, and the next action in prose.

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml`, confirm all `evidence_files` exist, and verify build/test/metadata gates pass before handing off. Continue only on pass, or after recording an allowed structured exception.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
