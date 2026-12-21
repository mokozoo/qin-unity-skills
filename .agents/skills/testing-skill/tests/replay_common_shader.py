"""Run the packaged Common Shader in a disposable Unity 6.7 Renderer 2D project."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

TESTS = Path(__file__).resolve().parent
PACK = TESTS.parents[3] / "plugins/qin-unity-skills/skills"
TOOLS = PACK / "unity-code-skill/scripts"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(PACK / "unity-shader-skill/scripts"))
from hidden_process import hidden_process_options
from common_shader import FILES, TEMPLATE, install


def prepare(project, tag):
    assets = project / "Assets" / tag
    assets.mkdir(parents=True)
    settings = project / "ProjectSettings"
    settings.mkdir()
    (settings / "ProjectVersion.txt").write_text("m_EditorVersion: 6000.7.0f1\n", encoding="utf-8")
    destination = assets.relative_to(project) / "CommonShader"
    runtime = install(project, destination)
    if install(project, destination) != runtime:
        raise RuntimeError("The second install must reuse the game copy.")
    for script in ("CommonShaderCases.cs", "CommonShaderShowcase.cs", "CommonShaderLab.cs"):
        shutil.copyfile(TESTS / "Editor" / script, assets / script)
    for name in ("TeaHouse.png", "Courier.png"):
        shutil.copyfile(PACK / "unity-shader-skill/assets/LightingLab" / name, assets / name)
    runtime_assembly = {"name": "CommonShader.Runtime", "references": ["Unity.RenderPipelines.Universal.Runtime",
                                                                     "Unity.RenderPipelines.Universal.2D.Runtime"]}
    (runtime / "CommonShader.Runtime.asmdef").write_text(json.dumps(runtime_assembly), encoding="utf-8")
    editor = {
        "name": "CommonShader.Editor", "includePlatforms": ["Editor"],
        "references": ["CommonShader.Runtime", "Unity.RenderPipelines.Core.Runtime", "Unity.RenderPipelines.Universal.Runtime"],
    }
    (runtime / "Editor/CommonShader.Editor.asmdef").write_text(json.dumps(editor), encoding="utf-8")
    assembly = {
        "name": "CommonShader.Tests", "includePlatforms": ["Editor"], "optionalUnityReferences": ["TestAssemblies"],
        "references": ["CommonShader.Runtime", "CommonShader.Editor", "Unity.RenderPipelines.Core.Runtime", "Unity.RenderPipelines.Universal.Runtime",
                       "Unity.RenderPipelines.Universal.2D.Runtime"],
    }
    (assets / "CommonShader.Tests.asmdef").write_text(json.dumps(assembly), encoding="utf-8")
    packages = {
        "com.unity.render-pipelines.universal": "17.7.0", "com.unity.test-framework": "1.9.0",
        "com.unity.modules.tilemap": "1.0.0", "com.unity.modules.ui": "1.0.0",
    }
    (project / "Packages").mkdir()
    (project / "Packages/manifest.json").write_text(json.dumps({"dependencies": packages}), encoding="utf-8")
    (settings / "ProjectSettings.asset").write_text(
        "%YAML 1.1\n%TAG !u! tag:unity3d.com,2011:\n--- !u!129 &1\n"
        "PlayerSettings:\n  m_ObjectHideFlags: 0\n  serializedVersion: 30\n  m_ActiveColorSpace: 1\n", encoding="utf-8")


def package_sources(lab):
    # The file URL must offer the entire template without a server or browser file access.
    with ZipFile(lab / "CommonShader.zip", "x") as package:
        for name in FILES:
            package.writestr(ZipInfo("CommonShader/" + name), (TEMPLATE / name).read_bytes(), ZIP_DEFLATED)


def encode_preview(lab):
    encoder = shutil.which("cwebp")
    if not encoder:
        raise RuntimeError("Install cwebp for preview encoding or omit --encode-preview for the native replay.")
    for frame in sorted(lab.glob("*.png")):
        # Keep faint highlights on black. The raw captures and map textures stay at source resolution.
        quality = 91 if "-0-" in frame.name else 76
        subprocess.run([encoder, "-quiet", "-m", "5", "-q", str(quality), "-resize", "1280", "720",
                        str(frame), "-o", str(frame.with_suffix(".webp"))], check=True, timeout=60,
                       **hidden_process_options())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--encode-preview", action="store_true")
    args = parser.parse_args()
    run = Path(os.environ["UNITY_TASK_RUN"]).resolve()
    tag = os.environ["UNITY_TEST_ASSET_TAG"]
    if Path.cwd().resolve() != run or tag != json.loads((run / "unity-task.json").read_text(encoding="utf-8"))["asset_tag"]:
        raise ValueError("Use unity_task_workspace.py exec from a newly tagged run.")
    project = run / "receiver"
    prepare(project, tag)
    output = run / "common.xml"
    command = [sys.executable, "-B", str(TOOLS / "unity_cli_daily.py"), "test", str(project), "--mode", "EditMode",
               "--no-accelerator", "--timeout", "1200", "--non-interactive", "--no-pager", "--filter", "CommonShaderCases",
               "--output", str(output), "--", "-logFile", str(run / "common.log"), "-job-worker-count", "2"]
    environment = os.environ.copy()
    if sys.platform == "darwin":
        profile = run / "profile"
        (profile / "Library/Preferences").mkdir(parents=True)
        (profile / "Library/Caches").mkdir()
        environment["CFFIXED_USER_HOME"] = str(profile)
    subprocess.run(command, env=environment, check=True, timeout=1260, **hidden_process_options())
    cases = list(ElementTree.parse(output).iter("test-case"))
    if {case.get("methodname") for case in cases} != {"LightAndMapControls", "MigrateAndReopen", "LightTheTeaHouse", "StormPlayback"} or any(case.get("result") != "Passed" for case in cases):
        raise RuntimeError(f"Expected passing Common Shader cases in {output}")
    lab = run / "lab"
    for sprite in ("TeaHouse", "Courier"):
        channels = ["Normal", "Mask"]
        if sprite == "TeaHouse":
            channels.extend(("Emission", "Ground", "Bolt"))
        for channel in channels:
            name = sprite + channel + ".png"
            if (lab / "maps" / name).read_bytes() != (project / "Assets" / tag / name).read_bytes():
                raise RuntimeError(f"Published and imported bytes differ for {name}")
    for key, count in (("normal", 9), ("mask", 5), ("hdr", 5)):
        images = {(lab / f"{key}-{state}-{step}.png").read_bytes()
                  for state in (0, 1) for step in range(count)}
        if b"" in images or len(images) != count * 2:
            raise RuntimeError(f"Missing or duplicate effect-only or full-scene frame in {key}")
    # A zero-strength effect with no visible artwork must yield the same black frame in both tabs.
    if (lab / "mask-0-0.png").read_bytes() != (lab / "hdr-0-0.png").read_bytes():
        raise RuntimeError("A scene layer leaked into a zero-strength effect")
    for view in ("mask", "full"):
        sequence = [(run / "storm" / f"{view}-{i:02}.png").read_bytes() for i in range(32)]
        if sequence[0] != sequence[-1] or sequence[0] == sequence[1] or sequence[16] in sequence[:2]:
            raise RuntimeError(f"Expected a flash, visible decay and exact return to idle in {view}")
    for key, rest, peak in (("mask", 59, 63), ("hdr", 57, 59)):
        for step, state in ((0, rest), (4, peak)):
            if (lab / f"{key}-1-{step}.png").read_bytes() != (lab / f"all-{state}.png").read_bytes():
                raise RuntimeError(f"Full scene for {key} at {step} differs from All state {state}")
    material = {(lab / f"material-{normal}{mask}{hdr}.png").read_bytes()
                for normal in range(3) for mask in range(3) for hdr in range(3)}
    if b"" in material or len(material) != 27:
        raise RuntimeError("Expected distinct Unity captures for all off, automatic and supplied map combinations")
    frames = set()
    for state in range(64):
        data = (lab / f"all-{state}.png").read_bytes()
        if not data:
            raise RuntimeError(f"Empty combined frame {state}")
        frames.add(hashlib.sha256(data).digest())
    if len(frames) != 64:
        raise RuntimeError(f"Expected 64 distinct combined frames, got {len(frames)}")
    if args.encode_preview:
        encode_preview(lab)
        package_sources(lab)
    print([case.get("fullname") for case in cases])


if __name__ == "__main__":
    main()
