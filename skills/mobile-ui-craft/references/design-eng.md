# Design Engineering & Tactile Surface Polish

Use these patterns for interactive controls, cards, CTA state updates, and ephemeral feedback banners.

## 1. Tactile Press Feedback (`scale(0.97)` + `brightness(-0.04)`)

Never wash out brand accent buttons with heavy opacity fading (`0.65`) on press; slightly darken brightness and compress scale to `0.97` using a snappy ease-out curve `(0.23, 1, 0.32, 1)` over `160ms`.

### SwiftUI
```swift
struct PressScaleStyle: ButtonStyle {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    func makeBody(configuration: Configuration) -> some View {
        configuration.label
            .scaleEffect(configuration.isPressed && !reduceMotion ? 0.97 : 1)
            .brightness(configuration.isPressed ? -0.04 : 0)
            .animation(
                reduceMotion ? nil : .timingCurve(0.23, 1, 0.32, 1, duration: 0.16),
                value: configuration.isPressed
            )
    }
}
```

### Jetpack Compose
```kotlin
val pressed by interactionSource.collectIsPressedAsState()
val scale by animateFloatAsState(
    targetValue = if (pressed && !reduceMotion) 0.97f else 1f,
    animationSpec = tween(durationMillis = 160, easing = CubicBezierEasing(0.23f, 1f, 0.32f, 1f)),
    label = "pressScale"
)
Modifier
    .graphicsLayer { scaleX = scale; scaleY = scale }
    .drawWithContent {
        drawContent()
        if (pressed) drawRect(Color.Black.copy(alpha = 0.04f))
    }
```

## 2. Blur-Bridge CTA Transitions (`2pt` blur + opacity)

When a primary CTA changes label, icon, or enabled state (e.g., `Generate` -> `Continue`, paywall CTA price/trial update), bridge the swap with `2pt` blur + opacity + `.contentTransition(.interpolate)` over `200ms`. Fall back to `.opacity` when `reduceMotion` is true.

### SwiftUI
```swift
private struct BlurBridgeModifier: ViewModifier {
    let blur: CGFloat
    let opacity: Double

    func body(content: Content) -> some View {
        content.blur(radius: blur).opacity(opacity)
    }
}

extension AnyTransition {
    static func blurBridge(reduceMotion: Bool) -> AnyTransition {
        guard !reduceMotion else { return .opacity }
        return .modifier(
            active: BlurBridgeModifier(blur: 2, opacity: 0),
            identity: BlurBridgeModifier(blur: 0, opacity: 1)
        )
    }
}
```
Attach `.id(title)` and `.contentTransition(.interpolate)` on the `Text`, plus `.animation(reduceMotion ? nil : .timingCurve(0.23, 1, 0.32, 1, duration: 0.2), value: "\(title)-\(systemImage ?? "")-\(enabled)")`.

### Jetpack Compose
Use `AnimatedContent(targetState = ctaState, transitionSpec = ...)` combining `fadeIn(tween(200))` + `fadeOut(tween(150))` and optional small `blur(2.dp)` during enter/exit via `animateDpAsState` (API 31+ `RenderEffect` fallback to pure alpha on older APIs).

## 3. Layered Card Shadows & Hairline Gradient Stroke

When elevated cards fit the visual contract, replace flat `1pt` strokes with:
- A continuous rounded shape (`RoundedRectangle(..., style: .continuous)` / `RoundedCornerShape`),
- A `displayScale`-aligned hairline gradient stroke (`white.opacity(dark ? 0.12 : 0.34)` top-leading -> `stroke.opacity(0.55)` bottom-trailing),
- Two soft shadows: a tight contact shadow (`radius: 2, y: 1`) + a wider ambient shadow (`radius: 14, y: 6`).

### Production Pitfall (SwiftUI `List`)
When placing shadowed cards inside a SwiftUI `List`, **`List` clips cell content cleanly along `listRowInsets`**. Always expand `listRowInsets` horizontal/bottom margins (e.g., `top: 6, leading: Theme.spaceL, bottom: Theme.spaceS, trailing: Theme.spaceL`) or switch to `LazyVStack` inside `ScrollView` so ambient shadows (`radius: 14, y: 6`) are never hard-sliced at cell bounds.

## 4. Asymmetric Toasts (`scale(0.95)`, `240ms` enter / `160ms` exit)

Toasts and inline confirmations should arrive deliberately (`240ms`, `scale(0.95) + opacity` -> `1.0`) and dismiss faster (`160ms`, `opacity -> 0 + scale(0.95)`) so they never linger in the user's path.
