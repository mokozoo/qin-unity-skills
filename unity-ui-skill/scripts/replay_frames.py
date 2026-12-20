"""Render and exercise the UI Toolkit frame examples in two independent Unity projects."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
CLI = HERE.parents[1] / "unity-code-skill/scripts/unity_cli_daily.py"
sys.path.insert(0, str(CLI.parent))
from hidden_process import hidden_process_options


def run(folder, tag, version, portrait=False):
    project = folder / "Project"
    for path in ("Packages", "ProjectSettings", "home/Library/Caches", "home/Library/Preferences"):
        (project / path).mkdir(parents=True)
    deps = {"com.unity.modules." + key: "1.0.0" for key in
            ("imageconversion", "uielements")}
    deps["com.unity.test-framework"] = "1.8.0"
    deps["com.unity.ugui"] = "2.7.0"
    (project / "Packages/manifest.json").write_text(json.dumps({"dependencies": deps}))
    (project / "ProjectSettings/ProjectVersion.txt").write_text(f"m_EditorVersion: {version}\n")
    assets = project / "Assets" / tag
    runtime = assets / "ElementFrames"
    tests = assets / "Tests"
    shutil.copytree(HERE.parent / "assets/ElementFrames", runtime)
    shutil.copytree(HERE.parent / "assets/CanvasFrames", runtime / "CanvasFrames")
    shutil.copytree(HERE.parents[1] / "unity-effects-skill/assets/WorldSpace", runtime / "WorldSpace")
    tests.mkdir()
    shutil.copyfile(HERE / "GalleryCapture.cs", tests / "GalleryCapture.cs")
    shutil.copyfile(HERE / "WorldTest.cs", tests / "WorldTest.cs")
    shutil.copyfile(HERE / "FrameTest.cs", tests / "FrameTest.cs")
    shutil.copyfile(HERE / "CanvasFrameTest.cs", tests / "CanvasFrameTest.cs")
    shutil.copyfile(HERE / "IconHaloTest.cs", tests / "IconHaloTest.cs")
    (runtime / "Frames.asmdef").write_text(json.dumps({"name": "Frames", "references": ["UnityEngine.UI"]}))
    (tests / "FrameTests.asmdef").write_text(json.dumps(dict(
        name="FrameTests", references=["Frames", "UnityEngine.UI"], optionalUnityReferences=["TestAssemblies"])))
    env = dict(os.environ, CFFIXED_USER_HOME=str(project / "home"), DOTNET_PROCESSOR_COUNT="4",
               QIN_FRAME_OUTPUT=str(folder / "output"))
    env["QIN_UI_PORTRAIT"] = "1" if portrait else "0"
    command = [sys.executable, "-B", str(CLI), "test", str(project), "--mode", "PlayMode",
               "--output", str(folder / "tests.xml"), "--editor-version", version, "--timeout", "300",
               "--non-interactive", "--no-pager", "--", "-logFile", str(folder / "editor.log"), "-job-worker-count", "4"]
    with (folder / "cli.log").open("wb") as log:
        subprocess.run(command, cwd=project, env=env, stdin=subprocess.DEVNULL, stdout=log,
                       stderr=subprocess.STDOUT, check=True, **hidden_process_options())
    log = (folder / "editor.log").read_text(errors="replace")
    if re.search(r"Shader error|error CS[0-9]+|Unhandled Exception", log):
        raise RuntimeError(f"Check shader or script compilation in {folder}")
    report = ET.parse(folder / "tests.xml").getroot()
    passed = {item.get("name") for item in report.iter("test-case") if item.get("result") == "Passed"}
    expected = {"MaskAndPick", "HitAndResize", "LayersAndReplay", "OrbitOcclusion", "IconHalos"}
    if report.get("result") != "Passed" or passed != expected:
        raise ValueError(f"Check {folder / 'tests.xml'}")
    print("Passed", folder.name, report.get("passed"), flush=True)

def main():
    from frame_study import study
    from verify_frames import compare, verify_portrait
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--editor-version", default="6000.7.0f1")
    parser.add_argument("--portrait", action="store_true", help="Also record and compare 720 x 1280 UI clips")
    args = parser.parse_args()
    tag = os.environ.get("UNITY_TEST_ASSET_TAG", "")
    run_root = os.environ.get("UNITY_TASK_RUN")
    out = args.output.resolve()
    if not run_root or out.parent != Path(run_root).resolve() or not re.fullmatch(r"UnityTest_[0-9a-f]{32}", tag):
        parser.error("Use an allocated Unity workspace with a fresh child directory.")
    out.mkdir()
    timeline = study(out / "study.gif")
    if timeline != study(out / "repeat.gif"):
        raise ValueError("Timing study mismatch")
    for label in ("first", "second"):
        run(out / label, tag, args.editor_version, args.portrait)
    report = compare(out)
    if args.portrait:
        for group in ("Elements", "Feedback"):
            verify_portrait(out / "first/output" / group / "portrait.rgb")
    report["study_sha256"] = timeline
    (out / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Verified", out / "verification.json")


if __name__ == "__main__":
    main()
