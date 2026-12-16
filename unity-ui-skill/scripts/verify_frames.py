"""Verify the two gallery captures, actual UI masking and world-space depth controls."""
import hashlib

import numpy as np
from PIL import Image


def check(value, label):
    if not value:
        raise ValueError(label)


def read(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def delta(a, b):
    return round(float(np.mean(np.abs(a-b))), 4)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def movie(folder, w, h):
    path = folder / "frames.rgb"
    check(path.stat().st_size == 240*h*w*3, f"Missing frames in {path}")
    frames = np.memmap(path, "u1", mode="r", shape=(240, h, w, 3))
    check(len({hashlib.sha256(f).digest() for f in frames}) == len(frames), f"Frozen frame in {path}")
    return frames[:, ::-1]


def verify_portrait(path):
    # The full sequence hashes were compared across both projects by the caller.
    check(path.stat().st_size == 240 * 1280 * 720 * 3, f"Missing portrait frames in {path}")
    frames = np.memmap(path, "u1", mode="r", shape=(240, 1280, 720, 3))[:, ::-1]
    for row, y in enumerate((315, 650, 985)):
        region = frames[:, y-140:y+140, 116:604]
        reference = region[0].astype(np.int16)
        changes = [np.abs(region[t] - reference).sum() for t in (30, 85, 145, 200)]
        check(max(changes) > 10000, f"Frozen portrait row {row} in {path}")


def measure_panel(folder, names):
    frames = movie(folder, 1280, 720)
    snapshots = {p.stem: read(p) for p in folder.glob("*.png")}
    off = snapshots["none"]
    full = snapshots["all"]
    check(np.array_equal(full, snapshots["again"]), "A layer or seed leaked across reuse")
    cases = {}
    for x, name in zip((256, 640, 1024), names):
        region = np.s_[192:550, x-169:x+169]
        center = np.s_[296:462, x-83:x+83]
        check(np.array_equal(frames[:, center[0], center[1]], np.broadcast_to(off[center], (240, 166, 166, 3))),
              f"Icon or caption changed in {name}")
        values = {}
        for key, image in snapshots.items():
            if key in ("all", "again"):
                continue
            values[key] = delta(image[region], (off if key.startswith("only") else full)[region])
        check(min(v for k, v in values.items() if k != "seed") > .025, f"Missing contribution in {name}")
        if folder.name == "Elements":
            check(values["seed"] > 1, f"Seed has no effect in {name}")
        else:
            check(values["seed"] == 0, f"The deterministic state of {name} depends on seed")
        def contribution(index, area=region):
            return delta(off[area], frames[index][area])
        check(contribution(0) < .1 and contribution(239) < .2, f"Visible boundary in {name}")
        a, b, c = (contribution(i) for i in (30, 90, 180))
        if name == "Fire":
            top = np.s_[195:248, x-118:x+118]
            bottom = np.s_[511:564, x-118:x+118]
            check(contribution(75, top) > 1.6 * contribution(75, bottom), "Check upward heat transport")
        if name == "Frost":
            check(a < contribution(45) < b and c > a*2, "Check staged frost growth")
        if name == "Lightning":
            check(delta(frames[90][region].astype(np.int16), frames[101][region]) > 3, "Frozen channel")
        if name == "Gleam":
            side = np.s_[269:485, x+132:x+170]
            check(contribution(75, side) > 2*contribution(30, side), "Sweep missed the right edge")
        if name == "Cooldown":
            check(a > b > c > contribution(210), "Cooldown did not drain")
        if name == "Warning":
            check(contribution(60) < .6*contribution(45) and contribution(60) < .6*contribution(100),
                  "Check pulse and recovery")
        cases[name] = dict(sample_delta=values, mean_delta_over_time=[a, b, c])
    return cases


def depth(root):
    movie(root, 1088, 544)
    observed = {}
    for label, y in (("back", 197), ("front", 347)):
        scene = read(root / f"{label}.png")
        gems = read(root / f"{label}Gem.png")
        rings = read(root / f"{label}Orbit.png")
        measurements = []
        for x in (272, 816):
            crop = np.s_[y-12:y+12, x-24:x+24]
            check(rings[crop].mean() > 100, f"No independent orbit at {label}")
            measurements.append(delta(scene[crop], gems[crop]))
        observed[label] = measurements
    check(observed["back"][0] > 80 and observed["back"][1] == 0 and min(observed["front"]) > 80,
          f"Wrong depth relation {observed}")
    return observed


def controls(root):
    original = read(root / "landscape.png")
    check(np.array_equal(original, read(root / "restored.png")), "Rotated control did not recover")
    clip = read(root / "clipped.png")
    check(delta(original[185:245, 130:380], clip[185:245, 130:380]) > 5, "UI Toolkit overflow escaped its clip")
    check(np.array_equal(original[:, 480:], clip[:, 480:]), "Clip affected a sibling")
    check((root / "clicks.txt").read_text() == "10", "Check control activation count")
    for i in range(6):
        image = read(root / f"canvas{i}.png")
        check(np.count_nonzero(image.max(axis=2) > 68) > 1000, f"Empty Canvas effect {i}")
    filled = []
    for step in range(5):
        frame = read(root / f"fraction{step}.png")
        # Probe halfway around each quadrant in clockwise order from twelve o'clock.
        probes = [(416, 90), (416, 269), (224, 269), (224, 90)]
        active = [bool(np.max(frame[y-3:y+4, x-3:x+4, 1]) > 125) for x, y in probes]
        check(active == [j < step for j in range(4)], f"Wrong cooldown arc at {step}/4 {active}")
        filled.append(sum(active))
    for mask in ("rectMask", "stencilMask"):
        y, x = np.where(read(root / (mask+".png")).max(axis=2) > 68)
        check((x.min(), y.min(), x.max(), y.max()) == (208, 90, 431, 269), f"Check {mask}")
    y, x = np.where(read(root / "canvas0.png").max(axis=2) > 68)
    check(y.min() < 80 and x.min() < 208 and x.max() > 431, "Unmasked control did not overflow")
    return filled


def compare(root):
    first, second = (root / key / "output" for key in ("first", "second"))
    def inventory(d):
        return {p.relative_to(d).as_posix(): digest(p) for p in sorted(d.rglob("*")) if p.is_file()}
    a, b = inventory(first), inventory(second)
    check(a == b, f"Different captures {sorted(k for k in set(a)|set(b) if a.get(k) != b.get(k))}")
    filled = controls(first)
    return dict(device=(first / "device.txt").read_text(), trials=2, fps=60, frames_per_clip=240,
                sequence_sha256={k: v for k, v in a.items() if k.endswith(".rgb")},
                cooldown_quadrants=filled, clicks_per_run=10, alpha_safe_center_px=[166, 166],
                elements=measure_panel(first / "Elements", ("Fire", "Frost", "Lightning")),
                feedback=measure_panel(first / "Feedback", ("Gleam", "Cooldown", "Warning")),
                orbit_2d_and_3d=depth(first / "World"))
