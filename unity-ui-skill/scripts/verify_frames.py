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


def halo_phases(frames, x):
    # Read position from the mounted image. Five evenly spaced symbols share a fifth harmonic.
    y, column = np.mgrid[:320, :640]
    point = column + .5 - x + 1j * (159.5 - y)
    radius = np.abs(point)
    angle = np.angle(point)
    phases = []
    for harmonic, low, high in ((5, 104, 135), (1, 98, 104), (1, 94, 98)):
        band = (radius > low) & (radius < high)
        rgb = frames[:, band].astype(np.float32)
        if harmonic == 5:
            weight = rgb[:, :, 0] - rgb[:, :, 2]
        elif low == 98:
            weight = rgb[:, :, 1] - 29
        else:
            weight = rgb[:, :, 1] - rgb[:, :, 2]
        moment = np.maximum(weight, 0) @ np.exp(1j * harmonic * angle[band])
        check(np.min(np.abs(moment)) > 150, "Missing glyph, crest or inner stream")
        phases.append(np.angle(moment) / harmonic)
    return np.array(phases)


def verify_halos(root):
    folder = root / "Halo"
    frames = np.memmap(folder / "loop.rgb", "u1", mode="r").reshape(181, 320, 640, 3)[:, ::-1]
    idle = read(folder / "off.png")
    check(np.array_equal(frames[0], frames[-1]), "Halo loop does not close")
    check(np.array_equal(frames[36], read(folder / "again.png")), "Halo state survived recycle")
    controls = np.stack([read(folder / f"{name}.png") for name in ("None", "Orbit", "Flow")])
    check(np.array_equal(controls[0], frames[0]), "Disabled halo driver advanced")
    for name in ("Edge", "Detail", "Light"):
        check(delta(read(folder / f"only{name}.png"), idle) > .1, f"Invisible halo {name}")
        check(delta(read(folder / f"omit{name}.png"), frames[36]) > .1, f"Missing halo {name}")
    check(0 < delta(idle, read(folder / "half.png")) < delta(idle, frames[36]), "Abrupt halo visibility")
    t = np.arange(181) * (2 * np.pi / 180)
    drive = t + .28 * np.sin(t)
    reference = np.array([t + .28 * (np.sin(t) - .4 * np.cos(t)) / 1.16, 2 * drive, 3 * drive])
    harmonics = np.array([[5], [1], [1]])
    errors = {}
    for x, kind in ((160, "notes"), (480, "runes")):
        center = np.s_[98:222, x-62:x+62]
        check(np.all(frames[:, center[0], center[1]] == idle[center]), "Halo moved or obscured the icon")
        angles = np.unwrap(halo_phases(frames, x) * harmonics, axis=1) / harmonics
        error = np.max(np.abs(angles - reference), axis=1)
        check(np.all(error < [.05, .14, .45]) and np.all(np.diff(angles) > 0), f"Wrong {kind} path or drag {error}")
        errors[kind] = error.round(4).tolist()
        orbit, flow, inner = halo_phases(controls, x)
        check(abs(orbit[0] - orbit[2]) < .012 and abs(flow[0] - flow[1]) < .012 and abs(inner[0] - inner[1]) < .012, "Frozen halo channel moved")
        check(abs(orbit[1] - orbit[0]) > .12 and abs(flow[2] - flow[0]) > 1 and abs(inner[2] - inner[0]) > 1, "Live halo channel stalled")
    check(delta(read(root / "canvas6.png"), read(root / "canvasRune.png")) > .1, "Canvas glyph ignored")
    check(delta(read(root / "smallHalo.png"), read(root / "clippedHalo.png")) > .08, "Canvas halo clip missing")
    return dict(fps=30, samples=181, max_error_radians=errors, device=(folder / "device.txt").read_text())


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
                halo=verify_halos(first),
                elements=measure_panel(first / "Elements", ("Fire", "Frost", "Lightning")),
                feedback=measure_panel(first / "Feedback", ("Gleam", "Cooldown", "Warning")),
                orbit_2d_and_3d=depth(first / "World"))
