"""Resolve one independent Qin Artstation checkout and open its local workspaces."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import http.client
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
import unicodedata
import webbrowser

PACK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PACK / "unity-code-skill/scripts"))
from hidden_process import hidden_process_options

NAME = "qin-artstation-skill"
REMOTE = "https://github.com/qinbatista/" + NAME + ".git"
INDEX = Path.home() / ".config/qin-unity-skills/artstation.json"
DEFAULT = Path.home() / "Documents/AIProject" / NAME
ENTRIES = {
    "instructions": "AGENTS.md", "index": "skills/ai-index/SKILL.md",
    "styles": "skills/artstation/SKILL.md", "panels": "skills/ui-split/SKILL.md",
    "tests": "skills/testing-skill/SKILL.md", "cli": "station.py",
}
VIEWS = {"panels": "/panels", "styles": "/"}


def route(text):
    """Recognize common requests without opening a browser or touching disk."""
    text = unicodedata.normalize("NFKC", text).casefold()
    compact = re.sub(r"[\s_-]+", "", text)
    split = re.search(
        r"拆图|切图|拆素材|分层素材|panelid|uisplit|拆(?:解|分)?(?:这张)?图(?:层|片|里|中|上|的|成)|"
        r"(?:ui|界面|面板|截图|原画).{0,6}?(?:拆分|拆解|分层|拆开|拆成|切分|抠图)|"
        r"(?:拆分|拆解|拆开|拆|切分).{0,6}?(?:ui|界面|面板|截图|原画)|"
        r"(?:split|slice|decompose|extract).{0,16}(?:screen|ui|artwork|layers)", compact)
    technical = re.search(r"脚本|代码|模块|重构|逻辑|图集打包|canvas批次|script|refactor|uicode", compact)
    styles = re.search(r"画风|风格库|风格参考|风格图|美术风格|绘画风格|参考图库|参考图集|同款风格|统一风格|风格统一|"
                       r"风格(?:集合|id)|style(?:id|collection|library|reference)|artstyle|visualstyle", compact)
    if technical and not re.search(r"拆图|切图|截图|拆素材|素材分层|panelid|png|psd|artwork", compact):
        split = False
    if split:
        return "both" if styles else "panels"
    if styles or re.search(r"(?:qin)?artstation|画廊", compact):
        return "styles"
    return None


def run(command, cwd, *, capture=True, timeout=60):
    result = subprocess.run(command, cwd=cwd, check=True, timeout=timeout,
                            stdout=subprocess.PIPE if capture else sys.stderr,
                            encoding="utf-8", **hidden_process_options())
    return result.stdout.strip() if capture else None


def git(root, *args):
    return run(["git", "-C", str(root), *args], root)


def checkout(path):
    """Reject a similarly named directory or a parent repository before running code."""
    if not (path / ".git").exists() or Path(git(path, "rev-parse", "--show-toplevel")).resolve() != path:
        raise ValueError(f"Expected an independent Git checkout at {path}. Set QIN_ARTSTATION.")
    remotes = set(git(path, "remote").splitlines())
    for remote in ("origin", "upstream"):
        if remote in remotes and re.fullmatch(
                r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)qinbatista/qin-artstation-skill(?:\.git)?/?",
                git(path, "remote", "get-url", remote), re.I):
            break
    else:
        raise ValueError(f"Check the Artstation origin or upstream at {path}. Expected {REMOTE}")
    for name in (*ENTRIES.values(), "requirements.txt", "artstation/library.py", "web/index.html"):
        if not (path / name).is_file() or path not in (path / name).resolve().parents:
            raise ValueError(f"Incomplete Artstation checkout at {path}. Check {name}.")
    return path


def resolve(requested, state, install):
    chosen = requested or os.environ.get("QIN_ARTSTATION") or state.get("root")
    if chosen:
        root = Path(chosen).expanduser().resolve()
        if not root.is_dir():
            raise ValueError(f"Artstation moved from {root}. Use --checkout PATH setup to reconnect.")
        return checkout(root)
    # Only use a sibling of the actual source repository, never a random caller's working directory.
    for owner in (PACK, PACK.parent.parent.parent):
        if owner.name == "qin-unity-skills" and (owner / ".git").exists():
            sibling = owner.parent / NAME
            if sibling.exists():
                return checkout(sibling.resolve())
    if DEFAULT.exists():
        return checkout(DEFAULT.resolve())
    if not install:
        raise ValueError("No Artstation checkout found. Run setup or specify --checkout PATH.")
    dest = DEFAULT.resolve()
    parent = next(p for p in dest.parents if p.is_dir())
    inside = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=parent, timeout=10,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            **hidden_process_options()).returncode == 0
    if inside or PACK in dest.parents:
        raise ValueError("Choose an independent checkout outside the current repository with --checkout.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    run(["git", "clone", "--branch", "main", "--", REMOTE, dest], dest.parent,
        capture=False, timeout=300)
    return checkout(dest)


@contextmanager
def session():
    """Serialize discovery, initial setup and server start across games and pack updates."""
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    with INDEX.with_suffix(".lock").open("a+b") as stream:
        if os.name == "nt":
            import msvcrt
            if not stream.tell():
                stream.write(b"0")
                stream.flush()
            deadline = time.monotonic() + 360
            while True:
                stream.seek(0)
                try:
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError:
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(.25)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX)
        state = json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else {}
        if not isinstance(state, dict):
            raise ValueError(f"Invalid Artstation registration in {INDEX}")
        before = dict(state)
        yield state
        if before != state:
            tmp = INDEX.with_suffix(".new")
            tmp.write_text(json.dumps(state, ensure_ascii=False) + "\n", encoding="utf-8")
            tmp.replace(INDEX)


def environment(root):
    env = root / ".venv"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not env.exists():
        if sys.version_info < (3, 11):
            raise ValueError("Run setup with Python 3.11 or newer.")
        run([sys.executable, "-m", "venv", env], root, capture=False, timeout=120)
    if not python.is_file():
        raise ValueError(f"Check the existing environment at {env}. No files were removed.")
    probe = [python, "-I", "-B", "-c", "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)"]
    run(probe, root)
    check = [python, "-I", "-B", "-c", "import PIL, numpy, psd_tools"]
    if subprocess.run(check, cwd=root, stderr=subprocess.DEVNULL, timeout=30,
                      **hidden_process_options()).returncode:
        run([python, "-I", "-m", "pip", "install", "--disable-pip-version-check",
             "-r", "requirements.txt"], root, capture=False, timeout=300)
        run(check, root)
    return python


def library_identity(root, python, cache):
    # Ask the selected checkout to resolve its own configuration and storage defaults.
    probe = """
