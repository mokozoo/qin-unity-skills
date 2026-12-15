---
name: unity-shader-skill
description: Author or debug Unity Shader Graph, ShaderLab, HLSL and material bindings. Use for Sprite Lit, mesh shading, masks, emission, dissolve, distortion, lighting and VFX output surfaces.
---

# Unity Shader

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) for explanations. Before delivery [review the affected runtime costs](../unity-performance-skill/SKILL.md#review-every-unity-task) and [share reusable improvements](../unity-code-skill/references/contributing.md#submit-a-skill-change).

Start at the visible draw. Bind the actual renderer, material slot, pipeline and property owner. A static repair needs that draw and its consumers. For a moving effect, take the [subject and clock](../unity-effects-skill/SKILL.md#scope-one-subject) from Unity Effects. Hand particle birth, travel and contacts to [Unity VFX](../unity-vfx-skill/SKILL.md#choose-an-operation).

For linked work use the game's registered library interface to [check cases by visible mechanism](../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job). Adapt verified, compatible parts. With no usable case or in a standalone project, [build from the renderer](references/materials.md#build-from-the-renderer) using the game's own inputs. Run the [native draw checks](references/materials.md#verify-the-active-draw) for changes.

## Choose an operation

| Intent | Procedure |
| --- | --- |
| Find a shader case or carry a fix forward | [Select a case](../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job) and [record a tested technique](../unity-effects-skill/references/effect-cases.md#extend-the-right-casebook). |
| Light or tint a world sprite | [Use the receiving Sprite Lit target](../unity-effects-skill/references/sprite-lit-graphs.md#start-with-the-renderer), [wire the editable tint](../unity-effects-skill/references/sprite-lit-graphs.md#wire-a-minimal-lit-tint) and [test Light 2D response](../unity-effects-skill/references/sprite-lit-graphs.md#verify-the-rendered-shader). |
| Shade a mesh, UI element, particle output or fullscreen pass | [Select the executing pass](references/materials.md#build-from-the-renderer) and check the [VFX output binding](../unity-effects-skill/references/graph-and-shader.md#author-the-live-graphs) when applicable. |
| Reveal a ring, propagate a hit or dissolve a surface | [Drive coverage and transport separately](references/materials.md#reveal-a-surface-from-a-contact). |
| Keep an emissive outline on a fading body | [Separate line coverage from opacity](references/materials.md#fade-the-body-and-keep-the-line). |
| Share HLSL with Shader Graph or compare a migration | [Bind the same calculation to both callers](references/materials.md#share-a-calculation-across-passes). |
| Debug missing, pink or misplaced pixels, lighting or overdraw | [Verify the active draw](references/materials.md#verify-the-active-draw) and [trace unintended cuts](../unity-effects-skill/references/rendering-and-verification.md#trace-an-unexplained-straight-edge). |
| Recreate an editable graph from declared inputs | [Generate and compare Sprite Lit Tint three times](../unity-effects-skill/references/sprite-lit-graphs.md#generate-the-same-shader-three-times). |
