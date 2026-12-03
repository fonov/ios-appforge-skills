# SwiftUI Paywall Production Pattern

> Optional adapter: use this layout only when it matches the approved schema v5 selected direction and paywall `design_acceptance`. Its hero, centered header, card, close side, fixed footer, badges, CTA icon, material, and ordering are examples, never AppForge-wide requirements. StoreKit truth, price/cadence prominence, Restore, legal access, accessibility, safe areas, states, and navigation remain mandatory.

## Screen Structure

Example hierarchy:

```swift
ZStack {
    PaywallBackground()

    ScrollView(showsIndicators: false) {
        VStack(spacing: 24) {
            heroBanner

            VStack(spacing: 16) {
                centeredHeader
                benefits
                subscriptionTerms
            }
            .padding(.horizontal, 24)
            .padding(.bottom, footerClearance)
            .frame(maxWidth: 540)
            .frame(maxWidth: .infinity)
        }
    }
    .coordinateSpace(name: "PaywallScroll")
    .ignoresSafeArea(edges: .top)
}
.safeAreaInset(edge: .bottom, spacing: 0) {
    paywallFooter
}
.overlay(alignment: .topLeading) {
    closeButton
        .padding(.top, 14)
        .padding(.leading, 18)
}
```

## Presentation

When selected by the navigation contract, present the paywall as a dedicated route with explicit close, continue, purchase, or restore actions.

Example for a full-screen route:

```swift
.fullScreenCover(isPresented: $showPaywall) {
    PaywallScreen()
        .interactiveDismissDisabled(true)
}
```

## Close Button

Place close in the top-left safe-area corner. The visual style is a small, plain `xmark` glyph without a visible outline, stroked circle, border, capsule, or filled chrome. Keep the hit area accessible while the glyph remains subtle.

```swift
Button(action: close) {
    Image(systemName: "xmark")
        .font(.system(size: 15, weight: .semibold))
        .foregroundStyle(.white.opacity(0.36))
        .frame(width: 44, height: 44, alignment: .center)
        .contentShape(Rectangle())
}
.buttonStyle(.plain)
.accessibilityIdentifier("paywall.closeButton")
```

## Stretchy Hero

The hero must be full-width, outside the body padding, and start at the physical top edge with no top safe-area gap.
Use a compact aspect target, typically around `1.9`, so the visual is about 25% shorter than older `1.42` heroes and the paywall content starts higher on the screen.

```swift
struct StretchyHeroBanner: View {
    let imageName: String
    let aspectRatio: CGFloat
    let coordinateSpaceName: String

    var body: some View {
        GeometryReader { proxy in
            let minY = proxy.frame(in: .named(coordinateSpaceName)).minY
            let stretch = max(minY, 0)
            let width = proxy.size.width
            let height = width / aspectRatio

            Image(imageName)
                .resizable()
                .scaledToFill()
                .frame(width: width, height: height + stretch)
                .clipped()
                .offset(y: -stretch)
        }
        .aspectRatio(aspectRatio, contentMode: .fit)
        .frame(maxWidth: .infinity)
    }
}
```

Add a bottom fade:

```swift
hero
    .overlay(alignment: .bottom) {
        LinearGradient(
            colors: [background.opacity(0), background.opacity(0.92), background],
            startPoint: .top,
            endPoint: .bottom
        )
        .frame(height: 86)
    }
```

## Header

Center the paywall title and subtitle in the content column unless the product has an explicit alternate design. Keep the title readable above the benefits and plan card in both light and dark appearances.

## Subscription Card

Build the plan card from the loaded StoreKit `Product`:

- Use `product.displayPrice`.
- Use `product.subscription?.subscriptionPeriod`.
- If `subscription.introductoryOffer?.paymentMode == .freeTrial`, mention the trial duration in the plan subtitle.
- Use entitlement-aware product labels such as `Weekly Pro`, `Monthly Pro`, or `Yearly Pro`. Do not show bare interval-only titles such as `Weekly` for a Pro subscription.
- Put a compact entitlement icon, typically `crown.fill`, at the left of the plan title for Pro products.
- Put the exact price in a trailing, right-aligned price block in the same row as the plan title.
- Put the billing cadence next to or directly under that trailing price, for example `per week`, `/ week`, `/wk`, or a localized equivalent.
- Render plan title, trial text, exact price, and billing cadence with primary/high-contrast foreground. Never use `.secondary`, muted theme colors, low opacity, or tiny grey footnote styling for purchase-critical subscription information.
- Add a compact `Best Value` badge to the preferred subscription card, attached to the top-right border so it reads as part of the card.

