"""Stage 2a main run (STAGE2A_RULEBOOK.md, LOCKED 7 Nov 2026): the script's numbers, the
batched hold test, the measures, the verdict and the plan.

* every declared number matches the rule book (run lengths, T_return, follow-up, batches,
  stops, levels);
* the batched hold test decides as declared, and its luck rates are the rule book's
  (4.1% luck-pass at 90%, 0.32% luck-fail at 98%), computed exactly;
* P1a, P2, P3a, P3c, P4 on synthetic data;
* the verdict's order of reading (§6), PASS / FAIL / INCONCLUSIVE;
* the plan: checks first; runs wait for them; tails come in batches; the 5,000-point leg
  only after a complete 2,000-point leg that is not FAIL; the trial always runs it;
* the counted engine is built with the locked physics and as a reportable run.
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parent / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage2a_main_2026_11_07 as mr  # noqa: E402

BIN = {2000: 0.11908290984118937, 5000: 0.0877546128043002}


@pytest.fixture
def counted(monkeypatch, tmp_path):
    monkeypatch.setattr(mr, "S", dataclasses.replace(mr._settings(False), out=tmp_path))
    monkeypatch.setattr(mr, "_LEG_VERDICT", {})
    return tmp_path


def test_the_numbers_are_the_rule_books(counted):
    assert mr.SEEDS == (1, 2, 3) and mr.STARTS == {2000: (1.0, 1.45, 2.0), 5000: (2.0,)}
    assert mr.run_bins(2000, BIN[2000]) == 293_913  # 3.5 tau_theta
    assert mr.run_bins(5000, BIN[5000]) == 227_908  # 2 tau_theta
    assert (mr.t_return(BIN[2000]), mr.follow_up(BIN[2000])) == (210, 315)
    assert (mr.t_return(BIN[5000]), mr.follow_up(BIN[5000])) == (285, 428)
    assert [len(b) for b in mr.BATCHES] == [43, 43, 64] and sum(map(len, mr.BATCHES)) == 150
    assert sorted(k for k, off in mr.BATCHES[2] if off == 300) == list(range(2, 43, 2))
    assert len({t for b in mr.BATCHES for t in b}) == 150
    assert mr.BURST_STOP_INDEX == tuple(int(round(k * 43 / 5)) for k in range(1, 6))
    assert mr.FROZEN_BURST_STOPS == (1, 5) and len(mr.MOMENTS) == 20 and mr.MOMENTS[1] == 100
    assert (mr.P2_LEVEL, mr.P3C_LIMIT, mr.BOUND_SHARE, mr.SWING_TOL) == (0.981, 126, 0.01, 0.25)
    assert mr.T_FADE[2000] == 40 and mr.T_FADE[5000] == 53 and mr.TAIL_BINS == 2000
    lay = mr.layout(293_913)
    assert lay["half"] == 146_956 and len(lay["hold_stops"]) == 43 and lay["hold_stops"][-1] == 293_913
    assert lay["burst_stops"] == [lay["hold_stops"][i - 1] for i in (9, 17, 26, 34, 43)]


def test_the_p3c_limit_is_the_declared_one():
    """126 = the count that random 5% flagging exceeds with probability 0.05 / 9."""
    k = int(stats.binom.ppf(1 - 0.05 / 9, 2000, 0.05))
    assert k == 126 and stats.binom.sf(126, 2000, 0.05) <= 0.05 / 9


def test_the_batched_hold_test_decides_as_declared():
    def held(outs: set, upto: int):
        tails = [t for b in mr.BATCHES for t in b][:upto]
        return {t: t not in outs for t in tails}

    b1 = mr.BATCHES[0]
    assert mr.hold_status({})["decision"] is None and mr.hold_status({})["batches"] == 1
    assert mr.hold_status(held(set(), 43)) == {"decision": "pass", "batches": 1, "out": 0, "tails": 43}
    st = mr.hold_status(held({b1[0]}, 43))
    assert st["decision"] is None and st["batches"] == 2
    st = mr.hold_status(held({b1[0], b1[1]}, 86))
    assert st["decision"] == "pass" and st["tails"] == 86
    three = {b1[0], b1[1], b1[2]}
    st = mr.hold_status(held(three, 86))
    assert st["decision"] is None and st["batches"] == 3
    eight = set(b1[:8])
    assert mr.hold_status(held(eight, 150))["decision"] == "pass"
    nine = set(b1[:9])
    early = {t: (t not in nine) for t in b1[:9]}  # 9 out before batch 1 is even complete
    assert mr.hold_status(early)["decision"] == "fail"


def test_the_batched_luck_rates_are_the_rule_books():
    def p_pass(q):  # q = chance a tail goes out
        pmf = [stats.binom.pmf(np.arange(len(b) + 1), len(b), q) for b in mr.BATCHES]
        total = 0.0
        for x1, p1 in enumerate(pmf[0]):
            if x1 <= mr.PASS_AT[0]:
                total += p1
                continue
            if x1 >= mr.FAIL_AT:
                continue
            for x2, p2 in enumerate(pmf[1]):
                if x1 + x2 <= mr.PASS_AT[1]:
                    total += p1 * p2
                    continue
                if x1 + x2 >= mr.FAIL_AT:
                    continue
                total += p1 * p2 * stats.binom.cdf(mr.PASS_AT[2] - x1 - x2, len(mr.BATCHES[2]), q)
        return total

    assert round(p_pass(0.10), 3) == 0.041  # luck-pass for a 90% Sage
    assert round(1 - p_pass(0.02), 4) == 0.0032  # luck-fail for a 98% Sage


def test_settles_swing_bounds():
    n, bin_tu, tau, target = 100, 0.1, 1000.0, 0.5
    act = np.full(20_000, 5)
    rec = np.array([[b, 1.0] for b in range(0, 20_001, 1000)], float)
    s = mr.settles(act, rec, 10_000, 20_000, n, bin_tu, tau, target)
    assert s["rate_over_target"] == 1.0 and s["pass"]
    rec2 = rec.copy()
    rec2[:, 1] = np.exp(0.1 * rec2[:, 0] * bin_tu / tau)
    assert not mr.settles(act, rec2, 10_000, 20_000, n, bin_tu, tau, target)["pass"]
    assert mr.swing(act, 10_000, 20_000)["pass"]
    sw = act.copy()
    sw[15_000:16_000] = 7  # one block 40% above
    assert not mr.swing(sw, 10_000, 20_000)["pass"]
    assert mr.swing(act, 0, 1500)["pass"] is None  # one whole block: cannot be evaluated
    hits_half = np.zeros((1000, 2), int)
    hits_end = hits_half.copy()
    hits_end[:9, 0] = 3
    assert mr.bounds(hits_half, hits_end)["pass"]
    hits_end[:10, 1] = 1
    assert not mr.bounds(hits_half, hits_end)["pass"]  # 10 of 1,000 = 1%: not below
    assert mr.bounds(hits_end, hits_end)["pass"]  # touches before the half do not count


def test_response():
    rng = np.random.default_rng(3)
    noise = rng.normal(0, 3, (100, 315))
    r = mr.response(noise, 210)
    assert r["bursts"] == 100 and r["windows"] == 31 and r["return_bin"] is not None
    early = noise.copy()
    early[:, :20] += 20  # a quick response, gone by bin 20
    r = mr.response(early, 210)
    assert r["return_bin"] == 20 and r["pass"] and not r["runaway"]
    late = noise.copy()
    late[:, :250] += 20  # back only at bin 250 > 210
    r = mr.response(late, 210)
    assert r["return_bin"] == 250 and not r["pass"] and not r["runaway"]
    run = noise + 20  # never back
    r = mr.response(run, 210)
    assert r["runaway"] and r["return_bin"] is None and not r["pass"]
    half = noise.copy()
    half[0::2, :100] += 20  # only one half of the bursts shows it: not outside
    assert mr.response(half, 210)["return_bin"] == 0


def test_p3c_flags():
    rng = np.random.default_rng(1)
    base = rng.uniform(0.2, 0.5, 2000)
    a = base + rng.normal(0, 0.01, (5, 2000))
    b = base + rng.normal(0, 0.01, (5, 2000))
    assert 40 < mr.p3c_flags(a, b)["flagged"] < 160
    assert not mr.p3c_flags(a, b + 0.1)["pass"]


def _table(spec: dict) -> dict:
    return {n0: {s: dict(zip(("P1", "P2", "P3", "P4"), vals)) for s, vals in by.items()} for n0, by in spec.items()}


def test_the_verdict_order_of_reading():
    T, F, N = True, False, None
    ok = {1: (T, T, T, T), 2: (T, T, T, T), 3: (T, T, T, T)}
    assert mr.verdict_from(_table({2000: ok, 5000: ok}))[0] == "PASS"
    fail = {1: (F, T, T, T), 2: (F, T, T, T), 3: (F, T, T, T)}
    v, why = mr.verdict_from(_table({2000: fail}))
    assert v == "FAIL" and "P1 fails on every layout at 2000 points" in why[0]
    assert mr.verdict_from(_table({2000: ok, 5000: fail}))[0] == "FAIL"
    split = {1: (F, T, T, T), 2: (T, T, T, T), 3: (F, T, T, T)}
    v, why = mr.verdict_from(_table({2000: split, 5000: ok}))
    assert v == "INCONCLUSIVE" and "disagree" in why[0]
    mixed = {1: (F, T, T, T), 2: (T, F, T, T), 3: (T, T, F, T)}  # different conditions fail
    assert mr.verdict_from(_table({2000: mixed, 5000: ok}))[0] == "INCONCLUSIVE"
    missing = {1: (T, T, T, N), 2: (T, T, T, T), 3: (T, T, T, T)}
    v, why = mr.verdict_from(_table({2000: missing, 5000: ok}))
    assert v == "INCONCLUSIVE" and "cannot be evaluated" in why[0]
    fail_with_missing = {1: (F, N, T, T), 2: (F, T, T, T), 3: (F, T, T, T)}
    assert mr.verdict_from(_table({2000: fail_with_missing}))[0] == "FAIL"


def test_a_layout_fails_if_any_start_fails():
    assert mr._all([True, False, True]) is False
    assert mr._all([True, None, True]) is None
    assert mr._all([True, None, False]) is False
    assert mr._all([True, True]) is True and mr._all([]) is None


def _touch(path: Path, data=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data or {}))


def _complete_leg(n0: int):
    for seed, _, g in mr.conditions(n0):
        _touch(mr.run_file(seed, n0, g))
        for k, off in mr.BATCHES[0]:
            _touch(mr.tail_path(seed, n0, g, k, off), {"held": True})
        for j in range(1, 6):
            _touch(mr.burst_path(seed, n0, g, j))
        for j in mr.FROZEN_BURST_STOPS:
            for s in ("silent", "rhythm"):
                _touch(mr.frozen_path(seed, n0, g, j, s))


def test_the_plan(counted, monkeypatch):
    jobs = mr.plan()
    gates = [j for j in jobs if j.fn == "gate_job"]
    assert {j.args[0] for j in gates} == {2000, 5000} and all(j.tier == 0 for j in gates)
    runs = [j for j in jobs if j.fn == "run_job"]
    assert sorted((j.args[0], j.args[2]) for j in runs) == [(s, g) for s in (1, 2, 3) for g in (1.0, 1.45, 2.0)]
    assert all(j.args[1] == 2000 and set(j.deps) == {mr.gate_path(2000), mr.gate_path(5000)} for j in runs)
    # everything else waits on its run's file (and the frozen tests on the rhythm state too)
    for j in jobs:
        if j.fn in ("tail_job", "burst_job", "frozen_job"):
            assert mr.run_file(*j.args[:3]) in j.deps
    assert {j.args[4] for j in jobs if j.fn == "tail_job"} == {0}  # batch 1 only
    assert not [j for j in jobs if j.fn != "gate_job" and 5000 in j.args[:2]]
    rf = mr.run_file(1, 2000, 1.0)
    _touch(rf)
    jobs = mr.plan()
    mine = [j for j in jobs if j.fn in ("tail_job", "burst_job", "frozen_job") and j.args[:3] == (1, 2000, 1.0)]
    tails = [j for j in mine if j.fn == "tail_job"]
    assert len(tails) == 43 and {j.args[4] for j in tails} == {0} and all(j.deps == (rf,) for j in tails)
    assert len([j for j in mine if j.fn == "burst_job"]) == 5
    assert len([j for j in mine if j.fn == "frozen_job"]) == 4
    # one tail out in batch 1: batch 2 is added
    for k, off in mr.BATCHES[0]:
        _touch(mr.tail_path(1, 2000, 1.0, k, off), {"held": k != 5})
    tails = [j for j in mr.plan() if j.fn == "tail_job" and j.args[:3] == (1, 2000, 1.0)]
    assert len(tails) == 43 and {j.args[4] for j in tails} == {100}
    # nine out: no more tails
    for k, off in mr.BATCHES[1][:8]:
        _touch(mr.tail_path(1, 2000, 1.0, k, off), {"held": False})
    assert not [j for j in mr.plan() if j.fn == "tail_job" and j.args[:3] == (1, 2000, 1.0)]


def test_the_5000_leg_waits_and_is_skipped_after_a_fail(counted, monkeypatch):
    calls = []
    monkeypatch.setattr(mr, "evaluate", lambda sizes=None: calls.append(sizes) or {"verdict": "FAIL"})
    _complete_leg(2000)
    jobs = mr.plan()
    assert calls == [(2000,)] and not [j for j in jobs if j.fn != "gate_job" and 5000 in j.args[:2]]
    mr.plan()
    assert calls == [(2000,)]  # the leg's verdict is computed once


def test_the_5000_leg_runs_when_not_fail(counted, monkeypatch):
    monkeypatch.setattr(mr, "evaluate", lambda sizes=None: {"verdict": "INCONCLUSIVE"})
    _complete_leg(2000)
    runs = [j for j in mr.plan() if j.fn == "run_job"]
    assert sorted((j.args[0], j.args[1], j.args[2]) for j in runs) == [(s, 5000, 2.0) for s in (1, 2, 3)]


def test_the_trial_always_runs_the_5000_leg(monkeypatch, tmp_path):
    monkeypatch.setattr(mr, "S", dataclasses.replace(mr._settings(True), out=tmp_path))
    monkeypatch.setattr(mr, "_LEG_VERDICT", {})
    monkeypatch.setattr(mr, "evaluate", lambda sizes=None: {"verdict": "FAIL"})
    assert mr.S.seeds == (0,) and mr.S.trial
    _complete_leg(2000)
    runs = [j for j in mr.plan() if j.fn == "run_job"]
    assert [(j.args[0], j.args[1]) for j in runs] == [(0, 5000)]


def test_the_counted_engine_uses_the_locked_physics_as_a_reportable_run(counted):
    ref = Path(mr.REPO) / "runs" / "phaseC" / "reference_N2000.json"
    if not ref.is_file():
        pytest.skip("the frozen reference geometry is not on this machine")
    engine, run_cfg = mr.make_engine(1, 2000, 1.45)
    assert engine.homeo_on and engine.tire_on and not engine.calm_on
    for key, value in mr.stage2a_lock.LOCKED_OVERRIDES.items():
        section, name = key.split(".")
        assert run_cfg[section][name] == value
    assert engine.geom.n_points == 2000


def test_the_counted_run_refuses_a_dirty_tree(counted, monkeypatch):
    monkeypatch.setattr(mr.provenance, "git_info",
                        lambda repo: {"complete": False, "commit": "abc", "dirty": True, "notes": ["dirty"]})
    with pytest.raises(SystemExit):
        mr._manifest_guard()
    monkeypatch.setattr(mr.provenance, "git_info",
                        lambda repo: {"complete": True, "commit": "abc", "dirty": False, "notes": []})
    mr._manifest_guard()
    monkeypatch.setattr(mr.provenance, "git_info",
                        lambda repo: {"complete": True, "commit": "def", "dirty": False, "notes": []})
    with pytest.raises(SystemExit):  # resuming under other code
        mr._manifest_guard()
