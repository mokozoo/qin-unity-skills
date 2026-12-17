"""Exercise the installed game-wide review on small saved projects."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

PACK = Path(__file__).resolve().parents[4] / "plugins/qin-unity-skills/skills"
sys.path.insert(0, str(PACK / "unity-procedural-art-skill/scripts"))
from sweep_effects import atlas_hints, source_fingerprint, sweep


class SweepTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        for folder in ["Assets", "Packages", "ProjectSettings"]:
            (self.root / folder).mkdir()
        self.assets = self.root / "Assets"
        self.audit = self.root / "audit.json"

    def fixture(self):
        for name, color in [("A", "red"), ("B", "blue"), ("C", "green")]:
            Image.new("RGB", (8, 8), color).save(self.assets / f"{name}.png")
            (self.assets / f"{name}.png.meta").write_text("guid: " + name.lower()*32 + "\n")
        for name, enabled in [("Jet", 1), ("Tail", 0)]:
            (self.assets / (name + ".prefab")).write_text(
                "%YAML 1.1\n--- !u!198 &75\nParticleSystem:\n  mask: {guid: " + "b"*32 +
                "}\n  UVModule:\n    enabled: " + str(enabled) + "\n    tilesX: 2\n    tilesY: 2\n")
        stamp = source_fingerprint(self.root, direct=True)
        files = [dict(location="site", role=r, name=f"Build/app.{r}.gz", bytes=10, sha256="0"*64)
                 for r in ("data", "framework.js", "wasm")]
        files.append(dict(location="remote", role="bundle", name="fx.bundle", bytes=20))
        web = dict(profile="Release", target="WebGL", sourceInputsFingerprint=stamp, files=files,
                   packed={"Assets/A.png": 6, "Assets/B.png": 15},
                   byLocation={"site": {"Assets/A.png": 6, "Assets/B.png": 4}, "remote": {"Assets/B.png": 11}})
        return dict(project=str(self.root), sourceInputsFingerprint=stamp, target="WebGL", playerStatus="current",
                    rows=[dict(path=path) for path in web["packed"]],
                    player=dict(webgl=web, target="WebGL", coreBytes=30, deliveryBytes=50))

    def test_shared_texture_and_non_sheet_particle(self):
        self.audit.write_text(json.dumps(self.fixture()))
        with patch("subprocess.Popen", side_effect=AssertionError("No builds")):
            report = sweep(self.root, self.audit)
        b, a, unknown = report["images"]["rows"]
        self.assertEqual(b["effectHosts"], ["Assets/Jet.prefab", "Assets/Tail.prefab"])
        self.assertEqual(b["frameHosts"], ["Assets/Jet.prefab"])
        self.assertEqual(report["frames"]["owners"]["Assets/Jet.prefab"][0]["fileID"], "75")
        self.assertEqual([b["packedBytes"], a["packedBytes"], unknown["packedBytes"]], [15, 6, None])
        self.assertEqual(b["packedByLocation"], {"site": 4, "remote": 11})
        self.assertEqual(report["delivery"]["fileBytes"], {"site": 30, "remote": 20})

    def test_spine_page_headers_exclude_regions_and_unrelated_exports(self):
        (self.assets / "Burst.atlas.txt").write_text(
            "A.png\nsize:8,8\nregion.png\nbounds:0,0,8,8\n\nB.png\nsize:8,8\n")
        hosts = {"Assets/Burst.json": [dict(kind="spine")], "Assets/Other.json": [dict(kind="manual")]}
        self.assertEqual(atlas_hints(self.root, hosts),
                         {"Assets/A.png": ["Assets/Burst.json"], "Assets/B.png": ["Assets/Burst.json"]})

    def test_texture_free_effect_and_revision_change(self):
        (self.assets / "Trail.prefab").write_text("ParticleSystem:\n  lengthInSec: 1\n")
        report = sweep(self.root)
        self.assertIn("Assets/Trail.prefab", report["effects"]["owners"])
        self.assertEqual(report["images"]["rows"], [])
        self.assertIsNone(report["delivery"])
        with patch("sweep_effects.source_fingerprint", side_effect=[report["sourceInputsFingerprint"], "other"]):
            with self.assertRaisesRegex(ValueError, "Repeat all scans"):
                sweep(self.root)

    def test_reject_stale_wrong_target_and_inconsistent_build(self):
        data = self.fixture()
        for change in [dict(playerStatus="stale"), dict(project="another"), dict(target="Android"),
                       dict(sourceInputsFingerprint="old"), dict(player=dict(data["player"], deliveryBytes=21))]:
            with self.subTest(change=list(change)):
                self.audit.write_text(json.dumps(dict(data, **change)))
                with self.assertRaises(ValueError):
                    sweep(self.root, self.audit)
        files = data["player"]["webgl"]["files"]
        files.append(files[0])
        self.audit.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            sweep(self.root, self.audit)
