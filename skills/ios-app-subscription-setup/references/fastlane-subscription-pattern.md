# Fastlane Subscription Pattern

Use this reference when building a `fastlane ios setup_subscription` lane for App Store Connect auto-renewable subscriptions.

## Environment

Use API-key auth, not Apple ID web session, for this workflow:

```ruby
Spaceship::ConnectAPI::Client.auth(
  key_id: ENV["ASC_ADMIN_API_KEY_ID"] || ENV["ASC_API_KEY_ID"],
  issuer_id: ENV["ASC_ADMIN_ISSUER_ID"] || ENV["ASC_ISSUER_ID"],
  filepath: File.expand_path(ENV["ASC_ADMIN_API_KEY_PATH"] || ENV["ASC_API_KEY_PATH"]),
  duration: 1200,
  in_house: false
).tunes_request_client
```

## Endpoint Sequence

1. Resolve app id:
   - `GET /v1/apps?filter[bundleId]=<bundle_id>`
2. App availability:
   - read: `GET /v1/apps/{app_id}/appAvailabilityV2`
   - create when missing: `POST /v2/appAvailabilities`
   - include inline `territoryAvailabilities` for all `/v1/territories`
   - set `availableInNewTerritories=true`
3. Subscription group:
   - read: `GET /v1/apps/{app_id}/subscriptionGroups?filter[referenceName]=...`
   - create: `POST /v1/subscriptionGroups`
4. Subscription group localization:
   - `GET /v1/subscriptionGroups/{group_id}/subscriptionGroupLocalizations`
   - create missing locale with `POST /v1/subscriptionGroupLocalizations`
5. Subscription:
   - read: `GET /v1/subscriptionGroups/{group_id}/subscriptions?filter[productId]=...`
   - create: `POST /v1/subscriptions`
6. Subscription localization:
   - `GET /v1/subscriptions/{subscription_id}/subscriptionLocalizations`
   - create or patch `name` and non-empty `description`
   - keep `description` at 55 characters or less
7. Subscription availability:
   - read: `GET /v1/subscriptions/{subscription_id}/subscriptionAvailability`
   - create when missing: `POST /v1/subscriptionAvailabilities`
   - patch when incomplete: `PATCH /v1/subscriptionAvailabilities/{id}`
   - include all `/v1/territories` in `availableTerritories`
   - set `availableInNewTerritories=true`
8. Price points:
   - base price point: `GET /v1/subscriptions/{subscription_id}/pricePoints?filter[territory]=USA`
   - choose the point with `attributes.customerPrice == "9.99"` unless overridden
   - equalizations: `GET /v1/subscriptionPricePoints/{base_price_point_id}/equalizations`
9. Prices:
   - read existing: `GET /v1/subscriptions/{subscription_id}/prices?include=subscriptionPricePoint`
   - create/update missing territory prices with `PATCH /v1/subscriptions/{subscription_id}` using inline `subscriptionPrices`
   - batch inline price records to avoid oversized requests
10. Introductory offers:
    - read: `GET /v1/subscriptions/{subscription_id}/introductoryOffers?include=territory,subscriptionPricePoint`
    - create missing offers: `POST /v1/subscriptionIntroductoryOffers`
    - default attributes: `duration=THREE_DAYS`, `offerMode=FREE_TRIAL`, `numberOfPeriods=1`
11. Review note:
    - read: `GET /v1/subscriptions/{subscription_id}`
    - patch: `PATCH /v1/subscriptions/{subscription_id}` with `attributes.reviewNote`
12. Review screenshot:
    - read: `GET /v1/subscriptions/{subscription_id}?include=appStoreReviewScreenshot`
    - delete failed screenshots: `DELETE /v1/subscriptionAppStoreReviewScreenshots/{id}`
    - reserve: `POST /v1/subscriptionAppStoreReviewScreenshots`
    - upload bytes to returned `uploadOperations` via `Spaceship::ConnectAPI::FileUploader.upload`
    - commit: `PATCH /v1/subscriptionAppStoreReviewScreenshots/{id}` with `uploaded=true` and MD5 `sourceFileChecksum`