Fallback text must use known app configuration while products load when the default offer is known. Avoid generic `Loading price` copy in production paywalls. Tests should cover the fallback state through stable UI identifiers or controlled StoreKit-unavailable launch state.

Required row shape:

```swift
HStack(alignment: .center, spacing: 14) {
    VStack(alignment: .leading, spacing: 6) {
        HStack(spacing: 7) {
            Image(systemName: "crown.fill")
                .font(.subheadline.weight(.bold))
                .foregroundStyle(theme.accent)
                .accessibilityIdentifier("paywall.planEntitlementIcon")
            Text(planTitle) // e.g. "Weekly Pro"
                .font(.headline.weight(.bold))
                .foregroundStyle(theme.textPrimary)
        }
        Text(trialAndBillingCopy)
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(theme.textPrimary)
            .accessibilityIdentifier("paywall.planBillingCopy")
    }

    Spacer(minLength: 8)

    VStack(alignment: .trailing, spacing: 3) {
        Text(product.displayPrice)
            .font(.title3.weight(.bold))
            .foregroundStyle(theme.textPrimary)
            .lineLimit(1)
            .minimumScaleFactor(0.65)
            .accessibilityIdentifier("paywall.planPrice")
        Text(billingCadence)
            .font(.caption.weight(.bold))
            .foregroundStyle(theme.textPrimary)
            .accessibilityIdentifier("paywall.planCadence")
    }
}
.accessibilityIdentifier("paywall.planCard")
```

Reject the implementation during review if the exact price appears only inside a left-side subtitle, legal disclosure, footer, low-contrast label, or CTA-adjacent small print.

Also reject the implementation if the title is a bare interval such as `Weekly`, the Pro entitlement is not visible in the plan title, or StoreKit/App Store Connect subscription display names disagree with the visible paywall title.

## Hero-less Reference Variant

A compact, single-plan layout without a hero image. Keeps every Hard App Review Gate, including the 3.1.2(c) rule that the billed amount is the most prominent price.

Screen structure:

```swift
ZStack {
    theme.background.ignoresSafeArea()
    ScrollView(showsIndicators: false) {
        VStack(spacing: 20) {
            centeredHeader          // title + same-color subtitle
            featureBadges           // centered outlined capsules
            benefitsList            // checkmark.circle.fill rows
            planCard                // outlined, accent stroke
        }
        .padding(.horizontal, 24)
        .padding(.top, 56)
        .padding(.bottom, 180)
    }
}
.overlay(alignment: .topLeading) { closeButton }
.safeAreaInset(edge: .bottom, spacing: 0) { footer }
```

Centered feature badges. Center each wrapped row; use a `Layout` that centers rows, not a leading `HStack`:

```swift
FlowLayout(spacing: 8, alignment: .center) {
    ForEach(badges) { badge in
        Label(badge.title, systemImage: badge.icon)
            .font(.subheadline.weight(.semibold))
            .foregroundStyle(theme.textPrimary)
            .padding(.horizontal, 14)
            .padding(.vertical, 9)
            .overlay { Capsule().stroke(theme.textPrimary.opacity(0.22), lineWidth: 1) }
    }
}
```

Do not include a "Free Trial Enabled" switch, locked toggle, checkbox, segmented control, or similar control. Free-trial participation must not look user-configurable; show the fixed StoreKit offer as plan-card copy instead.

Fixed free-trial offer copy belongs inside the selected plan card. Keep it primary/high-contrast but visually subordinate to the billed price:

Outlined card helper and accent-stroked single plan card:

