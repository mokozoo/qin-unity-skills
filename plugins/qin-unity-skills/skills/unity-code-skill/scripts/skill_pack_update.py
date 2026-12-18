"""Update the grouped Qin Unity pack on first use or an optional session event."""

import argparse
import hashlib
import http.client
import json
import os
import runpy
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from contextlib import closing
from datetime import date
from pathlib import Path

# Command hooks run with Python -I. Import only from the installed script directory.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hidden_process import hidden_process_options


PACK = "qin-unity-skills"
PLUGIN = f"{PACK}@{PACK}"
SCRIPT = "unity-code-skill/scripts/skill_pack_update.py"
TREE = f"https://api.github.com/repos/qinbatista/{PACK}/git/trees/master?recursive=1"
INSTALLER = "install_skill_pack.py"
GROUP = Path.home().resolve() / ".agents" / "skills" / PACK
DATA = GROUP / "Cache" / "skill-updates"
DEFAULT_INSTALLER = GROUP.parent / "qin-codex-skills" / "management-skill" / "scripts" / INSTALLER
ERRORS = (OSError, ValueError, TypeError, KeyError, RuntimeError, sqlite3.Error,
          http.client.HTTPException, subprocess.SubprocessError, zipfile.BadZipFile)


def git_blob(contents):
    """Match the blob IDs in the GitHub tree without a Git checkout."""
    return hashlib.sha1(f"blob {len(contents)}\0".encode() + contents).hexdigest()


def inventory(root):
    """Keep runtime data out of the comparison. Never descend into the Artstation checkout."""
    files = {}
    folders = [root]
    while folders:
        for path in folders.pop().iterdir():
            if path == root / "Cache" or path.name in ("__pycache__", ".DS_Store"):
                continue
            if path.is_symlink():
                raise ValueError("A linked package entry needs manual review")
            if path.is_dir():
                folders.append(path)
            elif path.is_file():
                files[path.relative_to(root).as_posix()] = git_blob(path.read_bytes())
            else:
                raise ValueError("Expected regular Skill files")
    return files


