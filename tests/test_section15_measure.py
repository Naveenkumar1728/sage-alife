"""§15 D2, D3, D6, N1, N4: m_direct, saturation, m-hat validity, early stopping.

* m_direct = 1 - (poked fires) / (all events), over the driven bins after the
  transient, with a delete-one-block jackknife interval (§15 D2, N1);
* m-hat stays reported, with its validity check (MR amplitude more than 2 SE
  above zero), and a G where the two differ by more than 0.05 is flagged;
* saturated = mean firing fraction above 0.8 x the ceiling bin / (n_ref + 1),
  self-sustaining = no run of 10 empty bins in the undriven tail (§15 D3);
* early stopping by m_direct's interval or by saturation (§15 N4);
* the §14 F5 power check is part of every slow-drive run's measurement (§15 D6).
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, measure, runner  # noqa: E402
from sage_testkit import BASELINE_CONFIG, assert_raises  # noqa: E402


# --------------------------------------------------------------------------
# m_direct and its interval
# --------------------------------------------------------------------------


def test_m_direct_is_one_minus_pokes_over_events_after_the_transient():
    activity = np.array([100, 100, 10, 10, 10, 10, 10, 10, 10, 10])
    poked = np.array([100, 100, 1, 2, 3, 4, 5, 6, 7, 8])
    result = measure.direct_branching_ratio(activity, poked, transient_fraction=0.2,
                                            blocks=4)
    assert result["n_bins"] == 8 and result["events"] == 80 and result["poked_fires"] == 36
    assert abs(result["m"] - (1 - 36 / 80)) < 1e-15


def test_the_interval_is_the_delete_one_block_jackknife_with_t9():
    from scipy.stats import t

    rng = np.random.default_rng(1)
    activity = rng.integers(5, 15, size=1000)
    poked = rng.integers(0, 5, size=1000)
    result = measure.direct_branching_ratio(activity, poked, transient_fraction=0.0,
                                            blocks=10)
    blocks_a = activity.reshape(10, -1).sum(axis=1)
    blocks_p = poked.reshape(10, -1).sum(axis=1)
    leave = 1 - (blocks_p.sum() - blocks_p) / (blocks_a.sum() - blocks_a)
    se = np.sqrt(9 / 10 * np.sum((leave - leave.mean()) ** 2))
    assert abs(result["jackknife_stderr"] - se) < 1e-14
    assert abs(result["ci_half_width"] - t.ppf(0.975, 9) * se) < 1e-14
    assert abs(result["ci_low"] - (result["m"] - result["ci_half_width"])) < 1e-15
    assert "provisionally" in result["ci_note"]


def test_m_direct_recovers_a_known_branching_ratio():
    for m_true in (0.90, 0.99):
        activity, external = measure.synthetic_driven_branching(m_true, 22222, 2.38, seed=4)
        result = measure.direct_branching_ratio(activity, external, transient_fraction=0.1,
                                                blocks=10)
        assert abs(result["m"] - m_true) < 4 * result["ci_half_width"] + 1e-3, result
        assert result["ci_half_width"] < 0.01


def test_m_direct_of_a_silent_series_is_not_estimable():
    result = measure.direct_branching_ratio(np.zeros(100), np.zeros(100),
                                            transient_fraction=0.1, blocks=10)
    assert result["m"] is None and result["estimable"] is False
    assert_raises(measure.MeasureError, measure.direct_branching_ratio, np.zeros(10),
                  np.zeros(9), transient_fraction=0.0, blocks=2)


def test_pure_poke_noise_reads_m_direct_zero():
    """The pilot's dead runs: every event a poke. m-hat read 0.998; m_direct reads 0."""
    rng = np.random.default_rng(2)
    pokes = rng.poisson(2.4, size=5555)
    result = measure.direct_branching_ratio(pokes, pokes, transient_fraction=0.1, blocks=10)
    assert result["m"] == 0.0


