"""Stage 2a, 30 Oct night (STAGE2_SPEC.md §10; OQ-88, OQ-89): the new dev-only pieces.

* ``stage2a_frozen.drive_resumable(pre_window=W)``: per-point firing counts in the
  two W-bin windows before every stop are exactly the counts of an independent
  bin-by-bin run; asking for them changes nothing else (bitwise); they survive a
  stop and resume inside a window, and overlapping windows of two stops.
* ``stage2a_frozen.composition`` / ``share_from``: the arithmetic of "is the tail
  the same group as just before the pokes stopped?".
* ``stage2a_frozen.pick`` / ``schedule``: lower tier first; a long job of a later
  tier waits until no earlier-tier job is left; dependencies; a stopped night
  resumes (finished jobs skipped); jobs appearing as results arrive; errors.

The whole night script is also smoke-run at tiny lengths (SAGE_B2_SMOKE=1).
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parent / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage_testkit import assert_raises  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import test_stage2a_frozen as tf  # noqa: E402

STOPS, TOTAL, W = [70, 90, 120], 120, 15  # stop 70's and stop 90's windows overlap


def _drive(folder, pre_window, interrupt_at=None):
    engine = tf._both()
    out = fz.drive_resumable(engine, TOTAL, stops=STOPS, state_marks=[65, 85, 105],
                             folder=folder, chunk=tf.CHUNK, smooth=12, fraction=0.0,
                             record_every=20, check_every=30, interrupt_at=interrupt_at,
                             pre_window=pre_window)
    return engine, out


def _per_bin_counts():
    """Independent: every bin advanced alone, each point's firings counted per bin."""
    engine = tf._both()
    n = engine.geom.n_points
    ev = fz.events(n, tf.CHUNK)
    act, pk = np.zeros(TOTAL, np.int64), np.zeros(TOTAL, np.int64)
    per = np.zeros((TOTAL, n), np.int64)
    for b in range(TOTAL):
        fz.advance_bins(engine, 1, ev, act, pk, b, tf.CHUNK, counts=per[b])
    return act, per


def test_pre_stop_counts_are_exact_and_change_nothing_else():
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        plain, (act0, pk0, rec0) = _drive(Path(a), 0)
        withw, (act1, pk1, rec1) = _drive(Path(b), W)
        assert not (Path(a) / "pre_stop_counts.npz").is_file()
        with np.load(Path(b) / "pre_stop_counts.npz") as z:
            pre, stops, window = z["counts"], list(z["stops"]), int(z["window"])
    assert np.array_equal(act0, act1) and np.array_equal(pk0, pk1) and np.array_equal(rec0, rec1)
    assert np.array_equal(plain.lines.buf.view(np.uint64), withw.lines.buf.view(np.uint64))
    for name in ("theta_now", "tire_r", "calm_h", "rng_state", "rest"):
        assert np.array_equal(getattr(plain, name), getattr(withw, name)), name
    assert stops == STOPS and window == W
    act, per = _per_bin_counts()
    assert np.array_equal(act, act1)
    for i, s in enumerate(STOPS):
        assert np.array_equal(pre[i, 0], per[s - 2 * W:s - W].sum(axis=0)), (s, 0)
        assert np.array_equal(pre[i, 1], per[s - W:s].sum(axis=0)), (s, 1)
    assert pre.sum() > 0


def test_pre_stop_counts_survive_a_stop_and_resume_inside_a_window():
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        _drive(Path(a), W)
        # the checkpoint at bin 60 lies inside stop 70's window (55, 70] and stop 90's (60, 75]
        assert_raises(KeyboardInterrupt, _drive, Path(b), W, 60)
        _, (act2, _, _) = _drive(Path(b), W)
        with np.load(Path(a) / "pre_stop_counts.npz") as x, np.load(Path(b) / "pre_stop_counts.npz") as y:
            assert np.array_equal(x["counts"], y["counts"])


def test_a_stop_too_close_to_the_start_for_its_windows_is_refused():
    with tempfile.TemporaryDirectory() as a:
        engine = tf._both()
        assert_raises(ValueError, fz.drive_resumable, engine, 40, stops=[20], state_marks=[],
                      folder=Path(a), chunk=tf.CHUNK, smooth=12, fraction=0.0,
                      record_every=20, check_every=30, pre_window=15)


def test_composition_arithmetic():
    # 6 points; points 0, 1, 2 fired in the last driven window, 0 and 3 in the one before
    pre = np.array([[2, 0, 0, 1, 0, 0],
                    [1, 3, 1, 0, 0, 0]])
    tail = np.array([[4, 0, 0, 0, 0, 0],    # quarter 1: all from point 0 (recent)
                     [1, 1, 0, 2, 0, 0],    # quarter 2: 2 recent, 2 new
                     [0, 0, 0, 0, 0, 0],    # quarter 3: silent
                     [0, 0, 1, 0, 0, 3]])   # quarter 4: 1 recent, 3 new
    c = fz.composition(pre, tail)
    assert c["recent_points"] == 3 and c["recent_share_of_all_points"] == 0.5
    assert c["tail_share_from_recent"] == 7 / 12
    assert abs(c["tail_share_from_new"] - 5 / 12) < 1e-15
    assert c["tail_share_from_recent_by_quarter"] == [1.0, 0.5, None, 0.25]
    assert c["distinct_points_firing_in_tail"] == 5
    assert c["distinct_points_firing_in_last_quarter"] == 2
    assert c["recent_points_still_firing_in_last_quarter"] == 1 / 3
    # driven reference: of the 5 firings in the last window, point 0's 1 came from a
    # point that fired in the window before
    assert c["driven_reference"] == 1 / 5
    # busiest 10% of 6 points = 1 point: point 0 with 5 of 12
    assert c["tail_share_from_busiest_10pct"] == 5 / 12
    assert fz.composition(pre, np.zeros_like(tail))["tail_share_from_recent"] is None


