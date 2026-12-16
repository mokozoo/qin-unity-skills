"""Reject incomplete measurements and wrong live bindings in the installed standalone probe."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = (Path(__file__).resolve().parents[4] /
           "plugins/qin-unity-skills/skills/unity-effects-skill/scripts")
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "spell-load"))
import results
from verify_spells import MASKS, CAPACITIES, verify_bindings


def graph(guid, capacity):
    slot = json.dumps({"obj": {"guid": guid, "fileID": 2800000, "type": 3}})
    return (f"  capacity: {capacity}\n      m_SerializableObject: '{slot}'\n"
            "    m_Space: -1\n  m_Property:\n    name: _BaseMap\n")


class SpellPlayer(unittest.TestCase):
    def test_mask_must_belong_to_the_graph(self):
        ids = {mask: f"guid-{i}" for i, mask in enumerate(MASKS.values())}
        graphs = {name: graph(ids[mask], CAPACITIES[name]) for name, mask in MASKS.items()}
        verify_bindings(graphs, ids)
        graphs["Motes-2.vfx"] = graph(ids["Embers-mask.png"], 56) + ids["Motes-mask.png"]
        with self.assertRaisesRegex(ValueError, "Motes-mask.png"):
            verify_bindings(graphs, ids)

    def test_continuous_budget_is_not_a_spell_budget(self):
        ids = {mask: "correct-mask" for mask in MASKS.values()}
        graphs = {name: graph("correct-mask", 128) for name in MASKS}
        verify_bindings(graphs, ids, check_limits=False)
        with self.assertRaisesRegex(ValueError, "capacity"):
            verify_bindings(graphs, ids)

    def test_cold_start_and_live_stalls_stay_visible(self):
        rows = [dict(frame=i, tick=i, vertices=200, cpu_us=2000, frame_us=6400) for i in range(217)]
        rows[0]["frame_us"] = 88000
        rows[39]["frame_us"] = 44000
        r = results.playback(rows, "first")
        self.assertEqual(r["start_us"], 88000)
        self.assertEqual(r["interval_us"]["max"], 44000)
        self.assertEqual(r["over_33333"], 1)
        self.assertEqual(results.playback(rows, "live")["frames"], 216)
        rows[93]["tick"] = 91
        with self.assertRaisesRegex(ValueError, "drift"):
            results.playback(rows, "repeat")
        with self.assertRaisesRegex(ValueError, "elapsed"):
            results.playback(rows, "live")

    def test_rejects_unavailable_or_split_gpu_samples(self):
        data = [dict(tick=t, gpu_us=123.45) for t in results.TICKS for _ in range(40)]
        self.assertEqual(results.metal(data)["camera_us"]["p50"], 123.45)
        for value in (-1, 0, "NaN"):
            data[0]["gpu_us"] = value
            with self.assertRaisesRegex(ValueError, "GPU timestamp"):
                results.metal(data)
        with self.assertRaisesRegex(ValueError, "Missing GPU"):
            results.metal(data[:-1])

    def test_mixed_requires_a_full_minute_and_reuse(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(results, "pictures", return_value="hash"):
            root = Path(tmp)
            (root / "done.txt").write_text("complete")
            (root / "device.txt").write_text("6000.7.0f1\nOSXPlayer\nMetal\nTest\nFalse\n")
            rows = "frame,cues,restarts,frame_us,cpu_us\n"
            rows += "".join(f"{i},{i//8},{i//8},10000,5500\n" for i in range(6000))
            path = root / "mixed.csv"
            path.write_text(rows)
            self.assertEqual(results.mixed_report(root)["frames"], 6000)
            path.write_text(rows.replace(",10000,", ",8000,"))
            with self.assertRaisesRegex(ValueError, "minute"):
                results.mixed_report(root)
            path.write_text(rows.replace("749,749,", "749,0,"))
            with self.assertRaisesRegex(ValueError, "recycle"):
                results.mixed_report(root)

    def test_desktop_captures_cannot_stand_in_for_a_phone(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "device.txt").write_text("6000.7.0f1\nOSXPlayer\nMetal\nTest\nFalse\n")
            with self.assertRaisesRegex(ValueError, "Android Vulkan"):
                results.android_report(root)
            (root / "device.txt").write_text("6000.7.0f1\nAndroid\nVulkan\nTest\nFalse\n")
            (root / "done.txt").write_text("interrupted")
            with self.assertRaisesRegex(ValueError, "Incomplete player"):
                results.android_report(root)

    def test_startup_compares_the_image_on_every_launch(self):
        import profile_spell_player as player
        with tempfile.TemporaryDirectory() as tmp, patch.object(player, "play") as play:
            work = Path(tmp)
            play.side_effect = [{"rgb_sha256": "ok"}, {"rgb_sha256": "changed"}]
            with self.assertRaisesRegex(ValueError, "Startup changed"):
                player.measure_launches(work, "ok")
            self.assertFalse((work / "Startup.json").exists())
            play.side_effect = None
            play.return_value = {"rgb_sha256": "ok"}
            player.measure_launches(work, "ok")
            rows = json.loads((work / "Startup.json").read_text())
            self.assertEqual([r["mode"] for r in rows], ["cold", "warm", "warm", "cold", "cold", "warm"])

    def test_empty_and_frozen_renders_do_not_pass(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(results, "RGB", 2048):
            p = Path(tmp) / "test.rgb"
            for raw in (bytes(6144), bytes(range(256)) * 24):
                p.write_bytes(raw)
                with self.assertRaisesRegex(ValueError, "Blank or frozen"):
                    results.pictures(p)
            p.write_bytes(bytes(range(256)) * 8 + bytes(reversed(range(256))) * 8 + bytes(range(256)) * 8)
            self.assertEqual(len(results.pictures(p)), 64)

    def test_rejects_player_drift_even_when_each_run_is_stable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = {"playback": {"device": ["Metal"], "captures": {"Ward-30": "a"}}}
            path = root / "before.json"
            path.write_text(json.dumps(old))
            results.compare(root, old, path)
            old["playback"]["captures"]["Ward-30"] = "b"
            with self.assertRaisesRegex(ValueError, "Ward-30"):
                results.compare(root, old, path)
            old["reference"] = {"device": ["Metal"], "captures": {"Ward-30": "c"}}
            with self.assertRaisesRegex(ValueError, "probe changed"):
                results.compare(root, old)
