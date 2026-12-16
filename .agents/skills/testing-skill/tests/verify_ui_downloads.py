"""Check the built or downloaded videos directory with ffprobe and FFmpeg."""

import argparse
import json
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZipFile


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.files = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "download" in attrs:
            self.files.add(attrs["href"])


def decode(path):
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)
    ])
    stream, = json.loads(probe)["streams"]
    if (stream["codec_name"], stream["pix_fmt"], stream["avg_frame_rate"]) != ("h264", "yuv420p", "60/1"):
        raise ValueError(f"Unsupported format for {path}")
    key = path.stem.removesuffix("-portrait")
    if path.stem != key and (stream["width"], stream["height"]) != (720, 1280):
        raise ValueError(f"Portrait size for {path}")
    raw = path.read_bytes()
    if raw.index(b"moov") > raw.index(b"mdat"):
        raise ValueError(f"Missing fast start in {path}")
    result = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path), "-map", "0:v:0",
        "-fps_mode", "passthrough", "-f", "framemd5", "-"
    ], text=True)
    frames = [line.rpartition(",")[-1] for line in result.splitlines() if line and not line.startswith("#")]
    count = 240 * {"all": 5, "motion": 3, "frames": 2, "frames-world": 3}.get(key, 1)
    if len(frames) != count or float(stream["duration"]) != count / 60 or len(set(frames)) < 20:
        raise ValueError(f"Truncated or frozen video {path}")
    return frames


def check(folder):
    page = Links()
    page.feed((folder / "index.html").read_text(encoding="utf-8"))
    movies = sorted(folder.glob("*.mp4"))
    projects = {"UIMotion.zip": "ui-motion", "ElementFrames.zip": "element-frames",
                "CanvasAdapter.zip": "element-frames"}
    if len(movies) != 33 or page.files != {m.name for m in movies} | projects.keys() | {"ui-videos.zip"}:
        raise ValueError("Incomplete download index")
    for name, group in projects.items():
        source = Path(__file__).resolve().parents[4] / "examples" / group / name
        if (folder / name).read_bytes() != source.read_bytes():
            raise ValueError(f"Wrong project download {name}")
    with ZipFile(folder / "ui-videos.zip") as archive:
        if sorted(archive.namelist()) != [m.name for m in movies]:
            raise ValueError("Wrong video bundle contents")
        for path in movies:
            if archive.read(path.name) != path.read_bytes():
                raise ValueError(f"Download differs from bundled {path.name}")
    hashes = {path.stem: decode(path) for path in movies}
    for suffix in ("", "-portrait"):
        frames = hashes["elements" + suffix] + hashes["feedback" + suffix]
        motion = hashes["touch" + suffix] + hashes["rewards" + suffix] + hashes["meters" + suffix]
        for name, expected in (("frames", frames), ("motion", motion), ("all", frames + motion)):
            if hashes[name + suffix] != expected:
                raise ValueError(f"Bad join in {name}{suffix}")
    if hashes["frames-world"] != hashes["frames"] + hashes["world"]:
        raise ValueError("Bad depth comparison join")
    print(len(page.files), "downloads,", len(movies), "videos,", sum(map(len, hashes.values())), "frames verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    check(parser.parse_args().folder)
