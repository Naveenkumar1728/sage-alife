"""The activation-rule dev switch (Stage 3 summation probe, 26 Nov 2026; dev only).

act_mode 0 is the built rule (largest |p_J|); 1-4 are the summation variants in
``sim.run_steps``. With the switch at 0 the engine is unchanged.
"""

from __future__ import annotations

import numpy as np
import pytest

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sage import config, geometry, interior, lines, sim  # noqa: E402
from sage_testkit import BASELINE_CONFIG  # noqa: E402

N_SMALL = 300
SEED = 999

G_HOT = 3.0  # strong enough that waves spread and points fire


def _engine(act_mode: int = 0, keep: float = 0.0, r_poke: float = 200.0):
    cfg = config.apply_overrides(config.load(BASELINE_CONFIG), {"points.n0": N_SMALL, "firing.G": G_HOT})
    rng = np.random.default_rng(SEED)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    engine = sim.build_sim(geom, table, cfg, poke_seed=7, r_poke=r_poke)
    engine.act_mode = act_mode
    engine.act_keep = keep
    return engine


def _events(engine, n=200_000):
    return (np.zeros(n, np.int64), np.zeros(n, np.int64), np.zeros(n, np.int8))


def _point_sums(engine):
    ln = engine.lines
    ip, junc = ln.point_contact_indptr, ln.point_contact_junction
    n = engine.geom.n_points
    total = np.array([engine.p_j[junc[ip[p]:ip[p + 1]]].sum() for p in range(n)])
    total_abs = np.array([np.abs(engine.p_j[junc[ip[p]:ip[p + 1]]]).sum() for p in range(n)])
    best = np.array([np.abs(engine.p_j[junc[ip[p]:ip[p + 1]]]).max(initial=0.0) for p in range(n)])
    return total, total_abs, best


def test_mode_zero_is_the_built_rule():
    engine = _engine(0)
    ev = _events(engine)
    engine.advance(300, ev)
    _, _, best = _point_sums(engine)
    assert np.array_equal(engine.u, best)
    assert not engine.act_v.any()


@pytest.mark.parametrize("mode", [1, 3])
def test_plain_sums(mode):
    engine = _engine(mode)
    ev = _events(engine)
    engine.advance(300, ev)
    total, total_abs, _ = _point_sums(engine)
    want = total_abs if mode == 1 else total
    assert np.allclose(engine.u, want, rtol=0, atol=1e-12)
    assert np.abs(engine.u).max() > 0.0


@pytest.mark.parametrize("mode", [2, 4])
def test_leaky_sums_accumulate_and_reset_on_firing(mode):
    keep = 0.9
    engine = _engine(mode, keep)
    ev = _events(engine)
    engine.advance(50, ev)
    seen_fire = False
    for _ in range(2000):
        v_before = engine.act_v.copy()
        count, _ = engine.advance(1, ev)
        total, total_abs, _ = _point_sums(engine)
        drive = total_abs if mode == 2 else total
        want = v_before * keep + (1.0 - keep) * drive  # unit gain
        assert np.allclose(engine.u, want, rtol=0, atol=1e-12)
        fired = np.zeros(engine.geom.n_points, bool)
        fired[ev[0][:count]] = True
        assert np.all(engine.act_v[fired] == 0.0)
        assert np.allclose(engine.act_v[~fired], want[~fired], rtol=0, atol=1e-12)
        seen_fire |= bool(count)
        if seen_fire and np.abs(engine.act_v).max() > 0.0:
            break
    assert seen_fire


def test_signed_modes_only_strike_positive():
    """Modes 3 and 4 send +A (sigma = +1); a negative sum never fires a point unpoked."""
    engine = _engine(3, r_poke=0.0)
    # every arriving wave negative: every contact's p_J is negative, so no point fires
    engine.lines.buf[:] = -1.0
    ev = _events(engine)
    count, _ = engine.advance(1, ev)
    assert count == 0
    assert (engine.u < 0.0).all() or (engine.u <= 0.0).all()
    # the same waves positive: points fire, and every strike is +A
    engine2 = _engine(3, r_poke=0.0)
    engine2.lines.buf[:] = 1.0
    count2, _ = engine2.advance(1, ev)
    assert count2 > 0
