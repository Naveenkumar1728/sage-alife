"""Shared pieces of the Stage 2a frozen-threshold tests and resumable A6 runs. DEV ONLY.

STAGE2_SPEC.md §9 (decisions of 29 Oct 2026, OQ-85 / OQ-86). Nothing here counts.

* :func:`frozen_setup` puts a network into the starting state of the 28 Oct frozen
  test (reports/STAGE2A_REALSPEED_2026-10-28.md §4): the thresholds of a stop
  snapshot, frozen (A6 gain 0), with the pokes on, and either

  - "silent": the stop snapshot's state with no waves, no rest counters; or
  - "rhythm": the waves, rest counters and A6 state of a rhythm snapshot, with the
    stop's thresholds and the stop's poke sequence (random-number state).

  B1 / B2 state starts at rest in both (STAGE2_SPEC.md §7.4). The snapshots may
  have been taken with other B1 / B2 settings (``snapshot.transplant_state``).
* :func:`drive_resumable` drives an A6-on run with a checkpoint every
  ``check_every`` bins, so a run stopped at any time (Ctrl+C) resumes from its last
  checkpoint and ends bitwise as if never stopped. With ``pre_window`` W > 0 it
  also keeps, for every stop s, each point's firing count in bins [s - 2W, s - W)
  and [s - W, s) (STAGE2_SPEC.md §10, OQ-89: is the hum the same group repeating?).
* :func:`composition`: the share of a tail's firings that come from points which
  also fired in the last W driven bins.
* :func:`schedule`: runs a night's jobs on a pool, highest priority first, each job
  skipped once its output file exists (so a stopped night resumes).
"""

from __future__ import annotations

import io
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from sage import snapshot

ALL_STATE = ("buf", "line_pos", "rest", "u_prev", "poked", "rng_state",
             "theta_now", "homeo_rate", "homeo_hits", "step")


def _mechanisms_at_rest(engine) -> None:
    if engine.calm_on:
        engine.calm_h[:] = 0.0
        engine.calm_pend[:] = 0.0
    if engine.tire_on:
        engine.tire_r[:] = 1.0


def frozen_setup(engine, stop_path, rhythm_path=None) -> np.ndarray:
    """Set ``engine`` (A6 on, any B1 / B2 settings) to a frozen-test start; return the
    frozen thresholds. ``rhythm_path`` None means the silent start."""
    snapshot.transplant_state(stop_path, engine, ALL_STATE)
    theta = engine.theta_now.copy()
    if rhythm_path is None:
        engine.lines.buf[:] = 0.0
        engine.rest[:] = 0
        engine.u_prev[:] = 0.0
        engine.poked[:] = 0
    else:
        rng = engine.rng_state.copy()
        snapshot.transplant_state(rhythm_path, engine, ALL_STATE)
        engine.theta_now[:] = theta
        engine.rng_state[:] = rng  # the same poke sequence for both starts
    _mechanisms_at_rest(engine)
    engine.homeo_gain = 0.0  # frozen thresholds: diagnostic only
    return theta


def events(n: int, chunk: int):
    cap = chunk * n
    return (np.zeros(cap, np.int64), np.zeros(cap, np.int64), np.zeros(cap, np.int8))


def advance_bins(engine, n_bins, ev, act, pk, b0, chunk, counts=None) -> None:
    """Advance ``n_bins`` bins; fill per-bin firings (and poked firings) from bin b0.
    ``counts`` (one int per point), if given, gets each point's firings added."""
    bs = engine.lines.bin_steps
    done = 0
    while done < n_bins:
        c = min(chunk, n_bins - done)
        step0 = engine.step
        k, _ = engine.advance(c * bs, ev)
        bb = (ev[1][:k] - step0) // bs
        act[b0 + done:b0 + done + c] = np.bincount(bb, minlength=c)
        if pk is not None:
            pk[b0 + done:b0 + done + c] = np.bincount(bb[ev[2][:k] == 1], minlength=c)
        if counts is not None:
            counts += np.bincount(ev[0][:k], minlength=counts.size)
        done += c


def in_rhythm(act, at_bin: int, n: int, smooth: int, fraction: float) -> bool:
    """Rhythm at a moment: the mean of the last ``smooth`` bins is at least fraction x N0."""
    return bool(act[max(0, at_bin - smooth):at_bin].mean() >= fraction * n)


