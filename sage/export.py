"""Viewer export (CLAUDE.md v2 §8).

``export.py`` runs **after** measurement and writes ``viz_data.json``: point
positions and region ids, thread paths, activity frames (per bin, which points
fired) for a chosen window, and the run's m̂.

Caps (§8): at most 20,000 points, 30,000 threads — always including every
provenance-long thread — and 1,000 frames. Whatever is subsampled is recorded in
the file so the viewer can say so.

**The viewer reads output only and never influences the simulation.** Nothing in
this module is imported by anything that steps the substrate.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np

__all__ = ["VIZ_NAME", "build_viz_data", "write_viz_data"]

VIZ_NAME = "viz_data.json"
_THETA_DECIMALS = 6
_POSITION_DECIMALS = 4


def _subsample_points(geom, max_points: int, rng: np.random.Generator):
    n = geom.n_points
    if n <= max_points:
        return np.arange(n), False
    chosen = np.sort(rng.choice(n, size=max_points, replace=False))
    return chosen, True


def _subsample_threads(geom, keep_mask: np.ndarray, max_threads: int,
                       rng: np.random.Generator):
    """Keep every long thread, then fill up to the cap with local ones (§8)."""
    both_ends = keep_mask[geom.threads[:, 0]] & keep_mask[geom.threads[:, 1]]
    eligible = np.flatnonzero(both_ends)
    long_first = eligible[geom.thread_long[eligible]]
    local = eligible[~geom.thread_long[eligible]]

    room = max_threads - long_first.size
    if room <= 0:
        return long_first, True
    if local.size <= room:
        return np.concatenate([long_first, local]), eligible.size > max_threads
    picked = rng.choice(local, size=room, replace=False)
    return np.concatenate([long_first, np.sort(picked)]), True


def build_viz_data(
    geom,
    lines_table,
    *,
    events: np.ndarray,
    bin_steps: int,
    max_points: int,
    max_threads: int,
    max_frames: int,
    m_hat: dict[str, Any] | None,
    run_label: str,
    m_direct: dict[str, Any] | None = None,
    frame_start_bin: int = 0,
    seed: int = 0,
) -> dict[str, Any]:
    """Assemble the viewer payload. ``events`` is the (n, 3) point/step/poked log."""
    rng = np.random.default_rng(seed)

    point_index, points_subsampled = _subsample_points(geom, max_points, rng)
    keep_mask = np.zeros(geom.n_points, dtype=bool)
    keep_mask[point_index] = True
    remap = -np.ones(geom.n_points, dtype=np.int64)
    remap[point_index] = np.arange(point_index.size)

    thread_index, threads_subsampled = _subsample_threads(geom, keep_mask, max_threads, rng)
    thread_pairs = remap[geom.threads[thread_index]]

    frames: list[list[int]] = []
    frames_subsampled = False
    if events.size:
        event_bins = events[:, 1] // bin_steps
        first = max(frame_start_bin, int(event_bins.min()))
        last_available = int(event_bins.max())
        last = min(last_available, first + max_frames - 1)
        frames_subsampled = last < last_available
        window = (event_bins >= first) & (event_bins <= last)
        in_window = events[window]
        bins_in_window = event_bins[window] - first
        frames = [[] for _ in range(last - first + 1)]
        for point, bin_index in zip(in_window[:, 0], bins_in_window):
            local = remap[point]
            if local >= 0:
                frames[int(bin_index)].append(int(local))
    else:
        first = frame_start_bin

    return {
        "format": "sage-viz-1",
        "run": run_label,
        "m_hat": m_hat,
        "m_direct": m_direct,  # §15 D2: the primary branching ratio
        "bin_steps": int(bin_steps),
        "dt": float(lines_table.dt),
        "region_names": list(geom.region_names),
        "points": np.round(geom.points[point_index], _POSITION_DECIMALS).tolist(),
        "point_region": geom.region_id[point_index].astype(int).tolist(),
        "point_type": geom.point_type[point_index].astype(int).tolist(),
        # §15 D1: each point's own firing threshold (layout; None if never drawn)
        "point_theta": (None if geom.point_theta is None else
                        np.round(geom.point_theta[point_index], _THETA_DECIMALS).tolist()),
        "threads": thread_pairs.astype(int).tolist(),
        "thread_long": geom.thread_long[thread_index].astype(bool).tolist(),
        "frames": frames,
        "frame_start_bin": int(first),
        "caps": {
            "max_points": int(max_points),
            "max_threads": int(max_threads),
            "max_frames": int(max_frames),
        },
        "subsampled": {
            "points": bool(points_subsampled),
            "threads": bool(threads_subsampled),
            "frames": bool(frames_subsampled),
            "points_shown": int(point_index.size),
            "points_total": int(geom.n_points),
            "threads_shown": int(thread_index.size),
            "threads_total": int(geom.n_threads),
            "frames_shown": len(frames),
        },
        "note": (
            "Exported after measurement. The viewer reads this file only and cannot "
            "influence a run."
        ),
    }


def write_viz_data(folder: str | Path, payload: dict[str, Any]) -> Path:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / VIZ_NAME
    temporary = path.with_suffix(path.suffix + ".partial")
    temporary.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    temporary.replace(path)
    return path
