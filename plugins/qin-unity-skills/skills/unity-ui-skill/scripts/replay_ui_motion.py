"""Render and exercise the UI Toolkit motion gallery in two independent Unity projects."""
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
    deps["com.unity.test-framework"] = "1.9.0"
    (project / "Packages/manifest.json").write_text(json.dumps({"dependencies": deps}))
    (project / "ProjectSettings/ProjectVersion.txt").write_text(f"m_EditorVersion: {version}\n")
    assets = project / "Assets" / tag
    runtime = assets / "UIMotion"
    tests = assets / "Tests"
    shutil.copytree(HERE.parent / "assets/UIMotion", runtime)
    tests.mkdir()
    shutil.copyfile(HERE / "GalleryCapture.cs", tests / "GalleryCapture.cs")
    shutil.copyfile(HERE / "MotionTest.cs", tests / "MotionTest.cs")
    (runtime / "Motion.asmdef").write_text(json.dumps({"name": "MotionLab"}))
    (tests / "MotionTests.asmdef").write_text(json.dumps(dict(
        name="MotionTests", references=["MotionLab"], optionalUnityReferences=["TestAssemblies"])))
    env = dict(os.environ, CFFIXED_USER_HOME=str(project / "home"), DOTNET_PROCESSOR_COUNT="4",
               QIN_MOTION_OUTPUT=str(folder / "output"))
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
    expected = {"Capture"}
    if report.get("result") != "Passed" or passed != expected:
        raise ValueError(f"Check {folder / 'tests.xml'}")
    print("Passed", folder.name, report.get("passed"), flush=True)


def export(folder,tag,version):
    from zipfile import ZipFile, ZIP_DEFLATED
    project=folder/"Project"
    assets=project/"Assets"
    source=assets/tag/"UIMotion"
    (project/".motion-preview").touch()
    (assets/"Editor").mkdir(exist_ok=True)
    shutil.copyfile(HERE/"MotionExport.cs",assets/"Editor/MotionExport.cs")
    cmd=[sys.executable,"-B",str(CLI),"run",str(project),"--editor-version",version,
         "--non-interactive","--no-pager","--timeout","240","--no-tail","--log-file",str(folder/"scene.log"),
         "--","-job-worker-count","4","-executeMethod","MotionExport.Save"]
    env=dict(os.environ,CFFIXED_USER_HOME=str(project/"home"),DOTNET_PROCESSOR_COUNT="4")
    with (folder/"export.log").open("wb") as log:
        subprocess.run(cmd,cwd=project,env=env,stdout=log,stderr=subprocess.STDOUT,
                       stdin=subprocess.DEVNULL,check=True,**hidden_process_options())
    with ZipFile(folder.parent/"UIMotion.zip","x",compression=ZIP_DEFLATED) as z:
        for p in sorted(source.rglob("*")):
            if p.is_file():
                z.write(p,"Assets/UIMotion/"+p.relative_to(source).as_posix())
        for name in ("Assets/UI Motion.unity","Assets/UI Motion.unity.meta","ProjectSettings/ProjectVersion.txt",
                     "ProjectSettings/ProjectSettings.asset","ProjectSettings/EditorBuildSettings.asset",
                     "Packages/manifest.json","Packages/packages-lock.json"):
            z.write(project/name,name)


def compare(root):
    import hashlib
    import numpy as np
    from PIL import Image

    def require(ok,label):
        if not ok:
            raise ValueError(label)

    a,b=[root/p/"output" for p in ("first","second")]
    def manifest(folder):
        result={}
        for p in sorted(folder.iterdir()):
            with p.open("rb") as f:
                sha=hashlib.sha256()
                for block in iter(lambda:f.read(1024*1024), b""):
                    sha.update(block)
                result[p.name]=sha.hexdigest()
        return result

    hashes=manifest(a)
    require(hashes==manifest(b),"The raw replays differ. Inspect frames before accepting a new device.")
    def read(name):
        with Image.open(a/(name+".png")) as im:
            return np.array(im.convert("RGB"),dtype=np.int16)[164:529]
    def diff(after,before):
        return [int(np.abs((after-before)[:,x-166:x+166]).sum()) for x in (240,640,1040)]
    groups={}
    for index,name in enumerate(("touch","rewards","meters")):
        frames=np.memmap(a/f"group{index}.rgb","uint8","r",shape=(240,720,1280,3))
        require(frames.nbytes==(a/f"group{index}.rgb").stat().st_size,"Clip duration")
        full,quiet,again,half,none=[read(key+str(index)) for key in ("again","quiet","restart","half","none")]
        require(np.array_equal(full,again),name+" retained previous state after seek")
        visible=diff(full,none)
        faded=diff(half,none)
        accents=diff(full,quiet)
        require(min(accents)>10000,name+" missing accent contribution")
        require(all(.46<x/y<.54 for x,y in zip(faded,visible)),name+" alpha response")
        motion=[diff(frames[i,::-1][164:529].astype(np.int16),frames[j,::-1][164:529])
                for i,j in ((14,63),(63,132),(132,205))]
        require(min(map(min,motion))>10000,name+" frozen tile")
        require((a/("portrait-"+name+".png")).exists(),"Missing portrait view")
        groups[name]=dict(visible_delta=visible,half_delta=faded,accent_delta=accents,interval_motion=motion)

    levels=[]
    for k in range(5):
        im=read("level"+str(k))
        levels.append([int((np.max(im[:,x-166:x+166],axis=2)>110).sum()) for x in (240,640,1040)])
    require((np.diff(levels,axis=0)>0).all(),"Meter fill did not increase")
    return dict(projects=2,frames_per_group=240,hz=60,clicks_per_project=24,groups=groups,
                bright_pixels_at_quarters=levels,sha256=hashes)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--editor-version",default="6000.7.0f1")
    parser.add_argument("--portrait", action="store_true", help="Also record and compare 720 x 1280 UI clips")
    args = parser.parse_args()
    tag=os.environ.get("UNITY_TEST_ASSET_TAG","")
    parent=os.environ.get("UNITY_TASK_RUN")
    root=args.output.resolve()
    if not parent or root.parent!=Path(parent).resolve() or not re.fullmatch("UnityTest_[0-9a-f]{32}",tag):
        parser.error("Use a new direct child of an allocated Unity workspace.")
    root.mkdir()
    for label in ("first","second"):
        run(root / label, tag, args.editor_version, args.portrait)
    result = compare(root)
    if args.portrait:
        from verify_frames import verify_portrait
        for group in range(3):
            verify_portrait(root / "first/output" / f"portrait{group}.rgb")
    result["unity"]=args.editor_version
    export(root/"first",tag,args.editor_version)
    (root/"Verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print("Verified",root)


if __name__=="__main__":
    main()
