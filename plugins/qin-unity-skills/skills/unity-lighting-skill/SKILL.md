---
name: unity-lighting-skill
description: Choose and audit Unity 3D scene lighting, light baking, indirect illumination, shadows, reflection probes, SSR, Global and Local Volumes, and Forward or Deferred paths. Use for 3D lighting optimization, Unity 6.7 URP migration repeatable UnityCar lighting recordings, FPS and GPU comparisons, and lighting settings that appear to do nothing.
---

# Unity 3D Lighting

**Project rules come first.** Follow the game's lighting workflow and supported targets. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a grouped or native plugin install, first run `python3 -IB "../unity-code-skill/scripts/skill_pack_update.py" use` from this Skill folder unless offline, read-only or updates are disabled. On `updated`, reopen this file. Continue locally on failure. Set `QIN_SKILLS_OFFLINE=1` for local-only companion commands.

Before running tools, [check the runtime and dependencies](../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies). Use the newest compatible stable release for required installations and verify the operation after repair.

Start with the camera that renders the object. Establish the Editor and package versions, active quality level, selected pipeline, renderer, target device, frame budget and what must move or change. For a source review, separate serialized choices from observed behavior. Keep missing settings and unmeasured costs explicit.

For a [corridor review](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change), move a character through a doorway and turn the reflected lamp out of view. Check the character's diffuse light, the static wall's shadow, the floor's off-screen fallback and the camera's blended overrides separately. A brighter floor alone cannot verify any of the other three.

## Choose an operation

| Question | Procedure |
| --- | --- |
| How do I record the car or compare lighting in a changing game? | [Record a lighting comparison](references/recording.md#record-a-lighting-comparison), [choose controlled pairs](references/recording.md#choose-controlled-pairs) and [check the current inputs](references/recording.md#check-the-current-inputs). |
| Which settings actually drive this frame, including an older project? | [Trace the camera and frame](references/rendering.md#trace-the-camera-and-frame). For URP 17.7 use the [Editor audit](references/rendering.md#read-a-scene-in-unity) and [portable source](assets/Editor/QinLightingAudit.cs). |
| Should this camera use Forward, Forward+, Deferred or Deferred+? | [Choose a rendering path](references/rendering.md#choose-a-rendering-path) using the lit receivers and target hardware. |
| Which lights, shadows and bounces must change? | [Choose light modes](references/illumination.md#choose-light-modes) and [budget shadows](references/illumination.md#budget-shadows). |
| What needs a bake, Light Probes, APV or real-time GI? | [Bake and check receivers](references/illumination.md#bake-and-check-receivers) or [evaluate dynamic bounce](references/illumination.md#evaluate-dynamic-bounce). |
| Which reflections need to update? | [Choose a reflection source](references/reflections.md#choose-a-reflection-source) and [set up URP screen space reflections](references/reflections.md#set-up-urp-screen-space-reflections). |
| Where do I set Global Volume, exposure, ambient occlusion or reflection range? | [Find the control](references/reflections.md#find-the-control), then [configure the camera volumes](references/reflections.md#configure-the-camera-volumes). |
| What is obsolete, or which configuration wins? | [Audit a migration](references/rendering.md#audit-a-migration) and [verify a candidate](references/rendering.md#verify-a-candidate). |

Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) to trace one control to its result. Keep 2D lights and shader implementation with Unity Shader and gameplay cues with Unity Effects. Finish changes with the [runtime cost review](../unity-performance-skill/SKILL.md#review-every-unity-task). [Share a verified correction](../unity-code-skill/references/contributing.md#submit-a-skill-change).