```swift
func outlinedCard(stroke: Color = .primary.opacity(0.22), lineWidth: CGFloat = 1) -> some View {
    RoundedRectangle(cornerRadius: 16, style: .continuous)
        .fill(theme.background)
        .overlay {
            RoundedRectangle(cornerRadius: 16, style: .continuous)
                .stroke(stroke, lineWidth: lineWidth)
        }
}

HStack(alignment: .center, spacing: 12) {
    VStack(alignment: .leading, spacing: 6) {
        HStack(spacing: 7) {
            Image(systemName: "crown.fill")
                .font(.headline.weight(.bold))
                .foregroundStyle(theme.accentSecondary)
            Text(planTitle) // "Weekly Pro"
                .font(.title3.weight(.bold))
                .foregroundStyle(theme.textPrimary)
        }
        if let trial = trialSubtitle {
            Text(trial)                       // "3 days free trial"
                .font(.subheadline.weight(.bold))
                .textCase(.uppercase)
                .foregroundStyle(theme.textPrimary) // primary, but smaller than price
        }
    }
    .frame(maxWidth: .infinity, alignment: .leading)

    VStack(alignment: .trailing, spacing: 2) {
        Text(product.displayPrice)            // largest pricing element (3.1.2(c))
            .font(.title.weight(.bold))
            .foregroundStyle(theme.textPrimary)
            .lineLimit(1)
            .minimumScaleFactor(0.7)
        Text(billingCadence)                  // "per week"
            .font(.subheadline.weight(.bold))
            .foregroundStyle(theme.textPrimary)
    }
}
.padding(18)
.background(outlinedCard(stroke: theme.accent, lineWidth: 2))
```

Pill CTA, primary trust copy, underlined footer (no material background on a solid screen):

```swift
// CTA: fully rounded pill
.clipShape(RoundedRectangle(cornerRadius: 29, style: .continuous))

// Trust row: primary text + green shield, readable size
Label(L10n.t("paywall.no_payment_now"), systemImage: "checkmark.shield.fill")
    .font(.subheadline.weight(.bold))
    .foregroundStyle(theme.textPrimary)     // shield renders green via symbol tint or accent

// Footer links underlined; footer VStack has no .background(.thinMaterial)
Button(L10n.t("paywall.restore")) { ... }.underline()
Link(L10n.t("legal.terms"), destination: termsURL).underline()
Link(L10n.t("legal.privacy"), destination: privacyURL).underline()
```

The trial line stays primary color but smaller than the billed price; the billed price is the single largest pricing element on the screen.

## App Review Screenshot Evidence

After any release-facing paywall change:

- Run the app in a simulator with StoreKit products available or a truthful fallback.
- Capture the final paywall screenshot from the real app UI, not a mockup.
- Verify the plan card visibly contains the Pro title, entitlement icon, trial copy, exact price, and cadence.
- If the repo has a subscription review screenshot asset such as `fastlane/subscription-review.png`, replace it with the new final paywall screenshot and preserve App Store-compatible dimensions/no-alpha requirements.
- Upload or verify the subscription review screenshot in App Store Connect before submitting the app version.

## Compact Benefits

Put benefit rows before the subscription card. Each row should contain:

- SF Symbol or app icon treatment.
- Benefit title only, set large and bold enough to scan easily.
- No description paragraph.

Stretch the benefits container to the full content width. Use compact vertical padding and a small icon box so benefits and the plan fit above the footer on modern iPhones.

## Footer

Use this compact footer order:

1. Primary purchase CTA with stable identifier such as `paywall.startTrial`. When the CTA includes `arrow.right`, keep the label visually centered and place the icon on the trailing edge.
2. `checkmark.shield.fill` in green plus `No payment now` when a free trial is the primary offer.
3. One horizontal row with `Terms of Use`, `Privacy Policy`, and `Restore`.

Use `PrimaryButton(..., systemImage: "arrow.right", iconPlacement: .trailing)` or equivalent layout so the CTA reads `Start free trial` with the arrow on the right.

Do not render the older long disclosure under the CTA:

```text
Includes ..., then ... Auto-renewable subscription. Cancel anytime in App Store settings.
```

If a product-specific paywall keeps trial, price, billing period, or renewal copy for App Review, do not visually bury it. Prefer complete plan-card copy when it already contains trial, price, and period; avoid adding duplicate disclosure blocks unless the information is otherwise absent. Use high-contrast text and primary/white foreground on dark themes; avoid tiny footnotes, `.secondary`, muted theme colors, grey-on-grey color, low-opacity text, or muted material containers that make price/trial/renewal information look hidden.

