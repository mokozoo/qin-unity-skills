---
name: unity-animation-skill
description: Author or fix Unity character motion, Animator clips, Blend Trees, 2D rigs and Spine playback. Diagnose gait and contact timing or verify flipbook playback during optimization.
---

# Unity Animation

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a grouped or native plugin install, first run `python3 -IB "../unity-code-skill/scripts/skill_pack_update.py" use` from this Skill folder unless offline, read-only or updates are disabled. On `updated`, reopen this file. Continue locally on failure. Set `QIN_SKILLS_OFFLINE=1` for local-only companion commands.

Before running tools, [check the runtime and dependencies](../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies). Use the newest compatible stable release for required installations and verify the operation after repair.

Use [Unity Tech Explain](../unity-tech-explain-skill/SKILL.md) for explanations. Adapt the method to the project and [share reusable improvements](../unity-code-skill/references/contributing.md#submit-a-skill-change). [Review runtime costs](../unity-performance-skill/SKILL.md#review-every-unity-task) before delivery.

Read the selected headings by link or [section reader](../unity-code-skill/scripts/read_topic.py). Audit any Unity image touched via [Assets](../unity-assets-skill/SKILL.md#admit-artwork-and-textures).

For linked work select `explain unity-animation` for native authoring or `explain skeletal-animation` for rigs and Spine. Bind the actual Prefab or variant, Animator root and playback contract.

When feet slide, compare the planted foot in clip and world space on the same frames. Use stance drift and distance per stride to isolate clip contact errors from travel speed mismatches. [Verify the fix](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change) at the failing and original speeds.

## Choose an operation

| Operation | Read for this task |
| --- | --- |
| Author or fix a walk or run, sliding feet, jitter or a speed change | [Ground travel and step cadence](references/reference-motion-review.md#ground-travel-and-step-cadence). At half the actual ground speed, play the same gait at half rate. Verify step count and planted feet on the rendered character. |
| Author or repair a Clip, loop or one-shot | [Playback contract](references/playback-and-animator.md#playback-contract). Set the clock, sole property writers, handoff, interruption and reset. Block key poses and contacts first. |
| Repair a transition, Blend Tree or event | [States and transitions](references/playback-and-animator.md#states-transitions-and-multiple-parts) for weights or transitions, [contacts and cancellation](references/playback-and-animator.md#contacts-side-effects-and-cancellation) for side effects. |
| Tune easing, tangents or synchronized VFX values | [Design each channel](references/motion-curves.md#design-and-inspect-each-channel) and [verify interior motion and seams](references/motion-curves.md#verify-the-resulting-motion). |
| Articulate parts of a gameplay effect | Use the [section reader](../unity-code-skill/scripts/read_topic.py) with `effects references/staged-effects.md#decompose-every-visible-object` to bind each pivot, driver and phase before fitting its curve. |
| Match reference footage or diagnose a foot roll, knee pop or turn | [Timed key poses](references/reference-motion-review.md#timed-key-poses-and-loop-closure) for the source, [foot contacts and turns](references/reference-motion-review.md#foot-contact-and-stride-alignment) for the affected leg, then [matched playback](references/reference-motion-review.md#matched-native-playback). |
| Reduce frames in a Sprite sequence, Spine attachment track or flipbook | Keep the [playback contract](references/playback-and-animator.md#playback-contract). Use [Unity Procedural Art](../unity-procedural-art-skill/SKILL.md#choose-an-operation) to compare VFX Graph, shader math or fewer Blender views without losing events, holds or timing. |
| Reuse a 2D rig or migrate Spine | [Select the transfer mode](references/rig-transfer.md#establish-the-mode). For inventory use the [source schema](references/spine-to-unity-contract.md#source-inventory-schema). For migration also [map the source](references/spine-to-unity-contract.md#mapping-table), verify the [rig signature](references/spine-to-unity-contract.md#conversion-and-rig-signature) and [prove parity](references/spine-to-unity-contract.md#parity-and-reuse). |

For every changed motion, reopen the saved bindings and watch the final rendered pose at normal speed through the affected entry, blend, loop seam, interruption or reuse. Inspect adjacent frames at any discontinuity. Reject unintended jitter or a one-frame snap in a continuous channel. Rig changes also require [saved rig acceptance](references/rig-transfer.md#accept-the-saved-rig). Identify delivered assets and editable values. Follow [Unity CLI and recording output locations](../unity-code-skill/references/unity-cli.md#unity-cli-and-recording-output-locations): keep all capture frames, comparison GIFs, and review `.mp4` videos inside `<project>/Cache/temp-<task>/` (unless another destination is explicitly declared), never create or commit `Delivery/`, `Deliver/`, or `Documentation/GameplayReview/` folders, and clean up disposable media immediately after delivery.
