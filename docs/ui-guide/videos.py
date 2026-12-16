"""Build the public UI downloads from verified group encodes. Keep derived files out of Git."""

import hashlib
import os
import shutil
import subprocess
from html import escape
from pathlib import Path
from string import Template
from urllib.request import urlopen
from zipfile import ZipFile


RELEASE = "https://github.com/qinbatista/qin-unity-skills/releases/download/ui-effects-1/"
POSTERS_HASH = "cfbcceba5710a38defd26be7c47e676339792015ef4659e79ebd714921ee98e6"
VIDEO_HASH = "ddbd5820cb30dc02ceb1c324605ec43f7ab768757b30357e85a40a3eb0e9f296"
HERE = Path(__file__).resolve().parent
EXAMPLES = HERE.parents[1] / "examples"
GROUPS = {
    "elements": ("Elemental borders", ("Fire", "Frost", "Lightning")),
    "feedback": ("State feedback", ("Gleam", "Cooldown", "Warning")),
    "touch": ("Touch feedback", ("Pulse", "Favorite", "Unlock")),
    "rewards": ("Reward reveals", ("Coin rush", "Prism card", "Rank up")),
    "meters": ("Live meters", ("Damage trail", "Mana pool", "Overcharge")),
}


def media(folder, *args, data=None):
    from imageio_ffmpeg import get_ffmpeg_exe
    subprocess.run([get_ffmpeg_exe(), "-nostdin", "-v", "error", "-xerror", "-y", *args],
                   cwd=folder, input=data, check=True)


def join(folder, name, clips):
    # All clips start on a keyframe and have the same clock, codec and geometry.
    playlist = "".join(f"file 'file:{clip}.mp4'\n" for clip in clips)
    media(folder, "-protocol_whitelist", "file,pipe,fd", "-f", "concat", "-safe", "0",
          "-i", "pipe:0", "-c", "copy", "-movflags", "+faststart", name + ".mp4",
          data=playlist.encode())


def clip_name(label):
    return label.lower().replace(" ", "-") + ".mp4"


def bundle_videos(folder):
    films = ["world.mp4", "frames-world.mp4"]
    for suffix in ("", "-portrait"):
        groups = [key + suffix for key in GROUPS]
        films.extend(group + ".mp4" for group in groups)
        for name, clips in (("all", groups), ("frames", groups[:2]), ("motion", groups[2:])):
            join(folder, name + suffix, clips)
            films.append(name + suffix + ".mp4")
    join(folder, "frames-world", ["elements", "feedback", "world"])

    for index, (key, (_, names)) in enumerate(GROUPS.items(), 1):
        media(folder, "-ss", "1.32", "-i", key + ".mp4", "-frames:v", "1", "-q:v", "2", key + ".jpg")
        for col, label in enumerate(names):
            # Keep the glow and label within the original slot, without rescaling the control.
            crop = f"384:400:{64+384*col}:176" if index <= 2 else f"400:432:{40+400*col}:144"
            filename = clip_name(label)
            media(folder, "-i", key + ".mp4", "-vf", "crop=" + crop, "-c:v", "libx264",
                  "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart", filename)
            films.append(filename)
    with ZipFile(folder / "ui-videos.zip", "x") as archive:
        for filename in sorted(films):
            archive.write(folder / filename, filename)
    with ZipFile(folder / "posters.zip", "x") as archive:
        for key in sorted(GROUPS):
            archive.write(folder / (key + ".jpg"), key + ".jpg")


def unpack(folder, name, digest, suffix):
    bundle = folder / name
    local = os.environ.get("UI_VIDEO_RELEASE")
    source = (Path(local) / name).open("rb") if local else urlopen(RELEASE + name, timeout=90)
    with source, bundle.open("wb") as out:
        shutil.copyfileobj(source, out)
    if hashlib.sha256(bundle.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{name} does not match the reviewed release")
    with ZipFile(bundle) as archive:
        for item in archive.namelist():
            if Path(item).name != item or not item.endswith(suffix):
                raise ValueError(f"Unexpected archive entry {item}")
            archive.extract(item, folder)
        return len(archive.namelist())


def build_videos(folder, revision):
    folder.mkdir(parents=True, exist_ok=True)
    count = unpack(folder, "ui-videos.zip", VIDEO_HASH, ".mp4")
    unpack(folder, "posters.zip", POSTERS_HASH, ".jpg")
    (folder / "posters.zip").unlink()
    bundle = folder / "ui-videos.zip"
    sections = []
    for index, (key, (title, names)) in enumerate(GROUPS.items(), 1):
        links = [f'<a download href="{clip_name(label)}">{label}</a>' for label in names]
        sections.append(f"""<section class="group" id="{key}">
          <video controls playsinline loop preload="none" poster="{key}.jpg" aria-label="{title}" src="{key}.mp4"></video>
          <div><small>0{index} &nbsp; / &nbsp; 04 s</small><h2>{title}</h2>
          <p class="row"><a href="{key}.mp4" download>Landscape</a>
          <a href="{key}-portrait.mp4" download>Portrait</a></p>
          <small>Individual MP4s</small><div class="row">{"".join(links)}</div></div>
        </section>""")

    for project, files in (("element-frames", ("ElementFrames.zip", "CanvasAdapter.zip")),
                           ("ui-motion", ("UIMotion.zip",))):
        for filename in files:
            shutil.copyfile(EXAMPLES / project / filename, folder / filename)
    page = Template((HERE / "videos.html").read_text(encoding="utf-8"))
    (folder / "index.html").write_text(page.substitute(
        revision=escape(revision), groups="\n".join(sections),
        size=f"{bundle.stat().st_size / 1_000_000:.1f}", count=count), encoding="utf-8")
