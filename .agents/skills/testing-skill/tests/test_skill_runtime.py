"""Exercise the packaged runtime selector, isolated launchers and CLI recovery."""

import ast
from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
RELEASE = ROOT / "plugins/qin-unity-skills"
PACK = RELEASE / "skills"
SCRIPTS = PACK / "unity-code-skill/scripts"
sys.path.insert(0, str(SCRIPTS))
from hidden_process import hidden_process_options
import skill_runtime
import unity_cli_daily


class SkillRuntimeTests(unittest.TestCase):
    def test_every_entry_reaches_the_packaged_preflight(self):
        for name in json.loads((RELEASE / "skills.json").read_bytes()):
            entry = Path(name) / "SKILL.md"
            source = (ROOT / entry).read_text(encoding="utf-8")
            self.assertEqual(source, (PACK / entry).read_text(encoding="utf-8"))
            prefix = "" if name == "unity-code-skill" else "../unity-code-skill/"
            self.assertIn(f"({prefix}references/unity-cli.md#check-tools-and-dependencies)", source)
            self.assertIn('skill_pack_update.py" use', source)
        guide = (PACK / "unity-code-skill/references/unity-cli.md").read_text(encoding="utf-8")
        self.assertIn("## Check tools and dependencies", guide)
        self.assertIn("../scripts/skill_runtime.py", guide)
        for filename in ("skill_runtime.py", "unity_cli_daily.py", "unity_task_workspace.py", "hidden_process.py"):
            script = SCRIPTS / filename
            self.assertEqual(script.read_bytes(), (ROOT / "unity-code-skill/scripts" / filename).read_bytes())
            ast.parse(script.read_text(encoding="utf-8"), feature_version=(3, 9))

    def test_isolated_selector_checks_the_exact_environment(self):
        selector = [sys.executable, "-IB", str(SCRIPTS / "skill_runtime.py"), "--python", sys.executable, "--minimum", "3.9"]
        ready = subprocess.run(selector + ["--require", "sqlite3", "--print-path"], capture_output=True, text=True, timeout=30, **hidden_process_options())
        self.assertEqual(ready.returncode, 0, ready.stderr)
        self.assertTrue(Path(ready.stdout.strip()).samefile(sys.executable))
        missing = subprocess.run(selector + ["--require", "qin_unity_missing_dependency"], capture_output=True, text=True, timeout=30, **hidden_process_options())
        self.assertEqual(missing.returncode, 2)
        self.assertEqual(json.loads(missing.stdout)["missing"], ["qin_unity_missing_dependency"])
        workspace = [ready.stdout.strip(), "-IB", str(SCRIPTS / "unity_task_workspace.py"), "review", "--project", str(ROOT)]
        result = subprocess.run(workspace, capture_output=True, text=True, timeout=30, **hidden_process_options())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsInstance(json.loads(result.stdout), list)

    def test_version_bounds_and_offline_install(self):
        records = [{"version": [3, minor, 1], "missing": ["ssl"] if minor == 14 else []} for minor in (12, 13, 15, 14)]
        with patch.object(skill_runtime, "candidates", return_value=["a", "b", "c", "d"]), patch.object(skill_runtime, "probe", side_effect=records):
            with patch.dict(os.environ, {"QIN_SKILLS_OFFLINE": "1"}), patch.object(skill_runtime, "command_output") as download:
                selected = skill_runtime.resolve((3, 12, 0), (3, 15, 0), ["ssl"], install=True)
        self.assertEqual((selected["version"], selected["update"]), ("3.13.1", "offline"))
        download.assert_not_called()

    def test_cli_reuses_user_install_when_path_is_incomplete(self):
        for skip in ("QIN_SKILLS_OFFLINE", "QIN_UNITY_CLI_NO_UPDATE"):
            candidate = str(Path.home() / ".unity" / "bin" / "unity")
            with patch.dict(os.environ, {skip: "1"}), patch.object(unity_cli_daily.shutil, "which", side_effect=[None, candidate]) as which:
                with patch.object(unity_cli_daily, "check_update") as update, patch.object(subprocess, "run") as launch:
                    launch.return_value.returncode = 7
                    self.assertEqual(unity_cli_daily.main(["version"]), 7)
            update.assert_not_called()
            self.assertEqual(which.call_args.kwargs["path"], str(Path.home() / ".unity" / "bin"))
            self.assertEqual(launch.call_args.args[0], [candidate, "version"])

    def test_registered_executable_wins_and_normal_daily_check_runs(self):
        flags = {"QIN_SKILLS_OFFLINE": "0", "QIN_UNITY_CLI_NO_UPDATE": "0"}
        with patch.dict(os.environ, flags), patch.object(unity_cli_daily.shutil, "which", return_value=sys.executable) as which:
            with patch.object(unity_cli_daily, "check_update") as update, patch.object(subprocess, "run") as launch:
                launch.return_value.returncode = 0
                self.assertEqual(unity_cli_daily.main(["version"]), 0)
        which.assert_called_once_with("unity")
        update.assert_called_once()
        self.assertEqual(update.call_args.args[0], sys.executable)

    def test_missing_and_unlaunchable_cli_return_actionable_status(self):
        diagnostic = io.StringIO()
        with redirect_stderr(diagnostic), patch.object(unity_cli_daily, "check_update"):
            with patch.object(unity_cli_daily.shutil, "which", return_value=None):
                self.assertEqual(unity_cli_daily.main(["version"]), 127)
            with patch.object(unity_cli_daily.shutil, "which", return_value="broken"), patch.object(subprocess, "run", side_effect=OSError("wrong architecture")):
                self.assertEqual(unity_cli_daily.main(["version"]), 126)
        self.assertIn("architecture", diagnostic.getvalue())
        self.assertNotIn("Traceback", diagnostic.getvalue())


if __name__ == "__main__":
    unittest.main()
