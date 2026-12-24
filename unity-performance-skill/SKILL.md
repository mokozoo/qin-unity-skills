---
name: unity-performance-skill
description: Measure and reduce Unity CPU, GC, memory, physics and rendering costs. Automatically optimize atlases for 2D/UI image edits and builds. Compare Draw Call, DrawCall, SetPass and 合批 with matched views. Tune mobile frame pacing and compare WebGL downloads or CI artifacts. Select platform packaging and tests for 包体, 弱网, 强网, 弱CPU and 强CPU. Use for WebGL 极限压缩 and 无损瘦身 with game content preserved. Package game artwork with Data Saver by default. Open the bundled offline case library and deployment lessons for 优化网站, 看优化案例 or 优化前后对比.
---

# Unity Performance

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a grouped or native plugin install, first run `python3 -IB "../unity-code-skill/scripts/skill_pack_update.py" use` from this Skill folder unless offline, read-only or updates are disabled. On `updated`, reopen this file. Continue locally on failure. Set `QIN_SKILLS_OFFLINE=1` for local-only companion commands.

Before running tools, [check the runtime and dependencies](../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies). Use the newest compatible stable release for required installations and verify the operation after repair.

For a [performance claim](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change), match the target, workload, warm-up and frame limits. Report both measurements and any missed budget. If asked only whether existing evidence supports a gain, identify any mismatch and stop at that assessment.

## Select a platform

