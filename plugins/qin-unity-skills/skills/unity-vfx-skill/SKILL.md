---
name: unity-vfx-skill
description: Pair WebGL and non-WebGL effects with local Addressables. Build and verify Unity VFX Graph particle motion, trails, GPU events and impacts. Route icon halos with orbiting glyphs and flowing light to their UI host. Grow and shed tree clusters, layer rooted grass and flowers, reconstruct motion from video, choose physical drivers and convert editable Particle Systems. Use Shader for output shading.
---

# Unity VFX

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a grouped or native plugin install, first run `python3 -IB "../unity-code-skill/scripts/skill_pack_update.py" use` from this Skill folder unless offline, read-only or updates are disabled. On `updated`, reopen this file. Continue locally on failure. Set `QIN_SKILLS_OFFLINE=1` for local-only companion commands.

Before running tools, [check the runtime and dependencies](../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies). Use the newest compatible stable release for required installations and verify the operation after repair.

Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) for explanations. Before delivery [review the affected runtime costs](../unity-performance-skill/SKILL.md#review-every-unity-task) and [share reusable improvements](../unity-code-skill/references/contributing.md#submit-a-skill-change).

Start with the [subject](../unity-effects-skill/SKILL.md#scope-one-subject), real event, anchor, camera and last visible response. [Classify the motion](../unity-effects-skill/references/effect-space.md#classify-an-effect-by-motion) before choosing particles. Use [Unity Effects](../unity-effects-skill/SKILL.md#create-or-revise-an-effect) for the full gesture, study and shared lifecycle. Use [Unity Shader](../unity-shader-skill/SKILL.md#choose-an-operation) for the surface sampled at Output.

For linked work use the game's registered library interface to [check cases by visible mechanism](../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job). Reuse verified parts that fit. With no usable case or in a standalone project, [build the simulation from the event](references/particles.md#build-from-a-gameplay-event). For changes [exercise stop, cancellation and reuse](references/particles.md#verify-stop-and-reuse).

For every moving effect, [resolve the receiving space](references/particles.md#choose-simulation-space), [choose the physical driver for each part](references/natural-motion.md#choose-the-driver-before-building) and [plan separate jobs](references/natural-motion.md#build-and-merge-in-stages) before authoring. Give every moving channel [nonlinear motion](references/natural-motion.md#enforce-nonlinear-motion-throughout), including expansion and contraction. Test each job alone, remove it from the composite and verify the full motion in native replay.

For a [pooled emitter review](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change), trigger, cancel and respawn at a new anchor. Check for particles or trails left at the old anchor and duplicate events on the next trigger. Follow the event count before changing output shading.

## Prepare both renderers

Read the [paired VFX guide](https://github.com/qinbatista/qin-game-enhancement-skill/blob/main/references/portable-vfx.md) through [the Unity Effects launcher](../unity-effects-skill/SKILL.md#enhance-gameplay-feedback) with the `vfx` action. Plan a supported renderer and an immediate portable response for every new or revised cue, including an effect that starts on desktop. One event owns the anchor, seed, phase, impact time, cancellation and teardown. Confirm the receiver's pipelines and target support before graph work. Preserve a graph when supported. On WebGL 2 choose a tested shader with a bounded CPU Particle System, mesh or sprite implementation. Use the portable branch on unsupported devices too.

Use local Addressables for deferred assets. Keep unsupported dependencies in inactive groups and out of WebGL scenes, assemblies and Resources. Test first use and late, missing or failed loads without losing the impact or duplicating the game event. Check matching event traces and visible output. Use [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/web-player.md#local-addressables) for archive, initial and first-use bytes.

## Choose an operation

| Intent | Procedure |
| --- | --- |
| Orbiting musical notes, runes or flowing light around an icon | [Use the icon halo](../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon). Keep persistent glyphs on the path. Simulate detached particles only when requested. |
| Fire confetti from both sides or make banknotes flutter and fall across a reward panel | [Set the launch spread](../unity-effects-skill/references/reward-celebrations.md#launch-confetti-from-both-sides) and [separate the paper turn from its flight](../unity-effects-skill/references/reward-celebrations.md#turn-and-drop-banknotes). |
| Prepare WebGL and non-WebGL VFX or defer assets with Addressables | [Prepare both renderers](#prepare-both-renderers) and verify the first use, missing content and reset. |
| Assess VFX Graph for a baked frame sequence, procedural shading or preserved art | [Unity Procedural Art](../unity-procedural-art-skill/SKILL.md#choose-an-operation) for the layer decision and matched playback. Verify target support first. A Particle System replay cannot establish VFX Graph parity. |
| Dress a tree, grass bank or flowering path for a moving camera | [Living trees and grounded vegetation](references/natural-motion.md#living-trees-and-grounded-vegetation) covers reference selection, hinged groups, wind, occlusion and landing errors. |
| Grow a flowering tree or keep shed petals still while the camera moves | [Cherry tree with persistent petals](references/natural-motion.md#cherry-tree-with-persistent-petals) covers per-petal release, terrain contact and a fixed-view check. |
| Find a VFX case or carry a fix forward | [Select a case](../unity-effects-skill/references/effect-cases.md#select-a-case-for-each-job) and [record a tested technique](../unity-effects-skill/references/effect-cases.md#extend-the-right-casebook). |
| Compare shader quality, GPU cost, particle budgets or 30 simultaneous casts | [Run the standalone player comparison](../unity-effects-skill/references/spell-lab.md#compare-player-load-and-shader-alternatives). |
| Reproduce the same Shader Graph and VFX Graph brief or diagnose frame hitches | [Compare clocks, particles, pixels and measured frame times](../unity-effects-skill/references/spell-lab.md#verify-timing-and-repeatability). |
| Try editable healing, shield and portal casts and repeat their creation | [Generate the three URP casts](../unity-effects-skill/references/spell-lab.md#generate-three-playable-spells) and [compare their outputs](../unity-effects-skill/references/spell-lab.md#verify-independent-creation-and-recovery). |
| Compare planar and spatial particle motion or decide which cues are possible | [Choose the effect space](../unity-effects-skill/references/effect-space.md#choose-the-effect-space) and [choose simulation space](references/particles.md#choose-simulation-space). |
| Animate a UI border with fire, frost, lightning, gleam, cooldown or warning pulses | [Drive a UI border](references/natural-motion.md#drive-a-ui-border) and [test both UI hosts](../unity-ui-skill/references/frame-effects.md#replay-the-frame-gallery). |
| Choose fluid, gravity or gravity-free motion, natural feather drift, streamlines or lightning | [Choose the driver](references/natural-motion.md#choose-the-driver-before-building), [build and merge in stages](references/natural-motion.md#build-and-merge-in-stages) and [verify nonlinear motion](references/natural-motion.md#enforce-nonlinear-motion-throughout). |
| Rebuild a natural effect from footage and measure the difference | [Recover motion from video](references/natural-motion.md#recover-motion-from-video) and compare the isolated mechanism and composed result. |
| Watch or rebuild a water impact, feather, twisting flow, branched discharge or pulsed fountain | [Replay five motion examples](references/natural-motion.md#replay-five-motion-examples) with isolated layers and controls. |
| Author a burst, continuous emitter or moving trail | [Build from a gameplay event](references/particles.md#build-from-a-gameplay-event) and [size the systems](references/particles.md#design-one-vfx-graph). |
| Convert an editable Particle System | [Trace the source modules](references/particles.md#port-an-editable-particle-system) and [map each one to live graph inputs](references/particles.md#translate-the-executing-source). |
| Spray or scatter once per contact | [Connect and disprove a contact event](references/particles.md#emit-once-at-contact). For a reactive body [select a fluid solver](../unity-effects-skill/references/fluid-mixer.md#choose-the-water-simulation). |
| Build layered side-view rain from one graph | [Derive depth bands](references/particles.md#derive-depth-bands-for-rain). |
| Fix repeated seeds, clipped tails, stray particles or first-use gaps | [Test the same leased instance](references/particles.md#verify-stop-and-reuse) and [compare seed variation](../unity-effects-skill/references/rendering-and-verification.md#verify-internal-motion-and-seed-variation). |
| Create editable rain, embers, fountain, leaves or motes without a donor | [Create one graph](../unity-effects-skill/references/particle-graph-replay.md#create-one-particle-graph) or [compare three creations](../unity-effects-skill/references/particle-graph-replay.md#create-and-compare-the-five-effects). |
