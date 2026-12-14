"""A6, self-steadying points (Stage 2a, STAGE2_SPEC.md §2, §3 item 1).

The tests item 1 asks for:

* A6 OFF: every result bitwise identical to Stage 1. Compared against a recording
  made on the Stage 1 code itself (master, d1b4465) by
  ``scripts/make_stage1_reference_fixture.py``.
* determinism;
* snapshot / replay, including each point's running rate and threshold;
* the floor and the ceiling;
* locality: a point's threshold depends only on its own firing history.

Plus: thresholds start at their Stage 1 values and the layout is never changed;
the rule keeps running when the pokes stop; the config and the runner refuse
what A6 does not allow.
"""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, geometry, interior, lines, runner, sim, snapshot  # noqa: E402
from sage_testkit import BASELINE_CONFIG, assert_raises  # noqa: E402

FIXTURE = _HERE / "data" / "stage1_reference.npz"
N_SMALL = 300
SEED = 999
POKE_SEED = 12345

# Test values only: fast enough that thresholds move visibly in a few hundred bins.
# They are not the proposed numbers (STAGE2_SPEC.md §4).
A6_TEST = {
    "homeostasis.enabled": True,
    "homeostasis.target_rate": 0.4,
    "homeostasis.tau_theta": 20.0,
    "homeostasis.tau_rate": 2.0,
    "homeostasis.floor": 0.25,
    "homeostasis.ceiling": 4.0,
}


def _cfg(base=None, **overrides):
    cfg = config.load(BASELINE_CONFIG) if base is None else base
    values = {"points.n0": N_SMALL, "firing.G": 1.0}
    values.update(overrides)
    return config.apply_overrides(cfg, values)


def _a6_cfg(**overrides):
    values = dict(A6_TEST)
    values.update(overrides)
    return _cfg(**values)


def _engine(cfg, poke_seed=POKE_SEED, scaled=(), r_poke=None):
    rng = np.random.default_rng(SEED)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    return sim.build_sim(geom, table, cfg, poke_seed=poke_seed, scaled_gains=scaled,
                         r_poke=r_poke)


def _arrays(engine):
    capacity = engine.geom.n_points * 4 * max(1, len(engine.scaled_gains))
    arrays = [np.zeros(capacity, dtype=np.int64), np.zeros(capacity, dtype=np.int64),
              np.zeros(capacity, dtype=np.int8)]
    if engine.scaled_gains:
        arrays.append(np.zeros(capacity, dtype=np.int32))
    return tuple(arrays)


def _run_bins(engine, bins):
    arrays = _arrays(engine)
    rows, energy, blocked = [], [], []
    for _ in range(bins):
        n, b = engine.advance(engine.lines.bin_steps, arrays)
        rows.append(np.stack([a[:n].astype(np.int64) for a in arrays], axis=1))
        energy.append(engine.energy())
        blocked.append(b)
    return np.concatenate(rows), np.array(energy), np.array(blocked, dtype=np.int64)


def _run_steps(engine, steps):
    arrays = _arrays(engine)
    rows = []
    done = 0
    while done < steps:
        chunk = min(engine.lines.bin_steps, steps - done)
        n, _ = engine.advance(chunk, arrays)
        rows.append(np.stack([a[:n].astype(np.int64) for a in arrays], axis=1))
        done += chunk
    return np.concatenate(rows)


# --------------------------------------------------------------------------
# A6 off: bitwise identical to Stage 1
# --------------------------------------------------------------------------

_CASES = {
    "excitable_G1.0": ("excitable", 1.0, ()),
    "excitable_G2.0": ("excitable", 2.0, ()),
    "excitable_G3.0": ("excitable", 3.0, ()),
    "linear_G1.5": ("linear", 1.5, ()),
    "linear_scaled": ("linear", 1.0, (1.2, 1.5, 2.0)),
}


def _stage1_config_without_a6():
    """The Stage 1 baseline as it was: no [homeostasis] section at all."""
    cfg = config.load(BASELINE_CONFIG)
    del cfg["homeostasis"]
    config.validate(cfg)
    return cfg


def _check_against_fixture(base):
    reference = np.load(FIXTURE)
    bins = int(reference["bins"])
    for name, (mode, gain, scaled) in _CASES.items():
        engine = _engine(_cfg(base, **{"firing.G": gain, "firing.mode": mode}), scaled=scaled)
        assert not engine.homeo_on and engine.theta_now is None
        events, energy, blocked = _run_bins(engine, bins)
        assert np.array_equal(events, reference[f"{name}/events"]), name
        assert np.array_equal(energy.view(np.uint64),
                              reference[f"{name}/energy"].view(np.uint64)), name
        assert np.array_equal(blocked, reference[f"{name}/blocked"]), name
        digest = hashlib.sha256(engine.lines.buf.tobytes()).hexdigest()
        assert digest == str(reference[f"{name}/buf_sha256"]), name
        for key in ("rest", "u_prev", "rng_state"):
            assert np.array_equal(getattr(engine, key), reference[f"{name}/{key}"]), (name, key)


