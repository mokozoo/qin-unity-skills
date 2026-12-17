---
name: unity-ugui-skill
description: Test, troubleshoot and lightly optimize existing Unity uGUI (UGUI) screens and Prefabs in place. Use for Canvas, RectTransform, CanvasScaler, UnityEngine.UI, TextMeshProUGUI, GraphicRaycaster and EventSystem, including Canvas controls in mixed UI projects.
---

# Unity uGUI

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

Keep uGUI in place. Do not convert it to UI Toolkit or change the user's hierarchy, Prefab structure or bindings. Testing and review are read-only. Limit requested fixes and optimizations to small, reversible changes on the existing owner.

Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) for explanations. [Review runtime costs](../unity-performance-skill/SKILL.md#review-every-unity-task) before finishing and [share reusable improvements](../unity-code-skill/references/contributing.md#submit-a-skill-change).

## Choose an operation

Trace the requested screen or control from its production opener. A `UnityEngine.Canvas` with `RectTransform` and `UnityEngine.UI` graphics or `TextMeshProUGUI` belongs here. In a mixed scene follow each control's actual renderer and input owner. A Toolkit panel elsewhere, an installed package or an Editor window does not determine the game's UI. If the scene, Prefab and runtime factory leave ownership unclear, keep the investigation read-only.

| Request | Procedure |
| --- | --- |
| Split a UI screenshot or work with a reference art style | [Open Qin Artstation via Unity Assets](../unity-assets-skill/SKILL.md#admit-artwork-and-textures) for "UI拆分" or "画风". |
| An existing button misses taps, a label clips or a panel needs a small optimization | [Work within the existing Canvas](references/canvas.md#work-within-the-existing-canvas), then [verify the result](references/canvas.md#verify-the-mounted-control). |
| Test a screen, modal, scroll view or mixed input route | [Verify the mounted control](references/canvas.md#verify-the-mounted-control). |
| Review similar buttons, SpriteSwap states, shared frames or tiled fills across existing Canvas screens | [Unity UI Art Optimization](../unity-ui-art-optimization-skill/SKILL.md#choose-an-operation) for game-wide discovery and a measured comparison. |
| Review a sliced backing or a decorative frame | [Check existing artwork and effects](references/canvas.md#check-existing-artwork-and-effects). |
| Reproduce an input optimization without a game | [Replay the Canvas test](references/canvas.md#replay-the-canvas-test). |
