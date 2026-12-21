"""Exercise the offline preview, editable template and game handoff from the shipped package."""

import itertools
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import ProxyHandler, build_opener
from zipfile import ZipFile

PROJECT = Path(__file__).resolve().parents[4]
PACK = PROJECT / "plugins/qin-unity-skills/skills"
SHADER = PACK / "unity-shader-skill"
PREVIEW = SHADER / "assets/LightingLab/preview"
SCRIPT = SHADER / "scripts/common_shader.py"
sys.path.insert(0, str(PACK / "unity-code-skill/scripts"))
from hidden_process import hidden_process_options


class LocalCommonShader(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.work = Path(scratch.name).resolve()
        self.command = [sys.executable, "-B", str(SCRIPT)]

    def run_tool(self, *args, success=True):
        result = subprocess.run(self.command + list(args), cwd=self.work, capture_output=True, text=True,
                                timeout=15, **hidden_process_options())
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout.strip()

    def test_installed_file_url_and_relative_inputs(self):
        page = PREVIEW / "index.html"
        self.assertEqual(self.run_tool("--demo", "--case", "material"), page.as_uri() + "?case=material")
        self.assertFalse(list(self.work.iterdir()))
        html = page.read_text(encoding="utf-8")
        for name in re.findall(r'(?:href|src|data-image)="([^"#]+)"', html):
            path = (PREVIEW / name).resolve()
            self.assertIn(SHADER, path.parents)
            self.assertTrue(path.is_file(), name)
        for path in (page, PREVIEW / "lab.js", PREVIEW / "lab.css"):
            self.assertNotRegex(path.read_text(encoding="utf-8").replace('xmlns="http://www.w3.org/2000/svg"', ""), r"https?://")
        for asset in (SHADER / "assets/LightingLab").rglob("*"):
            if asset.is_file():
                self.assertEqual(asset.read_bytes(), (PROJECT / asset.relative_to(PACK)).read_bytes())
        builder = (PROJECT / "docs/ui-guide/build.py").read_text(encoding="utf-8")
        self.assertNotIn("build_lighting", builder)
        self.assertNotIn('href="lighting/', builder)

    def test_all_unity_preview_frames(self):
        names = {f"all-{n}" for n in range(64)}
        material = {"material-" + "".join(source) for source in itertools.product("012", repeat=3)}
        self.assertEqual(len({(PREVIEW / (key + ".webp")).read_bytes() for key in material}), 27)
        names.update(material)
        for channel, steps in (("normal", 9), ("mask", 5), ("hdr", 5)):
            names.update(f"{channel}-{state}-{step}" for state in range(2) for step in range(steps))
        self.assertEqual(names, {p.stem for p in PREVIEW.glob("*.webp")})
        for name in names:
            self.assertEqual((PREVIEW / (name + ".webp")).read_bytes()[8:12], b"WEBP", name)
        for solo, combined in (("mask-1-0", 59), ("mask-1-4", 63), ("hdr-1-0", 57), ("hdr-1-4", 59)):
            self.assertEqual((PREVIEW / (solo + ".webp")).read_bytes(), (PREVIEW / f"all-{combined}.webp").read_bytes())

    def test_kit_and_game_have_identical_sources(self):
        game = self.work / "New 2D game"
        (game / "Assets").mkdir(parents=True)
        (game / "ProjectSettings").mkdir()
        (game / "ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.7.0f1\n", encoding="utf-8")
        root = Path(self.run_tool("--project", game))
        self.assertEqual(root, game / "Assets/Rendering/CommonShader")
        self.assertEqual(self.run_tool("--project", game), str(root))
        kit = Path(self.run_tool("--export-kit", "Teaching kit.zip"))
        self.run_tool("--export-kit", str(kit), success=False)
        files = {"CommonShader/" + p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
        self.assertEqual(len(files), 9)
        self.assertFalse(any(p.suffix not in (".shader", ".cs") for p in game.rglob("*") if p.is_file() and "Assets" in p.parts))
        with ZipFile(kit) as lesson, ZipFile(PREVIEW / "CommonShader.zip") as package:
            self.assertEqual(set(package.namelist()), files.keys())
            self.assertEqual(len(lesson.namelist()), 19)
            for key, data in files.items():
                self.assertEqual(lesson.read("LanternLab/" + key), data)
                self.assertEqual(package.read(key), data)
            for png in (PREVIEW.parent).rglob("*.png"):
                self.assertEqual(lesson.read("LanternLab/Art/" + png.name), png.read_bytes())
            for link in re.findall(r"\]\((.*?)\)", lesson.read("README.md").decode()):
                self.assertIn(link, lesson.namelist())
        modified = root / "CommonShader.shader"
        modified.write_text("// Game-owned shader", encoding="utf-8")
        self.run_tool("--project", game, success=False)
        self.assertEqual(modified.read_text(encoding="utf-8"), "// Game-owned shader")

    def test_loopback_page_only_exposes_the_preview(self):
        process = subprocess.Popen(self.command + ["--serve", "--case", "mask"], cwd=self.work, stdout=subprocess.PIPE,
                                   text=True, **hidden_process_options())
        try:
            url = process.stdout.readline().strip()
            self.assertRegex(url, r"^http://127\.0\.0\.1:\d+/LightingLab/preview/index.html\?case=mask$")
            browser = build_opener(ProxyHandler({}))
            for path in ("index.html", "lab.js", "../BaseMap.jpg", "mask-0-4.webp", "CommonShader.zip"):
                with browser.open(urljoin(url, path), timeout=5) as stream:
                    self.assertEqual(stream.read(), (PREVIEW / path).read_bytes())
            for path in ("../../", "../../CommonShader/CommonShader.shader", "../", "../../scripts/common_shader.py"):
                with self.assertRaises(HTTPError) as error:
                    browser.open(urljoin(url, path), timeout=5)
                self.assertEqual(error.exception.code, 404)
                error.exception.close()
        finally:
            process.terminate()
            process.wait(timeout=10)
            process.stdout.close()
