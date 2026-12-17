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
        self.home = Path(folder.name)
        self.root = self.home / link.NAME
        settings = patch.multiple(link, DEFAULT=self.root, INDEX=self.home / "config/registration.json",
                                  PACK=self.home / "installed/group")
        settings.start()
        self.addCleanup(settings.stop)
        env = patch.dict(link.os.environ, QIN_ARTSTATION="")
        env.start()
        self.addCleanup(env.stop)

    def fixture(self, root):
        (root / ".git").mkdir(parents=True)
        for rel in (*link.ENTRIES.values(), "requirements.txt", "artstation/library.py", "web/index.html"):
            path = root / rel
            path.parent.mkdir(exist_ok=True, parents=True)
            path.touch()

    def test_discovery_works_in_a_source_task_and_both_distribution_layouts(self):
        self.assertEqual(link.__file__, str(PACK / "unity-assets-skill/scripts/artstation_link.py"))
        address = "references/artstation.md#open-a-style-collection-or-split-a-ui"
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
            "both": ["按这个画风拆 UI", "拆图和风格库", "split UI and pick an art style"],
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

    def test_registration_survives_pack_replacement_and_preserves_local_work(self):
        other = self.home / "a different folder" / link.NAME
        self.fixture(other)
        dirty = other / "station.py"
        dirty.write_text("local work", encoding="utf-8")
        with patch.object(link, "git", side_effect=[str(other), "origin", link.REMOTE] * 2), \
             patch.object(link, "run", side_effect=AssertionError):
            with link.session() as state:
                state["root"] = str(link.resolve(str(other), state, True))
            with patch.object(link, "PACK", self.home / "updated/version"), link.session() as state:
                self.assertEqual(link.resolve(None, state, True), other)
        self.assertEqual(dirty.read_text(encoding="utf-8"), "local work")
        self.assertFalse(self.root.exists())

    def test_wrong_checkout_missing_index_and_stale_registration_stop_before_installation(self):
        self.fixture(self.root)
        with patch.object(link, "run", side_effect=AssertionError):
            with self.assertRaises(ValueError):
                link.resolve(None, {"root": str(self.home / "moved")}, True)
            for url in ("https://example.com/qinbatista/qin-artstation-skill", link.REMOTE):
                if url == link.REMOTE:
                    (self.root / link.ENTRIES["index"]).unlink()
                with patch.object(link, "git", side_effect=[str(self.root), "origin", url]), self.assertRaises(ValueError):
                    link.resolve(None, {}, True)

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
