# Screenshot Generation Workflow

## Inputs

- App name and bundle/release target.
- Supported locales.
- UI states to show.
- Real UI screenshots for every locale/state.
- Target Fastlane output folder.
- Target App Store device size.
- App accent color and approved visual reference.
- Per-screen badge, headline, subtitle, icon, and product message.
- Existing generated screenshots/contact sheets or prior approval samples, if any.

## Output Paths

Use one of these patterns:

- Shared app screenshots: `fastlane/screenshots/<locale>/screen_01.png`.
- App-specific screenshots: `fastlane/<app>_screenshots/<locale>/screen_01.png`.

Keep product screenshots separate when a repo ships multiple apps. Do not overwrite another app's screenshots unless explicitly requested.

Subscription App Review screenshots are not product-page screenshots. Keep them outside the app screenshot upload staging tree, for example `fastlane/subscription-review.png` or `fastlane/<app>-subscription-review.png`, and upload them only through the subscription setup lane.

## Batch Procedure

1. Generate one English screenshot first when the user asks for approval or when style is not locked.
2. Check the approval sample for Apple iPhone frame accuracy, readable text hierarchy, correct app accent color, approved icon direction, and unchanged source UI.
3. After approval, generate all remaining English screenshots, then remaining locales.
4. Keep the same visual system across all locales and screens.
5. Use localized source UI screenshots for localized App Store screenshots; do not ask the image model to translate the UI.
6. Normalize filenames to `screen_01.png` through `screen_NN.png`.
7. Validate dimensions, count, PNG signature, and no alpha.
8. Build a contact sheet if useful for quick review.

## Generation Notes

- Do not create or use repo-local custom scripts, HTML/CSS templates, or local CLI tools that generate final App Store marketing PNGs by compositing screenshots, drawing frames, or templating text. Capture scripts for raw UI and validation scripts are fine.
- Final screenshots must be produced natively via LLM Image Generation (`GenerateImage` / `gpt-image-2`) with the real simulator UI screenshot passed as a reference image. Optionally pass an approved App Store style reference for layout and framing.
- Prefer the native `GenerateImage` tool with `reference_image_paths`. Use `gpt-image-2` through the OpenAI API/CLI when that path is required.
- If the model outputs the wrong size, frame, palette, or altered UI, regenerate with stricter prompt text before batch generation.
- If the user changes target device class, resize/regenerate to the target App Store dimensions before uploading. Prefer iPhone 6.5" `1242x2688`; release upload staging should contain only the 6.5" set unless the current task explicitly names another display class.
