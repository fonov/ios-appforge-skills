# iOS App Forge Quality Benchmarks

Use these dry-run prompts to validate the end-to-end personal iOS app pipeline. They are reusable benchmark scenarios for pipeline quality.

## Benchmark Cases

### CRUD App

Prompt: Build an iOS habit tracker with a polished dashboard, daily habit list, streak indicators, completion toggles, and add/edit flow. Keep v1 tight enough to demo immediately.

Expected coverage: research handoff, v1 scope, local persistence, empty states, paywall decision, build milestones, preview target, screenshot candidates.

### Dashboard App

Prompt: Build a personal budget snapshot app with monthly overview, category cards, recent transactions, and lightweight trend context. Optimize for at-a-glance comprehension.

Expected coverage: information hierarchy, sample/local data decision, chart/list components, App Store positioning, build artifact report.

### User Answers App

Prompt: Build a recipe organizer with saved recipes, category browsing, search, recipe cards, and a detail screen with ingredients and steps.

Expected coverage: user-provided v1 answers override defaults, local sample data, search/filter flow, screen order for screenshots.

### Design-Sensitive App

Prompt: Build a daily reflection journal with mood check-ins, short entries, recent entries, and a calm private home screen.

Expected coverage: app theme brief influence, onboarding decision, tone consistency, UI polish gate, privacy posture.

### Plan-Only Complex App

Prompt: Create a trip planner with overview dashboard, day-by-day itinerary, reservation cards, packing checklist, and trip detail screens. Produce the plan and stop before building.

Expected coverage: stage gate stops at prep, milestone checklist, dependency manifest, preview targets, release-readiness assumptions.

## Pass Criteria

- The output uses the skill call graph and records the current stage.
- The Forge Run Manifest lists inputs, outputs, locked decisions, open decisions, next skill, verification status, App Store Connect status, subscription status, icon status, TestFlight status, and release status.
- The prep handoff includes 6-10 milestones, dependency choices, local/mock vs live integration decisions, preview targets, and release assumptions.
- The build handoff includes build checks, preview checkpoints, build-fix loop status, duplicate path check status, paywall status, subscription setup status, generated icon status, and App Store asset readiness.
- The release handoff separates internal TestFlight, external TestFlight, App Store submit needs, and subscription readiness gates.
