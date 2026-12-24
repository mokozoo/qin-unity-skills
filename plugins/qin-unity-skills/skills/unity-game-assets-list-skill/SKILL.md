---
name: unity-game-assets-list-skill
description: Show a Unity project's asset library (素材资源库, 素材库, 查看项目素材, 素材审查) in its private WebGL viewer by default. Open Assets (素材预览) first. Switch to Suggestions (优化建议) for read-only visual UI clusters (UI 集群, 共用边框), size checks (尺寸优化), Shader and VFX options in the final package. Run a separate project audit for removal candidates (删除候选). Trace image use, duplicates and peak size for optimization or removal without a build. Inspect APK, AAB and IPA contents.
---

# Game Assets List

**Project rules come first.** Follow the game's registered build workflow. Use the [standalone CLI gate](../unity-code-skill/references/unity-cli.md#standalone-cli) when permitted and no project or registered shared owner governs Unity CLI.

For a grouped or native plugin install, first run `python3 -IB "../unity-code-skill/scripts/skill_pack_update.py" use` from this Skill folder unless offline, read-only or updates are disabled. On `updated`, reopen this file. Continue locally on failure. Set `QIN_SKILLS_OFFLINE=1` for local-only companion commands.

Before running tools, [check the runtime and dependencies](../unity-code-skill/references/unity-cli.md#check-tools-and-dependencies). Use the newest compatible stable release for required installations and verify the operation after repair.

For a [removal or size review](../unity-code-skill/references/global-skill-routing.md#scope-and-review-a-change), identify the game, target and evidence source. Preserve candidates with unresolved dynamic loads. Separate source size and imported memory from packed bytes. Quantify delivery savings only from comparable builds or downloads.

## Choose an operation

Treat “show me this project's asset library” (素材资源库 or 素材库) as a platform inventory request. [Open asset review mode](#open-asset-review-mode) even when no website is named. Respect explicit platform, source-only or no-build requests. Otherwise run `review_project.py --project "<game>" --live` and wait for WebGL with `playerStatus` = `current`. If inputs change, recapture once they settle. Report any blocker without substituting a custom gallery. Open the returned URL in the built-in browser. Use one page with two tabs. Default to Assets (素材预览) at `#library` with the local and remote delivery columns. Verify one Resources asset and one remote Addressables asset when present. Use only the final package in both tabs. Verify WebGL membership in the local or remote delivery records before grouping. Keep search and omit the scope selector. Read the sizes from the folder (source assets) through the right arrow to the package (platform files, local plus remote). For advice, open Suggestions (优化建议) at `#plan` or visual UI clusters at `#clusters`. Show images side by side. Open a group for shared and replaceable layers, consolidation, Shader or VFX costs and checks. Show project and packed bytes. Open Priority (优先建议) first. Keep small effects in Reference (仅参考). Check Resolution (尺寸优化) against in-game peak draws. Run Removal checks (删除候选) as a separate project audit with a complete reverse dependency scan. Keep long explanations in details. Browsing grants no permission to edit assets. Return to the requested tab.

Default to full review for artwork optimization and follow-ups. Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" procedural-art "references/image-review.md#work-through-the-whole-game"`. Open all sheets before individual trials. On any image or importer addition or edit, automatically compare against the full library and recheck that asset and its consumers with `--asset` or `--changed`. Verify all eight methods and finish with `--check`. Respect explicit scope and preserve the code framework.

Keep generated reviews in the game's ignored `Cache/temp-*/review/` folder. Use the [local case library](../unity-performance-skill/assets/CaseLibrary/index.html) for generic comparisons.

Run `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list` before selecting a procedure. Here `<pack>` is the directory containing this Skill folder. The [topic reader](../unity-code-skill/scripts/read_topic.py) and existing script names automatically clone [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) on first use and reuse its Git checkout at `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/` on every platform. Use `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/unity-game-assets-list-skill/` as `<skill>` for its live instructions, scripts, templates and evidence. Maintain the optimization there. Keep using installed Qin Unity for shared Unity guides and the receiving project’s workflow for builds and tests.

Read [the complete operation menu](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/GUIDE.md#choose-an-operation) or pass its selected link as the next reader argument. Finish with the [runtime cost review](../unity-performance-skill/SKILL.md#review-every-unity-task).

[Open asset audit](references/asset-audit.md).

## Review and optimize textures

If this work adds or changes textures or importers, automatically [review the changed art](../unity-procedural-art-skill/SKILL.md#choose-an-operation) with `--asset` or `--changed` and verify the final consumers before handoff.

Start with a read-only trace of local and remote consumers, peak display size and alternatives before changing imports. Respect saved identifiers and test every affected state. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#review-and-optimize-textures"`.

## Open asset review mode

Open one native review. Show the final package in Assets and Suggestions. Keep source-only files out of search, clusters and advice. Keep both totals visible on phones. Open them for exact bytes. Treat saved bindings as evidence in group details. Switch to Suggestions for visual comparisons. Keep the grid image-led and show the proposed common part, variations and verification in its group dialog. Never apply an optimization during browsing.

For a usefulness check, follow the [priority rules](https://github.com/qinbatista/qin-optimization-skill/blob/main/unity-game-assets-list-skill/references/visual-review.md#prioritize-the-review). Capture a current inventory per game. Inspect the actual pixels, the matching area and the cost of any extra shader, effect or layer. Preserve language keys, incompatible imports and separate delivery needs. Treat source bytes, packed records and download savings separately.

Locate the sprite in the game. Compare source, import and preview with Play Mode samples from an approved offline entry. Verify zoom, variants and both orientations before recommending dimensions. A prefab preview can only flag a size to check. Check loose files outside the website only when a project audit is requested. Missing observations never justify deletion. Require evidence across dynamic keys, other releases and fallback paths before endorsing removal. Show unresolved cases as checks only.

Follow the selected game's build workflow. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#open-asset-review-mode"`. For WebGL, check the target, core and delivery sizes and the matching `audit.json` and `assets.csv`. Report missing measurements. Leave game assets unchanged when browsing.

## Open the standalone asset website

Use the game-specific review procedure and its saved local page. Keep the selected game out of the bundled examples. Read the current procedure with `python -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#open-the-standalone-asset-website"`.
