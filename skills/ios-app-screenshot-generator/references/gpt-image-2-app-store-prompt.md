# gpt-image-2 App Store Prompt

Use this reference to write final prompts for `gpt-image-2`. Replace bracketed values with app- and screen-specific facts. Keep the real UI screenshot attached as the source image.

```text
Create a premium Apple App Store screenshot for a native iOS app called [APP_NAME].

This image is made specifically for the Apple App Store, for an iPhone app listing. Do not design for Google Play, Android, web, social media, landing pages, or generic mobile marketing. The result must look like a polished iOS App Store product screenshot.

Use the provided real iOS app screenshot as the main hero UI. The uploaded screenshot is final and must be treated as an immutable flat image layer. Preserve the original app UI exactly as provided.

Do not redraw the app UI.
Do not redesign the app UI.
Do not translate the app UI.
Do not change text, numbers, dates, charts, buttons, icons, tabs, colors, spacing, layout, or any visible content inside the original screenshot.
Do not invent new interface elements.
Do not improve or simplify the UI.
Do not hallucinate missing parts of the screen.
Only place the original screenshot inside an iPhone frame.

Canvas:
[WIDTH] x [HEIGHT] px.
Vertical portrait format.
PNG.
RGB/sRGB.
No transparency.
No alpha channel.
Apple App Store screenshot style only.

Background:
Use a premium dark iOS-style background.
Base color: [BACKGROUND_BASE].
Add a subtle vertical gradient from [BACKGROUND_TOP] at the top to [BACKGROUND_BASE] lower on the canvas.
Add a restrained soft glow using the app accent color [ACCENT_COLOR].
The background should feel calm, focused, modern, clean, and premium.
Do not use stock photos, lifestyle scenes, people, hands, desks, rooms, landscapes, or cinematic environments.

Device:
Place the provided real iOS app screenshot inside a huge centered front-facing iPhone frame.
The iPhone must be straight, flat, and frontal.
No tilt.
No perspective angle.
No 3D rotation.
No warped glass.
No distorted screen.
No fake reflection that hides the UI.

The phone should occupy about 70-80% of the canvas height.
Keep narrow side margins around the phone, approximately 5-7% when possible.
The bottom of the phone may be slightly cropped by the canvas edge only if no important UI content is cut.
The phone should feel large, premium, and App Store-ready.

Composition:
Use a clean Apple App Store screenshot layout.

Top-left badge:
"[BADGE_TEXT]"

Main headline:
Line 1: "[HEADLINE_LINE_1]"
Line 2: "[HEADLINE_LINE_2]"

Make headline line 1 white.
Make headline line 2 [ACCENT_COLOR].

Subheadline:
"[SUBTITLE_TEXT]"

Add exactly one small top-right accent icon:
[ICON_DESCRIPTION]

Typography:
Use large ultra-bold Apple-like typography.
The headline should be very readable at App Store preview size.
Use tight but clean two-line headline spacing.
Use white for the first headline line.
Use [ACCENT_COLOR] for the second headline line.
Use soft gray for the subheadline, approximately #B8BCC4.
The badge should be uppercase, compact, premium, and readable, with a thin accent stroke or subtle accent fill.

Layout:
Keep all text inside the upper safe area.
Use generous padding from the canvas edges.
Do not place text too close to the top, left, right, or phone edge.
The hierarchy should be:
1. badge
2. headline
3. subheadline
4. real iPhone UI

The real app UI inside the iPhone is the hero.
The marketing text supports the UI but does not overpower it.

Accent icon:
Add exactly one small top-right icon.
The icon must match the screenshot message and app category.
Use [ACCENT_COLOR] with a subtle glow.
Keep it minimal, clean, and iOS-like.
Do not add a second icon.
Do not add floating UI cards.
Do not add stickers.
Do not add extra decorative objects.
Do not add background illustrations.

App Store tone:
The screenshot should feel premium, native iOS, clean, calm, focused, trustworthy, practical, high contrast, easy to understand, not cluttered, not loud, and not like a social media ad.

Product message:
The screenshot should communicate:
[PRODUCT_VALUE_MESSAGE]

Final output:
A polished iPhone App Store screenshot that looks ready to upload to App Store Connect.
The image must be exactly [WIDTH] x [HEIGHT] px.
The original iOS app screenshot must remain visually unchanged inside the iPhone frame.
```

## Default Values

- iPhone 6.5": `[WIDTH]=1242`, `[HEIGHT]=2688`.
- iPhone 6.9": `[WIDTH]=1320`, `[HEIGHT]=2868`.
- Dark premium background: `[BACKGROUND_TOP]=#05070D`, `[BACKGROUND_BASE]=#121317`.
- Use the app's actual accent color from design tokens, screenshots, icon, or user-approved reference.

## Negative Prompt

```text
Android phone frame, Google Play screenshot, web landing page, social media ad, tilted phone, perspective phone, 3D rotation, warped screen, fake UI, invented text, translated UI, changed app interface, edited app screenshot, hallucinated charts, extra buttons, multiple phones, hands, people, stock photo, cinematic background, floating cards, stickers, second icon, extra badge, poster layout, tiny headline, cropped headline, unreadable text, transparent background, alpha channel, wrong resolution
```
