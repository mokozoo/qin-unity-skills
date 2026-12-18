"""Exercise daily companion checks with a real local publisher and offline clients."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

PACK = Path(__file__).resolve().parents[4] / "plugins/qin-unity-skills/skills"
sys.path.insert(0, str(PACK / "unity-code-skill/scripts"))
sys.path.insert(0, str(PACK / "unity-assets-skill/scripts"))
import companion_update as updates
import companion_checkout
import artstation_link


class CompanionUpdateTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name).resolve()
        self.group = self.home / ".agents/skills/qin-unity-skills"
        self.publisher = self.home / "publisher"
        self.publisher.mkdir()
        self.git = updates.git
        self.git(self.publisher, "init", "-q", "-b", "main")
        self.git(self.publisher, "config", "user.name", "Fixture")
        self.git(self.publisher, "config", "user.email", "fixture@example.invalid")
        (self.publisher / ".gitignore").write_text("/Cache/\n/.venv/\n")
        for path in (*artstation_link.ENTRIES.values(), "artstation/library.py", "web/index.html", "requirements.txt"):
            file = self.publisher / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("fixture")
        self.publish("1.0.0")
        self.calls = []
        self.today = date(2026, 1, 1)
        clock = patch.object(updates, "date")
        clock.start().today.side_effect = lambda: self.today
        self.addCleanup(clock.stop)
        for change in (patch.object(updates, "git", self.local_git), patch.object(companion_checkout, "GROUP", self.group),
                       patch.object(artstation_link, "GROUP", self.group), patch.dict(os.environ, QIN_SKILLS_OFFLINE="0")):
            change.start()
            self.addCleanup(change.stop)

    def publish(self, version):
        (self.publisher / "VERSION").write_text(version + "\n")
        self.git(self.publisher, "add", ".")
        self.git(self.publisher, "commit", "-qm", version)

    def clone(self, name):
        client = self.group / "Cache" / ("remote-" + name)
        client.parent.mkdir(parents=True, exist_ok=True)
        self.git(self.home, "clone", "--quiet", str(self.publisher), str(client))
        self.git(client, "remote", "set-url", "origin", f"https://github.com/qinbatista/{name}.git")
        return client

    def local_git(self, root, *args):
        if args[0] in ("ls-remote", "fetch"):
            self.calls.append(args[0])
            args = tuple(str(self.publisher) if item == "origin" else item for item in args)
        return self.git(root, *args)

    def test_three_launchers_and_direct_use_share_independent_daily_records(self):
        clients = {name: self.clone(name) for name in updates.REPOSITORIES}
        for name, root in clients.items():
            self.assertEqual(updates.check_daily(root, name), "current")
        self.publish("1.1.0")
        for name, root in clients.items():
            self.assertIsNone(updates.check_daily(root, name))
            self.assertEqual((root / "VERSION").read_text(), "1.0.0\n")
        self.assertEqual(self.calls, ["ls-remote"] * 3)
        self.today += timedelta(days=1)
        self.calls.clear()
        for name, root in clients.items():
            resolve = artstation_link.resolve if name == artstation_link.NAME else companion_checkout.Companion(name, ("VERSION",)).resolve
            self.assertEqual(resolve(False), root)
            self.assertEqual((root / "VERSION").read_text(), "1.0.0\n")
            self.assertEqual(resolve(True), root)
            self.assertIsNone(updates.check_daily(root, name))
            self.assertEqual((root / "VERSION").read_text(), "1.1.0\n")
            self.assertEqual(self.git(root, "status", "--porcelain"), "")
        self.assertEqual(self.calls, ["ls-remote", "fetch"] * 3)

    def test_no_network_for_offline_fresh_dirty_wrong_branch_and_unrelated_origin(self):
        name = updates.REPOSITORIES[0]
        root = self.clone(name)
        with patch.dict(os.environ, QIN_SKILLS_OFFLINE="1"):
            self.assertIsNone(updates.check_daily(root, name))
        self.assertFalse((root / "Cache").exists())
        self.assertEqual(updates.check_daily(root, name, cloned=True), "cloned")
        self.assertIsNone(updates.check_daily(root, name))
        self.today += timedelta(days=1)
        self.git(root, "switch", "-qc", "work")
        self.assertEqual(updates.check_daily(root, name), "protected")
        self.git(root, "switch", "-q", "main")
        self.today += timedelta(days=1)
        (root / "VERSION").write_text("local\n")
        self.assertEqual(updates.check_daily(root, name), "protected")
        self.assertEqual((root / "VERSION").read_text(), "local\n")
        self.today += timedelta(days=1)
        self.git(root, "remote", "set-url", "origin", "https://example.invalid/fork")
        self.assertEqual(updates.check_daily(root, name), "protected")
        self.assertEqual(self.calls, [])

    def test_parallel_windows_offline_failure_and_next_day(self):
        name = updates.REPOSITORIES[1]
        root = self.clone(name)
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda index: updates.check_daily(root, name), range(6)))
        self.assertEqual(results.count("current"), 1)
        self.assertEqual(results.count(None), 5)
        self.assertEqual(self.calls, ["ls-remote"])
        self.today += timedelta(days=1)
        with patch.object(updates, "fast_forward", side_effect=OSError("offline")) as attempt:
            self.assertEqual(updates.check_daily(root, name), "failed")
            self.assertIsNone(updates.check_daily(root, name))
            attempt.assert_called_once()
        self.today += timedelta(days=1)
        self.assertEqual(updates.check_daily(root, name), "current")

    def test_edit_during_download_is_preserved(self):
        name = updates.REPOSITORIES[0]
        root = self.clone(name)
        self.publish("1.2.0")

        def edit(root, *args):
            result = self.local_git(root, *args)
            if args[0] == "fetch":
                (root / "VERSION").write_text("keep this")
            return result

        with patch.object(updates, "git", edit):
            self.assertEqual(updates.check_daily(root, name), "protected")
        self.assertEqual((root / "VERSION").read_text(), "keep this")
        self.assertEqual(self.git(root, "show", "HEAD:VERSION"), "1.0.0")
