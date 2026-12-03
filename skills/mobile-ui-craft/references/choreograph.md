# Screen Choreography & Multi-Step Transitions

Use this module when multiple sections appear on screen together, a wizard advances/retreats between steps, or multi-stage progress completes.

## 1. Role-Based Entrance Hierarchy (`<300ms` total)

Do not wrap an entire screen in one `opacity` fade or let staggered rows drag past `300ms`. Assign each visible region a role:

| Tier | Role on Screen | Delay | Offset Y | Duration |
|---|---|---|---|---|
| **Static** | Top bar, navigation chrome, bottom sticky CTA | `0ms` | `0pt` | Immediate (no entrance jump) |
| **Lead** | Hero banner, primary active stage card | `0ms` | `12pt` | `340ms` (`140ms` if `reduceMotion`) |
| **Support** | Tabs, secondary grid, project cards | `45ms` | `8pt` | `340ms` |
| **Decoration** | Subtle badges, auxiliary dividers/accents | `85ms` | `0pt` | `340ms` |

Run the entrance **once** on initial mount (`guard !hasAppeared else { return }`), deferring `hasAppeared = true` to the next main-actor tick (`Task { @MainActor in hasAppeared = true }`) so SwiftUI renders the initial frame cleanly before animating.

### SwiftUI
```swift
private enum ChoreographTier {
    case lead, support, decoration
    var delay: Double {
        switch self { case .lead: 0; case .support: 0.045; case .decoration: 0.085 }
    }
    var offsetY: CGFloat {
        switch self { case .lead: 12; case .support: 8; case .decoration: 0 }
    }
}

private extension View {
    func choreographEntrance(visible: Bool, tier: ChoreographTier, reduceMotion: Bool) -> some View {
        self
            .opacity(visible ? 1 : 0)
            .offset(y: visible ? 0 : (reduceMotion ? 0 : tier.offsetY))
            .animation(
                .timingCurve(0.23, 1, 0.32, 1, duration: reduceMotion ? 0.14 : 0.34)
                    .delay(reduceMotion ? 0 : tier.delay),
                value: visible
            )
    }
}
```

### Jetpack Compose
Use `LaunchedEffect(Unit) { visible = true }` and `AnimatedVisibility` / `animateFloatAsState` per tier with `tween(durationMillis = 340, delayMillis = 0 / 45 / 85, easing = CubicBezierEasing(0.23f, 1f, 0.32f, 1f))`, leaving top bar and primary sticky CTA static.

## 2. Directional Step Transitions (`ZStack` Anchor Pitfall)

When transitioning between steps (`step1 -> step2` or `step2 -> step1`), track direction (`stepTransitionDirection: CGFloat = new >= old ? 1 : -1`) and pair directional horizontal slide (`±18pt`) with opacity over `240ms`:

```swift
private var stepTransition: AnyTransition {
    if reduceMotion { return .opacity }
    let dir = stepTransitionDirection
    return .asymmetric(
        insertion: .offset(x: 18 * dir).combined(with: .opacity),
        removal: .offset(x: -18 * dir).combined(with: .opacity)
    )
}
```

### CRITICAL Production Pitfall (SwiftUI Layout Jump)
If `.id(currentStep)` + `.transition(...)` sits directly inside a `VStack`, SwiftUI places the outgoing step and incoming step into two stacked slots simultaneously during the transition — causing a jarring **vertical height jump**.

**Fix:** Always wrap the keyed `stepContent` inside a **`ZStack(alignment: .top)`** (SwiftUI) or **`AnimatedContent(targetState = step, contentAlignment = Alignment.TopCenter)`** (Compose) with `slideInHorizontally { width -> (18.dp * dir).roundToPx() } + fadeIn(tween(240))` together with `slideOutHorizontally { ... } + fadeOut(tween(180))`. That guarantees overlapping transitions share exact top alignment with zero vertical jump.

## 3. Completion Stage Checkmark Accents

In multi-stage pipelines (e.g., step checklists / generation progress), mark completed stage icons with `.contentTransition(.symbolEffect(.replace))` + `.symbolEffect(.bounce, value: isDone && !reduceMotion)` and subtle scale (`active ? 1.04 : (done ? 1.0 : 0.96)`) animated with `.spring(response: 0.32, dampingFraction: 0.72)`.
