# Direct-Manipulation Touch Gestures

Use this module when building pull-to-dismiss players/sheets, horizontal step swipes, or swipeable toasts.

## 1. Pull-to-Dismiss (1:1 Tracking, Rubber-Band & Velocity)

Direct manipulation must follow the finger 1:1 from pixel zero, derive backdrop opacity/scale from drag progress, allow dismissing either by **distance OR velocity**, and never reset offset to `0` right before calling `dismiss()` (or the view visibly snaps back before vanishing).

### Parameters Proven in Production (`ResultView`)
- **Axis lock before engaging**: `abs(dy) > 10 && abs(dy) > abs(dx) * 1.25`
- **Downward tracking**: 1:1 `dy`
- **Upward rubber-band**: damped resistance `dy * 0.22` (gives physical boundary feedback instead of dead wall)
- **Derived background & card scale**:
  - `dismissProgress = min(max(dragOffsetY / 260, 0), 1)`
  - Background surface opacity: `1 - Double(dismissProgress) * 0.35`
  - Player card scale: `1 - dismissProgress * 0.08`
- **Dismiss threshold**: `dy > 130 || (vy > 650 && dy > 24)` -> trigger `dismiss()`
- **Snap-back spring** (when threshold not met): `.spring(response: 0.34, dampingFraction: 0.78)`

### CRITICAL Guard: Child Scrubbers & Scrollables
Never let a container pull-to-dismiss steal drags from horizontal scrubbers (`SeekBar` / progress bar) or nested `Slider`s: track `onScrubbingChanged(Bool)` on the child scrubber and `guard !isScrubbingProgress else { return }` inside the outer `DragGesture`.

## 2. Axis-Locked Horizontal Step Swipe (`CreateView`)

For multi-step screens that already have vertical scrolling and horizontal controls:
- **Activation threshold**: `DragGesture(minimumDistance: 28)`
- **Axis lock in `onChanged`**: `guard abs(dx) > max(36, abs(dy) * 1.75) else { return }`
- **Rubber-band offset**:
  - Valid step in that direction: `dx * 0.24`
  - Boundary (no adjacent step): `(dx >= 0 ? 1 : -1) * min(22, abs(dx) * 0.10)`
- **Commit condition in `onEnded`**:
  - `abs(dx) > max(44, abs(dy) * 1.55)` AND (`abs(dx) > 84 || (abs(vx) > 540 && abs(dx) > 44)`)
- **Snap-back**: `.spring(response: 0.28, dampingFraction: 0.82)`

### CRITICAL Guards for Nested Controls
Block step swipes whenever:
1. Asynchronous blocking work is in progress (`isPlanningScript`, loading modal),
2. The user is dragging a `Slider` (`isAdjustingDurationSlider`) or swiping an inner horizontal carousel (`ScrollView(.horizontal)` / `LazyRow`).

## 3. Swipeable Toasts & Banners (Hitbox Ordering Pitfall)

Users instinctively flick toasts or top celebration banners away.

### CRITICAL SwiftUI Modifier Ordering Pitfall
When attaching `.gesture(...)` to a toast positioned via `.padding(.bottom, 112)` or `.padding(.top, 8)`:
- **Wrong:** `.padding(.bottom, 112).contentShape(Rectangle()).gesture(...)` — stretches the invisible gesture hitbox across `112pt` of empty screen space, **blocking taps on CTA buttons underneath**.
- **Right:**
  ```swift
  AppToast(message: toastMessage)
      .contentShape(Rectangle()) // tight around the pill only
      .offset(y: toastDragOffsetY)
      .opacity(...)
      .gesture(DragGesture(minimumDistance: 8)...)
      .padding(.bottom, 112)     // outer placement AFTER gesture!
      .transition(.move(edge: .bottom).combined(with: .opacity))
  ```
- Dismiss toast downward (`dy > 36 || vy > 320`); dismiss top banner upward (`dy < -28 || vy < -280`).

## 4. Jetpack Compose Equivalents

- **Pull-to-dismiss / Toast swipe**: `Modifier.offset { IntOffset(0, offsetY.roundToInt()) }` + `pointerInput(Unit) { detectVerticalDragGestures(...) }` with `VelocityTracker` and `Animatable(0f)` `animateTo(0f, spring(dampingRatio = 0.78f, stiffness = Spring.StiffnessMediumLow))`.
- **Horizontal step swipe**: `pointerInput` custom await-touch loop checking `abs(dx) > touchSlop && abs(dx) > abs(dy) * 1.75f` before consuming horizontal events so `VerticalPager` / `LazyColumn` / `Slider` children keep priority.