def test_the_fixture_was_recorded_on_the_stage1_code():
    reference = np.load(FIXTURE)
    assert str(reference["commit"]).startswith("d1b4465")


def test_a6_off_is_bitwise_identical_to_stage1():
    _check_against_fixture(config.load(BASELINE_CONFIG))


def test_a_stage1_config_without_the_section_is_bitwise_identical_to_stage1():
    _check_against_fixture(_stage1_config_without_a6())


def test_a6_off_kernel_reads_the_layout_thresholds():
    engine = _engine(_cfg(**{"firing.G": 2.0}))
    assert engine.kernel_theta is engine.point_theta
    assert engine.homeo_settings == {"enabled": False}


# --------------------------------------------------------------------------
# A6 on: start, determinism, the tail
# --------------------------------------------------------------------------


def test_thresholds_start_at_their_stage1_values_and_the_layout_never_changes():
    engine = _engine(_a6_cfg(**{"firing.G": 2.0}))
    layout = engine.geom.point_theta.copy()
    assert engine.homeo_on
    assert engine.theta_now is not engine.point_theta
    assert np.array_equal(engine.theta_now.view(np.uint64), layout.view(np.uint64))
    assert np.all(engine.homeo_rate == 0.0)
    _run_bins(engine, 200)
    assert not np.array_equal(engine.theta_now, layout), "A6 on, but nothing moved"
    assert np.array_equal(engine.geom.point_theta.view(np.uint64), layout.view(np.uint64))
    assert np.array_equal(engine.point_theta.view(np.uint64), layout.view(np.uint64))


def test_a6_on_is_deterministic():
    a = _engine(_a6_cfg(**{"firing.G": 2.0}))
    b = _engine(_a6_cfg(**{"firing.G": 2.0}))
    ev_a, en_a, _ = _run_bins(a, 300)
    ev_b, en_b, _ = _run_bins(b, 300)
    assert ev_a.shape[0] > 0
    assert np.array_equal(ev_a, ev_b)
    assert np.array_equal(en_a.view(np.uint64), en_b.view(np.uint64))
    for name in ("theta_now", "homeo_rate", "homeo_hits"):
        assert np.array_equal(getattr(a, name), getattr(b, name)), name


def test_a6_changes_the_run():
    off = _engine(_cfg(**{"firing.G": 2.0}))
    on = _engine(_a6_cfg(**{"firing.G": 2.0}))
    ev_off, _, _ = _run_bins(off, 300)
    ev_on, _, _ = _run_bins(on, 300)
    assert not np.array_equal(ev_off, ev_on)


def test_the_rule_keeps_running_when_the_pokes_stop():
    engine = _engine(_a6_cfg(**{"firing.G": 2.0}))
    _run_bins(engine, 100)
    engine.lam_step = 0.0  # the undriven tail
    before = engine.theta_now.copy()
    rate_before = engine.homeo_rate.copy()
    _run_bins(engine, 50)
    assert not np.array_equal(engine.theta_now, before)
    assert not np.array_equal(engine.homeo_rate, rate_before)


def test_the_running_rate_is_firings_per_time_unit():
    """A point that fires at a steady known rate: its running rate settles there."""
    cfg = _a6_cfg(**{"firing.G": 2.0})
    engine = _engine(cfg)
    dt = engine.lines.dt
    tau = A6_TEST["homeostasis.tau_rate"]
    period = 50  # steps between firings
    rate = 0.0
    for step in range(int(20 * tau / dt)):
        rate = rate * engine.homeo_rate_keep
        if step % period == 0:
            rate += engine.homeo_rate_add
    expected = 1.0 / (period * dt)
    # the exponential average of a regular train oscillates around its rate
    assert abs(rate - expected) < engine.homeo_rate_add


# --------------------------------------------------------------------------
# Snapshot / replay
# --------------------------------------------------------------------------


