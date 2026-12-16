"""Measure a trusted Spell Lab export in a clean standalone player. No benchmark code ships in the export."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from replay_fluids import native_parent, run_command
from replay_spells import EDITOR, unity
from verify_spells import verify_archive

FIXTURE = Path(__file__).resolve().parent / "spell-load"
sys.path.insert(0, str(FIXTURE))
from variants import apply, OPTIONS
from results import compare, summarize, startup_report, mixed_report


def prepare(work, archive, android, headers):
    verify_archive(archive, check_limits=False)  # Allow the released continuous-capacity control.
    project = work / "Project"
    work.mkdir()
    for name in ("home/Library/Caches", "home/Library/Preferences", "out"):
        (work / name).mkdir(parents=True)
    with ZipFile(archive) as package:
        package.extractall(project)
    tag = project / "Assets" / os.environ["UNITY_TEST_ASSET_TAG"]
    (tag / "Editor").mkdir(parents=True)
    (project / ".qin-spell-load").touch()
    shutil.copyfile(FIXTURE / "SpellLoad.cs", tag / "SpellLoad.cs")
    shutil.copyfile(FIXTURE / "SpellLoadBuild.cs", tag / "Editor/SpellLoadBuild.cs")
    if not android:
        shutil.copyfile(FIXTURE / "SpellSweep.cs", tag / "SpellSweep.cs")
        shutil.copyfile(FIXTURE / "SpellMixed.cs", tag / "SpellMixed.cs")
        plugins = tag / "Plugins"
        plugins.mkdir()
        subprocess.run(["xcrun", "clang++", "-std=c++17", "-fobjc-arc", "-O2", "-bundle",
                        "-framework", "Metal", "-framework", "Foundation", "-I" + str(headers),
                        "-fmodules-cache-path=" + str(work / "clangcache"), str(FIXTURE / "SpellMeter.mm"),
                        "-o", str(plugins / "SpellMeter.bundle")], check=True, cwd=work)
    return project / "Assets/SpellLab/Resources/QinSpells"


def build(work, android):
    params = dict(QIN_SPELL_PLAYER=str(work), QIN_SPELL_ANDROID="1" if android else "0")
    if android:
        params["GRADLE_USER_HOME"] = str(work / "gradle")
    unity(work, "player", params=params)
    if "SPELL_PLAYER_READY" not in (work / "player.log").read_text(errors="replace"):
        raise RuntimeError("Missing player build confirmation")


def play(work, name, sweep, startup=""):
    output = work / name
    output.mkdir()
    app = work / "SpellLoad.app/Contents/MacOS/SpellLoad"
    with tempfile.TemporaryDirectory(prefix="play-", dir=native_parent(work)) as tmp:
        env = dict(os.environ, QIN_SPELL_STARTUP=startup, QIN_SPELL_RESULT=str(output),
                   QIN_SPELL_SWEEP="1" if sweep else "0", QIN_SPELL_MIXED="1" if name == "mixed" else "0",
                   CFFIXED_USER_HOME=str(work / "home"), TMPDIR=tmp, TEMP=tmp, TMP=tmp)
        run_command([str(app), "-batchmode", "-force-metal", "-screen-width", "960", "-screen-height",
                     "540", "-logFile", str(output / "player.log")], work, env, output / "process.log", timeout=480)
    if name == "mixed":
        return mixed_report(output)
    if startup:
        return startup_report(output)
    return summarize(output, sweep)


def measure_launches(work, reference):
    results = []
    for i, mode in enumerate(("cold", "warm", "warm", "cold", "cold", "warm")):
        row = play(work, f"launch-{i}", False, mode)
        if row["rgb_sha256"] != reference:
            raise ValueError("Startup changed Tide")
        results.append(dict(mode=mode, **row))
    (work / "Startup.json").write_text(json.dumps(results, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("archive", type=Path, help="Trusted locally generated SpellLab.zip")
    parser.add_argument("--baseline", type=Path, help="Prior full player report for the same host")
    parser.add_argument("--android", action="store_true", help="Build the ARM64 Vulkan device probe only")
    parser.add_argument("--mixed", action="store_true", help="Run the 60-second mixed cast test only")
    parser.add_argument("--startup", action="store_true", help="Compare three cold and three preloaded processes")
    parser.add_argument("--variants", action="store_true", help="Also measure alternative surface calculations")
    parser.add_argument("--headers", type=Path, default=Path("/Applications/Unity/Hub/Editor") /
                        EDITOR / "Unity.app/Contents/Resources/PluginAPI")
    args = parser.parse_args()
    work = args.output.resolve()
    base = os.environ.get("UNITY_TASK_RUN")
    if (not base or work.parent != Path(base).resolve() or work.exists() or
            not re.fullmatch("UnityTest_[0-9a-f]{32}", os.environ.get("UNITY_TEST_ASSET_TAG", ""))):
        parser.error("Choose a fresh direct child of the tagged Unity workspace.")
    if args.mixed and (args.variants or args.startup):
        parser.error("Run the mixed case in a separate player.")
    if args.android and (args.variants or args.baseline or args.startup or args.mixed):
        parser.error("Desktop comparisons require the Metal player.")
    if not args.android and sys.platform != "darwin":
        parser.error("This GPU probe uses the macOS Metal command queue.")
    resources = prepare(work, args.archive, args.android, args.headers)
    build(work, args.android)
    if args.android:
        print("Built", work / "SpellLoad.apk")
        return
    if args.mixed:
        result = play(work, "mixed", False)
        if args.baseline:
            prior = json.loads(args.baseline.read_text())
            if any(prior[k] != result[k] for k in ("device", "rgb_sha256")):
                raise ValueError("Mixed player device or image drift")
        (work / "Mixed.json").write_text(json.dumps(result, indent=2) + "\n")
        print("Verified", work / "Mixed.json")
        return
    reports = {"playback": play(work, "playback", False), "reference": play(work, "reference", True)}
    if args.startup:
        measure_launches(work, reports["playback"]["captures"]["Tide-1"])
    if args.variants:
        source = (resources / "SpellSurface.hlsl").read_text()
        for name in OPTIONS[1:]:
            apply(resources, source, name)
            build(work, False)
            reports[name] = play(work, name, True)
    compare(work, reports, args.baseline)


if __name__ == "__main__":
    main()
