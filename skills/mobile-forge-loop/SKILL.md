---
name: mobile-forge-loop
description: Isolated git-worktree experimentation and continuous daily-improvement loop for iOS/Xcode/Tuist apps. Spins up clean worktrees, compiles and stamps side-by-side iOS Simulator builds with unique bundle IDs, display labels, and color-coded badged App Icons without dirtying tracked git files or touching TestFlight/production. Triggers on worktree, mobile-forge-loop, experiment in Simulator, separate bundle ID, parallel feature branch, or automated daily app candidates.
---

# Mobile Forge Loop

Run continuous product improvements and parallel UI/UX experiments in isolated **`git worktree`** checkouts, then install every candidate **side-by-side** onto the booted iOS Simulator with a distinct `CFBundleIdentifier`, short SpringBoard name (`⚡Label`), and burned-in color-coded App Icon badge — leaving `main` 100% clean, unblocked, and shippable at all times.

## Core Principles

1. **Canonical Git Terminology**: Always use standard `git worktree`. Worktrees share a single `.git` object store (`<100ms` branch creation, instant `git merge` / `cherry-pick`, zero remotes needed) while giving each experiment its own directory and Xcode `SimDerivedData`.
2. **Worktree Root**: Create all worktrees outside the main repo root at:
   `${FORGE_WORKTREES_ROOT:-~/Projects/.worktrees}/<repo-name>/<slug>` (branch `<prefix>/<slug>`, e.g. `exp/gestures`, `daily/1120-onboarding-polish`).
   Staying on the same APFS volume lets `cp -cR` clone `SourcePackages` (`~1.4 GB`) in milliseconds with zero duplicate disk blocks and zero SwiftPM lock contention across parallel builds.
3. **Zero Git Pollution (CRITICAL)**:
   - **NEVER** edit tracked `Project.swift`, `*.pbxproj`, `Config/*.xcconfig`, or `Sources/Resources/Assets.xcassets/AppIcon.appiconset/*.png` to change Bundle IDs, Display Names, or App Icons for Simulator testing. Doing so pollutes diffs and breaks App Store Connect builds upon merge!
   - Always build normally, then run `scripts/forge_worktree.py stamp-and-install` (or `build-install`), which clones the built `.app` to `build/WorktreeStamped/`, rewrites `Info.plist` + embedded `PlugIns/*.appex` bundle IDs, compiles a temporary badged copy of `Assets.xcassets` via `xcrun actool`, re-signs inner-to-outer (`*.dylib` -> `*.appex` -> outer `.app`), and installs onto the booted Simulator.
4. **Telemetry Isolation for Worktree Builds**:
   - In apps with Firebase/backend analytics (such as `AppAnalytics.swift`), ensure `Bundle.main.bundleIdentifier?.contains(".wt.") == true` disables Firebase initialization and telemetry flushing so hands-on Simulator experiments never pollute production analytics funnels.
5. **Production Safety Ban (CRITICAL)**:
   - **NEVER** run release TestFlight uploads, `fastlane ios beta*`, `fastlane ios release*`, or backend production deploys from inside an experimental or daily-candidate worktree. Worktrees are strictly local Simulator builds until the user runs `promote`.

---

## CLI Reference (`scripts/forge_worktree.py`)

Path (relative to this skill directory): `scripts/forge_worktree.py`

