"""Stage 2a P3c follow-up (STAGE2A_FOLLOWUP_RULEBOOK.md, LOCKED 16 Nov 2026).

* the script's numbers are the rule book's (layouts, starts, poke seeds, length, stops, margin);
* the counted engine uses the locked physics as a reportable run, and the twins differ from
  the G 1.45 start run only in poke seed;
* the pass rule (count <= 1.25 x the largest twin-pair count) and the verdict's combination;
* the plan's order (layout by layout, start runs then twins) and the guard.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parent / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage2a_followup_2026_11_16 as fu  # noqa: E402
import stage2a_main_2026_11_07 as mr  # noqa: E402

BIN_2000 = 0.11908290984118937


@pytest.fixture
def counted(monkeypatch, tmp_path):
    monkeypatch.setenv(fu._TRIAL_ENV, "0")
    monkeypatch.setattr(fu, "out_dir", lambda: tmp_path)
    return tmp_path


def test_the_numbers_are_the_rule_books():
    assert fu.SEEDS == (20, 21, 22) and fu.N0 == 2000 and fu.R_POKE == 20.0 and fu.MARGIN == 1.25
    assert fu.RUNS == {"G1.00": (1.00, 1), "G1.45": (1.45, 1), "G2.00": (2.00, 1),
                       "G1.45_t2": (1.45, 2), "G1.45_t3": (1.45, 3)}
    assert fu.P == 1_000_003
    assert fu.poke_seed(20, "G1.00") == fu.poke_seed(20, "G2.00") == 1_000_023
    assert (fu.poke_seed(20, "G1.45_t2"), fu.poke_seed(22, "G1.45_t3")) == (2_000_026, 3_000_031)
    assert int(round(fu.RUN_TAU * 10000 / BIN_2000)) == 419_876
    lay = mr.layout(419_876)
    assert lay["half"] == 209_938 and len(lay["hold_stops"]) == 43 and lay["hold_stops"][-1] == 419_876
    assert mr.BURST_STOP_INDEX == (9, 17, 26, 34, 43)
    assert fu.LABEL == "designed after the 2a FAIL; 2a stays FAIL"


def test_the_counted_engine(counted):
    a, cfg = fu.make_engine(20, "G1.45")
    t, _ = fu.make_engine(20, "G1.45_t2")
    for k, v in fu.stage2a_lock.LOCKED_OVERRIDES.items():
        sect, key = k.split(".")
        assert cfg[sect][key] == v
    assert fu.total_bins(a) == 419_876
    assert int(a.rng_state[0]) == 1_000_023 and int(t.rng_state[0]) == 2_000_026
    assert np.array_equal(a.geom.points, t.geom.points) and np.array_equal(a.theta_now, t.theta_now)
    assert np.array_equal(a.lines.buf, t.lines.buf)


def test_the_pass_rule():
    r = fu.layout_result({"t1": 100, "t2": 110, "t3": 105}, {"a": 137, "b": 138, "c": 50})
    assert r["largest_twin"] == 110 and r["limit"] == pytest.approx(137.5)
    assert r["start_pairs"]["a"]["pass"] and not r["start_pairs"]["b"]["pass"] and r["fail"]
    ok = fu.layout_result({"t1": 100, "t2": 110, "t3": 105}, {"a": 137, "b": 1, "c": 137})
    assert not ok["fail"]


def test_the_verdict_combination():
    f, p = {"fail": True}, {"fail": False}
    assert fu.verdict_from({20: f, 21: f, 22: f})[0] == "FAIL"
    assert fu.verdict_from({20: p, 21: p, 22: p})[0] == "PASS"
    assert fu.verdict_from({20: f, 21: p, 22: f})[0] == "INCONCLUSIVE"
    assert fu.verdict_from({20: p, 21: p, 22: f})[0] == "INCONCLUSIVE"


def test_the_p3c_count_is_the_2a_formula():
    rng = np.random.default_rng(3)
    a = 0.35 * np.exp(rng.normal(0, 0.01, (5, 2000)))
    b = a * np.exp(rng.normal(0, 0.01, (5, 2000)))
    assert fu.p3c_count(a, b) == mr.p3c_flags(a, b)["flagged"] == fu.flagged_points(a, b).size


def test_the_plan_order(counted):
    keys = [j.key for j in sorted(fu.plan(), key=lambda j: j.order)]
    assert keys[:5] == ["s20_G1.00", "s20_G1.45", "s20_G2.00", "s20_G1.45_t2", "s20_G1.45_t3"]
    assert len(keys) == 15 and keys[5].startswith("s21") and keys[10].startswith("s22")


def test_the_guard(counted, monkeypatch):
    monkeypatch.setattr(fu.provenance, "git_info",
                        lambda repo: {"complete": False, "commit": "x", "dirty": True, "notes": ["dirty"]})
    with pytest.raises(SystemExit, match="dirty"):
        fu.guard()
    monkeypatch.setattr(fu.provenance, "git_info",
                        lambda repo: {"complete": True, "commit": "c1", "dirty": False, "notes": []})
    fu.guard()
    fu.guard()
    monkeypatch.setattr(fu.provenance, "git_info",
                        lambda repo: {"complete": True, "commit": "c2", "dirty": False, "notes": []})
    with pytest.raises(SystemExit, match="different code"):
        fu.guard()
