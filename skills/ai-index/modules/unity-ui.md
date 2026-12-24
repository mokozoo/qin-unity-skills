# Unity UI

[Check Toolkit or Canvas dependencies and the target SDK](../../../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies) against the actual host before a layout test.

Both [Toolkit](../../../unity-ui-skill/SKILL.md#choose-an-operation) and [Canvas](../../../unity-ugui-skill/SKILL.md#choose-an-operation) hand new and edited artwork to [image intake](../../../unity-assets-skill/references/texture-intake.md#pack-sprites-that-load-together) in the existing host.

[Icon halo](../../../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon) · [Native loop](../../../examples/element-frames/README.md#orbiting-notes-and-runes) · `icon-halo-phases`, `icon-halo-pass`, `icon-halo-check`.

Maintain [UI art optimization](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-ui-art-optimization-skill/GUIDE.md) in [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/`. This pack owns the entry, [launcher](../../../unity-code-skill/scripts/optimization_link.py) and [topic reader](../../../unity-code-skill/scripts/read_topic.py). Use [the companion index](https://github.com/qinbatista/qin-optimization-skill/blob/main/skills/ai-index/index.json) for implementation and tests.

[Inspect every game image](unity-procedural-art.md) with [Game Assets List](game-assets-list.md). Check mounted sizes, tints and atlas neighbors for [UI reuse](../../../unity-ui-art-optimization-skill/SKILL.md#choose-an-operation). Require [native block and render checks](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-ui-art-optimization-skill/references/reuse.md#compare-compressed-frames-in-unity) and net savings.

For a measured [Canvas generation target](../../../unity-ugui-skill/references/art-target.md#bind-art-to-a-mounted-canvas), keep only geometry validation, comparison and neutral vector output here. Each receiving game owns its traces, prompts, style and review.

Route each control by its mounted renderer. Preserve Canvas in [Unity uGUI](../../../unity-ugui-skill/SKILL.md) with [in-place changes](../../../unity-ugui-skill/references/canvas.md#work-within-the-existing-canvas) and [the standalone raycast test](../../../unity-ugui-skill/references/canvas.md#replay-the-canvas-test). Compare Toolkit and Canvas with the [Charge Pulse pointer](../../../examples/charge-pulse/Assets/Editor/Tests/CanvasPointer.cs).

[Download the 15 UI effects](https://qinbatista.github.io/qin-unity-skills/videos/) individually or in groups. Both replays use `--portrait` at matching ticks. [Publish the recordings](catalog.md#ui-guide-website) with the site.

For [clicks, rewards and animated gauges](../../../unity-ui-skill/references/ui-motion.md#choose-a-control-effect), [replay input, state and visibility](../../../unity-ui-skill/references/ui-motion.md#replay-the-ui-motion-gallery) and compare the [interactive examples](../../../examples/ui-motion/README.md).

[Bind frames](../../../unity-ui-skill/references/frame-effects.md#attach-a-frame-to-a-control) and [test both hosts](../../../unity-ui-skill/references/frame-effects.md#replay-the-frame-gallery). See [gallery and depth tests](../../../examples/element-frames/README.md) for FrameSurface and WorldComparison.

[Host selection](../../../unity-ui-skill/references/adaptation-guide.md#identify-the-running-host) precedes aspect selection. Check [ScreenViewport](../../../unity-ui-skill/assets/ScreenViewport.cs), [CSS insets](../../../unity-ui-skill/assets/ScreenViewport.jslib) and [iPad top edges](../../../unity-ui-skill/assets/ScreenViewport.mm) in portrait and both landscape directions. Preserve obstacles and dividers when `QinPadHiddenBar` rejects a rotated strip. Replay the [same-size regression](../../../unity-ui-skill/references/screen-profiles.md#screen-adaptation-regression) and [Gold Panner case](../../../unity-ui-skill/references/gold-panner.md#clear-window-and-mobile-window).

[Isolate a device report](../../../unity-ui-skill/references/adaptation-guide.md#isolate-a-device-report), update the owner's [scope and evidence](../../../unity-ui-skill/references/screen-adaptation-record.md#report-and-scope) and retest the affected route and unchanged controls. For recurrences read [symptom checks](../../../unity-ui-skill/references/adaptation-guide.md#diagnose-a-recurring-layout-failure) and [shared versus local examples](../../../unity-ui-skill/references/gold-panner.md#distinguish-shared-and-local-failures) before revising profiles or expectations.

Run the [Gold Panner header check](../../../unity-ui-skill/references/gold-panner.md#check-the-five-header-controls) on incoming and staged policies and CLI captures, independently of game assertions. Inspect [opened panels](../../../unity-ui-skill/references/gold-panner.md#shops-lists-and-dialogs) for camera or Back overlap and uneven drawers.

Keep the [top resource row](../../../unity-ui-skill/references/adaptation-guide.md#fit-the-top-resource-row) on one line across Duo displays. Use the lane beside the cover camera and clear that geometry on the inner display. Align corner actions and resources on clear windows. Test both scenes with and without obstructions. Recheck rounded hit targets when the system edge extends below the camera.

[UI artwork sizing](../../../unity-ui-skill/references/artwork-intake.md#size-ui-artwork) compares projected reference pixels with same-game peers.

[Unity UI](../../../unity-ui-skill/SKILL.md) owns Toolkit [templates](../../../unity-ui-skill/references/layout-and-input.md#hierarchy-and-reuse) and [screen adaptation](../../../unity-ui-skill/references/screen-adaptation.md). Check [profile configuration](../../../unity-ui-skill/assets/screen-layouts.json), [geometry](../../../unity-ui-skill/assets/ScreenLayoutPolicy.cs) and [iPhone Duo capture cases](../../../unity-ui-skill/references/screen-profiles.md#capture-each-iphone-duo-display-separately). Follow [YoFaAssets intake](../../../unity-ui-skill/references/artwork-intake.md#yofaassets-split-to-unity) and [resizable backings](../../../unity-ui-skill/references/artwork-intake.md#resize-buttons-and-panels) for both renderers. Compare the [installed image replay](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/performance-cases.md#replay-the-image-optimization-examples) and [illustrated native controls](https://github.com/qinbatista/qin-optimization-skill/blob/main/examples/image-optimization/README.md#one-backing-for-a-panel-and-two-buttons).

Use [adapt an existing screen](../../../unity-ui-skill/SKILL.md#adapt-an-existing-screen) and [set bounds for each group](../../../unity-ui-skill/references/screen-adaptation.md#set-bounds-for-each-group). Distinguish [the group’s declared center](../../../unity-ui-skill/references/screen-adaptation.md#center-a-group-within-its-declared-bounds) from the safe midpoint. On a centered HUD, [fit the top resource row](../../../unity-ui-skill/references/adaptation-guide.md#fit-the-top-resource-row) in clear, side-camera, overlapping and narrow panes. Check the current configuration, restored anchors and display transfers with the [layout regression](../../../unity-ui-skill/references/screen-profiles.md#screen-adaptation-regression).

For template sizing, instance bindings and painted contrast, [inspect the mounted UXML tree](../../../unity-ui-skill/references/layout-and-input.md#import-and-inspect-the-mounted-tree). [Action feedback](../../../unity-ui-skill/references/layout-and-input.md#give-actions-visible-feedback) covers targets, interrupted presses and reduced motion.

[Localized content](../../../unity-ui-skill/references/layout-and-input.md#localized-content) owns resource keys, first-screen refresh, formatting, glyphs and state/viewport coverage.

Separate the [fixture device matrix](../../../examples/charge-pulse/UI-CASES.md) from [whole-game routes](../../../unity-ui-skill/references/layout-and-input.md#inventory-and-test-a-whole-ui). For translation checks see the [fixture string table](../../../examples/charge-pulse/Assets/Editor/Tests/ResponsiveLayouts/LayoutStrings.json), [compact HUD regression](../../../examples/charge-pulse/README.md#compact-hud-regression) and [German confirmation capture](../../../examples/charge-pulse/duo-outer-dialog.png).

[Measure in UIKit points through a fold](../../../unity-ui-skill/references/screen-adaptation.md#measure-iphone-fit-in-the-running-player). Separate real, preset and synthetic [iPhone results](../../../examples/charge-pulse/iphone-adaptation/README.md). Replay Duo resize, hinge reflow, SE joystick and Waypoint toolbar both ways.

[Inspect the opened page](../../../unity-ui-skill/references/adaptation-guide.md#inspect-the-opened-page) after navigation and live resizing. The [Gold Panner cases](../../../unity-ui-skill/references/gold-panner.md#shops-lists-and-dialogs) cover wallet columns, bag scroll clips, merchant receipts and overlays.

## One record per mounted screen

Use the [adaptation guide](../../../unity-ui-skill/references/adaptation-guide.md) and [blank record](../../../unity-ui-skill/references/screen-adaptation-record.md) for surface, window, regions, exceptions and acceptance. Verify native orientation before applying the [Gold Panner casebook](../../../unity-ui-skill/references/gold-panner.md)'s historical outer-landscape exception. The [public guide](https://qinbatista.github.io/qin-unity-skills/) renders all three.

## Foreground and gameplay geometry

Verify [painted navigation clearance, playfield and camera-aligned input](../../../unity-ui-skill/references/screen-adaptation.md#protect-the-subject-when-the-window-changes-shape) on the unfolded display.

[Foreground spacing](../../../unity-ui-skill/references/layout-and-input.md#keep-visible-ui-groups-separated) covers gaps, sliced trim and short-pane reflow around fixed actions. Verify painted separation and picking across resize, nested return and display transfer.

[Unity iPhone Duo](../../../unity-iphone-duo-skill/SKILL.md) owns native replay. Check [rounded corners](../../../unity-ui-skill/references/screen-adaptation.md#clear-rounded-window-corners) and [prior failures](../../../unity-iphone-duo-skill/references/regression-and-lessons.md). Games own layout, packaging and cases.

Check [illustrated stock lists](../../../unity-ui-skill/references/layout-and-input.md#fit-an-illustrated-stock-list) for translated prices, narrow columns and scrolling. Measure tab joins and navigation during refresh. Preserve art proportions and height, crop repeated strips at source and check controls over painted cabinets.
