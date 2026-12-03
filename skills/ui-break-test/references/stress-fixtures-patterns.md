# Debug Stress Fixtures & Layout Hardening Patterns

## 1. SwiftUI Pattern (`#if DEBUG`)

Keep all fixtures and toggles strictly inside `#if DEBUG` and register the debug key in Developer Menu's `resetAll()` list:

```swift
// DevMenuView.swift
#if DEBUG
@AppStorage("debugStressFixtures") private var debugStressFixtures = false
#endif

// Inside Form / Section:
#if DEBUG
Toggle("UI Stress Fixtures (Break-UI)", isOn: $debugStressFixtures)
    .accessibilityIdentifier("settings.dev.stressFixtures")
#endif
```

Expose a deterministic fixture enum only in `#if DEBUG`:
```swift
#if DEBUG
enum BreakUIStressFixtures {
    static let interrupted99ID = UUID(uuidString: "99999999-1111-4444-8888-000000000005")!

    static let projects: [Project] = [
        // 1. Long unbreakable German compound / email / URL
        // 2. RTL / BiDi Arabic/Hebrew + Latin + digits
        // 3. Minimal "X" single-char title
        // 4. Long 90-char #hashtag + max variant/badge metadata
        // 5. 99% boundary interrupted job (matching interrupted99ID)
        // 6. Thai + Devanagari tall ascender/matra script
    ]

    static let jobs: [UUID: JobState] = [
        interrupted99ID: JobState(status: .interrupted, progress: 0.99)
    ]
}
#endif
```

### Production Pitfall (Interrupted State & Progress Clamping)
1. Prepend `BreakUIStressFixtures.projects` before real items (`debugStressFixtures ? BreakUIStressFixtures.projects + items : items`) and also resolve `jobs[item.id] ?? syntheticJob` wherever cards **and detail screens** look up job/result state — otherwise tapping a synthetic `99%` interrupted stress card crashes or opens an empty screen.
2. When displaying percentages (`progress`), ensure clamping only protects `0.0...1.0` (`min(max(progress, 0), 1)`) and never artificially clamps active/interrupted progress down to `95%` when `99%` is reported.

## 2. Jetpack Compose Pattern (`BuildConfig.DEBUG`)

```kotlin
// Stored in debug-only preferences or BuildConfig.DEBUG-gated DevRepository
if (BuildConfig.DEBUG && debugPrefs.stressFixturesEnabled) {
    items = BreakUiStressFixtures.sampleItems + items
}
```
Place the toggle in the debug-only Developer Settings screen (or `src/debug/`), never in release resources or Play Console metadata strings.

## 3. Common Layout-Hardening Fixes Checklist

### SwiftUI
- **Header / Row Overflow**: Give trailing action pills `.fixedSize()` or `.layoutPriority(1)`, and give titles `.frame(maxWidth: .infinity, alignment: .leading)` + `.lineLimit(1...2)` + `.truncationMode(.tail)`.
- **Long Unbreakable Words**: Add `.allowsTightening(true)` and `.minimumScaleFactor(0.85)` only where compression is legible; otherwise wrap at 2 lines instead of pushing sibling controls off-screen.
- **Tall Non-Latin Scripts (Thai / Hindi)**: Never hardcode cramped fixed heights (`height: 20`) on multiline labels; use `minHeight` + vertical padding and `.fixedSize(horizontal: false, vertical: true)`.
- **RTL Mirroring**: Avoid hardcoded `.left`/`.right`; use `.leading`/`.trailing` and `Image(systemName:)` directional symbols.

### Jetpack Compose
- **Row Overflow**: Put `Modifier.weight(1f, fill = false)` on flexible title `Text(...)` so trailing badges/chips never get pushed off-screen.
- **Truncation**: Pair `maxLines = 1..2` with `overflow = TextOverflow.Ellipsis` (never default unbounded wrap inside fixed-height cards).
- **Tall Scripts / Font Scale**: Prefer `Modifier.heightIn(min = ...)` over fixed `Modifier.height(...)`; set `includeFontPadding` / sufficient `lineHeight` so Thai/Devanagari diacritics do not clip.
- **Touch Targets**: Keep interactive small icons `Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)` (Compose) / `44x44pt` (SwiftUI) while keeping visible visual pills compact.
