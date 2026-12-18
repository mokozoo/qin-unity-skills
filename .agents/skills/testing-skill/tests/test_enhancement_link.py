"""Check the packaged game enhancement entry and its isolated Git checkout."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PACK = Path(__file__).resolve().parents[4] / "plugins/qin-unity-skills/skills"
LAUNCHER = PACK / "unity-effects-skill/scripts/enhancement_link.py"
sys.path.insert(0, str(PACK / "unity-code-skill/scripts"))
from companion_checkout import git
from hidden_process import hidden_process_options
from read_topic import read_topic


class EnhancementLinkTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name).resolve()
        self.root = self.home / ".agents/skills/qin-unity-skills/Cache/remote-qin-game-enhancement-skill"

    def invoke(self, action, expected=0):
        env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="file")
        command = [sys.executable, "-B", str(LAUNCHER), action]
        result = subprocess.run(command, cwd=self.home, env=env, capture_output=True, encoding="utf-8", timeout=15, **hidden_process_options())
        self.assertEqual(result.returncode, expected, result.stderr)
        return result.stderr if expected else result.stdout

    def test_menu_reaches_the_same_operation_without_downloading(self):
        address = "SKILL.md#enhance-gameplay-feedback"
        self.assertIn("../../unity-effects-skill/" + address, read_topic("code", "references/global-skill-routing.md#choose-by-task"))
        self.assertIn("#enhance-gameplay-feedback", read_topic("effects", "#choose-an-operation"))
        section = read_topic("$qin-unity-skills:unity-effects-skill", address)
        self.assertIn("scripts/enhancement_link.py read", section)
        self.assertIn("qinbatista/qin-game-enhancement-skill", section)
        self.assertIn("enhancement_link.py vfx", section)
        self.assertIn("Addressables", read_topic("vfx", "#prepare-both-renderers"))
        self.assertIn("prepare-both-renderers", read_topic("shader", "#choose-an-operation"))
        self.assertIn("prepare-both-renderers", read_topic("code", "references/global-skill-routing.md#choose-by-task"))
        self.invoke("path", 2)
        self.assertFalse(self.root.exists())

    def test_reads_are_offline_and_an_update_protects_local_work(self):
        self.root.mkdir(parents=True)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "remote", "add", "origin", "https://github.com/qinbatista/qin-game-enhancement-skill.git")
        (self.root / "references").mkdir()
        documents = {"read": "SKILL.md", "lit": "references/lit.md", "unlit": "references/unlit.md"}
        for action, name in documents.items():
            (self.root / name).write_text(f"# {action} — local\n", encoding="utf-8")
        self.assertIn("portable-vfx.md", self.invoke("vfx", 2))
        self.assertIn("one-image.md", self.invoke("image", 2))
        documents["vfx"] = "references/portable-vfx.md"
        (self.root / documents["vfx"]).write_text("# Dual path", encoding="utf-8")
        self.assertEqual(Path(self.invoke("setup").strip()), self.root)
        documents["image"] = "references/one-image.md"
        (self.root / documents["image"]).write_text("# motion map", encoding="utf-8")
        for action, name in documents.items():
            self.assertEqual(self.invoke(action), (self.root / name).read_text(encoding="utf-8"))
        self.assertIn("clean main", self.invoke("update", 2))
        self.assertEqual(self.invoke("unlit"), "# unlit — local\n")
        self.invoke("../SKILL.md", 2)
        (self.root / "references/lit.md").unlink()
        self.assertIn("lit.md", self.invoke("read", 2))
        git(self.root, "remote", "set-url", "origin", "https://github.com/qinbatista/qin-optimization-skill.git")
        self.assertIn("origin", self.invoke("read", 2))
