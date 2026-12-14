"""Full state save and restore (CLAUDE.md v2 §4.13; §13 D1).

"Full state = all ring buffers and heads, rest counters, event-rest counters,
PRNG states, step counter."

§13 D1 makes this load-bearing: every run snapshots at least every 30 minutes,
can be stopped at any time, and must resume **bitwise-identically**. So a
snapshot has to capture everything the kernel reads *and* writes, and nothing
may be recomputed on restore -- recomputing floating-point state is exactly how
a resume stops being bitwise identical.

What is saved:

* ``buf`` -- every sample in every ring buffer
* ``line_pos`` -- each line's absolute read/write position (the head)
* ``rest`` -- the rest counter, which in ``linear`` mode is the event-rest counter
* ``scale_rest`` -- the per-G event-rest counters of a §14 F1 scaled run (empty
  for an ordinary run)
* ``u_prev`` -- last step's activation per point, which the ``linear`` upward-
  crossing test reads
* ``poked`` -- the poke flags, zero at a step boundary but saved anyway so that a
  snapshot taken anywhere is complete
* ``rng_state`` -- the whole counter-based PRNG state, one uint64
* ``step`` -- the step counter
* ``point_type`` -- §13.1 hook, so a later stage's types survive a resume
* ``point_theta`` -- §15 D1, each point's own firing threshold. It is part of the
  layout and is rebuilt from the seed like the geometry, so on restore it is
  *compared* with the rebuilt thresholds, bit for bit, and a mismatch is refused
  rather than overwritten: a different threshold means a different substrate
* with A6 on (Stage 2a, STAGE2_SPEC.md §2) also ``theta_now`` (each point's
  current, self-steadied threshold), ``homeo_rate`` (each point's running firing
  rate) and ``homeo_hits`` (its floor / ceiling counts). These are state, not
  layout, so they are restored. The header records the A6 settings, and a
  snapshot is refused by a run whose A6 settings differ

What is **not** saved is everything that is a pure function of the config and the
seeds: the geometry, the chords, the contacts, the piece table, the delays. Those
are rebuilt identically from the run folder, and :func:`load_snapshot` checks the
shapes it is restoring into so a mismatched rebuild fails loudly rather than
producing a quietly different run.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

__all__ = ["SnapshotError", "save_snapshot", "load_snapshot", "read_meta", "transplant_state"]

_FORMAT_VERSION = 5  # 2: scale_rest (§14 F1); 3: point_theta (§15 D1); 4: A6; 5: B1/B2
_STAGE1_FORMAT_VERSION = 3  # still read, by a run with A6 off: it has no A6 state
_A6_FORMAT_VERSION = 4  # still read, by a run with B1 and B2 off
_READABLE_VERSIONS = (_STAGE1_FORMAT_VERSION, _A6_FORMAT_VERSION, _FORMAT_VERSION)
_A6_ARRAYS = ("theta_now", "homeo_rate", "homeo_hits")  # saved and restored only with A6 on
_CALMING_ARRAYS = ("calm_h", "calm_pend")  # B1 on only (dev, STAGE2_SPEC.md §7)
_TIRING_ARRAYS = ("tire_r",)  # B2 on only
_MECHANISMS_OFF = {"calming": {"enabled": False}, "tiring": {"enabled": False}}


def _mechanism_arrays(engine) -> tuple[str, ...]:
    return ((_CALMING_ARRAYS if engine.calm_on else ())
            + (_TIRING_ARRAYS if engine.tire_on else ()))
_ARRAYS = ("buf", "line_pos", "rest", "scale_rest", "u_prev", "poked", "rng_state",
           "point_type")
_LAYOUT_ARRAYS = ("point_theta",)  # saved, and checked on restore, never overwritten


class SnapshotError(Exception):
    """A snapshot could not be written, read, or restored."""


def save_snapshot(path: str | Path, engine, meta: dict[str, Any] | None = None) -> Path:
    """Write the full state of ``engine`` to ``path``.

    Written to a temporary file and then moved into place, so a snapshot
    interrupted half-way never replaces a good one (§13 D1: stopping at any time
    must lose no finished work).
    """
    path = Path(path)
    table = engine.lines
    payload = {
        "buf": table.buf,
        "line_pos": table.line_pos,
        "rest": engine.rest,
        "scale_rest": engine.scale_rest,
        "u_prev": engine.u_prev,
        "poked": engine.poked,
        "rng_state": engine.rng_state,
        "point_type": engine.geom.point_type,
        "point_theta": engine.point_theta,
    }
    if engine.homeo_on:
        payload.update({name: getattr(engine, name) for name in _A6_ARRAYS})
    payload.update({name: getattr(engine, name) for name in _mechanism_arrays(engine)})
    header = {
        "format_version": _FORMAT_VERSION,
        "step": int(engine.step),
        "n_points": int(engine.geom.n_points),
        "n_lines": int(table.n_lines),
        "buffer_samples": int(table.buf.shape[0]),
        "dt": float(table.dt),
        "bin_steps": int(table.bin_steps),
        "n_ref": int(engine.n_ref),
        "mode": int(engine.mode),
        "scaled_gains": list(engine.scaled_gains),
        "homeostasis": dict(engine.homeo_settings),
        "mechanisms": dict(engine.mech_settings),
        "meta": dict(meta or {}),
    }

    temporary = path.with_suffix(path.suffix + ".partial")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with temporary.open("wb") as handle:
            np.savez(handle, header=np.frombuffer(
                json.dumps(header).encode("utf-8"), dtype=np.uint8
            ), **payload)
        temporary.replace(path)
    except OSError as exc:
        raise SnapshotError(f"could not write snapshot {path}: {exc}") from exc
    return path


def read_meta(path: str | Path) -> dict[str, Any]:
    """Read a snapshot's header without restoring any state."""
    path = Path(path)
    if not path.is_file():
        raise SnapshotError(f"snapshot not found: {path}")
    with np.load(path) as archive:
        if "header" not in archive:
            raise SnapshotError(f"{path} has no header; it is not a Sage snapshot")
        return json.loads(bytes(archive["header"]).decode("utf-8"))


