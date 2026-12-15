---
name: unity-vfx-skill
description: Create and verify Unity VFX Graph particles, trails, GPU events, impacts and looping emitters. Convert editable Particle System donors, tune simulation space, and fix stop or reuse behavior.
---

# Unity VFX

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) for explanations. Before delivery [review the affected runtime costs](../unity-performance-skill/SKILL.md#review-every-unity-task) and [share reusable improvements](../unity-code-skill/references/contributing.md#submit-a-skill-change).

Start with the [subject](../unity-effects-skill/SKILL.md#scope-one-subject), real event, anchor, camera and last visible response. Use [Unity Effects](../unity-effects-skill/SKILL.md#create-or-revise-an-effect) for the full gesture, study and shared lifecycle. Use [Unity Shader](../unity-shader-skill/SKILL.md#choose-an-operation) for the surface sampled at Output.

For linked work use the game's registered library interface to [check cases by visible mechanism](../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job). Reuse verified parts that fit. With no usable case or in a standalone project, [build the simulation from the event](references/particles.md#build-from-a-gameplay-event). For changes [exercise stop, cancellation and reuse](references/particles.md#verify-stop-and-reuse).

## Choose an operation

| Intent | Procedure |
| --- | --- |
| Find a VFX case or carry a fix forward | [Select a case](../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job) and [record a tested technique](../unity-effects-skill/references/effect-cases.md#extend-the-right-casebook). |
| Author a burst, continuous emitter or moving trail | [Build from a gameplay event](references/particles.md#build-from-a-gameplay-event) and [size the systems](references/particles.md#design-one-vfx-graph). |
| Convert an editable Particle System | [Trace the source modules](references/particles.md#port-an-editable-particle-system) and [map each one to live graph inputs](references/particles.md#translate-the-executing-source). |
| Spray or scatter once per contact | [Connect and disprove a contact event](references/particles.md#emit-once-at-contact). For a reactive body [select a fluid solver](../unity-effects-skill/references/fluid-mixer.md#choose-the-water-simulation). |
| Build layered side-view rain from one graph | [Derive depth bands](references/particles.md#derive-depth-bands-for-rain). |
| Fix repeated seeds, clipped tails, stray particles or first-use gaps | [Test the same leased instance](references/particles.md#verify-stop-and-reuse) and [compare seed variation](../unity-effects-skill/references/rendering-and-verification.md#verify-internal-motion-and-seed-variation). |
| Create editable rain, embers, fountain, leaves or motes without a donor | [Create one graph](../unity-effects-skill/references/particle-graph-replay.md#create-one-particle-graph) or [compare three creations](../unity-effects-skill/references/particle-graph-replay.md#create-and-compare-the-five-effects). |
