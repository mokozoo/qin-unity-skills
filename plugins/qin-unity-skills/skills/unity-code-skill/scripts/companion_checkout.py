"""Manage the installed Unity pack's independent Git checkouts."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import re
import subprocess
import time

from hidden_process import hidden_process_options

GROUP = Path.home().resolve() / ".agents" / "skills" / "qin-unity-skills"


def git(root, *args):
    result = subprocess.run(["git", *args], cwd=root, check=True, timeout=300, stdout=subprocess.PIPE, encoding="utf-8", **hidden_process_options())
    return result.stdout.strip()


def checked_file(root, *parts):
    file = root.joinpath(*parts)
    if not file.is_file() or file.resolve() != file or root not in file.parents:
        raise ValueError(f"Missing or redirected companion file: {file}")
    return file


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


@dataclass(frozen=True)
class Companion:
    name: str
    entries: tuple[str, ...]

    @property
    def remote(self):
        return f"https://github.com/qinbatista/{self.name}.git"

    def destination(self):
        return GROUP / "Cache" / f"remote-{self.name}"

    def checkout(self, root):
        """Check the Git identity and required files before reading or running anything."""
        if root.resolve() != root or not (root / ".git").is_dir() or (root / ".git").is_symlink():
            raise ValueError(f"Expected an independent {self.name} Git checkout at {root}")
        if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
            raise ValueError(f"Unexpected Git root for {root}")
        origin = git(root, "remote", "get-url", "origin")
        host = r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
        if not re.fullmatch(rf"{host}qinbatista/{re.escape(self.name)}(?:\.git)?/?", origin, re.I):
            raise ValueError(f"Expected the {self.name} origin {self.remote} at {root}")
        for entry in self.entries:
            checked_file(root, entry)
        return root

    def resolve(self, install=True):
        """Ordinary work reuses the checkout, including any local edits, without fetching."""
        root = self.destination()
        if root.resolve() != root or root.is_symlink():
            raise ValueError(f"Refusing a redirected checkout at {root}")
        if not root.exists() and install:
            with installation_lock():
                if root.resolve() != root:
                    raise ValueError(f"Refusing a redirected checkout at {root}")
                if not root.exists():
                    root.parent.mkdir(parents=True, exist_ok=True)
                    git(root.parent, "clone", "--branch", "main", "--", self.remote, str(root))
        return self.checkout(root)

    def update(self):
        """Explicit, clean, linear updates only. Never reset, stash or change branches."""
        root = self.resolve()
        with installation_lock():
            self.checkout(root)
            if git(root, "branch", "--show-current") != "main" or git(root, "status", "--porcelain"):
                raise ValueError(f"Keep the current branch and edits at {root}. Update requires a clean main.")
            git(root, "fetch", "--no-tags", "origin", "refs/heads/main")
            tip = git(root, "rev-parse", "FETCH_HEAD")
            git(root, "merge-base", "--is-ancestor", "HEAD", tip)
            if git(root, "rev-list", "--min-parents=2", f"HEAD..{tip}"):
                raise ValueError("The incoming range contains a merge commit.")
            git(root, "merge", "--ff-only", tip)
            return self.checkout(root)
