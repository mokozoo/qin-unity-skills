"""Check cold-start repeatability, image contributions and per-subject physical responses."""
import csv
import hashlib
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from motion_study import STUDIES


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path):
    with path.open() as f:
        values = [list(map(float, row)) for row in csv.reader(f)]
    require(all(math.isfinite(x) for row in values for x in row), f"Non-finite value in {path}")
    return values


def measure(name, root, frames, sample):
    trace = rows(root / "trace.csv")
    require([r[0] for r in trace] == list(range(frames)), name + " incomplete trace")
    _, x, y, z, w = zip(*trace)
    control = [float(v) for v in (root / "control.txt").read_text().strip("()").split(",")]
    if name == "Water":
        require(0 < x[0]-x[12] < (x[12]-x[24])*.45 and w[33] == 0 and w[34] == 1, "Check drop acceleration or contact")
        require(z[34] == 0 and z[-1] == 22 and .6 < max(y) < 1, "Check spray and landings")
        probes = rows(root / "field.csv")
        arrival = [next(row[0] for row in probes if abs(row[j]) > .001) for j in range(1, 5)]
        require(33 < arrival[0] < arrival[1] < arrival[2] < arrival[3], "Check outward propagation")
        require(min(row[1] for row in probes) < -.12 and max(row[1] for row in probes) > .12,
                "The centre should depress and rebound")
        require(max(map(abs, probes[-1][1:])) < .001, "Surface failed to settle")
        require(not any(rows(root / "noImpulse.csv")[0]) and control[3] == 0, "Impulse isolation failed")
        return dict(arrival_seconds=[i/60 for i in arrival], landings=int(z[-1]), apex_m=round(max(y), 4))
    if name == "Feather":
        reversals = sum((a-b)*(b-c) < 0 for a, b, c in zip(x, x[1:], x[2:]))
        require(reversals >= 3 and max(z)-min(z) > 1 and max(w)-min(w) > 1, "Missing turn or roll")
        require(control[1] - y[sample] > 1 and 3 < y[0]-y[-1] < 5, "Check gravity and drag")
        return dict(turns=reversals, height_m=round(y[sample], 4), no_gravity_m=round(control[1], 4))
    if name == "Stream":
        speed = [(b-a)*60 for a, b in zip(x[:164], x[1:165])]
        require(min(speed) > 0 and max(speed)-min(speed) > .32, "Check longitudinal field")
        require(min(z) < -.2 and max(z) > .2 and max(y)-min(y) > .7, "Check field rotation")
        require(0 == w[0] == w[-1] and max(w) == 480 and control[3] == w[sample], "Check emission or drain")
        require(abs(control[2] - z[sample]) > .02, "Twist did not affect depth")
        return dict(peak_live=int(max(w)), final_live=int(w[-1]), forward_speed=[round(min(speed), 3), round(max(speed), 3)])
    if name == "Fountain":
        require(max(z) == 63 and z[sample] == 21 and z[-1] == 0, "Check steady and pulsed populations")
        require(w[sample] == 63 and w[-1] == 84 and control[3] == 0, "Check water contacts")
        apex = max(range(141, 215), key=lambda i: x[i])
        require(180 <= apex <= 188 and 2.7 < x[apex] < 2.9 and x[235] < x[apex] * .5, "Check the arc")
        require(control[0] > x[sample] + 2 and y[177] < y[189] < y[201], "Check gravity and spread")
        return dict(apex_s=round(apex / 60 - 2.25, 3), apex_m=round(x[apex], 4),
                    primary_pulse=int(z[sample]), landings=int(w[-1]))
    require(name == "Lightning", f"Add a mechanism check for {name}")
    for hit in (53, 158):
        require(0 < x[hit-8] < x[hit-3] < x[hit] == 1 and y[hit-1] == 0, "Check leader before contact")
        require(y[hit+2] > .9 and y[hit+13] > y[hit+9] and y[hit+40] < .03, "Check return and echo")
        require(len(set(z[hit-10:hit+30])) == 1, "Channel changed during one stroke")
    require(z[53] != z[158] and min(w) > 15 and control[1] == 0, "Check channel regeneration and control")
    return dict(channels=[int(w[53]), int(w[158])], ground=[round(z[53], 4), round(z[158], 4)])


def images(root):
    def delta(first, second):
        with Image.open(root / (first + ".png")) as a, Image.open(root / (second + ".png")) as b:
            return round(sum(ImageStat.Stat(ImageChops.difference(a, b)).mean)/3, 4)
    result = {k: delta("reference", k) for k in ("seed", "control", "omitBody", "omitDetail", "omitLight")}
    result.update({"only" + k: delta("none", "only" + k) for k in ("Body", "Detail", "Light")})
    require(min(result.values()) > .05, f"Insufficient contribution {root} {result}")
    return result


def movie(path, size, frames, *, drain=False):
    digest = hashlib.sha256()
    unique = set()
    with path.open("rb") as f:
        for i in range(frames):
            data = f.read(size)
            require(len(data) == size, f"Missing frame {i} in {path}")
            digest.update(data)
            unique.add(hashlib.sha256(data).digest())
        minimum = 80 if drain else frames  # The isolated spray drains to black.
        require(not f.read(1) and len(unique) >= minimum, f"Extra bytes or repeated frames in {path}")
    return digest.hexdigest()


def compare(output, width, references):
    first, second = (Path(output) / trial / "output" for trial in ("first", "second"))
    device = (first / "device.txt").read_text()
    require(device == (second / "device.txt").read_text(), "Compare on one graphics device")
    report = dict(device=device, width=width, height=width*9//16, fps=60, trials=2, cases={})
    for name, (duration, _) in STUDIES.items():
        frames = 60 * duration
        a, b = first / name, second / name
        size = width * report["height"] * 3
        digest = movie(a / "frames.rgb", size, frames)
        require(digest == movie(b / "frames.rgb", size, frames), name + " rendered frames differ")
        require({f.name for f in a.iterdir()} == {f.name for f in b.iterdir()}, "Mismatched inventories")
        if name == "Fountain":
            isolated = movie(a / "pulse.rgb", size, 120, drain=True)
            require(isolated == movie(b / "pulse.rgb", size, 120, drain=True), "Fountain isolation differs")
        for item in a.iterdir():
            if item.suffix != ".rgb":
                require(item.read_bytes() == (b / item.name).read_bytes(), f"Changed {item}")
        sample = int((a / "sample.txt").read_text())
        report["cases"][name] = dict(frames=frames, study_sha256=references[name], rgb_sha256=digest,
                                     sample=sample, rgb_mean_abs_delta=images(a),
                                     measurements=measure(name, a, frames, sample))
        if name == "Fountain":
            report["cases"][name]["pulse_sha256"] = isolated
    return report
