"""Small controls for the PNG arithmetic. A product replay supplies real frames."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
SCRIPT = ROOT / 'unity-effects-skill/scripts/verify_lighting.py'
spec = importlib.util.spec_from_file_location('verify_lighting', SCRIPT)
lighting = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lighting)


class ReceiverChecks(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.plan = dict(size=[16, 8], threshold=10, maxDark=0, maxDrift=0, regions=[
            dict(name=name, box=[x, 0, 8, 8], minGain=12, minVisible=16, minOnly=16, minNormal=16)
            for x, name in [(0, 'near'), (8, 'far')]],
            move=dict(left='left.png', right='right.png', allowed=[0, 0, 8, 8],
                      minPixels=16, minDx=3, maxSpill=0))
        for key, positions in [('on', [0, 8]), ('without', []), ('dark', []), ('restored', [0, 8]),
                               ('only', [0, 8]), ('flat', []), ('left', [0]), ('right', [4])]:
            if key not in ('left', 'right'):
                self.plan[key] = key + '.png'
            self.frame(key, positions)

    def frame(self, key, positions):
        image = Image.new('RGB', (16, 8))
        for x in positions:
            image.paste((60, 60, 60), (x, 0, x + 4, 4))
        image.save(self.root / (key + '.png'))

    def reject(self, diagnostic):
        with self.assertRaisesRegex(ValueError, diagnostic):
            lighting.verify(self.root, self.plan)

    def test_cli(self):
        plan = self.root / 'plan.json'
        plan.write_text(json.dumps(self.plan))
        cmd = [sys.executable, str(SCRIPT), str(self.root), str(plan)]
        result = json.loads(subprocess.check_output(cmd))
        self.assertEqual(result['regions']['far'], dict(gain=15, visible=16, only=16, normal=16))
        self.assertEqual(result['move'], dict(dx=4, spill=[0, 0]))
        self.frame('only', [0])
        failure = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(failure.returncode, 1)
        self.assertIn('far: missing isolated source', failure.stderr)

    def test_covered_in_play(self):
        self.frame('without', [8])
        self.reject('far: missing in normal play')

    def test_flat_normal(self):
        self.frame('flat', [0])
        self.reject('near: no normal response')

    def test_leftover(self):
        self.frame('restored', [8])
        self.reject('drift')
        self.frame('dark', [0])
        self.reject('residual')

    def test_source_and_spill(self):
        self.frame('right', [0])
        self.reject('move right')
        self.frame('right', [4, 9])
        self.reject('spilled')

    def test_incomplete_capture(self):
        Image.new('RGBA', (16, 8)).save(self.root / 'flat.png')
        self.reject('Composite')
        Image.new('RGB', (8, 8)).save(self.root / 'flat.png')
        self.reject('matching RGB')
        self.plan['flat'] = '../elsewhere.png'
        self.reject('outside')

    def test_regions(self):
        self.plan['regions'][0]['box'] = [8, 0, 8, 8]
        self.reject('Duplicate')
        self.plan['regions'][0]['box'] = [9, 0, 8, 8]
        self.reject('Invalid region')
        self.plan['regions'] = []
        self.reject('inventory')
