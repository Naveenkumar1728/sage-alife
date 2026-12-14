"""Snapshot/replay and the measurement pipeline (CLAUDE.md v2 §4.13, §5, §9).

Two §9 requirements live here:

* **snapshot/replay bitwise identity** -- run 1,000 steps, snapshot, run 1,000
  more and record; reload, run 1,000, record; the recordings must be identical.
  §13 D1 makes this the basis of the whole run queue.
* the measurement packages are validated against synthetic data of *known*
  answer before either is ever pointed at Sage output. If the MR estimator or
  the power-law fitter is wired up wrongly, that is a bug in the analysis, not a
  result about the substrate, and these tests are what tell the difference.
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

from sage import config, geometry, interior, lines, measure, sim, snapshot  # noqa: E402
from sage_testkit import BASELINE_CONFIG, assert_raises  # noqa: E402

N_SMALL = 300
SEED = 999
STEPS = 1000  # §4.13 names this number


def _fresh_engine(gain: float = 2.5):
    cfg = config.apply_overrides(
        config.load(BASELINE_CONFIG), {"points.n0": N_SMALL, "firing.G": gain}
    )
    rng = np.random.default_rng(SEED)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    return cfg, geom, sim.build_sim(geom, table, cfg, poke_seed=5)


def _events(capacity: int):
    return (
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int8),
    )


CHUNK = 50  # drain the event buffer as the runner does, once per chunk


def _advance(engine, steps: int, capacity: int):
    """Run ``steps`` steps, draining events in chunks the way the queue does."""
    events = _events(capacity)
    points, steps_at, poked = [], [], []
    total_events = total_blocked = 0
    done = 0
    while done < steps:
        chunk = min(CHUNK, steps - done)
        n_events, blocked = engine.advance(chunk, events)
        points.append(events[0][:n_events].copy())
        steps_at.append(events[1][:n_events].copy())
        poked.append(events[2][:n_events].copy())
        total_events += n_events
        total_blocked += blocked
        done += chunk
    return (total_events, total_blocked,
            np.concatenate(points) if points else np.zeros(0, dtype=np.int64),
            np.concatenate(steps_at) if steps_at else np.zeros(0, dtype=np.int64),
            np.concatenate(poked) if poked else np.zeros(0, dtype=np.int8))


def _record(engine, steps: int, capacity: int):
    n_events, blocked, points, steps_at, poked = _advance(engine, steps, capacity)
    return {
        "n_events": n_events,
        "blocked": blocked,
        "points": points,
        "steps": steps_at,
        "poked": poked,
        "buf": engine.lines.buf.copy(),
        "line_pos": engine.lines.line_pos.copy(),
        "rest": engine.rest.copy(),
        "u_prev": engine.u_prev.copy(),
        "rng": int(engine.rng_state[0]),
        "step": engine.step,
        "energy": engine.energy(),
    }


def _assert_identical(a, b, label):
    assert a["n_events"] == b["n_events"], f"{label}: event count"
    assert a["blocked"] == b["blocked"], f"{label}: blocked pokes"
    for key in ("points", "steps", "poked", "buf", "line_pos", "rest", "u_prev"):
        assert np.array_equal(a[key], b[key]), f"{label}: {key} differs"
    assert a["rng"] == b["rng"], f"{label}: PRNG state"
    assert a["step"] == b["step"], f"{label}: step counter"
    assert a["energy"] == b["energy"], f"{label}: stored energy"


def test_snapshot_replay_is_bitwise_identical():
    """§4.13, §9, and the basis of §13 D1's stop-and-resume."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"

        cfg, geom, engine = _fresh_engine()
        capacity = geom.n_points * 4
        _advance(engine, STEPS, capacity)
        snapshot.save_snapshot(path, engine, {"note": "test"})
        straight_through = _record(engine, STEPS, capacity)

        # A fresh substrate, rebuilt from the same seeds, restored from the snapshot.
        _, geom2, engine2 = _fresh_engine()
        header = snapshot.load_snapshot(path, engine2)
        assert header["step"] == STEPS
        resumed = _record(engine2, STEPS, capacity)

        assert straight_through["n_events"] > 0, "nothing fired, so nothing was compared"
        _assert_identical(straight_through, resumed, "resume after 1,000 steps")


