"""Stage 2a, 7 Nov 2026: the start check (G 1.00 and 1.45 at target 0.45, option A).

* the plan: the exact-match check first; two settling runs waiting for it; 50 tails
  waiting for their run;
* the stop layout: 43 hold stops in the settled half ending at the run's end, burst stops
  9, 17, 26, 34, 43;
* the settles measure and the P3c preview on synthetic data;
* hr.tail_job's new ``gain`` keyword defaults to G = 2.0 (earlier scripts unchanged).
"""

from __future__ import annotations

import inspect
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parent / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage2a_holdrate_2026_11_05 as hr  # noqa: E402
import stage2a_startcheck_2026_11_07 as sc  # noqa: E402


def test_plan(monkeypatch, tmp_path):
    monkeypatch.setattr(sc, "OUT", tmp_path)
    monkeypatch.setattr(sc, "GATE", tmp_path / "checks" / "g.json")
    jobs = sc.plan()
    check = [j for j in jobs if j.tier == 0]
    assert len(check) == 1 and check[0].args[:5] == (2.0, 1, 0, sc.GATE, sc.GATE_SAVED)
    runs = [j for j in jobs if j.fn == "run_job"]
    assert sorted(j.args[0] for j in runs) == [1.0, 1.45] and all(j.deps == (sc.GATE,) for j in runs)
    tails = [j for j in jobs if j.tier == 2]
    assert len(tails) == 50
    for g in (1.0, 1.45):
        mine = [j for j in tails if j.args[0] == g]
        assert len(mine) == 25 and all(j.deps == (sc.GATE, sc.run_folder(g) / "run.npz") for j in mine)
        assert {(j.args[1], j.args[2]) for j in mine} == {(s, o) for s in range(1, 6) for o in sc.OFFSETS}


def test_layout():
    lay = sc.layout(167_950)
    assert lay["half"] == 83_975 and len(lay["hold_stops"]) == 43
    assert lay["hold_stops"][-1] == 167_950 and lay["hold_stops"][0] > lay["half"]
    assert np.all(np.diff(lay["hold_stops"]) > 0)
    assert lay["burst_stops"] == [lay["hold_stops"][i - 1] for i in (9, 17, 26, 34, 43)]
    assert sc.run_bins(0.11908291, 10_000.0) == 167_950  # 2 tau_theta, as the 5 Nov run


def test_settles():
    n, bin_tu, tau, target = 100, 0.1, 1000.0, 0.5
    act = np.full(20_000, int(target * n * bin_tu))  # exactly on target: 5 per bin
    rec = np.array([[b, 1.0] for b in range(0, 20_001, 1000)], float)
    s = sc.settles(act, rec, 10_000, 20_000, n, bin_tu, tau, target)
    assert s["rate_over_target"] == 1.0 and s["settles"] and s["theta_log_drift_per_tau_theta"] == 0.0
    rec2 = rec.copy()
    rec2[:, 1] = np.exp(0.1 * rec2[:, 0] * bin_tu / tau)  # 10% per tau_theta
    s2 = sc.settles(act, rec2, 10_000, 20_000, n, bin_tu, tau, target)
    assert abs(s2["theta_log_drift_per_tau_theta"] - 0.1) < 1e-9 and not s2["settles"]
    s3 = sc.settles(act * 2, rec, 10_000, 20_000, n, bin_tu, tau, target)
    assert not s3["rate_within_5pct"]


def test_p3c_preview():
    rng = np.random.default_rng(1)
    base = rng.uniform(0.2, 0.5, 2000)
    a = base + rng.normal(0, 0.01, (5, 2000))
    b = base + rng.normal(0, 0.01, (5, 2000))
    same = sc.p3c_flags(a, b)
    assert 40 < same["flagged"] < 160  # about 5% by chance
    far = sc.p3c_flags(a, b + 0.1)
    assert far["flagged"] > 1900 and not far["within_limit"]


def test_tail_job_gain_defaults_to_2():
    sig = inspect.signature(hr.tail_job)
    assert sig.parameters["gain"].default is None
    assert "G if gain is None else gain" in inspect.getsource(hr.tail_job)
