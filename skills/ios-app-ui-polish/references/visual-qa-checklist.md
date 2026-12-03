# iOS App UI Polish Visual QA Checklist

## Inputs

- Current screenshot or reproducible screen state.
- Target screenshot, design reference, or written acceptance criteria.
- Device and orientation.
- Relevant feature state: loading, empty, populated, free, Pro, error, permission, or offline.

## Inspection

- Identify the owning SwiftUI view/component.
- Find shared theme, spacing, typography, and helper components before adding local styling.
- Check safe-area, keyboard, scroll, dynamic type, and long-copy behavior when relevant.
- Map gesture ownership for sheets, swipe rows, scroll views, and draggable surfaces.

## Verification

- Capture the target screen after the change when visual proof is useful.
- Use targeted UI tests for repeatable gesture or navigation bugs.
- Add accessibility identifiers when they provide stable test handles for the specific issue.
- Report unresolved visual risks with exact screen states.

## Before/After Evidence

- Target reference path or description.
- Current screenshot path when available.
- Updated screenshot path when available.
- Device, simulator, orientation, and feature state.
- Visible acceptance criteria pass/fail notes.
- Remaining polish risks.
