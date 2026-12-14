"""The per-point type hook (CLAUDE.md §13.1).

"Hook only, no behaviour change: add a per-point type field (all points
excitatory, value unused in Stage 1), stored in snapshots and exports, so
inhibitory points can be added later without restructuring. Add a test that it
has no effect on any result."

The strongest form of "no effect" is the one tested here: scribble arbitrary
values over the field and check that every recorded number is bit-for-bit what
it was. If any rule ever starts reading the field, this test fails immediately.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, geometry, interior, lines, sim  # noqa: E402
from sage_testkit import BASELINE_CONFIG  # noqa: E402

N_SMALL = 300
SEED = 999


def _build(scramble: bool):
    cfg = config.apply_overrides(
        config.load(BASELINE_CONFIG), {"points.n0": N_SMALL, "firing.G": 2.0}
    )
    rng = np.random.default_rng(SEED)
    geom = geometry.build_geometry(cfg, rng)
    if scramble:
        # Arbitrary values no rule may read.
        geom.point_type[:] = np.random.default_rng(1).integers(
            -128, 127, size=geom.n_points
        ).astype(geom.point_type.dtype)
    inter = interior.build_interior(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    engine = sim.build_sim(geom, table, cfg, poke_seed=7)
    events = (
        np.zeros(geom.n_points * 4, dtype=np.int64),
        np.zeros(geom.n_points * 4, dtype=np.int64),
        np.zeros(geom.n_points * 4, dtype=np.int8),
    )
    n_events, blocked = engine.advance(table.bin_steps * 6, events)
    return {
        "n_events": n_events,
        "blocked": blocked,
        "points": events[0][:n_events].copy(),
        "steps": events[1][:n_events].copy(),
        "poked": events[2][:n_events].copy(),
        "buf": table.buf.copy(),
        "energy": engine.energy(),
        "rng": int(engine.rng_state[0]),
    }


def test_every_point_has_a_type_and_it_is_excitatory():
    cfg = config.apply_overrides(config.load(BASELINE_CONFIG), {"points.n0": 200})
    geom = geometry.build_geometry(cfg, np.random.default_rng(1))
    assert geom.point_type.shape == (geom.n_points,)
    assert geom.point_type.dtype == geometry.POINT_TYPE_DTYPE
    assert np.all(geom.point_type == geometry.POINT_TYPE_EXCITATORY)
    assert geom.stats["point_type"] == "excitatory"
    assert geom.stats["point_type_counts"]["excitatory"] == geom.n_points


def test_the_type_field_has_no_effect_on_any_result():
    """§13.1: the value is unused in Stage 1."""
    plain = _build(scramble=False)
    scrambled = _build(scramble=True)

    assert plain["n_events"] == scrambled["n_events"]
    assert plain["blocked"] == scrambled["blocked"]
    assert np.array_equal(plain["points"], scrambled["points"])
    assert np.array_equal(plain["steps"], scrambled["steps"])
    assert np.array_equal(plain["poked"], scrambled["poked"])
    assert np.array_equal(plain["buf"], scrambled["buf"]), (
        "the ring buffers must be bit-for-bit identical"
    )
    assert plain["energy"] == scrambled["energy"]
    assert plain["rng"] == scrambled["rng"]
    assert plain["n_events"] > 0, "nothing happened, so nothing was really compared"


def test_only_excitatory_is_accepted_in_stage_1():
    cfg = config.load(BASELINE_CONFIG)
    assert config.require(cfg, "points.default_type") == "excitatory"
    assert set(geometry.POINT_TYPES) == {"excitatory"}
