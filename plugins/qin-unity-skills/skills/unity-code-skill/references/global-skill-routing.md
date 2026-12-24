# Unity Skill routing

Apply project rules first. Route scene asset review and texture optimization straight to [Game Assets List](../../unity-game-assets-list-skill/SKILL.md). Route project folder decisions and requested checks to [Unity Assets](../../unity-assets-skill/SKILL.md). These operations run independently in the selected Unity project. For other linked workflows read the registered YoFaAssets task entry, matching workflow and mandatory sources.

A game with a downloaded asset collection may have only project and artwork Skills. Use this menu directly for Unity work. Follow an external topic only when the project registers that workflow. Use the project's asset connector for authorized originals and game-specific acceptance checks.

The Skill library offers adaptable defaults. Use the approach that best solves the task and verify it against the receiving project's requirements. When the shared guidance falls short, [improve it and submit the change](contributing.md#submit-a-skill-change).

The four optimization menus and their existing Python paths load [Qin Optimization](https://github.com/qinbatista/qin-optimization-skill) on demand under `~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/`. Run and edit the Git project there. The same location applies to every platform, plugin and grouped installation. Other game data stays with the receiving game.

## Choose by task

Automatically [check sprite atlases and draw calls](../../unity-assets-skill/references/texture-intake.md#pack-sprites-that-load-together) when adding, editing or packaging 2D or UI images. Inspect package inputs even for a plain build request. Skip code-only work.

Pick the result below, open its domain menu, then read the linked headings for that operation. Direct Skill calls start at their domain menu. Open [Unity Tech Explain](../../unity-tech-explain-skill/SKILL.md) whenever the user asks for a Unity explanation, including when another domain supplies the technical answer. Before finishing a Unity task, [review the affected runtime costs](../../unity-performance-skill/SKILL.md#review-every-unity-task).

| Requested result | Start here |
| --- | --- |
| Add or replace icons, 给这个界面加几张图标, build a player or bundle, 打个 WebGL 包 | [Unity Assets](../../unity-assets-skill/SKILL.md#choose-an-operation) checks for packaged 2D/UI images and runs the [atlas step](../../unity-assets-skill/references/texture-intake.md#pack-sprites-that-load-together) before delivery. Continue with the owning UI or build workflow. |
| Choose or audit 3D lighting, baking, real-time GI, shadows, APV, reflection probes, SSR, Global Volume or Forward vs Deferred, record UnityCar or measure 3D lighting FPS (光照实测、一键录制) | [Unity 3D Lighting](../../unity-lighting-skill/SKILL.md) traces the active camera and separates diffuse bounce, specular reflections and camera overrides. Use its recording procedure to compare the current settings with candidates. |
| Check missing light, normal response or local coverage in an existing Player | [Unity Effects](../../unity-effects-skill/SKILL.md#choose-an-operation) selects the active draw and checks each receiver. |
| Open the local Common 2D Shader demo or explain point lights, masked lightning and HDR glow | [Unity Shader’s 2D Lighting Lab](../../unity-shader-skill/SKILL.md#choose-an-operation) ships with the Skill. Compare Off, Auto and Map offline. Route game installation, map generation and player controls to the same Skill. |
| Create a 2D Unity game, introduce world sprites or tiles, or add 2D lighting | [Unity Shader](../../unity-shader-skill/SKILL.md#choose-an-operation) installs the game-owned Common Shader. Start with Base Map only. Apply the same contract to custom world variants. For lighting, tune the global light, local sources and Bloom and show the final Unity view. |
| Configure a checkpoint on pause, focus, resume or quit | [Unity Code application events](so-data-controller.md#configure-application-events) for the existing SO binding. Check that a resumed save cannot refresh a replacement account. |
| Decide a daily grant, event, ad cadence, unlock, subscription benefit or reminder time | [Game publishing strategy](game-publishing-strategy.md#choose-the-owner). For example, route the decision to suppress an ad here and the actual purchase to the [service adapter](unity-service-integration.md#stable-boundary). |
| Prepare WebGL and non-WebGL VFX, recover unsupported effects or use local Addressables for deferred cues | [Unity VFX](../../unity-vfx-skill/SKILL.md#prepare-both-renderers) and [Qin Game Enhancement](../../unity-effects-skill/SKILL.md#enhance-gameplay-feedback) own cue parity. [Unity Performance](../../unity-performance-skill/SKILL.md) owns the archive, initial transfer and first-use cost. |
| Decide what should move in a single concept, screenshot or reskin (“一张图”, “万物动起来”) | [Qin Game Enhancement](../../unity-effects-skill/SKILL.md#enhance-gameplay-feedback) maps landmarks to animation, shaders, VFX, lighting and stable controls before the art split. For a smaller player, use [Unity Performance](../../unity-performance-skill/SKILL.md) and Qin Optimization. Keep the receiving game's event and settlement rules in its own workflow. |
| Improve game feel, playability or visual quality ("可玩性", "画质"), or make a gameplay action easier to read | [Qin Game Enhancement](../../unity-effects-skill/SKILL.md#enhance-gameplay-feedback) for one target frame and a lit or unlit implementation plan. Use the specific domain below for a known technical fix. |
| Unity optimization, 优化网站, 看优化案例 or 优化前后对比 | [Qin Optimization](../../unity-performance-skill/SKILL.md#choose-an-operation). For the [offline case library](../../unity-performance-skill/assets/CaseLibrary/index.html), run `python -B "<pack>/unity-code-skill/scripts/optimization_link.py" site`. For a game’s own asset website use [local review](../../unity-game-assets-list-skill/SKILL.md#open-asset-review-mode). |
| Explain how a Unity Skill, concept, code path or Editor workflow works and how to use it | [Unity Tech Explain](../../unity-tech-explain-skill/SKILL.md#write-the-answer) |
| Implement, fix or review C#, gameplay ownership, Jobs, GC, SDKs or serialization | [Code](../SKILL.md) |
| Many objects, 3D physics, 2D physics, 大量物体, 3D物理, 2D物理, 石头弹开 or “a world full of rocks, I throw one in and the others are knocked away” | [Choose the object model](many-object-physics.md#choose-the-object-model) in Unity Code, then follow Unity Physics or PhysicsCore2D. |
| Spawn or move thousands of objects, 大量生成物体, 弹幕, 同屏数量, use ECS, DOTS or Entities, or decide on baking | [Choose how to create objects](entity-creation.md#choose-how-to-create-objects) covers GameObjects, code archetypes, baked prefabs and baked subscenes with measured costs. |
| Split UI artwork ("UI拆分", "拆图"), review an art style ("画风", "风格库"), Style ID or Panel ID | [Unity Assets](../../unity-assets-skill/SKILL.md#admit-artwork-and-textures) opens the matching Qin Artstation view from its own checkout. |
| Plan Unity project folders, name a new folder or review a layout on request | [Choose project folders](../../unity-assets-skill/references/project-folders.md#choose-project-folders) with Unity Assets. |
| How big is an empty Unity player, how much does a package add, 包体大小, 空包大小 or 加包增加多少 | [Look up a package size](package-size.md#look-up-a-package-size) for measured iOS, Android and WebGL sizes of 41 packages and features. |
| Select Python, recover a missing tool or resolve a package or native library mismatch | [Check tools and dependencies](unity-cli.md#check-tools-and-dependencies) |
| Install Unity or add Windows, Android, iOS or other Build Support | [Install only required Unity packages](unity-cli.md#install-only-required-unity-packages) |
| Set up or troubleshoot updates to the Qin Unity Skill pack | [Automatic updates in Codex](skill-pack-updates.md#automatic-updates-in-codex) |
| Connect a server, change a backend endpoint or apply server-sent gameplay values | [Choose the owner for server data](so-data-controller.md#choose-the-owner-for-server-data) |
| Design ScriptableObject data, share values across Controllers or evolve a save schema | [SO contracts and old-format replay](scriptableobject-data-contracts.md#design-and-review-a-data-owner) |
| Read or assign a property on an SO, enforce UI-direct SO interaction with local persistence and rollback, or review the Gold Panner case study | [UI-direct SO rules and rollback](so-data-controller.md#ui-direct-so-interaction-local-persistence-and-server-rollback) · [SODataController modes](so-data-controller.md#choose-one-mode-per-domain) · [Gold Panner case study](so-gold-panner-case.md) · [Run the pickup walkthrough](so-data-controller.md#run-the-pickup-walkthrough) |
| Repeated whole-file writes or uploads after small gameplay edits | [Dirty LocalFile checkpoints, backup notifications and measured I/O](so-data-controller.md#batch-whole-file-saves) |
| Back up an offline-first save to an optional cloud provider | [Choose the data owner](so-data-controller.md#choose-the-owner-for-server-data), then follow [local-first cloud saves](local-first-cloud-saves.md#implement-a-local-first-save) for that save's backup. |
| Add, replace, edit or reimport even one game texture or change its importer | [Automatically recheck changed art](../../unity-assets-skill/SKILL.md#choose-an-operation) against every sheet with `--asset` or `--changed`. Keep writes within scope. |
| Optimize game artwork, 素材优化, 极限优化, 继续优化, 再优化 or find and fix remaining images without a file list | [Inspect every image and follow through on trials](../../unity-procedural-art-skill/SKILL.md#choose-an-operation). Open all sheets first. Include local and remote content, UI, titles, frame players and emitters. Continue through all eight methods, measured changes and final rechecks without prompting. |
| Generate procedural art, replace a baked glow or aurora, optimize frame animations and flipbooks, or check fidelity without an image file | [Unity Procedural Art](../../unity-procedural-art-skill/SKILL.md) for frame players, VFX Graph, shader math, Blender key views and native comparison. |
| Can this image or the game's artwork be optimized, replaced, shared, split or retired? Does it need that format or size? | [Trace real image use](../../unity-game-assets-list-skill/SKILL.md#review-and-optimize-textures) before any compression or package work. Include [procedural alternatives](../../unity-procedural-art-skill/SKILL.md#choose-an-operation) for dynamic visuals. |
| Show or review this project's asset library, 素材资源库, 素材库, 查看项目素材, 素材审查, UI 集群 or 素材优化清单 | [Open asset review mode](../../unity-game-assets-list-skill/SKILL.md#open-asset-review-mode) by default. Start in Assets (素材预览) for the private WebGL package columns. Switch to Suggestions (优化建议) on the same page for visual UI clusters, Shader or VFX options. Leave game files unchanged. |
| Audit each asset's pixels or disk size, check in-game use, trace skill IDs, exclude test VFX or safely remove unused art | [Game Assets List audit](../../unity-game-assets-list-skill/SKILL.md#choose-an-operation) |
| Review a fresh APK, Android App Bundle or IPA, inspect an existing package, or list upcoming Player inputs and Addressables | [Game Assets List](../../unity-game-assets-list-skill/SKILL.md) |
| Place or move assets, or inspect, import or compress an image, including 2D Sprites, 3D textures and UI art | [Assets](../../unity-assets-skill/SKILL.md) |
| Edit or replace any Unity asset, including during AI updates or testing | [Replace an asset and delete the old version](../../unity-assets-skill/SKILL.md#replace-an-asset-and-delete-the-old-version) |
| Generate or crop art at the game's size, right-size a world Sprite at 1000 PPU, or resize repeatable art | [World sprites](../../unity-assets-skill/SKILL.md#choose-an-operation) · [UI artwork](../../unity-ui-skill/SKILL.md#choose-an-operation) · [Replay the image examples](../../unity-performance-skill/references/performance-cases.md#replay-the-image-optimization-examples) |
| Audit a whole game for similar buttons and size or color variants, reuse an icon frame, tile a background or swap a portrait | Run [Unity UI Art Optimization](../../unity-ui-art-optimization-skill/SKILL.md) with [Game Assets List](../../unity-game-assets-list-skill/SKILL.md#review-and-optimize-textures) for game audits. Start with consumer discovery. Compare 9-slice, Repeat and tint on the existing UI. |
| Generate artwork to match an existing Canvas layout | [Unity uGUI](../../unity-ugui-skill/SKILL.md#choose-an-operation) measures geometry. Use the game’s art brief and state definitions. |
| Test, fix or lightly optimize uGUI (UGUI), a Canvas Prefab or a RectTransform, including in a mixed scene | [Unity uGUI](../../unity-ugui-skill/SKILL.md) keeps the existing hierarchy and bindings. Do not convert to UI Toolkit. |
| Build or repair a UI Toolkit screen, use its screen record or reflow its layout | [Unity UI](../../unity-ui-skill/SKILL.md) for layout, artwork, localization and input. Resolve the receiving control first. |
| Adapt or test iPhone Duo outer and inner displays, cold launch, live folding or physical touch | [Unity iPhone Duo](../../unity-iphone-duo-skill/SKILL.md) |
| Author motion, fix a jittering gait or sliding foot, or change Animator, 2D rig, Spine or 3D clip playback | [Animation](../../unity-animation-skill/SKILL.md) |
| Repeat a Shader Graph and VFX Graph brief, compare shader alternatives or isolate playback stutter | [Unity Effects](../../unity-effects-skill/SKILL.md#choose-an-operation) for repeatability and frame timing |
| Generate playable spells, verify fresh creation or recover a known cast from video | [Unity Effects](../../unity-effects-skill/SKILL.md#choose-an-operation) |
| Compare 2D layer order, 3D depth and UI composition | [Unity Effects](../../unity-effects-skill/SKILL.md#choose-an-operation) |
| Animate a button, reward card, badge, health bar, mana orb or charge gauge | Follow the mounted control to [Unity uGUI](../../unity-ugui-skill/SKILL.md#choose-an-operation) for Canvas or [Unity UI](../../unity-ui-skill/SKILL.md#choose-an-operation) for Toolkit. |
| Choose a VFX method or separate multiple kinds of motion | [Classify by visible motion](../../unity-effects-skill/references/effect-space.md#classify-an-effect-by-motion). Separate surface, pose, perimeter, orbit, flow, particles, physical response and composition. |
| A glowing icon ring, orbiting musical notes or runes, or a flowing halo | [Orbit symbols around an icon](../../unity-ui-skill/references/frame-effects.md#orbit-symbols-around-an-icon) on the existing Canvas or Toolkit control. Check the fixed center, symbol orbit and internal flow separately. |
| Add fire, frost, lightning, glints, cooldown or warning borders to a UI control | Keep the control with [uGUI](../../unity-ugui-skill/SKILL.md#choose-an-operation) or [Toolkit](../../unity-ui-skill/SKILL.md#choose-an-operation). Use [Unity VFX](../../unity-vfx-skill/SKILL.md#choose-an-operation) for particles and [Unity Shader](../../unity-shader-skill/SKILL.md#choose-an-operation) for coverage. |
| Create or verify 2D water flow, a water spell, a waterfall or fluid collisions | [Effects operations for simulated water](../../unity-effects-skill/SKILL.md#choose-an-operation) |
| Preview a star field, aurora or explicitly requested animated material study | [Effects operations for material studies](../../unity-effects-skill/SKILL.md#choose-an-operation) |
| Author Shader Graph, HLSL, a Sprite Lit or mesh material, change material lighting response, masks or emission | [Unity Shader](../../unity-shader-skill/SKILL.md) |
| Layer grass and flowers over a walkable slope or attach leaf and blossom clusters to a tree | [Unity VFX](../../unity-vfx-skill/SKILL.md) · Living trees and grounded vegetation |
| Grow or shed tree foliage and keep fallen cherry blossoms on terrain | [Unity VFX](../../unity-vfx-skill/SKILL.md) · Cherry tree with persistent petals |
| Author VFX Graph particles, trails, contact events, nonlinear natural motion, feather drift, gravity-free streamlines or lightning, reproduce an effect from video, or convert a Particle System | [Unity VFX](../../unity-vfx-skill/SKILL.md) |
| Compose or revise a complete gameplay effect, coordinate multiple layers or compare motion | [Unity Effects](../../unity-effects-skill/SKILL.md) |
| Reproduce a fault, choose a runner, profile a frame or verify runtime behavior | [Testing](../../unity-testing-skill/SKILL.md) |
| Build or package a game for players | [Default to Data Saver](../../unity-performance-skill/SKILL.md#default-game-delivery). Tell the requester before building, include all artwork and verify the actual default download. |
| Platform build settings and tests, 包体, WebGL 弱网 or 强网, 弱CPU or 强CPU, cache and first-use traffic | [Unity Performance](../../unity-performance-skill/SKILL.md#choose-an-operation) selects the platform procedure. [Unity Testing](../../unity-testing-skill/SKILL.md#test-packaging) verifies the matching artifact. |
| Shrink WebGL without changing content, 极限压缩 or 无损瘦身 | [Compare player content and delivery](../../unity-performance-skill/SKILL.md#choose-an-operation) at fixed quality, then replay the same game paths. |
| Reduce WebGL build size, explain a larger first download or compare CI gzip bytes | [WebGL size](../../unity-performance-skill/SKILL.md#choose-an-operation). The game's optimization workflow takes precedence. |
| Create a mobile game with frame pacing by default, restore a mobile receiver, or choose FPS tiers from thermal, memory, power or frame timing | [Mobile frame pacing](../../unity-performance-skill/SKILL.md#integrate-mobile-frame-pacing) |
| Audit whole-frame draws for models, materials, textures, sprites, Canvas, UI Toolkit, fonts, particles, generated geometry and camera passes | [Unity Performance](../../unity-performance-skill/SKILL.md#compare-draw-calls) |
| Measure Draw Call, DrawCall or SetPass, check 合批, shadow passes and post-processing | [Unity Performance](../../unity-performance-skill/SKILL.md#compare-draw-calls) |
| Compare game builds or a gameplay API change under the same load | [Performance comparisons](../../unity-performance-skill/SKILL.md#choose-an-operation) |
| Profile a simulation, remove recurring work, reuse effects, or manage asset lifetimes | [Performance](../../unity-performance-skill/SKILL.md) |
| Diagnose CPU, GC, GPU time, texture size or an unexplained frame spike | [Optimization by cost](#optimize-by-cost) |
| Build a Player for testing, or verify a package already produced | [Build](../../unity-testing-skill/SKILL.md#test-packaging) or [inspect an existing package](../../unity-testing-skill/SKILL.md#existing-test-package) |
| Configure a 2D or 3D system, Player Settings or release distribution | [Project settings and release](#project-settings-and-release) |

A lookup ends at the rule. For mixed work, handoffs or disputed findings, [scope and review the change](#scope-and-review-a-change). Audit touched images through Assets and apply its replacement procedure when superseding a Unity asset. Launch CLI, tests and capture tools from a [tagged project Cache workspace](unity-cli.md#unity-cli-and-recording-output-locations). [Remove task-owned files and review earlier runs](unity-cli.md#close-a-unity-task-and-recover-interrupted-runs) when finishing or recovering work. Use the [section reader](#read-one-section) for a focused lookup.

## Scope and review a change

Start with the user's action and the result they can observe. Resolve the project, target and production entry point. Keep explanations, feasibility checks and reviews read-only unless a change is requested. For a local fix, reproduce the symptom, change its owner and replay the same case. Add a regression case when the failure can recur.

For mixed work, resolve design choices from the request and project before splitting implementation. Keep one owner for the integrated result. If delegation is authorized and useful, split only independent work. Give each worker the exact project and paths, starting state, permitted edits, exclusions, test command or replay steps, expected result and stopping point. Ask for affected files, observations and gaps. Keep shared scenes, Prefabs and serialized bindings under one writer.

For example, if a generated border swallows taps, follow one tap to the mounted control first. The control owner checks picking and callbacks. The material owner can inspect coverage separately. Replay the combined change with the border visible, with the modal blocking input and after reopening. A screenshot alone cannot establish which control received the tap.

For an independent review, supply the request, target and constraints. Keep the review read-only and let the reviewer trace the failure. Verify findings against the actual caller before acting. Give the impact, location and reproducing evidence for each material issue. Prioritize plausible regressions and serious risks such as lost saves or duplicate grants. Recheck the affected path after a fix. Report what was exercised and what remains unverified.

If a check fails, keep its original threshold and inputs. Investigate and retry after a relevant correction. If still blocked, report the expected and observed results, the last verified step and the missing prerequisite. Continue independent work. A skipped check or incomplete review cannot establish a pass.

## Optimize by cost

During feature implementation and whole-game audits, follow the [mobile content review](../../unity-performance-skill/SKILL.md#review-every-unity-task) for projected resolution, scene residency, reuse, atlas batching and device measurements.

Use [Unity Performance](../../unity-performance-skill/SKILL.md#choose-an-operation) for runtime code and architecture decisions. Pick the measured symptom. For a change bind the workload, target and acceptance metric, then replay under the same conditions.

| Evidence or question | Next operation |
| --- | --- |
| WebGL download grew, or content moved to first use | [Compare final artifacts](../../unity-performance-skill/SKILL.md#choose-an-operation) and measure the same path through deferred content. |
| Baked icon variants and oversized UI backings | [Unity UI Art Optimization](../../unity-ui-art-optimization-skill/SKILL.md#choose-an-operation) to compare use, appearance, sharing and geometry. |
| Repeated uGUI writes or redundant Canvas raycast hits | [Unity uGUI](../../unity-ugui-skill/SKILL.md#choose-an-operation) for a local change and input replay. |
| Slow frame with unknown cause, cold start or growth on scene reentry | Use [Testing](../../unity-testing-skill/SKILL.md#choose-an-operation) for frame pacing and memory first. Use the observed CPU, GPU, loading or residency evidence to select one owner. |
| Managed allocations, Job scheduling, recurring CPU work or unreleased leases | Use [Code](../SKILL.md#choose-an-operation) for the allocating operation, Job boundary or resource lifetime. Calibrate an allocation claim. |
| Repeated SO instances, whole-file saves, queued cloud writes or match updates | [Audit storage cost by mode](so-data-controller.md#audit-storage-cost-by-mode). Count changed and unchanged assignments separately at the file, provider or remote consumer. |
| Texture download size, GPU format, atlas residency or Crunch | Use [Assets](../../unity-assets-skill/SKILL.md#choose-an-operation) for the target format and actual consumer. Measure delivery bytes and residency separately. |
| Many overlapping 3D lights, expensive shadows or reflection captures | [Unity 3D Lighting](../../unity-lighting-skill/SKILL.md#choose-an-operation) separates the lighting path, shadow atlases, capture cadence and camera overrides. |
| Shader cost, transparent overdraw, particles or concurrent effect load | Check the draw in [Shader](../../unity-shader-skill/SKILL.md#choose-an-operation), the population in [VFX](../../unity-vfx-skill/SKILL.md#choose-an-operation) and the composite in [Effects](../../unity-effects-skill/SKILL.md#choose-an-operation). |

## Project settings and release

Select the owner of the setting in the receiving project. For Light2D follow the game’s pipeline workflow and [Common Shader](../../unity-shader-skill/SKILL.md#choose-an-operation) for world materials and light response. For 3D light baking and scene lights follow the receiving project's workflow and [Unity 3D Lighting](../../unity-lighting-skill/SKILL.md#choose-an-operation). For model import, physics or 2D/3D system configuration, resolve the project's importer, system or settings owner. For Player Settings, signing, store submission and release distribution, use the declared configuration or publishing workflow. A test build has its own [packaging route](../../unity-testing-skill/SKILL.md#test-packaging).

Use the installed Unity or package version's official guidance for uncovered engine behavior. A material shading change, Sprite import or rig task can start at its existing Shader, Assets or Animation operation.

## Read one section

Use `read_topic.py --task "Add three icons to this screen"` to select the additional image step from a brief. This shortcut checks common wording. Actual art changes and player or bundle contents determine the required work even when the prompt omits them.

Run the [reader](../scripts/read_topic.py) without arguments for the task menu or pass a menu fragment such as `"#optimize-by-cost"`. For any Skill in the menu, pass its installed name or the part between `unity-` and `-skill`. For example, `iphone-duo`, `unity-iphone-duo-skill` and `qin-unity-skills:unity-iphone-duo-skill` open the same operations.

Add a quoted link from the Skill entry to read a section with its prerequisites. A bare Markdown reference lists headings. Open linked data, code or artwork directly when required. Resolve `<pack>` to the installed group or the plugin's `skills` directory.

```text
macOS/Linux: python3 -B "<pack>/unity-code-skill/scripts/read_topic.py" assets "references/texture-intake.md#size-new-world-art"
Windows PowerShell: py -3 -B "<pack>/unity-code-skill/scripts/read_topic.py" assets "references/texture-intake.md#size-new-world-art"
python3 -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "references/asset-audit.md#check-sizes-without-launching-unity"
Scene lookup: python3 -B "<pack>/unity-code-skill/scripts/read_topic.py" game-assets-list "#find-a-scene-and-its-assets-by-id"
```

## Require routing across projects

To check Unity leftovers whenever a new Codex task starts, include the following in the user's global `AGENTS.md`. It applies to tasks that use the grouped installation.

```text
At the start of every new local task, check for leftover Unity CLI and test runs before allocating scratch or applying general Cache cleanup. Check the current project and any exact project roots with outstanding Unity runs identified in recent task receipts, including when starting work in a different project. When the Qin Unity Skills are installed, run ~/.agents/skills/qin-unity-skills/unity-code-skill/scripts/unity_task_workspace.py with Python 3, -B and the arguments review --project "<absolute project root>" for each such root that has a Cache directory. For any tagged runs it finds, follow the installed unity-code-skill/references/unity-cli.md cleanup procedure. Close confirmed finished runs and verify their removal. Preserve active consumers, held inputs and authored assets.
```

For a standalone installation, append this paragraph to your Codex user `developer_instructions`.

```text
For Unity or C# work, follow the current project's startup and source-owner rules, then read ~/.agents/skills/qin-unity-skills/unity-code-skill/references/global-skill-routing.md and open the domain entry and sections for the task. Before completing any Unity task, follow the runtime cost review in unity-performance-skill. Use the specialist sections that fit the affected path. On every 2D/UI image addition, modification or package, run the atlas and draw call step in unity-assets-skill/references/texture-intake.md#pack-sprites-that-load-together automatically. Exclude pure code changes.

Whenever the user asks to explain a Unity Skill, concept, code, feature, or Editor workflow, read ~/.agents/skills/qin-unity-skills/unity-tech-explain-skill/SKILL.md and apply its three-section answer format. This applies even when the user does not name a Skill or the explanation is part of a larger request. Use an explicitly requested format when provided.
```

If the general Qin pack already routes Unity work here, append only the explanation paragraph. Verify it in a fresh Codex session with an ordinary Unity explanation request. Use the general pack's Code and Verify entries for shared writing and evidence standards.
