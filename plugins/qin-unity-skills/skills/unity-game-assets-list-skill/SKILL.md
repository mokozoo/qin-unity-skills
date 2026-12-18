---
name: unity-game-assets-list-skill
description: Inspect and optimize every Unity image across local and remote content without a user-supplied list. Decide if Unity artwork can be optimized by tracing real game use, required format, peak size, replacement, sharing, splitting and safe removal. Review images, duplicates and flipbooks without a build. For an explicit asset website request, open the full WebGL review including Resources and Addressables. Inspect requested APK, AAB and IPA packages.
---

# Game Assets List

**Project rules come first.** Follow the game's registered build workflow. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

## Choose an operation

Default to full review for artwork optimization and follow-ups. Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" procedural-art "references/image-review.md#work-through-the-whole-game"`. Open all sheets before individual trials. On any image or importer addition or edit, automatically compare against the full library and recheck that asset and its consumers with `--asset` or `--changed`. Verify all eight methods and finish with `--check`. Respect explicit scope and preserve the code framework.

Use the current game for asset questions. Start with a read-only consumer trace. Keep generated reviews in its ignored `Cache/temp-*/review/`. Use the private review mode for a game website. Open the [public comparison site](https://qinbatista.github.io/qin-optimization-skill/) only for generic optimization examples.

Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list` before selecting a procedure. Here `<pack>` is the directory containing this Skill folder. The [topic reader](../unity-code-skill/scripts/read_topic.py) and existing script names automatically clone [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) on first use and reuse its Git checkout at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/` on every platform. Use `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/unity-game-assets-list-skill/` as `<skill>` for its live instructions, scripts, templates and evidence. Maintain the optimization there. Keep using installed Qin Unity for shared Unity guides and the receiving project’s workflow for builds and tests.

Read [the complete operation menu](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/GUIDE.md#choose-an-operation) or pass its selected link as the next reader argument. Finish with the [runtime cost review](../unity-performance-skill/SKILL.md#review-every-unity-task).

[Open asset audit](references/asset-audit.md).

## Review and optimize textures

If this work adds or changes textures or importers, automatically [review the changed art](../unity-procedural-art-skill/SKILL.md#choose-an-operation) with `--asset` or `--changed` and verify the final consumers before handoff.

Trace real consumers, peak display size and alternatives before changing imports. Respect saved identifiers and test every affected state. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#review-and-optimize-textures"`.

## Open asset review mode

Use `review_project.py --project "<game>" --live` for a private interactive review. Follow the selected game’s rules for any requested native probe or build. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#open-asset-review-mode"`.

## Open the standalone asset website

Use the game-specific review procedure and its saved local page. Keep the selected game out of the public viewer. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#open-the-standalone-asset-website"`.
