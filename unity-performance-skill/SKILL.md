---
name: unity-performance-skill
description: Measure and reduce Unity CPU, GC, memory, physics and rendering costs, tune mobile frame pacing and compare WebGL downloads or CI artifacts. Use for WebGL 极限压缩 and 无损瘦身 with game content preserved. Package game artwork with Data Saver by default. Open Qin Optimization comparisons for 优化网站, 看优化案例 or 优化前后对比.
---

# Unity Performance

**Project rules come first.** Follow the project's rules and registered workflows. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a [performance claim](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change), match the target, workload, warm-up and frame limits. Report both measurements and any missed budget. If asked only whether existing evidence supports a gain, identify any mismatch and stop at that assessment.

## WebGL release and verification

Use the [Qin Optimization player adapter](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/web-player.md) for build copies, compression, stripping, startup recovery, payload inspection and matched visual comparisons. Keep game events, labels and ledger assertions with the receiver.

For WebGL size work, follow [Preserve game content](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/references/webgl-size.md#preserve-game-content) before changing anything. Hold the same quality, art, animation, lighting, audio, languages and features. Trace actual use before trimming a shader or library. Compare lossless encodings per file on the target host.

~~~sh
python3 -B "<pack>/unity-performance-skill/scripts/web_content.py" "$candidate" --before "$current"
~~~

Use matching Unity 6 build directories or ZIPs. If an older companion lacks this entry, use `optimization_link.py update` on its clean main branch. Without a baseline, omit `--before` and report an inventory only. Investigate changed content and repeat matched visual, interaction, cold network and first-use checks including external assets before accepting savings.

## Choose an operation

Default to full review for artwork optimization and follow-ups. Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" procedural-art "references/image-review.md#work-through-the-whole-game"`. Open all sheets before individual trials. On any image or importer addition or edit, automatically compare against the full library and recheck that asset and its consumers with `--asset` or `--changed`. Verify all eight methods and finish with `--check`. Respect explicit scope and preserve the code framework.

Choose a comparable workload for CPU, GC, pooling, rendering, physics, memory, mobile pacing, Data Saver or WebGL delivery. For the optimization site, 优化网站, 看优化案例 or 优化前后对比, use `python -B "<pack>/unity-code-skill/scripts/optimization_link.py" site`. Open the local examples, or share [the public comparisons](https://qinbatista.github.io/qin-optimization-skill/). For the current game’s website use the asset review operation.

Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" performance` before selecting a procedure. Here `<pack>` is the directory containing this Skill folder. The [topic reader](../unity-code-skill/scripts/read_topic.py) and existing script names automatically clone [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) on first use and reuse its Git checkout at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/` on every platform. Use `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/unity-performance-skill/` as `<skill>` for its live instructions, scripts, templates and evidence. Maintain the optimization there. Keep using installed Qin Unity for shared Unity guides and the receiving project’s workflow for builds and tests.

Read [the complete operation menu](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-performance-skill/GUIDE.md#choose-an-operation) or pass its selected link as the next reader argument. Finish with the [runtime cost review](#review-every-unity-task).

[Open performance cases](references/performance-cases.md).

[Open mobile content review](references/mobile-content-review.md).

## Integrate mobile frame pacing

Check the project for an existing frame policy before installing or tuning one. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "#integrate-mobile-frame-pacing"`.

## Default game delivery

Explain the default Data Saver policy and expected detail tradeoff before building. Honor the requested quality. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "#default-game-delivery"`.

## Review every Unity task

If this work adds or changes textures or importers, automatically [review the changed art](../unity-procedural-art-skill/SKILL.md#choose-an-operation) with `--asset` or `--changed` and verify the final consumers before handoff.

Trace the changed path through its callers, resource lifetime and teardown. Review applicable frame work, allocations, rendering, physics, peak memory and delivery. Give each relevant cost a reproducible workload, baseline, alternative and failure case. Fix evidenced waste while preserving behavior. Verify with matched inputs and report what was measured. For an optimization, use the full domain review and publish reproducible evidence. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" performance "#review-every-unity-task"`.
