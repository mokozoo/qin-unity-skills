"""Open a read-only Unity source review with all output in the selected game's Cache."""

import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import time
from uuid import uuid4

from audit_assets import audit, git, read, save
from texture_review import analyze
from hidden_process import hidden_process_options
from player_gallery import write_review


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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True, help="Root containing Assets, Packages and ProjectSettings")
    parser.add_argument("--usage", type=Path, help="Snapshot-bound game review of peak display and zoom")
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
            findings = analyze(report, read(args.usage))
            args.out = output
            summary = save(args, report)
            index = output / FILES[0]
            previews = write_review(report, index, title=args.title, language=args.language, max_bytes=args.max_bytes, edge=args.edge)
            page = index.read_bytes()
            summary.update(textures=findings, index=str(index), previews=previews, kept=keep)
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
