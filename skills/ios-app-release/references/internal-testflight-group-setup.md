# Internal TestFlight Group Setup

Use this pattern when a release lane must create or update an internal TestFlight group. Do **not** call `Spaceship::ConnectAPI::BetaGroup.create` — Fastlane 2.234 does not expose that helper and lanes fail with `undefined method 'create' for class Spaceship::ConnectAPI::BetaGroup`.

## Recommended Implementation

Add `fastlane/scripts/setup_internal_testflight.rb` and call it from a dedicated lane:

```ruby
lane :setup_internal_testflight do
  sh("cd #{ROOT_DIR.shellescape} && ruby fastlane/scripts/setup_internal_testflight.rb")
end
```

After `upload_to_testflight` in `beta`, pass the uploaded build number when available:

```ruby
ENV["TESTFLIGHT_BUILD_NUMBER"] = BUILD_NUMBER
setup_internal_testflight
```

## Script Responsibilities

Use direct App Store Connect REST API calls with a bearer token from `Spaceship::ConnectAPI::Token.create`:

1. Resolve app by bundle id (`GET /v1/apps?filter[bundleId]=...`).
2. List account users (`GET /v1/users`) and grant app visibility when needed.
3. Create or find internal beta group (`POST /v1/betaGroups` with `isInternalGroup: true`, `hasAccessToAllBuilds: true`).
4. Create beta testers for eligible account users (`POST /v1/betaTesters`).
5. Assign latest visible build to the group (`POST /v1/builds/{id}/relationships/betaGroups`).

Keep every step idempotent: tolerate existing groups, testers, visibility, and build assignments.

## Environment

- `APP_IDENTIFIER` — main bundle id
- `INTERNAL_TESTFLIGHT_GROUP_NAME` — default `"<App> Internal Testers"`
- `TESTFLIGHT_BUILD_NUMBER` or `TARGET_BUILD_NUMBER` — optional build filter
- `TESTFLIGHT_VERSION` or `APP_VERSION` — optional version filter
- ASC API key env vars (`ASC_ADMIN_*` preferred)

## Output

Write a JSON summary to `fastlane/internal-testflight-summary.json` and print it to stdout. If no build is visible yet, print a rerun hint and exit successfully so `beta` does not fail after upload.

Before claiming internal TestFlight readiness, read the summary and require:

- `internal_group.id` is present.
- `internal_group.has_access_to_all_builds` is `true`.
- `group_testers` is greater than zero.
- `assigned_build` is present for the target uploaded build once it is `VALID`.
- `assigned_build.version` matches `TESTFLIGHT_BUILD_NUMBER` or the build just uploaded.
- `group_visible_builds` includes the assigned build.

If any of these fail, the release is not internally testable even when the binary upload succeeded.