Choose the [platform procedure](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/platform-delivery.md) before configuring a package. Follow the matching build and [Unity Testing](../unity-testing-skill/SKILL.md#test-packaging) path. Keep unrelated targets untouched.

For a quick size answer, or before adding a package, [look up the measured sizes](../unity-code-skill/references/package-size.md#look-up-a-package-size) of an empty player and of 41 packages on iOS, Android and WebGL.

For WebGL read [release and network checks](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/webgl-validation.md). Use one verified ZIP for strong and weak links crossed with host and throttled CPU. Record first visible draw, action, frame intervals, return visit, optional requests and fallback. Report separate totals for the archive, compressed runtime, initial page and first use. Keep simulated slowdown separate from physical hardware results.

~~~sh
python3 -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "references/platform-delivery.md#choose-the-platform-before-packaging"
python3 -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "references/webgl-validation.md#match-network-and-cpu-independently"
python3 -B "<pack>/unity-performance-skill/scripts/webgl_checks.py" --suite full
python3 -B "<pack>/unity-performance-skill/scripts/webgl_checks.py" "$ZIP" --sha256 "$EXPECTED" --suite full --stress "$EVIDENCE/stress"
~~~

The first launcher command lists the plan. Run the project's registered browser adapter before reconciling stress receipts with the last command. Verify each fault group and the actual game result separately. Keep shared profiles and probes in Qin Optimization. If the checkout predates these entries, update the clean companion through `optimization_link.py update`.

## WebGL release and verification

Use the [Qin Optimization player adapter](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/web-player.md) for build copies, compression, stripping, startup recovery, payload inspection and matched visual comparisons. Keep game events, labels and ledger assertions with the receiver.

For WebGL size work, follow [Preserve game content](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/webgl-size.md#preserve-game-content) before changing anything. Hold the same quality, art, animation, lighting, audio, languages and features. Trace actual use before trimming a shader or library. Compare lossless encodings per file on the target host.

~~~sh
python3 -B "<pack>/unity-performance-skill/scripts/web_content.py" "$candidate" --before "$current"
~~~

Use matching Unity 6 build directories or ZIPs. If an older companion lacks this entry, use `optimization_link.py update` on its clean main branch. Without a baseline, omit `--before` and report an inventory only. Investigate changed content and repeat matched visual, interaction, cold network and first-use checks including external assets before accepting savings.

For recorded 3D lighting, [select the controlled pairs](../unity-lighting-skill/references/recording.md#choose-controlled-pairs) and [check the live inputs](../unity-lighting-skill/references/recording.md#check-the-current-inputs). The [lighting results launcher](scripts/lighting_results.py) dispatches to the Qin Optimization verifier.

## Compare draw calls

Audit the whole frame for every request. Trace models, materials, textures, sprites, uGUI, UI Toolkit, fonts, VFX, cameras, lights, features and generated draws. Separate file references, active objects, submitted passes and reversible trials. Compare both UI orientations and preserve interactions. Keep isolated prefabs separate from game totals.

For 2D/UI image changes or packages, use [the automatic atlas procedure](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/draw-calls.md#optimize-sprite-atlases) and its WebGL replay. Run [the comparison checker](scripts/atlas_check.py) on the matching sample folders.

Read the [Draw Call procedure](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/draw-calls.md#compare-draw-calls). Follow the [native URP example](https://github.com/qinbatista/qin-optimization-skill/tree/main/examples/draw-calls) for a controlled comparison in a disposable tagged receiver. Use the same original and turned views. Report any missing baseline, changed pixels, additional mesh memory and remaining device checks.

~~~sh
python3 -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "references/draw-calls.md#compare-draw-calls"
python3 -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "references/draw-calls.md#audit-the-whole-frame"
python3 -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "references/draw-calls.md#compare-a-canvas"
python3 -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "references/draw-calls.md#run-the-urp-replay"
python3 -B "<pack>/unity-performance-skill/scripts/draw_calls.py" "<run>/review/<id>" --assets "Game=<project>/Assets"
~~~

## Choose an operation

Trace every draw request through [assets, meshes, UI, particles and passes](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/draw-calls.md#audit-the-whole-frame). [Compare a Canvas](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/draw-calls.md#compare-a-canvas) separately if it was absent from the captured view.

| Simulation | Start here |
| --- | --- |
| Many similar objects or 3D and 2D physics | [Choose the object model](../unity-code-skill/references/many-object-physics.md#choose-the-object-model) before comparing costs. Match the count, solver, drawing and target. |

For Draw Call, DrawCall, SetPass, static batching, 合批 and shadow costs, [compare draw calls](#compare-draw-calls).

For platform packaging, WebGL network or CPU classes, [select a platform](#select-a-platform) first.

Default to full review for artwork optimization and follow-ups. Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" procedural-art "references/image-review.md#work-through-the-whole-game"`. Open all sheets before individual trials. On any image or importer addition or edit, automatically compare against the full library and recheck that asset and its consumers with `--asset` or `--changed`. Verify all eight methods and finish with `--check`. Respect explicit scope and preserve the code framework.

For case browsing, open the [offline case library](assets/CaseLibrary/index.html). For the optimization site, 优化网站, 看优化案例 or 优化前后对比, use this entry even on a fresh installation. Use one cover per module. Show methods and controls inside the selected module. Open a requested case directly or continue with the next one. Keep private asset reviews separate.

Run `python -B "<pack>/unity-code-skill/scripts/optimization_link.py" site` to open the library. Add a number or ID, such as `site 12` or `site cache`. Use `site --list` to look up a case. The local site command needs no game, network, Git or companion checkout. Use the [local guide](references/local-cases.md) to inspect records or add a case.

Choose a comparable workload for CPU, GC, pooling, rendering, physics, memory, mobile pacing, Data Saver or WebGL delivery.

Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" performance` before selecting a procedure. Here `<pack>` is the directory containing this Skill folder. The [topic reader](../unity-code-skill/scripts/read_topic.py) and existing script names automatically clone [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) on first use and reuse its Git checkout at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/` on every platform. Use `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/unity-performance-skill/` as `<skill>` for its live instructions, scripts, templates and evidence. Maintain the optimization there. Keep using installed Qin Unity for shared Unity guides and the receiving project’s workflow for builds and tests.

Read [the complete operation menu](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/GUIDE.md#choose-an-operation) or pass its selected link as the next reader argument. Finish with the [runtime cost review](#review-every-unity-task).

[Open performance cases](references/performance-cases.md).

[Open mobile content review](references/mobile-content-review.md).

## Integrate mobile frame pacing

Check the project for an existing frame policy before installing or tuning one. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "#integrate-mobile-frame-pacing"`.

## Default game delivery

Explain the default Data Saver policy and expected detail tradeoff before building. Honor the requested quality. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "#default-game-delivery"`.

## Review every Unity task

Automatically [check sprite atlases and draw calls](../unity-assets-skill/references/texture-intake.md#pack-sprites-that-load-together) when adding, editing or packaging 2D or UI images. Inspect package inputs even for a plain build request. Skip code-only work.

If this work adds or changes textures or importers, automatically [review the changed art](../unity-procedural-art-skill/SKILL.md#choose-an-operation) with `--asset` or `--changed` and verify the final consumers before handoff.

Trace the changed path through its callers, resource lifetime and teardown. Review applicable frame work, allocations, rendering, physics, peak memory and delivery. Give each relevant cost a reproducible workload, baseline, alternative and failure case. Fix evidenced waste while preserving behavior. Verify with matched inputs and report what was measured. For an optimization, use the full domain review and publish reproducible evidence. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "#review-every-unity-task"`.
