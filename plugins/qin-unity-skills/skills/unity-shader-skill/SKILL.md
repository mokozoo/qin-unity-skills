---
name: unity-shader-skill
description: Open the offline Common 2D Shader demo. Install each new Unity 2D game’s editable shader, generate Normal, Mask and HDR maps, wire player switches and add Light 2D. Author or debug Shader Graph, ShaderLab, HLSL, Sprite Lit, mesh shading, UI frames, VFX surfaces, dissolve and distortion.
---

# Unity Shader

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a grouped or native plugin install, first run `python3 -IB "../unity-code-skill/scripts/skill_pack_update.py" use` from this Skill folder unless offline, read-only or updates are disabled. On `updated`, reopen this file. Continue locally on failure. Set `QIN_SKILLS_OFFLINE=1` for local-only companion commands.

Before running tools, [check the runtime and dependencies](../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies). Use the newest compatible stable release for required installations and verify the operation after repair.

Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) for explanations. Before delivery [review the affected runtime costs](../unity-performance-skill/SKILL.md#review-every-unity-task) and [share reusable improvements](../unity-code-skill/references/contributing.md#submit-a-skill-change).

Start at the visible draw. Bind the actual renderer, material slot, pipeline and property owner. A static repair needs that draw and its consumers. For a moving effect, take the [subject and clock](../unity-effects-skill/SKILL.md#scope-one-subject) from Unity Effects. Hand particle birth, travel and contacts to [Unity VFX](../unity-vfx-skill/SKILL.md#choose-an-operation).

For linked work use the game's registered library interface to [check cases by visible mechanism](../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job). Adapt verified, compatible parts. With no usable case or in a standalone project, [build from the renderer](references/materials.md#build-from-the-renderer) using the game's own inputs. Run the [native draw checks](references/materials.md#verify-the-active-draw) for changes.

When a shared material changes, [check its consumers](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change) at the same camera and property values. Compare the affected draw with an unchanged renderer that shares the material. A graph preview cannot show an override applied at runtime.

## Choose an operation

| Intent | Procedure |
| --- | --- |
| Shade a flowing icon halo with orbiting notes or runes | [Bind the halo pass](../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon). Verify flow with the symbols stopped. |
| Ship a gameplay material with a WebGL fallback | [Plan both renderers](../unity-vfx-skill/SKILL.md#prepare-both-renderers). Pair the material and mask with a supported pass. Verify depth, clipping, alpha, keywords and shader stripping in the actual WebGL build. |
| Generate procedural artwork from a reference or verify a texture-free alternative | [Unity Procedural Art](../unity-procedural-art-skill/SKILL.md#choose-an-operation) for material presets and full motion comparison. |
| Compare shader quality, GPU cost, particle budgets or 30 simultaneous casts | [Run the standalone player comparison](../unity-effects-skill/references/spell-lab.md#compare-player-load-and-shader-alternatives). |
| Reproduce the same Shader Graph and VFX Graph brief or diagnose frame hitches | [Compare clocks, particles, pixels and measured frame times](../unity-effects-skill/references/spell-lab.md#verify-timing-and-repeatability). |
| Find a shader case or carry a fix forward | [Select a case](../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job) and [record a tested technique](../unity-effects-skill/references/effect-cases.md#extend-the-right-casebook). |
| Create a 2D game, add 2D lighting or change a world sprite or tile | [Install and bind the game’s Common Shader](references/common-shader-2d.md#set-up-a-2d-game). Start with Base Map only. For each of Normal, Mask and HDR, Off suppresses the effect. On uses a supplied texture or computes the missing input. [Generate editable maps and wire player controls](references/common-shader-2d.md#generate-and-replace-maps). For lighting, tune global light, local sources and Bloom and [verify the scene in Unity](references/common-shader-2d.md#add-2d-lighting). |
| Show the Common 2D Shader or demonstrate Normal, Mask and HDR | [Open the local 2D Lighting Lab](references/lighting-lab.md#2d-lighting-lab) from this installation. Follow [Skill usage](references/lighting-lab.md#use-the-skill-in-codex) for the offline launcher and game handoff. Use Material to compare Off, Auto and Map, All to tune lighting, and Full scene on the effect tabs for a matched comparison. Keep the page demo-only. Never publish or copy the preview into a game. |
| Author a custom Sprite Lit graph within the Common Shader contract | [Use the receiving Sprite Lit target](../unity-effects-skill/references/sprite-lit-graphs.md#start-with-the-renderer), [wire the editable tint](../unity-effects-skill/references/sprite-lit-graphs.md#wire-a-minimal-lit-tint) and [test Light 2D response](../unity-effects-skill/references/sprite-lit-graphs.md#verify-the-rendered-shader). |
| Separate sprite, mesh and UI coverage, including visibility behind a surface | [Choose the effect space](../unity-effects-skill/references/effect-space.md#choose-the-effect-space) and [verify the mesh pass](references/materials.md#author-a-3d-mesh-material). |
| Shade a fire, frost, lightning, gleam, countdown or warning frame | [Shade a UI frame](references/materials.md#shade-a-ui-frame) and [bind to the control](../unity-ui-skill/references/frame-effects.md#attach-a-frame-to-a-control). |
| Shade a mesh, particle output or fullscreen pass | [Select the executing pass](references/materials.md#build-from-the-renderer) and check the [VFX output binding](../unity-effects-skill/references/graph-and-shader.md#author-the-live-graphs) when applicable. |
| Reveal a ring, propagate a hit or dissolve a surface | [Drive coverage and transport separately](references/materials.md#reveal-a-surface-from-a-contact). |
| Keep an emissive outline on a fading body | [Separate line coverage from opacity](references/materials.md#fade-the-body-and-keep-the-line). |
| Share HLSL with Shader Graph or compare a migration | [Bind the same calculation to both callers](references/materials.md#share-a-calculation-across-passes). |
| Check a lit surface in an existing scene | [Follow the actual draw](../unity-effects-skill/references/lighting-acceptance.md#follow-the-draw-before-changing-it) and prove local response in the full Player. |
| Debug missing, pink or misplaced pixels, lighting or overdraw | [Verify the active draw](references/materials.md#verify-the-active-draw) and [trace unintended cuts](../unity-effects-skill/references/rendering-and-verification.md#trace-an-unexplained-straight-edge). |
| Recreate an editable graph from declared inputs | [Generate and compare Sprite Lit Tint three times](../unity-effects-skill/references/sprite-lit-graphs.md#generate-the-same-shader-three-times). |