def load_snapshot(path: str | Path, engine) -> dict[str, Any]:
    """Restore ``engine`` in place from ``path``. Returns the snapshot header.

    Every array is checked for shape and dtype before anything is written, so a
    snapshot taken against a different substrate is refused rather than partially
    applied.
    """
    path = Path(path)
    if not path.is_file():
        raise SnapshotError(f"snapshot not found: {path}")

    table = engine.lines
    targets = {
        "buf": table.buf,
        "line_pos": table.line_pos,
        "rest": engine.rest,
        "scale_rest": engine.scale_rest,
        "u_prev": engine.u_prev,
        "poked": engine.poked,
        "rng_state": engine.rng_state,
        "point_type": engine.geom.point_type,
    }

    with np.load(path) as archive:
        header = json.loads(bytes(archive["header"]).decode("utf-8"))
        version = header.get("format_version")
        if version not in _READABLE_VERSIONS:
            raise SnapshotError(
                f"{path} is format version {version}, "
                f"this build reads versions {list(_READABLE_VERSIONS)}"
            )
        saved_mech = header.get("mechanisms", _MECHANISMS_OFF)
        if saved_mech != dict(engine.mech_settings):
            raise SnapshotError(
                f"{path} was taken with B1/B2 settings {saved_mech}; this run has "
                f"{engine.mech_settings} (STAGE2_SPEC.md §7)"
            )
        saved_a6 = header.get("homeostasis", {"enabled": False})
        if saved_a6 != dict(engine.homeo_settings):
            raise SnapshotError(
                f"{path} was taken with A6 settings {saved_a6}; this run has "
                f"{engine.homeo_settings} (STAGE2_SPEC.md §2)"
            )
        a6_targets = {name: getattr(engine, name) for name in _A6_ARRAYS} if engine.homeo_on else {}
        a6_targets.update({name: getattr(engine, name) for name in _mechanism_arrays(engine)})
        for name, target in a6_targets.items():
            if name not in archive:
                raise SnapshotError(f"{path} is missing '{name}' (A6 state)")
            saved = archive[name]
            if saved.shape != target.shape or saved.dtype != target.dtype:
                raise SnapshotError(
                    f"{path}: '{name}' has shape {saved.shape} and dtype {saved.dtype}; "
                    f"this substrate needs {target.shape}, {target.dtype}"
                )
        if list(header.get("scaled_gains", [])) != list(engine.scaled_gains):
            raise SnapshotError(
                f"{path} was taken for scaled G values {header.get('scaled_gains')}; this "
                f"run has {list(engine.scaled_gains)} (§14 F1)"
            )
        for name in _ARRAYS:
            if name not in archive:
                raise SnapshotError(f"{path} is missing '{name}'")
            saved = archive[name]
            target = targets[name]
            if saved.shape != target.shape:
                raise SnapshotError(
                    f"{path}: '{name}' has shape {saved.shape} but this substrate needs "
                    f"{target.shape}. The geometry was rebuilt differently -- check the "
                    f"seeds and the config in the run folder."
                )
            if saved.dtype != target.dtype:
                raise SnapshotError(
                    f"{path}: '{name}' has dtype {saved.dtype}, expected {target.dtype}"
                )
        if header["bin_steps"] != table.bin_steps or header["n_ref"] != engine.n_ref:
            raise SnapshotError(
                f"{path} was taken with bin_steps={header['bin_steps']}, n_ref="
                f"{header['n_ref']}; this substrate has {table.bin_steps}, {engine.n_ref}. "
                f"The frozen clock (§4.10) does not match."
            )

        for name in _LAYOUT_ARRAYS:
            if name not in archive:
                raise SnapshotError(f"{path} is missing '{name}'")
            saved = archive[name]
            rebuilt = getattr(engine, name)
            if saved.shape != rebuilt.shape or saved.dtype != rebuilt.dtype or not np.array_equal(
                saved.view(np.uint8), np.ascontiguousarray(rebuilt).view(np.uint8)
            ):
                raise SnapshotError(
                    f"{path}: '{name}' differs from the rebuilt substrate's. The per-point "
                    f"thresholds (§15 D1) are part of the layout; check the seeds and config."
                )

        for name in _ARRAYS:
            targets[name][...] = archive[name]
        for name, target in a6_targets.items():
            target[...] = archive[name]

    engine.step = int(header["step"])
    return header


