"""Fixture-specific image, input and authoring checks for Spell Lab."""
import hashlib
import json
import re
from xml.etree import ElementTree
import numpy as np

from fit_tide import match
from spell_study import NAMES


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for data in iter(lambda:f.read(1024*1024), b""):
            h.update(data)
    return h.hexdigest()


def clip(work,name):
    path=work/"out"/(name+".rgb")
    frames=42 if name.endswith("-probes") else 217
    check(path.stat().st_size==frames*960*540*3,"Unexpected frame count for "+str(path))
    return np.memmap(path,dtype=np.uint8,mode="r",shape=(frames,540,960,3))[:,::-1]


def dif(a,b):
    return np.abs(a.astype(np.int16)-b).sum(axis=(-1,-2,-3))


def analyze(work,name):
    frames=clip(work,name)
    idle=frames[0]
    strength=np.array([dif(frame,idle) for frame in frames])
    visible=np.flatnonzero(strength)
    check(len(visible)>180 and 0<visible[0]<20 and 190<visible[-1]<215,name+" onset or retirement")
    jump=np.max(np.abs(np.diff(strength)))/strength.max()
    check(jump<.15,name+" abrupt envelope")
    check(all(dif(frames[k],frames[k-1])>5000 for k in range(35,178)),name+" frozen hold")
    full=frames[[76,92,115]]
    probes=clip(work,name+"-probes")
    keys=["field","omit_field","form","omit_form","accents","omit_accents","particles","omit_particles",
          "seed","material_time","driver","reuse"]
    scores={}
    for i,key in enumerate(keys):
        x=probes[3*i:3*i+3]
        delta=dif(x,idle if i<8 and i%2==0 else full)
        if key=="reuse":
            check(delta.max()==0,name+" stale state on restart")
        else:
            check(delta.min()>2500, f"{name} {key} missing at one or more ticks: {delta}")
        if key in ("field","form","accents","particles"):
            check(dif(x[1:],x[:-1]).min()>2500,name+" frozen "+key)
        scores[key]=delta.tolist()
    for offset in (36,39):
        a,b,c=dif(probes[offset:offset+3],idle)
        check(a>b>c and c==0,name+" cancellation must fade back to rest")
    vertices,count,api,device=(work/"out"/(name+".txt")).read_text().split(",")
    check(int(count)>0 and int(vertices)>0,name+" empty population")
    return dict(first_tick=int(visible[0]),last_tick=int(visible[-1]),peak_tick=int(strength.argmax()),
                max_energy_step=round(float(jump),6),peak_vertices=int(vertices),peak_particles=int(count),
                renderer=api+" / "+device,absolute_rgb_delta_at_76_92_115=scores)


MASKS = {"Fountain-2.vfx": "Droplet-mask.png", "Motes-2.vfx": "Motes-mask.png",
         "Embers-2.vfx": "Embers-mask.png"}
CAPACITIES = {"Fountain-2.vfx": 48, "Motes-2.vfx": 56, "Embers-2.vfx": 40}


def verify_bindings(graphs, ids, check_limits=True):
    check(set(graphs) == set(MASKS), "Unexpected Spell Lab graph set")
    for name, mask in MASKS.items():
        # A stale GUID elsewhere in the YAML cannot validate the active texture input.
        slots = re.findall(r"m_SerializableObject: '(\{[^\n]*\})'\s+m_Space: -?\d+\s+"
                           r"m_Property:\s+name: _BaseMap\s", graphs[name])
        bound = [json.loads(slot).get("obj") for slot in slots]
        check(mask in ids and bound == [{"fileID": 2800000, "guid": ids[mask], "type": 3}],
              name + " missing its own " + mask)
        if check_limits:
            capacities = re.findall(r"^  capacity: (\d+)$", graphs[name], re.M)
            check(capacities == [str(CAPACITIES[name])], name + " unexpected burst capacity")


def verify_archive(path, check_limits=True):
    from zipfile import ZipFile
    prefix = "Assets/SpellLab/Resources/QinSpells/"
    with ZipFile(path) as archive:
        graphs = {key: archive.read(prefix + key).decode() for key in MASKS}
        ids = {}
        for mask in MASKS.values():
            check(archive.getinfo(prefix + mask).file_size > 0, "Empty " + mask)
            meta = archive.read(prefix + mask + ".meta").decode()
            match = re.search(r"^guid: ([0-9a-f]{32})$", meta, re.M)
            check(match, "Missing mask GUID " + mask)
            ids[mask] = match[1]
        check(len(set(ids.values())) == len(ids), "Duplicate mask identity")
        verify_bindings(graphs, ids, check_limits)


