"""Read-only Assets layout/GUID validation for one explicitly selected Unity game."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path


BUSINESS_ROOTS = frozenset({"AddressableAssetsData", "Editor", "Plugins", "Prefabs", "SOFiles", "Scenes", "Scripts", "Settings"})
SKIP_CONTENTS = frozenset({"SceneDependencyCache", "StreamingAssets"})
NATIVE_ROOTS = SKIP_CONTENTS | {"Resources"}
ROOT_DOCUMENTS = frozenset({"README.md", ".gitkeep", "link.xml", "csc.rsp"})
GUID_PATTERN = re.compile(r"^guid:\s*([0-9a-fA-F]{32})\s*$", re.MULTILINE)
SKILL_ROOT = Path(__file__).resolve().parents[1]
CSHARP_NON_CODE = re.compile(r'//[^\n]*|/\*.*?\*/|@"(?:[^"]|"")*"|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', re.DOTALL)


def test_code_reason(source: str, relative: Path) -> str | None:
    """Recognize test purpose, not misleading gameplay names such as ColliderTestBall."""
    if "Editor" in relative.parts:
        return None
    if relative.parts[:3] in {("Assets", "Scenes", "AI"), ("Assets", "Scenes", "TestScene")}:
        return "Check the fixture assembly and the game’s Editor tools location"
    code = CSHARP_NON_CODE.sub(lambda match: "\n" * match.group(0).count("\n"), source).strip()
    if re.search(r"\busing\s+(?:NUnit(?:\.\w+)*|UnityEngine\.TestTools)\s*;|\[\s*(?:UnityTest|TestFixture|NUnit\.Framework\.Test)(?:\s*\(|\s*\])", code):
        return "Check the test assembly and Player exclusions for NUnit or UnityTest code"
    lines = [line.strip() for line in code.splitlines() if line.strip()]
    if not lines or not re.fullmatch(r"#if\s+UNITY_EDITOR", lines[0]):
        return None
    depth = 0
    for index, line in enumerate(lines):
        if re.match(r"#if\b", line):
            depth += 1
        elif re.match(r"#endif\b", line):
            depth -= 1
            if depth == 0:
                if index == len(lines) - 1:
                    return "Check the assembly of this file guarded entirely by UNITY_EDITOR"
                return None
        elif depth == 1 and re.match(r"#(?:else|elif)\b", line):
            return None
    return None


def linked(path: Path) -> bool:
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def asset_path(root: Path, name: Path, *, directory: bool = False, exclusion: bool = False) -> Path:
    """Validate every component before descending, including Windows junctions."""
    relative = (root / name).relative_to(root)
    if relative.parts[:1] != ("Assets",) or ".." in relative.parts:
        raise ValueError(f"Expected a path inside the selected game's Assets: {name}")
    path = root
    for part in relative.parts:
        if part not in os.listdir(path):
            raise ValueError(f"Check the path and exact folder spelling: {name}")
        path /= part
        if exclusion and path == root / name:
            break
        if linked(path):
            raise ValueError(f"Cannot select a linked path: {name}")
    if directory and not path.is_dir():
        raise ValueError(f"Expected a directory: {name}")
    return path


def walk_selected(assets: Path, scopes: tuple[Path, ...], excluded: tuple[Path, ...]):
    """Visit selected files and companion metadata once. Prune other branches before opening them."""
    def visit(folder):
        for path in sorted(folder.iterdir(), key=lambda child: child.name):
            owner = path.with_suffix("") if path.suffix == ".meta" else path
            if any(owner.is_relative_to(skip) or path == skip for skip in excluded):
                continue
            selected = any(owner.is_relative_to(item) or path == item for item in scopes)
            if not selected and not any(item.is_relative_to(path) for item in scopes):
                continue
            if linked(path):
                yield path, "link"
                continue
            if path.is_dir():
                if selected:
                    yield path, "directory"
                if path.parent != assets or path.name not in SKIP_CONTENTS:
                    yield from visit(path)
            elif selected and path.is_file():
                yield path, "file"

    yield from visit(assets)


def audit_layout(project_root: Path, test_code_roots: tuple[Path, ...] = (), *,
                 scopes: tuple[Path, ...] = (), exclude: tuple[Path, ...] = (),
                 allow_roots: tuple[str, ...] = (), strict_layout: bool = False,
                 check_names: bool = False) -> dict:
    root = project_root.resolve(strict=True)
    if not (root / "ProjectSettings/ProjectVersion.txt").is_file():
        raise ValueError("Select one Unity project with Assets and ProjectSettings/ProjectVersion.txt")
    assets = asset_path(root, Path("Assets"), directory=True)
    selected = tuple(asset_path(root, item) for item in scopes) or (assets,)
    declared_tests = tuple(asset_path(root, item, directory=True) for item in test_code_roots)
    exclusions = tuple(asset_path(root, name, exclusion=True) for name in exclude)
    for path in selected:
        if any(path.is_relative_to(skip) or path == Path(str(skip) + ".meta") for skip in exclusions):
            raise ValueError(f"Selected path is excluded: {path}")
        parts = path.relative_to(assets).parts
        if parts and parts[0] in SKIP_CONTENTS:
            raise ValueError(f"Native folder contents are outside this check: {path}")
    if any(not name or Path(name).name != name or name in {".", ".."} for name in allow_roots):
        raise ValueError("Pass a single top-level folder name to --allow-root")

    violations, warnings = [], []
    business_roots, native_roots, extra_roots = [], [], []
    layout_findings = violations if strict_layout else warnings
    guid_paths = {}
    metadata_count = 0
    for path, kind in walk_selected(assets, selected, exclusions):
        relative = path.relative_to(root)
        name = relative.as_posix()
        top = relative.parts[1]
        if kind == "link":
            violations.append({"code": "asset-symbolic-link", "path": name, "message": "Linked path skipped. Confirm ownership or exclude it."})
            continue
        if kind == "directory":
            if path.parent == assets:
                if top in NATIVE_ROOTS:
                    native_roots.append(top)
                elif top in BUSINESS_ROOTS:
                    business_roots.append(top)
                else:
                    extra_roots.append(top)
                    if top not in allow_roots:
                        layout_findings.append({"code": "noncanonical-root", "path": name, "message": "Check for an existing game or shared engine owner."})
            if (check_names and top not in NATIVE_ROOTS | {"Plugins", "AddressableAssetsData"}
                    and top not in allow_roots and path.name != "Build Profiles"
                    and not re.fullmatch(r"[A-Z][A-Za-z0-9]*", path.name)):
                warnings.append({"code": "folder-name", "path": name, "message": "Compare this name with the game's convention for new folders (default FolderName)."})
            continue

        if path.parent == assets:
            target = path.with_suffix("") if path.suffix == ".meta" else path
            if target.name not in ROOT_DOCUMENTS and (target == path or not os.path.lexists(target)):
                layout_findings.append({"code": "root-asset", "path": name, "message": "Check the root file or orphan metadata with the project owner."})
        if path.suffix == ".cs" and "Editor" not in relative.parts:
            if any(path.is_relative_to(owner) for owner in declared_tests):
                violations.append({"code": "test-code-outside-editor", "path": name, "message": "Declared Editor-only package contains C# outside Editor."})
            else:
                reason = test_code_reason(path.read_text(encoding="utf-8-sig", errors="replace"), relative)
                if reason:
                    layout_findings.append({"code": "test-code-outside-editor", "path": name, "message": reason})
        if path.suffix != ".meta":
            continue
        metadata_count += 1
        match = GUID_PATTERN.search(path.read_text(encoding="utf-8-sig"))
        if match is None:
            violations.append({"code": "invalid-guid", "path": name, "message": "Expected a 32-hex Unity GUID."})
            continue
        guid = match[1].lower()
        if guid in guid_paths:
            violations.append({"code": "duplicate-guid", "path": name, "otherPath": guid_paths[guid], "message": "Two metadata files share a Unity identity."})
        else:
            guid_paths[guid] = name

    return {
        "schema": "qin-unity-assets-layout/v1", "status": "failed" if violations else "passed", "readOnly": True,
        "scopes": [item.relative_to(root).as_posix() for item in selected],
        "excluded": [item.relative_to(root).as_posix() for item in exclusions],
        "strictLayout": strict_layout, "checkNames": check_names, "allowedRoots": list(allow_roots),
        "testCodeRoots": [item.relative_to(root).as_posix() for item in declared_tests],
        "businessRoots": business_roots, "nativeRoots": native_roots, "extraRoots": extra_roots,
        "missingRoots": sorted(BUSINESS_ROOTS - set(business_roots)) if assets in selected and not exclusions else [],
        "metadataCount": metadata_count, "uniqueGuids": len(guid_paths), "violations": violations, "warnings": warnings,
        "rules": {relative: hashlib.sha256((SKILL_ROOT / relative).read_bytes()).hexdigest()
                  for relative in ("SKILL.md", "references/project-folders.md")},
        "verificationScope": "Selected paths and existing metadata only. No compilation, Player or runtime checks.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path, help="One selected Unity project")
    parser.add_argument("--scope", action="append", type=Path, default=[], help="File or directory under Assets (repeatable, default: all Assets)")
    parser.add_argument("--exclude", action="append", type=Path, default=[], help="Skip this asset or subtree and its metadata")
    parser.add_argument("--allow-root", action="append", default=[], help="Project-defined top-level folder name (repeatable)")
    parser.add_argument("--test-code-root", action="append", type=Path, default=[], help="Game-declared Editor-only code package (repeatable)")
    parser.add_argument("--strict-layout", action="store_true", help="Enforce the root and Editor conventions only when adopted by the game")
    parser.add_argument("--check-names", action="store_true", help="Suggest FolderName spelling for selected folders")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = audit_layout(args.project_root, tuple(args.test_code_root), scopes=tuple(args.scope),
                              exclude=tuple(args.exclude), allow_roots=tuple(args.allow_root),
                              strict_layout=args.strict_layout, check_names=args.check_names)
    except (OSError, UnicodeError, ValueError) as error:
        print(json.dumps({"status": "unavailable", "readOnly": True, "message": str(error)}, ensure_ascii=False))
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{result['status']}: {result['uniqueGuids']} unique GUIDs, {len(result['violations'])} violations, {len(result['warnings'])} warnings")
        for category in ("violations", "warnings"):
            for item in result[category]:
                print(f"{category}: {item['code']}: {item['path']}: {item['message']}")
    return 1 if result["violations"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
