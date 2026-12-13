"""Open a read-only Unity source review with all output in the selected game's Cache."""

import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import time
from uuid import uuid4

from audit_assets import audit, git, read, save
from texture_review import analyze
from hidden_process import hidden_process_options
from player_gallery import project_view, write_review
from scene_assets import scene_guids


FILES = ("index.html", "assets.csv", "audit.json")
WORKFLOW = Path.home() / ".agents/skills/qin-codex-skills/workflow-skill/scripts"


@contextmanager
def review_directory(project, task, keep):
    """Allocate one fresh run and protect only a requested, complete snapshot."""
    cache = project / "Cache"
    if cache.resolve() != cache or cache.is_symlink():
        raise ValueError("The game's Cache must be a local directory, not a link.")
    if not WORKFLOW.is_dir():
        run = cache / ("temp-asset-review-" + uuid4().hex)
        if any((root / ".git").exists() for root in (project, *project.parents)):
            ignored = subprocess.run(["git", "-C", str(project), "check-ignore", "-q", "--", run.relative_to(project).as_posix()], capture_output=True, timeout=30, **hidden_process_options())
            if ignored.returncode:
                raise ValueError("Ignore the game's Cache in Git before reviewing.")
            if git(project, "ls-files", "-z", "--", "Cache"):
                raise ValueError("The game's Cache contains tracked files.")
        run.mkdir(mode=0o700, parents=True)
        complete = False
        try:
            yield run / "review"
            complete = keep
        finally:
            if not complete:
                shutil.rmtree(run)
        return

    sys.path.insert(0, str(WORKFLOW))
    import task_artifact_paths as paths
    import task_cache_cleanup as cleanup

    if not keep:
        with paths.task_artifact_scope(project, task) as run:
            yield run / "review"
        return

    run = paths.resolve_task_artifact_root(project, task, create=True)
    plan = dict(purpose="Saved Unity asset review", delete=["."], outputs=[], trigger="verified-result-reported",
                retain=[dict(path="review/" + name, kind="user-hold", consumer="Local project asset review", reason="Requested offline report and source inventory", until="The owner retires this saved review") for name in FILES])
    try:
        cleanup.plan_run(project, task, run, plan)
        yield run / "review"
        cleanup.touch_run(project, task, run, state="retained", reason="Saved local asset review for this game")
    except BaseException:
        cleanup.plan_run(project, task, run, dict(plan, retain=[]))
        result = cleanup.checkpoint(project, task, phase="delivery", current_run=run, apply=True, requested_only=True)
        if not result["requested_complete"]:
            print(f"Review cleanup pending: {run}", file=sys.stderr)
        raise


def serve(page, summary):
    """Serve just the generated page, with no directory or source-file access."""
    route = "/" + secrets.token_urlsafe(24) + "/"

    class ReviewHandler(BaseHTTPRequestHandler):
        timeout = 10

        def do_GET(self):
            if self.path != route or self.headers.get("Host") != host:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(page)

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), ReviewHandler) as server:
        host = f"127.0.0.1:{server.server_port}"
        server.timeout = 1
        deadline = time.monotonic() + 3600
        print(json.dumps(dict(summary, url="http://" + host + route, serverSeconds=3600)), flush=True)
        while time.monotonic() < deadline:
            server.handle_request()


def registered_game(project, owner):
    """Resolve a local registration by the full checkout path, never by folder name."""
    if owner:
        roots = [owner.expanduser().resolve(strict=True)]
    else:
        roots = [parent / folder for parent in project.parents
                 for folder in ("YoFaAssets", "YoFa/YoFaAssets", "YoFaGames/YoFaAssets")]
        if os.environ.get("YOFA_ASSETS_ROOT"):
            roots.append(Path(os.environ["YOFA_ASSETS_ROOT"]).expanduser().resolve())
    for root in roots:
        registry = root / "website/project-links.json"
        if not registry.is_file():
            continue
        links = read(registry)
        if not isinstance(links, dict):
            raise ValueError(f"Invalid YoFaAssets project registry: {registry}")
        matches = []
        for key, link in links.items():
            match = re.fullmatch(r"game-systems-([a-z0-9][a-z0-9_-]*)", key)
            path = link.get("projectPath") if isinstance(link, dict) else None
            if (match and isinstance(path, str) and path and not Path(path).is_absolute()
                    and (root / path).resolve() == project):
                matches.append(match[1])
        if len(matches) > 1:
            raise ValueError("Multiple registered games point to this checkout.")
        if matches:
            return root, matches[0]
    if owner:
        raise ValueError("The selected YoFaAssets registry does not point to this Unity project.")
    return None, None


