"""Exercise the installed verifier with small films and deliberate one-frame regressions."""
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = (Path(__file__).resolve().parents[4] /
           "plugins/qin-unity-skills/skills/unity-effects-skill/scripts")
sys.path.insert(0, str(SCRIPTS))
import spell_pacing as pacing
from verify_spells import compare_baseline


class SpellTiming(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.work = Path(root.name)
        (self.work / "out").mkdir()
        folder = self.work / "pacing"
        folder.mkdir()
        self.rows = []
        for name, cue in pacing.RELEASE.items():
            (self.work / "out" / (name + ".rgb")).write_bytes(bytes(range(217)))
            for hz in pacing.RATES:
                (folder / f"{name}-{hz}.rgb").write_bytes(bytes(pacing.BOUNDARIES))
                for i, tick in enumerate(pacing.BOUNDARIES, 1):
                    self.rows.append([name, hz, tick, tick, 0, cue if tick >= cue else 0,
                                      hz * i // 2 if hz else 21 * i, 400, 0])

    def verify(self, profile=False):
        with (self.work / "pacing/cadence.csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow("ability rate boundary tick errors release calls cpu_us alloc".split())
            writer.writerows(self.rows)
        with patch.object(pacing, "FRAME", 1):
            return pacing.verify_pacing(self.work, profile)

    def test_all_briefs_match_reference(self):
        casts = self.verify()["casts"]
        self.assertEqual(set(casts), {"Tide", "Ward", "Gate"})
        self.assertEqual(sum(c["matching_samples"] for c in casts.values()), 126)
        self.assertEqual(casts["Ward"]["clock_checks"], 1530)

    def test_shared_drift_between_all_rates_fails(self):
        for hz in pacing.RATES:
            path = self.work / f"pacing/Gate-{hz}.rgb"
            path.write_bytes(bytes([30, 60, 91, 120, 150, 180]))
        with self.assertRaisesRegex(ValueError, "Gate 60 differs at tick 90"):
            self.verify()

    def test_one_missed_boundary_fails_even_if_clock_recovers(self):
        self.rows[2][4] = 1
        with self.assertRaisesRegex(ValueError, "clock drift"):
            self.verify()

    def test_shifted_event_fails(self):
        self.rows[1][5] = 57
        with self.assertRaisesRegex(ValueError, "incorrect activation"):
            self.verify()

    def test_missing_sample_fails(self):
        self.rows.pop()
        with self.assertRaisesRegex(ValueError, "number of cadence"):
            self.verify()

    def test_baseline_catches_visual_and_material_drift(self):
        hashes = {name + ext: "old" for name in pacing.RELEASE for ext in (".rgb", "-probes.rgb")}
        trial = {"rgb_sha256": hashes, "asset_sha256": {"Body.shadergraph": "old", "Fountain.vfx": "local"}}
        path = self.work / "reference.json"
        path.write_text(json.dumps(dict(unity="6000.7.0f1", urp="17.7.0", fps=60, independent_projects=[trial])))
        trial["asset_sha256"]["Fountain.vfx"] = "fresh-local-id"
        compare_baseline(trial, path)
        for section, name in (("asset_sha256", "Body.shadergraph"), ("rgb_sha256", "Gate-probes.rgb")):
            with self.subTest(name):
                trial[section][name] = "changed"
                with self.assertRaisesRegex(ValueError, "Baseline drift"):
                    compare_baseline(trial, path)
                trial[section][name] = "old"

    def test_one_long_frame_cannot_hide_behind_good_percentiles(self):
        path = self.work / "pacing/frames.csv"
        with path.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow("ability frame tick frame_us cpu_us alloc".split())
            for name in pacing.RELEASE:
                for frame in range(432):
                    interval = 49000 if name == "Ward" and frame == 62 else 8333
                    writer.writerow([name, frame, (frame + 1) // 2, interval, 300, 0])
        with self.assertRaisesRegex(ValueError, "Ward exceeded"):
            self.verify(profile=True)
        result = json.loads((self.work / "Pacing.json").read_text())
        self.assertEqual(result["casts"]["Ward"]["real_time"]["frame_us"]["p99"], 8333)

    def test_real_stall_is_visible_in_tail(self):
        rows = [dict(frame_us=x, tick=n, cpu_us=300, alloc=0)
                for n, x in enumerate([8000, 10000, 49000, 11000], 213)]
        report = pacing.timing(rows)
        self.assertEqual(report["over_33_33_ms"], 1)
        self.assertGreater(report["frame_us"]["p99"], 16667)
