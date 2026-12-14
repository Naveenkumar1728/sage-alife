"""Per-point firing thresholds (CLAUDE.md §15 D1, whitelist A3 as amended).

Every point gets its own threshold theta_i, drawn once, uniform in
[0.5, 1.5] x theta, from the geometry RNG stream. It is part of the layout:
identical across G and modes within a seed, fixed for the whole run, stored in
snapshots and exports. The strike strength stays A = G x theta (nominal).

The tests §15 D1 asks for: the distribution; geometry-stream determinism;
snapshot/replay bitwise; F1 exact scaling still holds with theta_i. Plus: the
draw leaves every pre-existing layout element unchanged, and the kernel really
compares u with theta_i.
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

from sage import config, export, geometry, interior, lines, sim, snapshot  # noqa: E402
from sage_testkit import BASELINE_CONFIG, assert_raises  # noqa: E402

N_SMALL = 300
SEED = 999


def _cfg(**overrides):
    base = {"points.n0": N_SMALL, "firing.G": 1.0}
    base.update(overrides)
    return config.apply_overrides(config.load(BASELINE_CONFIG), base)


def _build(seed=SEED, **overrides):
    cfg = _cfg(**overrides)
    rng = np.random.default_rng(seed)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    return cfg, geom, inter, table


def _events(capacity, scaled=False):
    arrays = [
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int8),
    ]
    if scaled:
        arrays.append(np.zeros(capacity, dtype=np.int32))
    return tuple(arrays)


def _run(engine, bins, scaled=False):
    capacity = engine.geom.n_points * 4 * max(1, len(engine.scaled_gains))
    arrays = _events(capacity, scaled)
    rows = []
    for _ in range(bins):
        n, _ = engine.advance(engine.lines.bin_steps, arrays)
        rows.append(np.stack([a[:n].astype(np.int64) for a in arrays], axis=1))
    return np.concatenate(rows)


# --------------------------------------------------------------------------
# The distribution
# --------------------------------------------------------------------------


def test_thresholds_lie_in_the_declared_range_on_a_built_geometry():
    cfg, geom, _, _ = _build()
    theta = config.require(cfg, "firing.theta")
    assert geom.point_theta is not None
    assert geom.point_theta.shape == (geom.n_points,)
    assert geom.point_theta.dtype == np.float64
    assert np.all(geom.point_theta >= 0.5 * theta)
    assert np.all(geom.point_theta <= 1.5 * theta)
    assert geom.point_theta.std() > 0.2 * theta  # uniform on width 1: sd ~0.289
    stats = geom.stats["point_theta"]
    assert stats["spread_low"] == 0.5 and stats["spread_high"] == 1.5


def test_thresholds_are_uniform_on_the_declared_interval():
    """Kolmogorov-Smirnov against U[0.5, 1.5] * theta, on a large draw."""
    from scipy import stats

    class _Stub:
        n_points = 200_000
        point_theta = None
        stats: dict = {}

    stub = _Stub()
    stub.stats = {}
    cfg = _cfg()
    drawn = geometry.draw_thresholds(stub, cfg, np.random.default_rng(11))
    result = stats.kstest(drawn, stats.uniform(loc=0.5, scale=1.0).cdf)
    assert result.pvalue > 1e-3, result
    assert abs(drawn.mean() - 1.0) < 0.003
    assert drawn.min() >= 0.5 and drawn.max() <= 1.5


def test_the_spread_must_be_an_interval():
    bad = _cfg(**{"firing.theta_spread_low": 1.5, "firing.theta_spread_high": 0.5})
    assert_raises(config.ConfigError, config.validate, bad)


# --------------------------------------------------------------------------
# Geometry-stream determinism; part of the layout
# --------------------------------------------------------------------------


def test_thresholds_are_fixed_by_the_seed_and_identical_across_g_and_mode():
    _, a, _, _ = _build()
    _, b, _, _ = _build()
    _, c, _, _ = _build(**{"firing.G": 3.75, "firing.mode": "linear"})
    _, d, _, _ = _build(seed=SEED + 1)
    assert np.array_equal(a.point_theta, b.point_theta)
    assert np.array_equal(a.point_theta, c.point_theta), "G and mode must not move theta_i"
    assert not np.array_equal(a.point_theta, d.point_theta), "another seed, other thresholds"


def test_the_draw_is_last_and_changes_no_earlier_layout_element():
    """Points, threads, chords and contacts are exactly what they were before §15 D1."""
    cfg = _cfg()
    rng = np.random.default_rng(SEED)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)

    original = interior.draw_thresholds
    try:
        interior.draw_thresholds = lambda *args, **kwargs: None  # the pre-§15 build
        rng0 = np.random.default_rng(SEED)
        geom0 = geometry.build_geometry(cfg, rng0)
        inter0 = interior.build_interior(geom0, cfg, rng0)
    finally:
        interior.draw_thresholds = original

    assert geom0.point_theta is None
    assert np.array_equal(geom.points, geom0.points)
    assert np.array_equal(geom.threads, geom0.threads)
    for name in ("chord_origin", "chord_dir", "chord_half", "core_chords",
                 "contact_chords", "contact_s"):
        assert np.array_equal(getattr(inter, name), getattr(inter0, name)), name

    # and the thresholds are the next draws from that same stream
    expected = config.require(cfg, "firing.theta") * rng0.uniform(0.5, 1.5, geom.n_points)
    assert np.array_equal(geom.point_theta, expected)


def test_a_sim_refuses_a_geometry_without_thresholds():
    cfg, geom, _, table = _build()
    geom.point_theta = None
    exc = assert_raises(sim.SimError, sim.build_sim, geom, table, cfg, poke_seed=1)
    assert "§15 D1" in str(exc)


def test_thresholds_are_exported_for_the_viewer():
    cfg, geom, _, table = _build()
    payload = export.build_viz_data(
        geom, table, events=np.zeros((0, 3), dtype=np.int64), bin_steps=table.bin_steps,
        max_points=10_000, max_threads=10_000, max_frames=10, m_hat=None, run_label="t",
    )
    assert len(payload["point_theta"]) == geom.n_points
    assert np.allclose(payload["point_theta"], geom.point_theta, atol=1e-6)


# --------------------------------------------------------------------------
# The kernel uses theta_i
# --------------------------------------------------------------------------


def test_excitable_firing_compares_u_with_each_points_own_threshold():
    """Strong G propagates; with every theta_i out of reach only pokes fire."""
    cfg, geom, _, table = _build(**{"firing.G": 5.0})
    events = _run(sim.build_sim(geom, table, cfg, poke_seed=3), 200)
    assert np.sum(events[:, 2] == 0) > 0, "nothing propagated, so nothing was tested"

    # The strike is still G * theta (nominal), whatever theta_i is.
    engine = sim.build_sim(geom, table, cfg, poke_seed=3)
    assert engine.amp == 5.0 * config.require(cfg, "firing.theta")

    cfg2, geom2, _, table2 = _build(**{"firing.G": 5.0})
    geom2.point_theta[:] = 1e12
    events2 = _run(sim.build_sim(geom2, table2, cfg2, poke_seed=3), 200)
    assert events2.shape[0] > 0 and np.all(events2[:, 2] == 1)


def test_one_raised_threshold_silences_only_that_point():
    cfg, geom, _, table = _build(**{"firing.G": 5.0})
    events = _run(sim.build_sim(geom, table, cfg, poke_seed=3), 200)
    unpoked = events[events[:, 2] == 0]
    busiest = int(np.bincount(unpoked[:, 0]).argmax())

    cfg2, geom2, _, table2 = _build(**{"firing.G": 5.0})
    geom2.point_theta[busiest] = 1e12
    events2 = _run(sim.build_sim(geom2, table2, cfg2, poke_seed=3), 200)
    assert not np.any((events2[:, 0] == busiest) & (events2[:, 2] == 0))


def test_linear_events_compare_u_with_each_points_own_threshold():
    cfg, geom, _, table = _build(**{"firing.mode": "linear", "firing.G": 6.0})
    events = _run(sim.build_sim(geom, table, cfg, poke_seed=9, r_poke=200.0), 150)
    assert np.sum(events[:, 2] == 0) > 0, "no threshold events, so nothing was tested"

    cfg2, geom2, _, table2 = _build(**{"firing.mode": "linear", "firing.G": 6.0})
    geom2.point_theta[:] = 1e12
    events2 = _run(sim.build_sim(geom2, table2, cfg2, poke_seed=9, r_poke=200.0), 150)
    assert np.all(events2[:, 2] == 1)
    # pokes do not depend on the thresholds
    assert np.array_equal(events2[:, :2], events[events[:, 2] == 1][:, :2])


# --------------------------------------------------------------------------
# F1 exact scaling with theta_i
# --------------------------------------------------------------------------


def test_scaled_linear_run_still_matches_direct_runs_with_per_point_thresholds():
    gains = (2.0, 3.5, 6.0)
    cfg1, geom1, _, table1 = _build(**{"firing.mode": "linear", "firing.G": 1.0})
    assert geom1.point_theta.std() > 0.2
    scaled = _run(sim.build_sim(geom1, table1, cfg1, poke_seed=77, scaled_gains=gains),
                  300, scaled=True)
    with_threshold_events = 0
    for index, gain in enumerate(gains):
        cfg, geom, _, table = _build(**{"firing.mode": "linear", "firing.G": gain})
        direct = _run(sim.build_sim(geom, table, cfg, poke_seed=77), 300)
        mine = scaled[scaled[:, 3] == index][:, :3]
        assert np.array_equal(mine, direct), f"G={gain}: event trains differ"
        with_threshold_events += int(np.any(direct[:, 2] == 0))
    assert with_threshold_events >= 2


# --------------------------------------------------------------------------
# Snapshot / replay
# --------------------------------------------------------------------------


def test_snapshot_replay_is_bitwise_with_per_point_thresholds():
    cfg, geom, _, table = _build(**{"firing.G": 4.0})
    engine = sim.build_sim(geom, table, cfg, poke_seed=5)
    _run(engine, 40)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        snapshot.save_snapshot(path, engine)
        with np.load(path) as archive:
            assert np.array_equal(archive["point_theta"], geom.point_theta)
        first = _run(engine, 40)
        energy_first = engine.energy()

        cfg2, geom2, _, table2 = _build(**{"firing.G": 4.0})
        engine2 = sim.build_sim(geom2, table2, cfg2, poke_seed=5)
        snapshot.load_snapshot(path, engine2)
        second = _run(engine2, 40)
        assert np.array_equal(first, second)
        assert engine.energy() == engine2.energy() == energy_first
        assert np.sum(first[:, 2] == 0) > 0, "nothing propagated, so little was tested"


def test_a_snapshot_with_other_thresholds_is_refused():
    cfg, geom, _, table = _build(**{"firing.G": 4.0})
    engine = sim.build_sim(geom, table, cfg, poke_seed=5)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        snapshot.save_snapshot(path, engine)
        cfg2, geom2, _, table2 = _build(**{"firing.G": 4.0})
        geom2.point_theta[0] = np.nextafter(geom2.point_theta[0], 2.0)
        other = sim.build_sim(geom2, table2, cfg2, poke_seed=5)
        exc = assert_raises(snapshot.SnapshotError, snapshot.load_snapshot, path, other)
        assert "point_theta" in str(exc)