def review_player(args, report):
    """Only use a complete Player snapshot for this exact set of saved Unity inputs."""
    project = Path(report["project"])
    file = args.player_inventory
    game = None
    target = None
    if not file:
        root, game = registered_game(project, args.yofa_root)
        if not root:
            return None, "unregistered"
        file = root / "Cache/remote-yofa-assets-site/player-assets" / game / "inventory.json"
        catalog = root / "resources/art-collections/project-art-registry.json"
        if not args.title and catalog.is_file():
            args.title = next((row["displayName"] for row in read(catalog)["projects"] if row["id"] == game), None)
        settings = root / "website/package-size/sources.json"
        if settings.is_file():
            target = read(settings).get("inventoryTargets", {}).get(game)
        if not file.is_file() or file.resolve() != file:
            return None, "missing"
    try:
        receipt = read(file)
        if (not isinstance(receipt, dict) or not receipt.get("assets") or not receipt.get("target")
                or receipt.get("sourceChangedDuringCapture") is not False or receipt.get("sizeBasis") != "source-file"
                or receipt.get("sourceInputsFingerprint") != report["sourceInputsFingerprint"]
                or (target and receipt["target"] != target)):
            raise ValueError("The Player inventory is stale or belongs to another project or target.")
        # Reuse the gallery validator. The audit supplies the previews in a single pass.
        view = project_view(receipt, None, args.title or project.name, args.language)
        view["projectId"] = game
        if "sceneGuids" not in receipt:
            view["sceneGuids"] = scene_guids(receipt, project)
    except (OSError, ValueError, KeyError, TypeError) as error:
        if args.player_inventory:
            raise
        print(f"Using project sources only: {error}", file=sys.stderr)
        return None, "unavailable"
    report["player"] = {k: view[k] for k in ("projectId", "target", "capturedAt", "scenes", "sceneGuids")}
    report["player"]["addressableScenes"] = view.get("addressableScenes", [])
    inputs = {row["path"]: row for row in view["assets"]}
    report["player"]["bytes"] = sum(row["bytes"] for row in inputs.values())
    for row in report["rows"]:
        entry = inputs.get(row["path"])
        if entry and entry["bytes"] == row["bytes"]:
            row.update(packedBy=entry["includedBy"], sceneIndices=entry.get("sceneIndices", []))
    return view, "current"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="Root containing Assets, Packages and ProjectSettings")
    parser.add_argument("--usage", type=Path, help="Snapshot-bound game review of peak display and zoom")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--yofa-root", type=Path, help="Registered YoFaAssets checkout for this game")
    source.add_argument("--inventory", dest="player_inventory", type=Path, help="Complete matching Player inventory")
    parser.add_argument("--title", help="Display name of this game")
    parser.add_argument("--language", choices=("en", "zh"), default="en")
    parser.add_argument("--max-bytes", type=int, default=1000000)
    parser.add_argument("--edge", type=int, default=4092)
    parser.add_argument("--task-id", default=os.environ.get("CODEX_THREAD_ID") or "asset-review-" + uuid4().hex)
    parser.add_argument("--serve", action="store_true", help="Print a private loopback URL and serve for one hour")
    parser.add_argument("--keep", action="store_true", help="Keep the offline snapshot after serving")
    parser.set_defaults(inventory=None, probe=None, spec=None, path=None, scene_id=None, quick=True)
    args = parser.parse_args()
    if min(args.max_bytes, args.edge) <= 0:
        parser.error("Use positive byte and pixel thresholds.")
    try:
        project = args.project.resolve(strict=True)
        if not (project / "ProjectSettings/ProjectVersion.txt").is_file():
            parser.error("Select a Unity project root containing ProjectSettings/ProjectVersion.txt.")
        keep = args.keep or not args.serve
        with review_directory(project, args.task_id, keep) as output:
            os.environ.update(TMP=str(output.parent), TEMP=str(output.parent), TMPDIR=str(output.parent))
            report = audit(args)
            player, state = review_player(args, report)
            report["playerStatus"] = state
            findings = analyze(report, read(args.usage))
            args.out = output
            summary = save(args, report)
            index = output / FILES[0]
            previews = write_review(report, index, title=args.title, language=args.language, max_bytes=args.max_bytes,
                                    edge=args.edge, player=player)
            page = index.read_bytes()
            summary.update(textures=findings, index=str(index), previews=previews, kept=keep, playerStatus=state,
                           playerBytes=report.get("player", {}).get("bytes"))
            if not keep:
                serve(page, summary)
        if not args.serve:
            print(json.dumps(summary))
        elif keep:
            serve(page, summary)
    except KeyboardInterrupt:
        return 130
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, ImportError, subprocess.SubprocessError) as error:
        parser.exit(2, f"Asset review stopped: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
