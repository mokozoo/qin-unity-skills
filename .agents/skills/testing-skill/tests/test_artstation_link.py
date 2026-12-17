"""Exercise the actual packaged Artstation entry without downloading or editing a gallery."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[4]
PACK = PROJECT / "plugins/qin-unity-skills/skills"
sys.path.insert(0, str(PACK / "unity-assets-skill/scripts"))
import artstation_link as link
from read_topic import read_topic


class CompanionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.assertEqual(link.GROUP, Path.home().resolve() / ".agents/skills/qin-unity-skills")
        self.group = self.home / ".agents/skills/qin-unity-skills"
        self.root = self.group / "Cache/remote-qin-artstation-skill"
        settings = patch.object(link, "GROUP", self.group)
        settings.start()
        self.addCleanup(settings.stop)

    def fixture(self, root):
        (root / ".git").mkdir(parents=True)
        for rel in (*link.ENTRIES.values(), "requirements.txt", "artstation/library.py", "web/index.html"):
            path = root / rel
            path.parent.mkdir(exist_ok=True, parents=True)
            path.touch()

    def test_discovery_works_in_a_source_task_and_both_distribution_layouts(self):
        self.assertEqual(link.__file__, str(PACK / "unity-assets-skill/scripts/artstation_link.py"))
        address = "references/artstation.md#open-a-style-collection-or-split-a-ui"
        location = "~/.agents/skills/qin-unity-skills/Cache/remote-qin-artstation-skill/"
        self.assertIn(location, (PACK / "unity-assets-skill/SKILL.md").read_text(encoding="utf-8"))
        self.assertIn(location, read_topic("assets", address))
        for phrase in ("UI拆分", "画风"):
            self.assertIn(phrase, (PROJECT / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertIn(phrase, (PACK / "unity-assets-skill/SKILL.md").read_text(encoding="utf-8").split("---\n")[1])
            self.assertIn(phrase, read_topic("code", "references/global-skill-routing.md#choose-by-task"))
        for skill in ("assets", "$unity-assets-skill", "$qin-unity-skills:unity-assets-skill"):
            self.assertIn(address, read_topic(skill, "#choose-an-operation"))
            self.assertIn("artstation_link.py", read_topic(skill, address))
        for skill in ("ugui", "ui", "ui-art-optimization"):
            ref = "../unity-assets-skill/SKILL.md#admit-artwork-and-textures"
            self.assertIn(ref, read_topic(skill, "#choose-an-operation"))
            self.assertIn(address, read_topic(skill, ref))

    def test_real_prompts_and_near_misses(self):
        for view, prompts in {
            "styles": ["画风", "我想找这个美术风格的参考", "风格库", "Style ID", "Art style references"],
            "panels": ["UI拆分", "UI 拆图", "把截图拆成素材", "给我拆一下这个UI", "拆开这个界面",
                       "UI 切图", "Panel ID", "Split this game screen into layers"],
            "both": ["给我拆分UI和看画风", "按这个画风拆 UI", "拆图和风格库", "split UI and pick an art style"],
            None: ["拆分 UI 脚本", "优化资源包大小", "UI Toolkit 样式表", "Split UI code into modules",
                   "批量压缩素材", "Unity Sprite Editor slicing", "Change CSS styles"],
        }.items():
            for prompt in prompts:
                with self.subTest(prompt=prompt):
                    self.assertEqual(link.route(prompt), view)

    def test_route_and_unrelated_requests_have_no_setup_side_effects(self):
        with patch.object(link, "session", side_effect=AssertionError), redirect_stdout(StringIO()) as out:
            with patch.object(sys, "argv", ["link", "route", "画风"]):
                self.assertEqual(link.main(), 0)
            self.assertEqual(json.loads(out.getvalue()), {"view": "styles"})
            with patch.object(sys, "argv", ["link", "open", "拆分 UI 脚本"]), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit):
                    link.main()

    def test_first_clone_and_reuse_ignore_siblings_registration_environment_and_pack_version(self):
        old = self.home / "Documents/AIProject" / link.NAME
        self.fixture(old)
        source = old.parent / "qin-unity-skills"
        (source / ".git").mkdir(parents=True)
        registration = self.home / ".config/qin-unity-skills/artstation.json"
        registration.parent.mkdir(parents=True)
        registration.write_text(json.dumps({"root": str(old)}), encoding="utf-8")
        with patch.dict(link.os.environ, QIN_ARTSTATION=str(old)), patch.object(link, "PACK", source), \
             patch.object(link, "git", side_effect=[str(self.root), "origin", link.REMOTE] * 3), \
             patch.object(link, "run", side_effect=lambda *_a, **_kw: self.fixture(self.root)) as clone:
            with link.session() as root:
                self.assertEqual(root, self.root)
                (root / "station.py").write_text("local work", encoding="utf-8")
            with patch.object(link, "PACK", self.home / "plugin/version/skills"), link.session() as root:
                self.assertEqual(root, self.root)
            with patch.object(link, "PACK", self.group):
                self.assertEqual(link.resolve(install=False), self.root)
            clone.assert_called_once_with(["git", "clone", "--branch", "main", "--", link.REMOTE, self.root],
                                          self.root.parent, capture=False, timeout=300)
        self.assertEqual((self.root / "station.py").read_text(encoding="utf-8"), "local work")
        self.assertEqual((old / "station.py").read_bytes(), b"")
        self.assertEqual(json.loads(registration.read_text(encoding="utf-8")), {"root": str(old)})

    def test_path_is_read_only_and_checkout_cannot_be_overridden(self):
        with patch.object(link, "run", side_effect=AssertionError):
            with patch.object(sys, "argv", ["link", "path"]), self.assertRaisesRegex(ValueError, "remote-qin"):
                link.main()
            with patch.object(sys, "argv", ["link", "--checkout", str(self.home), "setup"]), \
                 redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                link.main()
        self.assertFalse(self.group.parent.exists())

    def test_wrong_checkout_and_missing_index_stop_before_installation_and_release_lock(self):
        self.fixture(self.root)
        with patch.object(link, "run", side_effect=AssertionError):
            for url in ("https://example.com/qinbatista/qin-artstation-skill", link.REMOTE):
                if url == link.REMOTE:
                    (self.root / link.ENTRIES["index"]).unlink()
                with patch.object(link, "git", side_effect=[str(self.root), "origin", url]), self.assertRaises(ValueError):
                    with link.session():
                        self.fail("Invalid checkout accepted")
                self.assertFalse((self.group.parent / ".qin-unity-skills.install-lock").exists())

    def test_redirected_cache_is_never_used_as_a_checkout(self):
        self.group.mkdir(parents=True)
        try:
            (self.group / "Cache").symlink_to(self.home, target_is_directory=True)
        except OSError as error:
            self.skipTest(str(error))
        with patch.object(link, "run", side_effect=AssertionError), self.assertRaisesRegex(ValueError, "redirected"):
            link.resolve(install=True)

    def test_reuse_requires_the_same_catalog_selection(self):
        paths = {"reference": "/first", "panels": "/second"}
        data = {"styles": [], "cacheOverride": None, "paths": paths}
        with patch.object(link, "read_api", return_value=data), patch.object(link.subprocess, "Popen", side_effect=AssertionError):
            self.assertTrue(link.matches(8765, [None, paths]))
            self.assertFalse(link.matches(8765, ["/custom", paths]))
            self.assertFalse(link.matches(8765, [None, {"panels": "/other"}]))
            self.assertEqual(link.connect([], self.root, 8765, [None, paths]), (8765, None))

    def test_requested_id_must_exist_in_the_correct_view(self):
        key = "123456abcdef"
        for view, url in (("panels", "/panels"), ("styles", "/")):
            args = SimpleNamespace(id=key, view=view, port=None)
            with patch.object(link, "library_identity"), patch.object(link, "connect", return_value=(8770, None)), \
                 patch.object(link, "read_api", return_value={"id": key}) as read:
                data = {}
                link.open_views(args, data, [], self.root, None, None, {})
                self.assertEqual(data["urls"], [f"http://127.0.0.1:8770{url}#{key}"])
                read.assert_called_once_with(8770, view[:-1] + "/" + key)
                read.return_value = {"id": "abcdef123456"}
                with self.assertRaises(ValueError):
                    link.open_views(args, {}, [], self.root, None, None, {})
        args.id = "../../unsafe"
        with self.assertRaises(ValueError):
            link.open_views(args, {}, [], self.root, None, None, {})


if __name__ == "__main__":
    unittest.main()