def test_a_snapshot_round_trips_every_piece_of_state():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        cfg, geom, engine = _fresh_engine()
        _advance(engine, 250, geom.n_points * 4)

        before = {
            "buf": engine.lines.buf.copy(),
            "line_pos": engine.lines.line_pos.copy(),
            "rest": engine.rest.copy(),
            "u_prev": engine.u_prev.copy(),
            "poked": engine.poked.copy(),
            "rng": engine.rng_state.copy(),
            "point_type": geom.point_type.copy(),
            "step": engine.step,
        }
        snapshot.save_snapshot(path, engine)

        _, geom2, engine2 = _fresh_engine()
        snapshot.load_snapshot(path, engine2)
        assert np.array_equal(engine2.lines.buf, before["buf"])
        assert np.array_equal(engine2.lines.line_pos, before["line_pos"])
        assert np.array_equal(engine2.rest, before["rest"])
        assert np.array_equal(engine2.u_prev, before["u_prev"])
        assert np.array_equal(engine2.poked, before["poked"])
        assert np.array_equal(engine2.rng_state, before["rng"])
        assert np.array_equal(geom2.point_type, before["point_type"])
        assert engine2.step == before["step"]


def test_a_snapshot_from_a_different_substrate_is_refused():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        _, _, engine = _fresh_engine()
        snapshot.save_snapshot(path, engine)

        cfg = config.apply_overrides(
            config.load(BASELINE_CONFIG), {"points.n0": N_SMALL + 40, "firing.G": 2.5}
        )
        rng = np.random.default_rng(SEED)
        geom = geometry.build_geometry(cfg, rng)
        inter = interior.build_interior(geom, cfg, rng)
        table = lines.build_lines(geom, inter, cfg)
        other = sim.build_sim(geom, table, cfg, poke_seed=5)

        exc = assert_raises(snapshot.SnapshotError, snapshot.load_snapshot, path, other)
        assert "shape" in str(exc) or "clock" in str(exc)


def test_read_meta_does_not_need_a_substrate():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "snap.npz"
        _, _, engine = _fresh_engine()
        _advance(engine, 120, engine.geom.n_points * 4)
        snapshot.save_snapshot(path, engine, {"label": "abc"})
        meta = snapshot.read_meta(path)
        assert meta["step"] == 120
        assert meta["meta"]["label"] == "abc"


# --------------------------------------------------------------------------
# Measurement, validated against known answers (§5.1, §5.2)
# --------------------------------------------------------------------------


def test_the_mr_pipeline_recovers_a_known_branching_ratio():
    """§5.1. If this drifts, m̂ is wrong for reasons that have nothing to do with Sage."""
    for m_true in (0.80, 0.90, 0.95, 0.99):
        activity = measure.synthetic_branching_process(m_true, 20000, drive=2.0, seed=1)
        result = measure.branching_ratio(
            activity, transient_fraction=0.1, max_lag_bins=300,
            bootstrap_trials=10, bootstrap=40, seed=1,
        )
        assert result.converged
        assert abs(result.m - m_true) < 0.02, (
            f"m_true={m_true}, m_hat={result.m:.4f}"
        )
        assert result.ci_low < result.m < result.ci_high
        assert result.half_width > 0.0