# --------------------------------------------------------------------------
# the scheduler
# --------------------------------------------------------------------------


class _Now:
    """A pool stand-in that runs each job at once (results are ready immediately)."""

    def __init__(self):
        self.log = []

    def apply_async(self, fn, args):
        self.log.append(args[1][0])
        value = fn(*args)

        class R:
            def ready(self):
                return True

            def get(self):
                return value
        return R()


def _touch(key, out):
    Path(out).write_text(key)


def _boom(key, out):
    raise RuntimeError("worker failed: " + key)


def _nothing(key, out):
    return None


def _job(folder, key, tier, order=0, deps=(), long=False, fn="touch"):
    out = Path(folder) / f"{key}.txt"
    return fz.Job(key, tier, order, fn, (key, out), out, tuple(Path(folder) / f"{d}.txt" for d in deps), long)


def _runner(fn, args):
    return {"touch": _touch, "boom": _boom, "nothing": _nothing}[fn](*args)


def test_pick_runs_lower_tiers_first_and_holds_back_later_long_jobs():
    with tempfile.TemporaryDirectory() as d:
        jobs = [_job(d, "t1_short", 1, 1), _job(d, "t1_long", 1, 0, long=True),
                _job(d, "t2_long", 2, 0, long=True), _job(d, "t2_short", 2, 1),
                _job(d, "t1_waits", 1, 0, deps=("t1_long",))]
        got = [j.key for j in fz.pick(jobs, set(), 3)]
        # tier 1 first (order 0 before 1); t1_waits is not ready; the tier-2 long job
        # is held back while tier-1 jobs are left; a tier-2 short job may fill the gap
        assert got == ["t1_long", "t1_short", "t2_short"]
        assert [j.key for j in fz.pick(jobs, {"t1_long", "t1_short"}, 1)] == ["t2_short"]
        # once only tier-2 jobs are left, the long one may start
        left = [j for j in jobs if j.tier == 2]
        assert [j.key for j in fz.pick(left, set(), 3)] == ["t2_long", "t2_short"]
        assert fz.pick(jobs, set(), 0) == []


def test_schedule_runs_everything_in_order_and_a_second_run_does_nothing():
    with tempfile.TemporaryDirectory() as d:
        def plan():
            jobs = [_job(d, "a_long", 1, 0, long=True), _job(d, "b", 1, 1, deps=("a_long",)),
                    _job(d, "late_long", 2, 0, long=True), _job(d, "late_short", 2, 1)]
            if (Path(d) / "b.txt").is_file():  # a job that appears once b is done
                jobs.append(_job(d, "c", 1, 2))
            return [j for j in jobs if not j.out.is_file()]
        pool = _Now()
        assert fz.schedule(pool, plan, _runner, 3, log=lambda *_: None, poll=0) == 5
        assert pool.log == ["a_long", "late_short", "b", "c", "late_long"]
        again = _Now()
        assert fz.schedule(again, plan, _runner, 3, log=lambda *_: None, poll=0) == 0
        assert again.log == []


def test_schedule_resumes_after_a_partial_night():
    with tempfile.TemporaryDirectory() as d:
        def plan():
            jobs = [_job(d, "x", 1), _job(d, "y", 1, 1, deps=("x",)), _job(d, "z", 2)]
            return [j for j in jobs if not j.out.is_file()]
        (Path(d) / "x.txt").write_text("done in an earlier session")
        pool = _Now()
        assert fz.schedule(pool, plan, _runner, 2, log=lambda *_: None, poll=0) == 2
        assert pool.log == ["y", "z"]


def test_schedule_errors():
    with tempfile.TemporaryDirectory() as d:
        def failing():
            return [j for j in [_job(d, "bad", 1, fn="boom")] if not j.out.is_file()]
        assert_raises(RuntimeError, fz.schedule, _Now(), failing, _runner, 1, log=lambda *_: None, poll=0)

        def silent():
            return [j for j in [_job(d, "writes_nothing", 1, fn="nothing")] if not j.out.is_file()]
        assert_raises(RuntimeError, fz.schedule, _Now(), silent, _runner, 1, log=lambda *_: None, poll=0)

        def stuck():
            return [_job(d, "needs_missing", 1, deps=("never",))]
        assert_raises(RuntimeError, fz.schedule, _Now(), stuck, _runner, 1, log=lambda *_: None, poll=0)