def frozen_summary(act, n: int, smooth: int, fraction: float, block: int = 1000) -> dict:
    """The 28 Oct frozen-test outcome fields, computed exactly as on 28 Oct."""
    size = act.size
    rh = np.convolve(act, np.ones(smooth) / smooth, mode="full")[:size] >= fraction * n
    return {"share_of_bins_in_rhythm": float(rh[smooth:].mean()),
            "in_rhythm_last_500_bins": float(rh[-500:].mean()),
            "first_bin_in_rhythm": int(np.argmax(rh)) if rh.any() else None,
            "last_bin_in_rhythm": int(size - 1 - np.argmax(rh[::-1])) if rh.any() else None,
            "mean_activity_by_record_block": [float(act[i:i + block].mean())
                                              for i in range(0, size, block)]}


def _write_atomic(path: Path, **arrays) -> None:
    buf = io.BytesIO()
    np.savez(buf, **arrays)
    tmp = path.with_suffix(path.suffix + ".partial")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_bytes(buf.getvalue())
    tmp.replace(path)


def drive_resumable(engine, total: int, *, stops, state_marks, folder: Path, chunk: int,
                    smooth: int, fraction: float, record_every: int, check_every: int,
                    interrupt_at: int | None = None, pre_window: int = 0):
    """Drive ``engine`` to bin ``total``, resuming from ``folder``'s checkpoint if any.

    Saves ``stop{i}.npz`` at each of ``stops`` (1-based), and ``rhythm_state.npz`` at
    each of ``state_marks`` where the network is in rhythm (so it ends as the last
    such moment). Records (bin, mean threshold) at every stop and every
    ``record_every`` bins. Checkpoints (``progress.npz`` + ``progress_series.npz``)
    every ``check_every`` bins. ``interrupt_at`` is for tests: stop (as Ctrl+C
    would) after the first checkpoint at or past that bin.

    ``pre_window`` W > 0: per-point firing counts in [s - 2W, s - W) and [s - W, s) for
    every stop s, written to ``pre_stop_counts.npz`` (counts: stops x 2 x points)
    before returning, and carried in the checkpoints.

    Returns (firings per bin, poked firings per bin, records).
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    prog, series = folder / "progress.npz", folder / "progress_series.npz"
    n = engine.geom.n_points
    act, pk = np.zeros(total, np.int64), np.zeros(total, np.int64)
    rec: list[tuple[float, float]] = []
    b = 0
    stop_list = list(stops)
    w = int(pre_window)
    pre = np.zeros((len(stop_list), 2, n), np.int64)
    windows = []  # (stop index, 0 or 1, first bin, end bin)
    if w > 0:
        for i, s in enumerate(stop_list):
            if s - 2 * w < 0:
                raise ValueError(f"stop {s} is closer than 2 x pre_window to the start")
            windows += [(i, 0, s - 2 * w, s - w), (i, 1, s - w, s)]
    if prog.is_file() and series.is_file():
        meta = snapshot.load_snapshot(prog, engine)
        b = int(meta["meta"]["bin"])
        with np.load(series) as s:
            if int(s["b"]) < b:
                raise RuntimeError(f"{series} is older than {prog}")
            act[:b], pk[:b] = s["activity"][:b], s["poked"][:b]
            rec = [tuple(r) for r in s["record"] if r[0] <= b]
            if w > 0:
                pre[:] = s["pre"]
    stop_set, state_set = set(stop_list), set(state_marks)
    win_marks = {x for _, _, lo, hi in windows for x in (lo, hi)}
    marks = sorted(stop_set | state_set | set(range(record_every, total, record_every))
                   | set(range(check_every, total, check_every)) | win_marks | {total})
    ev = events(n, chunk)
    for m in marks:
        if m <= b:
            continue
        inside = [(i, j) for i, j, lo, hi in windows if lo <= b and m <= hi]
        seg = np.zeros(n, np.int64) if inside else None
        advance_bins(engine, m - b, ev, act, pk, b, chunk, counts=seg)
        for i, j in inside:
            pre[i, j] += seg
        b = m
        if m in stop_set or m % record_every == 0:
            rec.append((float(m), float(engine.theta_now.mean())))
        if m in stop_set:
            snapshot.save_snapshot(folder / f"stop{stop_list.index(m) + 1}.npz", engine, {"bin": m})
        if m in state_set and in_rhythm(act, m, n, smooth, fraction):
            snapshot.save_snapshot(folder / "rhythm_state.npz", engine, {"bin": m})
        if m % check_every == 0 and m < total:
            # series first, then the snapshot: the series is never older than the snapshot
            _write_atomic(series, activity=act, poked=pk, record=np.array(rec), b=np.int64(m),
                          pre=pre)
            snapshot.save_snapshot(prog, engine, {"bin": m})
            if interrupt_at is not None and m >= interrupt_at:
                raise KeyboardInterrupt(f"test interrupt at bin {m}")
    if w > 0:
        _write_atomic(folder / "pre_stop_counts.npz", counts=pre, stops=np.array(stop_list),
                      window=np.int64(w))
    return act, pk, np.array(rec)


def clear_progress(folder: Path) -> None:
    for name in ("progress.npz", "progress_series.npz"):
        p = Path(folder) / name
        if p.is_file():
            p.unlink()


def composition(pre: np.ndarray, tail: np.ndarray) -> dict:
    """Is the tail's activity the same group of points as just before the pokes stopped?

    ``pre``: per-point firing counts in the two driven windows before the stop
    ([s - 2W, s - W) and [s - W, s)), shape (2, points). ``tail``: per-point firing
    counts in each quarter of the tail, shape (quarters, points). "Recent" points are
    those that fired at least once in the last W driven bins.
    """
    a, b = pre
    recent = b > 0
    whole = tail.sum(axis=0)

    def share(c):
        return float(c[recent].sum() / c.sum()) if c.sum() else None

    top = np.sort(whole)[::-1][:max(1, whole.size // 10)]
    return {
        "recent_points": int(recent.sum()),
        "recent_share_of_all_points": float(recent.mean()),
        "tail_share_from_recent": share(whole),
        "tail_share_from_new": None if share(whole) is None else 1.0 - share(whole),
        "tail_share_from_recent_by_quarter": [share(q) for q in tail],
        "distinct_points_firing_in_tail": int((whole > 0).sum()),
        "distinct_points_firing_in_last_quarter": int((tail[-1] > 0).sum()),
        "recent_points_still_firing_in_last_quarter":
            float((tail[-1][recent] > 0).mean()) if recent.any() else None,
        "driven_reference": share_from(a, b),
        "tail_share_from_busiest_10pct": float(top.sum() / whole.sum()) if whole.sum() else None,
    }


def share_from(a: np.ndarray, b: np.ndarray) -> float | None:
    """Share of the firings counted in ``b`` that come from points with a > 0: for the
    two driven windows, how much a steady driven network repeats its own group."""
    return float(b[a > 0].sum() / b.sum()) if b.sum() else None


@dataclass
class Job:
    """One unit of a night's work. Done once ``out`` exists; it may start once every
    file in ``deps`` exists. Lower ``tier`` first, then lower ``order``. A ``long`` job
    starts only when no job of a lower tier is left (pending or running), so the
    long runs of a later tier never hold up an earlier tier."""
    key: str
    tier: int
    order: int
    fn: str
    args: tuple
    out: Path
    deps: tuple = field(default_factory=tuple)
    long: bool = False


def pick(jobs: list[Job], running: set[str], free: int) -> list[Job]:
    """The jobs to start now, at most ``free`` (``jobs`` = every unfinished job)."""
    if free <= 0 or not jobs:
        return []
    lowest = min(j.tier for j in jobs)
    ready = [j for j in jobs if j.key not in running
             and all(Path(d).is_file() for d in j.deps)
             and (not j.long or j.tier <= lowest)]
    return sorted(ready, key=lambda j: (j.tier, j.order, j.key))[:free]


def schedule(pool, plan, run, workers: int, log=print, poll: float = 1.0) -> int:
    """Run every job ``plan()`` lists, at most ``workers`` at once, on ``pool``
    (``apply_async(run, (fn, args))``). ``plan`` is called again after every finished
    job, so jobs may appear as earlier results arrive. A job whose output does not
    exist after it finished is an error, as is a job that can never start. Returns
    the number of jobs run."""
    running: dict[str, tuple] = {}
    n_done = 0
    t0 = time.perf_counter()
    while True:
        finished = [k for k, (r, _) in running.items() if r.ready()]
        for k in finished:
            r, job = running.pop(k)
            r.get()  # re-raises a worker's error here
            if not Path(job.out).is_file():
                raise RuntimeError(f"job {k} finished without writing {job.out}")
            n_done += 1
            log(f"  done {k} ({(time.perf_counter() - t0) / 60:.1f} min)")
        jobs = plan()
        for job in pick(jobs, set(running), workers - len(running)):
            running[job.key] = (pool.apply_async(run, (job.fn, job.args)), job)
        if not running:
            if jobs:
                raise RuntimeError("jobs that can never start: " + ", ".join(j.key for j in jobs))
            return n_done
        if not finished:
            time.sleep(poll)