def test_the_lag_limit_and_the_interval_follow_oq_51():
    """§14.1 (OQ-51): one lag limit for both fits, and a t-based half-width."""
    assert abs(measure.ci_multiplier(10) - 2.3846) < 1e-3, measure.ci_multiplier(10)
    assert measure.ci_multiplier(1) == 0.0

    expected = {5000: 250, 10000: 500, 20000: 500}  # min(500, (n // 10) // 2)
    for length, lag in expected.items():
        total = length + length // 9
        activity = measure.synthetic_branching_process(0.95, total, drive=2.0, seed=4)
        result = measure.branching_ratio(
            activity, transient_fraction=0.1, max_lag_bins=500,
            bootstrap_trials=10, bootstrap=20, seed=1,
        )
        d = result.diagnostics
        assert d["bootstrap_trials"] == 10
        assert d["trial_length"] == result.n_bins // 10
        assert d["lag_limit"] == min(500, d["trial_length"] // 2)
        assert abs(d["lag_limit"] - lag) <= 1, (length, d["lag_limit"])
        assert d["steps"] == [1, d["lag_limit"]]
        assert d["lag_limit"] * 2 <= d["trial_length"], "every lag fits in half a trial"
        assert abs(result.half_width - d["ci_multiplier"] * d["bootstrap_stderr"]) < 1e-12
        assert abs(d["ci_multiplier"] - measure.ci_multiplier(10)) < 1e-12


def test_a_silent_series_is_reported_as_not_estimable():
    result = measure.branching_ratio(
        np.zeros(500, dtype=np.int64), transient_fraction=0.1, max_lag_bins=100,
        bootstrap_trials=10, bootstrap=10, seed=1,
    )
    assert result.converged is False
    assert "not estimable" in result.diagnostics["note"]


def test_avalanche_extraction_matches_the_definition():
    """§5.2: starts at a bin with >= 1 event, ends at the first bin with 0."""
    activity = np.array([0, 2, 3, 0, 0, 5, 0, 1, 1, 0])
    sizes, durations = measure.avalanches(activity)
    assert sizes.tolist() == [5, 5, 2]
    assert durations.tolist() == [2, 1, 2]

    empty_sizes, empty_durations = measure.avalanches(np.zeros(10, dtype=np.int64))
    assert empty_sizes.size == 0 and empty_durations.size == 0


def test_the_power_law_fitter_recovers_a_known_exponent():
    """§5.2. Validated on a synthetic sample before it sees Sage data."""
    rng = np.random.default_rng(3)
    sizes = rng.zipf(1.5, 40000)
    result = measure.fit_avalanche_sizes(sizes)
    assert result["fitted"]
    assert abs(result["alpha"] - 1.5) < 0.05, result["alpha"]
    assert result["decades"] >= 2.0
    assert result["exponential"]["R"] > 0 and result["exponential"]["p"] < 0.05


def test_the_fitter_rejects_a_power_law_for_an_exponential_sample():
    rng = np.random.default_rng(3)
    result = measure.fit_avalanche_sizes(rng.geometric(0.02, size=40000))
    assert result["fitted"]
    assert result["exponential"]["R"] < 0, result["exponential"]
    assert not result["power_law_over_exponential"]
    assert not result["passes_criterion_5_test"]


def test_the_criterion_5_pass_test_follows_f5():
    """§14 F5, which answers OQ-47.

    The pass test for one run: power law favoured over exponential (R > 0,
    p < 0.05); lognormal NOT significantly favoured over the power law; fitted
    range of at least 2 decades. It no longer asks the power law to beat the
    lognormal significantly, which an exact power law of about 1,000 avalanches --
    what a C2 run yields -- almost never did.
    """
    for seed in range(4):
        result = measure.fit_avalanche_sizes(np.random.default_rng(seed).zipf(1.5, 1000))
        assert result["power_law_over_exponential"]
        assert not result["lognormal_significantly_favoured"]
        assert result["spans_two_decades"]
        assert result["passes_criterion_5_test"], result

    # An exponential sample still fails outright at the same sample size.
    for seed in range(4):
        result = measure.fit_avalanche_sizes(
            np.random.default_rng(seed).geometric(0.02, size=1000)
        )
        assert not result["passes_criterion_5_test"], result

    # §14 F5: every write-up states the limit of the test, and so does every result.
    base = measure.fit_avalanche_sizes(np.random.default_rng(0).zipf(1.5, 1000))
    assert "cannot tell a power law from a lognormal" in base["note"]


def test_the_pass_test_cannot_tell_a_power_law_from_a_lognormal():
    """§14 F5 says every write-up must state this plainly; this pins the fact.

    A lognormal sample is not a power law, yet at C2's sample size the pass test
    lets some through, because the likelihood ratio cannot separate the two.
    """
    passed = sum(
        measure.fit_avalanche_sizes(
            np.ceil(np.random.default_rng(seed).lognormal(1.0, 2.0, size=1000))
        )["passes_criterion_5_test"]
        for seed in range(8)
    )
    assert passed >= 1, (
        "no lognormal sample passed; if the test has become able to tell them apart, "
        "the F5 wording needs revisiting with the design session"
    )


def test_the_discrete_power_law_sampler_is_exact():
    """§14 F5 draws the synthetic tail from an exact discrete power law."""
    from scipy.special import zeta

    rng = np.random.default_rng(7)
    for alpha, x_min in ((1.5, 1), (2.5, 7)):
        sample = measure.discrete_power_law_sample(alpha, x_min, 200000, rng)
        assert sample.min() == x_min
        assert np.all(sample == np.floor(sample))
        for value in (x_min, x_min + 1, x_min + 5):
            exact = value ** -alpha / zeta(alpha, x_min)
            assert abs(np.mean(sample == value) - exact) < 0.005, (alpha, value)
        exact_tail = zeta(alpha, 100 * x_min) / zeta(alpha, x_min)
        assert abs(np.mean(sample >= 100 * x_min) - exact_tail) < 0.003

    exc = assert_raises(
        measure.MeasureError, measure.discrete_power_law_sample, 1.0, 1, 10, rng
    )
    assert "alpha > 1" in str(exc)


def test_the_power_check_follows_f5():
    """§14 F5: power = fraction of semi-parametric synthetic samples passing."""
    sizes = np.random.default_rng(1).zipf(1.5, 1000)
    power = measure.criterion_5_power(sizes, n_synthetic=6, power_min=0.80, seed=5)
    assert power["computed"]
    assert power["n_synthetic"] == 6 and power["n_avalanches"] == 1000
    assert power["power"] == power["passed"] / 6
    assert power["underpowered"] == (power["power"] < 0.80)
    assert not power["underpowered"], power

    # A sample too narrow to span two decades can never pass, so it is underpowered.
    narrow = np.random.default_rng(2).zipf(3.5, 300)
    weak = measure.criterion_5_power(narrow, n_synthetic=6, power_min=0.80, seed=5)
    assert weak["computed"] and weak["underpowered"], weak

    # Reproducible from its seed.
    again = measure.criterion_5_power(sizes, n_synthetic=6, power_min=0.80, seed=5)
    assert again == power

    too_few = measure.criterion_5_power(np.arange(1, 10), n_synthetic=6,
                                        power_min=0.80, seed=5)
    assert too_few["computed"] is False


def test_too_few_avalanches_is_reported_rather_than_fitted():
    result = measure.fit_avalanche_sizes(np.arange(1, 10))
    assert result["fitted"] is False
    assert "at least" in result["note"]


def test_surrogates_preserve_per_point_event_counts():
    """§5.3: circular shift moves timing, never counts."""
    rng = np.random.default_rng(2)
    n_points, n_bins = 40, 500
    points = rng.integers(0, n_points, size=900)
    bins = rng.integers(0, n_bins, size=900)
    surrogates = measure.circular_shift_surrogates(points, bins, n_bins, n_points, 5, seed=1)
    assert len(surrogates) == 5
    original_total = len(points)
    for series in surrogates:
        assert series.shape == (n_bins,)
        assert int(series.sum()) == original_total


def test_persistence_measures_follow_5_4():
    tail = np.array([3, 1, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
    assert measure.firing_persistence(tail, 10) == 4
    assert measure.firing_persistence(np.ones(20, dtype=np.int64), 10) == 20

    energy = np.array([10.0, 5.0, 2.0, 0.05, 0.01])
    assert measure.energy_persistence(energy, driven_mean=10.0, fraction=0.01) == 3
