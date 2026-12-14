"""Candidate validity checks for m-hat, tried on real and synthetic series (OQ-57, OQ-58).

    python scripts/validity_candidates.py --out reports/validity_candidates.json

Proposal material only. Nothing in the estimator, the criteria or the
pre-registration is changed, and no simulation is run: the pilot's (and the fine
scan's) recorded series are read, and synthetic branching series are generated.

The question: when does the MR fit reflect real propagation, so that a G may
count toward a window? Each candidate is a yes/no test on one run:

* **amplitude (curve-fit)** -- the fitted amplitude b of r_k = b * m^k is more
  than 2 of its own curve-fit standard errors above zero.
* **amplitude (trials)** -- b fitted separately on each of the 10 trials is
  above zero by a one-sided t-test at p < 0.05.
* **mre: r_k > 0** -- mrestimator's own ``_c_rk_greater_zero`` (a t-test that the
  coefficients are above zero, at the package's default level).
* **mre: fits agree** -- mrestimator's own ``_c_fits_consistent``: the time
  constants from the exponential fit and the exponential-with-offset fit agree
  within each other's bootstrap quantiles (bootstrap over the 10 trials).
* **share not poked >= s** -- at least a share s of the events after the
  transient were not pokes.
* **not saturated <= f** -- the mean firing fraction is at most f times the real
  ceiling, bin_steps / (n_ref + 1), instead of the unreachable 20%.

Every series goes through Sage's own preparation first: the first 10% of the
driven bins dropped, lag limit min(500, trial length // 2), 10 trials.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import json
import logging
import sys
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config  # noqa: E402

SHARE_LEVELS = (0.5, 0.8, 0.9)
SATURATION_LEVELS = (0.5, 0.8, 0.9)
SYNTHETIC_M = (0.90, 0.95, 0.99, 1.02)
SYNTHETIC_LENGTHS = (5000, 20000)
TRANSIENT_DIVISOR = 9
Z_AMPLITUDE = 2.0
P_TRIALS = 0.05


def _quiet():
    return contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())


def checks(activity, poked, n_points, ceiling_fraction, settings, seed):
    """Every candidate, on one driven series. Returns a flat dict."""
    import mrestimator as mre
    from mrestimator import utility as mre_utility
    from scipy import stats

    mre.disable_progressbar()
    logging.getLogger("mrestimator").setLevel(logging.CRITICAL)
    activity = np.asarray(activity, dtype=np.float64)
    poked = np.asarray(poked, dtype=np.float64)
    start = int(round(settings["transient_fraction"] * activity.shape[0]))
    x, driven_pokes = activity[start:], poked[start:]
    trials = settings["bootstrap_trials"]
    trial_length = x.size // trials
    lag_limit = int(max(2, min(settings["max_lag_bins"], trial_length // 2)))
    steps = (1, lag_limit)

    out = {"n_bins": int(x.size), "mean_activity": float(x.mean())}
    total = float(x.sum())
    out["share_not_poked"] = float(1.0 - driven_pokes.sum() / total) if total else 0.0
    firing_fraction = float(x.mean() / n_points)
    out["firing_fraction"] = firing_fraction
    out["fraction_of_ceiling"] = firing_fraction / ceiling_fraction
    for level in SHARE_LEVELS:
        out[f"share_not_poked>={level:g}"] = bool(out["share_not_poked"] >= level)
    for level in SATURATION_LEVELS:
        out[f"not_saturated<={level:g}"] = bool(out["fraction_of_ceiling"] <= level)

    names = ("amplitude_curve_fit", "amplitude_trials", "mre_rk_greater_zero",
             "mre_fits_agree")
    if total == 0.0 or x.std() == 0.0:
        out.update({name: False for name in names})
        out.update({"m_hat": None, "amplitude": None})
        return out

    o, e = _quiet()
    with o, e, warnings.catch_warnings():
        warnings.simplefilter("ignore")
        single = mre.coefficients(mre.input_handler(x), steps=steps, dt=1, dtunit="bin",
                                  method="ts")
        fit = mre.fit(single, fitfunc=mre.f_exponential)
        out["m_hat"] = float(fit.mre)
        amplitude = float(fit.popt[1])
        out["amplitude"] = amplitude
        variance = fit.pcov[1][1] if fit.pcov is not None else np.nan
        error = float(np.sqrt(variance)) if np.isfinite(variance) and variance >= 0 else np.nan
        out["amplitude_stderr"] = error if np.isfinite(error) else None
        out["amplitude_curve_fit"] = bool(
            np.isfinite(error) and error > 0 and amplitude / error > Z_AMPLITUDE
        )
        out["mean_abs_rk"] = float(np.mean(np.abs(single.coefficients)))
        out["r_1"] = float(single.coefficients[0])
        out["rsquared"] = float(fit.rsquared) if fit.rsquared is not None else None

        passed, _, p_value = mre_utility._c_rk_greater_zero(single)
        out["mre_rk_greater_zero"] = bool(passed)
        out["mre_rk_greater_zero_p"] = float(p_value)

        trimmed = x[: trial_length * trials].reshape(trials, -1)
        split = mre.coefficients(mre.input_handler(trimmed), steps=steps, dt=1, dtunit="bin",
                                 method="ts", numboot=settings["bootstrap_samples"], seed=seed)
        per_trial = []
        for trial in split.trialcrs:
            try:
                per_trial.append(float(mre.fit(trial, fitfunc=mre.f_exponential).popt[1]))
            except Exception:  # noqa: BLE001 - a trial that cannot be fitted is a failed trial
                per_trial.append(np.nan)
        per_trial = np.asarray(per_trial)
        usable = per_trial[np.isfinite(per_trial)]
        if usable.size >= 3 and usable.std() > 0:
            t_value, p_two = stats.ttest_1samp(usable, 0.0)
            out["amplitude_trials"] = bool(t_value > 0 and p_two / 2 < P_TRIALS)
        else:
            out["amplitude_trials"] = False
        out["amplitude_trials_median"] = float(np.median(usable)) if usable.size else None

        try:
            exponential = mre.fit(split, fitfunc=mre.f_exponential,
                                  numboot=settings["bootstrap_samples"], seed=seed)
            offset = mre.fit(split, fitfunc=mre.f_exponential_offset,
                             numboot=settings["bootstrap_samples"], seed=seed)
            out["mre_fits_agree"] = bool(mre_utility._c_fits_consistent(exponential, offset))
            out["m_hat_with_offset"] = float(offset.mre)
        except Exception:  # noqa: BLE001
            out["mre_fits_agree"] = False
    return out


def synthetic_series(m, n_bins, drive, cap, seed):
    """A[t+1] ~ Poisson(m * A[t]) + Poisson(drive); the drive events are the 'pokes'.

    For m > 1 the activity is clipped at ``cap``, the most a substrate of this
    size can fire per bin; without a cap a supercritical process has no
    stationary series at all. Subcritical series are not clipped.
    """
    rng = np.random.default_rng(seed)
    activity = np.zeros(n_bins, dtype=np.int64)
    pokes = np.zeros(n_bins, dtype=np.int64)
    current = 0
    for index in range(n_bins):
        born = rng.poisson(m * current) if current else 0
        external = rng.poisson(drive)
        current = int(born + external)
        if m > 1.0 and current > cap:
            current = int(cap)
        activity[index] = current
        pokes[index] = min(external, current)
    return activity, pokes


CANDIDATES = (
    ["amplitude_curve_fit", "amplitude_trials", "mre_rk_greater_zero", "mre_fits_agree"]
    + [f"share_not_poked>={level:g}" for level in SHARE_LEVELS]
    + [f"not_saturated<={level:g}" for level in SATURATION_LEVELS]
)


def pass_rates(rows):
    return {name: float(np.mean([bool(r[name]) for r in rows])) for name in CANDIDATES}


def load_runs(root, settings, ceiling_by_n0):
    rows = []
    queue = json.loads((root / "queue.json").read_text(encoding="utf-8"))["runs"]
    for spec in queue:
        if spec.get("scaled_gains"):
            continue
        folder = Path(spec["folder"])
        if not (folder / "series.npz").is_file():
            continue
        status = json.loads((folder / "status.json").read_text(encoding="utf-8"))
        driven = int(status["driven_limit"])
        with np.load(folder / "series.npz") as archive:
            activity, poked = archive["activity"][:driven], archive["poked"][:driven]
        tail = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))
        row = checks(activity, poked, spec["n0"], ceiling_by_n0[spec["n0"]], settings,
                     spec["seed"])
        row.update({"run_id": spec["run_id"], "mode": spec["mode"], "G": spec["gain"],
                    "firing_persistence_bins":
                        tail.get("undriven_tail", {}).get("firing_persistence_bins")})
        rows.append(row)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    parser.add_argument("--roots", nargs="+", default=["runs", "runs/explore_2026-10-10"])
    parser.add_argument("--realisations", type=int, default=12)
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()

    cfg = config.load(args.config)
    settings = {
        "transient_fraction": config.require(cfg, "measure.transient_fraction"),
        "max_lag_bins": config.require(cfg, "measure.mr_max_lag_bins"),
        "bootstrap_trials": config.require(cfg, "measure.mr_bootstrap_trials"),
        "bootstrap_samples": config.require(cfg, "measure.mr_bootstrap_samples"),
    }
    reference = json.loads((REPO / "runs" / "reference_N2000.json").read_text(encoding="utf-8"))
    n0 = 2000
    ceiling = reference["bin_steps"] / (reference["n_ref"] + 1)
    bin_time = reference["bin_steps"] * reference["dt"]
    drives = {
        "fast drive (r_poke = 20)": config.require(cfg, "input.r_poke") * bin_time,
        "slow drive (r_poke = 0.5)": 0.5 * bin_time,
    }

    real = []
    for root in args.roots:
        root = Path(root)
        if (root / "queue.json").is_file():
            real.extend(load_runs(root, settings, {n0: ceiling}))

    synthetic = []
    for drive_name, drive in drives.items():
        for m in SYNTHETIC_M:
            for length in SYNTHETIC_LENGTHS:
                rows = []
                for realisation in range(args.realisations):
                    seed = int(1000 * m) * 100000 + length + realisation
                    activity, pokes = synthetic_series(
                        m, length + length // TRANSIENT_DIVISOR, drive, ceiling * n0, seed
                    )
                    row = checks(activity, pokes, n0, ceiling, settings, realisation)
                    rows.append(row)
                m_hats = [r["m_hat"] for r in rows if r["m_hat"] is not None]
                synthetic.append({
                    "drive": drive_name, "drive_per_bin": drive, "m": m, "length": length,
                    "realisations": len(rows),
                    "mean_m_hat": float(np.mean(m_hats)) if m_hats else None,
                    "mean_fraction_of_ceiling":
                        float(np.mean([r["fraction_of_ceiling"] for r in rows])),
                    "mean_share_not_poked":
                        float(np.mean([r["share_not_poked"] for r in rows])),
                    "pass_rates": pass_rates(rows),
                })
                print(f"synthetic {drive_name} m={m} L={length}: "
                      f"m_hat {synthetic[-1]['mean_m_hat']}, "
                      f"{synthetic[-1]['pass_rates']}", flush=True)

    payload = {
        "what": "Candidate validity checks for m-hat. Proposal material only.",
        "ceiling_firing_fraction": ceiling,
        "settings": settings,
        "candidates": CANDIDATES,
        "real_runs": real,
        "synthetic": synthetic,
    }
    Path(args.out).write_text(json.dumps(payload, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
