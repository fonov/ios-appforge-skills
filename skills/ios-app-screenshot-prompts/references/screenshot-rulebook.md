# App Store Screenshot Rulebook

Use this rulebook when defining App Store screenshot prompts for iOS apps.

## Core

- One screenshot equals one idea.
- Screenshots sell the app's value, not decorative art.
- Use real app UI as the largest and most important element.
- Claims and UI elements match shipped app behavior.

## Layout

Use this default structure:

1. Small top-left badge.
2. Huge ultra-bold headline, two lines maximum.
3. Short readable subheadline.
4. One top-right folding icon as the only visual icon/accent.
5. Large centered front-facing iPhone frame with real UI.

The headline should be readable in search preview. When using a two-line headline, make line one white and line two the app accent color if that matches the chosen style.

## Geometry

- Canvas: `1242x2688 px` for iPhone 6.5" screenshots or `1320x2868 px` for iPhone 6.9" screenshots.
- If the user specifies a device class or existing Fastlane screenshots already define the size, preserve that exact target.
- Export: PNG, RGB/sRGB, no alpha.
- Phone: centered, front-facing, no tilt, no strong perspective.
- Phone size: about 65-80% of canvas height.
- Huge-phone style: side margins around the phone can be 5-7%.
- Bottom crop is allowed only if no important UI is cut.
- Preserve exact output resolution when regenerating a specific screenshot.

## Safe Areas

- Keep text inside 8-12% left/right padding.
- Keep important text in the upper 35-40%.
- Keep essential content away from edges and crop zones.

## Visual Style

- Use the app's actual color system.
- Prefer dark graphite or clean app-native surfaces for modern utility/productivity apps.
- Use one primary accent color across the series.
- Add subtle glow only when it supports the hierarchy.
- Avoid rainbow gradients, noisy photography, excessive 3D, and poster-like composition.

## Folding Icon

Use exactly one small top-right folding icon as the visual accent.

Good folding icon concepts:

- shield/lock for privacy;
- checkmark for completion;
- calendar for schedules/logs;
- chart for progress;
- list/plus for selection or creation;
- palette/sliders for customization;
- export/share for output flows.

The icon supports the screenshot message while the phone and headline remain dominant.

## Negative Prompt Baseline

```text
poster art, cinematic scene, tilted phone, angled 3D mockup, warped screen, distorted UI, fake UI, invented controls, tiny phone, clutter, many floating icons, excessive glow, rainbow colors, unreadable small text, text near edges, cropped headline, cropped important UI, transparent background, alpha channel, wrong resolution, changing the real app screenshot
```

## QA Checklist

- Badge, headline, subtitle, folding icon, phone, and negative prompt are present.
- Screenshot has one idea.
- Real UI remains unchanged.
- Phone is huge, centered, and undistorted.
- Folding icon is the only visual icon/accent.
- Text is readable and within safe areas.
- Output size and file constraints are explicit.
- Prompt forbids fake UI and device distortion.
