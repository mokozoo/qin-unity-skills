# Existing uGUI screens

Keep the mounted uGUI control and its existing owners. Do not convert to UI Toolkit, add a parallel UIDocument, generate UXML or USS, or require a Toolkit screen record. Test and review without modifying the game. For a requested change, preserve the hierarchy, sibling order, Prefab links and overrides, components, serialized references, UnityEvents and input ownership. If a fix needs restructuring, leave that part unchanged and report the constraint.

## Work within the existing Canvas

1. Reproduce the issue through the actual opener. Record the scene or Prefab, Canvas render mode, event camera, sorting, CanvasScaler settings and the component that writes the affected value. Keep existing portrait and landscape variants. Trace layout groups, fitters, animation and runtime bindings before adjusting a RectTransform.
2. Change only the proven cause. For a clipped label, check the longest translation, font and available space before adjusting an existing wrap or fit setting. For repeated refreshes, skip a redundant display write only if the same value, locale and style have no pending side effects. Preserve first bind, recycled rows and reopen.
3. For a missed click, inspect the ordered hits first. Consider disabling `Graphic.raycastTarget` only on a confirmed decoration whose parent already owns the same action and hit area. Check whether a handler reads the original hit object. Keep intentional shields, drag surfaces, masks and button targets intact. [Replay the isolated case](#replay-the-canvas-test).
4. Avoid bulk edits. Do not split or merge Canvases, reparent or rename objects, add wrappers, unpack Prefabs, replace controls or text systems, swap input modules or rewire callbacks. [Verify the mounted control](#verify-the-mounted-control) after each small change.

## Verify the mounted control

- Compare the same route, state and input before and after. Check the scene and Prefab diff against the starting state, including GUIDs, file IDs, references, persistent listeners and overrides. Only the intended property or local code change should differ. Check hierarchy and binding identity again after reopening.
- At the original and affected viewport, measure the settled RectTransform corners, painted text, clipping and hit area using the active Canvas and camera. Exercise supported resize, safe area and locale changes, then restore the original state. Keep the same anchors, selection and scroll position where the flow requires them.
- Use the game's EventSystem and input module. Inspect `EventSystem.RaycastAll` in order, including the GraphicRaycaster and any competing panels. Trace the first hit to its handler. Press and release through the real input route and verify exactly one action, its destination and return. A direct `onClick.Invoke()` cannot establish hit coverage.
- Exercise disabled, cancelled, obscured and reopened states. Verify modal blocking and focus restoration, drag versus click in a ScrollRect, and the current item in a reused row where applicable. In a mixed scene, test both directions of focus transfer and check that a single input never reaches the covered surface.
- Compare the affected cost on the same workload. Report the observed count or timing, tested runtime and remaining device checks. Reject a change that breaks behavior, appearance or ownership. Label injected events separately from physical input.

## Check existing artwork and effects

[Saved controls](../scripts/saved_controls.py) locates a reference on its serialized GameObject. A fixed-anchor `savedSizeDelta` is a layout clue. Measure the mounted RectTransform after layout, scaling, orientation and state overrides. Check SpriteSwap and runtime changes separately. Keep one Image intact when a proposed split has no existing slots.

For a bordered Sprite on an existing Image, inspect [`Image.Type.Sliced` or `Image.Type.Tiled`](https://docs.unity3d.com/Packages/com.unity.ugui@2.0/api/UnityEngine.UI.Image.Type.html) for a stretched or repeated middle. Check the Sprite borders, pixels per unit, Canvas reference pixels per unit and `pixelsPerUnitMultiplier`. Check that atlas rotation is off for Canvas UI. Measure seams and generated geometry at the largest size and a fractional repeat. Preserve the existing layout owner and [audit touched images](../../unity-assets-skill/SKILL.md#admit-artwork-and-textures).

For an existing CanvasFrame, check its decorative RawImage, white tint, default UI material, mask coverage, draw order and disabled raycast target. Test RectMask2D or stencil clipping, scrolling, camera depth and texture release on disable. Keep the control's hit area unchanged. If there is no suitable slot, report the limitation and leave the hierarchy alone. [Verify the mounted control](#verify-the-mounted-control).

## Replay the Canvas test

Use a disposable empty project in the [tagged workspace](../../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations). The verified setup uses Unity 6000.7.0f1 with `com.unity.ugui` 2.7.0 and `com.unity.test-framework` 1.9.0. Copy [the test](../scripts/CanvasInputTests.cs) and [its test assembly](../scripts/CanvasInputTests.asmdef) together under `Assets/<asset_tag>/` in that project. Run the selected Unity test runner in Play Mode with filter `Qin.UGUI.Tests.CanvasInputTests`. Require a passing `DecorationKeepsTheButtonAndModalRoute` in the NUnit XML.

The fixture sends a scripted pointer click through the first raycast hit at the same screen point. Turning off only the child decoration's raycast target reduced hits from two to one. Both clicks reached the same button once each. A disabled button and an active shield added zero callbacks. Reopening added one, for three in total. The ordered components, parent relationships, target graphic and button bounds survived. This measures hit count only. Verify the receiving game's own input and performance separately.
