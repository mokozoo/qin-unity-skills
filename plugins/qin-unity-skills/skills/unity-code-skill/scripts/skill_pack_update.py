"""Check the selected Qin Unity installation on first use each local day."""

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

# Skill commands run with Python -I. Import only from the installed script directory.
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
    if not plugin or plugin["version"] != root.name:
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


def native_installation():
    """Resolve only this marketplace's installed copy and its version-independent Codex data."""
    script = Path(__file__).resolve()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").resolve()
    root = script.parents[3]
    if root.parent != home / "plugins/cache" / PACK / PACK or script != root / "skills" / SCRIPT:
        return None
    if not (root / "plugin.json").is_file():
        return None
    # Codex keys Agent Plugin data by marketplace, a NUL separator and plugin name.
    key = hashlib.sha256(f"{PACK}\0{PACK}".encode()).hexdigest()
    data = home / "plugins/data/agent-plugins" / key
    if data.resolve() != data or (data / "daily.sqlite3").is_symlink():
        raise ValueError("Expected a direct plugin data path")
    return root, data


def on_use():
    """Ignore source checkouts and claim the date only for the selected installation."""
    if os.environ.get("QIN_SKILLS_OFFLINE") == "1":
        return
    if Path(__file__).resolve() != GROUP / SCRIPT:
        native = native_installation()
        if native:
            root, data = native
            if check_daily(data, lambda baseline: update_plugin(root)) == "updated":
                print("updated")
        return
    check_group_paths()
    if not (GROUP / "plugin.json").is_file():
        return
    installer = DATA / INSTALLER if (DATA / INSTALLER).is_file() else DEFAULT_INSTALLER
    if not installer.is_file() or installer.resolve() != installer:
        raise ValueError("Install the current grouped Qin Unity pack to prepare its updater")
    if check_daily(DATA, lambda baseline: update_group(GROUP, installer.parent, baseline)) == "updated":
        print("updated")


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
    """Identify the old registration exactly so disable preserves other commands."""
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


def remove_legacy_hook(home):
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
    if hook not in groups:
        return
    groups.remove(hook)
    if (path.read_bytes() if path.exists() else None) != original:
        raise RuntimeError("Codex hooks changed during removal")
    write_file(path, (json.dumps(config, ensure_ascii=False, indent=2) + "\n").encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("use", "enable", "disable", "status", "session", "plugin"))
    args = parser.parse_args()
    # Older installations can still send either hook command on startup or resume.
    if args.action in ("session", "plugin"):
        return
    if args.action == "enable":
        parser.error("First-use checks are built in. Session hooks are retired.")
    try:
        if args.action == "use":
            return on_use()
        if args.action == "disable":
            home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
            remove_legacy_hook(home)
            print("First-use checks remain enabled. No matching legacy hook remains.")
            return
        native = native_installation()
        if not native:
            check_group_paths()
        path = (native[1] if native else DATA) / "daily.sqlite3"
        if path.is_file():
            with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
                row = db.execute("SELECT day, result FROM checks WHERE id=1").fetchone()
                print(f"{row[0]} {row[1]}" if row and row[0] else "No checks yet")
        else:
            print("No checks yet")
    except ERRORS as error:
        if args.action == "use":
            print(f"Qin Unity update skipped: {error}", file=sys.stderr)
            return
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
