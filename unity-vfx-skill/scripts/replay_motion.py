"""Run the five motion studies and two isolated Built-in Unity recordings."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from motion_checks import compare
from motion_study import STUDIES, generate, timeline

SKILL = Path(__file__).resolve().parents[1]
CLI = SKILL.parent / "unity-code-skill/scripts/unity_cli_daily.py"
sys.path.insert(0, str(CLI.parent))
from hidden_process import hidden_process_options


def receiver(work, tag, version, width, play=False):
    project = work / "Project"
    for name in ("Assets", "Packages", "ProjectSettings", "home/Library/Caches", "home/Library/Preferences"):
        (project / name).mkdir(parents=True, exist_ok=False)
    packages = {"dependencies": {"com.unity.modules.imageconversion": "1.0.0"}}
    if play:
        packages["dependencies"]["com.unity.test-framework"] = "1.8.0"
    (project / "Packages/manifest.json").write_text(json.dumps(packages))
    (project / "ProjectSettings/ProjectVersion.txt").write_text(f"m_EditorVersion: {version}\n")
    shutil.copytree(SKILL / "assets/NaturalMotion", project / "Assets" / tag / "NaturalMotion")
    env = dict(os.environ, CFFIXED_USER_HOME=str(project / "home"), DOTNET_PROCESSOR_COUNT="4",
               QIN_MOTION_OUTPUT=str(work / "output"), QIN_MOTION_WIDTH=str(width))
    return project, env


def run(command, project, work, env):
    with (work / "cli.log").open("wb") as log:
        subprocess.run(command, cwd=project, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                       env=env, check=True, **hidden_process_options())


def preview(work, tag, version):
    import xml.etree.ElementTree as ET
    project, env = receiver(work, tag, version, 640, play=True)
    assets = project / "Assets" / tag
    runtime = assets / "NaturalMotion"
    tests = assets / "Tests"
    tests.mkdir()
    shutil.copyfile(SKILL / "scripts/PreviewTest.cs", tests / "PreviewTest.cs")
    (runtime / "QinMotion.asmdef").write_text(json.dumps(dict(name="QinMotion")))
    (runtime / "Editor/QinMotion.Editor.asmdef").write_text(json.dumps(
        dict(name="QinMotion.Editor", references=["QinMotion"], includePlatforms=["Editor"])))
    (tests / "Preview.Tests.asmdef").write_text(json.dumps(
        dict(name="Preview.Tests", references=["QinMotion"], optionalUnityReferences=["TestAssemblies"])))
    result = work / "play.xml"
    command = [sys.executable, "-B", str(CLI), "test", str(project), "--mode", "PlayMode", "--output", str(result),
               "--editor-version", version, "--timeout", "240", "--non-interactive", "--no-pager",
               "--", "-logFile", str(work / "play.log"), "-job-worker-count", "4"]
    run(command, project, work, env)
    suite = ET.parse(result).getroot()
    passed = sorted(t.get("name") for t in suite.iter("test-case") if t.get("result") == "Passed")
    if suite.get("result") != "Passed" or passed != sorted(STUDIES):
        raise RuntimeError(f"Check camera tests in {result}")
    return passed


def record(work, tag, version, width):
    project, env = receiver(work, tag, version, width)
    command = [sys.executable, "-B", str(CLI), "run", str(project), "--editor-version", version,
               "--timeout", "300", "--log-file", str(work / "editor.log"), "--non-interactive",
               "--no-pager", "--no-tail", "--", "-job-worker-count", "4", "-executeMethod",
               "Qin.NaturalMotion.MotionRecorder.Record"]
    run(command, project, work, env)
    report = (work / "editor.log").read_text(errors="replace")
    if "Batchmode quit successfully" not in report or re.search(r"Shader error|error CS[0-9]+|Unhandled Exception", report):
        raise RuntimeError(f"Check {work / 'editor.log'}")
    for name, (seconds, _) in STUDIES.items():
        if f"Recorded {name} {seconds * 60} frames" not in report:
            raise RuntimeError(f"Incomplete {name} in {work}")


def study(output):
    references = {}
    for name, (seconds, _) in STUDIES.items():
        trials = []
        for index in range(2):
            path = output / f"{name}-{index}.gif"
            generate(name, path)
            trials.append(timeline(path))
        if trials[0] != trials[1] or trials[0][0] != seconds * 1000:
            raise ValueError(f"Check the timing study for {name}")
        references[name] = trials[0][1]
    return references


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="A fresh subdirectory of UNITY_TASK_RUN")
    parser.add_argument("--editor-version", default="6000.7.0f1")
    parser.add_argument("--width", type=int, default=1280, choices=(960, 1280))
    parser.add_argument("--play-mode", action="store_true", help="Also verify the camera controls in Unity Test Framework")
    args = parser.parse_args()
    tag = os.environ.get("UNITY_TEST_ASSET_TAG", "")
    output = args.output.resolve()
    run = os.environ.get("UNITY_TASK_RUN")
    if not run or output.parent != Path(run).resolve() or not re.fullmatch(r"UnityTest_[0-9a-f]{32}", tag):
        parser.error("Use unity_task_workspace.py exec with a fresh child of the allocated run.")
    output.mkdir()
    references = study(output)
    for label in ("first", "second"):
        print("Recording", label, flush=True)
        record(output / label, tag, args.editor_version, args.width)
    result = compare(output, args.width, references)
    if args.play_mode:
        print("Checking the Play Mode camera", flush=True)
        result["play_mode"] = preview(output / "play", tag, args.editor_version)
    (output / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Verified", output / "verification.json")


if __name__ == "__main__":
    main()
