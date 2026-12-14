"""Stage 2a candidate mechanisms B1 (calming points) and B2 (tired threads).

STAGE2_SPEC.md §7. Dev-only switches, off by default. The tests:

* OFF: bitwise identical to Stage 1 (the fixture recorded on d1b4465), with the
  new sections present and switched off, and with every Stage 2 section absent;
* the calming draw: from the geometry stream, after every Stage 1 draw (the
  layout is unchanged), in the type hook, nested across fractions, deterministic;
* the reach table: the first-crossing step of a lone strike, checked against a
  direct passive simulation; it grows with G;
* the kernel's calming raise: arrives at exactly the reach delay, by the raise,
  decays at the stated rate, and a zero raise changes nothing;
* tiring: a zero use changes nothing; a firing's strike is scaled by the resource;
  each thread's resource follows from its hosts' firing steps alone;
* determinism and snapshot / replay with both on; snapshots with other settings
  are refused;
* the config and the runner refuse what B1 / B2 do not allow.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, echo, geometry, interior, lines, mechanisms, runner, sim, snapshot  # noqa: E402
from sage_testkit import BASELINE_CONFIG, assert_raises  # noqa: E402
import test_homeostasis as a6  # noqa: E402

N_SMALL = a6.N_SMALL
SEED = a6.SEED
POKE_SEED = a6.POKE_SEED

# Test values only (not the proposals, STAGE2_SPEC.md §7).
CALMING_TEST = {
    "calming.enabled": True,
    "calming.fraction": 0.2,
    "calming.reach_amplitude": 0.1,
    "calming.raise": 0.5,
    "calming.duration_rest_periods": 1.0,
    "calming.strike_excites": False,  # OQ-80, 29 Oct 2026
}
TIRING_TEST = {
    "tiring.enabled": True,
    "tiring.use_fraction": 0.5,
    "tiring.recovery_rest_periods": 3.0,
}


def _cfg(**overrides):
    return a6._cfg(**overrides)


def _substrate(cfg):
    rng = np.random.default_rng(SEED)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)
    mechanisms.draw_calming(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    return geom, inter, table


def _engine(cfg, poke_seed=POKE_SEED, records=None):
    geom, _, table = _substrate(cfg)
    return sim.build_sim(geom, table, cfg, poke_seed=poke_seed, calming_records=records)


# --------------------------------------------------------------------------
# OFF: Stage 1, bit for bit
# --------------------------------------------------------------------------


def test_b1_b2_off_is_bitwise_identical_to_stage1():
    cfg = config.load(BASELINE_CONFIG)
    assert cfg["calming"]["enabled"] is False and cfg["tiring"]["enabled"] is False
    a6._check_against_fixture(cfg)


def test_a_config_with_no_stage2_sections_is_bitwise_identical_to_stage1():
    cfg = config.load(BASELINE_CONFIG)
    for section in ("homeostasis", "calming", "tiring"):
        del cfg[section]
    config.validate(cfg)
    a6._check_against_fixture(cfg)


def test_off_engines_carry_no_mechanism_state():
    engine = _engine(_cfg(**{"firing.G": 2.0}))
    assert not engine.calm_on and not engine.tire_on
    assert engine.calm_h.size == 0 and engine.tire_r.size == 0
    assert engine.mech_settings == {"calming": {"enabled": False}, "tiring": {"enabled": False}}
    assert np.all(engine.geom.point_type == geometry.POINT_TYPE_EXCITATORY)


# --------------------------------------------------------------------------
# B1: the calming points
# --------------------------------------------------------------------------


def test_the_calming_draw_leaves_the_layout_unchanged():
    off_geom, off_inter, off_table = _substrate(_cfg())
    on_geom, on_inter, on_table = _substrate(_cfg(**CALMING_TEST))
    for name in ("points", "region_id", "threads", "point_theta"):
        assert np.array_equal(getattr(off_geom, name), getattr(on_geom, name)), name
    assert np.array_equal(off_table.buf.shape, on_table.buf.shape)
    assert np.array_equal(off_table.line_delay, on_table.line_delay)
    calming = on_geom.point_type == geometry.POINT_TYPE_CALMING
    assert calming.any() and not calming.all()
    assert np.all(on_geom.point_type[~calming] == geometry.POINT_TYPE_EXCITATORY)


def test_the_calming_draw_is_deterministic_and_nested_across_fractions():
    sets = {}
    for fraction in (0.1, 0.2, 0.4):
        cfg = _cfg(**dict(CALMING_TEST, **{"calming.fraction": fraction}))
        a, _, _ = _substrate(cfg)
        b, _, _ = _substrate(cfg)
        assert np.array_equal(a.point_type, b.point_type)
        sets[fraction] = set(mechanisms.calming_points(a).tolist())
        assert abs(len(sets[fraction]) / N_SMALL - fraction) < 0.08, fraction
    assert sets[0.1] <= sets[0.2] <= sets[0.4]


def _direct_first_crossing(geom, table, cfg, source, level, max_steps):
    """Independent check: follow source's lone strike step by step."""
    engine, events = echo._passive_engine(geom, table, mechanisms.without_stage2(cfg))
    echo._strike(engine, events, source)
    first = np.full(geom.n_points, -1)
    for k in range(1, max_steps + 1):
        engine.advance(1, events)
        hit = (engine.u / engine.amp > level) & (first < 0)
        first[hit] = k
    return first


