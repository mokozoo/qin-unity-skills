"""Compare the recorded VFX Graph pulse with the isolated simulated droplets in source pixels."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "unity-code-skill/scripts"))
from hidden_process import hidden_process_options

SOURCE = "150069a9094e8bf16b493694739e13881cf61715d650bc1fa326cfae4691180a"


def reference(path):
    with path.open("rb") as video:
        if hashlib.file_digest(video, "sha256").hexdigest() != SOURCE:
            raise ValueError("Use the published particle-graphs/Comparison.mp4. Its crop and timing are specific.")
    command = ["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", "12", "-i", str(path), "-frames:v", "40",
               "-vf", "crop=496:434:8:104", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    raw = subprocess.check_output(command, **hidden_process_options())
    return np.frombuffer(raw, "u1").reshape(40, 434, 496, 3)[::2]


def geometry(frame):
    y, x = np.nonzero(frame[:, :, 2] > 96)
    pixels = 434 / frame.shape[0]
    points = np.column_stack(((x + .5 - frame.shape[1]/2) * pixels, (y + .5) * pixels))
    if not len(x):
        return points, np.zeros(4)
    left, right = np.percentile(points[:, 0], (3, 97))
    top, middle = np.percentile(points[:, 1], (3, 50))
    return points, np.array([top, middle, right-left, len(x)*pixels*pixels])


def nearby(a, b):
    if len(b) == 0:
        return 0
    count = 0
    for offset in range(0, len(a), 192):
        x, y = a[offset:offset+192].T
        d2 = (x[:, None]-b[:, 0])**2 + (y[:, None]-b[:, 1])**2
        count += int(np.count_nonzero(d2.min(axis=1) <= 3**2))
    return count


def compare(source, work):
    info = json.loads((work / "verification.json").read_text())
    path = work / "first/output/Fountain/pulse.rgb"
    with path.open("rb") as pulse:
        if hashlib.file_digest(pulse, "sha256").hexdigest() != info["cases"]["Fountain"]["pulse_sha256"]:
            raise ValueError("Rebuild the verified isolated sequence.")
    body = np.memmap(path, dtype="u1", mode="r", shape=(120, info["height"], info["width"], 3))
    pairs = []
    hits = np.zeros((2, 2))
    for i, original in enumerate(reference(source)):
        a, measured = geometry(original)
        b, rendered = geometry(body[i*6, ::-1])
        hits += [[nearby(a, b), len(a)], [nearby(b, a), len(b)]]
        pairs.append((measured, rendered))
    values = np.array(pairs)
    usable = values[:, 0, 3] > 0
    both = values[usable]
    source_time, native_time = .1 * (1 + both[:, :, 1].argmin(axis=0))
    errors = np.abs(both[:, 0, :3] - both[:, 1, :3])
    proximity = hits[:, 0] / hits[:, 1]
    report = dict(source_sha256=SOURCE, source_crop_xywh=[8, 104, 496, 434], source_start_s=12,
                  native_start_frame=141, sample_step_s=.1, threshold="blue > 96", pairs=len(pairs),
                  active_samples=(values[:, :, 3] > 0).sum(axis=0).tolist(),
                  median_height_peak_s=[round(source_time, 2), round(native_time, 2)],
                  mean_abs_error_px=dict(zip(("upper_edge", "median_height", "fan_width"), errors.mean(axis=0).round(3).tolist())),
                  area_ratio=round(float(both[:, 1, 3].sum() / both[:, 0, 3].sum()), 4),
                  within_3px=dict(source_to_simulation=round(float(proximity[0]), 5),
                                  simulation_to_source=round(float(proximity[1]), 5)),
                  columns=["top_3_percent", "median_y", "width_3_to_97_percent", "area"],
                  source_and_native=values.round(2).tolist())
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("replay", type=Path)
    args = parser.parse_args()
    result = compare(args.original, args.replay)
    (args.replay / "fountain.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "source_and_native"}, indent=2))
    if (min(result["within_3px"].values()) < .90 or result["active_samples"] != [15, 15]
            or result["median_height_peak_s"] != [.9, .9] or not .85 < result["area_ratio"] < 1.15):
        raise ValueError("Review droplet timing, shape and coverage against the source")


if __name__ == "__main__":
    main()
