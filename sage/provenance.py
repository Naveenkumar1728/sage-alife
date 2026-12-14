"""Provenance capture (CLAUDE.md §1.6).

"Every run is seeded and writes its full config, seed, code version (git hash)
and outputs to its own folder."

This module gathers the parts that are not the config itself: the git state of
the working tree, the versions of the packages whose behaviour the results
depend on, and the interpreter and platform.

Package versions are recorded because ``mrestimator`` and ``powerlaw`` produce
the numbers that CLAUDE.md §7 is judged on (IMPLEMENTATION_PLAN.md §2), and a
result is not reproducible without knowing which version produced it.
"""

from __future__ import annotations

import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path
from typing import Any

__all__ = ["TRACKED_PACKAGES", "utc_timestamp", "git_info", "package_versions", "collect"]

# Packages whose version can change a recorded number.
TRACKED_PACKAGES: tuple[str, ...] = (
    "numpy",
    "scipy",
    "numba",
    "llvmlite",
    "mrestimator",
    "powerlaw",
    "pytest",
)

_GIT_TIMEOUT_S = 10
_VERSION_PARTS = 3  # major, minor, micro


def utc_timestamp() -> str:
    """Current UTC time, ISO 8601 with a trailing Z."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _git(repo_root: Path, *args: str) -> str | None:
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_root), *args],
            capture_output=True,
            text=True,
            timeout=_GIT_TIMEOUT_S,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def git_info(repo_root: str | Path) -> dict[str, Any]:
    """Git state of the working tree.

    ``commit`` is ``None`` when the repository has no commits yet, in which case
    ``complete`` is False: CLAUDE.md §1.6 asks for a code version, and an
    uncommitted tree does not have one. The caller decides what to do about
    that; this function only reports.

    ``dirty`` is True when tracked files differ from HEAD or untracked files are
    present, which also makes the recorded hash an incomplete description of the
    code that ran.
    """
    repo_root = Path(repo_root)

    commit = _git(repo_root, "rev-parse", "HEAD")
    # --show-current still reports the branch on a repository with no commits,
    # where rev-parse fails.
    branch = _git(repo_root, "branch", "--show-current")
    status = _git(repo_root, "status", "--porcelain")

    is_repo = _git(repo_root, "rev-parse", "--is-inside-work-tree") == "true"
    dirty = None if status is None else bool(status)

    notes = []
    if not is_repo:
        notes.append("not a git repository")
    elif commit is None:
        notes.append("repository has no commits yet; there is no code version to record")
    if dirty:
        notes.append("working tree has uncommitted or untracked changes")

    return {
        "is_repo": is_repo,
        "commit": commit,
        "branch": branch,
        "dirty": dirty,
        "complete": bool(is_repo and commit is not None and dirty is False),
        "notes": notes,
    }


def package_versions() -> dict[str, str | None]:
    """Installed version of each tracked package, or None if absent."""
    versions: dict[str, str | None] = {}
    for name in TRACKED_PACKAGES:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def collect(repo_root: str | Path) -> dict[str, Any]:
    """Everything that describes the code and environment behind a run."""
    return {
        "timestamp_utc": utc_timestamp(),
        "git": git_info(repo_root),
        "packages": package_versions(),
        "python": {
            "version": sys.version,
            "version_info": list(sys.version_info[:_VERSION_PARTS]),
            "executable": sys.executable,
        },
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "processor": platform.processor(),
        },
        "argv": list(sys.argv),
    }