def fingerprint(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def published_files():
    with urllib.request.urlopen(TREE, timeout=10) as response:
        tree = json.loads(response.read(4 * 1024 * 1024))
    if not isinstance(tree, dict) or tree["truncated"]:
        raise ValueError("Incomplete GitHub tree")
    prefix = f"plugins/{PACK}/"
    files = {}
    for entry in tree["tree"]:
        path = entry["path"]
        if entry["type"] == "blob" and path.startswith(prefix):
            relative = path[len(prefix):]
            if relative == "plugin.json":
                files[relative] = entry["sha"]
            elif relative.startswith("skills/"):
                files[relative[len("skills/"):]] = entry["sha"]
    if "plugin.json" not in files or SCRIPT not in files:
        raise ValueError("Missing Qin Unity release files")
    return files


def update_group(group, data, baseline):
    installer = runpy.run_path(str(data / INSTALLER))
    if "replace_around_cache" not in installer or not installer["require_group"](group, PACK):
        raise ValueError("Use the current Cache-preserving Qin installer")
    expected = published_files()
    target = fingerprint(expected)
    current = inventory(group)
    if current == expected:
        return "current", target
    if fingerprint(current) != baseline:
        raise ValueError("Local Skill files changed. Review them before re-enabling updates")

    # The branch may advance between requests. Only install the exact tree checked above.
    package = installer["package_files"](installer["fetch_pack"](PACK), PACK)
    downloaded = {path.as_posix(): git_blob(entry[0]) for path, entry in package.items()}
    if downloaded != expected:
        raise ValueError("The archive does not match the checked release")
    def check_original(destination):
        if inventory(destination) != current:
            raise ValueError("The installed Skills changed during download")

    installer["apply_pack"](group.parent, PACK, package, before_replace=check_original)
    if inventory(group) != expected:
        raise ValueError("Installed Skill verification failed")
    return "updated", target


def codex_plugin(*arguments):
    executable = shutil.which("codex")
    if not executable:
        raise RuntimeError("Codex CLI is missing from PATH")
    result = subprocess.run(
        [executable, "plugin", *arguments, "--json"], cwd=Path.home(),
        env=dict(os.environ, GIT_TERMINAL_PROMPT="0"), stdin=subprocess.DEVNULL,
        capture_output=True, timeout=45, check=True, **hidden_process_options(),
    )
    return json.loads(result.stdout)


def update_plugin(root):
    plugins = codex_plugin("list", "--marketplace", PACK)["installed"]
    plugin = next((item for item in plugins if item["pluginId"] == PLUGIN and item["enabled"]), None)
    if not plugin:
        return "disabled", None
    source = plugin["marketplaceSource"]["sourceType"]
    if source == "git":
        if codex_plugin("marketplace", "upgrade", PACK)["errors"]:
            raise RuntimeError("Codex could not refresh the Qin Unity marketplace")
    elif source != "local":
        raise ValueError("Unsupported Qin Unity marketplace")
    # A local marketplace belongs to its developer. Never pull or edit the checkout.
    candidate = Path(plugin["source"]["path"])
    expected = inventory(candidate)
    if "plugin.json" not in expected or f"skills/{SCRIPT}" not in expected:
        raise ValueError("Incomplete Qin Unity plugin")
    if inventory(root) == expected:
        return "current", None
    receipt = codex_plugin("add", PLUGIN)
    if receipt["pluginId"] != PLUGIN or inventory(Path(receipt["installedPath"])) != expected:
        raise ValueError("Installed plugin verification failed")
    return "updated", None


def open_state(data):
    data.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(data / "daily.sqlite3", timeout=3)
    db.execute("CREATE TABLE IF NOT EXISTS checks (id INTEGER PRIMARY KEY, day TEXT, result TEXT, baseline TEXT)")
    return db


def check_daily(data, update):
    """Commit the attempt before network I/O, including offline and cancelled runs."""
    today = date.today().isoformat()
    with closing(open_state(data)) as db:
        with db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT OR IGNORE INTO checks (id) VALUES (1)")
            day, baseline = db.execute("SELECT day, baseline FROM checks WHERE id=1").fetchone()
            if day == today:
                return
            db.execute("UPDATE checks SET day=?, result='started' WHERE id=1", (today,))
        try:
            result, baseline = update(baseline)
        except ERRORS as error:
            with db:
                db.execute("UPDATE checks SET result=? WHERE day=?", (f"failed: {error}", today))
            raise
        with db:
            db.execute("UPDATE checks SET result=?, baseline=? WHERE day=?", (result, baseline, today))
        return result


def on_use():
    """Share the daily claim with optional hooks and any machine-wide task launcher."""
    if os.environ.get("QIN_SKILLS_OFFLINE") == "1" or Path(__file__).resolve() != GROUP / SCRIPT:
        return
    check_group_paths()
    if not (GROUP / "plugin.json").is_file():
        return
    installer = DATA / INSTALLER if (DATA / INSTALLER).is_file() else DEFAULT_INSTALLER
    if not installer.is_file() or installer.resolve() != installer:
        raise ValueError("Install the current grouped Qin Unity pack to prepare its updater")
    if check_daily(DATA, lambda baseline: update_group(GROUP, installer.parent, baseline)) == "updated":
        print("updated")


def session_start(event, plugin):
    if not isinstance(event, dict) or event.get("hook_event_name") != "SessionStart":
        return
    if event.get("source") not in ("startup", "resume"):
        return
    if plugin:
        root = Path(os.environ["PLUGIN_ROOT"]).resolve()
        if (root / "skills" / SCRIPT).resolve() != Path(__file__).resolve():
            raise ValueError("Unexpected plugin root")
        return check_daily(Path(os.environ["PLUGIN_DATA"]), lambda _: update_plugin(root))
    if (GROUP / "plugin.json").is_file() and (DATA / INSTALLER).is_file():
        check_group_paths()
        return check_daily(DATA, lambda baseline: update_group(GROUP, DATA, baseline))


def write_file(path, payload):
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temporary = Path(stream.name)
    try:
        with stream:
            stream.write(payload)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def grouped_hook():
    # A plain uninstall may leave the user hook behind. Never reinstall a removed pack.
    launch = (f"import pathlib,runpy; p=pathlib.Path.home()/'.agents/skills/{PACK}/{SCRIPT}'; "
              "p.is_file() and runpy.run_path(str(p), run_name='__main__')")
    return {
        "matcher": "startup|resume",
        "hooks": [{
            "type": "command",
            "command": f'python3 -IB -c "{launch}" session',
            "commandWindows": f'py -3 -IB -c "{launch}" session',
            "async": True,
            "timeout": 120,
        }],
    }


def check_group_paths():
    paths = (GROUP.parent.parent, GROUP.parent, GROUP, GROUP / "Cache", DATA, DATA / INSTALLER, DATA / "daily.sqlite3")
    if any(path.is_symlink() for path in paths):
        raise ValueError("Expected regular installation and Cache paths")


def prepare_group(installer):
    check_group_paths()
    if not (GROUP / SCRIPT).is_file() or not (GROUP / "plugin.json").is_file():
        raise ValueError("Install the grouped Qin Unity pack first")
    source = installer.read_bytes()
    if b"def replace_around_cache(" not in source:
        raise ValueError("Download the current Cache-preserving install_skill_pack.py")
    baseline = fingerprint(inventory(GROUP))
    with closing(open_state(DATA)) as db, db:
        write_file(DATA / INSTALLER, source)
        db.execute("INSERT OR IGNORE INTO checks (id) VALUES (1)")
        db.execute("UPDATE checks SET baseline=? WHERE id=1", (baseline,))


def configure(home, enable, installer):
    path = home / "hooks.json"
    if path.is_symlink():
        raise ValueError("Review the linked hooks.json before configuring updates")
    original = path.read_bytes() if path.exists() else None
    config = json.loads(original) if original is not None else {}
    if not isinstance(config, dict) or not isinstance(config.setdefault("hooks", {}), dict):
        raise ValueError("Expected a Codex hooks object")
    groups = config["hooks"].setdefault("SessionStart", [])
    if not isinstance(groups, list):
        raise ValueError("Expected a Codex SessionStart array")
    hook = grouped_hook()
    if enable:
        prepare_group(installer)
        if hook in groups:
            return
        groups.append(hook)
    elif hook in groups:
        groups.remove(hook)
    else:
        return
    home.mkdir(parents=True, exist_ok=True)
    if (path.read_bytes() if path.exists() else None) != original:
        raise RuntimeError("Codex hooks changed during setup")
    write_file(path, (json.dumps(config, ensure_ascii=False, indent=2) + "\n").encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("use", "enable", "disable", "status", "session", "plugin"))
    parser.add_argument("--installer", type=Path, default=DEFAULT_INSTALLER)
    args = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    try:
        if args.action == "use":
            return on_use()
        if args.action in ("session", "plugin"):
            session_start(json.load(sys.stdin), args.action == "plugin")
        elif args.action == "status":
            check_group_paths()
            if (DATA / "daily.sqlite3").exists():
                with closing(open_state(DATA)) as db:
                    row = db.execute("SELECT day, result FROM checks WHERE id=1").fetchone()
                    print(f"{row[0]} {row[1]}" if row and row[0] else "No checks yet")
            else:
                print("No checks yet")
        else:
            configure(home, args.action == "enable", args.installer)
            print(f"Qin Unity session hook {args.action}d in {home / 'hooks.json'}")
    except ERRORS as error:
        if args.action == "use":
            print(f"Qin Unity update skipped: {error}", file=sys.stderr)
            return
        if args.action in ("session", "plugin"):
            print(json.dumps({"systemMessage": "Qin Unity update failed. The next automatic check is on a new day."}))
            print(error, file=sys.stderr)
        else:
            parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