import json, sys
sys.path.insert(0, sys.argv[1])
from artstation.library import ROOT, Library
settings = ROOT / 'artstation.local.json'
lib = Library(sys.argv[2] or None, json.loads(settings.read_text(encoding='utf-8')) if settings.exists() else {})
print(json.dumps([lib.cache_override, {k: str(v) for k,v in lib.roots.items()}]))
"""
    return json.loads(run([python, "-I", "-B", "-c", probe, str(root), cache or ""], root))


def read_api(port, resource):
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        connection.request("GET", "/api/" + resource)
        reply = connection.getresponse()
        if reply.status == 200 and reply.getheader("Content-Type", "").startswith("application/json"):
            return json.loads(reply.read(8 * 1024 * 1024))
    except (OSError, ValueError, http.client.HTTPException):
        pass
    finally:
        connection.close()
    return None


def matches(port, identity):
    result = read_api(port, "styles")
    return (isinstance(result, dict) and "cacheOverride" in result and isinstance(result.get("styles"), list)
            and [result["cacheOverride"], result.get("paths")] == identity)


def connect(cli, root, requested_port, identity):
    if matches(requested_port, identity):
        return requested_port, None
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", requested_port))
        except OSError:
            sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen([*cli, "serve", "--port", str(port)], cwd=root,
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, start_new_session=os.name != "nt",
                               **hidden_process_options())
    try:
        deadline = time.monotonic() + 25
        while time.monotonic() < deadline and process.poll() is None:
            if matches(port, identity) and process.poll() is None:
                return port, process
            time.sleep(.2)
        raise RuntimeError(f"Artstation did not start. Run station.py serve --port {port} in {root} to inspect.")
    except BaseException:
        if process.poll() is None:
            process.terminate()
        process.wait(timeout=5)
        raise


def open_views(args, info, cli, root, python, cache, state):
    key = args.id
    views = list(VIEWS) if args.view == "both" else [args.view]
    if key is not None and (len(views) != 1 or not re.fullmatch("[0-9a-f]{12}", key)):
        raise ValueError("Use a single view and a 12-character lowercase hex ID.")
    identity = library_identity(root, python, cache)
    saved = state.get("port") if state.get("root") == str(root) and state.get("cache") == cache else None
    selected = args.port if args.port is not None else saved or 8765
    if type(selected) is not int or not 1 <= selected <= 65535:
        raise ValueError("Invalid port.")
    port, child = connect(cli, root, selected, identity)
    try:
        if key:
            obj = read_api(port, ("panel/" if args.view == "panels" else "style/") + key)
            if not isinstance(obj, dict) or obj.get("id") != key:
                raise ValueError(f"ID {key} was not found in the selected {args.view} library.")
        urls = [f"http://127.0.0.1:{port}{VIEWS[v]}" + ("#" + key if key else "") for v in views]
        if child:
            info["startedPid"] = child.pid
        info.update(urls=urls, reused=child is None)
        state.update(port=port, cache=cache)
    except BaseException:
        if child:
            child.terminate()
            child.wait(timeout=5)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", help="Existing independent qin-artstation-skill checkout")
    parser.add_argument("--cache", type=Path, help="Explicit station.py library override for this call")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("route", help="Classify only, without setup or browser access").add_argument("text")
    sub.add_parser("path", help="Print the existing Git root without cloning")
    sub.add_parser("setup", help="Locate or clone, prepare the environment and index the checkout")
    view = sub.add_parser("open", help="Open the selected local gallery")
    view.add_argument("view", help="panels, styles, both, or a short artwork request")
    view.add_argument("--id")
    view.add_argument("--port", type=int)
    view.add_argument("--no-open", action="store_true", help="Return URLs for the agent browser")
    sub.add_parser("run", help="Forward arguments to station.py").add_argument("arguments", nargs=argparse.REMAINDER)
    sub.add_parser("test", help="Run the independent repository's local test suite")
    args = parser.parse_args()
    if args.action == "route":
        print(json.dumps({"view": route(args.text)}))
        return 0
    if args.action == "open" and args.view not in (*VIEWS, "both"):
        args.view = route(args.view)
        if not args.view:
            parser.error("No art workspace matched. Choose panels, styles or both.")
    cache = str(args.cache.expanduser().resolve()) if args.cache else None
    with session() as state:
        root = resolve(args.checkout, state, args.action != "path")
        if args.action == "path":
            print(root)
            return 0
        python = environment(root)
        cli = [str(python), "-B", str(root / "station.py")] + (["--cache", cache] if cache else [])
        info = dict(root=str(root), python=str(python), branch=git(root, "branch", "--show-current"),
                    head=git(root, "rev-parse", "HEAD"), entries={k: str(root / f) for k, f in ENTRIES.items()})
        if state.get("root") != str(root):
            state.clear()
        if args.action == "open":
            open_views(args, info, cli, root, python, cache, state)
        state["root"] = str(root)
    if args.action == "test":
        # On a clean clone the atlas suite creates its first temporary library under Cache.
        (root / "Cache").mkdir(exist_ok=True)
    if args.action in ("run", "test"):
        command = ([*cli, *args.arguments] if args.action == "run" else
                   [python, "-B", "-m", "unittest", "discover", "-s", "skills/testing-skill/tests", "-v"])
        return subprocess.run(command, cwd=root, **hidden_process_options()).returncode
    print(json.dumps(info, ensure_ascii=False), flush=True)
    if args.action == "open" and not args.no_open:
        for url in info["urls"]:
            if not webbrowser.open_new_tab(url):
                print(f"Open {url} in your browser.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        sys.exit(f"Qin Artstation: {error}")
