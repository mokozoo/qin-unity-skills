"""Regenerate and capture the casts in fresh URP projects inside a tagged Unity task."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from xml.etree import ElementTree

from replay_fluids import CLI, run_command, native_parent, PACKAGES

HERE = Path(__file__).resolve().parent
EDITOR = "6000.7.0f1"
MODULES = {k: ("17.7.0" if v == "17.6.0" else v) for k, v in PACKAGES.items()}
MODULES["com.unity.test-framework"] = "1.9.0"
MODULES["com.unity.modules.uielements"] = "1.0.0"
SOURCES = dict(Tide="Fountain", Ward="Motes", Gate="Embers")


def unity(work, step, subject="", params=None):
    project = work/"Project"
    env = dict(os.environ, QIN_VFX_SUBJECT=subject, QIN_VFX_TRIAL="2",
               QIN_CAST_OUTPUT=str(work/"out"), CFFIXED_USER_HOME=str(work/"home"),
               UPM_CACHE_ROOT=str(work/"upm"), DOTNET_PROCESSOR_COUNT="4")
    if sys.platform == "darwin":
        # Keep IL post-processing independent of parent-directory FSEvents watchers.
        env.setdefault("DOTNET_USE_POLLING_FILE_WATCHER", "1")
        env.setdefault("DOTNET_hostBuilder__reloadConfigOnChange", "false")
    env.update(params or {})
    label = step + ("-"+subject if subject else "")
    log = work/(label+".log")
    batch = step in ("setup", "author", "scene", "player")
    args = [sys.executable, "-B", str(CLI), "run" if batch else "test", str(project),
            "--editor-version", EDITOR, "--non-interactive", "--no-pager", "--timeout", "840"]
    if batch:
        method = {"setup":"GraphTrialReplay.Configure","author":"QinParticleGraphAuthor.CreateSelected",
                  "scene":"SpellExport.Save", "player":"SpellLoadBuild.Build"}[step]
        args.extend(["--log-file", str(log), "--no-tail", "--", "-executeMethod", method])
    else:
        method = "EntryPoint" if step=="entry" else "Render"
        report = work/("entry.xml" if step=="entry" else "tests.xml")
        args.extend(["--mode", "PlayMode", "--filter", "SpellCapture."+method,
                     "--output", str(report), "--", "-logFile", str(log)])
    if step == "player" and env.get("QIN_SPELL_ANDROID") == "1":
        args.extend(["-buildTarget", "Android"])
    with tempfile.TemporaryDirectory(prefix="cast-", dir=native_parent(work)) as temp:
        env.update(TMPDIR=temp, TMP=temp, TEMP=temp)
        run_command([*args, "-job-worker-count", "4"], project, env, work/(label+"-cli.log"), timeout=910)
    if re.search("error CS[0-9]+|Shader error|Unhandled Exception", log.read_text(errors="replace")):
        raise RuntimeError("See "+str(log))
    print(work.name, step, subject, flush=True)


def receiver(work):
    work.mkdir()
    project = work/"Project"
    for folder in ("Packages","Assets/Editor","ProjectSettings"):
        (project/folder).mkdir(parents=True)
    for folder in ("home/Library/Caches","home/Library/Preferences","out"):
        (work/folder).mkdir(parents=True)
    (project/".qin-graph-trials").touch()
    (project/"ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: "+EDITOR+"\n")
    (project/"Packages/manifest.json").write_text(json.dumps(dict(dependencies=MODULES)))
    shutil.copyfile(HERE/"particle-graph-replay/GraphTrialReplay.cs", project/"Assets/Editor/GraphTrialReplay.cs")
    shutil.copytree(HERE/"particle-graph-trials", project/"Assets/Editor/GraphAuthor")
    shutil.copyfile(HERE/"SpellDriver.cs", project/"Assets/Editor/GraphAuthor/SpellDriver.cs")
    unity(work, "setup")
    if "QIN_GRAPH_TRIALS_READY" not in (work/"setup.log").read_text(errors="replace"):
        raise ValueError("URP not ready")
    lock = json.loads((project/"Packages/packages-lock.json").read_text())["dependencies"]
    for package, version in MODULES.items():
        if lock[package]["version"] != version:
            raise ValueError("Unexpected version of "+package)


def author(work, name):
    source = SOURCES[name]
    unity(work,"author",source)
    folder = work/"Project/Assets/GraphTrials"
    graph = folder/(source+"-2.vfx")
    if not graph.is_file():
        raise FileNotFoundError(graph)
    return graph

def install(work, names):
    from spell_graph import write_graphs
    base = work/"Project/Assets"
    tag = os.environ["UNITY_TEST_ASSET_TAG"]
    runtime = base/tag/"SpellLab"
    tests = base/tag/"Tests"
    dest = runtime/"Resources/QinSpells"
    dest.mkdir(parents=True,exist_ok=True)
    tests.mkdir(exist_ok=True)
    for src in (HERE.parent/"assets/SpellLab").glob("*.cs"):
        shutil.copyfile(src,runtime/src.name)
    for item in ("SpellSurface.hlsl","SpellLab.tss"):
        shutil.copyfile(HERE.parent/"assets/SpellLab"/item,dest/item)
    write_graphs(HERE.parent,dest)
    trials = base/"GraphTrials"
    if trials.is_dir():
        for item in trials.glob("*"):
            if item.is_file():
                if (dest/item.name).exists():
                    raise FileExistsError(item)
                shutil.move(str(item), dest/item.name)
    for n in names:
        if not (dest/(SOURCES[n]+"-2.vfx")).is_file():
            raise FileNotFoundError(n)
    refs = ["Unity.VisualEffectGraph.Runtime", "Unity.RenderPipelines.Universal.Runtime",
            "Unity.RenderPipelines.Core.Runtime"]
    (runtime/"Spells.asmdef").write_text(json.dumps(dict(name="Qin.Spells", references=refs)))
    (tests/"SpellCapture.asmdef").write_text(json.dumps(dict(name="Qin.Spells.Tests",
         references=["Qin.Spells",*refs],optionalUnityReferences=["TestAssemblies"])))
    for name in ("SpellCapture.cs", "SpellPacing.cs"):
        shutil.copyfile(HERE / name, tests / name)
    return runtime


def capture(work, names, extra=None):
    env = dict(SPELL_NAMES=",".join(names), QIN_SPELL_PACING="", SPELL_PROFILE="0")
    env.update(extra or {})
    unity(work,"capture",params=env)
    report = ElementTree.parse(work/"tests.xml").getroot()
    passed = [e for e in report.iter("test-case") if e.get("result")=="Passed"]
    if report.get("result")!="Passed" or len(passed)!=1:
        raise ValueError("Native cast replay failed. See tests.xml")

def project_zip(work, output):
    from zipfile import ZipFile, ZIP_DEFLATED
    assets = work/"Project/Assets"
    tag = os.environ["UNITY_TEST_ASSET_TAG"]
    lab = assets/tag/"SpellLab"
    if not (assets/"SpellLab.unity").exists():
        shutil.copyfile(HERE/"SpellExport.cs",assets/"Editor/SpellExport.cs")
        unity(work,"scene")
    if "QIN_SPELL_LAB_SAVED" not in (work/"scene.log").read_text(errors="replace"):
        raise RuntimeError("Missing scene and material binding check")
    unity(work,"entry")
    entry=ElementTree.parse(work/"entry.xml").getroot()
    passed=[e for e in entry.iter("test-case") if e.get("result")=="Passed"]
    if entry.get("result")!="Passed" or len(passed)!=1 or passed[0].get("name")!="EntryPoint":
        raise ValueError("The saved scene must cycle through all casts and accept five button clicks")
    with ZipFile(output,"x",compression=ZIP_DEFLATED) as archive:
        for src in sorted(assets.iterdir()):
            if src.name.endswith((".asset",".asset.meta",".unity",".unity.meta")):
                archive.write(src,"Assets/"+src.name)
        for src in sorted(lab.rglob("*")):
            if src.is_file():
                archive.write(src,"Assets/SpellLab/"+src.relative_to(lab).as_posix())
        for name in ("ProjectSettings/GraphicsSettings.asset","ProjectSettings/ProjectSettings.asset",
                     "ProjectSettings/EditorBuildSettings.asset","ProjectSettings/ProjectVersion.txt",
                     "ProjectSettings/QualitySettings.asset","ProjectSettings/VFXManager.asset",
                     "ProjectSettings/URPProjectSettings.asset","ProjectSettings/TimeManager.asset",
                     "Packages/manifest.json","Packages/packages-lock.json"):
            archive.write(assets.parent/name,name)
    from verify_spells import verify_archive
    verify_archive(output)
    print("Exported",output,flush=True)


def build(work):
    receiver(work)
    for subject in SOURCES:
        author(work, subject)
    install(work, list(SOURCES))


def encode_reference(work, target):
    import subprocess
    subprocess.run(["ffmpeg","-v","error","-nostdin","-n","-f","rawvideo","-video_size","960x540",
                    "-pix_fmt","rgb24","-framerate","60","-i",str(work/"out/Variant.rgb"),
                    "-vf","vflip,scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264",
                    "-crf","14","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709",
                    "-color_trc","bt709","-threads","4",str(target)],check=True)


def pacing_options(work, profile):
    return dict(QIN_SPELL_PACING=str(work / "pacing"), SPELL_PROFILE="1" if profile else "0")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path,help="Fresh direct child of UNITY_TASK_RUN")
    p.add_argument("--reference",type=Path,help="Optional fixed-seed Tide clip matching the stated camera and clock")
    p.add_argument("--single",action="store_true",help="Export one playable project without the cross-project comparison")
    p.add_argument("--workers",type=int,choices=(1,2),default=1,help="Parallel isolated project imports")
    p.add_argument("--profile", action="store_true", help="Also measure real frame intervals and managed cast work")
    p.add_argument("--baseline", type=Path, help="Require an exact match to a previous native Spell Lab report")
    args = p.parse_args()
    base = os.environ.get("UNITY_TASK_RUN")
    root = args.output.resolve()
    if (not base or root.parent != Path(base).resolve() or
            not re.fullmatch("UnityTest_[0-9a-f]{32}",os.environ.get("UNITY_TEST_ASSET_TAG",""))):
        p.error("Use a new direct child of an allocated Unity workspace.")
    if args.single and args.reference:
        p.error("Reference comparison requires the full replay.")
    if args.baseline and not args.baseline.is_file():
        p.error("Provide an existing Spell Lab Verification.json")
    from spell_study import create, NAMES
    root.mkdir()
    for d in ("plans","again"):
        (root/d).mkdir()
    for n in NAMES:
        if create(root/"plans",n)!=create(root/"again",n):
            raise ValueError("Study mismatch for "+n)
    if args.single:
        build(root/"cast")
        work = root / "cast"
        capture(work, list(SOURCES), pacing_options(work, args.profile))
        from verify_spells import verify_single
        verify_single(work, args.profile, args.baseline)
        project_zip(root/"cast",root/"SpellLab.zip")
        return

    from fit_tide import fit
    from verify_spells import clip, verify
    # Only this pilot can see fixture settings. The fit accepts decoded video and a trial render.
    pilot=root/"pilot"
    # Only project creation overlaps. Capture each completed project on its own.
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs=[pool.submit(build,work) for work in [pilot,*(root/f"rebuild{i}" for i in range(1,4))]]
        jobs[0].result()
        target=args.reference
        if not target:
            target=root/"Target.mp4"
            capture(pilot,["Tide"],dict(TIDE_INPUT="1.78,0.86"))
            encode_reference(pilot,target)
        first=fit(target)
        capture(pilot,["Tide"],dict(TIDE_INPUT=f"{first['radius_m']},{first['gather_s']}"))
        params=fit(target,(first,clip(pilot,"Variant")))
        for n in range(1,4):
            jobs[n].result()
    for n in range(1,4):
        work=root/f"rebuild{n}"
        options = pacing_options(work, args.profile and n == 1)
        options["TIDE_INPUT"] = f"{params['radius_m']},{params['gather_s']}"
        capture(work, list(SOURCES), options)
    verify(root, target, first, params, args.profile, args.baseline)
    project_zip(root/"rebuild2",root/"SpellLab.zip")


if __name__=="__main__":
    main()
