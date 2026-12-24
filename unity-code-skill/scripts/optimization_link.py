"""Use Qin Optimization from the one Git checkout owned by the installed Unity pack."""
from __future__ import annotations

import argparse
import json
from importlib.util import find_spec
import os
from pathlib import Path
import subprocess
import sys
import webbrowser

sys.path.insert(0, str(Path(__file__).resolve().parent))
from companion_checkout import Companion, checked_file, installation_lock
from hidden_process import hidden_process_options

DOMAINS = frozenset(("unity-performance-skill", "unity-game-assets-list-skill",
                     "unity-ui-art-optimization-skill", "unity-procedural-art-skill"))
HOST_LINK = "https://github.com/qinbatista/qin-unity-skills/blob/master/"
SITE_FILES = ("SKILL.md", "index.html", "requirements.txt", "site/app.js", "site/cases.js")
REPOSITORY = Companion("qin-optimization-skill", SITE_FILES + tuple(f"{domain}/GUIDE.md" for domain in sorted(DOMAINS)))
resolve = REPOSITORY.resolve
update = REPOSITORY.update


def topic(parts):
    """Keep the existing topic address space while reading the current companion guides."""
    root = resolve()
    if parts[1:] == ("SKILL.md",):
        parts = (parts[0], "GUIDE.md")
    text = checked_file(root, *parts).read_text(encoding="utf-8")
    text = text.replace("/GUIDE.md", "/SKILL.md")
    # External guides link to the public host on GitHub. The installed reader uses the local host.
    parent = "../" * (len(parts) - 1)
    return text.replace("](" + HOST_LINK + "unity-", "](" + parent + "unity-")


def environment(root):
    """Leave the invoking Python untouched when a CLI needs the optional image readers."""
    with installation_lock():
        env = root / ".venv"
        if env.resolve() != env:
            raise ValueError(f"Refusing a redirected environment at {env}")
        if not env.exists():
            subprocess.run([sys.executable, "-m", "venv", str(env)], cwd=root, timeout=120, check=True,
                           **hidden_process_options())
        python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        probe = [python, "-IB", "-c", "import PIL, numpy, UnityPy"]
        if subprocess.run(probe, cwd=root, stderr=subprocess.DEVNULL, timeout=60,
                          **hidden_process_options()).returncode:
            subprocess.run([python, "-I", "-m", "pip", "install", "--disable-pip-version-check",
                            "-r", str(checked_file(root, "requirements.txt"))], cwd=root,
                           stdout=sys.stderr, check=True, timeout=300, **hidden_process_options())
            subprocess.run(probe, cwd=root, check=True, timeout=60, **hidden_process_options())
        return python


def dispatch(namespace):
    """Forward the old file and module names, keeping the user's working directory and arguments."""
    file = Path(namespace["__file__"]).resolve()
    domain = file.parents[1].name
    if domain not in DOMAINS or file.parent.name != "scripts" or file.suffix != ".py":
        raise ValueError(f"Unknown optimization entry: {file}")
    root = resolve()
    target = checked_file(root, domain, "scripts", file.name)
    if namespace["__name__"] == "__main__":
        needs = ("PIL", "numpy", "UnityPy") if domain == "unity-game-assets-list-skill" else ("PIL",)
        if domain != "unity-game-assets-list-skill" and file.name in (
            "webgl_tiers.py", "draw_calls.py", "image_review.py", "sweep_effects.py", "compact_ui.py", "audit_ui.py", "replay.py"
        ):
            needs = ("PIL", "numpy")
        if domain == "unity-performance-skill" and file.name not in ("webgl_tiers.py", "draw_calls.py", "atlas_check.py", "compare_image_replays.py"):
            needs = ()
        if domain == "unity-performance-skill" and file.name == "web_content.py":
            needs = ("PIL", "numpy", "UnityPy")
        if any(find_spec(name) is None for name in needs):
            python = environment(root)
            raise SystemExit(subprocess.call([python, "-B", target, *sys.argv[1:]], **hidden_process_options()))
        sys.argv[0] = str(target)
    sys.path.insert(0, str(target.parent))
    namespace["__file__"] = str(target)
    exec(compile(target.read_bytes(), str(target), "exec", dont_inherit=True), namespace)


def local_view(selection=None, list_only=False):
    """Read only the files packaged alongside this script, even on first use."""
    base = Path(__file__).resolve().parents[2] / "unity-performance-skill/assets/CaseLibrary"
    page = checked_file(base, "index.html")
    data = checked_file(base, "catalog.js").read_text(encoding="utf-8")
    entries = json.loads(data.removeprefix("const catalog = ").strip().removesuffix(";"))
    if list_only:
        return "\n".join("\t".join([row["number"], row["id"], row["title"]]) for row in entries)
    if not selection:
        return page.as_uri()
    key = selection.strip().lower()
    if key.isdecimal():
        key = key.zfill(2)
    for item in entries:
        if key in (item["number"], item["id"], item["title"].lower()):
            return page.as_uri() + "#case=" + item["number"]
    raise ValueError("Unknown example. Use site --list to see the available cases.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="command", required=True)
    actions.add_parser("path", help="Verify the checkout without downloading it.")
    setup = actions.add_parser("setup", help="Clone on first use and print the checkout root.")
    setup.add_argument("--with-deps", action="store_true", help="Prepare the isolated Python readers too.")
    actions.add_parser("update", help="Fast-forward a clean main checkout.")
    site = actions.add_parser("site", help="Open bundled comparisons or deployment rules offline.")
    site.add_argument("case", nargs="?", help="Optional number, title or case ID")
    site.add_argument("--list", action="store_true", help="Print case numbers and names")
    site.add_argument("--no-open", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "site":
            url = local_view(args.case, args.list)
            print(url)
            if not args.no_open and not args.list and not webbrowser.open(url):
                parser.exit(1, "Open the printed local URL in a browser.\n")
            return
        root = update() if args.command == "update" else resolve(args.command != "path")
        if args.command == "setup" and args.with_deps:
            environment(root)
        print(root)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
