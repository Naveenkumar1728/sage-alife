"""Stage 2a, 30 Oct second night (STAGE2_SPEC.md §11; OQ-92): the twin-run test.

* ``stage2a_twins.run_counts`` with a burst: the burst's pokes are added at the first
  step only, on top of the scheduled pokes; no random stream moves; a burst of size 0
  is bitwise the control; poke flags are clear afterwards; flags left set are refused.
* ``burst_points``: distinct input points, deterministic, nested in size, never larger
  than the input region.
* ``quiet_starts`` / ``difference``: the Stage 1 tail rule applied to the difference
  between twins (the same onset as ``measure.network_quiet``), the classes, reach,
  regions, extra firings, the decorrelated reference.
* ``background``: level, fraction of ceiling, evenness over points and regions.

The night script itself is smoke-run at tiny lengths (SAGE_RESP_SMOKE=1).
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

from sage import measure, snapshot  # noqa: E402
from sage_testkit import assert_raises  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import stage2a_twins as tw  # noqa: E402
import test_homeostasis as a6  # noqa: E402
import test_mechanisms as mech  # noqa: E402

B2_A6 = dict(mech.TIRING_TEST, **a6.A6_TEST, **{"firing.G": 2.5})
CHUNK = 10


def _engine():
    return mech._engine(mech._cfg(**B2_A6))


def _stop(folder, bins=30):
    engine = _engine()
    ev = fz.events(engine.geom.n_points, CHUNK)
    fz.advance_bins(engine, bins, ev, np.zeros(bins, np.int64), None, 0, CHUNK)
    path = Path(folder) / "stop.npz"
    snapshot.save_snapshot(path, engine)
    return path


def _from(path):
    engine = _engine()
    snapshot.load_snapshot(path, engine)
    return engine


def _same_state(a, b):
    return (np.array_equal(a.lines.buf.view(np.uint64), b.lines.buf.view(np.uint64))
            and np.array_equal(a.rest, b.rest) and np.array_equal(a.rng_state, b.rng_state)
            and np.array_equal(a.theta_now.view(np.uint64), b.theta_now.view(np.uint64))
            and np.array_equal(a.tire_r, b.tire_r))


def test_a_burst_of_nothing_is_the_control_bitwise():
    with tempfile.TemporaryDirectory() as d:
        path = _stop(d)
        c, t = _from(path), _from(path)
        a1, p1, n1 = tw.run_counts(c, 40, CHUNK)
        a2, p2, n2 = tw.run_counts(t, 40, CHUNK, burst=np.array([], np.int64))
        assert np.array_equal(a1, a2) and np.array_equal(p1, p2) and np.array_equal(n1, n2)
        assert _same_state(c, t)
        assert a1.sum() > 0 and n1.sum() == a1.sum()


def test_a_burst_adds_exactly_its_pokes_at_the_first_step_and_moves_no_random_stream():
    with tempfile.TemporaryDirectory() as d:
        path = _stop(d)
        c, t = _from(path), _from(path)
        free = t.input_points[t.rest[t.input_points] == 0]
        resting = t.input_points[t.rest[t.input_points] > 0]
        burst = np.concatenate([free[:4], resting[:1]])
        n = c.geom.n_points
        ev_c, ev_t = fz.events(n, CHUNK), fz.events(n, CHUNK)
        step0 = c.step
        kc, _ = c.advance(1, ev_c)
        t.poked[burst] = 1
        kt, _ = t.advance(1, ev_t)
        assert np.array_equal(c.rng_state, t.rng_state)  # the scheduled pokes were the same draws
        poked_c = set(ev_c[0][:kc][ev_c[2][:kc] == 1].tolist())
        poked_t = set(ev_t[0][:kt][ev_t[2][:kt] == 1].tolist())
        assert set(ev_c[1][:kc].tolist()) <= {step0}
        # the burst's free points fire as poked events; a resting one is blocked
        assert poked_t == poked_c | set(free[:4].tolist())
        assert not t.poked.any() and not c.poked.any()  # the kernel cleared every flag
        # afterwards every random draw stays the same
        a1, _, _ = tw.run_counts(c, 30, CHUNK)
        a2, _, _ = tw.run_counts(t, 30, CHUNK)
        assert np.array_equal(c.rng_state, t.rng_state)


def test_run_counts_counts_every_firing_and_refuses_flags_left_set():
    with tempfile.TemporaryDirectory() as d:
        path = _stop(d)
        e = _from(path)
        ref = _from(path)
        free = e.input_points[e.rest[e.input_points] == 0][:3]
        act, pk, cnt = tw.run_counts(e, 25, CHUNK, burst=free)
        assert np.array_equal(cnt.sum(axis=1), act) and cnt.dtype == np.int16
        assert pk[0] >= 1 and (pk <= act).all()
        ev = fz.events(ref.geom.n_points, CHUNK)
        ref.poked[free] = 1
        a2 = np.zeros(25, np.int64)
        fz.advance_bins(ref, 25, ev, a2, None, 0, CHUNK)  # the same run, counted the old way
        assert np.array_equal(a2, act)
        e.poked[0] = 1
        assert_raises(RuntimeError, tw.run_counts, e, 5, CHUNK, burst=[1])


def test_burst_points_are_distinct_deterministic_and_nested():
    inp = np.arange(100, 348)
    a = tw.burst_points(inp, 25, (1, 2, 3))
    assert len(set(a.tolist())) == 25 and set(a.tolist()) <= set(inp.tolist())
    assert np.array_equal(a, tw.burst_points(inp, 25, (1, 2, 3)))
    assert np.array_equal(tw.burst_points(inp, 5, (1, 2, 3)), a[:5])
    assert not np.array_equal(tw.burst_points(inp, 25, (1, 2, 4)), a)
    assert_raises(ValueError, tw.burst_points, inp, 249, 0)


def test_quiet_starts_give_the_network_quiet_onset():
    rng = np.random.default_rng(5)
    for density in (0.002, 0.01, 0.05):
        mask = rng.random((300, 400)) < density
        mask[:60] |= rng.random((60, 400)) < 0.2  # busy start, then quieter
        q = tw.quiet_starts(mask, 10, 0.01 * 400)
        b, p = np.nonzero(mask)
        ref = measure.network_quiet(p, b, 300, 400, window=10, max_fraction=0.01)
        assert (int(np.argmax(q)) if q.any() else None) == ref["onset_bins"]
        assert int(q.sum()) == ref["quiet_stretches"]


def _diff(control, twin, region=None, names=("a", "b")):
    n = control.shape[1]
    region = np.zeros(n, np.int64) if region is None else region
    return tw.difference(control, twin, region, names, window=10, max_fraction=0.01, fast_bins=40,
                         marks=(10, 40, 200))


def test_difference_classes_reach_and_extra_firings():
    n, bins = 200, 200
    rng = np.random.default_rng(1)
    control = (rng.random((bins, n)) < 0.05).astype(np.int16)
    # dies: 4 points differ at bins 0 and 3. 1% of 200 points is 2, so the stretch
    # starting at bin 0, 1, 2 or 3 holds 3-4 differing points (not quiet); bin 4 is quiet.
    t2 = control.copy()
    t2[0, 7] += 1
    t2[3, 8] += 1
    t2[3, 9] += 1
    t2[3, 10] += 1
    r2 = _diff(control, t2)
    assert r2["gone_at_bin"] == 4 and r2["class"] == "dies" and r2["fully_gone_from_bin"] == 4
    assert r2["share_of_points_reached"] == 4 / n
    assert r2["extra_firings_by_bin"] == {"10": 4, "40": 4, "200": 4}
    assert r2["peak_points_firing_differently"] == 3 and r2["peak_bin"] == 3
    # slow fade: 5 points differ every bin up to bin 99, then nothing
    t3 = control.copy()
    t3[:100, :5] += 1
    r3 = _diff(control, t3)
    assert r3["class"] == "slow_fade" and r3["gone_at_bin"] == 100 and r3["fully_gone_from_bin"] == 100
    assert r3["extra_firings_by_bin"]["40"] == 200
    # runaway: never quiet
    t4 = (rng.random((bins, n)) < 0.05).astype(np.int16)
    r4 = _diff(control, t4)
    assert r4["class"] == "runaway" and r4["gone_at_bin"] is None and r4["fully_gone_from_bin"] is None
    # an unrelated twin sits near the decorrelated level
    assert 0.8 < r4["late_over_decorrelated"] < 1.25
    # gone, then back: not fully gone
    t5 = control.copy()
    t5[150:160, :5] += 1
    r5 = _diff(control, t5)
    # OQ-94 (2 Nov): gone means quiet from some bin to the end, not the first quiet stretch
    assert r5["first_quiet_bin"] == 0 and r5["gone_at_bin"] == 160 and r5["fully_gone_from_bin"] == 160
    assert r5["class"] == "slow_fade"
    # a difference that starts small and then grows is never gone (it used to read "dies at 0")
    t6 = control.copy()
    t6[5, 0] += 1
    t6[20:, :10] += 1
    r6 = _diff(control, t6)
    assert r6["first_quiet_bin"] == 0 and r6["gone_at_bin"] is None and r6["class"] == "runaway"
    assert _diff(control, control)["share_of_points_reached"] == 0.0


def test_difference_by_region_and_time_to_reach():
    n, bins = 100, 60
    control = np.zeros((bins, n), np.int16)
    t = control.copy()
    region = np.repeat([0, 1], 50)
    for p in range(60):
        t[p if p < bins else bins - 1, p] = 1  # point p first differs at bin p
    r = _diff(control, t, region, ("a", "b"))
    assert r["regions"]["a"]["share_reached"] == 1.0 and r["regions"]["b"]["share_reached"] == 0.2
    assert r["regions"]["a"]["median_first_bin"] == 24.5
    assert r["regions"]["b"]["median_first_bin"] == 54.5
    assert r["bin_half_the_points_reached"] == 49
    assert r["share_reached_by_bin"]["10"] == 0.1 and r["share_reached_by_bin"]["40"] == 0.4
    assert r["series"]["cum_reached"][-1] == 60


def test_background_level_and_evenness():
    bins, n = 100, 40
    counts = np.zeros((bins, n), np.int16)
    counts[:, :20] = 1  # region 0 fires every bin, region 1 never
    region = np.repeat([0, 1], 20)
    act = counts.sum(axis=1)
    b = tw.background(act, counts, region, ("a", "b"), bin_steps=28, n_ref=6)
    assert b["mean_firings_per_bin"] == 20 and b["firing_fraction_per_bin"] == 0.5
    assert b["ceiling_firings_per_point_per_bin"] == 4.0 and b["fraction_of_ceiling"] == 0.125
    assert b["share_of_points_silent"] == 0.5 and b["share_from_busiest_10pct"] == 0.2
    assert b["region_rate_per_point_per_bin"] == {"a": 1.0, "b": 0.0}
    assert b["region_rate_max_over_min"] is None
    assert abs(b["per_point_gini"] - 0.5) < 1e-12
    even = tw.background(np.full(bins, n), np.ones((bins, n), np.int16), region, ("a", "b"), 28, 6)
    assert even["per_point_cv"] == 0.0 and even["per_point_gini"] == 0.0
    assert even["region_rate_max_over_min"] == 1.0 and even["region_rate_cv"] == 0.0


# --------------------------------------------------------------------------
# many bursts (OQ-94, 2 Nov 2026)
# --------------------------------------------------------------------------


def test_burst_train_matches_separate_twin_runs_and_checks_itself():
    with tempfile.TemporaryDirectory() as d:
        path = _stop(d)
        probe = _from(path)
        free = probe.input_points[probe.rest[probe.input_points] == 0]
        moments, length = [0, 7, 15], 12
        bursts = [{1: free[i:i + 1], 3: free[i:i + 3]} for i in range(3)]
        out = tw.burst_train(_engine, path, moments=moments, length=length, bursts=bursts,
                             chunk=CHUNK, tmp=Path(d) / "tmp")
        assert out["zero_branch_matches_control"] is True
        assert list((Path(d) / "tmp").iterdir()) == []  # every state copy removed
        # the control is the plain run carried on from the stop
        ref = _from(path)
        a_ref, p_ref, c_ref = tw.run_counts(ref, moments[-1] + length, CHUNK)
        assert np.array_equal(out["control_activity"], a_ref) and np.array_equal(out["control_poked"], p_ref)
        # each branch equals a twin started by hand at that moment
        for k, t0 in enumerate(moments):
            for s in (1, 3):
                e = _from(path)
                if t0:
                    tw.run_counts(e, t0, CHUNK)
                a, p, c = tw.run_counts(e, length, CHUNK, burst=bursts[k][s])
                dd = c.astype(np.int32) - c_ref[t0:t0 + length].astype(np.int32)
                r = out["sizes"][s]
                assert np.array_equal(r["signed"][k], dd.sum(axis=1))
                assert np.array_equal(r["n_diff"][k], (dd != 0).sum(axis=1))
                assert r["extra_poked_bin0"][k] == p[0] - p_ref[t0]
                assert r["reached"][k] == float((dd != 0).any(axis=0).mean())
        assert out["sizes"][3]["extra_poked_bin0"].max() >= 1
        assert_raises(ValueError, tw.burst_train, _engine, path, moments=[5, 2], length=4,
                      bursts=bursts, chunk=CHUNK, tmp=Path(d) / "tmp")


def test_burst_train_by_region_changes_nothing_else_and_sums_to_the_network():
    """OQ-99: per-region recording; the network-wide results are bitwise unchanged."""
    with tempfile.TemporaryDirectory() as d:
        path = _stop(d)
        probe = _from(path)
        free = probe.input_points[probe.rest[probe.input_points] == 0]
        region = probe.geom.region_id
        moments, length = [0, 7, 15], 12
        bursts = [{1: free[i:i + 1], 3: free[i:i + 3]} for i in range(3)]
        kw = dict(moments=moments, length=length, bursts=bursts, chunk=CHUNK)
        plain = tw.burst_train(_engine, path, tmp=Path(d) / "a", **kw)
        byreg = tw.burst_train(_engine, path, tmp=Path(d) / "b", region_id=region, **kw)
        assert "control_region" not in plain and "region_signed" not in plain["sizes"][1]
        assert np.array_equal(plain["control_activity"], byreg["control_activity"])
        assert np.array_equal(plain["control_poked"], byreg["control_poked"])
        for s in (1, 3):
            for key in ("signed", "n_diff", "extra_poked_bin0", "reached", "half_bin"):
                assert np.array_equal(plain["sizes"][s][key], byreg["sizes"][s][key]), (s, key)
            rs = byreg["sizes"][s]["region_signed"]
            assert rs.shape == (len(moments), length, int(region.max()) + 1)
            assert np.array_equal(rs.sum(axis=2), byreg["sizes"][s]["signed"])
        # the control per region is the hand count over the same bins
        ref = _from(path)
        _, _, c = tw.run_counts(ref, moments[-1] + length, CHUNK)
        for r in range(int(region.max()) + 1):
            assert np.array_equal(byreg["control_region"][:, r], c[:, region == r].sum(axis=1))
        assert np.array_equal(byreg["control_region"].sum(axis=1), byreg["control_activity"])
        # a burst's extra firing shows in some region, and the input region is where it starts
        rs3 = byreg["sizes"][3]["region_signed"]
        inp = probe.geom.region_names.index("input")
        assert (rs3[:, 0, inp] >= 1).all()
        assert_raises(ValueError, tw.burst_train, _engine, path, tmp=Path(d) / "c",
                      region_id=region[:-1], **kw)


def test_window_sums_and_gone_for_good():
    s = np.arange(24).reshape(2, 12)
    assert np.array_equal(tw.window_sums(s, 5), [[10, 35], [70, 95]])
    assert tw.gone_for_good([False, True, False, True, True]) == 3
    assert tw.gone_for_good([True, True]) == 0
    assert tw.gone_for_good([True, False]) is None
    assert tw.gone_for_good([]) is None


def test_burst_interval_and_background_band():
    rng = np.random.default_rng(3)
    k, bins = 200, 100
    # a response of +20 per bin in bins 0-9 on top of noise; nothing after
    noise = rng.normal(0, 5, (k, bins))
    resp = noise.copy()
    resp[:, :10] += 20
    w = tw.window_sums(resp, 10)
    mean, lo, hi = tw.burst_interval(w)
    inside = (lo <= 0) & (0 <= hi)
    assert not inside[0] and inside[1:].sum() >= 8
    assert abs(mean[0] - 200) < 10
    # the band from shuffled background segments is centred on 0 and narrows with more segments
    seg = rng.poisson(50, (k, bins))
    lo2, hi2 = tw.background_band(seg, 10, 300, 1)
    assert (lo2 < 0).all() and (hi2 > 0).all()
    # its width matches the spread of an average of k independent differences
    expected = 2 * 1.97 * np.sqrt(2 * 50 * 10 / k)
    assert 0.9 * expected < (hi2 - lo2).mean() < 1.1 * expected
    assert np.allclose(lo2, -hi2)
    # and it matches the spread of averages of k truly independent differences
    sims = np.array([(rng.poisson(50, (k, 10)).sum(axis=1) - rng.poisson(50, (k, 10)).sum(axis=1)).mean()
                     for _ in range(2000)])
    assert 0.9 < np.percentile(sims, 97.5) / hi2.mean() < 1.1
    lo3, hi3 = tw.background_band(seg[:20], 10, 300, 1)
    assert (hi3 - lo3).mean() > 2 * (hi2 - lo2).mean()
    # deterministic for one seed
    assert np.array_equal(tw.background_band(seg, 10, 50, 7)[0], tw.background_band(seg, 10, 50, 7)[0])
    assert_raises(ValueError, tw.background_band, seg[:1], 10, 5, 0)
