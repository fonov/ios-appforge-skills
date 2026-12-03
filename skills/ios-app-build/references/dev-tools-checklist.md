# Dev Tools Checklist

Dev/debug tools must never appear in release builds.

## Required Tools

- Promo/pro override toggle.
- Reset app state.
- Reset install date.
- Replay onboarding.
- Test paywall state.
- Test review prompt.
- Inspect internal state.

## Optional Tools

- Clear caches.
- Clear local database.
- Reset subscription cache.
- Seed sample data.
- Force permission fallback UI where practical.
- Export diagnostics.

## Gating

Use at least one release-safe gate:

- compiler condition such as `#if DEBUG`;
- build flavor config checked at runtime;
- dependency injection that passes no development menu in release.

Verify that release configuration cannot navigate to or render the dev tools.

## State Inspection

Prefer a simple read-only inspector:

- app version/build;
- install date;
- onboarding seen state;
- subscription entitlement snapshot;
- active promo/dev overrides;
- review prompt state;
- local storage counts;
- key feature settings.
