"""Check actual player samples, never interpreting missing GPU timing as zero cost."""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

CASTS = ("Tide", "Ward", "Gate")
RGB = 960 * 540 * 3
TICKS = (60, 96, 154)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def percentiles(series):
    return dict(zip(("p50", "p95", "p99", "max"),
                    np.round(np.percentile(series, (50, 95, 99, 100)), 2).tolist()))


def playback(rows, mode):
    ticks = [int(row["tick"]) for row in rows]
    check([int(r["frame"]) for r in rows] == list(range(len(rows))), "Incomplete frame log")
    if mode == "live":
        check(len(rows) > 2 and ticks[0] == 0 and ticks[-1] == 216 and min(np.diff(ticks)) >= 0,
              "Incomplete elapsed playback")
    else:
        check(ticks == list(range(int(mode == "stagger"), 217)), "Fixed clock drift")
    # The first sample measures Cast, except when the scene already contains staggered casts.
    frames = rows if mode == "stagger" else rows[1:]
    wall = np.array([int(row["frame_us"]) for row in frames])
    cpu = np.array([int(row["cpu_us"]) for row in frames])
    check(wall.min() >= 0 and wall.max() > 0 and cpu.min() >= 0 and max(int(r["vertices"]) for r in frames) > 0,
          "Missing rendering workload")
    result = dict(frames=len(wall), interval_us=percentiles(wall), over_16667=int((wall > 16667).sum()),
                  over_33333=int((wall > 33333).sum()))
    if mode != "live":
        result["advance_us"] = percentiles(cpu)
    if mode != "stagger":
        result["start_us"] = int(rows[0]["frame_us"])
    return result


def metal(rows):
    check([int(r["tick"]) for r in rows] == [t for t in TICKS for _ in range(40)], "Missing GPU samples")
    gpu = np.array([float(r["gpu_us"]) for r in rows])
    check(np.isfinite(gpu).all() and gpu.min() > 0, "Unresolved GPU timestamp or split command buffer")
    return {"camera_us": percentiles(gpu), "per_tick_median_us": np.median(gpu.reshape(3, 40), axis=1).round(2).tolist()}


def pictures(path):
    data = path.read_bytes()
    check(len(data) == len(TICKS) * RGB, "Incomplete capture " + path.name)
    frames = np.frombuffer(data, "u1").reshape(len(TICKS), RGB)
    check(all(np.ptp(frame) > 0 for frame in frames) and
          all(np.count_nonzero(a != b) > 1000 for a, b in zip(frames, frames[1:])),
          "Blank or frozen capture " + path.name)
    return hashlib.sha256(data).hexdigest()


def startup_report(output):
    check((output / "done.txt").read_text() == "complete", "Missing first-use evidence")
    with (output / "samples.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    return dict(prepare_us=int((output / "prepare_us.txt").read_text()),
                rgb_sha256=pictures(output / "Tide-1.rgb"), **playback(rows, "first"))


def summarize(output, sweep):
    check((output / "done.txt").read_text() == "complete", "Incomplete player")
    info = (output / "device.txt").read_text().splitlines()
    check(len(info) == 5 and info[2] in ("Metal", "Vulkan"), "Unsupported or missing device")
    with (output / ("gpu.csv" if sweep else "samples.csv")).open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if sweep:
        check([int(row["index"]) for row in rows] == list(range(1, 721)), "Missing Metal event")
    casts, hashes = {}, {}
    for name in CASTS:
        for count in ((1, 30) if sweep else (1, 10, 30)):
            key = f"{name}-{count}"
            hashes[key] = pictures(output / (key + ".rgb"))
            subset = [r for r in rows if r["ability"] == name and int(r["count"]) == count]
            if sweep:
                casts[key] = metal(subset)
            else:
                modes = ["first", "repeat", "live"] + (["stagger"] if count == 30 else [])
                casts[key] = {mode: playback([r for r in subset if r["mode"] == mode], mode) for mode in modes}
    report = dict(device=info[:4], captures=hashes, casts=casts)
    if not sweep:
        report["allocation_counter"] = info[4] == "True"
    (output / "Result.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def compare(work, reports, baseline=None):
    ref = reports["playback"]
    for key, report in reports.items():
        check(ref["device"] == report["device"], "Device mismatch")
        if key == "reference":
            for name, digest in report["captures"].items():
                check(digest == ref["captures"][name], "GPU probe changed " + name)
    if baseline:
        expected = json.loads(Path(baseline).read_text())["playback"]
        check(ref["device"] == expected["device"], "Incompatible reference device")
        for name, digest in expected["captures"].items():
            check(ref["captures"].get(name) == digest, "Player baseline drift in " + name)
        check(ref["captures"] == expected["captures"], "Incomplete reference captures")
    (work / "Player.json").write_text(json.dumps(reports, indent=2) + "\n")
    print("Verified", work / "Player.json")


def mixed_report(output):
    check((output / "done.txt").read_text() == "complete", "Incomplete mixed player")
    device = (output / "device.txt").read_text().splitlines()[:4]
    check(len(device) == 4 and device[1:3] == ["OSXPlayer", "Metal"], "Missing mixed device")
    with (output / "mixed.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    check(rows and [int(r["frame"]) for r in rows] == list(range(len(rows))), "Missing mixed intervals")
    wall, cpu, cues, restarts = (np.array([int(row[key]) for row in rows])
                                 for key in ("frame_us", "cpu_us", "cues", "restarts"))
    # The stopwatch truncates sub-microsecond fractions independently per row.
    check(wall.min() > 0 and wall.sum() + len(rows) >= 60_000_000 and cpu.min() >= 0 and cpu.max() > 0,
          "Incomplete minute of mixed playback")
    check(all(a[-1] >= 30 and np.all(np.diff(a) >= 0) for a in (cues, restarts)), "Mixed pool did not recycle")
    return dict(device=device, rgb_sha256=pictures(output / "Mixed.rgb"), frames=len(wall),
                duration_s=round(float(wall.sum()) / 1e6, 3), activations=int(cues[-1]), restarts=int(restarts[-1]),
                interval_us=percentiles(wall), advance_us=percentiles(cpu),
                over_16667=int((wall > 16667).sum()), over_33333=int((wall > 33333).sum()))


def android_report(output, baseline=None):
    device = (output / "device.txt").read_text().splitlines()
    check(device[1:3] == ["Android", "Vulkan"], "Expected an Android Vulkan capture")
    compare(output, {"playback": summarize(output, False)}, baseline)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Verify the pulled Android SpellLoad files.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("--baseline", type=Path, help="Earlier Player.json from the same device")
    args = parser.parse_args()
    android_report(args.folder, args.baseline)