### 1. Create an Isolated Worktree
```bash
python3 scripts/forge_worktree.py create \
  --repo ~/Projects/my-ios-app \
  --slug gestures \
  --branch-prefix exp \
  --base HEAD
```
What it does:
- Safely runs `git worktree add --no-checkout` at `~/Projects/.worktrees/my-ios-app/gestures` on `exp/gestures` **without** touching `main`'s working tree (even if `main` has uncommitted edits).
- Enables per-worktree `git sparse-checkout` (`extensions.worktreeConfig=true`, `core.sparseCheckout=true` inside the worktree config only) excluding heavy non-source directories (`fastlane/screenshots*/`, `fastlane/previews/`, `fastlane/app-previews/`, `fastlane/creative-assets/`, `fastlane/custom-product-pages/`, `fastlane/in-app-events/`, `fastlane/retention/`, `assets/`, `reports/`, `.appforge/`, `Design/`, `site/`, `qa_reviews/`) so each worktree checks out `<100 MB` of source/config while keeping full Git history intact for merges.
- Copies gitignored local configs (`Config/Secrets.xcconfig`, `Tuist/DevelopmentTeam`, `.env`, `Backend/.env`).
- APFS-clones `build/SimDerivedData/SourcePackages`, `*.xcodeproj`, `*.xcworkspace`, and `Derived/` when available (instant 0 MB copy-on-write without touching `.package.resolved` or creating `~/Library/Developer/Xcode/DerivedData/*` caches). Only runs `tuist generate --no-open` if no `.xcodeproj`/`.xcworkspace` exists or `--regen-project` is passed (e.g. when adding new `.swift` files), and cleans up any generated Xcode `DerivedData` orphan afterward.

### 2. Build, Badge Icon, Stamp & Install Side-by-Side
```bash
python3 scripts/forge_worktree.py build-install \
  --worktree ~/Projects/.worktrees/my-ios-app/gestures \
  --slug gestures \
  --label "⚡Gestures" \
  --badge "GESTURES" \
  --color "#FF5638" \
  --seed-ready \
  --title "Gesture Physics" \
  --summary "Interruptible spring sheet drag and snap detents." \
  --test-step "Swipe the editor drawer halfway and flick back" \
  --test-step "Verify smooth spring settle with no snap glitch"
```
Options:
- `--label`: Short SpringBoard display name (`<= 11` chars avoids truncation, e.g. `⚡Gestures`).
- `--badge`: Bold uppercase pill burned onto the temporary App Icon copy (`GESTURES`).
- `--color`: Hex accent ring & banner color (`#FF5638`, `#0A84FF`, `#BF5AF2`, etc.).
- `--seed-ready`: Pre-seeds `UserDefaults` (`hasCompletedOnboarding=YES`, `debugEntitlementOverride=pro`, `whatsNewSeenVersion`) so tapping the icon opens straight to Home ready for hands-on testing.
- `--udid` / Multi-Simulator Delivery: When `--udid` is omitted, `forge_worktree.py build-install` and `discard` default to `IOS_SIMULATOR_UDID` if set, or target **all** currently booted iOS Simulators (preferring standard iPhones first for build destination) rather than silently picking only one alphabetical simulator. Pass `--udid <UDID>` when intentionally targeting a single Simulator.
- `--title`, `--summary`, `--test-step` (repeatable), `--notes-file`: Injects `FORGE_WORKTREE_TITLE`, `FORGE_WORKTREE_SUMMARY`, `FORGE_WORKTREE_TEST_STEPS`, and `FORGE_WORKTREE_COMMIT` into the stamped `.app` `Info.plist`. When `--summary` is omitted, `forge_worktree.py` auto-populates it from `git log main..HEAD`. Apps supporting `WorktreeTestGuideSheet` automatically show this sheet on first launch and via a debug badge icon.
- `--launch`: Immediately foregrounds the app on the booted Simulator after install.
- `--regen-project`: Re-runs `tuist generate --no-open` / `xcodegen generate` before building (needed only when new `.swift` files or package edits were made) and removes any generated Xcode `DerivedData` orphan.
- `--lean-build` / `--no-lean-build`: Enabled by default (`--lean-build`); prunes `<worktree>/build/SimDerivedData/Build` (plus intermediate index/module caches) and `<worktree>/build/WorktreeStamped` after successful `xcrun simctl install` so finished worktrees stay tiny on disk.
- Built-in locks: `/tmp/forge_xcodebuild_slot_{0,1,2}.lock` caps parallel builds at 3, and `/tmp/forge_simctl.lock` serializes Simulator installs.

