"""Compare the real spell clock against the step-by-step film, without a pixel tolerance."""

import csv
import hashlib
import json

import numpy as np


RATES = (60, 30, 24, 90, 120, 144, 0)
RELEASE = {"Tide": 56, "Ward": 59, "Gate": 67}
BOUNDARIES = tuple(range(30, 181, 30))
FRAME = 540 * 960 * 3


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def timing(rows):
    """Return actual Editor frame intervals including the rendering workload, separate from cast CPU."""
    frames = np.array([int(r["frame_us"]) for r in rows])
    ticks = np.array([int(r["tick"]) for r in rows])
    advancing = np.diff(ticks, prepend=0) > 0
    cpu = np.array([int(r["cpu_us"]) for r in rows])[advancing]
    if not len(cpu) or ticks[-1] != 216 or (np.diff(ticks) < 0).any() or (frames < 0).any():
        raise ValueError("Incomplete real-time playback")

    def summary(series):
        return dict(zip(("p50", "p95", "p99", "max"), map(int, np.percentile(series, [50, 95, 99, 100]))))
    return {"editor_frames": len(rows), "duration_s": round(float(frames.sum()) / 1e6, 3),
            "frame_us": summary(frames), "advancing_calls": len(cpu), "advance_cpu_us": summary(cpu),
            "over_16_67_ms": int((frames > 16667).sum()), "over_33_33_ms": int((frames > 33333).sum()),
            "advance_managed_bytes": sum(int(r["alloc"]) for r in rows)}


def verify_pacing(work, profile=False):
    folder = work / "pacing"
    rows = read_rows(folder / "cadence.csv")
    if len(rows) != len(RELEASE) * len(RATES) * len(BOUNDARIES):
        raise ValueError("Unexpected number of cadence measurements")
    measured = read_rows(folder / "frames.csv") if profile else []
    report = dict(rates_hz=list(RATES[:-1]), irregular_units_at_720_hz=[3, 9, 24, 48, 12, 4, 20],
                  checkpoints=list(BOUNDARIES), casts={})
    for name, release in RELEASE.items():
        film = work / "out" / (name + ".rgb")
        if film.stat().st_size != 217 * FRAME:
            raise ValueError("Missing reference frames for " + name)
        reference = np.memmap(film, "u1", "r", shape=(217, FRAME))[list(BOUNDARIES)]
        entry = dict(release=release, reference_sha256=hashlib.sha256(reference).hexdigest(),
                     matching_samples=0, clock_checks=0, cpu_us={}, advance_managed_bytes={})
        for rate in RATES:
            key = str(rate) if rate else "irregular"
            trace = [r for r in rows if r["ability"] == name and int(r["rate"]) == rate]
            if [int(r["boundary"]) for r in trace] != list(BOUNDARIES):
                raise ValueError(f"{name} {key} lacks the requested checkpoints")
            for i, row in enumerate(trace, 1):
                tick = int(row["boundary"])
                expected = rate * i // 2 if rate else 21 * i
                if int(row["errors"]) or int(row["tick"]) != tick or int(row["calls"]) != expected:
                    raise ValueError(f"{name} {key} clock drift by tick {tick}")
                if int(row["release"]) != (release if tick >= release else 0):
                    raise ValueError(f"{name} {key} incorrect activation by tick {tick}")
            data = (folder / f"{name}-{rate}.rgb").read_bytes()
            if len(data) != reference.nbytes:
                raise ValueError(f"Truncated {name} {key} film")
            for tick, frame, target in zip(BOUNDARIES, np.frombuffer(data, "u1").reshape(reference.shape), reference):
                if not np.array_equal(frame, target):
                    raise ValueError(f"{name} {key} differs at tick {tick}")
            entry["matching_samples"] += len(BOUNDARIES)
            entry["clock_checks"] += int(trace[-1]["calls"])
            entry["cpu_us"][key] = int(trace[-1]["cpu_us"])
            entry["advance_managed_bytes"][key] = int(trace[-1]["alloc"])
        if profile:
            entry["real_time"] = timing([r for r in measured if r["ability"] == name])
        report["casts"][name] = entry
    path = work / "Pacing.json"
    path.write_text(json.dumps(report, indent=2) + "\n")
    if profile:
        for name, entry in report["casts"].items():
            timing_data = entry["real_time"]
            if timing_data["over_33_33_ms"] or timing_data["frame_us"]["p99"] > 16667:
                raise ValueError(f"{name} exceeded the Editor frame budget. Inspect {path}")
    print("Verified", path, flush=True)
    return report
