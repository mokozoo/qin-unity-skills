"""Exercise the shipped analyzer against exact, unsafe and native replay cases."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
OWNER = "unity-ui-art-optimization-skill"
PACK = ROOT / "plugins/qin-unity-skills/skills" / OWNER
sys.path.insert(0, str(PACK / "scripts"))

from compact_ui import compact, extract, read_png, split_icon
from replay import ART, demo, from_plan, verify


class UiArtTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def test_one_pixel_rim_retains_guards_and_a_single_stretch_texel(self):
        sample, border = compact(read_png(ART / "frame.png"), "slice")
        self.assertEqual((5, 5), sample.size)
        self.assertEqual([2, 2, 2, 2], border)
        self.assertEqual(read_png(ART / "rim.png").tobytes(), sample.tobytes())

    def test_asymmetric_cuts_and_semitransparent_edges_are_preserved(self):
        image = Image.new("RGBA", (21, 15))
        image.paste((30, 15, 50, 128), (2, 1, 17, 12))
        sample, border = compact(image, "slice")
        self.assertEqual([3, 4, 5, 2], border)
        self.assertEqual((9, 7), sample.size)
        self.assertEqual((30, 15, 50, 128), sample.getpixel((3, 2)))

    def test_shared_samples_count_once_without_changing_originals(self):
        sources = []
        for index, size in enumerate(((47, 21), (68, 25))):
            image = Image.new("RGBA", size)
            ImageDraw.Draw(image).rectangle((0, 0, size[0] - 1, size[1] - 1), outline="white")
            path = self.root / f"{index}.png"
            image.save(path)
            sources.append(path)
        snapshots = [path.read_bytes() for path in sources]
        out = self.root / "parts"
        plan = extract(sources * 2, out, "slice")
        self.assertEqual(2, len(plan["items"]))
        self.assertEqual(1, len(list(out.glob("*.png"))))
        self.assertEqual(sum(map(len, snapshots)), plan["inputBytes"])
        self.assertEqual((out / plan["items"][0]["part"]).stat().st_size, plan["outputBytes"])
        with self.assertRaises(FileExistsError):
            extract(sources, out, "slice")
        self.assertEqual(snapshots, [path.read_bytes() for path in sources])

    def test_repeat_retains_phase_and_rejects_incomplete_or_damaged_patterns(self):
        image = read_png(ART / "back.png")
        tile, border = compact(image, "tile")
        self.assertEqual((16, 16), tile.size)
        self.assertEqual([0] * 4, border)
        self.assertEqual(read_png(ART / "tile.png").tobytes(), tile.tobytes())
        self.assertEqual((16, 21), compact(image.crop((3, 5, 67, 26)), "tile")[0].size)
        with self.assertRaises(ValueError):
            compact(image.crop((0, 0, 95, 95)), "tile")
        image.putpixel((32, 37), (255, 255, 255, 127))
        with self.assertRaises(ValueError):
            compact(image, "tile")

    def test_rejects_detail_at_the_cut_including_invisible_rgb(self):
        for color in ((0, 0, 0, 255), (0, 0, 0, 0)):
            image = read_png(ART / "frame.png")
            image.putpixel((48, 48), color)
            with self.assertRaises(ValueError):
                compact(image, "slice")

    def test_icon_separates_only_a_guarded_opaque_center_on_a_flat_plate(self):
        base = Image.new("RGBA", (24, 24), (50, 64, 80, 255))
        base.putpixel((0, 0), (50, 64, 80, 120))
        base.putpixel((12, 12), (246, 190, 75, 255))
        mask, patch, tint = split_icon(base, 12)
        self.assertEqual("#324050", tint)
        self.assertEqual((255, 255, 255, 120), mask.getpixel((0, 0)))
        self.assertEqual(base.getpixel((12, 12)), patch.getpixel((6, 6)))
        for pos in ((0, 3), (6, 6), (12, 12)):
            unsafe = base.copy()
            unsafe.putpixel(pos, (80, 40, 90, 110 if pos == (12, 12) else 255))
            with self.assertRaises(ValueError):
                split_icon(unsafe, 12)
        with self.assertRaises(ValueError):
            split_icon(base, 11)

    def test_icon_plan_groups_tints_rejects_bad_inputs_and_checks_source_hash(self):
        paths = []
        for n, color in enumerate(("teal", "blue")):
            image = Image.new("RGBA", (198, 198), color)
            image.paste("white", (55, 55, 143, 143))
            path = self.root / f"{n}.png"
            image.save(path)
            Path(str(path) + ".meta").write_text("fixture")
            paths.append(path)
        out = self.root / "parts"
        plan = extract(paths + [ART / "fox.png"], out, "icon", 94)
        self.assertEqual(1, len(plan["rejected"]))
        self.assertEqual(1, len({item["mask"] for item in plan["items"]}))
        self.assertEqual(2, len({item["part"] for item in plan["items"]}))
        staged = self.root / "staged"
        staged.mkdir()
        cases = from_plan(staged, out / "plan.json", True)
        self.assertEqual([198, 99] * 2, [case["width"] for case in cases])
        self.assertEqual(47, cases[1]["parts"][1]["side"])
        paths[0].write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "source changed"):
            from_plan(staged, out / "plan.json", True)

    def test_example_matches_the_native_capture_and_detects_one_rgb_change(self):
        cases = demo(self.root)
        self.assertEqual(18, len(cases))
        self.assertEqual(4, len({part["file"] for case in cases for part in case["parts"]}))
        for capture in (ART / "captures").glob("*.png"):
            case = cases[int(capture.name.split("-")[0])]
            self.assertEqual(read_png(self.root / case["original"]["file"]).tobytes(), read_png(capture).tobytes())
        (self.root / "probe.json").write_text(json.dumps(dict(keepImports=False, samples=[cases[-1]])))
        for name in ("before", "after"):
            (self.root / name).mkdir()
            (self.root / name / "art").write_bytes(b"fixture")
            (self.root / f"0-{name}.png").write_bytes((ART / "captures" / f"17-{name}.png").read_bytes())
        with redirect_stdout(io.StringIO()):
            verify(self.root, self.root)
            image = read_png(self.root / "0-after.png")
            image.putpixel((0, 0), (254, 255, 255, 255))
            image.save(self.root / "0-after.png")
            with self.assertRaisesRegex(SystemExit, "1/255"):
                verify(self.root, self.root)