13. Final state:
    - `GET /v1/subscriptions/{subscription_id}?include=appStoreReviewScreenshot,subscriptionAvailability,subscriptionLocalizations`
    - expected state after complete metadata: `READY_TO_SUBMIT`
14. Review submission:
    - first subscription for an app: attach it to the editable app version with `attach_first_subscription_to_app_version`, using `FASTLANE_USER`/`FASTLANE_SESSION` and the private App Store Connect web endpoint
    - subsequent subscription: `POST /v1/subscriptionSubmissions`

## Important Payload Shapes

First subscription app-version attachment through the App Store Connect web UI:

```ruby
client = Spaceship::Tunes.client
client.send(:request, :post) do |request|
  request.url("https://appstoreconnect.apple.com/iris/v1/subscriptionSubmissions")
  request.body = JSON.generate(
    data: {
      type: "subscriptionSubmissions",
      attributes: { submitWithNextAppStoreVersion: true },
      relationships: {
        subscription: {
          data: { type: "subscriptions", id: subscription_id }
        }
      }
    }
  )
  request.headers["Accept"] = "application/vnd.api+json, application/json"
  request.headers["Content-Type"] = "application/json"
end
```

The observed App Store Connect UI response on 2026-05-28 was `201 Created` with:

```json
{
  "data": {
    "type": "subscriptionSubmissions",
    "id": "<subscription_id>",
    "attributes": {
      "submitWithNextAppStoreVersion": true
    }
  }
}
```

Before posting, read the web subscription list and no-op if `submitWithNextAppStoreVersion` is already true:

```text
GET /iris/v1/apps/<app_id>/subscriptionGroups?include=subscriptions&limit=300&limit[subscriptions]=1000&fields[subscriptions]=productId,name,state,isAppStoreReviewInProgress,submitWithNextAppStoreVersion
```

Create app availability:

```ruby
{
  data: {
    type: "appAvailabilities",
    attributes: { availableInNewTerritories: true },
    relationships: {
      app: { data: { type: "apps", id: app_id } },
      territoryAvailabilities: { data: [{ type: "territoryAvailabilities", id: "${territory-0}" }] }
    }
  },
  included: [
    {
      type: "territoryAvailabilities",
      id: "${territory-0}",
      attributes: { available: true },
      relationships: { territory: { data: { type: "territories", id: "USA" } } }
    }
  ]
}
```

Patch subscription prices inline:

```ruby
{
  data: {
    type: "subscriptions",
    id: subscription_id,
    relationships: {
      prices: { data: [{ type: "subscriptionPrices", id: "${price-0}" }] }
    }
  },
  included: [
    {
      type: "subscriptionPrices",
      id: "${price-0}",
      attributes: { preserveCurrentPrice: false },
      relationships: {
        subscriptionPricePoint: { data: { type: "subscriptionPricePoints", id: price_point_id } },
        territory: { data: { type: "territories", id: territory_id } }
      }
    }
  ]
}
```

## Verification Queries

- Prices: `GET /v1/subscriptions/{id}/prices?include=subscriptionPricePoint&limit=200`
- Introductory offers: `GET /v1/subscriptions/{id}/introductoryOffers?include=territory,subscriptionPricePoint&limit=200`
- Subscription availability: `GET /v1/subscriptionAvailabilities/{id}/availableTerritories?limit=200`
- App availability: `GET /v2/appAvailabilities/{id}/territoryAvailabilities?limit=200`
- Subscription state: `GET /v1/subscriptions/{id}?include=appStoreReviewScreenshot,subscriptionAvailability,subscriptionLocalizations`
- First subscription attachment: web GET above should return `submitWithNextAppStoreVersion=true`

## Local Project Updates

After App Store Connect sync:

- update StoreKit config display price
- update paywall fallback copy
- update subscription setup docs
- keep `fastlane/screenshots/en-US/subscription-review.png` in the repo or set `SUBSCRIPTION_REVIEW_SCREENSHOT_PATH`
- keep product-page App Store artwork under `fastlane/app-store-artwork/<locale>/`; do not use the subscription review screenshot as product-page artwork
