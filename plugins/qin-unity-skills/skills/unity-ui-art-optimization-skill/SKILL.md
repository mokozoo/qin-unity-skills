---
name: unity-ui-art-optimization-skill
description: Optimize Unity UI artwork by reusing frames, repeat tiles, shader tints and replaceable icon or portrait layers. Use for block-aligned 9-slice, seam and color checks in Unity, shared backgrounds, baked variants and measured texture or bundle savings in uGUI and UI Toolkit.
---

# Unity UI Art Optimization

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

Trace the actual image, control, sizes, states, atlas and build inclusion. Keep the current renderer and owners. Existing Canvas controls follow [Unity uGUI](../unity-ugui-skill/SKILL.md#choose-an-operation). Never migrate them to UI Toolkit or change their hierarchy, Prefabs, bindings or hit targets. Demonstrate additional layers in a disposable example when the existing control lacks those slots.

Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) for explanations. [Review runtime costs](../unity-performance-skill/SKILL.md#review-every-unity-task) and [share reusable improvements](../unity-code-skill/references/contributing.md#submit-a-skill-change).

## Choose an operation

| Request | Procedure |
| --- | --- |
| Generate icons in several colors, ranks, sizes or portraits | [Design the reusable pieces](references/reuse.md#design-the-reusable-pieces). |
| Optimize an existing frame, background or baked icon family | [Extract exact candidates](references/reuse.md#extract-exact-candidates) with the [offline tool](scripts/compact_ui.py). |
| Optimize a compressed border or check its four corners | [Compare compressed frames in Unity](references/reuse.md#compare-compressed-frames-in-unity). Retain the original on any mismatch or incomplete comparison. |
| Choose between stretching, Repeat and shader tint | [Bind to the existing renderer](references/reuse.md#bind-to-the-existing-renderer). |
| Show real savings or reject a change | [Measure the tradeoff](references/reuse.md#measure-the-tradeoff) and [replay the Unity example](references/reuse.md#replay-the-unity-example). |

For sliced frames require a fresh native comparison before any replacement. For every candidate, [measure the tradeoff](references/reuse.md#measure-the-tradeoff) and [check asset admission](../unity-assets-skill/SKILL.md#admit-artwork-and-textures) before changing game assets.
