# iOS App Forge Research Contract

Use this compact contract for app research dossiers.

## Identity

- App name
- Platforms
- iOS App Store ID
- iOS bundle ID
- Google Play package
- Developer
- Official store URLs
- Developer website, support URL, privacy URL

## Store Metadata

- Title and subtitle or short description
- Description
- Category and genres
- Age rating
- Price and in-app purchase signal
- Version, update date, release notes
- Languages and app size when available

## Visuals

- Icon URL
- Screenshot URLs or saved paths
- Preview video URLs or saved paths
- Screenshot text/themes
- Positioning claims visible in store assets

## Ratings And Reviews

- Average rating
- Ratings count and reviews count
- Positive themes
- Negative themes
- Recent review evidence when available

## Market Estimates

For downloads, revenue, rankings, country split, DAU/MAU, retention, and similar market metrics, record:

- Value or range
- Source
- Time period
- Classification: `official`, `estimated`, or `inferred`
- Confidence: `low`, `medium`, or `high`

## ASO

- Detected keywords
- Competitor set
- Category positioning
- Metadata opportunities

## Privacy And Compliance

- Apple privacy label summary
- Google data-safety summary
- Data collected/shared signals
- Account deletion or data deletion signal

## Analysis

- User jobs
- Monetization hypothesis
- Product opportunities
- Risks
- Recommended v1 direction

## Sources

Group sources as official store data, third-party estimates, and agent inference.

## Forge Run Manifest

Track the current pipeline state in the dossier or in `docs/forge-run-manifest.md` when a repo exists.

- Current stage: `Research`, `Prep`, `Build`, `Preview/Fix`, `Subscription Setup`, `Assets`, `Localization`, or `Release`
- Owning skill
- Input artifacts
- Output artifacts
- Decisions locked
- Open decisions
- Next skill
- Verification status: sources checked, build checks, simulator evidence, release checks
- App Store Connect status
- Subscription status
- Icon status
- TestFlight status
- Release status
