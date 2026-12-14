"""Stage 2a, 6 Nov 2026 night (OQ-108 options 2 and 3): target 0.45 before the lock.

* ``plan``: both checks first (tier 0, each compares with a saved tail); option 2 = 240 new
  tails, 24 per snapshot, none at a start already used, each waiting for both checks and its
  snapshot; option 3 = one 5,000-point run (after option 2) and 50 tails waiting for it.
* the scheduler starts option 3's run only on a worker no option-2 tail is waiting for.
* ``proof_98``: the declared verdict at its boundary.
* ``engine_big`` leaves the 2 Nov module's settings as they were.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parent / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage2a_frozen as fz  # noqa: E402
import stage2a_holdrate_2026_11_05 as hr  # noqa: E402
import stage2a_holdscreen_2026_11_05 as hs  # noqa: E402
import stage2a_night_2026_11_06 as nt  # noqa: E402


def _plan(monkeypatch, tmp_path):
    monkeypatch.setattr(nt, "OUT", tmp_path / "out")
    monkeypatch.setattr(nt, "GATE2", tmp_path / "out" / "checks" / "g2.json")
    monkeypatch.setattr(nt, "GATE3", tmp_path / "out" / "checks" / "g3.json")
    monkeypatch.setattr(nt, "GATES", (nt.GATE2, nt.GATE3))
    return nt.plan()


def test_checks_come_first_and_compare_with_saved_tails(monkeypatch, tmp_path):
    jobs = _plan(monkeypatch, tmp_path)
    checks = [j for j in jobs if j.tier == 0]
    assert len(checks) == 2
    assert {j.args[-1] for j in checks} == {nt.SAVED2, nt.SAVED3}
    assert all(set(nt.GATES) <= set(j.deps) for j in jobs if j.tier > 0)


def test_option2_has_240_new_tails_at_unused_starts(monkeypatch, tmp_path):
    jobs = _plan(monkeypatch, tmp_path)
    o2 = [j for j in jobs if j.fn == "opt2_tail_job" and j.tier == 1]
    assert len(o2) == 240
    used = {(s, o) for s, o, _ in hs.tail_rows_spec("t0.45")}
    new = {(j.args[0], j.args[1]) for j in o2}
    assert len(new) == 240 and not (new & used)
    for stop in range(1, 11):
        mine = [j for j in o2 if j.args[0] == stop]
        assert len(mine) == 24
        assert all(hs.stop_file("t0.45", stop) in j.deps for j in mine)
    assert len(nt.opt2_rows_spec()) == 440


def test_option3_is_one_5000_point_run_then_50_tails(monkeypatch, tmp_path):
    jobs = _plan(monkeypatch, tmp_path)
    runs = [j for j in jobs if j.fn == "big_run_job"]
    assert len(runs) == 1 and runs[0].tier == 2 and not runs[0].long and runs[0].args[0] == 0.45
    tails = [j for j in jobs if j.fn == "big_tail_job" and j.tier == 3]
    assert len(tails) == 50
    assert {j.args[2] for j in tails} == set(range(0, 1000, 100))
    assert all(runs[0].out in j.deps for j in tails)


def test_option3_run_waits_while_option2_tails_are_waiting(tmp_path):
    ok = tmp_path / "ok"
    ok.write_text("x")

    def job(key, tier):
        return fz.Job(key, tier, 0, "f", (), tmp_path / f"{key}.out", (ok,), False)

    five = [job(f"t{i}", 1) for i in range(5)] + [job("run", 2)]
    assert [j.key for j in fz.pick(five, set(), 3)] == ["t0", "t1", "t2"]
    two = [job("t0", 1), job("t1", 1), job("run", 2)]
    assert [j.key for j in fz.pick(two, set(), 3)] == ["t0", "t1", "run"]


def test_proof_98_at_its_boundary():
    need = nt.GOOD_RATE_LIFETIME
    assert np.isclose(need, 2000 / -np.log(0.98))
    passed = nt.proof_98(hs.effective_lifetime(3, 880_000.0, 1.0, 2000))
    failed = nt.proof_98(hs.effective_lifetime(4, 878_000.0, 1.0, 2000))
    assert passed["proven_98"] and not failed["proven_98"]
    # the screen alone (1 death in 399,120 bins) does not prove it
    assert not nt.proof_98(hs.effective_lifetime(1, 399_120.0, 1.0, 2000))["proven_98"]
    # alike tails (a design effect of 2) widen the interval
    wide = nt.proof_98(hs.effective_lifetime(3, 880_000.0, 2.0, 2000))
    assert wide["lifetime_lower_95_bins"] < passed["lifetime_lower_95_bins"]


def test_engine_big_restores_the_2_nov_settings(monkeypatch):
    seen = {}

    def fake(n0):
        seen["target"] = nt.n2.OVER["homeostasis.target_rate"]
        seen["n0"] = n0
        return "engine"

    before = dict(nt.n2.OVER)
    monkeypatch.setattr(nt.n2, "engine_n", fake)
    assert nt.engine_big(0.45) == "engine"
    assert seen == {"target": 0.45, "n0": 5000}
    assert nt.n2.OVER == before and before["homeostasis.target_rate"] == 0.40


def test_screen_summary_default_is_unchanged(monkeypatch):
    got = {}
    monkeypatch.setattr(hr, "_load", lambda p: got.setdefault("paths", []).append(p))
    hs.setting_summary("t0.45")
    assert got["paths"] == [p for _, _, p in hs.tail_rows_spec("t0.45")]