def test_the_reach_table_is_the_first_crossing_of_the_lone_strike():
    cfg = _cfg(**CALMING_TEST)
    geom, _, table = _substrate(cfg)
    sources = mechanisms.calming_points(geom)[:3]
    gain, amplitude = 2.0, 0.1
    records = mechanisms.reach_records(geom, table, cfg, sources, floor=amplitude / gain)
    indptr, target, delay = mechanisms.reach_table(records, sources, geom.n_points,
                                                   gain=gain, reach_amplitude=amplitude)
    longest = int(delay.max())
    for c in sources:
        first = _direct_first_crossing(geom, table, cfg, int(c), amplitude / gain, longest + 5)
        got = dict(zip(target[indptr[c]:indptr[c + 1]].tolist(),
                       delay[indptr[c]:indptr[c + 1]].tolist()))
        want = {j: int(first[j]) for j in np.flatnonzero(first > 0)}
        assert got == want, c
        assert got, "a calming strike reaches nobody"
    # points that are not calming have empty lists
    others = np.setdiff1d(np.arange(geom.n_points), sources)
    assert np.all(indptr[others + 1] == indptr[others])


def test_records_for_a_smaller_fraction_are_a_subset_of_the_larger():
    cfg = _cfg(**CALMING_TEST)
    geom, _, table = _substrate(cfg)
    sources = mechanisms.calming_points(geom)[:4]
    records = mechanisms.reach_records(geom, table, cfg, sources, floor=0.05)
    alone = mechanisms.reach_records(geom, table, cfg, sources[[2, 0]], floor=0.05)
    picked = mechanisms.subset_records(records, sources, sources[[2, 0]])
    for a, b in zip(alone, picked):
        assert np.array_equal(a, b)
    assert_raises(mechanisms.MechanismError, mechanisms.subset_records, records, sources[:1],
                  sources[1:2])


def test_a_stronger_strike_reaches_at_least_as_far_and_as_soon():
    cfg = _cfg(**CALMING_TEST)
    geom, _, table = _substrate(cfg)
    sources = mechanisms.calming_points(geom)[:4]
    records = mechanisms.reach_records(geom, table, cfg, sources, floor=0.1 / 4.0)
    weak = mechanisms.reach_table(records, sources, geom.n_points, gain=1.5, reach_amplitude=0.1)
    strong = mechanisms.reach_table(records, sources, geom.n_points, gain=4.0, reach_amplitude=0.1)
    for c in sources:
        w = dict(zip(weak[1][weak[0][c]:weak[0][c + 1]], weak[2][weak[0][c]:weak[0][c + 1]]))
        s = dict(zip(strong[1][strong[0][c]:strong[0][c + 1]],
                     strong[2][strong[0][c]:strong[0][c + 1]]))
        assert set(w) <= set(s)
        assert all(s[j] <= w[j] for j in w)


def _silent_engine(cfg):
    """A driven-free engine where nobody fires unless forced."""
    engine = _engine(config.apply_overrides(cfg, {"input.r_poke": 0.0}))
    engine.point_theta = np.full(engine.geom.n_points, np.inf)
    return engine


