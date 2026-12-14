# Stage 3: in development, no results claimed.
"""Stage 3 dev build (STAGE3_SPEC_DRAFT.md §3.20-§3.24; dev only, never counts).

* the mirrored layout: exact mirror images, equal partner regions, even N0;
* the world's decided numbers (track with no ends, food 3 steps, linear smell up to 20 at
  1 step, time limit 10 windows, sides in blocks of 10) and its rules (eating, vanishing);
* energy: only eating adds, all at once; pokes and smell add none; hunger from the set-point;
* the kernel's own pokes are off, and a poke raised by the world fires the point;
* per-region recording sums to all firing; a resumed drive equals an uninterrupted one;
* (19 Nov, second message) the tank holds at most 3; damage kills random living points in the
  bottom 20% of the reserve, faster the deeper, and a dead point never fires again while its
  junctions keep scattering; the damage rate matches its stated principle; a damaged life
  resumes bit for bit; credit "action": a thread's push is what its strikes fed the winning
  output minus the losing one (from the layout's reach), zero on a tie, and the
  opposite move gives the opposite push;
* (19 Nov, later) learning, path valence: off changes nothing (bit for bit); a thread's
  strength scales its strikes on top of B2; the trace counts only activity above the
  thread's own average and fades with its time constant; changes are signal x trace x rate
  and stay inside the bounds; a resumed learning life equals an unbroken one;
* (19 Nov) the move rule without a threshold; death at zero ends the life; the signal's
  average starts at the given resting drain; watch-only frames change nothing, decode to the
  firing actually recorded, and survive a resume unchanged.
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

import numpy as np
import pytest

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, geometry  # noqa: E402
from sage import stage3 as s3  # noqa: E402

REPO = _HERE.parent


@pytest.fixture(scope="module")
def cfg():
    return s3.stage3_config(config.load(REPO / "configs" / "baseline.toml"))


@pytest.fixture(scope="module")
def ref(cfg, tmp_path_factory):
    return s3.get_reference(tmp_path_factory.mktemp("ref"), cfg)


@pytest.fixture
def engine(cfg, ref):
    return s3.build_engine(cfg, ref, 101)


def test_mirrored_layout(cfg):
    rng = np.random.default_rng(5)
    g = geometry.build_geometry(cfg, rng, layout=s3.mirrored_layout(cfg))
    n = g.n_points
    h = n // 2
    assert np.allclose(g.points[h:], g.points[:h] * [-1, 1, 1])
    names = g.region_names
    partner = s3.mirror_partner()
    for i in range(h):
        assert names[g.region_id[i + h]] == partner[names[g.region_id[i]]]
    pop = g.stats["region_populations"]
    for a, b in partner.items():
        assert pop[a] == pop[b]
    assert all(pop[r] > 0 for r in s3.REGION_NAMES)
    left = g.region_id == names.index("input_L")
    assert np.all(g.points[left, 0] < 0)
    with pytest.raises(geometry.GeometryError):
        s3.mirrored_layout(cfg)(rng, 11, 1.0)


def test_stage1_layout_unchanged(cfg):
    a = geometry.build_geometry(cfg, np.random.default_rng(3))
    b = geometry.build_geometry(cfg, np.random.default_rng(3), layout=None)
    assert np.array_equal(a.points, b.points) and np.array_equal(a.threads, b.threads)
    assert a.region_names[:3] == ("input", "output_L", "output_R")


def test_decided_numbers():
    assert (s3.FOOD_DISTANCE, s3.SMELL_MAX, s3.TIME_LIMIT_WINDOWS, s3.SIDE_BLOCK, s3.G_START) == (3, 20.0, 10, 10, 1.45)
    assert s3.smell_rate(1) == 20.0
    assert s3.smell_rate(2) == pytest.approx(40 / 3) and s3.smell_rate(3) == pytest.approx(20 / 3)
    assert s3.smell_rate(0) == s3.smell_rate(4) == 0.0
    assert s3.SETPOINT == 3.0                                # decided 19 Nov: start and refill to 3 food units
    assert s3.hunger_rate(s3.SETPOINT) == 0.0 and s3.hunger_rate(s3.SETPOINT + 1) == 0.0
    assert s3.hunger_rate(s3.FLOOR) == s3.HUNGER_CAP and s3.hunger_rate(-3.0) == s3.HUNGER_CAP
    assert s3.hunger_rate(s3.SETPOINT / 2) == pytest.approx(s3.HUNGER_CAP / 2)
    # decided 19 Nov: no threshold; the side that fired more moves Sage; an exact tie stays still
    assert s3.move_of(100, 100) == s3.STILL and s3.move_of(0, 0) == s3.STILL
    assert s3.move_of(101, 100) == s3.LEFT and s3.move_of(100, 101) == s3.RIGHT
    assert s3.DEATH_LEVEL == 0.0


def test_world_rules(engine):
    p = s3.WorldParams(window_bins=1, gap_windows=2)
    w = s3.World(engine, p, seed=1)
    sides = []
    for _ in range(400):
        r = w.end_window(0, 0)
        if r["event"] == s3.EV_SPAWN:
            assert w.distance() == 3 and w.s.food_age == 0
            sides.append(w.food_side())
        assert r["event"] != s3.EV_EAT                       # never moves, so never eats
    assert len(sides) >= 30
    for k in range(0, len(sides) - 9, 10):                   # blocks of 10: 5 left, 5 right
        assert sides[k:k + 10].count(s3.LEFT) == 5
    assert w.s.energy == s3.SETPOINT                         # not counted: held

    # eating: walk toward the food with a clear output difference
    w = s3.World(engine, s3.WorldParams(window_bins=1, gap_windows=1, energy_counted=True), seed=2)
    r = w.end_window(0, 0)
    assert r["event"] == s3.EV_SPAWN
    side = w.food_side()
    big = (400, 0) if side == s3.LEFT else (0, 400)
    e0 = w.s.energy
    events = [w.end_window(*big)["event"] for _ in range(3)]
    assert events == [s3.EV_NONE, s3.EV_NONE, s3.EV_EAT]
    assert w.s.energy == pytest.approx(min(e0 - 3 * s3.MOVE_COST + s3.FOOD_VALUE, s3.TANK_CAP))   # all at once, capped
    assert w.s.food is None


def test_vanish_and_no_ends(engine):
    w = s3.World(engine, s3.WorldParams(window_bins=1, gap_windows=1), seed=3)
    assert w.end_window(0, 0)["event"] == s3.EV_SPAWN
    ev = [w.end_window(0, 0)["event"] for _ in range(s3.TIME_LIMIT_WINDOWS)]
    assert ev[-1] == s3.EV_VANISH and all(e == s3.EV_NONE for e in ev[:-1])
    for _ in range(50):                                      # no walls: keeps walking
        w.end_window(400, 0)
    assert w.s.pos <= -45


def test_pokes_add_no_energy(engine):
    p = s3.WorldParams(window_bins=1, energy_counted=True, firing_cost=0.0)
    w = s3.World(engine, p, seed=4)
    w.s.food, w.s.pos = 1, 0                                 # strongest smell
    w.s.energy = 0.5                                         # hungry
    total = 0
    for _ in range(200):
        _, pts, counts = w.pokes_for_bin()
        assert counts["L"] == 0
        total += pts.size
    assert total > 0
    assert w.s.energy == 0.5
    r = w.rates()
    assert r["R"] == 20.0 and r["L"] == 0.0 and r["body"] == pytest.approx(s3.HUNGER_CAP * (s3.SETPOINT - 0.5) / s3.SETPOINT)


def test_kernel_pokes_off_and_world_poke_fires(engine):
    assert engine.lam_step == 0.0
    pt = int(s3.region_index(engine.geom)["input_L"][0])
    engine.poked[pt] = 1
    ev = s3._events(engine.geom.n_points, engine.lines.bin_steps)
    k, _ = engine.advance(1, ev)
    assert k >= 1 and pt in ev[0][:k] and ev[2][list(ev[0][:k]).index(pt)] == 1


def test_recording_and_resume(cfg, ref, tmp_path, monkeypatch):
    monkeypatch.setattr(s3, "CHECK_EVERY_WINDOWS", 3)
    monkeypatch.setattr(s3, "THETA_RECORD_EVERY", 4)

    def run(folder, interrupt=None):
        e = s3.build_engine(cfg, ref, 101)
        e.theta_now[:] *= 0.4                                # lively, so firing happens
        w = s3.World(e, s3.WorldParams(window_bins=6, gap_windows=1, energy_counted=True, firing_cost=1e-4), seed=9)
        return s3.drive(e, w, 8, folder, label="t", interrupt_at=interrupt), e, w

    a, ea, wa = run(tmp_path / "a")
    with pytest.raises(KeyboardInterrupt):
        run(tmp_path / "b", interrupt=3)
    e = s3.build_engine(cfg, ref, 101)
    e.theta_now[:] *= 0.4
    w = s3.World(e, s3.WorldParams(window_bins=6, gap_windows=1, energy_counted=True, firing_cost=1e-4), seed=9)
    b = s3.drive(e, w, 8, tmp_path / "b", label="t")
    assert a["region_counts"].sum() > 0
    for key in ("region_counts", "poked", "window", "theta"):
        assert np.array_equal(a[key], b[key]), key
    assert np.array_equal(ea.lines.buf, e.lines.buf) and np.array_equal(ea.theta_now, e.theta_now)
    assert wa.s.energy == w.s.energy
    win = a["window"]
    out = a["region_counts"].reshape(8, 6, -1).sum(1)
    names = ea.geom.region_names
    assert np.array_equal(win[:, 0], out[:, names.index("output_L")])
    assert np.array_equal(win[:, 1], out[:, names.index("output_R")])


def _lively(cfg, ref, cost=1e-4, cap_bins=6, start=0.0):
    e = s3.build_engine(cfg, ref, 101)
    e.theta_now[:] *= 0.4                                # lively, so firing happens
    w = s3.World(e, s3.WorldParams(window_bins=cap_bins, gap_windows=1, energy_counted=True, firing_cost=cost,
                                   signal_start=start), seed=9)
    return e, w


def test_signal_starts_at_resting_drain(engine):
    w = s3.World(engine, s3.WorldParams(window_bins=1, energy_counted=True, signal_start=-0.25), seed=1)
    assert w.s.signal_avg == -0.25
    w.s.energy = s3.SETPOINT - 0.25                          # exactly the resting drain this window
    assert w.end_window(0, 0)["signal"] == pytest.approx(0.0)


def test_death_at_zero_ends_the_life(cfg, ref, tmp_path):
    e, w = _lively(cfg, ref, cost=2e-3)
    ser = s3.drive(e, w, 40, tmp_path / "d", label="t")
    assert w.s.dead and w.s.energy <= s3.DEATH_LEVEL
    assert ser["death_bin"] == ser["lived_bins"] == ser["region_counts"].shape[0] > 0
    assert ser["window"][-1, s3.WINDOW_FIELDS.index("event")] == s3.EV_DEATH
    assert ser["window"].shape[0] < 40
    # energy spent equals the firing recorded (no meal, no move can be guaranteed, so allow moves)
    moves = np.abs(ser["window"][:, s3.WINDOW_FIELDS.index("move")]).sum()
    eats = (ser["window"][:, s3.WINDOW_FIELDS.index("event")] == s3.EV_EAT).sum()
    spent = 2e-3 * ser["region_counts"].sum() + s3.MOVE_COST * moves - s3.FOOD_VALUE * eats + w.s.food_wasted
    assert s3.SETPOINT - w.s.energy == pytest.approx(spent)


def test_frames_are_watch_only(cfg, ref, tmp_path, monkeypatch):
    monkeypatch.setattr(s3, "CHECK_EVERY_WINDOWS", 3)
    e1, w1 = _lively(cfg, ref)
    a = s3.drive(e1, w1, 8, tmp_path / "a", label="t")
    e2, w2 = _lively(cfg, ref)
    fw = s3.FrameWriter(tmp_path / "b" / s3.FRAMES_FILE, {"run": "t"})
    (tmp_path / "b").mkdir()
    b = s3.drive(e2, w2, 8, tmp_path / "b", label="t", frames=fw)
    for key in ("region_counts", "poked", "window", "theta"):
        assert np.array_equal(a[key], b[key]), key
    assert np.array_equal(e1.lines.buf, e2.lines.buf) and w1.s.energy == w2.s.energy
    lines = (tmp_path / "b" / s3.FRAMES_FILE).read_text(encoding="utf-8").splitlines()
    head = json.loads(lines[0])
    assert head["type"] == "header" and head["frame_bins"] == s3.FRAME_BINS
    recs = [json.loads(x) for x in lines[1:]]
    ends = [r for r in recs if r.get("end")]
    assert len(ends) == 8
    assert [r["L"] for r in ends] == list(a["window"][:, 0].astype(int))
    # the decoded ids of each frame are exactly the distinct points recorded as firing
    total = sum(r["n"] for r in recs)
    assert total == int(a["region_counts"].sum())
    for r in recs:
        ids = np.frombuffer(base64.b64decode(r["f"]), "<u2")
        assert ids.size <= r["n"] and np.all(np.diff(ids.astype(int)) > 0)

    # a resumed life with frames writes the same file as an uninterrupted one
    e3, w3 = _lively(cfg, ref)
    fw3 = s3.FrameWriter(tmp_path / "c" / s3.FRAMES_FILE, {"run": "t"})
    (tmp_path / "c").mkdir()
    with pytest.raises(KeyboardInterrupt):
        s3.drive(e3, w3, 8, tmp_path / "c", label="t", interrupt_at=3, frames=fw3)
    e3, w3 = _lively(cfg, ref)
    s3.drive(e3, w3, 8, tmp_path / "c", label="t", frames=s3.FrameWriter(tmp_path / "c" / s3.FRAMES_FILE, {"run": "t"}))
    assert (tmp_path / "c" / s3.FRAMES_FILE).read_text(encoding="utf-8") == "\n".join(lines) + "\n"


def test_layout_payload_is_the_real_structure(engine):
    lay = s3.layout_payload(engine)
    g = engine.geom
    assert lay["n_points"] == g.n_points == len(lay["points"]) == len(lay["point_region"])
    paths = np.array(lay["thread_paths"])
    assert paths.shape == (g.n_threads, 4, 3)
    r_p = engine.stage3_inter.r_p
    # each path's chord ends lie on (or within rounding of) its hosts' balls
    for e in range(0, g.n_threads, 97):
        ha, hb = g.threads[e]
        for k, host in ((0, ha), (1, ha), (2, hb), (3, hb)):
            assert np.linalg.norm(paths[e, k] - g.points[host]) <= r_p + 1e-3


# ---------------------------------------------------------------- learning (path valence, §3.30)


def _learner(engine, enabled=True, level=10.0, **kw):
    start = np.full(engine.geom.n_threads, level)
    return s3.Learner(engine, s3.LearnParams(enabled=enabled, **kw), start)


def test_strength_scales_the_strike_on_top_of_b2(cfg, ref):
    pt = int(s3.region_index(s3.build_engine(cfg, ref, 101).geom)["input_L"][0])

    def one(poke, gain=1.0, tired=1.0):
        e = s3.build_engine(cfg, ref, 101)
        e.lines.buf[:] = 0.0
        ths = e.inject_thread[e.lines.point_inject_indptr[pt]:e.lines.point_inject_indptr[pt + 1]]
        e.thread_gain[ths] = gain
        e.tire_r[ths] = tired
        e.tire_keep = 1.0                                    # hold B2's resource still for this one step
        if poke:
            e.poked[pt] = 1
        e.advance(1, s3._events(e.geom.n_points, e.lines.bin_steps))
        return e.lines.buf.copy()

    base, unit = one(False), one(True)
    sent = unit - base
    assert np.abs(sent).max() > 0
    assert np.allclose(one(True, gain=2.0) - base, 2.0 * sent)
    assert np.allclose(one(True, gain=2.0, tired=0.5) - base, sent)          # strength x tiredness
    assert np.array_equal(one(True, gain=1.0), unit)                          # strength 1: bit for bit


def test_trace_is_relative_and_fades(engine):
    lr = _learner(engine, level=1.0, credit="activity")
    n = engine.geom.n_points
    # every thread exactly at its own average: no trace and no change, however large the signal
    lr.avg[:] = lr.activity(np.ones(n))
    lr.end_window(np.ones(n), signal=5.0)
    assert np.all(lr.trace == 0.0) and np.all(engine.thread_gain == 1.0)
    # one point bursts: only its threads get a trace
    per_point = np.ones(n)
    burst = int(s3.region_index(engine.geom)["input_R"][0])
    per_point[burst] = 6.0
    lr.end_window(per_point, signal=0.0)
    hit = lr.M[:, burst].toarray().ravel() > 0
    assert np.all(lr.trace[hit] > 0) and np.all(lr.trace[~hit] == 0)
    first = lr.trace.copy()
    # back to usual activity (now below the raised average): no new excess, the trace fades
    lr.end_window(np.ones(n), signal=0.0)
    assert np.allclose(lr.trace, first * np.exp(-1.0 / s3.TRACE_WINDOWS))
    assert np.all(engine.thread_gain == 1.0)                 # signal 0: nothing changes


def test_change_is_signal_times_trace_and_bounded(engine):
    lr = _learner(engine, level=1.0, credit="activity")
    n = engine.geom.n_points
    lr.avg[:] = lr.activity(np.ones(n))
    c = np.ones(n)
    c[int(s3.region_index(engine.geom)["input_L"][0])] = 3.0
    lr.end_window(c, signal=0.5)
    expect = np.clip(1.0 + s3.LEARN_RATE * 0.5 * lr.trace, s3.STRENGTH_MIN, s3.STRENGTH_MAX)
    assert np.allclose(engine.thread_gain, expect) and engine.thread_gain.max() > 1.0
    for s in (1e3, -1e3, 1e3):
        lr.end_window(c * 3, signal=s)
        g = engine.thread_gain
        assert g.min() >= s3.STRENGTH_MIN and g.max() <= s3.STRENGTH_MAX
    assert engine.thread_gain.max() == s3.STRENGTH_MAX
    lr.end_window(c * 3, signal=-1e3)
    assert engine.thread_gain.min() == s3.STRENGTH_MIN
    # learning off: the same kind of trace and credit, and no strength changes
    engine.thread_gain[:] = 1.0
    off = _learner(engine, enabled=False, level=1.0, credit="activity")
    off.end_window(c * 4, signal=7.0)
    assert np.all(engine.thread_gain == 1.0) and off.credit["all"].max() > 0


def test_learning_off_changes_nothing_and_resume(cfg, ref, tmp_path, monkeypatch):
    monkeypatch.setattr(s3, "CHECK_EVERY_WINDOWS", 3)
    e1, w1 = _lively(cfg, ref)
    a = s3.drive(e1, w1, 8, tmp_path / "a", label="t")
    e2, w2 = _lively(cfg, ref)
    off = _learner(e2, enabled=False, level=0.1)
    b = s3.drive(e2, w2, 8, tmp_path / "b", label="t", learner=off)
    for key in ("region_counts", "poked", "window", "theta"):
        assert np.array_equal(a[key], b[key]), key
    assert np.array_equal(e1.lines.buf, e2.lines.buf) and np.all(e2.thread_gain == 1.0)
    assert b["learn"].shape == (8, len(s3.LEARN_FIELDS))
    assert b["learn"][:, s3.LEARN_FIELDS.index("trace_abs")].max() > 0

    # learning on changes the strengths; a resumed life equals an unbroken one
    e3, w3 = _lively(cfg, ref)
    on3 = _learner(e3, level=0.1, rate=0.5)
    c = s3.drive(e3, w3, 8, tmp_path / "c", label="t", learner=on3)
    assert np.any(e3.thread_gain != 1.0)
    e4, w4 = _lively(cfg, ref)
    with pytest.raises(KeyboardInterrupt):
        s3.drive(e4, w4, 8, tmp_path / "d", label="t", interrupt_at=3, learner=_learner(e4, level=0.1, rate=0.5))
    e4, w4 = _lively(cfg, ref)
    on4 = _learner(e4, level=0.1, rate=0.5)
    d = s3.drive(e4, w4, 8, tmp_path / "d", label="t", learner=on4)
    for key in ("region_counts", "poked", "window", "theta", "learn"):
        assert np.array_equal(c[key], d[key]), key
    assert np.array_equal(e3.thread_gain, e4.thread_gain) and np.array_equal(e3.lines.buf, e4.lines.buf)
    for k in on3.credit:
        assert np.array_equal(on3.credit[k], on4.credit[k])


# ---------------------------------------------------------------- 19 Nov (second message)

def test_tank_cap(engine):
    w = s3.World(engine, s3.WorldParams(window_bins=1, gap_windows=1, energy_counted=True), seed=2)
    assert s3.TANK_CAP == s3.SETPOINT == 3.0
    w.end_window(0, 0)                                       # food appears
    side = w.food_side()
    big = (400, 0) if side == s3.LEFT else (0, 400)
    w.s.energy = 2.5
    for _ in range(3):
        w.end_window(*big)
    assert w.s.energy == s3.TANK_CAP
    assert w.s.food_wasted == pytest.approx(2.5 - 3 * s3.MOVE_COST + s3.FOOD_VALUE - s3.TANK_CAP)


def test_damage_depth_and_rate_principle():
    zone = s3.DAMAGE_ZONE * s3.SETPOINT
    assert s3.damage_depth(s3.SETPOINT) == 0.0 and s3.damage_depth(zone) == 0.0
    assert s3.damage_depth(zone / 2) == pytest.approx(0.5) and s3.damage_depth(0.0) == 1.0
    drain = 0.03
    for shape in s3.DAMAGE_EXPONENT:
        rate = s3.damage_rate_for(s3.DAMAGE_SHARE, drain, shape)
        # a steady fall through the zone, in fine steps: the surviving share is 1 - share
        steps = 200_000
        e = zone - (np.arange(steps) + 0.5) * (zone / steps)
        dt_windows = (zone / drain) / steps
        hazard = rate * np.array([s3.damage_depth(x) for x in e[::1000]]) ** s3.DAMAGE_EXPONENT[shape]
        survive = np.exp(-hazard.sum() * dt_windows * 1000)
        assert survive == pytest.approx(1 - s3.DAMAGE_SHARE, rel=1e-3), shape
    with pytest.raises(ValueError):
        s3.damage_rate_for(1.0, drain)


def test_damage_kills_for_good(cfg, ref):
    e = s3.build_engine(cfg, ref, 101)
    wb = 4
    w = s3.World(e, s3.WorldParams(window_bins=wb, energy_counted=True, damage_rate=1.0), seed=5)
    w.s.energy = s3.SETPOINT                                 # above the zone: nobody dies
    assert w.apply_damage(1) == 0 and w.alive == e.geom.n_points
    w.s.energy = 0.3 * s3.DAMAGE_ZONE * s3.SETPOINT          # deep in the zone
    k = sum(w.apply_damage(b) for b in range(2, 6))
    assert k > 0 and w.alive == e.geom.n_points - k == e.geom.n_points - len(w.s.dead_points)
    dead = np.array(w.s.dead_points)
    assert np.unique(dead).size == dead.size and np.all(e.rest[dead] == s3.DEAD_REST)
    # a dead point never fires again, even when poked; its neighbours still can
    e.theta_now[:] *= 0.4
    ev = s3._events(e.geom.n_points, e.lines.bin_steps)
    fired = []
    living = np.setdiff1d(np.arange(e.geom.n_points), dead)[:50]
    for _ in range(30):
        e.poked[dead] = 1
        e.poked[living] = 1
        n, _ = e.advance(e.lines.bin_steps, ev)
        fired.append(ev[0][:n].copy())
    fired = np.concatenate(fired)
    assert fired.size > 0 and not np.isin(fired, dead).any()
    # no damage when it is off, or when energy is not counted
    for params in (s3.WorldParams(window_bins=wb, energy_counted=True, damage_rate=0.0),
                   s3.WorldParams(window_bins=wb, energy_counted=False, damage_rate=50.0)):
        w2 = s3.World(s3.build_engine(cfg, ref, 101), params, seed=5)
        w2.s.energy = 0.0 + 1e-9
        assert w2.apply_damage(1) == 0


def test_damage_is_faster_deeper(engine):
    rest0 = engine.rest.copy()
    counts = []
    for depth in (0.2, 0.9):
        w = s3.World(engine, s3.WorldParams(window_bins=10, energy_counted=True, damage_rate=0.5), seed=11)
        w.s.energy = (1 - depth) * s3.DAMAGE_ZONE * s3.SETPOINT
        counts.append(sum(w.apply_damage(b) for b in range(10)))         # one window
        engine.rest[:] = rest0
    assert counts[1] > 2 * counts[0] > 0


def test_damaged_life_resumes_bit_for_bit(cfg, ref, tmp_path, monkeypatch):
    monkeypatch.setattr(s3, "CHECK_EVERY_WINDOWS", 3)

    def life():
        e, w = _lively(cfg, ref, cost=1e-5)
        w.p.damage_rate = 5.0
        w.s.energy = w.s.energy_prev = 0.55                  # just inside the damage zone
        return e, w

    e1, w1 = life()
    a = s3.drive(e1, w1, 9, tmp_path / "a", label="t", learner=_learner(e1, level=0.1, rate=0.5))
    assert len(w1.s.dead_points) > 0
    assert a["window"][:, s3.WINDOW_FIELDS.index("alive")].min() < e1.geom.n_points
    e2, w2 = life()
    with pytest.raises(KeyboardInterrupt):
        s3.drive(e2, w2, 9, tmp_path / "b", label="t", interrupt_at=3, learner=_learner(e2, level=0.1, rate=0.5))
    e2, w2 = life()
    b = s3.drive(e2, w2, 9, tmp_path / "b", label="t", learner=_learner(e2, level=0.1, rate=0.5))
    for key in ("region_counts", "poked", "window", "learn"):
        assert np.array_equal(a[key], b[key]), key
    assert w1.s.dead_points == w2.s.dead_points and np.array_equal(e1.rest, e2.rest)


def test_output_reach(engine):
    reach = s3.output_reach(engine.geom)
    reg = s3.region_index(engine.geom)
    for side, name in ((s3.LEFT, "output_L"), (s3.RIGHT, "output_R")):
        assert np.all(reach[side][reg[name]] == 1.0)
        nb = np.unique(engine.geom.threads[np.isin(engine.geom.threads, reg[name]).any(1)])
        nb = np.setdiff1d(nb, reg[name])
        assert nb.size and np.all(reach[side][nb] == s3.REACH_PER_HOP)
        assert reach[side].min() > 0                          # every point reaches both outputs
    # (the points are mirrored but the threads are wired at random, so reaches are not mirrored)


def test_action_credit_follows_the_move(engine):
    lr = _learner(engine, level=1.0)
    assert lr.p.credit == "action"
    n = engine.geom.n_points
    lr.avg[:] = 0.0                                          # every strike counts as excess
    pt = int(s3.region_index(engine.geom)["output_L"][0])
    c = np.zeros(n)
    c[pt] = 2.0
    hosts = engine.geom.threads
    reach = s3.output_reach(engine.geom)
    mine = lr.M[:, pt].toarray().ravel() > 0
    other = np.where(hosts[:, 0] == pt, hosts[:, 1], hosts[:, 0])
    expect = reach[s3.LEFT][other] - reach[s3.RIGHT][other]
    assert np.allclose(lr.push(c, s3.LEFT)[mine], expect[mine])
    assert np.allclose(lr.push(c, s3.RIGHT), -lr.push(c, s3.LEFT))
    assert np.all(lr.push(c, s3.LEFT)[~mine] == 0.0) and np.all(lr.push(c, s3.STILL) == 0.0)
    # a tie: no trace at all; a move: trace = push x excess / x_ref
    lr.end_window(c, signal=0.0, move=s3.STILL)
    assert np.all(lr.trace == 0.0)
    lr.avg[:] = 0.0
    lr.end_window(c, signal=0.0, move=s3.LEFT)
    x = lr.activity(c)
    assert np.allclose(lr.trace, lr.push(c, s3.LEFT) * x / lr.x_ref)
    # an output_R point busy in a left move pushes the losing way: a negative trace
    c2 = np.zeros(n)
    c2[int(s3.region_index(engine.geom)["output_R"][0])] = 2.0
    lr.end_window(c2, signal=0.0, move=s3.LEFT)
    assert (lr.trace < 0).any() and (lr.trace > 0).any()
    # a meal right after: threads that pushed toward the winner strengthen, the others weaken
    before = engine.thread_gain.copy()
    lr.end_window(np.zeros(n), signal=1.0, move=s3.STILL)
    up = lr.trace > 0
    assert np.all(engine.thread_gain[up] > before[up]) and np.all(engine.thread_gain[lr.trace < 0] < 1.0)
    engine.thread_gain[:] = 1.0
