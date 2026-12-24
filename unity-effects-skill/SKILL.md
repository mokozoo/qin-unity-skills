---
name: unity-effects-skill
description: Decide what to animate, light, shade or hold still in one image before a Unity art split. Improve Unity game feel, visual quality and action readability through Qin Game Enhancement for lit and unlit scenes. Compose materials, particles and gameplay events in 2D, 3D or UI, verify native motion, generate playable spells and simulate water.
---

# Unity Effects

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a grouped or native plugin install, first run `python3 -IB "../unity-code-skill/scripts/skill_pack_update.py" use` from this Skill folder unless offline, read-only or updates are disabled. On `updated`, reopen this file. Continue locally on failure. Set `QIN_SKILLS_OFFLINE=1` for local-only companion commands.

Before running tools, [check the runtime and dependencies](../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies). Use the newest compatible stable release for required installations and verify the operation after repair.

Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) for explanations. Adapt the method to the project and [share reusable improvements](../unity-code-skill/references/contributing.md#submit-a-skill-change). [Review runtime costs](../unity-performance-skill/SKILL.md#review-every-unity-task) before delivery.

Read the selected headings by link or [section reader](../unity-code-skill/scripts/read_topic.py). Audit any Unity image touched via [Assets](../unity-assets-skill/SKILL.md#admit-artwork-and-textures).

Use [Unity Shader](../unity-shader-skill/SKILL.md#choose-an-operation) for materials and [Unity VFX](../unity-vfx-skill/SKILL.md#choose-an-operation) for particle simulation. This entry owns their composition. For linked work [check cases through the registered interface](references/effect-cases.md#select-a-case-for-each-job). Bind the effect or material, trigger, camera, scale, renderer and target. For a change [verify the native result](#verify-the-native-result).

When preview and gameplay differ, [review the layers together](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change) on the same instance, camera and elapsed time. Isolate the emitter, material overrides and render layer, then restore the composite and replay the original trigger through teardown.

## Scope one subject

**HARD REQUIREMENT.** Before making the motion study or searching for donors, name one subject for the current work unit. It can be a particular ability and form, one visual behavior inside an ability, or one character-bound or scene object. Record its trigger or physical driver, attachment, the cue to achieve and what will prove completion. A concept sheet supplies context for that subject. Its other characters, props, environment and effects retain their existing owners and presentation.

Decompose as finely as necessary within the selected subject. Each job must contribute to its appearance or motion. A shader revision may affect one surface in a larger cast. Keep surrounding assets and gameplay stable, and compare any shared draw or binding at the same native tick. Use the complete cast only as far as needed to demonstrate how the selected subject reads in context.

Keep the full requested subject list and its order. The single-subject requirement limits active production. A batch delivers every requested subject. Finish the GIF, reference readback, native iteration and evidence for the current subject, then move to the next one. Close the batch only when each requested subject has a recorded result. If the user requires a visual decision between subjects, keep that subject open until they give it.

## Choose an operation

| Operation | Read for this task |
| --- | --- |
| Decide which kind of effect to build, including a mixed request | [Classify by visible motion](references/effect-space.md#classify-an-effect-by-motion) and name the stationary reference. |
| Animate a first-purchase result or reward banner with confetti and falling banknotes | [Compose a one-shot UI reward](references/reward-celebrations.md#compose-a-one-shot-ui-reward) and check that the amount stays readable. |
| A flowing icon halo with orbiting notes or runes | [Orbit symbols around an icon](../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon). Keep the icon and its input fixed. |
| Choose what moves across a complete illustration or game screen | [Enhance gameplay feedback](#enhance-gameplay-feedback) with the one-image route. |
| Improve an unclear gameplay moment or weak visual feedback across systems | [Enhance gameplay feedback](#enhance-gameplay-feedback) with Qin Game Enhancement. |
| Create a procedural replacement or audit an effect with no named texture | [Unity Procedural Art](../unity-procedural-art-skill/SKILL.md#choose-an-operation) for renderer tracing, generated presets and a matched visual comparison. |
| Compare shader quality, GPU cost, particle budgets or 30 simultaneous casts | [Run the standalone player comparison](references/spell-lab.md#compare-player-load-and-shader-alternatives). |
| Reproduce the same Shader Graph and VFX Graph brief or diagnose frame hitches | [Compare clocks, particles, pixels and measured frame times](references/spell-lab.md#verify-timing-and-repeatability). |
| Generate playable spells, test repeated creation or fit a known cast to video | [Build Tidal Bloom, Frost Ward and Storm Gate](references/spell-lab.md#generate-three-playable-spells) and [check independent projects and reference recovery](references/spell-lab.md#verify-independent-creation-and-recovery). |
| Rebuild motion from a video | [Measure the original and fit a driver](../unity-vfx-skill/references/natural-motion.md#recover-motion-from-video) and [compare against the clip](references/rendering-and-verification.md#compare-the-native-effect-with-the-original). |
| Decide how fluid, gravity, drift, streamlines or lightning should move | [Select each driver](../unity-vfx-skill/references/natural-motion.md#choose-the-driver-before-building), [test layers in stages](../unity-vfx-skill/references/natural-motion.md#build-and-merge-in-stages) and [replay five examples](../unity-vfx-skill/references/natural-motion.md#replay-five-motion-examples). |
| Decide what a 2D effect can reproduce, what needs 3D and what belongs on a UI control | [Choose the effect space](references/effect-space.md#choose-the-effect-space), [compare seven requests](references/effect-space.md#translate-the-same-request-across-spaces), [author in 2D](references/effect-space.md#author-2d-world-effects), [author in 3D](references/effect-space.md#author-3d-world-effects) or [compose in UI](references/effect-space.md#compose-ui-effects). |
| Check a moving strand in front of and behind an object | [Compare one orbit in both spaces](references/effect-space.md#compare-one-orbit-in-both-spaces). |
| Combine point-light relief, a masked storm and night glow | [Open the installed 2D Lighting Lab](../unity-shader-skill/references/lighting-lab.md#2d-lighting-lab) locally. Compare the three material inputs, two lights, a one-shot flash on upward edges of the fox and left lamp using only normal Y, and emission on the paving and tree house. Mix effects in All. Compare Full scene with one effect on black. |
| Light a 2D game or change a world sprite or tile | [Use the game’s Common Shader](../unity-shader-skill/references/common-shader-2d.md#set-up-a-2d-game) and verify optional maps and coverage. For lighting, [tune the lights and Bloom and show the Unity comparison](../unity-shader-skill/references/common-shader-2d.md#add-2d-lighting). |
| Author a custom 2D Sprite Lit graph | [Build a Sprite Lit HDR graph](references/sprite-lit-graphs.md#start-with-the-renderer), [organize its nodes and notes](references/sprite-lit-graphs.md#lay-out-the-editable-graph) and [test its lighting, HDR and coverage](references/sprite-lit-graphs.md#verify-the-rendered-shader). |
| Reproduce a 2D shader from its authoring inputs | [Generate the same shader three times](references/sprite-lit-graphs.md#generate-the-same-shader-three-times) and compare the editable graphs and native RGBA output. |
| Create or revise a 3D mesh shader | [Choose the pipeline material and verify its mesh passes](../unity-shader-skill/references/materials.md#author-a-3d-mesh-material). |
| Find or adapt a reference, work without a donor or add a case | [Select a case for each job](references/effect-cases.md#select-a-case-for-each-job), [compose the effect](#use-an-existing-effect-or-reference) and [extend the right casebook](references/effect-cases.md#extend-the-right-casebook). |
| Make or verify 2D water flow, a water spell or a fluid interaction | [Choose the water simulation](references/fluid-mixer.md#choose-the-water-simulation) by its source, boundary and response. Use this entry for general water requests. [Generate and replay the 37 water subjects](references/water-scenario-matrix.md), [build the original 16 recipes](references/water-recipes-2d.md#select-a-template-and-control), [bind a water spell or waterfall](references/water-recipes-2d.md#bind-a-water-spell-and-a-waterfall-to-a-game-camera), [drive a closed basin from a moving container](references/water-recipes-2d.md#bind-a-moving-container-to-a-closed-basin), or [fit its wet surface to an overhead bowl](references/bowl-projection.md). |
| Reuse a specific filmed water effect or reproduce the accepted gallery | [Select a named water template, inspect its camera and triggers, and author it under a game-owned name](references/water-template-library.md). [Check both receivers against the original films, controls and Chinese reel](references/water-scenario-matrix.md#check-the-original-recordings). |
| Create 2D rain hitting water, a ledge drip or a fountain from a brief | For the gallery's five-metre storm, [replay WideCloudburst in side elevation](references/wide-cloudburst.md). For other side views, [author a falling inlet](references/fluid-mixer.md#author-a-water-effect-from-parameters). For an overhead pond, [connect drops to the top-down surface](references/rain-on-water.md). |
| Create a custom 2D river, shore or sloshing basin | [Choose the boundary, author a named prefab and reproduce its motion](references/channel-water.md#author-another-water-body). |
| Adapt water to a side-scrolling 2D game | [Match the gameplay plane](references/fluid-mixer.md#side-view-contract), then [compose a hit-triggered curtain or continuous waterfall](references/fluid-mixer.md#2d-application-replays). |
| Preview a star field, aurora or explicitly requested animated material study | [24 material subjects, prefab and native replay](references/flow-sky-2d.md#pick-a-subject). |
| Create and compare rain, embers, a fountain, leaves or attracted motes in VFX Graph | [Five editable graphs and their three-creation replay](references/particle-graph-replay.md#create-and-compare-the-five-effects). |
| Reproduce a case or audit a set of examples | [Rebuild from declared inputs](references/graph-and-shader.md#rebuild-from-declared-inputs) and [compare independent native replays](references/graph-and-shader.md#compare-two-independent-replays). Give each example its own result. |
| A visible object, wing, leaf or light shaft appears frozen | [Plan each object's local motion](references/staged-effects.md#decompose-every-visible-object), [connect its graph nodes and shader](references/graph-and-shader.md#author-the-live-graphs) and [test the individual parts](references/rendering-and-verification.md#verify-local-motion-per-object). |
| Combine a living canopy, wind and fallen leaves on a scrolling path | [Cherry tree with persistent petals](../unity-vfx-skill/references/natural-motion.md#cherry-tree-with-persistent-petals) separates the crown and the receiving ground. |
| Create a particle effect, link a splash to an impact, or respond to a player or local force | [Design one VFX Graph](../unity-vfx-skill/references/particles.md#design-one-vfx-graph). Show its particle budget, its simulated motion and the combined result. |
| Translate an editable Particle System into VFX Graph | [Translate the executing source](../unity-vfx-skill/references/particles.md#port-an-editable-particle-system) and [compare native replays](references/graph-and-shader.md#compare-two-independent-replays). |
| Build emission, travel, formation or tails | [Create or revise an effect](#create-or-revise-an-effect). Use [lifecycle](references/staged-effects.md#native-lifecycle) for start/stop, [formation and layers](references/staged-effects.md#progressive-formation-and-layers) for changing shape, and [material motion](references/graph-and-shader.md#animate-fire-water-and-local-variation) for flow and particle variation. |
| An organic effect has a flat end, notch or visible image seam | [Trace the edge in the original and native frames](references/rendering-and-verification.md#trace-an-unexplained-straight-edge) and [rebuild the free surface](references/staged-effects.md#continue-a-free-surface-through-occlusion). |
| A light works in isolation but disappears in play, or one object stays dark | [Check each receiver in the Player](references/lighting-acceptance.md#check-each-receiver-in-the-player) with the active pass, flat normal, motion and restoration controls. |
| Fix material lighting, transparent emission, VFX binding or sorting | [Renderer and source](references/rendering-and-verification.md#bind-the-renderer-and-source). For common HLSL and Shader Graph math use [shared calculations](../unity-shader-skill/references/materials.md#share-a-calculation-across-passes). |
| Reduce overdraw or verify appearance, lifetime or GPU cost | [Actual render path and lifetime](references/rendering-and-verification.md#observe-the-actual-render-path-and-lifetime). Recheck at the same trigger, camera and simultaneous load. |

## Enhance gameplay feedback

For a visual or game feel pass, start with [Qin Game Enhancement](https://github.com/qinbatista/qin-game-enhancement-skill/blob/main/SKILL.md). Run the [launcher](scripts/enhancement_link.py) from this Skill with Python 3.11+ and Git.

~~~text
python3 -B scripts/enhancement_link.py read
~~~

From the first scene, run `python3 -B scripts/enhancement_link.py vfx` for [paired effects and local Addressables](https://github.com/qinbatista/qin-game-enhancement-skill/blob/main/references/portable-vfx.md). Keep one gameplay trigger and an immediately playable WebGL response. Use [Unity VFX](../unity-vfx-skill/SKILL.md#prepare-both-renderers) to select the actual simulation. On an older checkout, update a clean companion through its launcher before using this action.

For one original, run `python3 -B scripts/enhancement_link.py image` before the art handoff. [One-image direction](https://github.com/qinbatista/qin-game-enhancement-skill/blob/main/references/one-image.md) owns the landmark map, editable Canvas kit, material and VFX choices, and live, reduced and resumed checks. Keep a hanging lamp's pivot attached and the caption stationary. Use [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/web-player.md) for stripping, compression, cache, recovery and actual player bytes. The receiving project supplies its events, anchors, profile and tests.

Follow the returned Skill. Replace `read` with `lit` for a surface affected by lights or `unlit` for authored color without scene lights. For a lit actor and unlit HUD, use both guides with one target frame. Map the differences to real animation, shader, VFX and lighting owners. For example, a shield block should be distinguishable from a miss without hiding the next attack. Verify motion in the receiving game.

First use clones `main` into `~/.agents/skills/qin-unity-skills/Cache/remote-qin-game-enhancement-skill/`. The first read on each later day checks for a fast-forward and preserves local edits. Use `path` to check offline, `setup` to prepare the checkout or `update` for an explicit fast-forward on clean `main`. Keep gameplay captures with the game. For a specific known effect, use the corresponding operation directly.

## Use an existing effect or reference

When a design document or image supplies the brief, identify the exact ability and read that input before looking for effects. Use the receiving project's planning route for a registered document, or record the exact file or attachment provided with the request. Take the event and outcome from the game rules and describe the visible requirements from the design. When asked to pick an ability, choose one defined by that source.

For a static material use [Unity Shader](../unity-shader-skill/SKILL.md#choose-an-operation) directly. Before building or revising motion, make and inspect a [full motion study](references/staged-effects.md#review-the-full-motion-study) in a standalone GIF. For a design-led effect, review the study before searching the registered library for implementation techniques. For a conversion, first inspect the selected original’s editable simulation and recording. An existing study can serve when it passes the same review for the current brief. When a form or phase changes, revise its motion in the GIF and preserve the other documented mechanics. Adapt useful donor parts to the receiving artwork. Use [the case decision](references/effect-cases.md#select-a-case-for-each-job) for each job. Build uncovered parts from the study and game-owned inputs. Follow the [source and component procedure](references/staged-effects.md#use-an-existing-effect-or-reference).

## Create or revise an effect

[Classify the requested motion](references/effect-space.md#classify-an-effect-by-motion) first. Fixed UI decorations and guided paths can use the mounted UI renderer and a material. Use the particle steps below for independently born and retiring particles. Keep static anchors, intentional rests and the original input geometry intact.

Resolve [2D, 3D and UI requirements](references/effect-space.md#choose-the-effect-space) separately. Explain which cues require depth, how a fixed view can approximate them and which camera changes would expose the difference.

For motion, [choose the driver per job](../unity-vfx-skill/references/natural-motion.md#choose-the-driver-before-building) before implementation and [verify nonlinear movement, scale and shape](../unity-vfx-skill/references/natural-motion.md#enforce-nonlinear-motion-throughout) after composition.

1. [Decompose every visible object of the selected subject](references/staged-effects.md#decompose-every-visible-object) in the GIF, including parts inside one image. Record each job's reference principle and receiving-game adaptation. On a compatible graph target, author the enhanced branch with [VFX Graph and Shader Graph](references/graph-and-shader.md#author-the-live-graphs). Keep donor Particle Systems out of that graph branch. Author a [separate portable implementation](../unity-vfx-skill/SKILL.md#prepare-both-renderers) for WebGL and unsupported devices. A production CPU Particle System is valid there.
2. [Design the particle counts, forces and event links in one VFX Graph](../unity-vfx-skill/references/particles.md#design-one-vfx-graph). Isolate each visual job within that effect, then restore the complete composition. Check the axes, timing, camera and lifetime against the brief. Follow [progressive formation](references/staged-effects.md#progressive-formation-and-layers) and [bind the production renderer](references/rendering-and-verification.md#bind-the-renderer-and-source).
3. Compare the complete effect with the GIF at the same trigger, scale and playback speed. For a likeness request or source conversion, also [compare the native effect directly with the original](references/rendering-and-verification.md#compare-the-native-effect-with-the-original). Drive the documented gameplay action and observe its outcome and cue on the same instance. Repair a failing layer and replay. When the layers pass alone and the whole gesture still reads incorrectly, revisit their roles, overlap and order.

For water flow, [select the simulation](references/fluid-mixer.md#choose-the-water-simulation) and [verify the evolving body and its causal response](references/graph-and-shader.md#simulate-the-body-when-its-motion-depends-on-fluid-interaction). Apply the [water rendering requirements](references/graph-and-shader.md#build-water-as-moving-material) to the resulting body.

## Verify the native result

**HARD REQUIREMENT.** Each requested motion needs a visible cause and response throughout its specified interval, including any sustained flow. Declare stationary references and deliberate holds. [Verify each moving part](references/rendering-and-verification.md#verify-local-motion-per-object) relative to its anchor, then check that fixed parts stayed fixed.

**HARD REQUIREMENT.** Apply [continuous visible envelopes](references/staged-effects.md#continuous-visible-envelopes) to every visible contribution and confirm the [adjacent frames in both native replays](references/rendering-and-verification.md#verify-visible-envelopes).

**HARD REQUIREMENT.** Every persistent straight cut in a free material boundary must have a cause in the brief or the receiving scene. Trace suspect edges through the source, shader and composite, repair accidental clipping, and [show the registered region through motion in two native runs](references/rendering-and-verification.md#trace-an-unexplained-straight-edge).

Run the smallest native case on the intended render path. [Check rendered pixels, lifecycle and cleanup](references/rendering-and-verification.md#observe-the-actual-render-path-and-lifetime). For moving media or stochastic particles, [check internal motion and seed variation](references/rendering-and-verification.md#verify-internal-motion-and-seed-variation). Measure simultaneous load for performance claims. For a fidelity delivery, verify the receiving project's documented replay and comparison commands from fresh task output. Follow [Unity CLI and recording output locations](../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations): write all motion-study GIFs, replay frames, comparison `.mp4` videos, and isolated Unity replay folders inside `<project>/Cache/temp-<task>/` whenever no other destination is explicitly declared—never into `Delivery/`, `Deliver/`, `Outputs/`, or `Documentation/GameplayReview/`—and delete them immediately after delivery.
