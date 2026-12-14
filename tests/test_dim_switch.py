# Stage 3: in development, no results claimed.
"""The whole-body dim dev switch (Stage 3 'room goes quiet' probe, 6 Dec 2026; dev only).

dim_raise adds dim_raise x theta_i to every point's firing threshold. At 0 the engine is
unchanged, bit for bit.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sage import config, geometry, interior, lines, sim  # noqa: E402
from sage_testkit import BASELINE_CONFIG  # noqa: E402

N_SMALL = 300
SEED = 999
G_HOT = 3.0


def _engine(r_poke: float = 200.0):
    cfg = config.apply_overrides(config.load(BASELINE_CONFIG), {"points.n0": N_SMALL, "firing.G": G_HOT})
    rng = np.random.default_rng(SEED)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    return sim.build_sim(geom, table, cfg, poke_seed=7, r_poke=r_poke)


def _events(n=200_000):
    return (np.zeros(n, np.int64), np.zeros(n, np.int64), np.zeros(n, np.int8))


def _run(engine, n):
    ev = _events()
    k, _ = engine.advance(n, ev)
    return ev[0][:k].copy(), ev[1][:k].copy(), ev[2][:k].copy()


def test_default_is_off():
    assert _engine().dim_raise == 0.0


def test_zero_dim_is_bit_identical():
    a, b = _engine(), _engine()
    b.dim_raise = 0.0
    ra, rb = _run(a, 400), _run(b, 400)
    for x, y in zip(ra, rb):
        assert np.array_equal(x, y)
    assert np.array_equal(a.lines.buf, b.lines.buf)


def test_dim_cuts_unpoked_firing_but_not_pokes():
    off, on = _engine(), _engine()
    on.dim_raise = 1.0
    ro, rn = _run(off, 600), _run(on, 600)
    unpoked_off = int((ro[2] == 0).sum())
    unpoked_on = int((rn[2] == 0).sum())
    assert unpoked_off > 0
    assert unpoked_on < unpoked_off
    assert int((rn[2] == 1).sum()) > 0          # pokes still fire (a poke ignores the threshold)


def test_dim_matches_a_raised_threshold():
    """With A6 and calming off, dim d is the same as thresholds x (1 + d)."""
    d = 0.5
    a, b = _engine(), _engine()
    a.dim_raise = d
    b.point_theta[:] = b.point_theta * (1.0 + d)
    ra, rb = _run(a, 400), _run(b, 400)
    for x, y in zip(ra, rb):
        assert np.array_equal(x, y)