# --------------------------------------------------------------------------
# m-hat validity (§15 D2)
# --------------------------------------------------------------------------


def _m_hat(series, z=2.0):
    return measure.branching_ratio(series, transient_fraction=0.1, max_lag_bins=500,
                                   bootstrap_trials=10, bootstrap=20, seed=1, validity_z=z)


def test_mr_validity_accepts_a_real_branching_series_and_rejects_noise():
    activity, _ = measure.synthetic_driven_branching(0.95, 5555, 2.38, seed=7)
    good = _m_hat(activity).diagnostics["validity"]
    assert good["valid"] is True and good["amplitude_over_stderr"] > 2.0

    noise = np.random.default_rng(3).poisson(2.4, size=5555)
    bad = _m_hat(noise).diagnostics["validity"]
    assert bad["valid"] is False

    silent = _m_hat(np.zeros(5555)).diagnostics["validity"]
    assert silent["valid"] is False


def test_the_disagreement_flag():
    cfg = config.load(BASELINE_CONFIG)
    hat = {"m": 0.98, "converged": True, "diagnostics": {"validity": {"valid": True}}}
    flagged = runner._m_comparison(cfg, {"m": 0.36}, hat)
    assert flagged["flagged"] is True and abs(flagged["difference"] + 0.62) < 1e-12
    quiet = runner._m_comparison(cfg, {"m": 0.97}, hat)
    assert quiet["flagged"] is False
    missing = runner._m_comparison(cfg, {"m": None}, hat)
    assert missing["flagged"] is None


# --------------------------------------------------------------------------
# Saturation (§15 D3)
# --------------------------------------------------------------------------


def test_saturation_is_measured_against_the_real_ceiling():
    ceiling = 28 / 142
    low = measure.saturation(0.79 * ceiling, 28, 141, 0.8)
    high = measure.saturation(0.81 * ceiling, 28, 141, 0.8)
    assert abs(low["ceiling"] - ceiling) < 1e-15
    assert low["saturated"] is False and high["saturated"] is True
    # The pilot's saturated runs sat at 17.8-19.72%: saturated under §15 D3.
    assert measure.saturation(0.178, 28, 141, 0.8)["saturated"] is True


# --------------------------------------------------------------------------
# Early stopping (§15 N4)
# --------------------------------------------------------------------------


def _check(activity, poked):
    ceiling = 28 / 142
    below = config.require(config.load(BASELINE_CONFIG), "run.early_stop_below")
    assert below == 0.5, "§15.2 T6"
    return runner._early_stop_check(activity, poked, 0.1, 10, below, 2000, 0.8 * ceiling, 2000)


def test_early_stopping_on_a_low_m_direct_interval():
    rng = np.random.default_rng(5)
    pokes = rng.poisson(2.4, size=3000)
    reason = _check(pokes + rng.poisson(0.2, size=3000), pokes)  # m_direct about 0.08
    assert reason is not None and "m_direct interval entirely below 0.5" in reason


def test_early_stopping_on_saturation_over_the_last_2000_bins():
    pokes = np.full(3000, 2)
    activity = np.full(3000, 380)  # 19% of 2,000 points per bin: above 0.8 x 19.72%
    activity[:1000] = 5  # a quiet start does not matter: only the last 2,000 bins count
    reason = _check(activity, pokes)
    assert reason is not None and "0.8 x the ceiling" in reason


def test_no_early_stop_between_0_5_and_the_edge():
    """§15.2 T6: an m_direct interval around 0.84 (the lowest edge seen) no longer stops."""
    activity, external = measure.synthetic_driven_branching(0.84, 3000, 2.38, seed=9)
    assert _check(activity, external) is None
    activity, external = measure.synthetic_driven_branching(0.6, 3000, 2.38, seed=9)
    assert _check(activity, external) is None


