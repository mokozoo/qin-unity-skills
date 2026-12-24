---
name: unity-procedural-art-skill
description: Review all Unity artwork for 素材优化, 极限优化, 继续优化 or 再优化. Recheck changed images and importers. Create procedural art or compare shaders, VFX Graph and fewer Blender views with baked sprites, Spine attachments, backgrounds, flipbooks and effects without image paths.
---

# Unity Procedural Art

**Project rules come first.** Follow the game's current renderer and launch policy. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a grouped or native plugin install, first run `python3 -IB "../unity-code-skill/scripts/skill_pack_update.py" use` from this Skill folder unless offline, read-only or updates are disabled. On `updated`, reopen this file. Continue locally on failure. Set `QIN_SKILLS_OFFLINE=1` for local-only companion commands.

Before running tools, [check the runtime and dependencies](../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies). Use the newest compatible stable release for required installations and verify the operation after repair.

For a [replacement trial](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change), match camera, timing and scale across the original and candidate. Compare the full motion including loop seams, then measure cost on that workload. Keep the original when fidelity or savings remain unverified.

## Choose an operation

Default to full review for artwork optimization and follow-ups. Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" procedural-art "references/image-review.md#work-through-the-whole-game"`. Open all sheets before individual trials. On any image or importer addition or edit, automatically compare against the full library and recheck that asset and its consumers with `--asset` or `--changed`. Verify all eight methods and finish with `--check`. Respect explicit scope and preserve the code framework.

Trace all requested images and effects to their actual draws. For a whole game, review every numbered sheet, record a decision for each file and prepare each follow-up against the original with `--before`, then run `image_review.py --check` separately. Compare native motion and visuals before replacing a source.

Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" procedural-art` before selecting a procedure. Here `<pack>` is the directory containing this Skill folder. The [topic reader](../unity-code-skill/scripts/read_topic.py) and existing script names automatically clone [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) on first use and reuse its Git checkout at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/` on every platform. Use `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/unity-procedural-art-skill/` as `<skill>` for its live instructions, scripts, templates and evidence. Maintain the optimization there. Keep using installed Qin Unity for shared Unity guides and the receiving project’s workflow for builds and tests.

Read [the complete operation menu](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-procedural-art-skill/GUIDE.md#choose-an-operation) or pass its selected link as the next reader argument. Finish with the [runtime cost review](../unity-performance-skill/SKILL.md#review-every-unity-task).