def test_the_calming_raise_arrives_at_the_reach_delay_and_decays():
    cfg = _cfg(**dict(CALMING_TEST, **{"firing.G": 2.0}))
    engine = _silent_engine(cfg)
    c = int(mechanisms.calming_points(engine.geom)[0])
    lo, hi = engine.reach_indptr[c], engine.reach_indptr[c + 1]
    targets, delays = engine.reach_target[lo:hi], engine.reach_delay[lo:hi]
    assert targets.size
    events = a6._arrays(engine)
    engine.point_theta[c] = -1.0  # c fires on the first step
    engine.advance(1, events)
    engine.point_theta[c] = np.inf
    seen = np.zeros(engine.geom.n_points)
    for k in range(1, int(delays.max()) + 2):
        before = engine.calm_h.copy()
        engine.advance(1, events)
        arriving = targets[delays == k]
        expected = before * engine.calm_keep
        np.add.at(expected, arriving, engine.calm_raise)
        assert np.allclose(engine.calm_h, expected, rtol=0, atol=1e-15), k
        seen[arriving] += 1
    assert np.all(seen[targets] == 1)
    assert engine.calm_raise == CALMING_TEST["calming.raise"]
    rest_time = engine.n_ref * engine.lines.dt
    assert np.isclose(engine.calm_keep, np.exp(-engine.lines.dt / rest_time))


def test_a_zero_raise_with_the_strike_kept_changes_nothing():
    plain = a6._engine(_cfg(**{"firing.G": 2.0}))
    calm = _engine(_cfg(**dict(CALMING_TEST, **{"firing.G": 2.0, "calming.strike_excites": True})))
    calm.calm_raise = 0.0
    ev_plain, en_plain, _ = a6._run_bins(plain, 200)
    ev_calm, en_calm, _ = a6._run_bins(calm, 200)
    assert np.array_equal(ev_plain, ev_calm)
    assert np.array_equal(en_plain.view(np.uint64), en_calm.view(np.uint64))


def test_calming_makes_points_harder_to_fire():
    plain = a6._engine(_cfg(**{"firing.G": 2.5}))
    calm = _engine(_cfg(**dict(CALMING_TEST, **{"firing.G": 2.5})))
    ev_plain, _, _ = a6._run_bins(plain, 300)
    ev_calm, _, _ = a6._run_bins(calm, 300)
    assert ev_calm.shape[0] < ev_plain.shape[0]
    assert calm.calm_h.max() > 0.0


def test_a_calming_firing_sends_no_strike_but_its_calming_still_travels():
    cfg = _cfg(**dict(CALMING_TEST, **{"firing.G": 2.0}))
    engine = _silent_engine(cfg)
    assert engine.calm_excites is False
    c = int(mechanisms.calming_points(engine.geom)[0])
    events = a6._arrays(engine)
    engine.point_theta[c] = -1.0
    n, _ = engine.advance(1, events)
    assert n == 1 and int(events[0][0]) == c, "the calming point fired"
    engine.point_theta[c] = np.inf
    assert np.all(engine.lines.buf == 0.0), "a calming firing injected a strike"
    lo, hi = engine.reach_indptr[c], engine.reach_indptr[c + 1]
    engine.advance(int(engine.reach_delay[lo:hi].max()), events)
    assert np.all(engine.lines.buf == 0.0)
    assert np.all(engine.calm_h[engine.reach_target[lo:hi]] > 0.0)


def test_the_kept_switch_sends_the_strike_as_built_on_28_october():
    cfg = _cfg(**dict(CALMING_TEST, **{"firing.G": 2.0, "calming.strike_excites": True}))
    engine = _silent_engine(cfg)
    plain = a6._engine(config.apply_overrides(_cfg(**{"firing.G": 2.0}), {"input.r_poke": 0.0}))
    plain.point_theta = np.full(plain.geom.n_points, np.inf)
    c = int(mechanisms.calming_points(engine.geom)[0])
    for e in (engine, plain):
        e.point_theta[c] = -1.0
        e.advance(1, a6._arrays(e))
    assert np.abs(engine.lines.buf).max() > 0.0
    assert np.array_equal(engine.lines.buf, plain.lines.buf)


def test_an_ordinary_point_still_strikes_when_calming_is_on():
    cfg = _cfg(**dict(CALMING_TEST, **{"firing.G": 2.0}))
    engine = _silent_engine(cfg)
    ordinary = int(np.flatnonzero(engine.calm_flag == 0)[0])
    engine.point_theta[ordinary] = -1.0
    engine.advance(1, a6._arrays(engine))
    assert np.abs(engine.lines.buf).max() > 0.0


def test_a_poked_calming_point_sends_no_strike_either():
    cfg = _cfg(**dict(CALMING_TEST, **{"firing.G": 2.0}))
    engine = _silent_engine(cfg)
    c = int(mechanisms.calming_points(engine.geom)[0])
    engine.poked[c] = 1
    n, _ = engine.advance(1, a6._arrays(engine))
    assert n == 1
    assert np.all(engine.lines.buf == 0.0)


