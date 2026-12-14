"""The step kernel (CLAUDE.md v2 §4.8, §4.11, §4.15, §9; §13 D2).

The §9 checks covered here: ring-buffer delays exact; ``linear`` mode with loss
on and no pokes never gains energy. Plus the properties those rest on: lossless
junctions really are lossless at alpha = 0, free ends reflect, the step is
deterministic from its seed, and pokes land only in the input region.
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
ENERGY_TOLERANCE = 1e-12  # §9: E[t+1] <= E[t] + 1e-12 * E[0]

_CACHE: dict[tuple, tuple] = {}


def _substrate(**overrides):
    key = tuple(sorted(overrides.items()))
    if key not in _CACHE:
        base = {"points.n0": N_SMALL, "firing.G": 1.0}
        base.update(overrides)
        cfg = config.apply_overrides(config.load(BASELINE_CONFIG), base)
        rng = np.random.default_rng(SEED)
        geom = geometry.build_geometry(cfg, rng)
        inter = interior.build_interior(geom, cfg, rng)
        table = lines.build_lines(geom, inter, cfg)
        _CACHE[key] = (cfg, geom, inter, table)
    cfg, geom, inter, table = _CACHE[key]
    frozen = {"dt": table.dt, "bin_steps": table.bin_steps, "n_ref": table.n_ref}
    return cfg, geom, inter, lines.build_lines(geom, inter, cfg, frozen=frozen)


def _event_buffers(capacity: int):
    return (
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int8),
    )


# --------------------------------------------------------------------------
# Exact ring-buffer delays (§4.6, §9)
# --------------------------------------------------------------------------


def _one_piece_system(delay: int, atten: float):
    """Two free ends joined by one piece. The smallest system the kernel accepts.

    Junction 0 is the free end at one side, junction 1 the other. Line 0 runs
    0 -> 1, line 1 runs 1 -> 0. There are no contacts, so the specialised
    four-line loop covers nothing and the generic loop handles both junctions.
    """
    line_start = np.array([0, delay], dtype=np.int32)
    line_delay = np.array([delay, delay], dtype=np.int32)
    return dict(
        buf=np.zeros(2 * delay),
        line_pos=line_start.copy(),
        line_start=line_start,
        line_stop=line_start + line_delay,
        line_atten=np.array([atten, atten]),
        n_contact_junctions=0,
        j_indptr=np.array([0, 1, 2], dtype=np.int32),
        j_weight_sum=np.ones(2),
        slot_arrive=np.array([1, 0], dtype=np.int32),
        slot_depart=np.array([0, 1], dtype=np.int32),
        slot_weight=np.ones(2),
        b_slot=np.zeros(2),
        p_j=np.zeros(2),
        u=np.zeros(0),
        pc_indptr=np.zeros(1, dtype=np.int32),
        pc_junction=np.zeros(0, dtype=np.int32),
        pi_indptr=np.zeros(1, dtype=np.int32),
        pi_slot=np.zeros(0, dtype=np.int32),
        rest=np.zeros(0, dtype=np.int64),
        u_prev=np.zeros(0),
        poked=np.zeros(0, dtype=np.int8),
        mode=sim.MODE_EXCITABLE,
        theta=np.zeros(0),  # per-point thresholds (§15 D1); this system has no points
        amp=0.0,
        n_ref=0,
        input_points=np.zeros(0, dtype=np.int64),
        lam_step=0.0,
        rng_state=np.array([np.uint64(1)], dtype=np.uint64),
    )


def _step_once(s, events):
    sim.run_steps(
        1, 0, s["buf"], s["line_pos"], s["line_start"], s["line_stop"], s["line_atten"],
        s["n_contact_junctions"], s["j_indptr"], s["j_weight_sum"],
        s["slot_arrive"], s["slot_depart"], s["slot_weight"],
        s["b_slot"], s["p_j"], s["u"], s["pc_indptr"], s["pc_junction"],
        s["pi_indptr"], s["pi_slot"], s["rest"], s["u_prev"], s["poked"],
        s["mode"], s["theta"], s["amp"], s["n_ref"], s["input_points"],
        s["lam_step"], s["rng_state"], *events,
        np.zeros(0), np.zeros((0, 0), dtype=np.int64), np.zeros(0, dtype=np.int32),
        # A6 off (Stage 2a): switch, rate, keep, add, gain, target, floor, ceiling, hits
        False, np.zeros(0), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, np.zeros((0, 2), dtype=np.int64),
        # B1 / B2 off (Stage 2a dev candidates): calming, then tiring
        False, np.zeros(0, dtype=np.int8), np.zeros(0, dtype=np.int64),
        np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64), 0.0, 0.0, np.zeros(0),
        np.zeros((0, 1)), False,
        False, np.zeros(0, dtype=np.int64), np.zeros(0), 0.0, 0.0, np.zeros(0, dtype=np.int64),
        np.zeros(0),  # Stage 3 learning: no thread strengths (B2 off)
        0, 0.0, np.zeros(0),  # activation rule as built (dev switch off)
    )


def test_ring_buffer_delay_is_exact():
    """A pulse takes exactly n steps to traverse a line of delay n (§4.6, §9)."""
    for delay in (1, 2, 3, 7, 40, 257):
        atten = 0.75
        s = _one_piece_system(delay, atten)
        s["buf"][s["line_start"][0]] = 1.0  # arrives at junction 1 on step 0
        events = _event_buffers(1)

        seen = []
        for _ in range(2 * delay + 2):
            _step_once(s, events)
            seen.append(float(s["p_j"][0]))

        arrivals = [i for i, value in enumerate(seen) if abs(value) > 1e-15]
        assert arrivals, f"delay {delay}: the pulse never came back"
        assert arrivals[0] == delay, (
            f"delay {delay}: the pulse returned at step {arrivals[0]}, expected {delay}"
        )
        assert abs(seen[delay] - 2.0 * atten) < 1e-12


def test_a_free_end_reflects_through_the_kernel():
    """§4.7: one line, b = a, so a pulse bounces for ever without loss."""
    delay = 5
    s = _one_piece_system(delay, 1.0)
    s["buf"][s["line_start"][0]] = 1.0
    events = _event_buffers(1)

    peaks = []
    for _ in range(4 * delay):
        _step_once(s, events)
        peaks.append(max(abs(float(s["p_j"][0])), abs(float(s["p_j"][1]))))

    assert all(abs(p - 2.0) < 1e-12 or p < 1e-15 for p in peaks)
    assert sum(1 for p in peaks if p > 1e-15) >= 3


# --------------------------------------------------------------------------
# Energy (§4.9, §9)
# --------------------------------------------------------------------------


def test_linear_mode_with_loss_and_no_pokes_never_gains_energy():
    """§9: E[t+1] <= E[t] + 1e-12 * E[0]."""
    cfg, geom, _, table = _substrate(**{"firing.mode": "linear"})
    table.buf[:] = np.random.default_rng(3).normal(size=table.buf.shape[0])
    engine = sim.build_sim(geom, table, cfg, poke_seed=1, r_poke=0.0)

    events = _event_buffers(geom.n_points * 2)
    e0 = engine.energy()
    assert e0 > 0.0
    previous = e0
    for _ in range(60):
        engine.advance(1, events)
        now = engine.energy()
        assert now <= previous + ENERGY_TOLERANCE * e0, f"energy rose {previous!r} -> {now!r}"
        previous = now
    assert previous < e0


def test_lossless_junctions_conserve_energy_through_the_kernel():
    """alpha = 0 and no injection is lossless, collapse included (§13 D2)."""
    cfg, geom, _, table = _substrate(**{"firing.mode": "linear", "signal.alpha": 0.0})
    table.buf[:] = np.random.default_rng(4).normal(size=table.buf.shape[0])
    engine = sim.build_sim(geom, table, cfg, poke_seed=1, r_poke=0.0)

    events = _event_buffers(geom.n_points * 2)
    e0 = engine.energy()
    engine.advance(50, events)
    assert abs(engine.energy() - e0) / e0 < 1e-10


def test_an_empty_substrate_stays_empty_without_pokes():
    cfg, geom, _, table = _substrate()
    engine = sim.build_sim(geom, table, cfg, poke_seed=1, r_poke=0.0)
    events = _event_buffers(geom.n_points * 2)
    n_events, blocked = engine.advance(20, events)
    assert n_events == 0 and blocked == 0 and engine.energy() == 0.0


# --------------------------------------------------------------------------
# Pokes and firing (§4.8, §4.11)
# --------------------------------------------------------------------------


def test_pokes_land_only_in_the_input_region():
    cfg, geom, _, table = _substrate()
    engine = sim.build_sim(geom, table, cfg, poke_seed=17)
    region = geom.region_names.index(config.require(cfg, "input.region"))

    events = _event_buffers(geom.n_points * 4)
    n_events, _ = engine.advance(table.bin_steps * 30, events)
    assert n_events > 0
    poked_points = events[0][:n_events][events[2][:n_events] == 1]
    assert poked_points.size > 0
    assert np.all(geom.region_id[poked_points] == region)


def test_poke_rate_is_close_to_r_poke():
    """§4.11: a Poisson process of rate r_poke per time unit."""
    cfg, geom, _, table = _substrate()
    r_poke = 20.0
    engine = sim.build_sim(geom, table, cfg, poke_seed=23, r_poke=r_poke)

    n_steps = 40000
    events = _event_buffers(geom.n_points * 4)
    total = 0
    remaining = n_steps
    while remaining > 0:
        chunk = min(remaining, table.bin_steps * 5)
        n_events, blocked = engine.advance(chunk, events)
        total += int(np.sum(events[2][:n_events] == 1)) + blocked
        remaining -= chunk

    expected = r_poke * n_steps * table.dt
    assert abs(total - expected) < 5.0 * np.sqrt(expected), (
        f"{total} pokes in {n_steps} steps, expected about {expected:.1f}"
    )


def test_a_point_never_fires_twice_inside_its_rest_period():
    """§4.8."""
    cfg, geom, _, table = _substrate()
    engine = sim.build_sim(geom, table, cfg, poke_seed=31)
    assert engine.n_ref > 0

    events = _event_buffers(geom.n_points * 4)
    n_events, _ = engine.advance(table.bin_steps * 20, events)
    assert n_events > 0

    last: dict[int, int] = {}
    for k in range(n_events):
        point, step = int(events[0][k]), int(events[1][k])
        if point in last:
            assert step - last[point] > engine.n_ref
        last[point] = step


def test_firing_puts_energy_into_the_substrate():
    cfg, geom, _, table = _substrate(**{"firing.G": 3.0})
    engine = sim.build_sim(geom, table, cfg, poke_seed=41)
    events = _event_buffers(geom.n_points * 4)
    n_events, _ = engine.advance(table.bin_steps * 5, events)
    assert n_events > 0 and engine.energy() > 0.0


def test_the_kernel_is_deterministic_from_its_seed():
    """§1 rule 6. Two identical runs must agree bit for bit."""
    results = []
    for _ in range(2):
        cfg, geom, _, table = _substrate()
        engine = sim.build_sim(geom, table, cfg, poke_seed=57)
        events = _event_buffers(geom.n_points * 4)
        n_events, blocked = engine.advance(table.bin_steps * 5, events)
        results.append(
            (n_events, blocked, events[0][:n_events].copy(), events[1][:n_events].copy(),
             table.buf.copy(), int(engine.rng_state[0]))
        )
    a, b = results
    assert a[0] == b[0] and a[1] == b[1]
    assert np.array_equal(a[2], b[2]) and np.array_equal(a[3], b[3])
    assert np.array_equal(a[4], b[4]), "ring buffers must match bit for bit"
    assert a[5] == b[5]


def test_different_poke_seeds_give_different_runs():
    cfg, geom, _, table_a = _substrate()
    _, _, _, table_b = _substrate()
    events_a = _event_buffers(geom.n_points * 4)
    events_b = _event_buffers(geom.n_points * 4)
    n_a, _ = sim.build_sim(geom, table_a, cfg, poke_seed=1).advance(
        table_a.bin_steps * 10, events_a
    )
    n_b, _ = sim.build_sim(geom, table_b, cfg, poke_seed=2).advance(
        table_b.bin_steps * 10, events_b
    )
    assert not (n_a == n_b and np.array_equal(events_a[1][:n_a], events_b[1][:n_b]))


def test_linear_mode_injects_nothing_beyond_pokes():
    """§4.8: the control."""
    cfg, geom, _, table = _substrate(**{"firing.mode": "linear"})
    table.buf[:] = np.random.default_rng(9).normal(size=table.buf.shape[0])
    engine = sim.build_sim(geom, table, cfg, poke_seed=5, r_poke=0.0)
    events = _event_buffers(geom.n_points * 4)

    e0 = engine.energy()
    n_events, _ = engine.advance(table.bin_steps * 3, events)
    assert engine.energy() <= e0 + ENERGY_TOLERANCE * e0
    if n_events:
        assert np.all(events[2][:n_events] == 0)


# --------------------------------------------------------------------------
# §14 F1: linear-mode pokes, and the control by exact scaling
# --------------------------------------------------------------------------

F1_GAINS = (2.0, 3.5, 6.0)
F1_BINS = 300


def _linear_run(gain, *, scaled_gains=(), bins=F1_BINS, poke_seed=77, r_poke=20.0):
    cfg, geom, _, table = _substrate(**{"firing.mode": "linear", "firing.G": gain})
    engine = sim.build_sim(geom, table, cfg, poke_seed=poke_seed, r_poke=r_poke,
                           scaled_gains=scaled_gains)
    capacity = geom.n_points * 4 * max(1, len(scaled_gains))
    arrays = list(_event_buffers(capacity))
    if scaled_gains:
        arrays.append(np.zeros(capacity, dtype=np.int32))
    rows = []
    blocked_total = 0
    for _ in range(bins):
        n_events, blocked = engine.advance(table.bin_steps, tuple(arrays))
        blocked_total += blocked
        rows.append(np.stack([a[:n_events].astype(np.int64) for a in arrays], axis=1))
    return engine, np.concatenate(rows), blocked_total


def test_linear_pokes_are_never_blocked_and_set_the_rest_counter():
    """§14 F1(a), §14.1 (OQ-50)."""
    engine, events, blocked = _linear_run(6.0, r_poke=200.0)
    assert blocked == 0, "a linear-mode poke is never blocked"
    poked = events[events[:, 2] == 1]
    threshold = events[events[:, 2] == 0]
    assert poked.shape[0] > 0 and threshold.shape[0] > 0

    # Pokes land on resting points too: some poke follows another event at the same
    # point by no more than n_ref steps. Under the old rule that poke was blocked.
    # Threshold events never do: every event, poke included, sets the counter.
    last: dict[int, int] = {}
    poke_inside_rest = 0
    for point, step, was_poked in events:
        if int(point) in last and step - last[int(point)] <= engine.n_ref:
            assert was_poked == 1, (
                f"a threshold event at point {point} came {step - last[int(point)]} steps "
                f"after the previous event there; the event-rest counter is {engine.n_ref}"
            )
            poke_inside_rest += 1
        last[int(point)] = int(step)
    assert poke_inside_rest > 0, "no poke landed on a resting point; nothing was tested"

    # The poke count is the Poisson draw, untouched by the state of the substrate.
    _, calm, _ = _linear_run(0.5, r_poke=200.0)
    assert np.array_equal(calm[calm[:, 2] == 1][:, :2], poked[:, :2]), (
        "the poke schedule must not depend on G"
    )


def test_scaled_linear_run_matches_direct_runs_exactly():
    """§14 F1(c): one linear run at G = 1 gives every G; event trains must be identical."""
    scaled_engine, scaled, blocked = _linear_run(1.0, scaled_gains=F1_GAINS)
    assert blocked == 0
    with_threshold_events = 0
    for index, gain in enumerate(F1_GAINS):
        direct_engine, direct, _ = _linear_run(gain)
        mine = scaled[scaled[:, 3] == index][:, :3]
        assert mine.shape == direct.shape, (
            f"G={gain}: scaled run has {mine.shape[0]} events, direct run {direct.shape[0]}"
        )
        assert np.array_equal(mine, direct), f"G={gain}: event trains differ"
        with_threshold_events += int(np.any(direct[:, 2] == 0))

        # Stored energy scales as G^2 (up to rounding; the waves scale as G).
        ratio = direct_engine.energy() / scaled_engine.energy()
        assert abs(ratio / gain**2 - 1.0) < 1e-9, (gain, ratio)
    assert with_threshold_events >= 2, (
        "too few G values produced threshold events for the comparison to mean much"
    )


def test_the_scaled_run_is_refused_outside_linear_mode_at_g_1():
    from sage_testkit import assert_raises

    cfg, geom, _, table = _substrate(**{"firing.mode": "linear", "firing.G": 2.0})
    exc = assert_raises(sim.SimError, sim.build_sim, geom, table, cfg, poke_seed=1,
                        scaled_gains=(2.0,))
    assert "G = 1" in str(exc)
    cfg, geom, _, table = _substrate()
    exc = assert_raises(sim.SimError, sim.build_sim, geom, table, cfg, poke_seed=1,
                        scaled_gains=(2.0,))
    assert "linear" in str(exc)


# --------------------------------------------------------------------------
# §13 D2: the tail collapse
# --------------------------------------------------------------------------


def test_the_collapse_removes_line_ends_without_changing_the_physics():
    """§13 D2: report the numerical difference against the uncollapsed version."""
    cfg, geom, inter, _ = _substrate()
    report = lines.compare_collapse(geom, inter, cfg)

    assert report["lines_collapsed"] < report["lines_uncollapsed"]
    assert report["junctions_collapsed"] < report["junctions_uncollapsed"]
    assert report["line_end_reduction"] > 0.15, report["line_end_reduction"]

    # Exact where it matters: every wave arrives at the same step with the same
    # amplitude, so the event trains agree exactly.
    assert report["identical_event_train"], (
        "the collapse must not change a single firing event"
    )
    assert report["events_uncollapsed_count"] > 0, "nothing fired, so nothing was compared"

    # The one quantity that moves is the 4.12 stored-energy diagnostic, because a
    # stub charges the whole round trip's loss on the outward write. Small, and
    # bounded well below one factor of exp(-alpha * L).
    assert report["relative_energy_difference"] < 0.05, (
        f"stored energy moved by {report['relative_energy_difference']:.3e}, "
        f"more than the tail-loss bookkeeping can explain"
    )
