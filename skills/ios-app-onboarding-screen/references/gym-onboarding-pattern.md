# Gym-Style iOS Onboarding Pattern (Optional Adapter)

Use only when the approved onboarding `design_acceptance` selects this component family and layout. This reference does not override app-specific topology, spacing, motion, or interaction decisions.

## Structure

```swift
VStack(spacing: 0) {
    ScrollView(showsIndicators: false) {
        VStack(spacing: Theme.Spacing.lg) {
            StretchyOnboardingHero(coordinateSpaceName: "OnboardingScroll")
                .overlay(alignment: .bottom) {
                    LinearGradient(
                        colors: [Theme.background.opacity(0), Theme.background.opacity(0.9), Theme.background],
                        startPoint: .top,
                        endPoint: .bottom
                    )
                    .frame(height: 88)
                }

            VStack(spacing: Theme.Spacing.lg) {
                header
                benefits
            }
            .padding(.horizontal, Theme.Spacing.md)
            .padding(.bottom, Theme.Spacing.lg)
            .frame(maxWidth: 600)
            .frame(maxWidth: .infinity)

            Spacer(minLength: 24)
        }
    }
    .coordinateSpace(name: "OnboardingScroll")
    .ignoresSafeArea(edges: .top)

    PrimaryButton("Continue", systemImage: "arrow.right", action: onContinue)
        .padding(Theme.Spacing.md)
}
.appBackground()
```

## Hero

- Full-width and outside horizontal body padding.
- Starts at the physical top of the screen; never below the status-bar safe area.
- Uses `.scaledToFill()`, clipping, and a dark fallback surface.
- Contains visual product context only. Do not overlay app names, subtitles, captions, or other decorative text unless the user explicitly asks for hero text.
- Provide light and dark variants in the asset catalog when both appearances are supported.
- Recommended aspect ratio: `1.75` for onboarding, with `height = max(width / 1.75, 220)`.
- Add a fade overlay at the bottom so the title appears in a smooth transition, not in a detached block.
- Generate or crop images so the top remains visually useful under the Dynamic Island/status bar.

## Body

- Headline: 32-36 pt bold, centered, one line when possible with `minimumScaleFactor`.
- Subtitle: 16-17 pt medium, centered, concise, fixed vertical size.
- Benefits: 3-4 rows, icon container, bold row title, app surface background, subtle outline.
- CTA: fixed bottom primary button, full width inside horizontal page padding.
- All body content and CTA controls use readable horizontal insets; only the hero image may reach the screen edges.

## Acceptance Checklist

- No top safe-area gap above the hero.
- Hero fades into the body background.
- Hero has no unreadable overlay text.
- Title/subtitle sit close enough to the fade to read as one composition.
- Body rows fit on small iPhone screens without text overlap.
- Continue button remains reachable and visually stable.
- The first-run state can be replayed from debug/dev tools.
- Light and dark appearances both use readable hero/assets and visible controls.
