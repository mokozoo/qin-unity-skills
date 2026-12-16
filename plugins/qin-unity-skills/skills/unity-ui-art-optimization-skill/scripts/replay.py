"""Prepare a tagged uGUI replay or check the native captures and matched bundles."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

from PIL import Image, ImageChops, ImageColor

from compact_ui import compact, read_png

HERE = Path(__file__).resolve().parent
ART = HERE.parent / "assets"
SIZES = (80, 96, 110)
TINTS = ("#108778", "#5854b0", "#a34266")
FACES = ("fox.png", "owl.png")


def layer(name, kind="Simple", tint="#ffffff", side=0, border=(0, 0, 0, 0)):
    return dict(file=name, type=kind, tint=tint, side=side, border=border)


def demo(folder):
    """Bake independent full-size references and supply uGUI with only the four parts."""
    frame = read_png(ART / "frame.png")
    back = read_png(ART / "back.png")
    rim, border = compact(frame, "slice")
    tile, _ = compact(back, "tile")
    rim.save(folder / "rim.png", optimize=True)
    tile.save(folder / "tile.png", optimize=True)
    for face in FACES:
        shutil.copyfile(ART / face, folder / face)
    samples = []
    for side in SIZES:
        for tint in TINTS:
            for face in FACES:
                # Tiled Image starts at bottom left. Match its phase at a partial last row.
                base = Image.new("RGBA", (side, side), "white")
                dye = ImageColor.getrgb(tint)
                for y in range(1, side - 1):
                    for x in range(1, side - 1):
                        value = back.getpixel((x % back.width, (y - side) % back.height))[0]
                        base.putpixel((x, y), tuple(round(c * value / 255) for c in dye) + (255,))
                offset = (side - 64) // 2
                base.alpha_composite(read_png(ART / face), (offset, offset))
                name = f"flat-{len(samples)}.png"
                base.save(folder / name, optimize=True)
                parts = [layer("tile.png", "Tiled", tint), layer(face, side=64),
                         layer("rim.png", "Sliced", border=border)]
                samples.append(dict(width=side, height=side, original=layer(name), parts=parts))
    return samples


def from_plan(folder, plan, halves):
    """Use copies of full, single-sprite PNGs and their own importer metadata."""
    report = json.loads(plan.read_text(encoding="utf-8"))
    mode = report["mode"]
    if halves and mode != "icon":
        raise ValueError("only fixed-aspect icons support this half-size comparison")
    samples = []
    for index, item in enumerate(report["items"]):
        source = Path(item["source"])
        if hashlib.sha256(source.read_bytes()).hexdigest() != item["sha256"]:
            raise ValueError("source changed since extraction")
        name = f"original-{index}.png"
        shutil.copyfile(source, folder / name)
        shutil.copyfile(str(source) + ".meta", folder / (name + ".meta"))
        for key in ("part", "mask"):
            if key in item:
                part = Path(item[key])
                if part.name != str(part) or part.suffix != ".png":
                    raise ValueError("expected a local part filename")
                shutil.copyfile(plan.parent / part, folder / part)
        width, height = item["original"]
        for scale in ((1, 2) if halves else (1,)):
            if mode == "icon":
                side = item["size"][0]
                if width % scale or side % scale:
                    raise ValueError("fractional icon size")
                parts = [layer(item["mask"], tint=item["tint"]), layer(item["part"], side=side // scale)]
            else:
                parts = [layer(item["part"], {"slice": "Sliced", "tile": "Tiled"}[mode], border=item["border"])]
            samples.append(dict(width=width // scale, height=height // scale, original=layer(name), parts=parts))
    if not samples:
        raise ValueError("no accepted source images")
    return samples


def verify(folder, results):
    group = json.loads((folder / "probe.json").read_text(encoding="utf-8"))
    samples = group["samples"]
    for label, names in (("before", {sample["original"]["file"] for sample in samples}),
                         ("after", {p["file"] for sample in samples for p in sample["parts"]})):
        size = sum((folder / name).stat().st_size for name in names)
        bundle = (results / label / "art").stat().st_size
        print(f"{label} textures={len(names)} pngBytes={size} bundleBytes={bundle}")
    worst = 0
    for i, sample in enumerate(samples):
        after = read_png(results / f"{i}-after.png")
        if after.size != (sample["width"], sample["height"]) or after.getcolors(1) is not None:
            raise ValueError(f"missing content at sample {i}")
        for label in (("before", "source") if group["keepImports"] else ("before",)):
            before = read_png(results / f"{i}-{label}.png")
            if before.size != after.size:
                raise ValueError("capture dimensions differ")
            delta = ImageChops.difference(before, after)
            peak = max(end for start, end in delta.getextrema())
            r, g, b, a = delta.split()
            maximum = ImageChops.lighter(ImageChops.lighter(r, g), ImageChops.lighter(b, a))
            count = after.width * after.height - maximum.histogram()[0]
            print(f"sample={i} reference={label} differingPixels={count} maxDelta={peak}")
            if label == "before":
                worst = max(worst, peak)
    if not samples:
        raise ValueError("no samples verified")
    if worst:
        raise SystemExit(f"Imported appearance changed by up to {worst}/255. Review before use.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "verify"))
    parser.add_argument("--plan", type=Path, help="Local plan.json from compact_ui.py")
    parser.add_argument("--half", action="store_true", help="Also test icons at half size")
    parser.add_argument("--astc", action="store_true", help="Use ASTC 4x4 for the proposed parts")
    args = parser.parse_args()
    run = Path(os.environ["UNITY_TASK_RUN"]).resolve()
    tag = os.environ["UNITY_TEST_ASSET_TAG"]
    if not tag.startswith("UnityTest_") or not tag.isidentifier():
        parser.error("use a tagged scratch run")
    root = run / "Project" / "Assets" / tag
    folder = root / "art"
    if args.operation == "verify":
        verify(folder, run / "results" / "art")
        return
    if not args.plan and (args.half or args.astc):
        parser.error("supply a local plan for non-demo options")
    folder.mkdir(parents=True, exist_ok=False)
    samples = from_plan(folder, args.plan, args.half) if args.plan else demo(folder)
    data = dict(samples=samples, keepImports=bool(args.plan), compressParts=args.astc)
    (folder / "probe.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    editor = root / "Editor"
    editor.mkdir(exist_ok=True)
    with (editor / "UiArtProbe.cs").open("xb") as target:
        target.write((HERE / "UiArtProbe.cs").read_bytes())


if __name__ == "__main__":
    main()