def inspect_project(work):
    cases=list(ElementTree.parse(work/"tests.xml").iter("test-case"))
    check(len(cases)==1 and cases[0].get("result")=="Passed","Missing Play Mode evidence")
    assets=work/"Project/Assets"
    folder,=assets.glob("UnityTest_*/SpellLab/Resources/QinSpells")
    hashes={}
    guids={}
    for ext in ("vfx","shadergraph","png"):
        paths=sorted(folder.glob("*."+ext))
        check(len(paths)==3,"Expected three freshly authored "+ext+" assets")
        for path in paths:
            hashes[path.name]=digest(path)
            guid=re.search(r"^guid: ([0-9a-f]{32})$",path.with_name(path.name+".meta").read_text(),re.M)
            check(guid,"Missing Unity ID "+path.name)
            guids[path.name]=guid[1]
            if ext=="vfx":
                source=path.read_text()
                for key in ("m_ExposedName: Driver","shaderGraph: {fileID:","_BaseMap","m_Topology",
                            "Operator.PeriodicTotalTime", "Operator.Sine"):
                    check(key in source,path.name+" disconnected "+key)
    verify_bindings({path.name: path.read_text() for path in folder.glob("*.vfx")}, guids)
    return dict(graph_and_mask_guids=guids,asset_sha256=hashes,
                rgb_sha256={path.name:digest(path) for path in sorted((work/"out").glob("*.rgb"))})


def compare_baseline(trial, source):
    if source is None:
        return
    reference = json.loads(source.read_text())
    check((reference.get("unity"), reference.get("urp"), reference.get("fps")) == ("6000.7.0f1", "17.7.0", 60),
          "Incompatible Spell Lab baseline")
    for expected in reference["independent_projects"]:
        for name in NAMES:
            # The optional fitted film has its own reference. Compare the three standard briefs.
            for suffix in (".rgb", "-probes.rgb"):
                key = name + suffix
                check(trial["rgb_sha256"][key] == expected["rgb_sha256"][key], "Baseline drift in " + key)
        for key, value in trial["asset_sha256"].items():
            if key.endswith((".shadergraph", ".png")):
                check(value == expected["asset_sha256"][key], "Baseline drift in " + key)
    check(bool(reference["independent_projects"]), "Empty Spell Lab baseline")


def verify_single(work, profile=False, baseline=None):
    from spell_pacing import verify_pacing
    trial = inspect_project(work)
    compare_baseline(trial, baseline)
    result = dict(unity="6000.7.0f1", urp="17.7.0", fps=60, frames_per_cast_including_rest=217,
                  independent_projects=[trial], casts={name: analyze(work, name) for name in NAMES},
                  pacing=[verify_pacing(work, profile)])
    (work.parent / "Verification.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def verify(root, target, first, params, profile=False, baseline=None):
    from spell_pacing import verify_pacing
    works=[root/f"rebuild{i}" for i in (1,2,3)]
    trials=[inspect_project(w) for w in works]
    check(len(trials[0]["rgb_sha256"])==7,"Expected three casts, three control sets and a recovered take")
    check(all(r["rgb_sha256"]==trials[0]["rgb_sha256"] for r in trials),"Raw captures differ")
    for name in trials[0]["graph_and_mask_guids"]:
        check(len({r["graph_and_mask_guids"][name] for r in trials})==3,"Reused Unity asset ID "+name)
        if not name.endswith(".vfx"):
            check(len({r["asset_sha256"][name] for r in trials})==1,"Mask or shader changed "+name)
    compare_baseline(trials[0], baseline)
    pacing = [verify_pacing(w, profile and i == 0) for i, w in enumerate(works)]
    measurements=[{key:analyze(w,key) for key in NAMES} for w in works]
    check(measurements[1:]==measurements[:1]*2,"Population or timing changed")
    result=dict(unity="6000.7.0f1",urp="17.7.0",fps=60,frames_per_cast_including_rest=217,
        button_checks_per_project=5,independent_projects=trials,casts=measurements[0],pacing=pacing,
        reference_sha256=digest(target),initial_fit=first,refined_fit=params,
        fit_frames=14,held_frames=29,
        comparison=match(target,clip(works[0],"Variant"),clip(works[0],"Tide")))
    (root/"Verification.json").write_text(json.dumps(result,indent=2)+"\n")
    print("Three independent creations and comparison passed",flush=True)
    return result
