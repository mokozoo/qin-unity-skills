---
name: unity-game-assets-list-skill
description: Show a Unity project's asset library (素材资源库, 素材库, 查看项目素材, 素材审查) in its private WebGL viewer by default. Show a read-only optimization checklist, visual UI clusters (UI 集群, 共用边框), Shader and VFX options. Verify local and remote assets. Trace image use, duplicates and peak size for optimization or removal without a build. Inspect APK, AAB and IPA contents.
---

# Game Assets List

**Project rules come first.** Follow the game's registered build workflow. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a grouped or native plugin install, first run `python3 -IB "../unity-code-skill/scripts/skill_pack_update.py" use` from this Skill folder unless offline, read-only or updates are disabled. On `updated`, reopen this file. Continue locally on failure. Set `QIN_SKILLS_OFFLINE=1` for local-only companion commands.

For a [removal or size review](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change), identify the game, target and evidence source. Preserve candidates with unresolved dynamic loads. Separate source size and imported memory from packed bytes. Quantify delivery savings only from comparable builds or downloads.

## Choose an operation

Treat “show me this project's asset library” (素材资源库 or 素材库) as a platform inventory request. [Open asset review mode](#open-asset-review-mode) even when no website is named. Respect explicit platform, source-only or no-build requests. Otherwise run `review_project.py --project "<game>" --live` and wait for WebGL with `playerStatus` = `current`. If inputs change, recapture once they settle. Report any blocker without substituting a custom gallery. Open the returned URL in the built-in browser. After inventory, show the read-only optimization checklist first. Verify visual UI clusters at `#clusters` with the source images together. Specify the common layer, replaceable icon, fill and state, and when to preserve separate art. Compare consolidation, Shader and VFX alternatives with their costs. Keep existing bindings at `#ui` separate. Browsing grants no permission to edit assets. At `#library` verify both columns against the inventory, including one Resources asset and one remote Addressables asset when present. Return to the requested view.

Default to full review for artwork optimization and follow-ups. Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" procedural-art "references/image-review.md#work-through-the-whole-game"`. Open all sheets before individual trials. On any image or importer addition or edit, automatically compare against the full library and recheck that asset and its consumers with `--asset` or `--changed`. Verify all eight methods and finish with `--check`. Respect explicit scope and preserve the code framework.

Keep generated reviews in the game's ignored `Cache/temp-*/review/`. Reserve the [public comparison site](https://qinbatista.github.io/qin-optimization-skill/) for generic examples.

Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list` before selecting a procedure. Here `<pack>` is the directory containing this Skill folder. The [topic reader](../unity-code-skill/scripts/read_topic.py) and existing script names automatically clone [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) on first use and reuse its Git checkout at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/` on every platform. Use `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/unity-game-assets-list-skill/` as `<skill>` for its live instructions, scripts, templates and evidence. Maintain the optimization there. Keep using installed Qin Unity for shared Unity guides and the receiving project’s workflow for builds and tests.

Read [the complete operation menu](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/GUIDE.md#choose-an-operation) or pass its selected link as the next reader argument. Finish with the [runtime cost review](../unity-performance-skill/SKILL.md#review-every-unity-task).

[Open asset audit](references/asset-audit.md).

## Review and optimize textures

If this work adds or changes textures or importers, automatically [review the changed art](../unity-procedural-art-skill/SKILL.md#choose-an-operation) with `--asset` or `--changed` and verify the final consumers before handoff.

Start with a read-only trace of local and remote consumers, peak display size and alternatives before changing imports. Respect saved identifiers and test every affected state. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#review-and-optimize-textures"`.

## Open asset review mode

Default to the private page's optimization checklist. Use `#images` for all source images, `#clusters` for visual UI proposals, `#ui` for existing placements and `#library` for verified package assets. Review the original pixels, identify reusable and variable parts and state how to check each proposal. Never apply an optimization during browsing.

Follow the selected game's build workflow. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#open-asset-review-mode"`. For WebGL, check the target, core and delivery sizes and the matching `audit.json` and `assets.csv`. Report missing measurements. Leave game assets unchanged when browsing.

## Open the standalone asset website

Use the game-specific review procedure and its saved local page. Keep the selected game out of the public viewer. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#open-the-standalone-asset-website"`.