# Parts of a snapshot that transplant_state may copy ("step" is the step counter).
_TRANSPLANTABLE = ("buf", "line_pos", "rest", "u_prev", "poked", "rng_state") + _A6_ARRAYS + ("step",)


def transplant_state(path: str | Path, engine, names) -> dict[str, Any]:
    """DEV ONLY (Stage 2a frozen-threshold tests, STAGE2_SPEC.md §9): copy the named
    parts of a snapshot's state into ``engine``, which may have other A6 / B1 / B2
    settings than the run that took the snapshot.

    Unlike :func:`load_snapshot`, the settings in the header are not compared, so a
    wave state or a threshold set taken with B1 / B2 off can be put into a run with
    them on. Everything not named is left exactly as it is; B1 / B2 state is never
    copied (a frozen test starts it at rest, §7.4). The substrate must still be the
    same: the layout thresholds are compared bit for bit, the clock is compared,
    and every named array is checked for shape and dtype before anything is
    written. Returns the snapshot header.
    """
    path = Path(path)
    names = tuple(names)
    unknown = [n for n in names if n not in _TRANSPLANTABLE]
    if unknown:
        raise SnapshotError(f"transplant_state cannot copy {unknown}; it copies {list(_TRANSPLANTABLE)}")
    if not path.is_file():
        raise SnapshotError(f"snapshot not found: {path}")
    table = engine.lines
    targets = {"buf": table.buf, "line_pos": table.line_pos, "rest": engine.rest,
               "u_prev": engine.u_prev, "poked": engine.poked, "rng_state": engine.rng_state}
    for name in _A6_ARRAYS:
        if name in names:
            if not engine.homeo_on:
                raise SnapshotError(f"'{name}' is A6 state; this run has A6 off")
            targets[name] = getattr(engine, name)
    with np.load(path) as archive:
        header = json.loads(bytes(archive["header"]).decode("utf-8"))
        if header.get("format_version") not in _READABLE_VERSIONS:
            raise SnapshotError(f"{path} is format version {header.get('format_version')}")
        if header["bin_steps"] != table.bin_steps or header["n_ref"] != engine.n_ref:
            raise SnapshotError(f"{path}: the frozen clock (§4.10) does not match this substrate")
        saved_theta = archive["point_theta"]
        if saved_theta.shape != engine.point_theta.shape or not np.array_equal(
            saved_theta.view(np.uint8), np.ascontiguousarray(engine.point_theta).view(np.uint8)
        ):
            raise SnapshotError(f"{path}: the layout thresholds differ; another substrate")
        copies = {}
        for name in names:
            if name == "step":
                continue
            if name not in archive:
                raise SnapshotError(f"{path} has no '{name}'")
            saved, target = archive[name], targets[name]
            if saved.shape != target.shape or saved.dtype != target.dtype:
                raise SnapshotError(
                    f"{path}: '{name}' has shape {saved.shape}, dtype {saved.dtype}; "
                    f"this substrate needs {target.shape}, {target.dtype}"
                )
            copies[name] = saved.copy()
    for name, value in copies.items():
        targets[name][...] = value
    if "step" in names:
        engine.step = int(header["step"])
    return header
