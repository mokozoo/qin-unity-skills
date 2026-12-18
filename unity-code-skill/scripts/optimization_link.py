"""Use Qin Optimization from the one Git checkout owned by the installed Unity pack."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from importlib.util import find_spec
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import webbrowser

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hidden_process import hidden_process_options

NAME = "qin-optimization-skill"
REMOTE = f"https://github.com/qinbatista/{NAME}.git"
GROUP = Path.home().resolve() / ".agents" / "skills" / "qin-unity-skills"
DOMAINS = frozenset(("unity-performance-skill", "unity-game-assets-list-skill",
                     "unity-ui-art-optimization-skill", "unity-procedural-art-skill"))
HOST_LINK = "https://github.com/qinbatista/qin-unity-skills/blob/master/"


def destination():
    return GROUP / "Cache" / f"remote-{NAME}"


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, check=True, timeout=300,
                          stdout=subprocess.PIPE, encoding="utf-8", **hidden_process_options()).stdout.strip()


def checked_file(root, *parts):
    file = root.joinpath(*parts)
    if not file.is_file() or file.resolve() != file or root not in file.parents:
        raise ValueError(f"Missing or redirected Qin Optimization file: {file}")
    return file


def checkout(root):
    """Reject incomplete, redirected, unrelated and parent repositories before execution."""
    if root.resolve() != root or not (root / ".git").is_dir() or (root / ".git").is_symlink():
        raise ValueError(f"Expected an independent Qin Optimization Git checkout at {root}")
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError(f"Unexpected Git root for {root}")
    origin = git(root, "remote", "get-url", "origin")
    if not re.fullmatch(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                        r"qinbatista/qin-optimization-skill(?:\.git)?/?", origin, re.I):
        raise ValueError(f"Expected the Qin Optimization origin {REMOTE} at {root}")
    for entry in ("SKILL.md", "index.html", "requirements.txt", "site/app.js", "site/cases.js"):
        checked_file(root, entry)
    for domain in DOMAINS:
        checked_file(root, domain, "GUIDE.md")
    return root


@contextmanager
def installation_lock():
    """Share the pack installer's lock during a clone, dependency setup or update."""
    if GROUP.resolve() != GROUP:
        raise ValueError(f"Expected a direct Skill group at {GROUP}")
    GROUP.parent.mkdir(parents=True, exist_ok=True)
    lock = GROUP.parent / f".{GROUP.name}.install-lock"
    deadline = time.monotonic() + 360
    while True:
        try:
            lock.mkdir()
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise RuntimeError(f"Another operation owns {lock}")
            time.sleep(.25)
    try:
        yield
    finally:
        lock.rmdir()


def resolve(install=True):
    """Ordinary work reuses the checkout, including any local edits, without fetching."""
    root = destination()
    if root.resolve() != root or root.is_symlink():
        raise ValueError(f"Refusing a redirected checkout at {root}")
    if not root.exists() and install:
        with installation_lock():
            if root.resolve() != root:
                raise ValueError(f"Refusing a redirected checkout at {root}")
            if not root.exists():
                root.parent.mkdir(parents=True, exist_ok=True)
                git(root.parent, "clone", "--branch", "main", "--", REMOTE, str(root))
    return checkout(root)


def update():
    """Explicit, clean, linear updates only. Never reset, stash or change branches."""
    root = resolve()
    with installation_lock():
        checkout(root)
        if git(root, "branch", "--show-current") != "main" or git(root, "status", "--porcelain"):
            raise ValueError(f"Keep the current branch and edits at {root}. Update requires a clean main.")
        git(root, "fetch", "--no-tags", "origin", "refs/heads/main")
        tip = git(root, "rev-parse", "FETCH_HEAD")
        git(root, "merge-base", "--is-ancestor", "HEAD", tip)
        if git(root, "rev-list", "--min-parents=2", f"HEAD..{tip}"):
            raise ValueError("The incoming range contains a merge commit.")
        git(root, "merge", "--ff-only", tip)
        return checkout(root)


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
            "webgl_tiers.py", "image_review.py", "sweep_effects.py", "compact_ui.py", "audit_ui.py", "replay.py"
        ):
            needs = ("PIL", "numpy")
        if domain == "unity-performance-skill" and file.name not in ("webgl_tiers.py", "compare_image_replays.py"):
            needs = ()
        if any(find_spec(name) is None for name in needs):
            python = environment(root)
            raise SystemExit(subprocess.call([python, "-B", target, *sys.argv[1:]], **hidden_process_options()))
        sys.argv[0] = str(target)
    sys.path.insert(0, str(target.parent))
    namespace["__file__"] = str(target)
    exec(compile(target.read_bytes(), str(target), "exec", dont_inherit=True), namespace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="command", required=True)
    actions.add_parser("path", help="Verify the checkout without downloading it.")
    setup = actions.add_parser("setup", help="Clone on first use and print the checkout root.")
    setup.add_argument("--with-deps", action="store_true", help="Prepare the isolated Python readers too.")
    actions.add_parser("update", help="Fast-forward a clean main checkout.")
    site = actions.add_parser("site", help="Open the local public examples without reading a game.")
    site.add_argument("--no-open", action="store_true")
    args = parser.parse_args()
    try:
        root = update() if args.command == "update" else resolve(args.command != "path")
        if args.command == "setup" and args.with_deps:
            environment(root)
        if args.command == "site":
            url = (root / "index.html").as_uri()
            print(url)
            if not args.no_open and not webbrowser.open(url):
                parser.exit(1, "Open the printed local URL in a browser.\n")
        else:
            print(root)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
