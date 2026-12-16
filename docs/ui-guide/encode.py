"""Encode the checked Unity RGB sequences for the public download page."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from videos import bundle_videos


def encode(folder, output, name, relative, expected, size, filters="vflip"):
    for project in ("first", "second"):
        path = folder / project / "output" / relative
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if path.stat().st_size != 240 * size[0] * size[1] * 3 or digest != expected[relative]:
            raise ValueError(f"Invalid replay or capture hash for {path}")
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "%dx%d" % size, "-framerate", "60", "-i", str(path), "-vf", filters,
        "-c:v", "libx264", "-threads", "5", "-preset", "fast", "-crf", "14", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", "-n", str(output / f"{name}.mp4"),
    ], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("motion", type=Path)
    parser.add_argument("output", type=Path, help="Fresh directory for the five groups in both layouts and one depth comparison")
    args = parser.parse_args()
    frames = json.loads((args.frames / "verification.json").read_text())["sequence_sha256"]
    motion = json.loads((args.motion / "Verification.json").read_text())["sha256"]
    args.output.mkdir(parents=True)
    for tall in (False, True):
        suffix = "-portrait" if tall else ""
        size = (720, 1280) if tall else (1280, 720)
        for name in ("Elements", "Feedback"):
            relative = name + ("/portrait.rgb" if tall else "/frames.rgb")
            encode(args.frames, args.output, name.lower() + suffix, relative, frames, size)
        for index, name in enumerate(("touch", "rewards", "meters")):
            relative = ("portrait" if tall else "group") + str(index) + ".rgb"
            encode(args.motion, args.output, name + suffix, relative, motion, size)
    encode(args.frames, args.output, "world", "World/frames.rgb", frames, (1088, 544),
           "vflip,scale=1280:640,pad=1280:720:0:40")
    bundle_videos(args.output)


if __name__ == "__main__":
    main()