def test_a_calming_firing_uses_no_thread_resource():
    cfg = _cfg(**dict(CALMING_TEST, **TIRING_TEST, **{"firing.G": 2.0}))
    engine = _silent_engine(cfg)
    c = int(mechanisms.calming_points(engine.geom)[0])
    engine.point_theta[c] = -1.0
    engine.advance(1, a6._arrays(engine))
    assert np.all(engine.tire_r == 1.0)


# --------------------------------------------------------------------------
# B2: tired threads
# --------------------------------------------------------------------------


def test_zero_use_changes_nothing():
    plain = a6._engine(_cfg(**{"firing.G": 2.0}))
    tired = _engine(_cfg(**dict(TIRING_TEST, **{"firing.G": 2.0})))
    tired.tire_use_keep = 1.0
    ev_plain, en_plain, _ = a6._run_bins(plain, 200)
    ev_tired, en_tired, _ = a6._run_bins(tired, 200)
    assert np.array_equal(ev_plain, ev_tired)
    assert np.array_equal(en_plain.view(np.uint64), en_tired.view(np.uint64))
    assert np.all(tired.tire_r == 1.0)


def test_a_strike_is_scaled_by_its_threads_resource():
    cfg = _cfg(**dict(TIRING_TEST, **{"firing.G": 2.0}))
    full, half = _silent_engine(cfg), _silent_engine(cfg)
    half.tire_keep = 1.0  # no recovery: the preset resource is what the strike sees
    full.tire_keep = 1.0
    half.tire_r[:] = 0.5
    for engine in (full, half):
        engine.point_theta[7] = -1.0
        engine.advance(1, a6._arrays(engine))
    assert np.abs(full.lines.buf).max() > 0
    assert np.array_equal(half.lines.buf, 0.5 * full.lines.buf)


def test_each_threads_resource_follows_from_its_hosts_firings_alone():
    cfg = _cfg(**dict(TIRING_TEST, **{"firing.G": 2.0}))
    engine = _engine(cfg)
    steps = 6 * engine.lines.bin_steps
    events = a6._run_steps(engine, steps)
    table = engine.lines
    firing_steps = {}
    for pt, step in events[:, :2]:
        firing_steps.setdefault(int(pt), set()).add(int(step))
    n_threads = engine.geom.threads.shape[0]
    hosts = [[] for _ in range(n_threads)]  # the hosts that inject into each thread
    for pt in range(engine.geom.n_points):
        for s in range(table.point_inject_indptr[pt], table.point_inject_indptr[pt + 1]):
            hosts[int(table.point_inject_thread[s])].append(pt)
    replay = np.ones(n_threads)
    for step in range(steps):
        replay = 1.0 - (1.0 - replay) * engine.tire_keep
        for th in range(n_threads):
            for pt in hosts[th]:
                if step in firing_steps.get(pt, ()):
                    replay[th] *= engine.tire_use_keep
    assert np.array_equal(replay.view(np.uint64), engine.tire_r.view(np.uint64))
    assert replay.min() < 1.0
    for th in range(n_threads):  # a thread is injected into only by its own two hosts
        assert set(hosts[th]) <= set(engine.geom.threads[th].tolist())


def test_tiring_makes_rhythm_weaker():
    plain = a6._engine(_cfg(**{"firing.G": 2.5}))
    tired = _engine(_cfg(**dict(TIRING_TEST, **{"firing.G": 2.5})))
    ev_plain, _, _ = a6._run_bins(plain, 300)
    ev_tired, _, _ = a6._run_bins(tired, 300)
    assert ev_tired.shape[0] < ev_plain.shape[0]


# --------------------------------------------------------------------------
# Both: determinism, snapshot / replay
# --------------------------------------------------------------------------

BOTH = dict(CALMING_TEST, **TIRING_TEST, **{"firing.G": 2.5})


def test_both_on_is_deterministic():
    a, b = _engine(_cfg(**BOTH)), _engine(_cfg(**BOTH))
    ev_a, en_a, _ = a6._run_bins(a, 200)
    ev_b, en_b, _ = a6._run_bins(b, 200)
    assert ev_a.shape[0] > 0 and np.array_equal(ev_a, ev_b)
    assert np.array_equal(en_a.view(np.uint64), en_b.view(np.uint64))
    for name in ("calm_h", "calm_pend", "tire_r"):
        assert np.array_equal(getattr(a, name), getattr(b, name)), name


