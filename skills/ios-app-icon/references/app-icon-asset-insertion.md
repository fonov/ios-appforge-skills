# iOS App Icon Asset Insertion

Use this reference after `imagegen` produces the selected 1024x1024 icon source.

## Locate The Icon Set

- Inspect the target's asset catalog settings and existing `Assets.xcassets` folders.
- Prefer the existing `AppIcon.appiconset` used by the app target.
- If the project has multiple app targets, install the icon into the app target selected by the build handoff.

## Prepare The Source

- Save the selected generated icon under the project, for example `Resources/AppIcon/source-1024.png` or directly inside `AppIcon.appiconset` when that matches the project pattern.
- Verify PNG format, 1024x1024 pixels, opaque RGB/RGBA with no transparent pixels, and a clean central silhouette.
- Preserve a stable filename so future refreshes can replace the icon predictably.

## Asset Catalog

Use the project's existing icon strategy:

- Single source icon workflows may keep only the 1024x1024 marketing image when the build pipeline generates renditions.
- Full `AppIcon.appiconset` workflows should include the required idiom/scale entries and matching `Contents.json`.
- Keep `Contents.json` valid JSON and avoid deleting target-specific keys already used by the project.

## Verification

- Confirm the app target points to the expected app icon set.
- Confirm the icon source is inside the workspace rather than only under `$CODEX_HOME/generated_images`.
- Confirm build or asset validation sees the icon set.
- Report source path, asset catalog path, and any follow-up generation needed.