def test_snapshot_replay_is_bitwise_with_a6_on():
    cfg = _a6_cfg(**{"firing.G": 2.0})
    first = _engine(cfg)
    _run_steps(first, 1000)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        snapshot.save_snapshot(path, first)
        saved_theta = first.theta_now.copy()
        saved_rate = first.homeo_rate.copy()
        assert not np.array_equal(saved_theta, first.point_theta)
        recorded = _run_steps(first, 1000)

        second = _engine(cfg)
        header = snapshot.load_snapshot(path, second)
        assert header["homeostasis"]["enabled"] is True
        assert np.array_equal(second.theta_now.view(np.uint64), saved_theta.view(np.uint64))
        assert np.array_equal(second.homeo_rate.view(np.uint64), saved_rate.view(np.uint64))
        replayed = _run_steps(second, 1000)

    assert recorded.shape[0] > 0
    assert np.array_equal(recorded, replayed)
    for name in ("theta_now", "homeo_rate", "homeo_hits"):
        assert np.array_equal(getattr(first, name).view(np.uint8),
                              getattr(second, name).view(np.uint8)), name
    assert np.array_equal(first.lines.buf.view(np.uint64), second.lines.buf.view(np.uint64))


def test_a_snapshot_is_refused_by_a_run_with_other_a6_settings():
    on = _engine(_a6_cfg(**{"firing.G": 2.0}))
    _run_steps(on, 200)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        snapshot.save_snapshot(path, on)
        off = _engine(_cfg(**{"firing.G": 2.0}))
        exc = assert_raises(snapshot.SnapshotError, snapshot.load_snapshot, path, off)
        assert "A6" in str(exc)
        other = _engine(_a6_cfg(**{"firing.G": 2.0, "homeostasis.tau_theta": 40.0}))
        assert_raises(snapshot.SnapshotError, snapshot.load_snapshot, path, other)

        off_path = Path(tmp) / "off.npz"
        snapshot.save_snapshot(off_path, off)
        assert_raises(snapshot.SnapshotError, snapshot.load_snapshot, off_path,
                      _engine(_a6_cfg(**{"firing.G": 2.0})))


def test_a_stage1_format_snapshot_still_loads_with_a6_off():
    cfg = _cfg(**{"firing.G": 2.0})
    first = _engine(cfg)
    _run_steps(first, 500)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        snapshot.save_snapshot(path, first)
        # Rewrite it exactly as the Stage 1 code wrote it: version 3, no A6 key.
        with np.load(path) as archive:
            payload = {k: archive[k] for k in archive.files}
        header = json.loads(bytes(payload["header"]).decode("utf-8"))
        header["format_version"] = 3
        del header["homeostasis"]
        payload["header"] = np.frombuffer(json.dumps(header).encode("utf-8"), dtype=np.uint8)
        stage1 = Path(tmp) / "stage1.npz"
        with stage1.open("wb") as handle:
            np.savez(handle, **payload)
        recorded = _run_steps(first, 500)
        second = _engine(cfg)
        snapshot.load_snapshot(stage1, second)
        assert np.array_equal(recorded, _run_steps(second, 500))
        assert_raises(snapshot.SnapshotError, snapshot.load_snapshot, stage1,
                      _engine(_a6_cfg(**{"firing.G": 2.0})))


# --------------------------------------------------------------------------
# Floor and ceiling
# --------------------------------------------------------------------------


def _within(engine):
    theta = config.require(_cfg(), "firing.theta")
    lo = A6_TEST["homeostasis.floor"] * theta
    hi = A6_TEST["homeostasis.ceiling"] * theta
    return np.all(engine.theta_now >= lo) and np.all(engine.theta_now <= hi), lo, hi


def test_the_ceiling_holds_when_every_point_is_far_above_target():
    engine = _engine(_a6_cfg(**{"firing.G": 3.0, "homeostasis.target_rate": 1e-3,
                                "homeostasis.tau_theta": 0.5}), r_poke=2000.0)
    for _ in range(20):
        _run_bins(engine, 10)
        ok, _, hi = _within(engine)
        assert ok
    assert engine.homeo_hits[:, 1].sum() > 0
    assert np.any(engine.theta_now == hi)
    # only points that fire can rise; a point that never fires sinks to the floor
    assert np.all(engine.homeo_rate[engine.homeo_hits[:, 1] > 0] > 0.0)


def test_the_floor_holds_when_every_point_is_far_below_target():
    engine = _engine(_a6_cfg(**{"firing.G": 1.0, "homeostasis.target_rate": 1e3,
                                "homeostasis.tau_theta": 0.5}), r_poke=0.0)
    for _ in range(20):
        _run_bins(engine, 10)
        ok, lo, _ = _within(engine)
        assert ok
    assert np.all(engine.theta_now == lo), "silent points must all reach the floor"
    assert np.all(engine.homeo_hits[:, 0] > 0)
    assert engine.homeo_hits[:, 1].sum() == 0