## Purchase And Restore Alerts

Use a shared alert model and factory:

```swift
@State private var activeAlert: PaywallActionAlert?

.paywallActionAlert($activeAlert, onClose: onClose)
```

Purchase handler:

```swift
do {
    try await subscriptionStore.purchase(productID: productID)
    activeAlert = PaywallActionAlertFactory.purchaseSuccess()
} catch {
    activeAlert = PaywallActionAlertFactory.purchaseOutcome(from: error)
}
```

Restore handler:

```swift
do {
    try await subscriptionStore.restore()
    activeAlert = PaywallActionAlertFactory.restoreOutcome(
        isProActive: subscriptionStore.isPro,
        error: nil
    )
} catch {
    activeAlert = PaywallActionAlertFactory.restoreOutcome(
        isProActive: subscriptionStore.isPro,
        error: error
    )
}
```

Rules:

- Do not call `onClose()` immediately after a successful purchase or restore.
- Call `onClose()` only from the alert `OK` action when `dismissesPaywall == true`.
- Do not render inline purchase/restore status text in the paywall scroll content or footer.

| Outcome | Dismiss on OK | Confetti |
|---|---|---|
| Purchase success | Yes | Yes |
| Restore success | Yes | Yes |
| Cancel / pending / not found / error | No | No |

## Success Confetti

Use ConfettiSwiftUI in the shared paywall alert modifier only.

### SPM Dependency

Tuist `Package.swift`:

```swift
.package(url: "https://github.com/simibac/ConfettiSwiftUI.git", from: "1.0.0")
```

Link `.external(name: "ConfettiSwiftUI")` to the shared subscriptions module.

### Alert Model

Add `showsConfetti` to the shared alert model:

```swift
public struct PaywallActionAlert: Identifiable, Equatable, Sendable {
    public let showsConfetti: Bool
    // ...
}
```

Factory rules:

- `purchaseSuccess()` and `restoreSuccess()` -> `showsConfetti: true`
- all other factory outcomes -> `showsConfetti: false`

### Shared Modifier

Keep confetti in `PaywallActionAlertModifier`, not in paywall layout code:

```swift
import ConfettiSwiftUI
import UIKit

private enum PaywallConfettiSettings {
    static let particleCount = 40
    static let repetitions = 2
    static let repetitionInterval = 0.4
}

@State private var confettiTrigger = 0

content
    .overlay {
        Color.clear
            .confettiCannon(
                counter: $confettiTrigger,
                num: PaywallConfettiSettings.particleCount,
                repetitions: PaywallConfettiSettings.repetitions,
                repetitionInterval: PaywallConfettiSettings.repetitionInterval
            )
            .allowsHitTesting(false)
    }
    .onChange(of: alert?.id) { _, newID in
        guard let newID, let alert, alert.id == newID else { return }
        guard alert.showsConfetti, !UIAccessibility.isReduceMotionEnabled else { return }
        confettiTrigger += 1
    }
    .alert(item: $alert) { model in
        // existing alert + dismiss-on-OK logic
    }
```

Paywall screens only attach:

```swift
.paywallActionAlert($activeAlert, onClose: onClose)
```

Reuse rules:

- Do not duplicate `.confettiCannon` in `PaywallView`, `PetPaywallView`, or other paywall layouts.
- Keep `num`, `repetitions`, and `repetitionInterval` as shared skill constants unless there is a strong product reason to change them.
- Do not add confetti sound on paywall.
- Do not replace the success alert with confetti-only auto-dismiss.

## UI Tests

Prefer stable identifiers over exact pricing strings:

```swift
XCTAssertTrue(app.buttons["paywall.startTrial"].exists)
XCTAssertTrue(app.buttons["paywall.closeButton"].exists)
XCTAssertTrue(app.staticTexts["No payment now"].exists)
XCTAssertTrue(app.staticTexts["Best Value"].exists)
XCTAssertFalse(app.staticTexts["paywall.purchaseDisclosure"].exists)
XCTAssertTrue(app.buttons["Restore"].exists)
XCTAssertTrue(app.buttons["Privacy Policy"].exists)
XCTAssertTrue(app.buttons["Terms of Use"].exists)
```
