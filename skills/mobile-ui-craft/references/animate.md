# Interruptible Single-Element Animation

Use this module when deciding whether to animate a control and tuning expandable sections, presets, chips, or action button morphs.

## 1. Decision Gate (Animate Only With Purpose)

Before adding motion, check all three questions:
1. **What job does it do?** (Spatial continuity, state confirmation, or masking wait time). If none -> keep it instant.
2. **Will the user tap it repeatedly?** -> Must be interruptible (state-driven, never fixed-sleep timers that ignore mid-flight reversals).
3. **Can it clip or shift neighbors?** -> Clip only after defining anchor/bounds cleanly.

## 2. Canonical Timing Curves & Durations

Standard UI easing curve: **`cubic-bezier(0.23, 1, 0.32, 1)`** (SwiftUI `.timingCurve(0.23, 1, 0.32, 1, duration: ...)` / Compose `CubicBezierEasing(0.23f, 1f, 0.32f, 1f)`).

| UI Interaction | Duration | Spatial / Scale Behavior |
|---|---|---|
| Presets, filter chips, aspect-ratio toggles | `150ms` | Color/border/fill state only (keep hit frame stable) |
| Top-anchored settings drawers & tuning sections | `200ms` | `.scale(scale: 0.97, anchor: .top).combined(with: .opacity)` |
| Primary action state morph (`Save -> Saved ✓`) | `200–220ms` | `.contentTransition(.symbolEffect(.replace))` + brief spring pulse |

## 3. Top-Anchored Expandable Drawers (`200ms`)

Settings panels and collapsible drawers should feel anchored to the header row that opened them rather than flying in from off-screen.

### SwiftUI
```swift
private func drawerTransition(reduceMotion: Bool) -> AnyTransition {
    guard !reduceMotion else { return .opacity }
    return .asymmetric(
        insertion: .scale(scale: 0.97, anchor: .top).combined(with: .opacity),
        removal: .opacity
    )
}

// Usage on parent header/container:
.animation(reduceMotion ? nil : .timingCurve(0.23, 1, 0.32, 1, duration: 0.2), value: isExpanded)
```
Pair with `.clipped()` only if content animates bounds, and avoid animating layout on heavy scrollable lists underneath.

### Jetpack Compose
```kotlin
AnimatedVisibility(
    visible = isExpanded,
    enter = expandVertically(
        expandFrom = Alignment.Top,
        animationSpec = tween(200, easing = CubicBezierEasing(0.23f, 1f, 0.32f, 1f))
    ) + fadeIn(tween(180)) + scaleIn(initialScale = 0.97f, transformOrigin = TransformOrigin(0.5f, 0f)),
    exit = shrinkVertically(shrinkTowards = Alignment.Top, animationSpec = tween(160)) + fadeOut(tween(140))
) { ... }
```

## 4. Snappy `150ms` Selection Pills & Action Morphs

For pill selectors, chips, and aspect-ratio rows, bind selection animation strictly to `isSelected`:
- SwiftUI: `.animation(reduceMotion ? nil : .timingCurve(0.23, 1, 0.32, 1, duration: 0.15), value: isSelected)`
- Compose: `animateColorAsState(..., tween(150, easing = CubicBezierEasing(0.23f, 1f, 0.32f, 1f)))`

For confirmation buttons (`Save` -> `Saved ✓`):
- SwiftUI: apply `.contentTransition(.symbolEffect(.replace))` and `.symbolEffect(.bounce, value: isSaved && !reduceMotion)` with an optional quick pulse (`.spring(response: 0.22, dampingFraction: 0.56)`), plus semantic `Theme.success` fill/glow. Reset any temporary pulse cleanly without blocking subsequent taps.
