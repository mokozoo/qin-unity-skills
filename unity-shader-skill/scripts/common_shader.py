"""Preview Common 2D Shader locally, export its example, or install the game sources."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile

SKILL = Path(__file__).resolve().parents[1]
TEMPLATE = SKILL / "assets/CommonShader"
LAB = SKILL / "assets/LightingLab"
PREVIEW = LAB / "preview"
FILES = ("CommonShader.shader", "CommonShader2D.cs", "CommonSpriteMaps.cs",
         "CommonShaderControls.cs", "StormLight.cs", "Editor/CommonShaderGUI.cs",
         "Editor/CommonShaderSetup.cs", "Editor/CommonMapGenerator.cs", "Editor/SurfaceMaps.cs")
DEFAULT = "Assets/Rendering/CommonShader"


def install(project, destination=DEFAULT):
    project = Path(project).resolve(strict=True)
    assets = project / "Assets"
    if not assets.is_dir() or not (project / "ProjectSettings/ProjectVersion.txt").is_file():
        raise ValueError(f"Expected a Unity project at {project}")
    folder = Path(destination)
    if len(folder.parts) < 2 or folder.parts[0] != "Assets" or ".." in folder.parts or "Editor" in folder.parts:
        raise ValueError("Choose a runtime folder below Assets.")
    target = project / folder
    if target.resolve() != target or target.is_symlink():
        raise ValueError(f"Linked destination: {target}")
    existing = [path.parent for path in assets.rglob("CommonShader2D.cs") if path.parent != target]
    if existing:
        raise FileExistsError(f"Use the existing game implementation at {existing[0]}")
    sources = {name: (TEMPLATE / name).read_bytes() for name in FILES}
    if target.exists():
        for name, data in sources.items():
            path = target / name
            if path.resolve() != path or not path.is_file() or path.read_bytes() != data:
                raise FileExistsError(f"Preserved the game copy. Reconcile {path} in place.")
        return target

    target.mkdir(parents=True)
    (target / "Editor").mkdir()
    for name, data in sources.items():
        with (target / name).open("xb") as output:
            output.write(data)
        if (target / name).read_bytes() != data:
            raise OSError(f"Common Shader copy mismatch at {name}")
    return target


def export_kit(destination):
    guide = (SKILL / "references/lighting-lab.md").read_text(encoding="utf-8")
    _, heading, steps = guide.partition("## Concrete code")
    if not heading:
        raise ValueError("Missing local example instructions.")
    readme = "# Common 2D Shader example\n\n" + steps.lstrip().replace("../assets/CommonShader/", "LanternLab/CommonShader/")
    files = {"LanternLab/CommonShader/" + name: TEMPLATE / name for name in FILES}
    for image in [LAB / "TeaHouse.png", LAB / "Courier.png", *sorted((PREVIEW / "maps").glob("*.png"))]:
        files["LanternLab/Art/" + image.name] = image
    with ZipFile(destination, "x", compression=ZIP_DEFLATED) as archive:
        archive.writestr("README.md", readme)
        for name, source in files.items():
            archive.write(source, name)
    return destination.resolve()


class PreviewHandler(SimpleHTTPRequestHandler):
    """Serve only the demo and its explicit downloads on the loopback interface."""

    def send_head(self):
        path = urlsplit(self.path).path
        if path not in self.server.routes or self.headers.get("Host") != self.server.authority:
            self.send_error(404)
            return None
        return super().send_head()

    def log_message(self, *args):
        pass


def serve(case):
    handler = partial(PreviewHandler, directory=str(SKILL / "assets"))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        server.authority = "127.0.0.1:" + str(server.server_port)
        paths = [LAB / name for name in ("BaseMap.jpg", "TeaHouse.png", "Courier.png")]
        paths.append(PREVIEW / "CommonShader.zip")
        paths.extend(p for p in PREVIEW.rglob("*") if p.suffix in {".html", ".css", ".js", ".webp", ".gif", ".png"})
        server.routes = {"/" + p.relative_to(SKILL / "assets").as_posix() for p in paths
                         if p.is_file() and p.resolve() == p}
        print(f"http://{server.authority}/LightingLab/preview/index.html?case={case}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--project", type=Path, help="Copy only the runtime and Editor sources into a Unity game.")
    mode.add_argument("--demo", action="store_true", help="Print the installed offline page URL.")
    mode.add_argument("--serve", action="store_true", help="Preview on 127.0.0.1 until stopped.")
    mode.add_argument("--export-kit", type=Path, metavar="ZIP", help="Write a new local example archive.")
    parser.add_argument("--case", choices=("all", "material", "normal", "mask", "hdr"), default="all")
    parser.add_argument("--destination", default=DEFAULT)
    args = parser.parse_args()
    if args.demo:
        print((PREVIEW / "index.html").resolve(strict=True).as_uri() + "?case=" + args.case)
    elif args.serve:
        serve(args.case)
    elif args.export_kit:
        print(export_kit(args.export_kit))
    else:
        print(install(args.project, args.destination))


if __name__ == "__main__":
    main()
