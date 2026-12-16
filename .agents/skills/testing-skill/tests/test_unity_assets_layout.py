"""Exercise the packaged Unity Assets checker in disposable projects."""

import hashlib
import importlib.util
import json
import subprocess
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[4]
SKILL = PROJECT / "plugins/qin-unity-skills/skills/unity-assets-skill"
CHECKER = SKILL / "scripts/check_unity_assets_layout.py"
SPEC = importlib.util.spec_from_file_location("unity_assets_layout", CHECKER)
LAYOUT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LAYOUT)


class UnityAssetsLayoutTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="layout-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "game"
        (self.root / "ProjectSettings").mkdir(parents=True)
        (self.root / "ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.6.0f1\n")
        for name in LAYOUT.BUSINESS_ROOTS:
            (self.root / "Assets" / name).mkdir(parents=True)

    def asset(self, relative, guid="0123456789abcdef0123456789abcdef"):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"original asset bytes\x00\xff")
        Path(str(path) + ".meta").write_text(f"fileFormatVersion: 2\nguid: {guid}\n")
        return path

    def test_guid_preserving_owner_migration_removes_real_violation(self):
        font = self.asset("Assets/Fonts/原字体.ttf")
        before = {path.name: path.read_bytes() for path in (font, Path(str(font) + ".meta"))}
        self.assertEqual(LAYOUT.audit_layout(self.root, strict_layout=True)["status"], "failed")
        destination = self.root / "Assets/Plugins/Fonts/OriginalFamily"
        destination.mkdir(parents=True)
        shutil.move(str(font), destination)
        shutil.move(str(font) + ".meta", destination)
        font.parent.rmdir()
        after = LAYOUT.audit_layout(self.root, strict_layout=True)
        self.assertEqual(after["status"], "passed")
        self.assertEqual(after["uniqueGuids"], 1)
        self.assertEqual(before, {path.name: path.read_bytes() for path in destination.iterdir()})

    def test_duplicate_guid_and_root_settings_are_rejected(self):
        self.asset("Assets/Settings/InputControl/Input.asset")
        self.asset("Assets/Prefabs/Other/Duplicate.prefab")
        self.asset("Assets/DefaultVolumeProfile.asset", "fedcba9876543210fedcba9876543210")
        codes = {item["code"] for item in LAYOUT.audit_layout(self.root, strict_layout=True)["violations"]}
        self.assertEqual(codes, {"root-asset", "duplicate-guid"})

    def test_fixture_support_and_guarded_test_code_move_with_guid_into_editor(self):
        paths = {
            "Assets/Scenes/AI/Managers/Support/Environment.cs": "public class Environment {}\n",
            "Assets/Scripts/Story/ReplaySampler.cs": "// Test observer\n#if UNITY_EDITOR\nusing UnityEngine;\npublic class ReplaySampler : MonoBehaviour {}\n#endif\n",
            "Assets/Prefabs/Example/BehaviorTests.cs": "using NUnit.Framework;\n[TestFixture] public class BehaviorTests {}\n",
        }
        for index, (relative, source) in enumerate(paths.items()):
            path = self.asset(relative, f"{index + 1:032x}")
            path.write_text(source, encoding="utf-8")
        before = {relative: (self.root / relative).read_bytes() for relative in paths}
        result = LAYOUT.audit_layout(self.root, strict_layout=True)
        self.assertEqual({item["path"] for item in result["violations"]}, set(paths))
        self.assertEqual({item["code"] for item in result["violations"]}, {"test-code-outside-editor"})
        destination = self.root / "Assets/Editor/Tools/ManagerTests"
        destination.mkdir(parents=True)
        for relative in paths:
            path = self.root / relative
            metadata = Path(str(path) + ".meta").read_bytes()
            shutil.move(str(path), destination)
            shutil.move(str(path) + ".meta", destination)
            self.assertEqual((destination / path.name).read_bytes(), before[relative])
            self.assertEqual(Path(str(destination / path.name) + ".meta").read_bytes(), metadata)
        self.assertEqual(LAYOUT.audit_layout(self.root)["status"], "passed")

    def test_runtime_editor_hooks_and_test_named_gameplay_are_not_misclassified(self):
        source = '// using NUnit.Framework;\npublic class ColliderTestBallController {\n#if UNITY_EDITOR\n public void Inspect() {}\n#endif\n}\n'
        path = self.asset("Assets/Prefabs/Spells/ColliderTestBall/ColliderTestBallController.cs")
        path.write_text(source, encoding="utf-8")
        self.assertEqual(LAYOUT.audit_layout(self.root)["status"], "passed")
        self.assertIsNone(LAYOUT.test_code_reason('#if UNITY_EDITOR\nclass Authoring {}\n#else\nclass Runtime {}\n#endif', Path('Assets/Scripts/Feature.cs')))

    def test_declared_demo_owner_rejects_unguarded_drivers_and_models(self):
        driver = self.asset("Assets/Prefabs/InventoryDemo/Runtime/DemoController.cs")
        driver.write_text("public class DemoController {}\n")
        owner = Path("Assets/Prefabs/InventoryDemo")
        result = LAYOUT.audit_layout(self.root, (owner,))
        self.assertEqual([entry["code"] for entry in result["violations"]], ["test-code-outside-editor"])
        destination = self.root / owner / "Editor"
        destination.mkdir()
        shutil.move(str(driver), destination)
        shutil.move(str(driver) + ".meta", destination)
        self.assertEqual(LAYOUT.audit_layout(self.root, (owner,))["status"], "passed")
        outside = self.root.parent / "not-this-game"
        outside.mkdir()
        with self.assertRaises(ValueError):
            LAYOUT.audit_layout(self.root, (outside,))

    def test_native_and_package_resources_are_kept_read_only(self):
        self.asset("Assets/Plugins/TextMesh Pro/Resources/TMP Settings.asset")
        (self.root / "Assets/SceneDependencyCache").mkdir()
        (self.root / "Assets/SceneDependencyCache/generated.meta").write_text("native transient cache\n")
        (self.root / "Assets/StreamingAssets").mkdir()
        (self.root / "Assets/StreamingAssets/source.bin").write_bytes(b"fixed-loader")
        before = {str(path.relative_to(self.root)): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        result = LAYOUT.audit_layout(self.root)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["nativeRoots"], ["SceneDependencyCache", "StreamingAssets"])
        self.assertEqual(result["metadataCount"], 1)
        after = {str(path.relative_to(self.root)): path.read_bytes() for path in self.root.rglob("*") if path.is_file()}
        self.assertEqual(before, after)

    def test_symlink_is_not_followed_into_another_tree(self):
        outside = self.root.parent / "unrequested"
        outside.mkdir()
        (outside / "unreadable.meta").write_bytes(b"\xff\xfe")
        link = self.root / "Assets/Plugins/External"
        try:
            link.symlink_to(outside, target_is_directory=True)
        except OSError as error:
            self.skipTest(f"Host cannot create a symbolic link: {error}")
        result = LAYOUT.audit_layout(self.root)
        self.assertEqual([item["code"] for item in result["violations"]], ["asset-symbolic-link"])
        self.assertEqual(result["metadataCount"], 0)

    def test_missing_unused_roots_do_not_create_empty_assets(self):
        (self.root / "Assets/SOFiles").rmdir()
        result = LAYOUT.audit_layout(self.root)
        self.assertEqual(result["status"], "passed")
        self.assertEqual(result["missingRoots"], ["SOFiles"])
        self.assertFalse((self.root / "Assets/SOFiles").exists())

    def check_cli(self, expected, *arguments):
        command = [sys.executable, "-B", str(CHECKER), "--project-root", str(self.root), "--json", *arguments]
        result = subprocess.run(command, text=True, encoding="utf-8", capture_output=True, timeout=12)
        self.assertEqual(result.returncode, expected, result.stderr or result.stdout)
        report = json.loads(result.stdout)
        self.assertTrue(report["readOnly"])
        return report

    def test_custom_engine_and_project_rules_are_not_default_failures(self):
        self.asset("Assets/SharedEngine/Runtime/Engine.asset")
        self.asset("Assets/Resources/Sound.asset", "1" * 32)
        self.asset("Assets/csc.rsp", "2" * 32)
        report = self.check_cli(0)
        self.assertEqual([item["code"] for item in report["warnings"]], ["noncanonical-root"])
        self.assertEqual(report["nativeRoots"], ["Resources"])
        self.assertEqual(self.check_cli(1, "--strict-layout")["violations"][0]["path"], "Assets/SharedEngine")
        result = self.check_cli(0, "--strict-layout", "--allow-root", "SharedEngine")
        self.assertEqual(result["warnings"], [])
        self.assertEqual(result["extraRoots"], ["SharedEngine"])
        self.assertEqual(result["metadataCount"], 3)

    def test_scopes_include_metadata_once_without_reading_unselected_contents(self):
        self.asset("Assets/Prefabs/Weather/rain_fx/Rain.prefab")
        self.asset("Assets/Prefabs/Weather/Snow.prefab")
        self.asset("Assets/Scripts/Other.asset", "bad")
        (self.root / "Assets/Prefabs/Weather.meta").write_text("guid: " + "2" * 32)
        skip = self.root / "Assets/Prefabs/Weather/Engine"
        skip.mkdir()
        skip.with_suffix(".meta").write_bytes(b"\xff")
        (skip / "from-engine.meta").write_bytes(b"\xff")
        scopes = ("--scope", "Assets/Prefabs/Weather", "--scope", "Assets/Prefabs/Weather/rain_fx",
                  "--exclude", "Assets/Prefabs/Weather/Engine", "--check-names")
        report = self.check_cli(1, *scopes)
        self.assertEqual(report["metadataCount"], 3)
        self.assertEqual([v["code"] for v in report["violations"]], ["duplicate-guid"])
        self.assertEqual([v["path"] for v in report["warnings"]], ["Assets/Prefabs/Weather/rain_fx"])
        self.assertEqual(report["missingRoots"], [])
        one = self.check_cli(0, "--scope", "Assets/Prefabs/Weather/rain_fx/Rain.prefab")
        self.assertEqual(one["metadataCount"], 1)
        self.assertFalse(one["warnings"])
        invalid = self.check_cli(1, "--scope", "Assets/Scripts")
        self.assertEqual([v["code"] for v in invalid["violations"]], ["invalid-guid"])

    def test_advisory_test_code_and_game_declared_editor_owner(self):
        self.asset("Assets/Prefabs/Demo/Driver.cs").write_text("using NUnit.Framework;")
        result = self.check_cli(0)
        self.assertEqual([v["code"] for v in result["warnings"]], ["test-code-outside-editor"])
        self.check_cli(1, "--test-code-root", "Assets/Prefabs/Demo")
        self.check_cli(0, "--exclude", "Assets/Prefabs/Demo")
        self.check_cli(2, "--scope", "Assets/Prefabs/Demo", "--exclude", "Assets/Prefabs")
        self.check_cli(2, "--scope", "Assets/../ProjectSettings")
        self.check_cli(2, "--scope", "Assets/Absent")
        self.check_cli(2, "--scope", "Assets/prefabs")
        self.check_cli(2, "--exclude", "Assets/prefabs")
        self.check_cli(2, "--test-code-root", str(self.root.parent))
        self.check_cli(2, "--project-root", str(self.root.parent))

    def test_no_links_as_scopes_or_editor_declarations(self):
        link = self.root / "Assets/Shared"
        try:
            link.symlink_to(self.root / "Assets/Scripts", target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        self.check_cli(2, "--scope", "Assets/Shared")
        self.check_cli(2, "--test-code-root", "Assets/Shared")
        self.check_cli(0, "--exclude", "Assets/Shared")

    def test_rules_and_checker_match_the_installed_pack(self):
        self.assertEqual(CHECKER.read_bytes(), (PROJECT / "unity-assets-skill/scripts" / CHECKER.name).read_bytes())
        rules = self.check_cli(0)["rules"]
        self.assertEqual(set(rules), {"SKILL.md", "references/project-folders.md"})
        for relative, digest in rules.items():
            self.assertEqual(digest, hashlib.sha256((SKILL / relative).read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
