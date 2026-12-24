"""Exercise the installed Qin Unity handoff without a network dependency."""

from pathlib import Path
import json
import re
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[4]
PACK = PROJECT / "plugins/qin-unity-skills/skills"
sys.path.insert(0, str(PACK / "unity-code-skill/scripts"))
import companion_checkout as checkout
import optimization_link as link
from read_topic import read_topic


class OptimizationLinkTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.group = self.home / ".agents/skills/qin-unity-skills"
        self.dest = self.group / "Cache/remote-qin-optimization-skill"
        change = patch.object(checkout, "GROUP", self.group)
        change.start()
        self.addCleanup(change.stop)

    def fixture(self, origin=link.REPOSITORY.remote):
        self.dest.mkdir(parents=True)
        checkout.git(self.dest, "init", "-q", "-b", "main")
        checkout.git(self.dest, "remote", "add", "origin", origin)
        for file in ["SKILL.md", "index.html", "site/cases.js", "site/app.js", "requirements.txt",
                     *(domain + "/GUIDE.md" for domain in link.DOMAINS)]:
            target = self.dest / file
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_text("# Test\n\n## Choose an operation\n\nFirst handoff.\n")
        return self.dest

    def test_fixed_location_is_documented_in_all_installed_entries(self):
        self.assertEqual(link.REPOSITORY.destination(), self.dest)
        self.assertEqual(link.REPOSITORY.remote, "https://github.com/qinbatista/qin-optimization-skill.git")
        for domain in link.DOMAINS:
            text = (PACK / domain / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("~/.agents/skills/qin-unity-skills/Cache/remote-qin-optimization-skill/", text)
            self.assertIn("read_topic.py", text)
        self.assertIn("优化网站", read_topic("code", "references/global-skill-routing.md#choose-by-task"))
        self.assertFalse(self.group.exists())

    def test_single_image_intake_and_whole_review_share_the_same_owner(self):
        for domain in link.DOMAINS:
            entry = (PACK / domain / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn("references/image-review.md#work-through-the-whole-game", entry)
            for flag in ("--asset", "--changed", "--check"):
                self.assertIn(flag, entry)
        intake = read_topic("assets", "references/texture-intake.md#select-the-workflow-and-scope")
        menu = read_topic("code", "references/global-skill-routing.md#choose-by-task")
        for flag in ("--asset", "--changed"):
            self.assertIn(flag, intake)
            self.assertIn(flag, menu)
        self.assertIn("极限优化", menu)
        self.assertFalse(self.dest.exists())

    def test_reviews_with_pillow_but_no_numpy_use_the_companion_environment(self):
        root = self.fixture()
        for domain, name in [("performance", "draw_calls.py"),
                             ("procedural-art", "image_review.py"), ("procedural-art", "sweep_effects.py"),
                             ("ui-art-optimization", "compact_ui.py"), ("ui-art-optimization", "audit_ui.py"),
                             ("ui-art-optimization", "replay.py")]:
            path = Path(f"unity-{domain}-skill/scripts") / name
            target = root / path
            target.parent.mkdir(exist_ok=True)
            target.write_text("raise AssertionError('wrong interpreter')")
            with self.subTest(name=name), patch.object(link, "find_spec", side_effect=lambda m: m != "numpy" or None), \
                    patch.object(link, "environment", return_value="managed") as setup, \
                    patch.object(link.subprocess, "call", return_value=0) as call, \
                    patch.object(sys, "argv", ["legacy", "--help"]), self.assertRaises(SystemExit) as result:
                link.dispatch(dict(__file__=str(PACK / path), __name__="__main__"))
            self.assertEqual(result.exception.code, 0)
            setup.assert_called_once_with(root)
            self.assertEqual(call.call_args.args[0], ["managed", "-B", target, "--help"])

    def test_atlas_checker_forwards_samples_to_the_companion(self):
        root = self.fixture()
        path = Path("unity-performance-skill/scripts/atlas_check.py")
        target = root / path
        target.parent.mkdir()
        target.write_text("raise AssertionError('wrong interpreter')")
        args = ["--current", "before", "--candidate", "trial"]
        with patch.object(link, "find_spec", return_value=None), \
                patch.object(link, "environment", return_value="managed") as setup, \
                patch.object(link.subprocess, "call", return_value=0) as call, \
                patch.object(sys, "argv", ["checks", *args]), self.assertRaises(SystemExit) as result:
            link.dispatch(dict(__file__=str(PACK / path), __name__="__main__"))
        self.assertEqual(result.exception.code, 0)
        setup.assert_called_once_with(root)
        self.assertEqual(call.call_args.args[0], ["managed", "-B", target, *args])

    def test_lighting_results_forward_live_project_and_recording(self):
        root = self.fixture()
        path = Path("unity-performance-skill/scripts/lighting_results.py")
        target = root / path
        target.parent.mkdir()
        target.write_text("import sys\nseen = sys.argv[1:]\n")
        args = ["game directory", "game directory/LightingBench/Results"]
        with patch.object(sys, "path", list(sys.path)), patch.object(sys, "argv", ["checks", *args]):
            result = runpy.run_path(str(PACK / path), run_name="__main__")
        self.assertEqual(result["seen"], args)
        guide = read_topic("lighting","references/recording.md#check-the-current-inputs")
        self.assertIn(path.name, guide)

    def test_webgl_network_checks_use_the_live_companion_and_installed_routes(self):
        root = self.fixture()
        path = Path("unity-performance-skill/scripts/webgl_checks.py")
        target = root / path
        target.parent.mkdir()
        target.write_text("import sys\nfrom pathlib import Path\nseen = (Path(__file__), sys.argv[1:])\n")
        with patch.object(sys, "path", list(sys.path)), patch.object(sys, "argv", ["checks", "--suite", "matrix"]):
            result = runpy.run_path(str(PACK / path), run_name="__main__")
        self.assertEqual(result["seen"], (target, ["--suite", "matrix"]))
        performance = (PACK / "unity-performance-skill/SKILL.md").read_text()
        for guide in ("references/webgl-validation.md", "references/platform-delivery.md", path.name):
            self.assertIn(guide, performance)
        self.assertIn("references/webgl-validation.md#match-network-and-cpu-independently",
                      (PACK / "unity-testing-skill/SKILL.md").read_text())

    def test_web_content_launches_with_unitypy_and_forwards_the_matching_baseline(self):
        root = self.fixture()
        path = Path("unity-performance-skill/scripts/web_content.py")
        target = root / path
        target.parent.mkdir()
        target.write_text("raise AssertionError('wrong interpreter')")
        self.assertTrue((PACK / path).is_file())
        args = ["new game.zip", "--before", "current game.zip"]
        with patch.object(link, "find_spec", side_effect=lambda m: m != "UnityPy" or None), \
                patch.object(link, "environment", return_value="managed") as setup, \
                patch.object(link.subprocess, "call", return_value=1) as call, \
                patch.object(sys, "argv", ["legacy", *args]), self.assertRaises(SystemExit) as result:
            link.dispatch(dict(__file__=str(PACK / path), __name__="__main__"))
        self.assertEqual(result.exception.code, 1)
        setup.assert_called_once_with(root)
        self.assertEqual(call.call_args.args[0], ["managed", "-B", target, *args])

    def test_first_operation_clones_once_then_reads_current_checkout(self):
        real = checkout.git
        clones = []

        def local(root, *args):
            if args[0] != "clone":
                return real(root, *args)
            self.assertTrue((self.group.parent / ".qin-unity-skills.install-lock").is_dir())
            self.assertEqual(args[1:], ("--branch", "main", "--", link.REPOSITORY.remote, str(self.dest)))
            clones.append(root)
            self.fixture()

        with patch.object(checkout, "git", local):
            self.assertIn("First handoff", read_topic("performance", "#choose-an-operation"))
            entry = self.dest / "unity-performance-skill/GUIDE.md"
            entry.write_text(entry.read_text().replace("First handoff", "Local edit"))
            self.assertIn("Local edit", read_topic("performance", "#choose-an-operation"))
        self.assertEqual(clones, [self.dest.parent])
        self.assertFalse((self.group.parent / ".qin-unity-skills.install-lock").exists())

    def test_path_does_not_download_and_failure_releases_installer_lock(self):
        with self.assertRaises(ValueError):
            link.resolve(install=False)
        self.assertFalse(self.group.exists())
        with patch.object(checkout, "git", side_effect=subprocess.CalledProcessError(1, "git")):
            with self.assertRaises(subprocess.CalledProcessError):
                link.resolve()
        self.assertFalse((self.group.parent / ".qin-unity-skills.install-lock").exists())

    def test_reject_unrelated_origin_or_partial_checkout(self):
        self.fixture("https://example.org/qinbatista/qin-optimization-skill")
        with self.assertRaisesRegex(ValueError, "origin"):
            link.resolve()
        checkout.git(self.dest, "remote", "set-url", "origin", link.REPOSITORY.remote)
        (self.dest / "index.html").unlink()
        with self.assertRaisesRegex(ValueError, "index.html"):
            link.resolve()

    def test_reject_redirected_cache(self):
        self.group.mkdir(parents=True)
        try:
            (self.group / "Cache").symlink_to(self.home, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        with self.assertRaisesRegex(ValueError, "redirected"):
            link.resolve()

    def test_update_refuses_edits_without_fetch(self):
        self.fixture()
        with self.assertRaisesRegex(ValueError, "clean main"):
            link.update()
        self.assertTrue((self.dest / "SKILL.md").is_file())

    def test_legacy_module_reads_its_own_assets_and_arguments(self):
        root = self.fixture()
        path = Path("unity-performance-skill/scripts/webgl_size.py")
        target = root / path
        target.parent.mkdir()
        target.write_text("import sys\nfrom pathlib import Path\nresult = (Path(__file__), sys.argv[1:])\n")
        with patch.object(sys, "path", list(sys.path)), patch.object(sys, "argv", ["old", "--example"]):
            result = runpy.run_path(str(PACK / path), run_name="__main__")
        self.assertEqual(result["result"], (target, ["--example"]))

    def test_gallery_routes_each_case_once_and_keeps_guidance_inside(self):
        root = PACK / "unity-performance-skill/assets/CaseLibrary"
        landing = (root / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("<input", landing)
        self.assertNotIn("searchbox", landing)
        self.assertIn('id="methods"', landing)
        for name in re.findall(r'<script defer src="([^"]+)"', landing):
            self.assertEqual((root / name).read_bytes(), (PROJECT / (root / name).relative_to(PACK)).read_bytes())
        modules = json.loads((PROJECT / "docs/local-cases/modules.json").read_text(encoding="utf-8"))
        routes = (root / "modules.js").read_text(encoding="utf-8")
        public = json.loads(routes.removeprefix("const topics = ").strip().removesuffix(";"))
        self.assertEqual(public, [{**m, "items": [row[:2] for row in m["items"]]} for m in modules])
        self.assertEqual(len({m["id"] for m in modules}), len(modules))
        raw = (root / "catalog.js").read_text(encoding="utf-8")
        cases = json.loads(raw.removeprefix("const catalog = ").strip().removesuffix(";"))
        pages = {case["id"]: root / case["path"] for case in cases}
        self.assertCountEqual([row[0] for m in modules for row in m["items"]], list(pages))
        for module in modules:
            self.assertTrue(module["items"])
            for key, caption, *instructions in module["items"]:
                self.assertTrue(caption)
                if key not in ("car", "lighting-2d"):
                    instruction, = instructions
                    self.assertIn(instruction, pages[key].read_text(encoding="utf-8"))
                    self.assertNotIn(instruction, routes)

    def test_site_opens_the_installed_catalog_without_a_checkout(self):
        root = PACK / "unity-performance-skill/assets/CaseLibrary"
        self.assertEqual(link.local_view(), (root / "index.html").as_uri())
        self.assertEqual(link.local_view("car"), link.local_view("1"))
        with self.assertRaises(ValueError):
            link.local_view("../missing")
        data = (root / "catalog.js").read_text(encoding="utf-8")
        records = json.loads(data.removeprefix("const catalog = ").strip().removesuffix(";"))
        self.assertEqual([c["number"] for c in records], [f"{i+1:02d}" for i in range(len(records))])
        self.assertEqual(len({c["id"] for c in records}), len(records))
        self.assertEqual(len({c["repo"] for c in records if "repo" in c}), 11)
        for c in records:
            page = (root / c["path"]).resolve()
            self.assertIn(PACK.resolve(), page.parents)
            for part in page.relative_to(PACK.resolve()).parts:
                self.assertNotIn(part.casefold(), {"cache", "local", "readme", "tests", "test", "ai-index"})
                self.assertFalse(part.casefold().startswith((".", "readme.")))
            self.assertEqual(link.local_view(c["id"]), link.local_view(c["number"]))
            self.assertIn(c["id"], link.local_view(list_only=True))
            self.assertEqual(page.read_bytes(), (PROJECT / page.relative_to(PACK)).read_bytes())
            text = page.read_text(encoding="utf-8")
            self.assertNotRegex(text, r'(?:href|src|data-image)="https?://|fetch\(|XMLHttpRequest')
            for asset in re.findall(r'(?:href|src|data-image)="([^"#?]+)', text):
                self.assertTrue((page.parent / asset).is_file(), (c["id"], asset))
            if "cover" in c:
                self.assertTrue((root / c["cover"]).is_file())
            if "repo" in c:
                self.assertRegex(c["revision"], "^[0-9a-f]{40}$")
        raw = (root / "references.js").read_text(encoding="utf-8")
        directory = json.loads(raw.removeprefix("const directory = ").strip().removesuffix(";"))
        self.assertTrue(directory["references"] and directory["paths"])
        self.assertTrue(all(r["url"].startswith("https://") and r["used"] for r in directory["references"]))
        for case in records:
            if "repo" in case:
                self.assertTrue(any(entry["repo"] == "qinbatista/" + case["repo"]
                                    and entry["ref"] == case["revision"] for entry in directory["owners"].values()))
        car = root / "projects/car"
        records = json.loads((car / "data.json").read_text(encoding="utf-8"))["records"]
        self.assertEqual({f.stem for f in (car / "media").glob("*.webp")}, {r["id"] for r in records})
        self.assertEqual(len(records), 46)
        with patch.object(sys, "argv", ["optimization_link.py", "site", "cache"]), patch.object(link.webbrowser, "open") as opener:
            link.main()
        opener.assert_called_once_with(link.local_view("cache"))
        self.assertFalse(self.group.exists())

    def test_references_stay_inside_the_approved_domain(self):
        self.fixture()
        with self.assertRaises(ValueError):
            read_topic("performance", "../../outside.md")
        with self.assertRaises(ValueError):
            read_topic("performance", "scripts/webgl_size.py")
        with self.assertRaises(ValueError):
            link.checked_file(self.dest, "..", "outside.md")
