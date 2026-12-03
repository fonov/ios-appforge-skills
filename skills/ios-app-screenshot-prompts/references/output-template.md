# App Store Screenshot Prompt Pack Template

Use this structure for reusable prompt documents.

```markdown
# [App Name] App Store Screenshot Generation Prompts

[Short note in the user's language explaining the goal of the screenshot series.]

## Source Context

- Product docs:
- App Store metadata:
- Design guideline:
- UI screenshots:

## Product Message

[One paragraph describing what the app does and what claims are allowed.]

Avoid claiming:

- [unsupported feature]
- [unsupported integration]

## Visual System

- Canvas: [1242x2688 for iPhone 6.5", 1320x2868 for iPhone 6.9", or exact existing target]
- Export:
- Background:
- Primary accent:
- Secondary accent:
- Typography:
- Device geometry:
- Folding icon style:

## Master Prompt For The Whole Series

```text
[English master prompt that fixes canvas, background, device frame, real UI preservation, typography, badge/headline/subtitle structure, folding icon, and global exclusions.]
```

## Series Order

| # | Screen | Badge | Headline | Subtitle | Folding icon |
| --- | --- | --- | --- | --- | --- |
| 1 | [Screen] | `[BADGE]` | `[Line 1]\n[Line 2]` | `[Subtitle]` | [Icon] |

## Screenshot 1 - [Screen Name]

[Concise notes in the user's language.]

- Source UI screenshot:
- Badge:
- Headline:
- Subtitle:
- Folding icon:
- Accent:

### Final Prompt

```text
[English generation prompt. Require preserving the real UI exactly inside a large front-facing iPhone frame. Include exact badge, headline, subtitle, folding icon, style, and geometry. State that the folding icon is the only visual icon/accent and that no second icon or extra visual element may be added.]
```

### Negative Prompt

```text
[Screen-specific negative prompt.]
```

## Global Negative Prompt

```text
[Global negative prompt for all screenshots.]
```

## Generation Checklist

- Use the exact real UI screenshot listed for the screen.
- Preserve the real UI.
- Keep visual system consistent across the series.
- Use one badge, one headline, one subtitle, and exactly one folding icon.
- Preserve requested resolution.
- Regenerate if UI, phone geometry, resolution, or typography changes.
```
