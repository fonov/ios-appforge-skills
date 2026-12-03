---
name: ios-app-backend-railway
description: Build, adapt, or verify a production-ready FastAPI backend and Railway delivery contract for an AppForge iOS app. Use when an iOS app needs server-side AI, Apple service proxying, anonymous entitlements, quotas, App Attest, PostgreSQL, migrations, Docker, local integration tests, or an idempotent Railway deployment script.
---

# iOS App Backend Railway

## Overview

Build the backend as an AppForge product subsystem, not as an unverified sidecar. Keep the OpenAPI contract, iOS client types, privacy model, quota economics, local test harness, and Railway configuration aligned with the app blueprint.

## Required Inputs

- `docs/app_blueprint_contract.yaml` and `docs/app_manifest.yaml` with `backend`, `ai`, `privacy`, and monetization quota sections.
- Public request/response types and the app's Golden Path.
- Provider choices, secret names, data-retention policy, and monthly cost ceiling.

## Workflow

1. Refuse production implementation until the blueprint is user-approved and the manifest is synced.
2. Create an isolated `backend/` service with a locked Python version, FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, PostgreSQL, structured logging, and dependency injection for external providers.
3. Generate a checked-in OpenAPI snapshot and contract fixtures consumed by both backend and Swift tests.
4. Implement authentication and entitlement verification before protected AI or paid provider endpoints. Prefer App Attest, DeviceCheck fallback, short-lived access tokens, rotated refresh tokens, StoreKit JWS verification, and App Store Server Notifications V2 when the blueprint requires subscriptions.
5. Enforce quotas, idempotency, token ceilings, timeouts, bounded retries, and monthly cost ceilings on the server. Never rely on client-only gating.
6. Keep raw prompts, chat, itineraries, and provider responses out of database records and production logs when the manifest declares ephemeral content.
7. Put provider-specific rules in adapters. Reject structured AI output that references objects outside the candidate set and allow at most one bounded repair attempt.
8. Add Docker, Railway config, migration pre-deploy command, `$PORT` binding, `/health`, and an idempotent `backend/scripts/railway_deploy.sh <environment>`. Do not deploy unless the user explicitly authorizes deployment in the current task.
9. Add lightweight operational alerts (webhook, Slack, or Telegram via `ops_alerts.py` and deploy notifications in `backend/scripts/railway_deploy.sh`) covering deploy SUCCESS/FAILED notices, 5xx/unhandled exception alerts with cooldown, provider billing/auth/quota alerts, and monthly cost-ceiling thresholds (50/80/100%). Store alert webhook/bot credentials on Railway staging and production, keeping placeholders only in `.env.example`. Do not spam alerts on every container restart.
10. Add local development commands for PostgreSQL, migrations, API, tests, lint, type checking, OpenAPI drift, and smoke checks.
11. Record required environment variables in `.env.example` with placeholder values only. Never commit credentials.

## Required Gates

Run all applicable checks before marking the backend implemented:

```text
pytest
ruff check
mypy
alembic upgrade head
OpenAPI snapshot drift check
privacy persistence/logging test
quota and cost-ceiling tests
Docker build
local /health smoke test
ops alert unit tests (mocked httpx; no live external alert calls from pytest)
```

Tests must cover invalid/revoked entitlements, quota reset boundaries, concurrent idempotent requests, provider timeouts, malformed structured output, unknown provider IDs, cancellation, retry behavior, and confirmation that ephemeral content is absent from persistence and logs.

## AppForge Handoff

- Update `docs/stage_status.yaml`, `docs/feature_matrix.yaml`, and the build run report.
- Store backend gate evidence under `reports/appforge-gates/`.
- Treat missing credentials as a deployment blocker, not a local build blocker, when mocks and local fixtures pass.
- Do not claim Railway readiness unless Docker, migrations, `/health`, and the deploy script have been verified locally.
- Do not claim staging/production ops readiness unless alert env vars are configured on Railway and deploy notifications are wired (or recorded as an explicit deferred blocker).

## References

- Checklist contract: `references/appforge-checklist.yaml`

## Self-Verification Gate

After production work for this skill, verify every `severity: required` item in `references/appforge-checklist.yaml`, confirm all `evidence_files` exist, and run `pytest`, `ruff check`, `mypy`, and the Docker `/health` smoke check before handing off. Continue only on pass, or after recording an allowed structured exception.

## Final Response

Lead with the backend outcome. Report local commands and exact results, OpenAPI status, persistence/privacy result, Railway artifact readiness, deferred external deployment, and the single next action.

## User-Facing Final Response

Lead with the outcome. Summarize verification, any blocker, and the single next action in normal prose. Keep machine-readable state in repository artifacts. Do not emit YAML, JSON, checklist contents, or status-file dumps unless the user explicitly requests them.
