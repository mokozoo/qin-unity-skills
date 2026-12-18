---
name: unity-procedural-art-skill
description: Optimize all game artwork for 素材优化, 极限优化 and 再优化. Inspect every image first and automatically recheck single image additions, replacements and imports. Create procedural Unity art, reconstruct moving light, auroras, glows and repeating surfaces without baked images, or assess whether a sprite, background or flipbook can use a shader, VFX Graph or fewer Blender views. Review Spine attachments, animated sprites and texture sheets. Trace existing effects with no image path. Compare native motion and appearance before replacement.
---

# Unity Procedural Art

**Project rules come first.** Follow the game's current renderer and launch policy. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

## Choose an operation

Default to full review for artwork optimization and follow-ups. Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" procedural-art "references/image-review.md#work-through-the-whole-game"`. Open all sheets before individual trials. On any image or importer addition or edit, automatically compare against the full library and recheck that asset and its consumers with `--asset` or `--changed`. Verify all eight methods and finish with `--check`. Respect explicit scope and preserve the code framework.

Trace all requested images and effects to their actual draws. For a whole game, review every numbered sheet, record a decision for each file and prepare each follow-up against the original with `--before`, then run `image_review.py --check` separately. Compare native motion and visuals before replacing a source.

Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" procedural-art` before selecting a procedure. Here `<pack>` is the directory containing this Skill folder. The [topic reader](../unity-code-skill/scripts/read_topic.py) and existing script names automatically clone [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) on first use and reuse its Git checkout at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/` on every platform. Use `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/unity-procedural-art-skill/` as `<skill>` for its live instructions, scripts, templates and evidence. Maintain the optimization there. Keep using installed Qin Unity for shared Unity guides and the receiving project’s workflow for builds and tests.

Read [the complete operation menu](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-procedural-art-skill/GUIDE.md#choose-an-operation) or pass its selected link as the next reader argument. Finish with the [runtime cost review](../unity-performance-skill/SKILL.md#review-every-unity-task).
