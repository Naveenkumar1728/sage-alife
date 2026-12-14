"""Layout tests made before any run (CLAUDE.md §15.2 T2, T3; sage/echo.py).

* the own-echo window ends where §15.1 P3's interval does;
* ``own_echo`` with the lone-pacemaker rule G x theta x echo_i > theta_i says
  exactly what the real excitable dynamics says when only that point may fire:
  whether it fires again, on its own echo, within the window;
* no other point fires during the test, and the state left behind cannot leak
  into the next point's test;
* the passive fade time and the tail classes behave as declared.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, echo, geometry, interior, lines, measure, sim  # noqa: E402
from sage_testkit import BASELINE_CONFIG  # noqa: E402

N_SMALL = 300
SEED = 5


def _build():
    cfg = config.apply_overrides(config.load(BASELINE_CONFIG),
                                 {"points.n0": N_SMALL, "firing.G": 1.0})
    rng = np.random.default_rng(SEED)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    return cfg, geom, table


_CACHE = {}


def _substrate():
    if "s" not in _CACHE:
        cfg, geom, table = _build()
        _CACHE["s"] = (cfg, geom, table, echo.own_echo(geom, table, cfg))
    return _CACHE["s"]


def test_the_echo_window_ends_at_the_p3_interval():
    cfg = config.load(BASELINE_CONFIG)
    # 1,000 tail bins and at least 100 firings: on average again within 10 bins
    assert echo.echo_window_end(cfg, 28) == 280
    assert echo.echo_window_end(cfg, 29) == 290


def test_echoes_are_finite_positive_and_well_below_one():
    _, geom, _, e = _substrate()
    assert e.shape == (geom.n_points,)
    assert np.all(np.isfinite(e)) and np.all(e > 0)
    assert np.all(e < 1.0), "a passive, lossy substrate returns less than the strike"


def _fires_again_alone(geom, table, cfg, point, gain):
    """The real dynamics: only `point` may fire (at its own threshold), struck once."""
    run_cfg = config.apply_overrides(cfg, {"firing.mode": "excitable", "firing.G": gain})
    engine = sim.build_sim(geom, table, run_cfg, poke_seed=1, r_poke=0.0)
    engine.point_theta = np.full(geom.n_points, np.inf)
    engine.lines.buf[:] = 0.0
    engine.point_theta[point] = -1.0
    capacity = 4 * geom.n_points
    events = (np.zeros(capacity, np.int64), np.zeros(capacity, np.int64),
              np.zeros(capacity, np.int8))
    n, _ = engine.advance(1, events)
    assert n == 1
    engine.point_theta[point] = geom.point_theta[point]
    end = echo.echo_window_end(cfg, table.bin_steps)
    n, _ = engine.advance(end, events)  # steps 1 .. end after the firing
    others = set(events[0][:n].tolist()) - {point}
    assert not others, "only the struck point may ever fire"
    return n > 0


def test_the_echo_rule_matches_the_real_dynamics_point_by_point():
    cfg, geom, table, e = _substrate()
    theta = config.require(cfg, "firing.theta")
    rng = np.random.default_rng(1)
    for gain in (1.5, 2.5):
        predicted = set(echo.lone_pacemakers(e, geom.point_theta, gain, theta).tolist())
        margin = np.abs(gain * theta * e - geom.point_theta) / geom.point_theta
        # every predicted point, and a sample of the rest, away from rounding ties
        sample = set(predicted) | set(rng.choice(geom.n_points, 40, replace=False).tolist())
        checked = 0
        for point in sorted(sample):
            if margin[point] < 1e-9:
                continue
            assert _fires_again_alone(geom, table, cfg, point, gain) == (point in predicted), (
                f"G={gain}, point {point}: echo {e[point]:.4f}, theta_i {geom.point_theta[point]:.4f}"
            )
            checked += 1
        assert checked >= 40


def test_some_points_are_lone_pacemakers_at_high_g_and_none_at_low_g():
    cfg, geom, _, e = _substrate()
    theta = config.require(cfg, "firing.theta")
    assert echo.lone_pacemakers(e, geom.point_theta, 0.5, theta).size == 0
    high = echo.lone_pacemakers(e, geom.point_theta, 10.0, theta)
    assert high.size > 0
    # monotone in G: a lone pacemaker at G stays one at a higher G
    for low_g, high_g in ((1.5, 2.0), (2.0, 3.0)):
        a = set(echo.lone_pacemakers(e, geom.point_theta, low_g, theta).tolist())
        b = set(echo.lone_pacemakers(e, geom.point_theta, high_g, theta).tolist())
        assert a <= b


def test_each_points_test_starts_from_silence():
    """Computing a point's echo alone or after others gives the same number."""
    cfg, geom, table, e = _substrate()
    again = echo.own_echo(geom, table, cfg, [7, 3, 7])
    assert again[0] == again[2] == e[7]
    assert again[1] == e[3]


def test_the_passive_fade_time():
    cfg, geom, table, _ = _substrate()
    points = [0, 10, 20]
    slow = echo.passive_fade_bins(geom, table, cfg, points, energy_fraction=0.01, max_bins=1000)
    fast = echo.passive_fade_bins(geom, table, cfg, points, energy_fraction=0.1, max_bins=1000)
    assert np.all(slow >= 1) and np.all(slow <= 1000)
    assert np.all(fast <= slow), "a higher energy fraction is reached no later"
    capped = echo.passive_fade_bins(geom, table, cfg, points, energy_fraction=1e-30, max_bins=3)
    assert np.all(capped == 4), "never reached within max_bins reports max_bins + 1"


def test_tail_classes():
    assert measure.classify_tail(None, 37) == "holds"
    assert measure.classify_tail(0, 37) == "dies"
    assert measure.classify_tail(37, 37) == "dies"
    assert measure.classify_tail(38, 37) == "slow_fade"
    assert set(measure.TAIL_CLASSES) == {"dies", "slow_fade", "holds"}
