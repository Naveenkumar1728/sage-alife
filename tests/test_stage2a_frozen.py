"""Stage 2a, 29 Oct night (STAGE2_SPEC.md §9; OQ-85, OQ-86): the dev-only pieces.

* ``snapshot.transplant_state``: copies named parts of a snapshot into a run with
  other A6 / B1 / B2 settings; copying everything into a run with the same
  settings replays exactly like ``load_snapshot``; B1 / B2 state is never copied;
  another substrate, an unknown part, or A6 state into an A6-off run is refused.
* ``stage2a_frozen.frozen_setup``: the 28 Oct frozen-test start. With B1 / B2 off it
  replays bitwise like the 28 Oct procedure (``load_snapshot``, then zero the waves,
  or load the rhythm snapshot and put back the stop's thresholds and poke
  sequence). With B1 / B2 on, their state starts at rest and the thresholds stay
  frozen.
* ``stage2a_frozen.drive_resumable``: a run interrupted after a checkpoint and
  started again ends bitwise as the run never stopped (series, records, stop and
  rhythm snapshots, final state).

The control step of ``tonight`` also re-runs two 28 Oct frozen starts at full
length through this code and requires an exact match before anything else runs.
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

from sage import geometry, interior, lines, sim, snapshot  # noqa: E402
from sage_testkit import assert_raises  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import test_homeostasis as a6  # noqa: E402
import test_mechanisms as mech  # noqa: E402

A6_ON = dict(a6.A6_TEST, **{"firing.G": 2.5})
BOTH_A6 = dict(mech.BOTH, **a6.A6_TEST)
CHUNK = 10


def _plain():
    return a6._engine(a6._cfg(**A6_ON))


def _both():
    return mech._engine(mech._cfg(**BOTH_A6))


def _run(engine, bins):
    ev = fz.events(engine.geom.n_points, CHUNK)
    act, pk = np.zeros(bins, np.int64), np.zeros(bins, np.int64)
    fz.advance_bins(engine, bins, ev, act, pk, 0, CHUNK)
    return act, pk


def _snap(engine, folder, name, bins):
    _run(engine, bins)
    path = Path(folder) / name
    snapshot.save_snapshot(path, engine)
    return path


# --------------------------------------------------------------------------
# transplant_state
# --------------------------------------------------------------------------


def test_transplanting_everything_replays_like_load_snapshot():
    with tempfile.TemporaryDirectory() as tmp:
        path = _snap(_plain(), tmp, "s.npz", 60)
        loaded, moved = _plain(), _plain()
        snapshot.load_snapshot(path, loaded)
        snapshot.transplant_state(path, moved, fz.ALL_STATE)
    assert loaded.step == moved.step
    a, b = _run(loaded, 60), _run(moved, 60)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])
    assert np.array_equal(loaded.lines.buf.view(np.uint64), moved.lines.buf.view(np.uint64))
    assert np.array_equal(loaded.theta_now, moved.theta_now)


def test_a_b1_b2_off_state_goes_into_a_b1_b2_on_run_and_their_state_stays_at_rest():
    with tempfile.TemporaryDirectory() as tmp:
        src = _plain()
        path = _snap(src, tmp, "s.npz", 60)
        both = _both()
        assert_raises(snapshot.SnapshotError, snapshot.load_snapshot, path, both)
        snapshot.transplant_state(path, both, fz.ALL_STATE)
    assert np.array_equal(both.lines.buf, src.lines.buf)
    assert np.array_equal(both.theta_now, src.theta_now)
    assert np.array_equal(both.rng_state, src.rng_state)
    assert both.step == src.step
    assert np.all(both.calm_h == 0.0) and np.all(both.calm_pend == 0.0)
    assert np.all(both.tire_r == 1.0)


def test_only_the_named_parts_are_copied():
    with tempfile.TemporaryDirectory() as tmp:
        src = _plain()
        path = _snap(src, tmp, "s.npz", 60)
        dst = _plain()
        before = dst.lines.buf.copy()
        snapshot.transplant_state(path, dst, ("theta_now",))
    assert np.array_equal(dst.theta_now, src.theta_now)
    assert np.array_equal(dst.lines.buf, before)
    assert dst.step == 0


def test_transplant_refuses_another_substrate_an_unknown_part_and_a6_state_without_a6():
    with tempfile.TemporaryDirectory() as tmp:
        path = _snap(_plain(), tmp, "s.npz", 20)
        assert_raises(snapshot.SnapshotError, snapshot.transplant_state, path, _plain(), ("calm_h",))
        no_a6 = a6._engine(a6._cfg(**{"firing.G": 2.5}))
        assert_raises(snapshot.SnapshotError, snapshot.transplant_state, path, no_a6, ("theta_now",))
        cfg = a6._cfg(**A6_ON)
        rng = np.random.default_rng(a6.SEED + 1)
        geom = geometry.build_geometry(cfg, rng)
        table = lines.build_lines(geom, interior.build_interior(geom, cfg, rng), cfg)
        other = sim.build_sim(geom, table, cfg, poke_seed=a6.POKE_SEED)
        assert_raises(snapshot.SnapshotError, snapshot.transplant_state, path, other, ("buf",))


# --------------------------------------------------------------------------
# frozen_setup
# --------------------------------------------------------------------------


def _28oct_way(stop, rhythm):
    """The 28 Oct procedure (scripts/stage2a_realspeed_2026_10_28.py, frozen)."""
    engine = _plain()
    snapshot.load_snapshot(stop, engine)
    theta = engine.theta_now.copy()
    if rhythm is None:
        engine.lines.buf[:] = 0.0
        engine.rest[:] = 0
        engine.u_prev[:] = 0.0
        engine.poked[:] = 0
    else:
        rng = engine.rng_state.copy()
        snapshot.load_snapshot(rhythm, engine)
        engine.theta_now[:] = theta
        engine.rng_state[:] = rng
    engine.homeo_gain = 0.0
    return engine


def test_with_b1_b2_off_the_frozen_start_replays_the_28_october_procedure_bitwise():
    with tempfile.TemporaryDirectory() as tmp:
        src = _plain()
        stop = _snap(src, tmp, "stop.npz", 50)
        rhythm = _snap(src, tmp, "rhythm.npz", 50)
        for r in (None, rhythm):
            old = _28oct_way(stop, r)
            new = _plain()
            fz.frozen_setup(new, stop, r)
            assert old.step == new.step
            a, b = _run(old, 80), _run(new, 80)
            assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])
            assert np.array_equal(old.lines.buf.view(np.uint64), new.lines.buf.view(np.uint64))


def test_the_frozen_start_with_b1_b2_on_takes_the_stop_thresholds_and_the_rhythm_waves():
    with tempfile.TemporaryDirectory() as tmp:
        src = _plain()
        stop = _snap(src, tmp, "stop.npz", 50)
        stop_theta, stop_rng = src.theta_now.copy(), src.rng_state.copy()
        rhythm = _snap(src, tmp, "rhythm.npz", 50)
        engine = _both()
        theta = fz.frozen_setup(engine, stop, rhythm)
        assert np.array_equal(theta, stop_theta) and np.array_equal(engine.theta_now, stop_theta)
        assert np.array_equal(engine.rng_state, stop_rng)
        assert np.array_equal(engine.lines.buf, src.lines.buf)
        assert np.array_equal(engine.rest, src.rest)
        assert engine.step == src.step
        assert engine.homeo_gain == 0.0
        assert np.all(engine.calm_h == 0.0) and np.all(engine.tire_r == 1.0)
        silent = _both()
        fz.frozen_setup(silent, stop, None)
        assert np.all(silent.lines.buf == 0.0) and np.all(silent.rest == 0)
        assert np.array_equal(silent.theta_now, stop_theta)
    _run(engine, 80)
    assert np.array_equal(engine.theta_now, stop_theta), "frozen thresholds moved"


def test_the_frozen_start_resets_b1_b2_state_left_by_an_earlier_run():
    engine = _both()
    _run(engine, 40)
    assert np.any(engine.tire_r < 1.0)
    with tempfile.TemporaryDirectory() as tmp:
        stop = _snap(_plain(), tmp, "stop.npz", 30)
        fz.frozen_setup(engine, stop, None)
    assert np.all(engine.calm_h == 0.0) and np.all(engine.calm_pend == 0.0)
    assert np.all(engine.tire_r == 1.0)


def test_frozen_summary_counts_rhythm_as_on_28_october():
    act = np.zeros(600, np.int64)
    act[100:300] = 1000
    out = fz.frozen_summary(act, 2000, 12, 0.02, block=100)
    # 12-bin trailing mean >= 40 from bin 100 (first) to bin 310 (last)
    assert out["first_bin_in_rhythm"] == 100 and out["last_bin_in_rhythm"] == 310
    assert out["in_rhythm_last_500_bins"] == 0.422
    assert out["mean_activity_by_record_block"][1] == 1000.0


# --------------------------------------------------------------------------
# drive_resumable
# --------------------------------------------------------------------------


def _drive(folder, interrupt_at=None):
    engine = _both()
    total, stops = 120, [70, 90, 120]
    out = fz.drive_resumable(engine, total, stops=stops, state_marks=[65, 85, 105],
                             folder=folder, chunk=CHUNK, smooth=12, fraction=0.0,
                             record_every=20, check_every=30, interrupt_at=interrupt_at)
    return engine, out


def test_a_run_stopped_after_a_checkpoint_resumes_bitwise():
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        whole, (act1, pk1, rec1) = _drive(Path(a))
        assert_raises(KeyboardInterrupt, _drive, Path(b), 60)
        assert (Path(b) / "progress.npz").is_file()
        assert snapshot.read_meta(Path(b) / "progress.npz")["meta"]["bin"] == 60
        again, (act2, pk2, rec2) = _drive(Path(b))
        assert np.array_equal(act1, act2) and np.array_equal(pk1, pk2)
        assert np.array_equal(rec1, rec2)
        assert np.array_equal(whole.lines.buf.view(np.uint64), again.lines.buf.view(np.uint64))
        for name in ("theta_now", "tire_r", "calm_h", "rng_state", "rest"):
            assert np.array_equal(getattr(whole, name), getattr(again, name)), name
        for f in ("stop1.npz", "stop2.npz", "stop3.npz", "rhythm_state.npz"):
            with np.load(Path(a) / f) as x, np.load(Path(b) / f) as y:
                assert np.array_equal(x["buf"], y["buf"]), f
        # the last in-rhythm state mark (fraction 0: always in rhythm)
        assert snapshot.read_meta(Path(b) / "rhythm_state.npz")["meta"]["bin"] == 105
        assert [r[0] for r in rec1] == [20, 40, 60, 70, 80, 90, 100, 120]


def test_clear_progress_removes_the_checkpoint():
    with tempfile.TemporaryDirectory() as tmp:
        assert_raises(KeyboardInterrupt, _drive, Path(tmp), 30)
        fz.clear_progress(Path(tmp))
        assert not (Path(tmp) / "progress.npz").is_file()
        assert not (Path(tmp) / "progress_series.npz").is_file()