### 3. List Active Worktrees & Simulator Apps
```bash
python3 scripts/forge_worktree.py list \
  --repo ~/Projects/my-ios-app
```

### 4. Promote (Accept into `main`) or Discard
```bash
# Merge into main (--no-ff), uninstall Simulator .wt app, remove worktree & branch:
python3 scripts/forge_worktree.py promote \
  --repo ~/Projects/my-ios-app \
  --slug gestures

# Reject experiment, uninstall Simulator .wt app, delete worktree & branch:
python3 scripts/forge_worktree.py discard \
  --repo ~/Projects/my-ios-app \
  --slug gestures
```
*Note: `promote` refuses cleanly if `main` has uncommitted changes — commit or stash `main` first before merging.*

---

## Standard Experiment & Daily-Loop Workflow

1. **Create worktree** (`scripts/forge_worktree.py create ...`).
2. **Read target repo rules & source of truth** (`AGENTS.md`, `docs/app_blueprint*.yaml`, `DECISIONS.md`) inside `<worktree>`.
3. **Implement focused improvement** inside `<worktree>`:
   - Prefer editing existing `.swift` files cleanly; if you add new `.swift` files, pass `--regen-project` to `build-install`.
   - For UI/UX experiments, follow `mobile-ui-craft` (tactile feedback, interruptible transitions, choreography, 1:1 gestures) and stress-test layout changes with `ui-break-test` under `#if DEBUG`.
   - Maintain localization parity across all supported locales for any new user-facing string (or keep debug toggles under `#if DEBUG`).
   - Keep analytics disabled when `bundleIdentifier.contains(".wt.")`.
   - Never weaken core render, audio, or timeline invariants.
4. **Commit cleanly on the worktree branch** (`git status --short` in `<worktree>` must be empty).
5. **Run `build-install --seed-ready`** so the badged app lands on the Simulator right beside your production debug build.
6. **Report to user**: Give the Simulator icon name (`⚡...`), color/badge, bundle ID, branch, exact 3-tap verification checklist, and one-line `promote` / `discard` commands.

---

## Android Support

`scripts/forge_worktree.py` auto-detects Android repositories (`app/build.gradle.kts` present) and adapts every subcommand automatically:

- **Sparse Checkout & Local Secrets**: Excludes `/fastlane/metadata/`, `/fastlane/screenshots/`, `/fastlane/previews/`, `/Design/`, `/automation/`, `/assets/`, `/reports/`. Copies gitignored local config/signing files when present (`app/google-services.json`, `local.properties`, `keystore/keystore.properties`, `keystore/*.jks`).
- **Emulator-Only Safety Guardrail**: `build-install`, `list`, `promote`, and `discard` target booted Android emulators (`emulator-*`, preferring `Pixel_9_API_34`) and **never touch physical USB devices** unless `--serial <usb_serial>` is explicitly passed.
- **Icon & Property Stamping (`-Pworktree*`)**: Stamps colored `.webp` adaptive foreground & mipmap icons via Pillow into `app/build/generated/worktreeRes/` (`drawable-nodpi/ic_launcher_foreground.webp`, `mipmap-xxxhdpi/ic_launcher.webp`, `mipmap-xxxhdpi/ic_launcher_round.webp`) so AAPT2 never sees duplicate `.png`/`.webp` resources, and invokes:
  ```bash
  ./gradlew :app:assembleDebug \
    -PworktreeSlug=<slug> -PworktreeLabel=<label> -PworktreeBadge=<badge> \
    -PworktreeColor=<hex> -PworktreeTitle=<title> -PworktreeSummary=<summary> -PworktreeTestSteps=<steps>
  ```
- **Default Branch Auto-Detect**: `promote` automatically merges into `master` or `main` depending on the target repository.
- **No Play Internal Uploads from Worktrees**: Ensure your `Application` class disables Firebase Analytics/Crashlytics on `BuildConfig.IS_WORKTREE_BUILD`, and never run Play Store / `fastlane` uploads from inside worktrees.
