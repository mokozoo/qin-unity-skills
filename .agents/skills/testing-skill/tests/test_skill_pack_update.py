"""Exercise first-use updates with a disposable installation and no live network."""

import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import date
from pathlib import Path, PurePosixPath
from unittest.mock import Mock, patch


PROJECT = Path(__file__).resolve().parents[4]
RELEASE = PROJECT / "plugins/qin-unity-skills"
sys.path.insert(0, str(RELEASE / "skills/unity-code-skill/scripts"))
import skill_pack_update as updater
from read_topic import read_topic


class PackUpdateTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name).resolve()
        self.group = self.home / ".agents/skills" / updater.PACK
        self.data = self.group / "Cache/skill-updates"
        self.hooks = self.home / "hooks.json"
        self.installer = self.home / updater.INSTALLER
        self.installer.write_bytes(b"def replace_around_cache(): pass\n")
        (self.group / updater.SCRIPT).parent.mkdir(parents=True)
        (self.group / updater.SCRIPT).write_bytes(b"old")
        (self.group / "plugin.json").write_bytes((RELEASE / "plugin.json").read_bytes())
        paths = patch.multiple(updater, GROUP=self.group, DATA=self.data)
        paths.start()
        self.addCleanup(paths.stop)

    def test_grouped_first_use_shares_one_date_without_hooks(self):
        for skill in json.loads((RELEASE / "skills.json").read_bytes()):
            content = (RELEASE / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn('skill_pack_update.py" use', content)
        self.data.mkdir(parents=True)
        shutil.copyfile(self.installer, self.data / updater.INSTALLER)
        with patch.object(updater, "update_group", return_value=("updated", "new")) as update, patch("builtins.print") as output:
            updater.on_use()
            update.assert_not_called()
            with patch.object(updater, "__file__", str(self.group / updater.SCRIPT)):
                with patch.dict(os.environ, QIN_SKILLS_OFFLINE="1"):
                    updater.on_use()
                update.assert_not_called()
                with patch.dict(os.environ, QIN_SKILLS_OFFLINE="0"):
                    updater.on_use()
                    updater.on_use()
            update.assert_called_once_with(self.group, self.data, None)
            output.assert_called_once_with("updated")
        self.assertFalse(self.hooks.exists())

    def test_distributed_pack_has_no_session_trigger(self):
        self.assertEqual((PROJECT / updater.SCRIPT).read_bytes(), (RELEASE / "skills" / updater.SCRIPT).read_bytes())
        manifest = json.loads((RELEASE / "plugin.json").read_bytes())
        self.assertNotIn("hooks", manifest["extensions"]["com.openai"])
        self.assertFalse((RELEASE / "hooks/hooks.json").exists())

    def test_grouped_and_plugin_menus_reach_the_same_setup(self):
        link = "references/skill-pack-updates.md#automatic-updates-in-codex"
        for name in ("unity-code-skill", "$qin-unity-skills:unity-code-skill"):
            self.assertIn(link, read_topic(name, "#choose-an-operation"))
            self.assertIn("SessionStart", read_topic(name, link))
        menu = read_topic("code", "references/global-skill-routing.md#choose-by-task")
        self.assertIn("skill-pack-updates.md#automatic-updates-in-codex", menu)

    def test_legacy_removal_preserves_other_hooks_and_does_not_poll(self):
        other = {"hooks": [{"type": "command", "command": "echo existing"}]}
        original = {"description": "personal", "hooks": {"SessionStart": [other], "Stop": [other]}}
        with_legacy = {"description": "personal", "hooks": {"SessionStart": [other, updater.grouped_hook()], "Stop": [other]}}
        self.hooks.write_text(json.dumps(with_legacy), encoding="utf-8")
        with patch.object(updater, "published_files") as probe:
            updater.remove_legacy_hook(self.home)
            updater.remove_legacy_hook(self.home)
            self.assertEqual(json.loads(self.hooks.read_bytes()), original)
            probe.assert_not_called()
        for invalid in (b"{", b'{"hooks":{"SessionStart":{}}}'):
            self.hooks.write_bytes(invalid)
            with self.assertRaises(ValueError):
                updater.remove_legacy_hook(self.home)
            self.assertEqual(self.hooks.read_bytes(), invalid)

    def test_no_work_for_legacy_commands_or_an_uninstalled_group(self):
        self.data.mkdir(parents=True)
        shutil.copyfile(self.installer, self.data / updater.INSTALLER)
        with patch.object(updater, "check_daily") as check, patch.dict(os.environ, CODEX_HOME=str(self.home), QIN_SKILLS_OFFLINE="0"):
            for action in ("session", "plugin"):
                for source in ("startup", "resume"):
                    event = json.dumps({"hook_event_name": "SessionStart", "source": source})
                    with patch.object(sys, "argv", ["updater", action]), patch.object(sys, "stdin", io.StringIO(event)):
                        updater.main()
            with patch.object(sys, "argv", ["updater", "enable"]), patch.object(sys, "stderr", io.StringIO()):
                with self.assertRaises(SystemExit):
                    updater.main()
            (self.group / "plugin.json").unlink()
            with patch.object(updater, "__file__", str(self.group / updater.SCRIPT)):
                updater.on_use()
            check.assert_not_called()
        self.assertFalse((self.data / "daily.sqlite3").exists())
        self.assertFalse(self.hooks.exists())

    def test_native_first_use_isolated_from_group_and_checkout(self):
        root = self.home / "plugins/cache" / updater.PACK / updater.PACK / "1.0"
        shutil.copytree(self.group, root / "skills")
        shutil.copy(self.group / "plugin.json", root)
        with patch.dict(os.environ, CODEX_HOME=str(self.home), QIN_SKILLS_OFFLINE="0"), patch.object(updater, "update_plugin", return_value=("current", None)) as update:
            updater.on_use()
            update.assert_not_called()
            with patch.object(updater, "__file__", str(root / "skills" / updater.SCRIPT)):
                with patch.dict(os.environ, QIN_SKILLS_OFFLINE="1"):
                    updater.on_use()
                update.assert_not_called()
                updater.on_use()
                updater.on_use()
                update.assert_called_once_with(root)
            self.assertFalse(self.data.exists())
            self.assertEqual(len(list((self.home / "plugins/data").rglob("daily.sqlite3"))), 1)

    def test_concurrent_uses_offline_and_next_local_day(self):
        self.data.mkdir(parents=True)
        shutil.copyfile(self.installer, self.data / updater.INSTALLER)
        with patch.object(updater, "__file__", str(self.group / updater.SCRIPT)), patch.dict(os.environ, QIN_SKILLS_OFFLINE="0"):
            with patch.object(updater, "update_group") as update, patch.object(updater, "date") as clock:
                clock.today.return_value = date(2026, 12, 31)
                update.return_value = "current", "new baseline"
                with ThreadPoolExecutor(max_workers=8) as pool:
                    futures = [pool.submit(updater.on_use) for attempt in range(12)]
                    for future in futures:
                        future.result()
                update.assert_called_once()
                clock.today.return_value = date(2027, 1, 1)
                update.side_effect = OSError("offline")
                with self.assertRaisesRegex(OSError, "offline"):
                    updater.on_use()
                updater.on_use()
                self.assertEqual(update.call_count, 2)
                with closing(updater.open_state(self.data)) as db:
                    row = db.execute("SELECT day, result, baseline FROM checks").fetchone()
                    self.assertEqual(row, ("2027-01-01", "failed: offline", "new baseline"))
                clock.today.return_value = date(2027, 1, 3)
                update.side_effect = None
                updater.on_use()
                self.assertEqual(update.call_count, 3)

    def test_interruption_keeps_the_attempt_for_today(self):
        update = Mock(side_effect=KeyboardInterrupt)
        with self.assertRaises(KeyboardInterrupt):
            updater.check_daily(self.data, update)
        updater.check_daily(self.data, update)
        update.assert_called_once()

    def test_github_tree_only_selects_published_files(self):
        prefix = "plugins/qin-unity-skills/"
        entries = [
            {"path": prefix + "plugin.json", "type": "blob", "sha": "manifest"},
            {"path": prefix + "skills/" + updater.SCRIPT, "type": "blob", "sha": "script"},
            {"path": prefix + "skills.json", "type": "blob", "sha": "catalog"},
            {"path": updater.SCRIPT, "type": "blob", "sha": "source"},
        ]
        for truncated in (True, False):
            response = io.BytesIO(json.dumps({"tree": entries, "truncated": truncated}).encode())
            with patch.object(updater.urllib.request, "urlopen", return_value=response):
                if truncated:
                    with self.assertRaisesRegex(ValueError, "Incomplete"):
                        updater.published_files()
                else:
                    self.assertEqual(updater.published_files(), {"plugin.json": "manifest", updater.SCRIPT: "script"})

    def test_same_version_replacement_skips_cache_and_validates_download(self):
        cache = self.group / "Cache/remote-qin-artstation-skill/keep"
        cache.parent.mkdir(parents=True)
        cache.write_bytes(b"working checkout")
        current = updater.inventory(self.group)
        baseline = updater.fingerprint(current)
        expected = {**current, updater.SCRIPT: updater.git_blob(b"new")}
        package = {PurePosixPath(path): ((self.group / path).read_bytes(), 0) for path in current}

        def install(root, name, files, *, before_replace):
            before_replace(root / name)
            for relative, entry in files.items():
                (root / name / relative).write_bytes(entry[0])

        api = {
            "require_group": Mock(return_value=True), "replace_around_cache": Mock(),
            "fetch_pack": Mock(), "package_files": Mock(return_value=package), "apply_pack": Mock(side_effect=install),
        }
        with patch.object(updater.runpy, "run_path", return_value=api), patch.object(updater, "published_files") as remote:
            remote.return_value = current
            self.assertEqual(updater.update_group(self.group, self.data, baseline), ("current", baseline))
            api["fetch_pack"].assert_not_called()
            remote.return_value = expected
            with self.assertRaisesRegex(ValueError, "does not match"):
                updater.update_group(self.group, self.data, baseline)
            api["apply_pack"].assert_not_called()
            (self.group / updater.SCRIPT).write_bytes(b"local edits")
            with self.assertRaisesRegex(ValueError, "Local Skill files changed"):
                updater.update_group(self.group, self.data, baseline)
            self.assertEqual((self.group / updater.SCRIPT).read_bytes(), b"local edits")
            (self.group / updater.SCRIPT).write_bytes(b"old")
            package[PurePosixPath(updater.SCRIPT)] = b"new", 0
            result = updater.update_group(self.group, self.data, baseline)
            self.assertEqual(result, ("updated", updater.fingerprint(expected)))
            api["apply_pack"].assert_called_once()
            self.assertEqual(cache.read_bytes(), b"working checkout")

    def test_native_install_uses_only_its_configured_marketplace(self):
        candidate = self.home / "marketplace"
        installed = self.home / "installed"
        shutil.copytree(self.group, candidate / "skills")
        shutil.copy(self.group / "plugin.json", candidate)
        shutil.copytree(candidate, installed)
        plugin = {"pluginId": updater.PLUGIN, "enabled": True, "version": installed.name, "marketplaceSource": {"sourceType": "local"},
                  "source": {"path": str(candidate)}}
        listing = {"installed": [plugin]}
        with patch.object(updater, "codex_plugin", return_value=listing) as cli:
            self.assertEqual(updater.update_plugin(installed)[0], "current")
            cli.assert_called_once_with("list", "--marketplace", updater.PACK)
            plugin["marketplaceSource"]["sourceType"] = "git"
            self.assertEqual(updater.update_plugin(self.home / "inactive")[0], "disabled")
            self.assertEqual(cli.call_count, 2)
            (installed / "skills" / updater.SCRIPT).write_bytes(b"changed upstream")
            cli.side_effect = [listing, {"errors": ["offline"]}]
            with self.assertRaisesRegex(RuntimeError, "refresh"):
                updater.update_plugin(installed)
            cli.assert_called_with("marketplace", "upgrade", updater.PACK)
            cli.side_effect = [listing, {"errors": []}, {"pluginId": updater.PLUGIN, "installedPath": str(candidate)}]
            self.assertEqual(updater.update_plugin(installed)[0], "updated")
            cli.assert_called_with("add", updater.PLUGIN)
