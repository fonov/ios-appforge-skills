# Stretchy Hero Reference (Optional Adapter)

Use only when the approved onboarding `design_acceptance` selects a compatible full-bleed hero and fixed-CTA topology. This reference is not an AppForge-wide screen mandate.

## Example structure

```swift
ScrollView(showsIndicators: false) {
    VStack(spacing: 0) {
        StretchyHeroBanner(
            imageName: "OnboardingHero",
            aspectRatio: 1735.0 / 906.0,
            coordinateSpaceName: "OnboardingScroll"
        )
        .overlay(alignment: .bottom) {
            HeroFadeOverlay()
        }
        // title, subtitle, benefits below hero
    }
}
.scrollIndicators(.hidden)
.coordinateSpace(name: "OnboardingScroll")
.background { TopSafeAreaBackground() }
.safeAreaInset(edge: .bottom) { continueButton }
```

## StretchyHeroBanner rules

- Use `GeometryReader` inside the banner.
- Read `minY` from the named scroll coordinate space.
- Stretch height on overscroll: `height + max(minY, 0)`.
- Offset image up by stretch amount: `.offset(y: -stretch)`.
- Hero must start at physical top with no visible safe-area gap.

## Hero asset rules

- Generate with your configured image generation tool (`image-generator`, `GenerateImage`, `image_gen`, or OpenAI Images API).
- Save into app `.xcassets` (for example `OnboardingHero.imageset`).
- No text, logos, or captions overlaid on the hero image.
- Provide light/dark variants when the app supports both appearances.

## Content rules

- Title, subtitle, and benefits live below the hero in scroll content.
- Continue CTA stays fixed in `safeAreaInset(edge: .bottom)`.
- Do not place marketing copy on top of the hero image.
- Do not use negative horizontal padding to make a hero full-bleed from inside a padded content stack. Put the hero outside the padded body column.
