# iOS AppForge Skills

**27 self-contained AI agent skills for taking native SwiftUI iOS apps from idea to App Store.**

[![Skills](https://img.shields.io/badge/Skills-27-111827?style=flat-square)](#skill-catalog)
[![License: MIT](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](./LICENSE)
[![Platform](https://img.shields.io/badge/SwiftUI-iOS%2017%2B-F06430?style=flat-square&logo=swift&logoColor=white)](#skill-catalog)
[![Agents](https://img.shields.io/badge/Works%20With-Claude%20Code%20%7C%20Codex%20%7C%20Cursor%20%7C%20Antigravity-2563EB?style=flat-square)](#quick-start)

Built and battle-tested over six months while shipping 18 native iOS apps to the App Store, including [Money Printer Turbo](https://github.com/fonov/MoneyPrinterTurbo-IOS). Every skill follows the open [`SKILL.md`](https://agentskills.io/) specification and works standalone with zero external control-plane dependencies.

---

## Pipeline Overview

```mermaid
flowchart LR
    P1["1. Discovery & Blueprint<br/>(forge -> blueprint-lite)"] --> P2["2. Core Build & Screens<br/>(build, onboarding, paywall, settings, icon)"]
    P2 --> P3["3. Growth, L10n & Backend<br/>(review prompt, notifications, quick actions, l10n, railway)"]
    P3 --> P4["4. UI Craft, QA & Diagnostics<br/>(ui-craft, break-test, ui-polish, qa-fix, inspector)"]
    P4 --> P5["5. Store Assets & Previews<br/>(screenshot prompts, generator, preview video)"]
    P5 --> P6["6. Subscriptions & Release<br/>(subscription-setup, release, review-fix)"]
    P2 -. "Parallel Simulator Experiments" .-> P7["7. Isolated Worktrees<br/>(mobile-forge-loop)"]
    P7 -. "promote" .-> P4
```

---

## Quick Start

### Option 1: Universal Skills CLI (`npx skills`)

Works across Claude Code, OpenAI Codex, Cursor, Antigravity, OpenCode, and Windsurf:

```bash
# Install all 27 skills
npx skills add fonov/ios-appforge-skills

# Or install a single skill globally
npx skills add fonov/ios-appforge-skills@ios-app-paywall-screen -g
```

### Option 2: Claude Code Plugin Marketplace

```bash
/plugin marketplace add fonov/ios-appforge-skills
/plugin install ios-appforge@fonov-ios-appforge
```

### Option 3: Local Installer (`install.sh`)

```bash
git clone https://github.com/fonov/ios-appforge-skills.git
cd ios-appforge-skills

# Install into a specific harness (claude | codex | antigravity | cursor | agents | all)
./install.sh --target claude
./install.sh --target all --mode copy

# Or install a subset
./install.sh --target codex --skills ios-app-paywall-screen,mobile-ui-craft,ui-break-test
```

### Option 4: Manual Copy

Copy any folder from [`skills/`](./skills) into your agent's skills directory (for example `~/.claude/skills/`, `~/.codex/skills/`, `~/.gemini/antigravity/skills/`, `~/.cursor/skills/`, or `~/.agents/skills/`).

---

## Skill Catalog

### 1. Discovery & Architecture (2)

| Skill | Purpose | Bundled Assets |
| --- | --- | --- |
| [`ios-app-forge`](./skills/ios-app-forge/SKILL.md) | Research an app idea or competitor URL/walkthrough, classify facts vs. estimates, and prepare clean v5 inputs | Research & competitor contracts |
| [`ios-app-blueprint-lite`](./skills/ios-app-blueprint-lite/SKILL.md) | Turn research and three divergent visual directions into an approved `app_blueprint_contract.yaml` and Golden Path | Contract YAML schema & template |

### 2. Core Build & Screens (6)

| Skill | Purpose | Bundled Assets |
| --- | --- | --- |
| [`ios-app-build`](./skills/ios-app-build/SKILL.md) | Build or adapt a modular Tuist + SwiftUI iOS 17+ app from the approved v5 contract | Project, Tuist, Fastlane checklists & defaults |
| [`ios-app-onboarding-screen`](./skills/ios-app-onboarding-screen/SKILL.md) | Contract-driven SwiftUI onboarding flows, accessibility identifiers, and safe-area checks | Stretchy hero & layout adapter refs |
| [`ios-app-paywall-screen`](./skills/ios-app-paywall-screen/SKILL.md) | StoreKit 2 paywalls compliant with Apple Guideline 3.1.2 (pricing prominence, fixed trials, restore, legal links) | Paywall pattern ref & checklist |
| [`ios-app-settings-screen`](./skills/ios-app-settings-screen/SKILL.md) | Contract-driven Settings, Profile, Support, subscription status, legal links, and `#if DEBUG` Developer Menu | Settings pattern ref |
| [`ios-app-icon`](./skills/ios-app-icon/SKILL.md) | Prompt, generate, and install edge-to-edge `1024x1024` opaque icons into `Assets.xcassets` | Asset catalog insertion guide |
| [`ios-app-retarget`](./skills/ios-app-retarget/SKILL.md) | Retarget an existing iOS codebase to a new domain while preserving entitlements, StoreKit, and runtime parity | Checklist contract |

### 3. Growth, Localization & Backend (5)

| Skill | Purpose | Bundled Assets |
| --- | --- | --- |
| [`ios-app-growth-review-prompt`](./skills/ios-app-growth-review-prompt/SKILL.md) | Cooldown-gated `SKStoreReviewController` / `requestReview` prompts, pre-review triage, and feedback fallback | Checklist contract |
| [`ios-app-local-notifications`](./skills/ios-app-local-notifications/SKILL.md) | Permission priming, recurring `UNUserNotificationCenter` reminders, localized copy, and debug triggers | Checklist contract |
| [`ios-app-home-quick-actions`](./skills/ios-app-home-quick-actions/SKILL.md) | Static/dynamic `UIApplicationShortcutItem` Home Screen quick actions and SwiftUI deep-link routing | Checklist contract |
| [`ios-app-localization`](./skills/ios-app-localization/SKILL.md) | Multi-locale key parity, format-placeholder parity, `plutil -lint`, StoreKit & Fastlane metadata sync | Checklist contract |
| [`ios-app-backend-railway`](./skills/ios-app-backend-railway/SKILL.md) | FastAPI + PostgreSQL + Alembic backend with App Attest, StoreKit JWS, quotas, OpenAPI contract, and Railway deploy | Checklist contract |

### 4. UI Craft, QA & Diagnostics (5)

| Skill | Purpose | Bundled Assets |
| --- | --- | --- |
| [`mobile-ui-craft`](./skills/mobile-ui-craft/SKILL.md) | Tactile press states, interruptible spring animations, screen choreography, and 1:1 touch gestures | `animate`, `choreograph`, `design-eng`, `gestures` refs |
| [`ui-break-test`](./skills/ui-break-test/SKILL.md) | `#if DEBUG` adversarial layout stress-testing (long strings, RTL/BiDi, Thai/Hindi ascenders, 99% edge states) | SwiftUI & Compose fixture patterns |
| [`ios-app-ui-polish`](./skills/ios-app-ui-polish/SKILL.md) | Live-preview correction loop, bug-video frame/OCR extraction, and deterministic screenshot & SwiftUI lint gates | `screenshot_static_qa.py`, `design_lint_swiftui.sh`, `bug_video_harvester.py` + unit tests |
| [`ios-app-qa-fix`](./skills/ios-app-qa-fix/SKILL.md) | Normalize TestFlight QA notes, screenshots, and screen recordings into tracked fixes and `qa_fix_report.md` | Checklist contract |
| [`ios-app-project-inspector`](./skills/ios-app-project-inspector/SKILL.md) | Reconstruct `APPFORGE_CHECKLIST.yaml` and stage readiness from repository evidence (`UNVERIFIED` when absent) | Self-contained `checklist-schema.yaml` |

### 5. Store Assets & Previews (3)

| Skill | Purpose | Bundled Assets |
| --- | --- | --- |
| [`ios-app-screenshot-prompts`](./skills/ios-app-screenshot-prompts/SKILL.md) | Generate structured App Store screenshot prompt packs from real simulator UI captures and ASO claims | Rulebook & output template |
| [`ios-app-screenshot-generator`](./skills/ios-app-screenshot-generator/SKILL.md) | Produce and validate App Store screenshots (`1242x2688` RGB PNGs with zero UI alteration) | `validate_appstore_screenshots.py` |
| [`ios-app-preview-video`](./skills/ios-app-preview-video/SKILL.md) | Automated App Preview recording via XCUITest + `simctl`, burned-in localized captions, and `ffmpeg` export | Checklist contract |

### 6. Subscriptions, Release & Review Recovery (5)

| Skill | Purpose | Bundled Assets |
| --- | --- | --- |
| [`ios-app-subscription-setup`](./skills/ios-app-subscription-setup/SKILL.md) | App Store Connect subscription groups, 175-territory pricing, 3-day trial offers, review screenshots, and retention hooks | `fastlane-subscription-pattern.md` |
| [`ios-app-release`](./skills/ios-app-release/SKILL.md) | Release router, ITMS triage, 2FA-safe Fastlane session handling, and shared production release invariants | Production Fastfile baseline & TestFlight group setup |
| [`ios-app-release-new-app`](./skills/ios-app-release-new-app/SKILL.md) | First-time App Store Connect page setup, Vision Pro opt-out, full locale metadata sync, and initial release train | Checklist contract |
| [`ios-app-release-new-version`](./skills/ios-app-release-new-version/SKILL.md) | Shipping marketing version updates, What's New sync, unified `reviewSubmissionItems` subscription attachment, and `AFTER_APPROVAL` | Checklist contract |
| [`ios-app-review-fix`](./skills/ios-app-review-fix/SKILL.md) | Diagnose App Review rejections, prepare Resolution Center responses, route targeted fixes, and resubmit cleanly | Checklist contract |

### 7. Parallel Simulator Experimentation (1)

| Skill | Purpose | Bundled Assets |
| --- | --- | --- |
| [`mobile-forge-loop`](./skills/mobile-forge-loop/SKILL.md) | Spin up sparse `git worktree` experiments and install side-by-side Simulator builds with unique bundle IDs and badged icons | `forge_worktree.py`, `badge_appicon.swift` |

---

## Example Workflows

**Start a new iOS app from an idea or competitor:**
```text
Use ios-app-forge to research this app idea and propose three distinct visual directions, then use ios-app-blueprint-lite to draft docs/app_blueprint_contract.yaml.
```

**Build and verify a Guideline-3.1.2-compliant StoreKit paywall:**
```text
Use ios-app-paywall-screen and ios-app-subscription-setup to implement Weekly Pro ($9.99/week, 3-day free trial) with StoreKit 2, restore, legal links, and static screenshot QA.
```

**Polish a screen and stress-test edge cases:**
```text
Apply mobile-ui-craft to refine the card drag gesture and CTA feedback, run ui-break-test under #if DEBUG for long localized text and RTL, then validate with ios-app-ui-polish.
```

**Test a risky UI change side-by-side on the iOS Simulator:**
```text
Use mobile-forge-loop to create an isolated worktree for this gesture experiment and install a badged side-by-side build on the booted Simulator without touching main.
```

---

## Validation

Run the built-in validation suite before opening a pull request:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_repo.py
# Optional (requires pyyaml & pillow):
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/ios-app-ui-polish/tests -v
bash -n install.sh
```

---

## Author & Projects

Created by **Sergei Fonov** — [X (`@SergeiFonov`)](https://x.com/SergeiFonov) · [GitHub (`@fonov`)](https://github.com/fonov) · [fonovapplab.com](https://fonovapplab.com)

Flagship app built with these skills: **[Money Printer Turbo](https://github.com/fonov/MoneyPrinterTurbo-IOS)**
