"""Give a Unity game its own Common Shader sources. Unity creates the material and GUIDs."""

import argparse
from pathlib import Path


TEMPLATE = Path(__file__).resolve().parents[1] / "assets/CommonShader"
FILES = ("CommonShader.shader", "CommonShader2D.cs", "CommonSpriteMaps.cs",
         "Editor/CommonShaderGUI.cs", "Editor/CommonShaderSetup.cs")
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--destination", default=DEFAULT)
    args = parser.parse_args()
    print(install(args.project, args.destination))


if __name__ == "__main__":
    main()