def test_no_early_stop_near_the_window():
    activity, external = measure.synthetic_driven_branching(0.97, 3000, 2.38, seed=8)
    assert _check(activity, external) is None


# --------------------------------------------------------------------------
# Through the runner: what every measurement.json now holds
# --------------------------------------------------------------------------


def test_a_run_reports_m_direct_saturation_and_tail_behaviour():
    cfg = config.load(BASELINE_CONFIG)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "run"
        spec = runner.RunSpec(
            run_id="r", leg="test", n0=300, gain=5.0, mode="excitable", seed=3,
            r_poke=20.0, bins_after_transient=450, tail_bins=40, early_stop=False,
            dev=True, folder=str(folder), reportable=False,
        )
        runner.execute_run(root, cfg, spec, root / "STOP")
        measured = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))
        frozen = runner.get_reference_constants(root, cfg, 300)

        direct = measured["m_direct"]
        driven = measured["bins_driven"]
        with np.load(folder / "series.npz") as archive:
            activity, poked = archive["activity"][:driven], archive["poked"][:driven]
        start = int(round(0.1 * driven))
        expected = 1 - poked[start:].sum() / activity[start:].sum()
        assert abs(direct["m"] - expected) < 1e-12
        assert direct["ci_low"] <= direct["m"] <= direct["ci_high"]

        sat = measured["saturation"]
        assert abs(sat["ceiling"] - frozen["bin_steps"] / (frozen["n_ref"] + 1)) < 1e-15
        assert sat["saturated"] == (measured["mean_firing_fraction"] > 0.8 * sat["ceiling"])
        tail = measured["undriven_tail"]
        # §15.1 P2: self-sustaining is network-level; the raw rule is still reported
        assert tail["raw_firing_never_stops"] == (tail["firing_persistence_bins"] >= tail["bins"])
        assert tail["self_sustaining"] == tail["network_quiet"]["self_sustaining"]
        assert tail["self_sustaining"] == (tail["network_quiet_onset_bins"] is None)
        assert tail["network_quiet"]["max_distinct_points"] == 0.01 * 300

        # §15.3 U1, U2: all activity counts; the class uses the frozen passive fade time
        assert tail["class"] in measure.TAIL_CLASSES
        assert tail["class"] == measure.classify_tail(tail["network_quiet_onset_bins"],
                                                      tail["fast_bins"])
        fade = runner.get_passive_fade(root, cfg, 300)
        assert tail["fast_bins"] == fade["fast_bins"] >= 1
        assert fade["calibration_seed"] == config.require(cfg, "calibration.reference_seed")
        assert "layout_tail" not in tail, "the T2 layout test is not part of a run (§15.3 U1)"
        assert not list(root.glob("layout_echo_*")), "no own-echo test in a run (§15.3 U1)"

        pace = measured["pacemakers"]
        events = runner.read_events(folder)
        bins = events[:, 1] // frozen["bin_steps"]
        tail_counts = np.bincount(events[bins >= driven, 0], minlength=300)
        minimum = int(np.ceil(0.1 * tail["bins"]))  # §15.3 U1: 0.1 firings per tail bin
        assert pace["points"] == np.flatnonzero(tail_counts >= minimum).tolist()
        assert pace["count"] == len(pace["points"]) == len(pace["thresholds"])
        if pace["count"] == 0:
            assert pace["m_direct_without_pacemakers"]["m"] == direct["m"]
            assert pace["share_of_driven_events"] == 0.0
        assert "validity" in measured["branching_ratio"]["diagnostics"]
        comparison = measured["m_comparison"]
        if comparison["flagged"] is not None:
            assert comparison["flagged"] == (abs(comparison["difference"]) > 0.05)


