"""The wall-clock campaign estimate (CLAUDE.md §13 D1; §14 E11, F1-F4).

The estimator decides nothing; these tests pin its run counts to the run plan
§14 fixes, so the reported hours describe the campaign that would actually run.
"""

from __future__ import annotations

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import benchmark, config  # noqa: E402
from sage_testkit import BASELINE_CONFIG  # noqa: E402

MEASURED = dict(
    workers=3,
    build_seconds={2000: 1.0, 5000: 3.0},
    finalise_seconds=10.0,
    fit_seconds=3.0,
    checkpoint_bins=250,
)
MS_PER_BIN = {2000: 45.0, 5000: 180.0}


def _estimate(**kwargs):
    cfg = config.load(BASELINE_CONFIG)
    return benchmark.campaign_estimate(MS_PER_BIN, cfg, **MEASURED, **kwargs)


def _runs(estimate, prefix):
    found = [v["runs"] for k, v in estimate["phase_c"]["breakdown"].items()
             if k.startswith(prefix)]
    assert len(found) == 1, (prefix, list(estimate["phase_c"]["breakdown"]))
    return found[0]


def test_run_counts_follow_the_f1_to_f4_plan():
    est = _estimate(grid_size=25, run_length_bins=20000, window_values=3)
    assert est["units"].startswith("wall-clock hours")
    assert est["band_values"] == 7, "the window plus 2 grid steps either side (F2)"
    assert _runs(est, "C1 excitable") == 3 * 25
    assert _runs(est, "C1 linear") == 3, "one scaled run per seed (F1), not one per G"
    assert _runs(est, "C2 excitable") == 3 * 7
    assert _runs(est, "C2 linear") == 3
    assert _runs(est, "C3 finite size (N0=2,000") == 3 * 25
    assert _runs(est, "C4 heterogeneity") == 3 * 7
    assert est["phase_a"]["runs"] == 46
    assert est["n_max"] is None, "the N_max leg is left out while OQ-48 is open"


def test_the_band_is_clipped_to_the_grid_and_f2_has_a_no_window_case():
    narrow_grid = _estimate(grid_size=5, run_length_bins=5000, window_values=3)
    assert narrow_grid["band_values"] == 5

    no_window = _estimate(grid_size=25, run_length_bins=5000, window_values=0)
    assert no_window["band_values"] == 5, "F2: 5 diagnostic G values when no seed has a window"

    extended = _estimate(grid_size=25, run_length_bins=5000, window_values=3,
                         c4_extra_values=4)
    assert _runs(extended, "C4 heterogeneity") == 3 * 11, "F3's extension rule"
    assert _runs(extended, "C2 excitable") == 3 * 7


def test_the_hours_are_runs_times_cost_over_workers():
    est = _estimate(grid_size=10, run_length_bins=5000, window_values=1)
    c3 = est["phase_c"]["breakdown"]["C3 finite size (N0=2,000, every grid G)"]
    tail = config.require(config.load(BASELINE_CONFIG), "run.undriven_tail_bins")  # 2,000 (§15.3 U3)
    bins = 5000 + 5000 // 9 + tail
    per_run = (bins * 45.0 / 1000.0 + 1.0 + 10.0) / 3600.0
    assert abs(c3["hours_per_run"] - per_run) < 1e-12
    assert abs(c3["wall_hours"] - 30 * per_run / 3) < 1e-12
    total = sum(v["wall_hours"] for v in est["phase_c"]["breakdown"].values())
    assert abs(est["phase_c"]["wall_hours"] - total) < 1e-12
    assert est["within_budget"] == (total <= 150.0)


def test_the_run_length_defaults_to_the_fixed_20000_bins():
    """§14.2: Phase C runs are 20,000 bins after the transient; D3a no longer chooses."""
    default = _estimate(grid_size=10, window_values=1)
    explicit = _estimate(grid_size=10, run_length_bins=20000, window_values=1)
    assert default["run_length_bins"] == 20000
    assert default["phase_c"]["wall_hours"] == explicit["phase_c"]["wall_hours"]


def test_an_n_max_leg_is_added_only_when_asked_for():
    est = _estimate(grid_size=25, run_length_bins=5000, window_values=7, n_max=20000)
    assert _runs(est, "C3 finite size (N0=20,000") == 3 * 9, "at most 9 values at N_max"