# --------------------------------------------------------------------------
# Locality: a point uses only its own firing history
# --------------------------------------------------------------------------


def _replay_from_own_firing(engine, events, steps, theta0):
    """Recompute every point's rate and threshold from its own firing steps alone."""
    n = engine.geom.n_points
    fired_at = {}
    for point, step in events[:, :2]:
        fired_at.setdefault(int(step), []).append(int(point))
    rate = np.zeros(n)
    theta = theta0.copy()
    hits = np.zeros((n, 2), dtype=np.int64)
    one = 1.0
    for step in range(steps):
        rate = rate * engine.homeo_rate_keep
        who = fired_at.get(step)
        if who:
            rate[who] = rate[who] + engine.homeo_rate_add
        theta = theta * (one + engine.homeo_gain * (rate - engine.homeo_target))
        low = theta < engine.homeo_floor
        high = theta > engine.homeo_ceiling
        theta[low] = engine.homeo_floor
        theta[high] = engine.homeo_ceiling
        hits[low, 0] += 1
        hits[high, 1] += 1
    return rate, theta, hits


def test_each_threshold_is_a_function_of_its_own_firing_alone():
    engine = _engine(_a6_cfg(**{"firing.G": 2.5, "homeostasis.tau_theta": 2.0}))
    theta0 = engine.theta_now.copy()
    steps = 4000
    events = _run_steps(engine, steps)
    assert events.shape[0] > 0
    rate, theta, hits = _replay_from_own_firing(engine, events, steps, theta0)
    assert np.array_equal(rate.view(np.uint64), engine.homeo_rate.view(np.uint64))
    assert np.array_equal(theta.view(np.uint64), engine.theta_now.view(np.uint64))
    assert np.array_equal(hits, engine.homeo_hits)


# --------------------------------------------------------------------------
# What A6 refuses
# --------------------------------------------------------------------------


def test_switching_a6_on_needs_all_five_numbers():
    cfg = _a6_cfg()
    config.validate(cfg)
    for key in config.REQUIRED_WHEN_A6_ON:
        partial = _a6_cfg()
        section, name = key.split(".")
        del partial[section][name]
        exc = assert_raises(config.ConfigError, config.validate, partial)
        assert key in str(exc)
    # with A6 off they are not needed, and the baseline carries none of them
    baseline = config.load(BASELINE_CONFIG)
    assert baseline["homeostasis"] == {"enabled": False}
    config.validate(baseline)


def test_the_floor_and_ceiling_must_enclose_the_starting_thresholds():
    assert_raises(config.ConfigError, config.validate, _a6_cfg(**{"homeostasis.floor": 0.6}))
    assert_raises(config.ConfigError, config.validate, _a6_cfg(**{"homeostasis.ceiling": 1.4}))


def test_a6_is_refused_outside_excitable_mode():
    assert_raises(config.ConfigError, config.validate, _a6_cfg(**{"firing.mode": "linear"}))
    cfg = _a6_cfg(**{"firing.mode": "linear"})
    assert_raises(sim.SimError, _engine, cfg)


def test_the_runner_allows_a6_outside_dev_runs_only_at_the_locked_numbers():
    """Released by the lock, 7 Nov 2026 (STAGE2A_RULEBOOK.md §2)."""
    from sage import stage2a_lock
    assert not runner._A6_AWAITING_APPROVAL
    spec = runner.RunSpec(run_id="x", leg="dev", n0=N_SMALL, gain=2.0, mode="excitable",
                          seed=0, r_poke=20.0, bins_after_transient=10, tail_bins=0,
                          early_stop=False, dev=True, reportable=False)
    runner.check_a6_allowed(_a6_cfg(), spec)  # a dev run: any numbers
    runner.check_a6_allowed(_cfg(), spec)
    locked = _cfg(**{"homeostasis.enabled": True, **stage2a_lock.A6})
    for dev, reportable in ((False, False), (True, True), (False, True)):
        spec.dev, spec.reportable = dev, reportable
        assert_raises(SystemExit, runner.check_a6_allowed, _a6_cfg(), spec)  # dev numbers
        runner.check_a6_allowed(locked, spec)  # the locked numbers: allowed
        for key in stage2a_lock.A6:  # any one number changed: refused
            off = _cfg(**{"homeostasis.enabled": True, **stage2a_lock.A6,
                          key: stage2a_lock.A6[key] * 1.01})
            assert_raises(SystemExit, runner.check_a6_allowed, off, spec)
        runner.check_a6_allowed(_cfg(), spec)  # A6 off: Stage 1, nothing to refuse
