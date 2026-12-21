"""Check matched lossless Player captures. All regions and thresholds belong to the receiver."""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageChops


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value, low, high):
    require(type(value) in (int, float) and math.isfinite(value) and low <= value <= high,
            f"Expected a finite value in [{low}, {high}]")
    return value


def rectangle(box, size):
    x, y, width, height = box
    require(all(type(v) is int for v in box) and min(x, y) >= 0 and min(width, height) > 0
            and x + width <= size[0] and y + height <= size[1], f"Invalid region {box}")
    return x, y, x + width, y + height


def read_frame(folder, name, size):
    path = (folder / name).resolve()
    require(path.is_relative_to(folder), "Frame outside capture directory")
    with Image.open(path) as frame:
        require(frame.format == "PNG" and frame.mode in ("RGB", "RGBA") and frame.size == size,
                f"Expected matching RGB or opaque RGBA PNG at {size}: {name}")
        if frame.mode == "RGBA":
            require(frame.getextrema()[3] == (255, 255), f"Composite over the actual backdrop first: {name}")
        return frame.convert("RGB")


def count(image, threshold):
    return sum(image.histogram()[threshold:])


def maximum(rgb):
    r, g, b = rgb.split()
    return ImageChops.lighter(r, ImageChops.lighter(g, b))


def move_probe(folder, sample, size, cutoff):
    # One source only on an otherwise dark receiver. Include all pixels in the spill count.
    box = rectangle(sample["allowed"], size)
    centers = []
    spill = []
    for key in ("left", "right"):
        frame = read_frame(folder, sample[key], size).convert("L")
        crop = frame.crop(box)
        lit = count(crop, cutoff)
        require(lit >= number(sample["minPixels"], 1, size[0] * size[1]), "Moved source disappeared")
        spill.append(count(frame, cutoff) - lit)
        thresholded = crop.point(lambda v: v if v >= cutoff else 0)
        columns = [sum(thresholded.crop((x, 0, x+1, crop.height)).histogram()[1:]) for x in range(crop.width)]
        centers.append(box[0] + sum(i*v for i, v in enumerate(columns)) / lit)
    dx = centers[1] - centers[0]
    require(dx >= number(sample["minDx"], .01, size[0]), "Source did not move right")
    require(max(spill) <= number(sample["maxSpill"], 0, size[0] * size[1]), "Source spilled outside its receiver")
    return dict(dx=round(dx, 3), spill=spill)


def verify(folder, plan):
    folder = Path(folder).resolve(strict=True)
    size = tuple(plan["size"])
    require(len(size) == 2 and all(type(i) is int and i > 0 for i in size), "Invalid viewport")
    threshold = plan["threshold"]
    require(type(threshold) is int and 1 <= threshold <= 255, "Invalid 8-bit threshold")
    frames = {k: read_frame(folder, plan[k], size) for k in ("on", "without", "only", "flat", "dark", "restored")}
    on = frames["on"].convert("L")
    off = frames["without"].convert("L")
    isolated = frames["only"].convert("L")
    relief = maximum(ImageChops.difference(frames["only"], frames["flat"]))
    drift = maximum(ImageChops.difference(frames["on"], frames["restored"]))
    noise = count(maximum(frames["dark"]), threshold)
    reset = count(drift, threshold)
    limit = size[0] * size[1]
    require(noise <= number(plan["maxDark"], 0, limit), "Unexpected residual light")
    require(reset <= number(plan["maxDrift"], 0, limit), "Restoration drift")
    regions = {}
    boxes = set()
    require(plan["regions"], "Supply the complete receiver inventory")
    for probe in plan["regions"]:
        name = probe["name"]
        box = rectangle(probe["box"], size)
        require(isinstance(name, str) and name.strip() and name not in regions and box not in boxes,
                "Duplicate or missing receiver identity")
        boxes.add(box)
        a, b = on.crop(box), off.crop(box)
        area = a.width * a.height
        gain = sum(i*(x-y) for i, (x, y) in enumerate(zip(a.histogram(), b.histogram()))) / area
        visible = count(ImageChops.subtract(a, b), threshold)
        energy = count(isolated.crop(box), threshold)
        normal = count(relief.crop(box), threshold)
        require(gain >= number(probe["minGain"], .001, 255) and
                visible >= number(probe["minVisible"], 1, area), f"{name}: missing in normal play")
        require(energy >= number(probe["minOnly"], 1, area), f"{name}: missing isolated source")
        require(normal >= number(probe["minNormal"], 1, area), f"{name}: no normal response")
        regions[name] = dict(gain=round(gain, 4), visible=visible, only=energy, normal=normal)
    result = dict(dark=noise, drift=reset, regions=regions)
    if "move" in plan:
        result["move"] = move_probe(folder, plan["move"], size, threshold)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.frames, json.loads(args.plan.read_text(encoding="utf-8"))), ensure_ascii=False))
    except (KeyError, OSError, ValueError, TypeError) as error:
        parser.exit(1, f"Lighting verification failed: {error}\n")