def test_a_slow_drive_run_carries_the_criterion_5_power_check():
    """§15 D6: the power check is wired into finalise_run for slow-drive runs."""
    cfg = config.load(BASELINE_CONFIG)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "slow"
        spec = runner.RunSpec(
            run_id="slow", leg="test", n0=300, gain=2.2, mode="excitable", seed=3,
            r_poke=config.require(cfg, "run.slow_drive_r_poke"), bins_after_transient=900,
            tail_bins=40, early_stop=False, dev=True, folder=str(folder), reportable=False,
        )
        runner.execute_run(root, cfg, spec, root / "STOP")
        measured = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))
        power = measured["criterion_5_power"]
        if power["computed"]:
            assert power["n_synthetic"] == config.require(cfg, "measure.criterion5_power_samples")
            assert power["underpowered"] == (power["power"] < 0.80)
        else:
            assert "avalanches" in power["note"]
        # its seed is recorded with the run's other seeds (seeds.json, IC-13)
        assert runner._run_seeds(spec)["criterion_5_power"] == 3 + runner._POWER_SEED_OFFSET


# --------------------------------------------------------------------------
# §15.1 P2, P3: network-quiet stretches and pacemakers
# --------------------------------------------------------------------------


def test_one_pacemaker_does_not_make_a_tail_self_sustaining():
    """The Pilot A2 case: a single point firing every 5 bins for the whole tail."""
    bins = np.arange(0, 1000, 5)
    points = np.zeros(bins.size, dtype=np.int64)
    quiet = measure.network_quiet(points, bins, 1000, 5000, window=10, max_fraction=0.01)
    assert quiet["onset_bins"] == 0 and quiet["self_sustaining"] is False
    assert quiet["quiet_stretches"] == quiet["stretches_examined"] == 991
    assert list(measure.pacemakers(points, 5000, 100)) == [0]


def test_network_level_firing_is_self_sustaining():
    rng = np.random.default_rng(1)
    bins = np.repeat(np.arange(1000), 40)
    points = rng.integers(0, 2000, size=bins.size)
    quiet = measure.network_quiet(points, bins, 1000, 2000, window=10, max_fraction=0.01)
    assert quiet["self_sustaining"] is True and quiet["onset_bins"] is None
    assert quiet["largest_distinct_points_in_a_stretch"] > 20


def test_the_quiet_threshold_counts_distinct_points_and_is_inclusive():
    # exactly 20 distinct points in every stretch at N0 = 2,000: at most 1% -> quiet
    bins = np.repeat(np.arange(100), 2)
    points = np.tile(np.arange(20), 10)  # 20 points, each firing once every 10 bins
    quiet = measure.network_quiet(points, bins, 100, 2000, window=10, max_fraction=0.01)
    assert quiet["largest_distinct_points_in_a_stretch"] == 20
    assert quiet["onset_bins"] == 0
    # 21 points cycling through 3 events per bin: every stretch holds all 21
    more_bins = np.repeat(np.arange(100), 3)
    more = np.tile(np.arange(21), 15)[:300]
    loud = measure.network_quiet(more, more_bins, 100, 2000, window=10, max_fraction=0.01)
    assert loud["largest_distinct_points_in_a_stretch"] == 21
    assert loud["self_sustaining"] is True


def test_the_quiet_onset_is_the_first_quiet_start_after_the_pokes_stop():
    # network-wide activity for the first 37 bins, then silence
    rng = np.random.default_rng(2)
    bins = np.repeat(np.arange(37), 50)
    points = rng.integers(0, 2000, size=bins.size)
    quiet = measure.network_quiet(points, bins, 1000, 2000, window=10, max_fraction=0.01)
    # the first stretch with at most 20 distinct points starts once the last busy
    # bins have left it
    assert 28 <= quiet["onset_bins"] <= 37


