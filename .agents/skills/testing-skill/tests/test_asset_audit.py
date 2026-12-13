"""Exercise the public asset review commands against disposable Unity source trees."""

import csv
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
SCRIPTS = ROOT / "unity-game-assets-list-skill/scripts"
sys.path.insert(0, str(SCRIPTS))
import audit_assets as audit
import asset_routes
import player_assets
from hidden_process import hidden_process_options

LEAF = "Assets/Old.png"
ART = "Assets/Resources/Preview.png"
SHADER = "Assets/Beam.shader"
FX = "Assets/Beam.prefab"
SKILL = "Assets/Orb.png"
SCENE = "Assets/Start.unity"


class AssetAuditTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.project = self.root / "Game"
        for name in ("Assets/Resources", "Assets/Diagnostics", "ProjectSettings", "Packages"):
            (self.project / name).mkdir(parents=True)
        self.guid = {}
        for i, name in enumerate([LEAF, ART, SKILL, SHADER, FX, SCENE], 1):
            self.guid[name] = f"{i:032x}"
            path = self.project / name
            Path(str(path) + ".meta").write_text(f"guid: {self.guid[name]}\n")
            if name.endswith(".png"):
                image = Image.new("RGBA", (64, 32), (231, 74, 0, 0))
                image.putpixel((7, 4), (255, 255, 255, 255))
                image.save(path)
            else:
                path.write_text("guid: " + self.guid[SHADER] if name == FX else "source")
        self.write("Game/Assets/Rules.json", {"classes": [{"key": 4, "skill": [91]}],
                                            "skills": [{"key": 91, "fx": 8, "icon": SKILL}]})
        self.git("init", "-q")
        self.commit()
        self.inventory = dict(schema="unity-player-assets/1", target="Android", profile="test",
                              editorVersion="6000", capturedAt="test", issues=[], sizeBasis="source-file",
                              scenes=[SCENE], sceneGuids=[self.guid[SCENE]], addressableScenes=[],
                              sourceChangedDuringCapture=False, assets=[self.packed(SCENE, "scene"), self.packed(ART)])
        self.probe = dict(schema="unity-asset-probe/1", target="Android", version="6000", project=str(self.project),
                          fullGraph=True, rows=[dict(path=p, guid=g, incoming=[], observations=[]) for p, g in self.guid.items()])
        self.routes = dict(schema="unity-asset-routes/1", unresolved=[], roots=dict(
            live=[], saved=[], remote=[], fallback=[], test=["preview"], authoring=[]),
            tables=[dict(file="Assets/Rules.json", rows="classes", id="key", prefix="class:",
                         links={"skill": "skill:"}, root="live"),
                    dict(file="Assets/Rules.json", rows="skills", id="key", prefix="skill:",
                         links={"fx": "fx:"}, assets=["icon"])],
            nodes=[dict(id="fx:8", assets=[FX], links=["class:4"]), dict(id="preview", assets=[ART, SHADER])],
            reviews=[dict(path=p, guid=g, checks={k: f"Fixture reviewed {k} at revision one" for k in asset_routes.CHECKS})
                     for p, g in self.guid.items()])
        self.refresh()
        self.options = ("--inventory", "inventory.json", "--probe", "probe.json", "--routes", "routes.json")

    def write(self, name, data):
        (self.root / name).write_text(json.dumps(data), encoding="utf-8")

    def packed(self, name, cause="resources"):
        return dict(path=name, bytes=(self.project / name).stat().st_size,
                    includedBy=[cause], sceneIndices=[0] if cause == "scene" else [])

    def refresh(self):
        stamp = player_assets.source_fingerprint(self.project, direct=True)
        self.inventory["sourceInputsFingerprint"] = self.probe["sourceInputsFingerprint"] = stamp
        self.routes["sourceInputsFingerprint"] = stamp
        self.write("inventory.json", self.inventory)
        self.probe["inventorySha256"] = audit.digest(self.root / "inventory.json")
        self.write("probe.json", self.probe)
        self.write("routes.json", self.routes)

    def git(self, *args):
        return audit.git(self.project, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                         "-c", "commit.gpgsign=false", *args)

    def commit(self):
        self.git("add", "Assets")
        self.git("commit", "-qm", "Update disposable inputs")

    def run_cli(self, *args, fails=False):
        result = subprocess.run([sys.executable, "-B", str(SCRIPTS / "audit_assets.py"),
                                 args[0], "--project", str(self.project), *args[1:]], cwd=self.root,
                                text=True, capture_output=True, timeout=30, **hidden_process_options())
        self.assertEqual(result.returncode, 2 if fails else 0, result.stderr or result.stdout)
        return result.stderr if fails else json.loads(result.stdout)

    def scan(self, name, *args):
        self.run_cli("scan", *self.options, "--out", name, *args)
        return audit.unique(audit.read(self.root / name / "audit.json")["rows"])

    def test_matching_groups_and_verified_use(self):
        import texture_review

        (self.project / "Assets/Editor").mkdir()
        copy = self.project / "Assets/Editor/Copy.png"
        with Image.open(self.project / ART) as original:
            original.save(copy, compress_level=0)
        with Path(str(copy) + ".meta").open("w") as stream:
            stream.write("TextureImporter:\n  maxTextureSize: 256\n  platformSettings:\n")
            stream.write("  - serializedVersion: 4\n    buildTarget: DefaultTexturePlatform\n    maxTextureSize: 512\n    overridden: 0\n")
            stream.write("  - serializedVersion: 4\n    buildTarget: Android\n    maxTextureSize: 128\n    overridden: 1\n")
        self.refresh()
        self.scan("group")
        report = audit.read(self.root / "group/audit.json")
        note = dict(path=ART, action="resized", use="Control", zoom="1x", proof="Desktop", peak=[48, 24], native=[64, 32], before=[128, 64, 1200])
        evidence = dict(schema="unity-texture-use/1", sourceInputsFingerprint=report["sourceInputsFingerprint"], rows=[note])
        summary = texture_review.analyze(report, evidence)
        sources = audit.unique(report["rows"])
        editor = sources["Assets/Editor/Copy.png"]["textureReview"]
        self.assertTrue(editor["editor"])
        self.assertEqual((editor["match"], editor["defaultLimit"]), ("pixels", 512))
        self.assertEqual(editor["overrides"], {"Android": 128})
        self.assertEqual(summary["repeatedBytes"], sources[ART]["bytes"] * 2)
        self.assertEqual(sources[ART]["textureReview"]["peak"], [48, 24])
        self.assertEqual(sources[ART]["textureReview"]["group"], editor["group"])
        with self.assertRaisesRegex(ValueError, "stale"):
            texture_review.analyze(report, dict(evidence, sourceInputsFingerprint="old"))
        del note["peak"]
        with self.assertRaisesRegex(ValueError, "peak"):
            texture_review.analyze(report, evidence)

    def test_isolated_import_size_requires_same_serialized_identity(self):
        from review_project import reconcile_serialized_sizes
        isolated = self.root / "Isolated"
        (isolated / "Assets").mkdir(parents=True)
        name = "Assets/Generated.asset"
        for root, data in ((self.project, b"source"), (isolated, b"reserialized")):
            (root / name).write_bytes(data)
            (root / (name + ".meta")).write_text("guid: " + "a" * 32)
        receipt = {"assets": [dict(path=name, bytes=12)]}
        reconcile_serialized_sizes(self.project, isolated, receipt)
        self.assertEqual(receipt["assets"][0]["bytes"], 6)
        self.assertEqual(receipt["isolatedImportBytes"][name], 12)
        (isolated / (name + ".meta")).write_text("guid: " + "b" * 32)
        with self.assertRaisesRegex(ValueError, "does not match"):
            reconcile_serialized_sizes(self.project, isolated, {"assets": [dict(path=name, bytes=12)]})

    def test_inline_styles_and_dynamic_keys_are_distinct_evidence(self):
        (self.project / "Assets/UI").mkdir()
        markup = "Assets/UI/Profile.uxml"
        (self.project / markup).write_text(
            """<ui:Image style="background-image: url('../Resources/Preview.png');" />""")
        script = "Assets/Loader.cs"
        (self.project / script).write_text('Load("caption-" + name); Load("Assets/" + root);')
        caption = "Assets/UI/caption-title.png"
        selected = {caption, ART, LEAF}
        _, incoming, hints = asset_routes.source_graph(self.project, list(audit.sources(self.project)), selected)
        self.assertIn(markup, incoming[ART])
        self.assertIn(script, hints[caption])
        self.assertFalse(incoming[caption])
        self.assertNotIn(script, hints[LEAF])

    def test_live_scene_removes_missing_identity_and_refreshes_replacements(self):
        from live_gallery import Gallery
        from player_gallery import render_page
        review = self.project / "Cache/temp-gallery/review"
        review.mkdir(parents=True)
        file = self.project / ART
        meta = Path(str(file) + ".meta")
        self.write(review / "audit.json", dict(project=str(self.project), playerStatus="current",
                                                rows=[dict(path=ART, guid=self.guid[ART])]))
        item = dict(path=ART, bytes=file.stat().st_size, type="Texture2D", sceneIndices=[0])
        render_page(review / "index.html", dict(sceneOnly=True, standalone=True, assets=[item],
                                                scenes=[SCENE], issues=[]))
        gallery = Gallery(self.project, review, "Start")

        def assets():
            gallery.refresh()
            return json.loads(gallery.page.split(b'id="data">')[1].split(b'</script>')[0])["assets"]

        self.assertEqual(assets(), [item])
        initial = gallery.revision
        file.unlink()
        self.assertFalse(assets())
        self.assertNotEqual(initial, gallery.revision)
        file.write_bytes((self.project / LEAF).read_bytes())
        self.assertIn("preview", assets()[0])
        meta.write_text("guid: " + "f" * 32)
        self.assertFalse(assets())
        self.assertIn(b'fetch("revision"', gallery.page)

    def test_review_binds_all_three_outputs_to_the_game_cache(self):
        (self.project / "ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.0.0f1")
        command = [sys.executable, "-B", str(SCRIPTS / "review_project.py"), "--project", str(self.project),
                   "--language", "zh", "--title", "Game </script>", "--edge", "64"]
        # Exercise the standalone install even on a host with a personal Workflow installation.
        options = dict(cwd=self.root, env=dict(os.environ, HOME=str(self.root), USERPROFILE=str(self.root)), timeout=30, text=True, capture_output=True, **hidden_process_options())
        denied = subprocess.run(command, **options)
        self.assertEqual(denied.returncode, 2, denied.stderr)
        self.assertFalse((self.project / "Cache").exists())
        (self.project / ".gitignore").write_text("/Cache/\n")
        before = player_assets.source_fingerprint(self.project, direct=True)
        first = json.loads(subprocess.run(command, check=True, **options).stdout)
        page = Path(first["index"])
        self.assertEqual(page.parents[2], self.project / "Cache")
        self.assertTrue(page.parents[1].name.startswith("temp-"))
        self.assertEqual({p.name for p in page.parent.iterdir()}, {"index.html", "assets.csv", "audit.json"})
        raw = page.read_text(encoding="utf-8")
        view = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', raw)[1])
        self.assertEqual((view["title"], view["locale"], view["scenes"]), ("Game </script>", "zh", []))
        self.assertNotIn(str(self.project), raw)
        self.assertTrue(view["sceneOnly"])
        self.assertEqual(view["assets"], [])
        self.assertEqual(first["previews"], 0)
        self.assertNotIn("audit", view)
        report = audit.read(page.parent / "audit.json")
        rows = audit.unique(report["rows"])
        self.assertEqual((rows[ART]["image"]["width"], rows[ART]["image"]["height"]), (64, 32))
        self.assertIn("long-edge", rows[ART]["flags"])
        self.assertIn(LEAF, rows)
        self.assertFalse(any(name.endswith(".meta") for name in rows))
        with (page.parent / "assets.csv").open(encoding="utf-8-sig", newline="") as stream:
            self.assertEqual({r["path"] for r in csv.DictReader(stream)}, set(rows))
        self.assertEqual(report["bytes"], sum(r["bytes"] for r in rows.values()))
        self.assertEqual(player_assets.source_fingerprint(self.project, direct=True), before)
        (self.project / "Assets/Added.txt").write_text("new")
        fresh = json.loads(subprocess.run(command, check=True, **options).stdout)
        self.assertNotEqual(first["index"], fresh["index"])
        self.assertEqual(fresh["count"], first["count"] + 1)
        self.assertEqual(page.read_text(encoding="utf-8"), raw)

    def test_review_resolves_only_the_registered_current_player_gallery(self):
        (self.project / ".gitignore").write_text("/Cache/\n")
        (self.project / "ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.0.0f1")
        self.refresh()
        for row, kind in zip(self.inventory["assets"], ("SceneAsset", "Texture2D")):
            row.update(type=kind, sceneIndices=[0])
        owner = self.root / "YoFaAssets"
        (owner / "website/package-size").mkdir(parents=True)
        registry = "YoFaAssets/website/project-links.json"
        self.write(registry, {"game-systems-example": {"projectPath": "../Game"}})
        self.write("YoFaAssets/website/package-size/sources.json", {"inventoryTargets": {"example": "Android"}})
        receipt = owner / "Cache/remote-yofa-assets-site/player-assets/example/inventory.json"
        receipt.parent.mkdir(parents=True)
        self.write(receipt, self.inventory)
        command = [sys.executable, "-B", str(SCRIPTS / "review_project.py"), "--project", str(self.project)]

        def review(*args):
            return subprocess.run(command + list(args), cwd=self.root, timeout=30, text=True, capture_output=True,
                                  env=dict(os.environ, HOME=str(self.root), USERPROFILE=str(self.root)),
                                  **hidden_process_options())

        result = review()
        self.assertEqual(result.returncode, 0, result.stderr)
        summary = json.loads(result.stdout)
        page = Path(summary["index"])
        text = page.read_text()
        view = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', text)[1])
        self.assertEqual((view["projectId"], view["target"], view["sceneGuids"]), ("example", "Android", [self.guid[SCENE]]))
        self.assertEqual(summary["playerBytes"], sum(row["bytes"] for row in self.inventory["assets"]))
        player = audit.unique(view["assets"])
        self.assertTrue(view["sceneOnly"])
        self.assertEqual(set(player), {ART, SCENE})
        self.assertEqual(summary["previews"], 1)
        self.assertNotIn("audit", view)
        self.assertNotIn("flags", player[ART])
        self.assertNotIn("review", player[ART])
        self.assertEqual(player[ART]["dimensions"], [64, 32])
        self.assertTrue(player[ART]["preview"].startswith("data:image/webp;base64,"))
        for unwanted in (LEAF, "extraSources", "review-tools", "optgroup", "choices.push", "function createProjectBrowser"):
            self.assertNotIn(unwanted, text)
        report = audit.read(page.parent / "audit.json")
        rows = audit.unique(report["rows"])
        self.assertEqual(rows[ART]["textureReview"]["group"], rows[LEAF]["textureReview"]["group"])
        self.assertEqual(rows[ART]["sceneIndices"], [0])
        self.assertEqual(report["player"]["bytes"], summary["playerBytes"])
        # Shared images belong once in each referencing scene. Unassigned images stay off the page.
        other = "Assets/Other.unity"
        multi = dict(self.inventory, addressableScenes=[other], sceneGuids=[self.guid[SCENE], "a" * 32],
                     assets=[self.inventory["assets"][0], dict(self.inventory["assets"][1], sceneIndices=[0, 1]),
                             dict(self.packed(LEAF), type="Texture2D")])
        self.write(receipt, multi)
        evidence = {"schema": "unity-texture-use/1", "sourceInputsFingerprint": report["sourceInputsFingerprint"],
                    "rows": [dict(path=ART, action="preserve", use="Modal", zoom="Full display", proof="Scene inspection")]}
        self.write("usage.json", evidence)
        shared = json.loads(review("--usage", "usage.json", "--language", "zh").stdout)
        html = Path(shared["index"]).read_text(encoding="utf-8")
        gallery = json.loads(re.search(r'id="data">(.*?)</script>', html)[1])
        self.assertEqual(gallery["scenes"] + gallery["addressableScenes"], [SCENE, other])
        self.assertEqual(set(audit.unique(gallery["assets"])), {ART, SCENE})
        self.assertEqual(audit.unique(gallery["assets"])[ART]["sceneIndices"], [0, 1])
        self.assertEqual(shared["textures"]["reviewed"], 1)
        self.assertEqual(shared["previews"], 1)
        for unwanted in (LEAF, "Scene inspection", "Project review", "All build inputs", "review-tools"):
            self.assertNotIn(unwanted, html)
        changed = dict(self.inventory["assets"][1], bytes=999)
        self.write(receipt, dict(self.inventory, assets=[self.inventory["assets"][0], changed]))
        isolated = json.loads(review("--inventory", str(receipt)).stdout)
        separate = audit.read(Path(isolated["output"]) / "audit.json")
        self.assertEqual(audit.unique(separate["rows"])[ART]["packedBy"], [])
        self.assertEqual(separate["bytes"], report["bytes"])
        self.assertEqual(isolated["playerBytes"], self.inventory["assets"][0]["bytes"] + 999)
        self.write(receipt, dict(self.inventory, target="iOS"))
        self.assertEqual(json.loads(review().stdout)["playerStatus"], "unavailable")
        self.write(receipt, self.inventory)
        (self.project / "Assets/Changed.txt").write_text("new revision")
        stale = json.loads(review("--yofa-root", str(owner)).stdout)
        self.assertEqual(stale["playerStatus"], "unavailable")
        self.assertIsNone(stale["playerBytes"])
        self.assertEqual(stale["previews"], 0)
        self.assertNotIn("player", audit.read(Path(stale["output"]) / "audit.json"))
        self.assertEqual(review("--inventory", str(receipt)).returncode, 2)
        self.write(registry, {"game-systems-example": {"projectPath": "../Other"}})
        self.assertEqual(review("--yofa-root", str(owner)).returncode, 2)

    def test_asset_sizes_reasons_and_quick_scene_scope(self):
        self.run_cli("scan", "--inventory", "inventory.json", "--scene-id", self.guid[SCENE], "--quick", "--out", "fast")
        self.assertEqual(audit.read(self.root / "fast/audit.json")["count"], 1)
        self.write("expected.json", [dict(path=SKILL, ppu=1000, sourcePixels=[12, 12], maxDisplayPixels=[8, 4])])
        self.probe["rows"][2].update(width=16, height=8, effectivePPU=100, sprites=1)
        self.refresh()
        row = self.scan("deep", "--edge", "64", "--max-bytes", "1", "--spec", "expected.json")[SKILL]
        self.assertEqual(row["decision"], "keep")
        self.assertEqual(row["image"]["hiddenColorPixels"], 2047)
        self.assertEqual(row["image"]["alpha16Bounds"], [7, 4, 8, 5])
        self.assertTrue({"long-edge", "large-file", "import-resized", "hidden-rgb", "mostly-transparent",
                         "wrong-ppu", "wrong-source-size", "check-oversampling"}.issubset(row["flags"]))
        with (self.root / "deep/assets.csv").open(encoding="utf-8-sig") as stream:
            record = next(x for x in csv.DictReader(stream) if x["path"] == SKILL)
        self.assertEqual(int(record["bytes"]), (self.project / SKILL).stat().st_size)

    def test_hidden_skill_cycle_and_shared_test_shader(self):
        rows = self.scan("result")
        self.assertEqual(rows[SHADER]["routes"]["live"], ["class:4", "skill:91", "fx:8", FX, SHADER])
        self.assertIn("test", rows[SHADER]["routes"])
        self.assertEqual(rows[SHADER]["decision"], "keep")
        self.assertEqual(rows[ART]["decision"], "exclude")
        self.assertEqual(rows[LEAF]["decision"], "retire")
        self.run_cli("retire", *self.options, "--path", SKILL, "--apply", fails=True)
        self.assertTrue((self.project / SKILL).is_file())

    def test_any_persistent_or_fallback_route_wins(self):
        for kind in ("saved", "remote", "fallback", "authoring"):
            self.routes["roots"][kind] = ["secret"]
            self.routes["nodes"].append(dict(id="secret", assets=[LEAF]))
            self.refresh()
            self.assertEqual(self.scan(kind)[LEAF]["decision"], "keep")
            self.routes["roots"][kind] = []
            self.routes["nodes"].pop()

    def test_gaps_partial_graph_or_missing_checks_block_retirement(self):
        self.routes["roots"]["remote"] = ["event:404"]
        self.refresh()
        self.assertEqual(self.scan("gap")[LEAF]["decision"], "review")
        self.routes["roots"]["remote"] = []
        self.probe["fullGraph"] = False
        self.refresh()
        self.assertEqual(self.scan("partial")[LEAF]["decision"], "review")
        self.probe["fullGraph"] = True
        self.routes["reviews"][0]["checks"]["savesAndRemote"] = "<migration and catalog revisions checked>"
        self.refresh()
        self.assertEqual(self.scan("placeholders")[LEAF]["decision"], "review")
        self.routes["reviews"][0]["checks"].pop("savesAndRemote")
        self.refresh()
        self.assertEqual(self.scan("incomplete")[LEAF]["decision"], "review")
        self.run_cli("retire", *self.options, "--path", LEAF, "--apply", fails=True)

    def test_test_only_shader_exclude_by_root_and_preserve(self):
        self.routes["tables"] = []
        self.routes["nodes"] = [dict(id="preview", assets=[FX])]
        self.inventory["assets"].append(self.packed(SHADER, "local-addressables"))
        self.refresh()
        self.assertEqual(self.scan("test-only")[SHADER]["decision"], "exclude")
        self.run_cli("retire", *self.options, "--path", SHADER, "--apply", fails=True)
        self.run_cli("exclude", *self.options, "--path", SHADER, "--to", "Assets/Diagnostics/Beam.shader",
                     "--apply", fails=True)
        self.assertTrue((self.project / SHADER).exists())

    def test_runtime_binding_direct_dependency_or_literal_veto(self):
        self.probe["rows"][0]["observations"] = [dict(width=0, height=0, kind="material-slot")]
        self.refresh()
        self.assertEqual(self.scan("seen")[LEAF]["decision"], "keep")
        self.probe["rows"][0].update(observations=[], incoming=[SCENE])
        self.refresh()
        self.assertEqual(self.scan("linked")[LEAF]["decision"], "review")
        self.probe["rows"][0]["incoming"] = []
        (self.project / "Assets/Load.cs").write_text('Load("atlas/Old");')
        self.refresh()
        self.assertEqual(self.scan("literal")[LEAF]["literalHints"], ["Assets/Load.cs"])

    def test_wrong_profile_snapshot_or_tampered_inventory(self):
        self.probe["target"] = "StandaloneOSX"
        self.refresh()
        self.run_cli("scan", *self.options, "--out", "wrong", fails=True)
        self.probe["target"] = "Android"
        self.refresh()
        self.inventory["assets"].pop()
        self.write("inventory.json", self.inventory)
        self.assertEqual(self.scan("altered")[LEAF]["decision"], "review")
        (self.project / LEAF).write_bytes(b"changed after the scan")
        self.run_cli("retire", *self.options, "--path", LEAF, "--apply", fails=True)
        self.assertTrue((self.project / LEAF).exists())

    def test_dirty_git_and_paths_block_mutation(self):
        self.run_cli("retire", *self.options, "--path", "Assets/../Old.png", "--apply", fails=True)
        self.run_cli("retire", *self.options, "--path", ART, "--apply", fails=True)
        (self.project / "Assets/Changed.txt").write_text("pending")
        self.refresh()
        self.run_cli("retire", *self.options, "--path", LEAF, "--apply", fails=True)
        self.assertTrue((self.project / LEAF).is_file())

    def test_retire_dry_run_then_disk_and_guid_verification(self):
        self.scan("before")
        params = ("retire", *self.options, "--path", LEAF)
        self.assertTrue(self.run_cli(*params)["dryRun"])
        self.assertTrue((self.project / LEAF).is_file())
        self.run_cli(*params, "--apply")
        self.assertFalse((self.project / LEAF).exists())
        self.assertFalse((self.project / (LEAF + ".meta")).exists())
        self.refresh()
        result = self.run_cli("verify", "--path", LEAF, "--before", "before/audit.json", "--inventory", "inventory.json")
        self.assertEqual(result["verified"], "retired")

    def test_preserve_guid_while_disconnect_requires_new_inventory(self):
        dest = "Assets/Diagnostics/Preview.png"
        self.routes["reviews"][1]["checks"]["moveTo"] = dest
        self.refresh()
        self.scan("before")
        self.run_cli("exclude", *self.options, "--path", ART, "--to", dest, "--apply")
        params = ("verify", "--path", ART, "--to", dest, "--before", "before/audit.json", "--inventory", "inventory.json")
        self.run_cli(*params, fails=True)
        self.inventory["assets"][1] = self.packed(dest)
        self.refresh()
        self.run_cli(*params, fails=True)
        self.inventory["assets"].pop()
        self.refresh()
        self.assertEqual(self.run_cli(*params)["verified"], "excluded")
        (self.project / dest).write_bytes(b"changed")
        self.refresh()
        self.run_cli(*params, fails=True)

    def test_pair_failure_restores_original_from_git(self):
        from types import SimpleNamespace
        orig = Path.unlink
        def fail_second(path):
            if path == self.project / (LEAF + ".meta"):
                raise OSError("second unlink failed")
            return orig(path)
        self.scan("rollback")
        before = audit.read(self.root / "rollback/audit.json")
        before["rows"] = [audit.unique(before["rows"])[LEAF]]
        with patch.object(Path, "unlink", fail_second), self.assertRaises(OSError):
            audit.change(SimpleNamespace(operation="retire", apply=True), before)
        self.assertEqual(self.git("status", "--porcelain", "--", "Assets"), b"")
