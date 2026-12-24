"""Exercise task routing through the same files a grouped installation receives."""

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from zipfile import ZipFile

PROJECT = Path(__file__).resolve().parents[4]
RELEASE = PROJECT / "plugins/qin-unity-skills"
PACK = RELEASE / "skills"
SCRIPTS = PACK / "unity-code-skill/scripts"
sys.path.insert(0, str(SCRIPTS))

from hidden_process import hidden_process_options
from read_topic import markdown_headings, read_topic
import optimization_link


def run_reader(*args):
    command = [sys.executable, "-B", str(SCRIPTS / "read_topic.py"), *args]
    return subprocess.run(command, cwd=PROJECT, capture_output=True, encoding="utf-8", timeout=15, **hidden_process_options())


class InstalledRoutingTests(unittest.TestCase):
    def test_icon_halo_downloads_match_the_packaged_preview_and_adapters(self):
        for archive, folders in (("ElementFrames.zip", ("ElementFrames", "WorldSpace")),
                                 ("CanvasAdapter.zip", ("CanvasFrames",))):
            expected = {}
            for folder in folders:
                owner = "unity-effects-skill" if folder == "WorldSpace" else "unity-ui-skill"
                source = PACK / owner / "assets" / folder
                for path in source.rglob("*"):
                    if path.is_file():
                        expected["Assets/" + path.relative_to(source.parent).as_posix()] = path.read_bytes()
            with ZipFile(PROJECT / "examples/element-frames" / archive) as bundle:
                self.assertCountEqual(bundle.namelist(), expected.keys())
                for path, content in expected.items():
                    self.assertEqual(bundle.read(path), content, path)

    def test_implicit_sprite_atlas_work(self):
        for brief in ("给这个界面加几张图标", "打个 WebGL 包", "替换按钮图", "Add two icons", "更新 HUD.png",
                      "Build the Addressables bundles", "不改图片，打包 WebGL"):
            with self.subTest(brief=brief):
                run = run_reader("--task", brief)
                self.assertEqual(run.returncode, 0, run.stderr)
                for cue in ("### Pack sprites that load together", "## Optimize sprite atlases",
                            "SpriteAtlasBatch.cs", "-atlasApply", "SRP Batcher", "80%", "不需要改"):
                    self.assertIn(cue, run.stdout)
        for brief in ("修改结算代码", "只改代码，调整图标的点击逻辑", "重构 WebGL 打包脚本",
                      "修改图标的点击逻辑", "修改打包脚本", "Update the sprite loader",
                      "Fix a null check in the player controller", "Code-only update to icons"):
            with self.subTest(brief=brief):
                run = run_reader("--task", brief)
                self.assertEqual((run.returncode, run.stdout), (0, ""), run.stderr)
        for domain in ("assets", "ui", "ugui", "code"):
            self.assertIn("texture-intake.md#pack-sprites-that-load-together",
                          read_topic(domain, "#choose-an-operation"))
        self.assertIn("optimize-sprite-atlases", read_topic("performance", "#choose-an-operation"))
        self.assertIn("pack-sprites-that-load-together", read_topic("testing", "#test-packaging"))
        self.assertIn("pack-sprites-that-load-together", run_reader().stdout)

    def test_draw_calls_reach_the_native_replay(self):
        self.assertIn("unity-performance-skill/SKILL.md#compare-draw-calls", run_reader().stdout)
        self.assertIn("Canvas, UI Toolkit, fonts, particles", run_reader().stdout)
        menu = read_topic("performance", "#choose-an-operation")
        for section, cues in (("compare-draw-calls", ("Frame Debugger", "Shadow Casters Count", "SetPass")),
                              ("audit-the-whole-frame", ("--assets", "FrameInventory", "isolate", "VFX Graph")),
                              ("compare-a-canvas", ("canvas.json", "CanvasReplay", "portrait", "raycast")),
                              ("run-the-urp-replay", ("DrawCallReplay.Measure", "draw_calls.py", "comparison.json"))):
            address = "references/draw-calls.md#" + section
            self.assertIn(address, menu)
            procedure = read_topic("performance", address)
            self.assertEqual(procedure, read_topic("qin-unity-skills:unity-performance-skill", address))
            for cue in cues:
                self.assertIn(cue, procedure)
        self.assertTrue((PACK / "unity-performance-skill/scripts/draw_calls.py").is_file())

    def test_3d_lighting_routes(self):
        task = run_reader().stdout
        lighting, = [row for row in task.splitlines() if "unity-lighting-skill/SKILL.md" in row]
        self.assertIn("3D lighting", lighting)
        self.assertIn("Global Volume", lighting)
        self.assertIn("UnityCar", lighting)
        self.assertIn("recording procedure", lighting)
        sprites, = [row for row in task.splitlines() if "Create a 2D Unity game" in row]
        self.assertIn("unity-shader-skill/", sprites)
        self.assertNotIn("unity-lighting-skill/", sprites)
        menu = read_topic("lighting", "#choose-an-operation")
        for address, controls in {
            "recording.md#record-a-lighting-comparison": ("Run Lighting.command", "FPS", "RSS", "FrameTiming"),
            "recording.md#choose-controlled-pairs": ("Distance Shadowmask", "Volume.UpdateColliders()", "Forward+"),
            "recording.md#check-the-current-inputs": ("lighting_results.py", "stale", "LightingBench/Results"),
            "rendering.md#choose-a-rendering-path": ("Forward+", "Deferred+", "MSAA"),
            "illumination.md#choose-light-modes": ("Baked Indirect", "Distance Shadowmask", "Subtractive"),
            "reflections.md#find-the-control": ("Box Size", "Blend Distance", "Max Ray Length", "Linear"),
            "reflections.md#configure-the-camera-volumes": ("Volume Mask", "Priority", "Weight", "GTAO", "Falloff Distance"),
            "reflections.md#set-up-urp-screen-space-reflections": ("orthographic", "After Opaque", "WebGL"),
        }.items():
            link = "references/" + address
            with self.subTest(link=link):
                self.assertIn(f"]({link})", menu)
                section = read_topic("lighting", link)
                self.assertEqual(section, read_topic("qin-unity-skills:unity-lighting-skill", link))
                for control in controls:
                    self.assertIn(control, section)
        source = PROJECT / "unity-lighting-skill"
        for path in source.rglob("*"):
            if path.is_file() and not path.name.startswith("."):
                self.assertEqual(path.read_bytes(), (PACK / source.name / path.relative_to(source)).read_bytes())

    def test_many_objects_and_physics_reach_one_ownership_decision(self):
        guide = "many-object-physics.md"
        choice = guide + "#choose-the-object-model"
        task = run_reader()
        self.assertEqual(task.returncode, 0, task.stderr)
        for request in ("a world full of rocks, I throw one in and the others are knocked away",
                        "many objects", "3D physics", "2D physics", "大量物体", "3D物理", "2D物理", "石头弹开"):
            with self.subTest(request=request):
                rows = [row for row in task.stdout.splitlines() if row.startswith("|") and
                        request.casefold() in row.partition(" | ")[0].casefold()]
                self.assertEqual(len(rows), 1, rows)
                self.assertIn(f"]({choice})", rows[0])

        decision = read_topic("code", "references/" + choice)
        for cue in ("ask once before writing code", "GameObject or ECS?", "five crates", "established model",
                    "few hundred", "PhysicsCore2D", "either owner", "not measured", "#jobs-and-burst"):
            self.assertIn(cue, decision)
        creation = read_topic("code", "references/entity-creation.md#choose-how-to-create-objects")
        self.assertIn(choice, creation)
        self.assertNotIn("Up to a few thousand", creation)
        self.assertIn("references/" + choice, read_topic("code", "#choose-an-operation"))
        link = "../unity-code-skill/references/" + choice
        for menu in (read_topic("performance", ""), read_topic("performance", "#choose-an-operation"),
                     read_topic("qin-unity-skills:unity-performance-skill", "#choose-an-operation")):
            self.assertEqual(menu.count(f"]({link})"), 1)
        self.assertEqual(read_topic("performance", link), decision)

    def test_physics_examples_and_evidence_are_available_in_both_installs(self):
        for anchor, cues in (
            ("3d-unity-physics", ("com.unity.physics", "Baker<RockThrow>", "LocalTransform", "PhysicsVelocity",
                                  "ICollisionEventsJob", "ITriggerEventsJob", "PhysicsWorldSingleton")),
            ("2d-physicscore2d", ("Unity.U2D.Physics", "PhysicsBody.CreateBatch", "transformObject",
                                  "transformWriteMode", "GetBatchTransform", "contactHitEvents", "OnDestroy")),
            ("jobs-and-burst", ("GameObjects", "ECS", "main thread", "IJobParallelForTransform", "IJobEntity")),
            ("measured-costs", ("Editor", "Mac", "Player", "Physical iPhone", "Physical Android", "p95")),
        ):
            with self.subTest(anchor=anchor):
                link = "references/many-object-physics.md#" + anchor
                section = read_topic("code", link)
                self.assertEqual(section, read_topic("qin-unity-skills:unity-code-skill", link))
                for cue in cues:
                    self.assertIn(cue, section)
                if anchor.startswith(("2d-", "3d-")):
                    self.assertEqual(section.count("~~~csharp"), 1)

    def test_mass_spawning_reaches_one_creation_decision(self):
        address = "references/entity-creation.md#choose-how-to-create-objects"
        decision = read_topic("code", address)
        for cue in ("CreateEntity(archetype, count)", "Instantiate(prefab, count)", "SceneSystem.LoadSceneAsync",
                    "EntityCommandBuffer", "GameObjects"):
            self.assertIn(cue, decision)
        menu = read_topic("code", "#choose-an-operation")
        self.assertIn(address, menu)
        rows = [line for line in run_reader().stdout.splitlines() if "entity-creation.md" in line]
        self.assertEqual(len(rows), 1)
        for request in ("弹幕", "ECS", "baking"):
            self.assertIn(request, rows[0])
        batch = read_topic("code", "references/entity-creation.md#create-a-batch-in-code")
        self.assertIn("manager.CreateEntity(archetype, count, Allocator.Temp)", batch)

    def test_package_size_lookup_reaches_one_table(self):
        address = "references/package-size.md#look-up-a-package-size"
        self.assertIn("WebGL, all files with Brotli", read_topic("code", address))
        self.assertIn(address, read_topic("code", "#choose-an-operation"))
        rows = [line for line in run_reader().stdout.splitlines() if "package-size.md" in line]
        self.assertEqual(len(rows), 1)
        for request in ("包体大小", "空包大小", "how much does a package add"):
            self.assertIn(request, rows[0])
        performance = (PACK / "unity-performance-skill/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("../unity-code-skill/" + address, performance)
        added = read_topic("code", "references/package-size.md#size-added-by-each-package")
        packages = [line for line in added.splitlines() if line.startswith("| ")][2:]
        self.assertEqual(len(packages), 41)

    def test_reward_celebration_reaches_both_particle_jobs_and_replay(self):
        path = "references/reward-celebrations.md"
        entry = path + "#compose-a-one-shot-ui-reward"
        self.assertIn("(" + entry + ")", read_topic("effects", "#choose-an-operation"))
        overview = read_topic("effects", entry)
        particles = read_topic("vfx", "#choose-an-operation")
        for anchor, cue in (("#launch-confetti-from-both-sides", "716 releases"),
                            ("#turn-and-drop-banknotes", "impulse = H + q")):
            with self.subTest(anchor=anchor):
                link = "../unity-effects-skill/" + path + anchor
                self.assertIn("(" + link + ")", particles)
                self.assertIn("(" + anchor + ")", overview)
                section = read_topic("effects", path + anchor)
                self.assertIn(cue, section)
                self.assertEqual(read_topic("vfx", link), section)
        replay = "#check-the-result-in-motion"
        self.assertIn("(" + replay + ")", overview)
        self.assertIn("repeat purchase", read_topic("effects", path + replay))

    def test_flowing_icon_halo_reaches_both_hosts_from_each_effect_menu(self):
        address = "references/frame-effects.md#orbit-symbols-around-an-icon"
        self.assertIn("../../unity-ui-skill/" + address, run_reader().stdout)
        recipe = read_topic("ui", address)
        for cue in ("FrameStyle.Halo", "HaloGlyph.Note", "HaloMotion.Both", "CanvasFrame", "Preview icon halos"):
            self.assertIn(cue, recipe)
        for domain in ("ui", "ugui", "vfx", "shader", "effects"):
            with self.subTest(domain=domain):
                menu = read_topic(domain, "#choose-an-operation")
                links = [s for s in re.findall(r"\]\(([^)]+)\)", menu) if s.endswith(address)]
                self.assertEqual(len(links), 1)
                self.assertEqual(read_topic(domain, links[0]), recipe)
        choices = read_topic("effects", "references/effect-space.md#classify-an-effect-by-motion")
        rows = [line for line in choices.splitlines() if line.startswith("| ")][2:]
        self.assertEqual(len(rows), 8)
        for subject in ("Persistent symbols", "filament", "Sparks", "pressure"):
            self.assertIn(subject, choices)
        simple = read_topic("ui", "references/frame-effects.md#choose-a-ui-response")
        for cue in ("Gleam", "Cooldown"):
            self.assertIn(cue, simple)

    def test_whole_game_optimization_opens_the_same_per_image_review(self):
        owner = "unity-procedural-art-skill"
        address = "references/image-review.md#work-through-the-whole-game"
        menu = owner + "/SKILL.md#choose-an-operation"
        self.assertIn("../../" + menu, run_reader().stdout)
        procedure = read_topic(owner, "#choose-an-operation")
        self.assertIn(address, procedure)
        section = read_topic(owner, address)
        for cue in ["image_review.py", "--check", "--before", "--asset", "--changed", "decisions.json", "every numbered sheet"]:
            self.assertIn(cue, section)
        for domain, entry in [("game-assets-list", "#review-and-optimize-textures"),
                              ("ui-art-optimization", "#choose-an-operation")]:
            link = "../" + menu
            self.assertIn(link, read_topic(domain, entry))
            self.assertEqual(procedure, read_topic(domain, link))
        direct = "../" + owner + "/" + address
        for domain in ("performance", "ui-art-optimization", "game-assets-list"):
            self.assertIn(direct, read_topic(domain, "#choose-an-operation"))
        methods = read_topic(owner, "references/image-review.md#record-each-method")
        for name in ("repeat", "compression", "nineSlice", "reuse", "split", "shader", "animation", "delivery"):
            self.assertIn(f"`{name}`", methods)
        self.assertEqual(section, read_topic("performance", direct))
        self.assertNotIn("image_review.py", read_topic("game-assets-list", "#open-asset-review-mode"))

    def test_procedural_art_routes_begin_with_the_draw_and_reach_replay(self):
        owner = "unity-procedural-art-skill"
        self.assertIn(owner + "/SKILL.md", run_reader().stdout)
        menu = read_topic(owner, "#choose-an-operation")
        route = "../" + owner + "/SKILL.md#choose-an-operation"
        for domain in ("game-assets-list", "assets", "ui-art-optimization", "animation", "effects", "vfx", "shader", "performance"):
            self.assertIn(route, read_topic(domain, "#choose-an-operation"))
            self.assertEqual(menu, read_topic(domain, route))
        self.assertIn(route, read_topic("game-assets-list", "#review-and-optimize-textures"))
        for section, token in (("trace-the-actual-draw", "--all-effects"), ("generate-a-surface-family", "--recipe"),
                               ("verify-appearance-and-motion", "Freeze")):
            address = "references/procedural-art.md#" + section
            self.assertIn(address, menu)
            self.assertIn(token, read_topic(owner, address))
        for section, token in (("trace-frame-players", "--all-frames"), ("choose-a-replacement", "VFX Graph"),
                               ("replay-the-frame-cases", "FlipbookReplay.RunCrystal")):
            address = "references/frame-animation.md#" + section
            self.assertIn(address, menu)
            self.assertIn(token, read_topic(owner, address))
        self.assertIn("ProceduralArtReplay.CompareAurora", read_topic(owner, "references/aurora.md#replay-the-aurora"))
        self.assertIn("unity-ugui-skill/SKILL.md#choose-an-operation", menu)

    def test_shared_ui_art_routes_keep_the_existing_canvas_owner(self):
        owner = "unity-ui-art-optimization-skill"
        self.assertIn(owner + "/SKILL.md", run_reader().stdout)
        menu = read_topic(owner, "#choose-an-operation")
        for domain in ("ugui", "ui", "assets", "performance", "game-assets-list"):
            route = f"../{owner}/SKILL.md#choose-an-operation"
            self.assertIn(route, read_topic(domain, "#choose-an-operation"))
            self.assertEqual(menu, read_topic(domain, route))
        self.assertIn("unity-ugui-skill/SKILL.md#choose-an-operation", menu)
        self.assertIn("similar buttons", run_reader().stdout)
        self.assertIn("unity-game-assets-list-skill/SKILL.md#review-and-optimize-textures", menu)
        for section in ("audit-a-whole-game", "evaluate-each-family", "replay-the-public-audit"):
            address = "references/game-audit.md#" + section
            self.assertIn(address, menu)
            self.assertIn("Unity", read_topic(owner, address))
        for section in ("design-the-reusable-pieces", "extract-exact-candidates", "compare-compressed-frames-in-unity",
                        "bind-to-the-existing-renderer",
                        "measure-the-tradeoff", "replay-the-unity-example"):
            address = "references/reuse.md#" + section
            self.assertIn(address, menu)
            self.assertIn("hierarchy", read_topic(owner, address))
        for path in (PROJECT / owner).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                self.assertEqual(path.read_bytes(), (PACK / owner / path.relative_to(PROJECT / owner)).read_bytes())

    def test_webgl_size_comparison(self):
        self.assertIn("WebGL size](../../unity-performance-skill/SKILL.md#choose-an-operation)", run_reader().stdout)
        route = "references/webgl-size.md#measure-each-change"
        self.assertIn(route, read_topic("performance", "#choose-an-operation"))
        self.assertIn("webgl_size.py", read_topic("performance", route))
        self.assertEqual((PACK / "unity-performance-skill/scripts/webgl_size.py").read_bytes(),
                         (PROJECT / "unity-performance-skill/scripts/webgl_size.py").read_bytes())

    def test_image_questions_start_from_actual_use_without_a_build(self):
        heading = "#review-and-optimize-textures"
        target = "../unity-game-assets-list-skill/SKILL.md" + heading
        entry = read_topic("game-assets-list", heading)
        self.assertIn(target, run_reader().stdout)
        for domain in ("assets", "performance", "ui-art-optimization"):
            self.assertIn(target, read_topic(domain, "#choose-an-operation"))
            self.assertEqual(entry, read_topic(domain, target))
        self.assertIn(heading, run_reader("game-assets-list").stdout)
        self.assertIn("review_usage.py", entry)
        self.assertIn("read-only", entry)
        for command in ("--packed", "--live", "--with-player", "review_project.py", "review_package.py"):
            self.assertNotIn(command, entry)
        for anchor in ("trace-an-image-through-the-game", "choose-the-smallest-set-that-still-works",
                       "verify-the-net-effect"):
            address = "references/image-use.md#" + anchor
            self.assertIn(address, entry)
            self.assertIn("Unity", read_topic("game-assets-list", address))
        topic = "references/game-audit.md#"
        self.assertNotIn("--with-player", read_topic("ui-art-optimization", topic + "audit-a-whole-game"))
        self.assertIn("--with-player", read_topic("ui-art-optimization", topic + "run-native-comparisons"))
        self.assertIn("--live", read_topic("game-assets-list", "#open-asset-review-mode"))
        for name in ("unity-game-assets-list-skill/scripts/review_usage.py",
                     "unity-ugui-skill/scripts/saved_controls.py"):
            self.assertEqual((PACK / name).read_bytes(), (PROJECT / name).read_bytes())

    def test_project_asset_library_opens_the_verified_private_review_by_default(self):
        owner = "unity-game-assets-list-skill"
        address = "#open-asset-review-mode"
        entry = (PACK / owner / "SKILL.md").read_text(encoding="utf-8")
        description = next(line for line in entry.splitlines() if line.startswith("description:"))
        menu = run_reader().stdout.splitlines()
        for phrase in ("素材资源库", "素材库", "asset library", "UI 集群"):
            self.assertIn(phrase, description)
            self.assertTrue(any(phrase in line and owner + "/SKILL.md" + address in line for line in menu), phrase)
        self.assertIn(owner + "/SKILL.md" + address, read_topic("assets", "#choose-an-operation"))
        case, = (p for p in entry.split("\n\n") if "](" + address + ")" in p)
        for evidence in ("--live", "playerStatus", "current", "built-in browser", "Resources", "Addressables",
                         "custom gallery", "one page with two tabs", "Default to Assets (素材预览)",
                         "Suggestions (优化建议)", "visual UI clusters", "#clusters", "#plan", "separate project audit",
                         "only the final package in both tabs", "omit the scope selector",
                         "folder", "right arrow", "local plus remote",
                         "#library", "Shader", "VFX", "no permission to edit assets",
                         "Priority (优先建议)", "Reference (仅参考)", "project and packed bytes",
                         "Resolution (尺寸优化)", "in-game peak draws", "complete reverse dependency scan",
                         "Removal checks (删除候选)"):
            self.assertIn(evidence, case)
        self.assertNotIn("#images", entry)
        self.assertNotIn("all source images", entry)
        self.assertNotIn("#ui", entry)
        self.assertNotIn("optimization checklist first", entry)
        for name in (owner, "$qin-unity-skills:" + owner):
            for link in ("SKILL.md", "#choose-an-operation", address, "references/asset-audit.md" + address):
                with self.subTest(name=name, link=link):
                    self.assertEqual(read_topic(name, link).count(case), 1)
        for link in ("#review-and-optimize-textures", "references/asset-audit.md#check-sizes-without-launching-unity"):
            self.assertNotIn(case, read_topic(owner, link))

    def test_each_asset_size_and_cleanup_routes(self):
        self.assertIn("trace skill IDs", run_reader().stdout)
        menu = run_reader("game-assets-list").stdout
        guide = "references/asset-audit.md#"
        self.assertIn("unity-game-assets-list-skill/SKILL.md#open-asset-review-mode", run_reader().stdout)
        self.assertIn(guide + "open-asset-review-mode", read_topic("game-assets-list", "#open-asset-review-mode"))
        for anchor, token in (("open-asset-review-mode", "review_project.py"),
                              ("check-sizes-without-launching-unity", "--quick"),
                              ("open-selected-assets-in-unity", "--play-scene"),
                              ("resolve-game-ids", "savesAndRemote"),
                              ("remove-or-disconnect-one-asset", "--apply")):
            self.assertIn(guide + anchor, menu)
            self.assertIn(token, read_topic("game-assets-list", guide + anchor))
        workflow = "references/texture-optimization.md"
        self.assertIn(workflow, menu)
        optimization = read_topic("game-assets-list", "#review-and-optimize-textures")
        self.assertIn(workflow, optimization)
        self.assertIn("optimize_textures.py", read_topic("game-assets-list", workflow + "#replace-verified-art"))
        self.assertIn(guide, run_reader("assets").stdout)
        self.assertIn("--local", read_topic("game-assets-list", guide + "open-asset-review-mode"))
        for name in ("review_project.py", "live_gallery.py", "webgl_delivery.py", "audit_assets.py", "optimize_textures.py",
                     "texture_review.py", "texture_budget.py", "asset_routes.py", "probe_asset_use.py"):
            path = Path("unity-game-assets-list-skill/scripts") / name
            self.assertEqual((PACK / path).read_bytes(), (PROJECT / path).read_bytes())

        probe = Path("unity-game-assets-list-skill/scripts/UnityAssetUseProbe.cs")
        self.assertFalse((PACK / probe).exists())
        self.assertIn("UnityAssetUseProbe", (optimization_link.resolve() / probe).read_text())

    def test_task_and_domain_menus(self):
        entry = run_reader()
        self.assertEqual(entry.returncode, 0, entry.stderr)
        self.assertIn("## Choose by task", entry.stdout)
        self.assertIn("release distribution", entry.stdout)
        self.assertNotIn("## Require routing across projects", entry.stdout)
        optimize = run_reader("#optimize-by-cost")
        self.assertEqual(optimize.returncode, 0, optimize.stderr)
        self.assertIn("unknown cause", optimize.stdout)
        self.assertIn("Calibrate an allocation claim", optimize.stdout)
        self.assertNotIn("store submission", optimize.stdout)
        settings = run_reader("#project-settings-and-release")
        self.assertEqual(settings.returncode, 0, settings.stderr)
        self.assertIn("3D light baking", settings.stdout)
        self.assertIn("signing", settings.stdout)
        for owner in json.loads((RELEASE / "skills.json").read_text(encoding="utf-8")):
            domain = owner[len("unity-"):-len("-skill")]
            with self.subTest(domain=domain):
                result = run_reader(domain)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("**Project rules come first.**", result.stdout)
                self.assertIn("## Choose an operation", result.stdout)
                self.assertNotIn("description:", result.stdout)

    def test_codex_names_resolve_the_same_domain_menu(self):
        plugin = json.loads((RELEASE / "plugin.json").read_text(encoding="utf-8"))["name"]
        for owner in json.loads((RELEASE / "skills.json").read_text(encoding="utf-8")):
            domain = owner.removeprefix("unity-").removesuffix("-skill")
            expected = read_topic(domain, "#choose-an-operation")
            for name in (owner, f"{plugin}:{owner}", f"${owner}", f"${plugin}:{owner}"):
                with self.subTest(name=name):
                    self.assertEqual(read_topic(name, "#choose-an-operation"), expected)

    def test_installed_menus_preserve_domain_review_cases(self):
        fragment = "#scope-and-review-a-change"
        review = run_reader(fragment)
        self.assertEqual(review.returncode, 0, review.stderr)
        self.assertIn(f"]({fragment})", run_reader().stdout)
        self.assertNotIn("## Optimize by cost", review.stdout)
        for owner in json.loads((RELEASE / "skills.json").read_text(encoding="utf-8")):
            with self.subTest(owner=owner):
                entry = (PACK / owner / "SKILL.md").read_text(encoding="utf-8")
                case, = (p for p in entry.split("\n\n") if fragment in p)
                link, = re.findall(r"\]\(([^)]+#scope-and-review-a-change)\)", case)
                self.assertEqual(read_topic(owner, link), review.stdout)
                for address in ("SKILL.md", "#choose-an-operation"):
                    self.assertEqual(read_topic(owner, address).count(case), 1)
        self.assertNotIn(fragment, read_topic("performance", "#review-every-unity-task"))
        self.assertNotIn(fragment, read_topic("game-assets-list", "#open-asset-review-mode"))

    def test_project_folders_follow_one_guide_from_code_and_assets(self):
        guide = "references/project-folders.md"
        path = Path("unity-assets-skill") / guide
        self.assertEqual((PACK / path).read_bytes(), (PROJECT / path).read_bytes())
        expected = read_topic("assets", guide + "#choose-project-folders")
        for domain, address in (("code", "references/global-skill-routing.md#choose-by-task"),
                                ("code", "references/unity-cli.md#existing-game-architecture"),
                                ("code", "#choose-an-operation"), ("assets", "#choose-an-operation"),
                                ("assets", "#place-by-owner")):
            with self.subTest(domain=domain, address=address):
                links = re.findall(r"\]\(([^)]+#choose-project-folders)\)", read_topic(domain, address))
                self.assertTrue(links)
                parent = Path(address.partition("#")[0]).parent
                for link in links:
                    self.assertEqual(expected, read_topic(domain, (parent / link).as_posix()))

        layout = read_topic("unity-assets-skill", guide + "#default-assets-layout")
        self.assertEqual(set(re.findall(r"^\| `([A-Za-z]+)/", layout, re.MULTILINE)), {
            "Scripts", "Prefabs", "SOFiles", "Scenes", "Editor", "Settings", "Plugins", "AddressableAssetsData"
        })
        for anchor in ("default-assets-layout", "place-a-new-feature", "review-or-move-folders"):
            section = read_topic("qin-unity-skills:unity-assets-skill", guide + "#" + anchor)
            self.assertIn("decisions the project leaves open", section)
            self.assertIn("shared engines", section)
            self.assertIn("`FolderName`", section)
            self.assertIn("off by default", section)

    def test_server_data_entry_points_resolve_the_same_ownership_decision(self):
        decision = "references/so-data-controller.md#choose-the-owner-for-server-data"
        expected = read_topic("code", decision)
        entry_points = (
            ("code", "references/global-skill-routing.md#choose-by-task"),
            ("code", "#choose-an-operation"),
            ("code", "references/unity-service-integration.md#stable-boundary"),
            ("code", "references/local-first-cloud-saves.md#implement-a-local-first-save"),
            ("tech-explain", "#brief-explanation"),
            ("tech-explain", "references/scriptableobject-storage.md#brief-explanation"),
        )
        for domain, address in entry_points:
            with self.subTest(domain=domain, address=address):
                section = read_topic(domain, address)
                links = re.findall(r"\]\(([^)]+#choose-the-owner-for-server-data)\)", section)
                self.assertTrue(links, "Missing server data decision in " + address)
                parent = Path(address.partition("#")[0]).parent
                for link in links:
                    self.assertEqual(expected, read_topic(domain, (parent / link).as_posix()))

    def test_existing_canvas_is_routed_before_toolkit_construction(self):
        task = run_reader().stdout
        route = "unity-ugui-skill/SKILL.md"
        self.assertIn(f"../../{route})", task)
        for request in ("charge gauge", "warning borders"):
            row, = (line for line in task.splitlines() if line.startswith("|") and request in line)
            for domain in ("ugui", "ui"):
                target = f"unity-{domain}-skill/SKILL.md#choose-an-operation"
                self.assertIn(f"(../../{target})", row)
                self.assertEqual(read_topic("code", "../" + target), read_topic(domain, "#choose-an-operation"))
        menu = read_topic("ugui", "#choose-an-operation")
        self.assertIn("Do not convert", menu)
        self.assertIn("mixed scene", menu)
        for domain, address in (
            ("ui", "#choose-an-operation"), ("ui", "#adapt-an-existing-screen"), ("ui", "#build-a-screen"),
            ("testing", "#choose-an-operation"), ("performance", "#choose-an-operation"),
            ("iphone-duo", "#repair-layout-and-touch-together"),
            ("ui", "references/layout-and-input.md#run-whole-game-ui-verification"),
            ("ui", "references/screen-adaptation.md#scale-and-geometry-ownership"),
            ("ui", "references/screen-profiles.md#choose-a-composition"),
            ("ui", "references/ui-motion.md#bind-a-motion-tile"),
        ):
            with self.subTest(domain=domain, address=address):
                source = read_topic(domain, address)
                links = re.findall(r"\]\(([^)]+/" + re.escape(route) + r"#choose-an-operation)\)", source)
                self.assertTrue(links)
                parent = Path(address.partition("#")[0]).parent
                self.assertEqual(read_topic(domain, (parent / links[0]).as_posix()), menu)
                for marker in ("[adaptation guide]", "[UI Toolkit screen record]", "[shared configuration]", "Copy the UIMotion"):
                    if marker in source:
                        self.assertLess(source.index(links[0]), source.index(marker))
        toolkit = read_topic("ui", "#adapt-an-existing-screen")
        self.assertIn("mounted UXML/USS", toolkit)
        self.assertNotIn("Use Unity UI Toolkit for screen adaptation.", toolkit)

    def test_generation_guide_is_separate_from_art_style_and_input(self):
        address = "references/art-target.md#bind-art-to-a-mounted-canvas"
        self.assertIn("Generate artwork to match an existing Canvas layout | [Unity uGUI](../../unity-ugui-skill/SKILL.md#choose-an-operation)", run_reader().stdout)
        self.assertIn(address, read_topic("ugui", "#choose-an-operation"))
        section = read_topic("ugui", address)
        for token in ("guide.svg", "overlay.svg", "artstation.md", "canvas.md#work-within"):
            self.assertIn(token, section)

    def test_focused_ugui_operations_retain_preservation_and_native_checks(self):
        menu = read_topic("qin-unity-skills:unity-ugui-skill", "#choose-an-operation")
        for anchor, token in (
            ("work-within-the-existing-canvas", "Graphic.raycastTarget"),
            ("verify-the-mounted-control", "EventSystem.RaycastAll"),
            ("check-existing-artwork-and-effects", "Image.Type.Sliced"),
            ("replay-the-canvas-test", "DecorationKeepsTheButtonAndModalRoute"),
        ):
            with self.subTest(anchor=anchor):
                address = "references/canvas.md#" + anchor
                self.assertIn(address, menu)
                section = read_topic("ugui", address)
                for requirement in ("Do not convert to UI Toolkit", "sibling order", "Prefab", "serialized references", "UnityEvents", token):
                    self.assertIn(requirement, section)

        for address in ("references/frame-effects.md#existing-ugui-canvas", "references/artwork-intake.md#resize-buttons-and-panels"):
            section = read_topic("ui", address)
            self.assertIn("unity-ugui-skill/references/canvas.md#check-existing-artwork-and-effects", section)
            self.assertNotIn("Add a dedicated RawImage", section)

    def test_duo_menus_resolve_the_same_device_workflow_and_lesson_record(self):
        path = "unity-iphone-duo-skill/SKILL.md"
        entry = (PACK / path).read_text(encoding="utf-8")
        for domain, address in (("code", "references/global-skill-routing.md#choose-by-task"),
                                ("ui", "#choose-an-operation"), ("testing", "#choose-an-operation")):
            with self.subTest(domain=domain):
                menu = read_topic(domain, address)
                link, = re.findall(r"\]\(([^)]+/" + re.escape(path) + r")\)", menu)
                parent = Path(address.partition("#")[0]).parent
                self.assertEqual(read_topic(domain, (parent / link).as_posix()), entry)

        sequence = read_topic("iphone-duo", "#run-the-device-sequence")
        link, = re.findall(r"\]\(([^)]+#record-the-regression-and-the-lesson)\)", sequence)
        self.assertIn("## Record the regression and the lesson", read_topic("iphone-duo", link))

    def test_rounded_window_routes_share_one_published_procedure(self):
        anchor = "clear-rounded-window-corners"
        owner = PACK / "unity-ui-skill/references/screen-adaptation.md"
        domains = ("ui", "iphone-duo")
        owners = set()
        for domain in domains:
            for page in (PACK / f"unity-{domain}-skill").rglob("*.md"):
                headings = markdown_headings(page.read_text(encoding="utf-8").splitlines())
                if any(h.anchor == anchor for h in headings):
                    owners.add(page)
        self.assertEqual(owners, {owner})

        expected = read_topic("ui", f"references/screen-adaptation.md#{anchor}")
        routes = (("ui", "#choose-an-operation"), ("iphone-duo", "#choose-an-operation"),
                  ("ui", "references/screen-profiles.md#capture-each-iphone-duo-display-separately"))
        for domain, address in routes:
            with self.subTest(domain=domain, address=address):
                links = re.findall(r"\]\(([^)]+#" + anchor + r")\)", read_topic(domain, address))
                self.assertTrue(links)
                parent = Path(address.partition("#")[0]).parent
                for link in links:
                    self.assertEqual(read_topic(domain, (parent / link).as_posix()), expected)

    def test_storage_cost_review_is_reachable_from_code_and_performance(self):
        anchor = "#audit-storage-cost-by-mode"
        audit = read_topic("code", "references/so-data-controller.md" + anchor)
        for mode in ("None", "LocalFile", "DirectAccess", "DirectAccessOnline", "RealtimeOnline"):
            self.assertIn("| " + mode + " |", audit)
        for domain, entry in (("code", "#choose-an-operation"), ("performance", "#choose-an-operation"),
                              ("code", "references/global-skill-routing.md#optimize-by-cost")):
            with self.subTest(domain=domain, entry=entry):
                links = re.findall(r"\]\(([^)]+)\)", read_topic(domain, entry))
                route, = [link for link in links if link.endswith(anchor)]
                parent = Path(entry.partition("#")[0]).parent
                self.assertEqual(audit, read_topic(domain, (parent / route).as_posix()))

    def test_image_cases_reach_the_installed_runner_from_their_owning_routes(self):
        anchor = "#replay-the-image-optimization-examples"
        section = read_topic("performance", "references/performance-cases.md" + anchor)
        self.assertIn("scripts/replay_image_optimization.py", section)
        self.assertIn("scripts/compare_image_replays.py", section)
        for domain, entry in [
            ("code", "references/global-skill-routing.md#choose-by-task"),
            ("assets", "references/texture-intake.md#build-resizable-world-sprites"),
            ("ui", "references/artwork-intake.md#resize-buttons-and-panels"),
            ("performance", "#choose-an-operation"),
        ]:
            with self.subTest(domain=domain):
                menu = read_topic(domain, entry)
                route = next(link for link in re.findall(r"\]\(([^)]+)\)", menu) if link.endswith(anchor))
                self.assertEqual(read_topic(domain, str(Path(entry.split("#")[0]).parent / route)), section)

    def test_water_flow_and_spells_reach_the_solver_from_both_installed_menus(self):
        task_menu = run_reader()
        self.assertEqual(task_menu.returncode, 0, task_menu.stderr)
        water = next(row for row in task_menu.stdout.splitlines() if "2D water flow, a water spell" in row)
        material = next(row for row in task_menu.stdout.splitlines() if "explicitly requested animated material study" in row)
        for row in (water, material):
            target = re.search(r"unity-effects-skill/SKILL\.md(#[^)]+)", row).group(1)
            self.assertEqual(read_topic("effects", target), read_topic("effects", "#choose-an-operation"))
        effect_menu = read_topic("effects", "#choose-an-operation")
        water = next(row for row in effect_menu.splitlines() if "2D water flow, a water spell" in row)
        section = read_topic("effects", re.search(r"\]\(([^)]+)\)", water).group(1))
        self.assertIn("#choose-and-combine", section)
        self.assertIn("channel-water.md#reproduce-the-variants", section)
        self.assertIn("#author-a-water-effect-from-parameters", section)
        self.assertIn("#2d-application-replays", section)
        self.assertIn("solver state", section)
        material = next(row for row in effect_menu.splitlines() if "explicitly requested animated material study" in row)
        self.assertIn("flow-sky-2d.md#pick-a-subject", material)

        review_link = re.search(r"\]\(([^)]+#review-every-unity-task)\)", effect_menu).group(1)
        review = read_topic("effects", review_link)
        casebook_link = re.search(r"\]\(([^)]+#select-cases-from-the-change)\)", review).group(1)
        casebook = read_topic("performance", casebook_link)
        water_proof = re.search(r"\]\(([^)]+#verify-resource-reuse-across-casts)\)", casebook).group(1)
        section = read_topic("performance", str(Path(casebook_link).parent / water_proof))
        self.assertIn("--case reuse", section)
        self.assertIn("FluidVerification.json", section)

    def test_pack_changes_route_to_the_contribution_workflow(self):
        code_menu = read_topic("code", "#choose-an-operation")
        pack_menu = run_reader()
        self.assertEqual(pack_menu.returncode, 0, pack_menu.stderr)
        link = re.search(r"\((references/contributing\.md#[^)]+)\)", code_menu)
        self.assertIsNotNone(link)
        self.assertIn(f"({link.group(1).removeprefix('references/')})", pack_menu.stdout)
        contribution = run_reader("code", link.group(1))
        self.assertEqual(contribution.returncode, 0, contribution.stderr)
        self.assertIn("shared library of Unity methods", contribution.stdout)
        self.assertIn("problem its current guidance leaves unresolved", contribution.stdout)
        self.assertIn("local debugging or testing", contribution.stdout)
        self.assertIn("Use the contributor route whenever ownership is unverified", contribution.stdout)
        reference_path = link.group(1).split("#", 1)[0]
        owner_route = read_topic("code", reference_path + "#deliver-as-the-repository-owner")
        self.assertIn("matches the upstream repository owner", owner_route)
        self.assertIn("push it directly", owner_route)
        self.assertIn("remote branch, and tracking ref", owner_route)
        contributor_route = read_topic("code", reference_path + "#submit-as-a-contributor")
        self.assertIn("fresh topic branch", contributor_route)
        self.assertIn("your fork", contributor_route)
        self.assertIn("open one PR", contributor_route)
        for owner in json.loads((RELEASE / "skills.json").read_text(encoding="utf-8")):
            domain = owner[len("unity-"):-len("-skill")]
            with self.subTest(domain=domain):
                menu = read_topic(domain, "#choose-an-operation")
                reference = re.search(r"\(((?:\.\./unity-code-skill/)?references/contributing\.md#[^)]+)\)", menu)
                self.assertIsNotNone(reference)
                self.assertEqual(read_topic(domain, reference.group(1)), contribution.stdout)

    def test_each_domain_reaches_the_same_performance_review(self):
        review = read_topic("performance", "#review-every-unity-task")
        for owner in json.loads((RELEASE / "skills.json").read_text(encoding="utf-8")):
            domain = owner.removeprefix("unity-").removesuffix("-skill")
            if domain == "performance":
                continue
            with self.subTest(domain=domain):
                menu = read_topic(domain, "#choose-an-operation")
                link = re.search(r"\]\(([^)]+#review-every-unity-task)\)", menu)
                self.assertIsNotNone(link, "The direct domain menu must reach the performance review")
                self.assertEqual(read_topic(domain, link.group(1)), review)

    def test_direct_domains_reach_the_installed_explanation_format(self):
        explanation = PACK / "unity-tech-explain-skill/SKILL.md"
        expected = explanation.read_text(encoding="utf-8")
        link = "../unity-tech-explain-skill/SKILL.md"
        for entry in sorted(PACK.glob("unity-*-skill/SKILL.md")):
            if entry == explanation:
                continue
            domain = entry.parent.name.removeprefix("unity-").removesuffix("-skill")
            with self.subTest(domain=domain):
                menu = read_topic(domain, "#choose-an-operation")
                self.assertIn(f"]({link})", menu)
                self.assertEqual(read_topic(domain, link), expected)

    def test_wallet_walkthrough_starts_with_the_currency_sos_own_api(self):
        section = read_topic("tech-explain", "references/scriptableobject-storage.md#concrete-code")
        blocks = re.findall(r"^```csharp\n(.*?)\n```$", section, re.MULTILINE | re.DOTALL)
        path = PACK / "unity-code-skill/assets/script/SODataController/Examples/SOCurrencyData.cs"
        source = path.read_text(encoding="utf-8")
        self.assertTrue(blocks)
        filename, body = blocks[0].split("\n", 1)
        self.assertEqual(filename, f"// {path.name}")
        self.assertTrue(body.startswith("public sealed class SOCurrencyData : SODataController\n{"))
        self.assertTrue(body.endswith("\n}"))
        self.assertIn(body, source)
        for member in ('[SerializeField, FormerlySerializedAs("coins")] private int _coins;',
                       "public override SODataMode? RequiredMode => SODataMode.DirectAccessOnline;",
                       "public int Coins { get => Read(ref _coins); set => Write(ref _coins, value); }"):
            self.assertIn(member, body)
        for usage in ("wallet.Coins += 3", "wallet.Coins", "DataChanged"):
            self.assertIn(usage, section)

    def test_property_walkthrough_shows_the_shipping_setter_and_pickup_caller(self):
        guide = read_topic("tech-explain", "references/direct-field-assignment.md#concrete-code")
        blocks = re.findall(r"^```csharp\n(.*?)\n```$", guide, re.MULTILINE | re.DOTALL)
        self.assertEqual(len(blocks), 2)
        for block, name in zip(blocks, ("SOPickupData.cs", "PickupController.cs")):
            filename, body = block.split("\n", 1)
            self.assertEqual(filename, f"// {name}")
            source = (PACK / "unity-code-skill/assets/script/SODataController/Examples/Pickups" / name).read_text(encoding="utf-8")
            self.assertEqual(body, source[source.index("public sealed class"):].strip())
        self.assertIn("public int value { get => Read(ref _value); set => Write(ref _value, value); }", blocks[0])
        self.assertIn("public void OnPickup() => _pickupData.value = 5;", blocks[1])
        self.assertNotRegex(blocks[1], r"OpenAsync|FlushAsync|EnterAsync|CloudSave|\bawait\b")

    def test_performance_menu_opens_implementation_and_measurement_sections(self):
        menu = run_reader("performance")
        self.assertEqual(menu.returncode, 0, menu.stderr)
        scenarios = (
            ("addressables", "runtime-code.md", ("LoadAssetAsync", "ReleaseInstance")),
            ("followers", "simulation-and-effects.md", ("GameObject", "Entities", "Burst", "VFX Graph")),
            ("frame spike", "measure-and-verify.md", ("CPU", "GPU", "p95")),
        )
        for symptom, guide, decisions in scenarios:
            with self.subTest(symptom=symptom):
                rows = [line for line in menu.stdout.splitlines() if line.startswith("|") and symptom in line.lower()]
                self.assertEqual(len(rows), 1)
                link = re.search(r"\]\((references/[^)]+#[^)]+)\)", rows[0])
                self.assertIsNotNone(link)
                self.assertEqual(link.group(1).partition("#")[0], "references/" + guide)
                section = read_topic("performance", link.group(1))
                for decision in decisions:
                    self.assertIn(decision, section)

    def test_published_files_match_their_sources(self):
        for owner in json.loads((RELEASE / "skills.json").read_text(encoding="utf-8")):
            source = PROJECT / owner
            published = PACK / owner
            with self.subTest(owner=owner):
                files = {
                    file.relative_to(source) for file in source.rglob("*") if file.is_file()
                    and file.relative_to(source).parts[0] in {"SKILL.md", "references", "scripts", "assets", "agents"}
                    and "__pycache__" not in file.parts
                }
                self.assertEqual(files, {p.relative_to(published) for p in published.rglob("*") if p.is_file() and "__pycache__" not in p.parts})
                for file in files:
                    self.assertEqual((source / file).read_bytes(), (published / file).read_bytes(), str(file))

    def test_every_published_markdown_fragment_resolves(self):
        for doc in PACK.glob("unity-*-skill/**/*.md"):
            for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                target, separator, anchor = link.partition("#")
                if not separator or "://" in target:
                    continue
                destination = (doc.parent / target).resolve() if target else doc
                relative = destination.relative_to(PACK)
                domain = relative.parts[0][len("unity-"):-len("-skill")]
                with self.subTest(document=doc.relative_to(PACK), link=link):
                    section = read_topic(domain, relative.relative_to(relative.parts[0]).as_posix() + "#" + anchor)
                    self.assertTrue(section.strip())

    def test_sprite_size_and_crunch_keep_their_own_rules(self):
        address = "references/texture-intake.md"
        size = run_reader("assets", address + "#size-new-world-art")
        self.assertEqual(size.returncode, 0, size.stderr)
        self.assertIn("project's stated PPU", size.stdout)
        self.assertIn("350 visible pixels", size.stdout)
        self.assertNotIn("migrate PPU", size.stdout)
        self.assertNotIn("Crunch", size.stdout)
        crunch = read_topic("assets", address + "#target-formats-and-crunch")
        self.assertIn("strictest verified requirement", crunch)
        self.assertIn("base GPU format", crunch)
        self.assertNotIn("### Settings by texture role", crunch)
        apply = read_topic("assets", address + "#execute-and-verify-the-import")
        self.assertIn("SaveAndReimport", apply)
        self.assertIn("Restore the prior", apply)
        self.assertIn("local fileIDs", apply)

    def test_ui_profiling_and_build_sections_keep_acceptance(self):
        locale = read_topic("ui", "references/layout-and-input.md#verify-each-locale")
        self.assertIn("## Localized content", locale)
        self.assertIn("### Verify each locale", locale)
        self.assertNotIn("### Bind player-facing text by key", locale)
        self.assertNotIn("## Check buttons and destination pages", locale)
        path = "references/runtime-and-artifact-evidence.md"
        frame = read_topic("testing", path + "#frame-pacing-and-memory")
        self.assertIn("Compare cold startup", frame)
        self.assertNotIn("## Isolated test packaging", frame)
        existing = read_topic("testing", "#existing-test-package")
        self.assertIn("installed application", existing)
        self.assertNotIn("fresh copy", existing)
        build = read_topic("testing", path + "#isolated-test-packaging")
        self.assertIn("YoFaPublisher", build)
        self.assertIn("Read back and verify the exact produced package", build)
        self.assertNotIn("## macOS batch startup", build)

    def test_outline_and_bad_requests(self):
        outline = run_reader("assets", "references/texture-intake.md")
        self.assertEqual(outline.returncode, 0, outline.stderr)
        self.assertIn("(#world-sprite-scale)", outline.stdout)
        self.assertNotIn("350 visible pixels", outline.stdout)
        for arguments in (("unknown",), ("other:unity-ui-skill",), ("qin-unity-skills:../unity-ui-skill",),
                          ("ui", "../../../README.md"), ("code", "scripts/read_topic.py"),
                          ("assets", "references/texture-intake.md#missing")):
            with self.subTest(arguments=arguments):
                failed = run_reader(*arguments)
                self.assertEqual(failed.returncode, 2)
                self.assertTrue(failed.stderr.strip())
                self.assertEqual(failed.stdout, "")

    def test_gait_lookup_keeps_speed_step_count_and_contact_together(self):
        menu = read_topic("animation", "#choose-an-operation")
        link = re.search(r"\(([^)]+#ground-travel-and-step-cadence)\)", menu)
        self.assertIsNotNone(link)
        result = run_reader("animation", link.group(1))
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = re.findall(r"^\| ([\d.]+) m/s \| ([\d.]+) s \| (\d+) \| (\d+) \|$", result.stdout, re.MULTILINE)
        self.assertEqual(len(rows), 2)
        full, half = [list(map(float, row)) for row in rows]
        self.assertGreater(full[0], 0)
        self.assertEqual(half[0], full[0] / 2)
        self.assertEqual(half[1], full[1] * 2)
        self.assertEqual(half[2], full[2] / 2)
        self.assertEqual(half[3], full[3])
        self.assertIn("support's local space", result.stdout)
        self.assertIn("even if the step counts pass", result.stdout)
        self.assertNotIn("## Fit the actual source", result.stdout)

    def test_gameplay_animation_and_effect_routes_preserve_native_contracts(self):
        jobs = read_topic("code", "references/unity-game-code-structure-design.md#completed-job-batches")
        self.assertIn("TransformAccess.position", jobs)
        self.assertIn("presentation subscription disabled", jobs)
        inventory = read_topic("animation", "references/spine-to-unity-contract.md#source-inventory-schema")
        self.assertIn("compatible reader for binary input", inventory)
        self.assertNotIn("## Conversion and rig signature", inventory)
        rendering = read_topic("effects", "references/rendering-and-verification.md#observe-the-actual-render-path-and-lifetime")
        self.assertIn("rendered pixels", rendering)
        self.assertIn("actual workload and platform", rendering)
        edge_review = read_topic("effects", "references/rendering-and-verification.md#trace-an-unexplained-straight-edge")
        self.assertIn("longest contiguous arc", edge_review)
        repair = re.search(r"\(staged-effects\.md(#[^)]+)\)", edge_review)
        self.assertIsNotNone(repair)
        self.assertIn("premultiplied color", read_topic("effects", "references/staged-effects.md" + repair.group(1)))

    def test_heading_fragments_ignore_fenced_examples_and_disambiguate_repeats(self):
        lines = ["# Guide", "## C# checks", "````text", "## Example", "```", "## Still fenced", "````", "### C# checks", "~~~", "## Other example", "~~~"]
        self.assertEqual([heading.anchor for heading in markdown_headings(lines)], ["guide", "c-checks", "c-checks-1"])

    def test_2d_games_and_lighting_reach_the_packaged_common_shader(self):
        hub = run_reader().stdout
        route = next(line for line in hub.splitlines() if "Create a 2D Unity game" in line)
        self.assertIn("unity-shader-skill/SKILL.md#choose-an-operation", route)
        self.assertIn("Common Shader", read_topic("code", "SKILL.md"))
        section = "references/common-shader-2d.md#set-up-a-2d-game"
        guide = read_topic("shader", section)
        for domain in ("shader", "effects"):
            self.assertIn(section, read_topic(domain, "#choose-an-operation"))
        for cue in ("Base Map only", "CommonShaderSetup.Install", "QIN_COMMON_2D_ROOTS", "_UseNormalMap",
                    "_UseMaskMap", "_UseHDR", "CommonShader2D.BindNew", "Shadow Caster 2D", "half-alpha",
                    "one Global Light 2D", "Point Lights", "Tune Bloom by default", "Post Process Data",
                    "lit with Bloom off", "Show the final Unity image first", "woodland tea house"):
            self.assertIn(cue, guide)
        lighting = "references/common-shader-2d.md#add-2d-lighting"
        for domain in ("shader", "effects"):
            self.assertIn(lighting, read_topic(domain, "#choose-an-operation"))
        lab = "references/lighting-lab.md#2d-lighting-lab"
        demo = next(line for line in hub.splitlines() if "2D Lighting Lab" in line)
        self.assertIn("unity-shader-skill/SKILL.md#choose-an-operation", demo)
        for domain in ("shader", "effects"):
            self.assertIn(lab, read_topic(domain, "#choose-an-operation"))
        usage = read_topic("shader", "references/lighting-lab.md#use-the-skill-in-codex")
        for cue in ("$unity-shader-skill", "$qin-unity-skills:unity-shader-skill", "receiving Unity project", "ground emission"):
            self.assertIn(cue, usage)
        preview = PACK / "unity-shader-skill/assets/LightingLab/preview"
        page = (preview / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="tab-material"', page)
        for channel in ("normal", "mask", "hdr"):
            self.assertEqual(page.count(f'type="radio" name="{channel}"'), 3)
        for cue in ("--demo", "--serve", "--export-kit"):
            self.assertIn(cue, usage)
        for cue in ("Generate Common 2D Maps", "SetMask", "SetNormal", "SetHDR", "Restore()"):
            self.assertIn(cue, guide)
        for key in ("all", "normal", "mask", "hdr"):
            self.assertIn(f'id="tab-{key}"', page)
        self.assertIn("TeaHouseGround.png", page)
        for sprite in ("TeaHouse", "Courier"):
            for channel in ("Normal", "Mask"):
                self.assertIn(f"maps/{sprite}{channel}.png", page)
        self.assertIn("maps/TeaHouseEmission.png", page)
        self.assertIn("maps/TeaHouseBolt.png", page)
        self.assertNotIn("CourierEmission", page)
        for preview in ("preview", "secondary-preview"):
            self.assertIn(f'id="{preview}"', page)
        self.assertIn("Point lights", page)
        self.assertIn('href="storm-compare.gif"', page)
        self.assertIn('id="strike"', page)
        self.assertNotIn('data-bit="4"', page)
        single = page.split('id="solo"', 1)[1].split("</aside>", 1)[0]
        self.assertEqual(single.count('role="switch"'), 1)
        self.assertNotIn("Bloom", single)
        self.assertIn("Full scene", single)
        self.assertIn("Off · Effect only", single)
        self.assertIn("On · Full scene", single)
        for comparison in ("off", "on"):
            self.assertIn(f'id="{comparison}"', single)
        self.assertNotIn("prompt", page.lower())
        self.assertNotIn("Install", page)
        lesson = read_topic("shader", lab)
        for cue in ("_NormalMap", "_MaskTex", "_EmissionMap", "Additive with Mask", "storm.Trigger()",
                    "Normal map and point light", "HDR emission and night glow", "LanternLab.zip", "Verify the result",
                    "Isolate one effect", "Off", "On", "SurfaceMaps.Bake", "Cool fill", "Warm sweep",
                    "MaskFromNormals", "smoothstep(0.30, 0.70, normalY)", "Flash once", "TeaHouseBolt.png", "TeaHouseEmission.png"):
            self.assertIn(cue, lesson)
        self.assertIn("Base Map only until lighting is requested", read_topic("shader", lighting))
        self.assertNotIn("only when requested", read_topic("shader", lighting))
        self.assertIn("3D light baking", run_reader("#project-settings-and-release").stdout)
        self.assertIn("custom 2D world shader", guide)
        self.assertIn("Canvas, UI Toolkit", guide)
        self.assertIn("3D mesh", read_topic("shader", "references/materials.md#author-a-3d-mesh-material"))
        for filename in ("scripts/common_shader.py", "assets/CommonShader/CommonShader.shader",
                         "assets/CommonShader/CommonShader2D.cs", "assets/CommonShader/CommonSpriteMaps.cs",
                         "assets/CommonShader/Editor/CommonShaderSetup.cs", "assets/CommonShader/Editor/CommonShaderGUI.cs",
                         "assets/CommonShader/Editor/SurfaceMaps.cs", "assets/CommonShader/Editor/CommonMapGenerator.cs",
                         "assets/CommonShader/CommonShaderControls.cs", "assets/CommonShader/StormLight.cs"):
            relative = Path("unity-shader-skill") / filename
            self.assertEqual((PACK / relative).read_bytes(), (PROJECT / relative).read_bytes())

    def test_specialist_menus_reach_one_case_decision_and_their_own_native_work(self):
        hub = read_topic("code", "references/global-skill-routing.md#choose-by-task")
        selection = read_topic("effects", "references/effect-cases.md#select-a-case-for-each-job")
        self.assertIn("game-effect --cases --query", selection)
        self.assertIn("acceptedEffectId", selection)
        self.assertIn("yofa-remote-assets", selection)
        self.assertIn("UUID", selection)
        for domain in ("shader", "vfx"):
            self.assertIn(f"--assets {domain} --search", selection)
        self.assertIn("With no match", selection)
        self.assertIn("coverage unknown", selection)
        for domain, procedure, expected, example, native in (
            ("shader", "materials.md#build-from-the-renderer", "UV ramp",
             "sprite-lit-graphs.md#generate-the-same-shader-three-times", "create_sprite_lit_tint.py"),
            ("vfx", "particles.md#build-from-a-gameplay-event", "tApex",
             "particle-graph-replay.md#create-one-particle-graph", "QinParticleGraphAuthor.Create"),
        ):
            with self.subTest(domain=domain):
                path = f"unity-{domain}-skill/SKILL.md"
                self.assertIn(f"../../{path})", hub)
                menu = read_topic(domain, "#choose-an-operation")
                for suffix, needle in (("effect-cases.md#select-a-case-for-each-job", selection),
                                       (procedure, expected), (example, native)):
                    links = [link for link in re.findall(r"\]\(([^)]+)\)", menu) if link.endswith(suffix)]
                    self.assertTrue(links, suffix)
                    self.assertIn(needle, read_topic(domain, links[0]))
                self.assertIn("standalone project", menu)
                self.assertIn("effect-cases.md#extend-the-right-casebook", menu)

    def test_spell_generation_and_recovery_are_available_after_install(self):
        self.assertIn("Generate playable spells",
                      read_topic("code", "references/global-skill-routing.md#choose-by-task"))
        self.assertIn("isolate playback stutter",
                      read_topic("code", "references/global-skill-routing.md#choose-by-task"))
        for owner in ("effects", "shader", "vfx"):
            menu = read_topic(owner, "#choose-an-operation")
            self.assertIn("spell-lab.md#verify-timing-and-repeatability", menu)
            self.assertIn("spell-lab.md#compare-player-load-and-shader-alternatives", menu)
        stress = read_topic("effects", "references/spell-lab.md#compare-player-load-and-shader-alternatives")
        for phrase in ("profile_spell_player.py", "SpellMeter.mm", "30 visible", "--mixed", "--startup"):
            self.assertIn(phrase, stress)
        self.assertIn("--baseline", read_topic("effects", "references/spell-lab.md#verify-timing-and-repeatability"))
        for domain in ("effects", "vfx"):
            menu = read_topic(domain, "#choose-an-operation")
            for slug, evidence in (("generate-three-playable-spells", "replay_spells.py"),
                                   ("verify-independent-creation-and-recovery", "29 held-out")):
                link, = [s for s in re.findall(r"\]\(([^)]+)\)", menu)
                         if s.endswith("spell-lab.md#" + slug)]
                self.assertIn(evidence, read_topic(domain, link))
        folder = PACK / "unity-effects-skill"
        for filename in ("SpellCapture.cs", "SpellPacing.cs", "SpellDriver.cs", "spell_pacing.py",
                         "SpellExport.cs", "replay_spells.py", "spell_graph.py",
                         "fit_tide.py", "spell_study.py", "verify_spells.py", "profile_spell_player.py",
                         "spell-load/SpellLoad.cs", "spell-load/SpellLoadBuild.cs", "spell-load/SpellSweep.cs",
                         "spell-load/SpellMeter.mm", "spell-load/SpellLattice.cs", "spell-load/variants.py",
                         "spell-load/results.py"):
            self.assertTrue((folder / "scripts" / filename).is_file())
        self.assertIn("IEnumerator EntryPoint()", (folder / "scripts/SpellCapture.cs").read_text())
        self.assertIn('unity(work,"entry")', (folder / "scripts/replay_spells.py").read_text())
        for filename in ("Tide.cs", "Ward.cs", "Gate.cs", "SpellGallery.cs", "SpellLab.tss",
                         "SpellCast.cs", "SpellMesh.cs", "SpellStage.cs", "SpellSurface.hlsl"):
            self.assertTrue((folder / "assets" / "SpellLab" / filename).is_file())

    def test_ui_motion_gallery_in_installed_pack(self):
        hub = read_topic("code", "references/global-skill-routing.md#choose-by-task")
        self.assertIn("mana orb or charge gauge", hub)
        menu = read_topic("ui", "#choose-an-operation")
        for slug, keyword in (("choose-a-control-effect", "Mana"), ("bind-a-motion-tile", "MotionTile"),
                              ("replay-the-ui-motion-gallery", "MotionExport.cs")):
            path = "references/ui-motion.md#" + slug
            self.assertIn(path, menu)
            self.assertIn(keyword, read_topic("ui", path))
        folder = PACK / "unity-ui-skill"
        for src in ("MotionExport.cs", "MotionTest.cs", "replay_ui_motion.py"):
            self.assertTrue((folder / "scripts" / src).is_file())
        effects = folder / "assets/UIMotion/Resources/MotionLab"
        self.assertEqual((effects / "Motion.shader").read_text().count("#pragma fragment"), 9)
        for group in ("Touch", "Rewards", "Meters"):
            self.assertTrue((effects / (group + ".cginc")).is_file())

    def test_space_and_ui_effects_are_reachable_in_the_installed_pack(self):
        hub = read_topic("code", "references/global-skill-routing.md#choose-by-task")
        self.assertIn("2D layer order", hub)
        self.assertIn("cooldown or warning borders", hub)
        for domain in ("effects", "shader", "vfx", "ui"):
            menu = read_topic(domain, "#choose-an-operation")
            links = re.findall(r"\]\(([^)]+)\)", menu)
            route = next(s for s in links if s.endswith("effect-space.md#choose-the-effect-space"))
            guide = read_topic(domain, route)
            for host in ("2D world", "3D world", "UI"):
                self.assertIn(host, guide)
        for domain, suffix, landmark in (
            ("ui", "frame-effects.md#attach-a-frame-to-a-control", "RawImage"),
            ("ui", "frame-effects.md#choose-a-ui-response", "Cooldown"),
            ("vfx", "natural-motion.md#drive-a-ui-border", "Frozen"),
            ("shader", "materials.md#shade-a-ui-frame", "perimeter"),
            ("effects", "effect-space.md#compare-one-orbit-in-both-spaces", "Hide Orbits"),
        ):
            menu = read_topic(domain, "#choose-an-operation")
            target = next(s for s in re.findall(r"\]\(([^)]+)\)", menu) if s.endswith(suffix))
            self.assertIn(landmark, read_topic(domain, target))
        guide = read_topic("ui", "references/frame-effects.md#replay-the-frame-gallery")
        for name in ("replay_frames.py", "CanvasFrameTest.cs", "WorldTest.cs", "verify_frames.py"):
            self.assertIn(name, guide)
            self.assertTrue((PACK / "unity-ui-skill" / "scripts" / name).is_file())

    def test_motion_routes_reach_physics_layer_controls_and_native_replay(self):
        for domain in ("vfx", "effects"):
            menu = read_topic(domain, "#choose-an-operation")
            for anchor, terms in (
                ("choose-the-driver-before-building", ("Fluid", "Gravity-free", "Feather", "Lightning")),
                ("build-and-merge-in-stages", ("Distribution", "Secondary motion", "Surface and light")),
                ("recover-motion-from-video", ("presentation timestamps", "compare_fountain.py")),
                ("replay-five-motion-examples", ("replay_motion.py", "Control", "Seed")),
            ):
                links = {s for s in re.findall(r"\]\(([^)]+)\)", menu) if s.endswith("natural-motion.md#" + anchor)}
                self.assertEqual(len(links), 1, (domain, anchor, links))
                target, = links
                section = read_topic(domain, target)
                for term in terms:
                    self.assertIn(term, section)
        for domain, page in (("vfx", "particles.md#build-from-a-gameplay-event"),
                             ("effects", "staged-effects.md#decompose-every-visible-object")):
            page = read_topic(domain, "references/" + page)
            self.assertIn("natural-motion.md#enforce-nonlinear-motion-throughout", page)
        motion = read_topic("vfx", "references/natural-motion.md#enforce-nonlinear-motion-throughout")
        self.assertIn("scale on each axis", motion)
        self.assertIn("equal-time samples", motion)

    def test_legacy_effect_headings_lead_to_the_specialist_procedures(self):
        for page, heading, domain, needle in (
            ("graph-and-shader", "design-one-vfx-graph", "vfx", "rate × lifetime"),
            ("graph-and-shader", "translate-the-executing-source", "vfx", "subemission"),
            ("graph-and-shader", "author-a-3d-mesh-material", "shader", "tangent-space"),
            ("rendering-and-verification", "share-rendering-calculations", "shader", "Custom Function"),
        ):
            with self.subTest(heading=heading):
                section = read_topic("effects", f"references/{page}.md#{heading}")
                link, = re.findall(r"\]\(([^)]+)\)", section)
                self.assertIn(f"/unity-{domain}-skill/references/", link)
                self.assertIn(needle, read_topic("effects", "references/" + link))

    def test_effect_motion_menu_reaches_design_graph_and_native_control(self):
        menu = read_topic("effects", "#choose-an-operation")
        row = next(line for line in menu.splitlines() if "appears frozen" in line)
        design, graph, replay = [read_topic("effects", link) for link in re.findall(r"\]\(([^)]+)\)", row)]
        self.assertIn("thorax", design)
        self.assertIn("Custom Function", graph)
        self.assertIn("Master Stack", graph)
        self.assertIn("frozen-object control", replay)
        self.assertIn("trackable motion in the wrong direction", replay)
        self.assertIn("coverage over the full cast before encoding", replay)
        self.assertIn("stationary fading shape", replay)

    def test_effect_case_reproduction_routes_to_rebuild_and_native_replay(self):
        menu = read_topic("effects", "#choose-an-operation")
        row = next(line for line in menu.splitlines() if "audit a set of examples" in line)
        rebuild, replay = [read_topic("effects", link) for link in re.findall(r"\]\(([^)]+)\)", row)]
        self.assertIn("generator inputs", rebuild)
        self.assertIn("prior outputs and their import caches absent", rebuild)
        self.assertIn("repetition count in the brief", rebuild)
        self.assertIn("per effect and creation", rebuild)
        examples = next(line for line in menu.splitlines() if "three-creation replay" in line)
        reference = re.search(r"\]\(([^)]+)\)", examples).group(1)
        creation = read_topic("effects", reference)
        self.assertIn("replay_particle_graphs.py", creation)
        self.assertIn("particle_graph_checks.py", creation)
        self.assertIn("escaped newlines before `#include`", rebuild)
        self.assertIn("controller types stored inline", rebuild)
        self.assertIn("reimport Shader Graphs before their VFX Graph consumers", rebuild)
        self.assertIn("seed", replay.lower())
