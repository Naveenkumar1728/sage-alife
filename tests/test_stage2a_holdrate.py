"""Stage 2a, 5 Nov 2026 (OQ-102): the hold-rate dev runs.

* ``lifetime``: the exponential estimate and its exact chi-square interval, with and
  without deaths; censored tails count their full length.
* ``hold_share``: the exact (Clopper-Pearson) interval.
* ``guard``: the anti-cheat guard's share of points and silent regions in a tail's
  last bins.
* ``over``: each setting differs from the base only where declared, and B1's numbers
  stay inside their declared half/double range.
* ``plan``: 50 tails per setting (25 new for the base), every tail waits for both checks.

The script itself is smoke-run at tiny lengths (SAGE_HR_SMOKE=1).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import stats

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parent / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage2a_holdrate_2026_11_05 as hr  # noqa: E402


def test_lifetime_one_death_matches_the_chi_square_interval():
    onsets = [None] * 24 + [1393]
    r = hr.lifetime(onsets, 2000)
    exposure = 24 * 2000 + 1393
    assert r["went_out"] == 1 and r["exposure_bins"] == exposure
    assert np.isclose(r["mean_lifetime_bins"], exposure)
    lo = exposure / (0.5 * stats.chi2.ppf(0.975, 4))
    hi = exposure / (0.5 * stats.chi2.ppf(0.025, 2))
    assert np.allclose(r["interval_bins"], [lo, hi])
    assert np.isclose(r["per_tail_hold_from_lifetime"], np.exp(-2000 / exposure))
    assert r["per_tail_hold_interval"][0] < r["per_tail_hold_from_lifetime"] < r["per_tail_hold_interval"][1]


def test_lifetime_no_death_gives_only_a_lower_bound():
    r = hr.lifetime([None] * 50, 2000)
    assert r["went_out"] == 0 and r["mean_lifetime_bins"] is None
    assert r["interval_bins"][1] is None
    assert np.isclose(r["interval_bins"][0], 100_000 / (0.5 * stats.chi2.ppf(0.975, 2)))
    assert r["per_tail_hold_interval"][1] == 1.0


def test_lifetime_reproduces_the_4_nov_table():
    # 4 Nov report: target 0.40, 1 out of 25 (onset 1393): 49,000 (8,900-1,950,000)
    r = hr.lifetime([None] * 24 + [1393], 2000)
    assert round(r["mean_lifetime_bins"], -3) == 49_000
    assert round(r["interval_bins"][0], -2) == 8_800 or round(r["interval_bins"][0], -2) == 8_900
    assert 1.9e6 < r["interval_bins"][1] < 2.0e6


def test_hold_share_clopper_pearson():
    r = hr.hold_share(24, 25)
    assert np.isclose(r["share"], 0.96)
    assert np.allclose(r["interval"], [stats.beta.ppf(0.025, 24, 2), stats.beta.ppf(0.975, 25, 1)])
    assert hr.hold_share(50, 50)["interval"][1] == 1.0
    assert hr.hold_share(0, 10)["interval"][0] == 0.0


def test_guard_counts_points_and_silent_regions_in_the_last_bins():
    region = np.array([0, 0, 1, 1, 2, 2])
    names = ["a", "b", "c"]
    points = np.array([0, 1, 2, 4, 5])
    bins = np.array([1990, 1500, 1995, 100, 1999])
    g = hr.guard(points, bins, 2000, region, names, last=500)
    # in bins 1500-1999: points 0, 1, 2, 5 fire (4 of 6); region b has point 2; none silent
    assert np.isclose(g["share_of_points_firing"], 4 / 6)
    assert g["silent_regions"] == []
    g = hr.guard(points, bins, 2000, region, names, last=100)
    # in bins 1900-1999: points 0, 2, 5 -> every region has one
    assert np.isclose(g["share_of_points_firing"], 3 / 6) and g["silent_regions"] == []
    g = hr.guard(np.array([0]), np.array([1999]), 2000, region, names, last=100)
    assert g["silent_regions"] == ["b", "c"]


def test_settings_differ_from_the_base_only_where_declared():
    base = hr.over("t0.40")
    expect = {"t0.45": {"homeostasis.target_rate": 0.45}, "t0.50": {"homeostasis.target_rate": 0.50}}
    for name, diff in expect.items():
        o = hr.over(name)
        assert {k for k in o if o[k] != base.get(k)} == set(diff)
        assert all(o[k] == v for k, v in diff.items())
    b1 = hr.over("B1")
    assert b1["calming.enabled"] and not b1["calming.strike_excites"]
    assert {k for k in b1 if base.get(k) != b1[k]} == {k for k in b1 if k.startswith("calming.")}
    assert b1["homeostasis.target_rate"] == base["homeostasis.target_rate"]
    for name, key in (("B1_dur2", "calming.duration_rest_periods"), ("B1_raise1", "calming.raise")):
        o = hr.over(name)
        assert {k for k in o if o[k] != b1[k]} == {key}
        assert o[key] == 2 * b1[key]  # the declared "double" (STAGE2_SPEC.md §7.3)
    if not hr.SMOKE:
        assert hr.over("B1_dur2")["calming.duration_rest_periods"] == 2.0
        assert hr.over("B1_raise1")["calming.raise"] == 1.0
        assert b1["calming.fraction"] == 0.2 and b1["calming.reach_amplitude"] == 0.1


def test_plan_has_50_tails_per_setting_and_every_tail_waits_for_the_checks(monkeypatch, tmp_path):
    monkeypatch.setattr(hr, "OUT", tmp_path / "out")
    monkeypatch.setattr(hr, "GATE_BASE", tmp_path / "out" / "checks" / "a.json")
    monkeypatch.setattr(hr, "GATE_B1", tmp_path / "out" / "checks" / "b.json")
    monkeypatch.setattr(hr, "GATES", (hr.GATE_BASE, hr.GATE_B1))
    monkeypatch.setattr(hr, "SMOKE", False)
    jobs = hr.plan()
    tails = [j for j in jobs if j.fn == "tail_job" and not j.key.startswith("check")]
    runs = [j for j in jobs if j.fn == "a6_run_job"]
    assert {j.args[0] for j in runs} == {"t0.45", "t0.50", "B1_dur2", "B1_raise1"}
    assert all(j.long for j in runs)
    per = {n: sum(j.args[0] == n for j in tails) for n in hr.NAMES}
    assert per == {"t0.45": 50, "t0.50": 50, "B1": 50, "B1_dur2": 50, "B1_raise1": 50,
                   "t0.40": 25}
    assert all(set(hr.GATES) <= set(j.deps) for j in tails + runs)
    assert not any(j.args[2] in hr.OLD_BASE_OFFSETS for j in tails if j.args[0] == "t0.40")
    checks = [j for j in jobs if j.key.startswith("check")]
    assert len(checks) == 2 and all(j.tier == 0 for j in checks)
    # the targets and B1 at its base numbers come before the other B1 settings
    first = {j.args[0] for j in tails + runs if j.tier <= 2}
    assert first == {"t0.45", "t0.50", "B1"}
    only = hr.plan(("t0.45",))
    assert {j.args[0] for j in only if not j.key.startswith("check")} == {"t0.45"}
