---
name: unity-game-assets-list-skill
description: Use Qin Unity alone to open a whole-platform asset website for any Unity project, defaulting to WebGL with Resources and Addressables. Review real use, maximum zoom, duplicate or obsolete art, near-4K textures and flipbooks. Optimize verified images, measure source savings and check Unity imports. Trace dynamic IDs and inspect Addressables, APK, AAB or IPA contents.
---

# Game Assets List

**Project rules come first.** Follow the game's registered build workflow. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

**Qin Unity owns the review.** This Skill reads the selected game, renders the platform website, checks asset use and peak display sizes, and applies authorized optimizations. No YoFaAssets checkout, registration, network service or website command is required. A separate portal may link to the saved page or copy a request for Codex when it is missing. It never produces a review.

Use the directory containing this `SKILL.md` as `<skill>`. Keep generated inventories and galleries with their authorized owner. Run Unity and test commands from a [tagged workspace](../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations).

For a size discrepancy, identify whether the question concerns source files, potential build inputs or bytes in one shipped archive. Preserve that distinction when an asset appears in more than one scene or bundle.

## Choose the size evidence

| Question | Evidence |
| --- | --- |
| Does each file need these pixels or this much disk space? | [Audit the source and its consumers](references/asset-audit.md#check-sizes-without-launching-unity) and compare with the largest supported gameplay or UI state. |
| Which saved Unity source files are inputs to the next build? | Use the Player input inventory for the active target. Count each source path once across all inclusion routes. Scene filters narrow the review. |
| What can Unity code report during a build? | Read the build's `BuildReport.packedAssets` and each `PackedAssetInfo.packedSize` for Unity's packed data. Use the final mobile archive for delivery bytes. |
| How large is the actual game package? | Measure the complete WebGL output and its three core files separately, or the selected IPA, AAB or APK. Build only when the user needs a new artifact. Reconcile the file size with compressed ZIP members and archive structure. |
| How much does each shipped asset occupy? | Use asset records resolved from that exact package. Measure Unity object and stream ranges for the payload view. Assign compressed bytes to an asset when its ZIP members are independently attributable. |

See [the measurement contract](references/evidence.md#measure-asset-sizes) for shared bundles, multiple physical copies, store delivery and unitemized bytes.

## Choose an operation

- For a whole-game optimization review or similar buttons, colors, sizes and repeating fills, run [Unity UI Art Optimization](../unity-ui-art-optimization-skill/SKILL.md#choose-an-operation) alongside the source and consumer check.
- [Open asset review mode for a local Unity project](references/asset-audit.md#open-asset-review-mode). Start with the complete WebGL output and capture all input routes and keep the review in that game’s Cache.
- [Measure and optimize textures](references/texture-optimization.md) across scenes, including zoom, cover crops, UVs, render targets, fallbacks, obsolete UI and flipbooks.
- [Audit each asset and explain its disk size](references/asset-audit.md#check-sizes-without-launching-unity) for an entire project, a scene or selected files. Start read-only.
- [Open selected assets in Unity](references/asset-audit.md#open-selected-assets-in-unity) to inspect imported previews, UI, Sprite and material bindings and a camera frame without a Player build.
- [Resolve dynamic game IDs](references/asset-audit.md#resolve-game-ids) before [removing obsolete assets or excluding test content](references/asset-audit.md#remove-or-disconnect-one-asset). Preserve possible runtime and authoring use, including skills and shared shaders.
- [Open the standalone asset website](#open-the-standalone-asset-website) to browse any local project, saved Unity inventory or mobile package.
- [Inventory the current Unity build inputs](#inventory-the-current-unity-build-inputs) for the website or a source asset size review.
- [Find a scene and its assets by ID](#find-a-scene-and-its-assets-by-id) when the user supplies an ID from the scene toolbar.
- [Build and review a fresh package](#build-and-review-a-fresh-package) when the task requires final compressed bytes from a new archive.
- [Run the local audit](#run-the-local-package-audit) or [open the gallery](#inspect-a-package) for an explicitly selected existing package.
- [Refresh an existing gallery](#refresh-a-gallery) with its saved inventory.
- [Read the size and optimization evidence](references/evidence.md) or [replay the Gold Panner case](references/gold-panner.md).
- Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) for technical explanations, [review affected runtime costs](../unity-performance-skill/SKILL.md#review-every-unity-task) before completion and [share verified improvements](../unity-code-skill/references/contributing.md#submit-a-skill-change) through the package owner.

## Review and optimize textures

Include the [UI reuse audit](../unity-ui-art-optimization-skill/SKILL.md#choose-an-operation) for a full game optimization request. Check shared Sprite IDs, state graphics, size and tint families, Repeat and sliced candidates before recommending independent texture reductions. Keep the scene inventory separate from the UI comparison report.

Follow the [complete texture workflow](references/texture-optimization.md) even when the user asks why the remaining cards are large or whether they still appear. Start with every requested image and its real consumers. Use [the planner](scripts/optimize_textures.py) with `plan --packed` to count every Player image once, including unassigned files. For each use, compute demand in screen pixels at the largest supported layout, zoom and animation scale. Include crop, fit, nine-slicing, padding and atlas cells. Keep the largest verified requirements across all consumers. Large file size alone cannot authorize resizing or deletion. Use [native pixel verification](references/texture-optimization.md#verify-native-pixels) for exact RGBA32 claims. Never infer use from a dependency or retirement from an unseen frame.

For authorized fixes, apply eligible reductions, resolve [duplicate and obsolete art](references/asset-audit.md#review-duplicate-and-oversized-images) with the owner, check the native import and replay the affected screens. Compare both inventories by scene and reopen the current page when requested. Explain unresolved cases individually.

## Open asset review mode

Resolve the game directory and run the [local project command](references/asset-audit.md#open-asset-review-mode) with `python3 -B "<skill>/scripts/review_project.py" --project "<game>" --live`. Default to the complete WebGL build. Follow project release preparation and profile selection in the isolated copy. Keep the platform page `index.html`, `audit.json` and `assets.csv` together in the selected game's ignored `Cache/temp-*/review/`. Check `target`, `playerStatus`, `deliveryBytes` and `coreBytes`. Use the final output for download sizes. Report missing measurements explicitly. When the user wants to see the result, open the returned URL in the built-in browser and verify the full view, a Resources or bundle input and one scene against the inventory. Rebuild after changing inputs.

Keep the platform total visible while filtering by scene, Resources, Addressables, StreamingAssets or files without a scene. Show all verified inputs, including dynamically loaded art. A scene filter shows only confirmed references. The live page drops deleted paths and replaced GUIDs and refreshes changed thumbnails. Keep optimization findings in JSON and CSV. For retired screens, [check the old and current entry points](references/asset-audit.md#retire-obsolete-ui-art) before removal.

## Open the standalone asset website

For a named game or the current Unity project, [open asset review mode](references/asset-audit.md#open-asset-review-mode) by default. For build inclusion or scene attribution, use [the Player website commands](references/player-build-inputs.md#open-the-standalone-asset-website). Verify a large file, a scene and an unassigned or shared input when present. Report source totals separately from package bytes. For nested objects in a specific build, [inspect its archive](#inspect-a-package).

## Inventory the current Unity build inputs

[Choose the export command](references/player-build-inputs.md#choose-the-export-command) for the saved target and profile. Use an isolated scan for new or changed Addressables inputs. Check the returned issues and [reconcile scene totals](references/player-build-inputs.md#reconcile-project-and-scene-sizes) using distinct source paths.

## Find a scene and its assets by ID

[Resolve the supplied GUID](references/player-build-inputs.md#scene-id-lookup) with [scene_assets.py](scripts/scene_assets.py) using the game's saved `--review` folder or an explicit `--inventory`. Verify the scene path, asset rows and source bytes.

## Build and review a fresh package

Use [review_package.py](scripts/review_package.py) when the user requests the final bytes for a new artifact. Install the pack and reader dependencies using the [first-run guide](references/build-and-review.md). Pass the requested package format and a new work directory. The standalone Android route uses the project's saved inputs and a selected Build Profile when provided. Registered projects and IPA exports use the project's existing build command.

Review the exact archive bytes and SHA-256 printed at the end. Read `report/index.html` for the gallery and `report/game-assets.json` for the grouped list in code. The build must succeed and produce the requested file before inspection begins. Keep the audit of an existing package for a request that names that artifact.

## Run the local package audit

[Audit the selected archive](references/package-inspection.md#run-the-local-package-audit) for ranked game assets, CSV export, duplicate textures or lossless candidates. Check [what each finding proves](references/evidence.md#read-the-audit-findings) before changing import settings.

### Verify a YoFaPublisher package

[Match the artifact to its receipt](references/package-inspection.md#verify-a-yofapublisher-package) by target, bytes and SHA-256 before using the frozen source revision.

## Inspect a package

[Build an offline gallery](references/package-inspection.md#inspect-a-package) from the selected archive. Verify coverage, grouped asset ownership and shared compressed entries. Report incomplete extraction explicitly.

## Refresh a gallery

[Render the saved inventory](references/package-inspection.md#refresh-a-gallery) and verify the menu, asset groups and size modes. Rescan the original artifact if evidence is missing.

## Embed the verified viewer

[Integrate the viewer](references/package-inspection.md#embed-the-verified-viewer) with the host page and verify its dependencies and archive identity.