def test_snapshot_replay_is_bitwise_with_both_on():
    cfg = _cfg(**dict(BOTH, **A6_PLUS))
    engine = _engine(cfg)
    a6._run_bins(engine, 100)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        snapshot.save_snapshot(path, engine)
        first, en1, _ = a6._run_bins(engine, 100)
        state1 = {n: getattr(engine, n).copy() for n in ("calm_h", "calm_pend", "tire_r", "theta_now")}
        again = _engine(cfg)
        snapshot.load_snapshot(path, again)
        second, en2, _ = a6._run_bins(again, 100)
    assert np.array_equal(first, second)
    assert np.array_equal(en1.view(np.uint64), en2.view(np.uint64))
    for name, value in state1.items():
        assert np.array_equal(value, getattr(again, name)), name


A6_PLUS = a6.A6_TEST


def test_a_snapshot_with_other_mechanism_settings_is_refused():
    engine = _engine(_cfg(**BOTH))
    a6._run_bins(engine, 20)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        snapshot.save_snapshot(path, engine)
        other = _engine(_cfg(**dict(BOTH, **{"tiring.use_fraction": 0.25})))
        assert_raises(snapshot.SnapshotError, snapshot.load_snapshot, path, other)
        plain = a6._engine(_cfg(**{"firing.G": 2.5}))
        assert_raises(snapshot.SnapshotError, snapshot.load_snapshot, path, plain)


def test_an_off_snapshot_still_loads_into_an_off_run():
    engine = a6._engine(_cfg(**{"firing.G": 2.0}))
    a6._run_bins(engine, 20)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        snapshot.save_snapshot(path, engine)
        again = a6._engine(_cfg(**{"firing.G": 2.0}))
        snapshot.load_snapshot(path, again)
    assert np.array_equal(engine.lines.buf, again.lines.buf)


# --------------------------------------------------------------------------
# Config and runner
# --------------------------------------------------------------------------


def test_switching_on_needs_every_number():
    for full in (CALMING_TEST, TIRING_TEST):
        for key in full:
            if key.endswith(".enabled"):
                continue
            cfg = _cfg(**full)
            section, name = key.split(".")
            del cfg[section][name]
            assert_raises(config.ConfigError, config.validate, cfg)


def test_the_mechanisms_are_refused_outside_excitable_mode():
    for full in (CALMING_TEST, TIRING_TEST):
        assert_raises(config.ConfigError, config.validate,
                      _cfg(**dict(full, **{"firing.mode": "linear"})))


def test_fractions_must_be_in_range():
    assert_raises(config.ConfigError, config.validate,
                  _cfg(**dict(CALMING_TEST, **{"calming.fraction": 1.0})))
    assert_raises(config.ConfigError, config.validate,
                  _cfg(**dict(TIRING_TEST, **{"tiring.use_fraction": 1.5})))
    config.validate(_cfg(**dict(TIRING_TEST, **{"tiring.use_fraction": 1.0})))


def test_the_runner_allows_b1_in_dev_runs_only_and_b2_at_its_locked_numbers():
    """B1 stays dev-only; B2 is on the whitelist since the lock (7 Nov 2026), and a run
    that is not a dev run must use its locked numbers (STAGE2A_RULEBOOK.md §2)."""
    from sage import stage2a_lock
    assert stage2a_lock.B2 == {k: v for k, v in TIRING_TEST.items() if k != "tiring.enabled"}
    dev = runner.RunSpec(run_id="x", leg="dev", n0=N_SMALL, gain=2.0, mode="excitable",
                         seed=0, r_poke=20.0, bins_after_transient=10, tail_bins=10,
                         early_stop=False, dev=True, reportable=False)
    calm, tire = _cfg(**CALMING_TEST), _cfg(**TIRING_TEST)
    tire_off = _cfg(**dict(TIRING_TEST, **{"tiring.use_fraction": 0.6}))
    rec_off = _cfg(**dict(TIRING_TEST, **{"tiring.recovery_rest_periods": 2.0}))
    for cfg in (calm, tire, tire_off, rec_off):
        runner.check_mechanisms_allowed(cfg, dev)  # dev runs: anything
    for flags in ({"dev": False, "reportable": False}, {"dev": True, "reportable": True},
                  {"dev": False, "reportable": True}):
        spec = runner.RunSpec(**{**dev.__dict__, **flags})
        assert_raises(SystemExit, runner.check_mechanisms_allowed, calm, spec)
        runner.check_mechanisms_allowed(tire, spec)
        assert_raises(SystemExit, runner.check_mechanisms_allowed, tire_off, spec)
        assert_raises(SystemExit, runner.check_mechanisms_allowed, rec_off, spec)