def test_the_pacemaker_summary_removes_their_events_from_m_direct():
    cfg = config.load(BASELINE_CONFIG)
    spec = runner.RunSpec(run_id="x", leg="t", n0=10, gain=1.0, mode="excitable", seed=1,
                          r_poke=20.0, bins_after_transient=90, tail_bins=200,
                          early_stop=False, dev=True)
    driven = 100
    rows = []
    # point 7 fires every bin of the run (a pacemaker), point 1 is poked every bin,
    # point 2 fires (not poked) every second driven bin
    for b in range(driven + 200):
        rows.append((7, b * 10, 0))
        if b < driven:
            rows.append((1, b * 10 + 1, 1))
            if b % 2 == 0:
                rows.append((2, b * 10 + 2, 0))
    events = np.array(rows, dtype=np.int64)
    bins = events[:, 1] // 10
    activity = np.bincount(bins, minlength=driven + 200)
    poked = np.bincount(bins[events[:, 2] == 1], minlength=driven + 200)
    theta = np.linspace(0.5, 1.5, 10)
    out = runner._pacemaker_summary(cfg, spec, activity, poked, events, bins, driven, 200,
                                    theta, 0.1)
    assert out["count"] == 1 and out["points"] == [7]
    assert out["thresholds"] == [round(float(theta[7]), 4)]
    assert out["tail_events_each"] == [200]
    assert abs(out["share_of_driven_events"] - 100 / 250) < 1e-12
    # without point 7: pokes 90, events 90 + 45 after the transient
    assert abs(out["m_direct_without_pacemakers"]["m"] - (1 - 90 / 135)) < 1e-12


# --------------------------------------------------------------------------
# OQ-73 (§15.7): a run whose avalanche fit is impossible is "not fitted", with its reason
# --------------------------------------------------------------------------

def _sizes(counts):
    """Avalanche sizes from {size: how many}, in a fixed shuffled order."""
    values = np.concatenate([np.full(n, s, dtype=np.int64) for s, n in counts.items()])
    return np.random.default_rng(0).permutation(values)


# The C2 linear control at G = 1.00, seed 1 (26 Oct 2026): sizes 1, 2 and 3 only.
_THREE_SIZES = {1: 874, 2: 38, 3: 3}


def test_powerlaw_itself_cannot_fit_three_distinct_sizes():
    """The cause of the crash: powerlaw finds no x_min and its fit has no data."""
    import warnings

    import powerlaw

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = powerlaw.Fit(_sizes(_THREE_SIZES).astype(float), discrete=True, verbose=False)
        assert not np.isfinite(fit.xmin)
        assert_raises(ValueError, lambda: fit.power_law.alpha)


def test_an_unfittable_run_is_not_fitted_with_its_reason():
    """§15.7 option (A): recorded as not fitted (no crash); no pass-test fields at all."""
    result = measure.fit_avalanche_sizes(_sizes(_THREE_SIZES))
    assert result["fitted"] is False
    assert result["n_avalanches"] == sum(_THREE_SIZES.values())
    assert result["n_distinct_sizes"] == 3
    assert result["note"].startswith("not fittable")
    assert "passes_criterion_5_test" not in result, "not evaluated, not 'does not hold'"
    # Surrogates and power-check samples read the pass test with a False default.
    assert result.get("passes_criterion_5_test", False) is False


def test_unfittable_durations_and_power_check_do_not_crash():
    """The same shared function serves durations and the power check."""
    durations = measure.fit_avalanche_durations(_sizes(_THREE_SIZES))
    assert durations["fitted"] is False and "passes_criterion_5_test" not in durations
    power = measure.criterion_5_power(_sizes(_THREE_SIZES), n_synthetic=5, power_min=0.8,
                                      seed=1)
    assert power["computed"] is False and power["note"].startswith("not fittable")


def test_four_distinct_sizes_still_fit():
    """Seed 2's control at G = 1.00 (sizes 1-4) fitted before the fix and still does."""
    result = measure.fit_avalanche_sizes(_sizes({1: 850, 2: 56, 3: 3, 4: 1}))
    assert result["fitted"] is True and np.isfinite(result["alpha"])
    assert "passes_criterion_5_test" in result
