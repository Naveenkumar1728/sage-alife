"""Tests for run folders and provenance (CLAUDE.md §1.6).

"Every run is seeded and writes its full config, seed, code version (git hash)
and outputs to its own folder."
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, provenance, runfolder  # noqa: E402
from sage_testkit import BASELINE_CONFIG, REPO_ROOT, assert_raises  # noqa: E402

SEEDS = {"geometry": 1, "contacts": 2, "topology": 3, "stiffness": 4, "pokes": 5}


def _runnable(**overrides):
    base = config.load(BASELINE_CONFIG)
    return config.apply_overrides(base, {"firing.G": 1.0, **overrides})


# --------------------------------------------------------------------------
# Provenance
# --------------------------------------------------------------------------


def test_git_info_recognises_this_repository():
    info = provenance.git_info(REPO_ROOT)
    assert info["is_repo"] is True
    assert isinstance(info["complete"], bool)
    assert isinstance(info["notes"], list)
    # commit is None until the first commit exists; either way it must be recorded
    assert "commit" in info


def test_git_info_on_a_non_repository():
    with tempfile.TemporaryDirectory() as tmp:
        info = provenance.git_info(tmp)
        assert info["complete"] is False
        assert info["notes"]


def test_package_versions_covers_every_tracked_package():
    versions = provenance.package_versions()
    assert set(versions) == set(provenance.TRACKED_PACKAGES)
    assert versions["numpy"] is not None


def test_collect_has_the_fields_a_run_needs():
    prov = provenance.collect(REPO_ROOT)
    for key in ("timestamp_utc", "git", "packages", "python", "platform", "argv"):
        assert key in prov, f"provenance is missing '{key}'"
    assert prov["timestamp_utc"].endswith("Z")


# --------------------------------------------------------------------------
# Run folder creation
# --------------------------------------------------------------------------


def test_create_writes_config_seeds_and_provenance():
    cfg = _runnable()
    with tempfile.TemporaryDirectory() as tmp:
        folder = runfolder.create(
            tmp,
            "primary-G1.0-seed1",
            cfg,
            SEEDS,
            repo_root=REPO_ROOT,
            dev=True,
            source_config_path=BASELINE_CONFIG,
            overrides={"firing.G": 1.0},
        )
        assert folder.is_dir()
        for name in (
            "config.resolved.json",
            "config.source.toml",
            "seeds.json",
            "provenance.json",
        ):
            assert (folder / name).is_file(), f"run folder is missing {name}"

        assert runfolder.read_resolved_config(folder) == cfg

        with (folder / "seeds.json").open(encoding="utf-8") as fh:
            assert json.load(fh) == SEEDS

        prov = runfolder.read_provenance(folder)
        assert prov["label"] == "primary-G1.0-seed1"
        assert prov["overrides"] == {"firing.G": 1.0}
        assert prov["run_folder"] == str(folder)
        assert "git" in prov and "packages" in prov
        assert prov["dev"] is True
        assert prov["reportable"] is False
        assert prov["provisional"] == {}, "§14.2: no reading is provisional any more"


def test_source_config_is_copied_verbatim():
    with tempfile.TemporaryDirectory() as tmp:
        folder = runfolder.create(
            tmp, "copy", _runnable(), SEEDS, repo_root=REPO_ROOT,
            dev=True,
            source_config_path=BASELINE_CONFIG,
        )
        assert (folder / "config.source.toml").read_bytes() == BASELINE_CONFIG.read_bytes()


def test_source_config_is_optional():
    with tempfile.TemporaryDirectory() as tmp:
        folder = runfolder.create(tmp, "nosource", _runnable(), SEEDS, repo_root=REPO_ROOT, dev=True)
        assert not (folder / "config.source.toml").exists()
        assert (folder / "provenance.json").is_file()


def test_runs_root_is_created_if_absent():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "runs" / "nested"
        folder = runfolder.create(root, "fresh", _runnable(), SEEDS, repo_root=REPO_ROOT, dev=True)
        assert folder.is_dir()
        assert folder.parent == root


def test_repeated_creation_does_not_collide():
    """Two runs started in the same second must not share a folder."""
    with tempfile.TemporaryDirectory() as tmp:
        made = [
            runfolder.create(tmp, "same-label", _runnable(), SEEDS, repo_root=REPO_ROOT, dev=True)
            for _ in range(3)
        ]
        assert len({str(p) for p in made}) == 3
        for folder in made:
            assert (folder / "provenance.json").is_file()


def test_label_is_sanitised_for_the_path():
    with tempfile.TemporaryDirectory() as tmp:
        folder = runfolder.create(
            tmp, "sweep/G=2.5 seed:1", _runnable(), SEEDS, repo_root=REPO_ROOT, dev=True
        )
        assert folder.is_dir()
        for bad in "/\\:= ":
            assert bad not in folder.name
        # the unsanitised label is still recorded
        assert runfolder.read_provenance(folder)["label"] == "sweep/G=2.5 seed:1"


# --------------------------------------------------------------------------
# Refusals
# --------------------------------------------------------------------------


def test_a_run_without_G_is_refused():
    cfg = config.load(BASELINE_CONFIG)
    with tempfile.TemporaryDirectory() as tmp:
        exc = assert_raises(
            config.ConfigError,
            runfolder.create,
            tmp,
            "noG",
            cfg,
            SEEDS,
            repo_root=REPO_ROOT,
            dev=True,
        )
        assert "firing.G" in str(exc)
        assert not any(Path(tmp).iterdir()), "no folder should be left behind"


def test_an_invalid_config_is_refused():
    cfg = _runnable()
    cfg["topology"]["p_long"] = 2.0
    with tempfile.TemporaryDirectory() as tmp:
        assert_raises(
            config.ConfigError,
            runfolder.create,
            tmp,
            "bad",
            cfg,
            SEEDS,
            repo_root=REPO_ROOT,
            dev=True,
        )


def test_bad_seeds_are_refused():
    cfg = _runnable()
    with tempfile.TemporaryDirectory() as tmp:
        for seeds in ({}, {"geometry": "one"}, {"geometry": -1}, {"": 1}, {"geometry": True}):
            assert_raises(
                runfolder.RunFolderError,
                runfolder.create,
                tmp,
                "seeds",
                cfg,
                seeds,
                repo_root=REPO_ROOT,
                dev=True,
            )


def test_unusable_label_is_refused():
    cfg = _runnable()
    with tempfile.TemporaryDirectory() as tmp:
        for label in ("", "   ", "///"):
            assert_raises(
                runfolder.RunFolderError,
                runfolder.create,
                tmp,
                label,
                cfg,
                SEEDS,
                repo_root=REPO_ROOT,
                dev=True,
            )


def test_missing_source_config_is_refused():
    cfg = _runnable()
    with tempfile.TemporaryDirectory() as tmp:
        assert_raises(
            runfolder.RunFolderError,
            runfolder.create,
            tmp,
            "missing-source",
            cfg,
            SEEDS,
            repo_root=REPO_ROOT,
            dev=True,
            source_config_path=Path(tmp) / "nope.toml",
        )


# --------------------------------------------------------------------------
# Reportability (CLAUDE.md v2 §1 rule 6)
# --------------------------------------------------------------------------


def test_a_reportable_run_is_refused_on_a_dirty_or_uncommitted_tree():
    """Pilot and campaign runs must refuse without a clean commit."""
    git = provenance.git_info(REPO_ROOT)
    cfg = _runnable()
    with tempfile.TemporaryDirectory() as tmp:
        if git["complete"]:
            folder = runfolder.create(tmp, "reportable", cfg, SEEDS, repo_root=REPO_ROOT)
            assert runfolder.read_provenance(folder)["reportable"] is True
        else:
            exc = assert_raises(
                runfolder.RunFolderError,
                runfolder.create,
                tmp,
                "reportable",
                cfg,
                SEEDS,
                repo_root=REPO_ROOT,
            )
            assert "refusing" in str(exc)
            assert not any(Path(tmp).iterdir()), "no folder should be left behind"


def test_a_reportable_run_is_always_refused_outside_a_repository():
    cfg = _runnable()
    with tempfile.TemporaryDirectory() as outside:
        with tempfile.TemporaryDirectory() as tmp:
            exc = assert_raises(
                runfolder.RunFolderError,
                runfolder.create,
                tmp,
                "reportable",
                cfg,
                SEEDS,
                repo_root=outside,
            )
            assert "refusing" in str(exc)


def test_a_dev_run_is_allowed_outside_a_repository_but_marked_non_reportable():
    cfg = _runnable()
    with tempfile.TemporaryDirectory() as outside:
        with tempfile.TemporaryDirectory() as tmp:
            folder = runfolder.create(
                tmp, "devrun", cfg, SEEDS, repo_root=outside, dev=True
            )
            prov = runfolder.read_provenance(folder)
            assert prov["reportable"] is False
            assert prov["dev"] is True
