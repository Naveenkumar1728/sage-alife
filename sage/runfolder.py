"""Run folders (CLAUDE.md §1.6).

"Every run is seeded and writes its full config, seed, code version (git hash)
and outputs to its own folder."

:func:`create` makes that folder and writes the four things that must exist
before a single step is simulated:

``config.resolved.json``
    the config actually used, after sweep overrides -- the values the run ran on
``config.source.toml``
    a verbatim copy of the baseline file, when one was given
``seeds.json``
    the seed of every named random stream
``provenance.json``
    git state, package versions, interpreter, platform, timestamp, whether the
    run is reportable, and any provisional settings it ran under

Reportability (CLAUDE.md v2 §1 rule 6)
--------------------------------------
Pilot and campaign runs **refuse to start** if there is no commit or the working
tree is dirty, because without a clean commit there is no code version to record
and the run is not reproducible. Development runs pass ``dev=True``; they are
recorded with ``reportable: false`` and can never feed §7.

Outputs written later (recorded series, event log, snapshots, reports) go in the
same folder. ``runs/`` is git-ignored: a run is reproducible from its config,
its seeds and its git hash (IMPLEMENTATION_PLAN.md IC-8).

Seeds are recorded exactly as given and are not derived from one another here.
How a "seed" maps onto the individual streams -- geometry, contacts, topology,
stiffness, pokes -- is an open design question (OPEN_QUESTIONS.md OQ-21), so
this module records what it is handed and invents nothing.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from . import config as config_mod
from . import provenance as provenance_mod

__all__ = ["RunFolderError", "create", "read_provenance", "read_resolved_config"]

_MAX_COLLISION_SUFFIX = 1000


class RunFolderError(Exception):
    """A run folder could not be created."""


def _safe_label(label: str) -> str:
    """Reduce a label to characters that are safe in a path on any platform."""
    if not label or not label.strip():
        raise RunFolderError("run label must be a non-empty string")
    cleaned = "".join(ch if (ch.isalnum() or ch in "-_.") else "-" for ch in label.strip())
    cleaned = cleaned.strip("-")
    if not cleaned:
        raise RunFolderError(f"run label {label!r} contains no usable characters")
    return cleaned


def _validate_seeds(seeds: dict[str, int]) -> None:
    if not isinstance(seeds, dict) or not seeds:
        raise RunFolderError(
            "seeds must be a non-empty mapping of stream name to integer seed "
            "(CLAUDE.md §1.6: every run is seeded)"
        )
    for name, value in seeds.items():
        if not isinstance(name, str) or not name:
            raise RunFolderError(f"seed stream names must be non-empty strings, got {name!r}")
        if isinstance(value, bool) or not isinstance(value, int):
            raise RunFolderError(f"seed for stream '{name}' must be an integer, got {value!r}")
        if value < 0:
            raise RunFolderError(f"seed for stream '{name}' must be non-negative, got {value}")


def _unique_dir(runs_root: Path, stem: str) -> Path:
    candidate = runs_root / stem
    if not candidate.exists():
        return candidate
    for suffix in range(2, _MAX_COLLISION_SUFFIX):
        candidate = runs_root / f"{stem}-{suffix}"
        if not candidate.exists():
            return candidate
    raise RunFolderError(f"could not find a free run folder name for '{stem}' under {runs_root}")


def _write_json(path: Path, payload: Any) -> None:
    with path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, sort_keys=True)
        fh.write("\n")


def create(
    runs_root: str | Path,
    label: str,
    cfg: dict[str, Any],
    seeds: dict[str, int],
    *,
    repo_root: str | Path | None = None,
    source_config_path: str | Path | None = None,
    overrides: dict[str, Any] | None = None,
    dev: bool = False,
) -> Path:
    """Create a run folder and write its provenance. Returns the folder path.

    Parameters
    ----------
    runs_root : the ``runs/`` directory; created if absent
    label : short run name, e.g. ``"primary-G2.5-seed1"``; sanitised for the path
    cfg : the *resolved* config, i.e. baseline with sweep overrides applied
    seeds : ``{stream name: seed}``, recorded verbatim (see OQ-21)
    repo_root : repository whose git state is recorded; defaults to the package's
        parent directory
    source_config_path : baseline TOML file to copy in alongside the resolved config
    overrides : the sweep overrides that produced ``cfg``, recorded so that the
        difference from the baseline is legible without diffing
    dev : development run. Skips the clean-commit requirement and marks the run
        ``reportable: false``. Never use for a pilot or campaign run (§1 rule 6)

    Raises
    ------
    ConfigError : if the config is invalid or incomplete for a run
    RunFolderError : if the label or seeds are unusable, the git state is not
        clean and ``dev`` is False, or the folder cannot be made
    """
    config_mod.validate(cfg, for_run=True)
    _validate_seeds(seeds)

    if repo_root is None:
        repo_root = Path(__file__).resolve().parent.parent

    # Checked before anything is created (§1 rule 6).
    git = provenance_mod.git_info(repo_root)
    if not dev and not git["complete"]:
        raise RunFolderError(
            "refusing to start a reportable run: "
            + "; ".join(git["notes"] or ["git state is not clean"])
            + ". CLAUDE.md §1 rule 6 requires a commit and a clean working tree, so "
            "that the run records a real code version. Commit first, or pass dev=True "
            "for a development run that is recorded as non-reportable and can never "
            "feed §7."
        )

    # Checked before anything is created, so a bad argument never leaves a
    # half-written run folder behind.
    source = None
    if source_config_path is not None:
        source = Path(source_config_path)
        if not source.is_file():
            raise RunFolderError(f"source config not found: {source}")

    runs_root = Path(runs_root)
    stem =f"{provenance_mod.utc_timestamp().replace(':', '')}_{_safe_label(label)}"

    try:
        runs_root.mkdir(parents=True, exist_ok=True)
        folder = _unique_dir(runs_root, stem)
        folder.mkdir()
    except OSError as exc:
        raise RunFolderError(f"could not create run folder under {runs_root}: {exc}") from exc

    prov = provenance_mod.collect(repo_root)
    prov["label"] = label
    prov["run_folder"] = str(folder)
    prov["overrides"] = dict(overrides or {})
    prov["dev"] = bool(dev)
    prov["reportable"] = not dev
    prov["provisional"] = config_mod.provisional_settings(cfg)

    _write_json(folder / "config.resolved.json", cfg)
    _write_json(folder / "seeds.json", dict(seeds))
    _write_json(folder / "provenance.json", prov)

    if source is not None:
        shutil.copyfile(source, folder / "config.source.toml")

    return folder


def read_provenance(folder: str | Path) -> dict[str, Any]:
    """Read back ``provenance.json`` from a run folder."""
    with (Path(folder) / "provenance.json").open(encoding="utf-8") as fh:
        return json.load(fh)


def read_resolved_config(folder: str | Path) -> dict[str, Any]:
    """Read back ``config.resolved.json`` from a run folder."""
    with (Path(folder) / "config.resolved.json").open(encoding="utf-8") as fh:
        return json.load(fh)
