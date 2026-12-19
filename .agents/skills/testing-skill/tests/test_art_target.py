"""Exercise the neutral Canvas guide shipped in the installable plugin."""
from copy import deepcopy
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

SCRIPT = Path(__file__).resolve().parents[4] / "plugins/qin-unity-skills/skills/unity-ugui-skill/scripts/art_target.py"
api = runpy.run_path(str(SCRIPT))


class ArtTargetTests(unittest.TestCase):
    def setUp(self):
        self.layout = {"canvas": [480, 800], "regions": [
            {"id": "card", "role": "surface", "box": [10, 80, 460, 680]},
            {"id": "accept", "role": "control", "box": [40, 600, 160, 64]},
            {"id": "back", "role": "control", "box": [220, 600, 100, 64], "shape": "ellipse"}]}

    def test_cli_separates_input_and_review(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            spec = root / "spec.json"
            spec.write_text(json.dumps(self.layout))
            key = subprocess.check_output([sys.executable, "-B", SCRIPT, spec, root], text=True)
            self.assertEqual(key.strip(), api["fingerprint"](self.layout))
            guide = ET.parse(root/"guide.svg").getroot()
            overlay = ET.parse(root/"overlay.svg").getroot()
            self.assertEqual(guide.attrib["viewBox"], "0 0 480 800")
            self.assertEqual(len(guide), len(overlay)+1)
            self.assertEqual(overlay[-1].attrib["cx"], "270")
            self.assertEqual("".join(guide.itertext()).strip(), "")

    def test_refuses_bad_geometry_and_duplicate_owners(self):
        for patch in ({"id": "accept"}, {"id": "<tag>"}, {"role": "unknown"}, {"box": [1, 0, 480, 4]},
                      {"box": [20, 600, 40, 2]}, {"box": [0, -1, 2, 2]}, {"box": [1, 1, 1, 0]}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                spec = deepcopy(self.layout)
                spec["regions"][-1].update(patch)
                api["svg"](spec)

    def test_diff_detects_stale_profile_and_missing_control(self):
        spec = deepcopy(self.layout)
        spec["regions"][1]["box"][0] += 1
        self.assertNotEqual(api["fingerprint"](self.layout), api["fingerprint"](spec))
        self.assertEqual(api["compare"](self.layout, spec), {"accept": [1, 0, 0, 0]})
        spec["regions"].pop()
        self.assertEqual(api["compare"](self.layout, spec, tolerance=1), {"back": "missing"})
        spec["canvas"][0] += 1
        with self.assertRaises(ValueError):
            api["compare"](self.layout, spec)
