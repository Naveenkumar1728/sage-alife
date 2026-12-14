"""Measurement (CLAUDE.md v2 §5; §13 D3b; §14 F5; §14.1 OQ-51; §14.2; §15 D2, D3).

Primary (§15 D2): the branching ratio **m_direct = 1 - (poked fires) / (all
events)** over the driven bins after the transient, with a block-jackknife
interval (§15 N1). Also reported: m̂ from the per-bin firing series via the MR
estimator (`mrestimator`), with its validity check (the fitted MR amplitude
more than 2 standard errors above zero). Secondary, on slow-drive runs only:
avalanche size and duration distributions, fitted by maximum likelihood
(`powerlaw`) and compared with exponential and lognormal.

Nothing here decides anything about the substrate. It reads recorded series and
returns numbers. The §7 criteria are applied elsewhere, against the frozen
pre-registration.

Two validation tests live beside this module and matter more than they look: the
MR pipeline is checked against a synthetic branching process of known m, and the
avalanche fitter against synthetic power-law and exponential samples. Both run
before either package is ever pointed at Sage data.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

import numpy as np

__all__ = [
    "MeasureError",
    "BranchingRatio",
    "CI_NOTE",
    "DIRECT_CI_NOTE",
    "branching_ratio",
    "direct_branching_ratio",
    "saturation",
    "network_quiet",
    "pacemakers",
    "classify_tail",
    "TAIL_CLASSES",
    "avalanches",
    "fit_avalanche_sizes",
    "fit_avalanche_durations",
    "discrete_power_law_sample",
    "criterion_5_power",
    "circular_shift_surrogates",
    "firing_persistence",
    "energy_persistence",
    "synthetic_branching_process",
    "synthetic_driven_branching",
]

_MIN_BINS_FOR_FIT = 64
_MIN_AVALANCHES_FOR_FIT = 50
_DECADES_MIN_POINTS = 2
_CI_PERCENTILES = (2.5, 97.5)
_HALF = 0.5
_DOUBLE = 2.0
_DEFAULT_BOOTSTRAP = 100
_MIN_TRIALS_FOR_BOOTSTRAP = 2
_MIN_LAG_LIMIT = 2  # the fit needs at least two lags
_LAG_TRIAL_DIVISOR = 2  # §14.1 (OQ-51): lags reach at most half a trial
_CI_QUANTILE = 0.975  # two-sided 95% (§14.1, OQ-51)


class MeasureError(Exception):
    """A measurement could not be made."""


@dataclass
class BranchingRatio:
    """m̂ with its confidence interval and the diagnostics the package reports."""

    m: float
    ci_low: float
    ci_high: float
    tau_bins: float
    n_bins: int
    converged: bool
    diagnostics: dict[str, Any]

    @property
    def half_width(self) -> float:
        return _HALF * (self.ci_high - self.ci_low)

    def as_dict(self) -> dict[str, Any]:
        return {
            "m": self.m,
            "ci_low": self.ci_low,
            "ci_high": self.ci_high,
            "ci_half_width": self.half_width,
            "ci_note": CI_NOTE,
            "tau_bins": self.tau_bins,
            "n_bins": self.n_bins,
            "converged": self.converged,
            "diagnostics": self.diagnostics,
        }


# §14.2 (OQ-55): every report of the interval carries this sentence. Since
# §15.1 N4 the m-hat interval is used for reporting only (early stopping uses
# m_direct's interval).
CI_NOTE = "nominal 95% interval; measured coverage about 93% (E7 re-run)"


def _as_float(value) -> float:
    """The package leaves some diagnostics as None; report NaN rather than crash."""
    return float(value) if value is not None else float("nan")


def _drop_transient(activity: np.ndarray, transient_fraction: float) -> np.ndarray:
    start = int(round(transient_fraction * activity.shape[0]))
    return activity[start:]


def branching_ratio(
    activity: np.ndarray,
    *,
    transient_fraction: float,
    max_lag_bins: int,
    bootstrap_trials: int,
    bootstrap: int = _DEFAULT_BOOTSTRAP,
    seed: int = 0,
    validity_z: float | None = None,
) -> BranchingRatio:
    """m̂ from the per-bin firing series (§5.1).

    ``activity`` is A_t, firing events per bin including poked fires. The first
    ``transient_fraction`` of bins is discarded.

    The **point estimate** is taken from the whole series as a single trial,
    which is what the run is. The **confidence interval** comes from the same
    series presented to the package as ``bootstrap_trials`` consecutive trials,
    because that is the only way mrestimator will bootstrap (OPEN_QUESTIONS.md
    OQ-46). The split is used for the interval only, never for the number the §7
    criteria are applied to.

    §14.1 (OQ-51) fixes two things explicitly:

    * **One lag limit for both fits:** ``min(max_lag_bins, trial length // 2)``,
      where the trial length is the series length divided by the number of
      trials. Every lag then fits inside half a trial.
    * **The interval's half-width** is ``t(0.975, df = k - 1) * sqrt(k / (k - 1))``
      times the package's bootstrap standard error, with k the number of trials:
      about 2.38 for the 10 trials Sage uses, in place of 1.96.

    §15 D2 adds a **validity check**: with ``validity_z`` given, m̂ counts as
    valid only if the fitted amplitude b of r_k = b * m^k is more than
    ``validity_z`` of its own curve-fit standard errors above zero. A flat line
    through noise (nothing to fit) has b near zero and fails it.
    """
    import mrestimator as mre

    series = np.asarray(_drop_transient(np.asarray(activity, dtype=np.float64),
                                        transient_fraction))
    if series.size < _MIN_BINS_FOR_FIT:
        raise MeasureError(
            f"only {series.size} bins after the transient; need at least {_MIN_BINS_FOR_FIT}"
        )
    if float(series.sum()) == 0.0:
        # A silent run. m is not estimable, and saying so is the honest answer.
        return BranchingRatio(
            m=0.0, ci_low=0.0, ci_high=0.0, tau_bins=0.0, n_bins=int(series.size),
            converged=False,
            diagnostics={"note": "no events after the transient; m is not estimable",
                         "validity": {"valid": False, "note": "no events"}},
        )

    trials = _usable_trials(series.size, bootstrap_trials)
    trial_length = series.size // trials
    lag_limit = int(max(_MIN_LAG_LIMIT, min(max_lag_bins, trial_length // _LAG_TRIAL_DIVISOR)))
    steps = (1, lag_limit)
    # The package chats to stdout; Sage outputs numbers only (§1 rule 3).
    logging.getLogger("mrestimator").setLevel(logging.ERROR)
    mre.disable_progressbar()

    single = mre.coefficients(
        mre.input_handler(series), steps=steps, dt=1, dtunit="bin", method="ts"
    )
    fit = mre.fit(single, fitfunc=mre.f_exponential)
    m = float(fit.mre)
    validity = _mr_validity(fit, validity_z)

    stderr = _bootstrap_stderr(mre, series, steps, trials, bootstrap, seed)
    multiplier = ci_multiplier(trials)
    ci_low, ci_high = m - multiplier * stderr, m + multiplier * stderr

    return BranchingRatio(
        m=m,
        ci_low=ci_low,
        ci_high=ci_high,
        tau_bins=float(fit.tau),
        n_bins=int(series.size),
        converged=bool(np.isfinite(m)),
        diagnostics={
            "ssres": _as_float(getattr(fit, "ssres", None)),
            "rsquared": _as_float(getattr(fit, "rsquared", None)),
            "steps": [int(steps[0]), int(steps[1])],
            "lag_limit": lag_limit,
            "lag_limit_rule": "min(mr_max_lag_bins, trial_length // 2), both fits (§14.1)",
            "trial_length": int(trial_length),
            "bootstrap_trials": int(trials),
            "bootstrap_stderr": float(stderr),
            "ci_multiplier": float(multiplier),
            "ci_rule": "t(0.975, k-1) * sqrt(k/(k-1)) * bootstrap stderr, k trials (§14.1)",
            "mean_activity": float(series.mean()),
            "validity": validity,
        },
    )


def _mr_validity(fit, z: float | None) -> dict[str, Any]:
    """§15 D2: is the fitted MR amplitude more than ``z`` curve-fit SE above zero?"""
    try:
        amplitude = float(fit.popt[1])
        variance = float(fit.pcov[1][1]) if fit.pcov is not None else float("nan")
    except (TypeError, IndexError, ValueError):
        amplitude, variance = float("nan"), float("nan")
    stderr = float(np.sqrt(variance)) if np.isfinite(variance) and variance >= 0 else float("nan")
    ratio = amplitude / stderr if np.isfinite(stderr) and stderr > 0 else float("nan")
    out: dict[str, Any] = {
        "amplitude": amplitude,
        "amplitude_stderr": stderr,
        "amplitude_over_stderr": ratio,
        "rule": "MR amplitude more than z curve-fit standard errors above zero (§15 D2)",
    }
    if z is not None:
        out["z"] = float(z)
        out["valid"] = bool(np.isfinite(ratio) and ratio > z)
    return out


# §15 N1: accepted provisionally; the D2 synthetic validation decides.
DIRECT_CI_NOTE = (
    "block jackknife over contiguous blocks, half-width t(0.975, k-1) x jackknife SE; "
    "accepted provisionally (§15 N1) pending the D2 synthetic validation"
)


def direct_branching_ratio(
    activity: np.ndarray,
    poked: np.ndarray,
    *,
    transient_fraction: float,
    blocks: int,
) -> dict[str, Any]:
    """§15 D2: m_direct = 1 - (poked fires) / (all events), with its interval.

    ``activity`` is all events per bin (poked fires included) and ``poked`` the
    poked fires per bin, over the **driven** bins; the first
    ``transient_fraction`` of them is dropped, as for m̂.

    Interval (§15 N1): the series is cut into ``blocks`` contiguous blocks (as
    equal as the length allows). Each delete-one-block estimate is the same
    ratio over the other blocks; the jackknife standard error is
    sqrt((k-1)/k * sum (m_(-j) - mean)^2), and the half-width is
    t(0.975, k-1) times it. The point estimate is the ratio over the whole
    series, never the jackknife mean.
    """
    from scipy.stats import t as student_t

    events = np.asarray(_drop_transient(np.asarray(activity, dtype=np.float64),
                                        transient_fraction))
    pokes = np.asarray(_drop_transient(np.asarray(poked, dtype=np.float64),
                                       transient_fraction))
    if events.shape != pokes.shape:
        raise MeasureError("activity and poked must have the same length")
    total_events = float(events.sum())
    total_pokes = float(pokes.sum())
    out: dict[str, Any] = {
        "n_bins": int(events.size),
        "events": int(total_events),
        "poked_fires": int(total_pokes),
        "transient_fraction": float(transient_fraction),
        "definition": "1 - poked fires / all events, driven bins after the transient (§15 D2)",
    }
    if total_events == 0.0:
        out.update({"m": None, "estimable": False,
                    "note": "no events after the transient; m_direct is not estimable"})
        return out

    m = 1.0 - total_pokes / total_events
    k = int(min(blocks, events.size))
    out.update({"m": float(m), "estimable": True, "blocks": k, "ci_note": DIRECT_CI_NOTE})
    if k < _MIN_TRIALS_FOR_BOOTSTRAP:
        out.update({"ci_low": None, "ci_high": None, "ci_half_width": None})
        return out
    edges = np.linspace(0, events.size, k + 1).round().astype(np.int64)
    block_events = np.add.reduceat(events, edges[:-1])
    block_pokes = np.add.reduceat(pokes, edges[:-1])
    rest_events = total_events - block_events
    rest_pokes = total_pokes - block_pokes
    if np.any(rest_events <= 0):
        out.update({"ci_low": None, "ci_high": None, "ci_half_width": None,
                    "note": "a delete-one-block estimate has no events; no interval"})
        return out
    leave_out = 1.0 - rest_pokes / rest_events
    stderr = float(np.sqrt((k - 1) / k * np.sum((leave_out - leave_out.mean()) ** 2)))
    half = float(student_t.ppf(_CI_QUANTILE, k - 1) * stderr)
    out.update({
        "ci_low": float(m - half),
        "ci_high": float(m + half),
        "ci_half_width": half,
        "jackknife_stderr": stderr,
        "ci_rule": "t(0.975, k-1) x delete-one-block jackknife SE (§15 N1)",
    })
    return out


def saturation(firing_fraction: float, bin_steps: int, n_ref: int,
               fraction_of_ceiling: float) -> dict[str, Any]:
    """§15 D3: saturated = mean firing fraction above ``fraction_of_ceiling`` x ceiling.

    The ceiling is the most a point can fire per bin, bin_steps / (n_ref + 1)
    (OQ-58).
    """
    ceiling = bin_steps / (n_ref + 1)
    share = firing_fraction / ceiling
    return {
        "ceiling": float(ceiling),
        "fraction_of_ceiling": float(share),
        "threshold_fraction_of_ceiling": float(fraction_of_ceiling),
        "saturated": bool(share > fraction_of_ceiling),
        "rule": "saturated = mean firing fraction > 0.8 x bin_steps / (n_ref + 1) (§15 D3)",
    }


def network_quiet(points: np.ndarray, bins: np.ndarray, n_bins: int, n_points: int, *,
                  window: int, max_fraction: float) -> dict[str, Any]:
    """§15.1 P2: network-quiet stretches in the undriven tail.

    ``points`` and ``bins`` are the tail's events (bins counted from the moment
    the pokes stop, 0 to ``n_bins`` - 1). A stretch of ``window`` consecutive
    bins starting at bin k is **network-quiet** if at most ``max_fraction`` x
    ``n_points`` distinct points fire within it. Every start k with the whole
    stretch inside the tail is examined (k = 0 to n_bins - window).

    Returns the first quiet start (``onset_bins``, None if there is none), the
    number of quiet starts, and ``self_sustaining`` = no quiet stretch anywhere
    in the tail (§15.1 P2: criterion 3 and D4).
    """
    points = np.asarray(points, dtype=np.int64)
    bins = np.asarray(bins, dtype=np.int64)
    limit = max_fraction * n_points
    starts = max(0, n_bins - window + 1)
    order = np.argsort(bins, kind="stable")
    points, bins = points[order], bins[order]
    edges = np.searchsorted(bins, np.arange(n_bins + 1))
    count = np.zeros(n_points, dtype=np.int64)
    distinct = 0
    onset = None
    quiet = 0
    largest = 0
    for b in range(n_bins):
        for pt in points[edges[b]:edges[b + 1]]:
            if count[pt] == 0:
                distinct += 1
            count[pt] += 1
        leaving = b - window
        if leaving >= 0:
            for pt in points[edges[leaving]:edges[leaving + 1]]:
                count[pt] -= 1
                if count[pt] == 0:
                    distinct -= 1
        start = b - window + 1
        if 0 <= start < starts:
            largest = max(largest, distinct)
            if distinct <= limit:
                quiet += 1
                if onset is None:
                    onset = start
    return {
        "window_bins": int(window),
        "max_distinct_points": float(limit),
        "onset_bins": None if onset is None else int(onset),
        "quiet_stretches": int(quiet),
        "stretches_examined": int(starts),
        "largest_distinct_points_in_a_stretch": int(largest),
        "self_sustaining": bool(onset is None),
        "rule": "a 10-bin stretch is network-quiet if at most 1% of N0 distinct points "
                "fire within it; self-sustaining = no network-quiet stretch in the tail "
                "(§15.1 P2)",
    }


TAIL_CLASSES = ("dies", "slow_fade", "holds")


def classify_tail(quiet_onset_bins: int | None, fast_bins: int) -> str:
    """§15.2 T1, T3 (draft): what the network does once the pokes stop.

    ``quiet_onset_bins`` is the first network-quiet stretch of the non-pacemaker
    activity (None if there is none in the tail); ``fast_bins`` is the passive
    fade time. **dies**: quiet by the time the passive medium has forgotten one
    firing (onset <= fast_bins). **holds**: never quiet in the tail. **slow_fade**:
    quiet, but only later than that.
    """
    if quiet_onset_bins is None:
        return "holds"
    return "dies" if quiet_onset_bins <= fast_bins else "slow_fade"


def pacemakers(tail_points: np.ndarray, n_points: int, min_events: int) -> np.ndarray:
    """§15.1 P3: the points that fire at least ``min_events`` times in the undriven tail."""
    counts = np.bincount(np.asarray(tail_points, dtype=np.int64), minlength=n_points)
    return np.flatnonzero(counts >= min_events)


_MIN_BINS_PER_TRIAL = 200


def _usable_trials(n_bins: int, trials: int) -> int:
    """The number of trials the series is cut into for the interval.

    The configured number, unless the series is too short to give every trial
    ``_MIN_BINS_PER_TRIAL`` bins. Pilot and campaign series are never that short:
    the earliest §13 D3b check has more than 2,000 bins.
    """
    return int(min(trials, max(1, n_bins // _MIN_BINS_PER_TRIAL)))


def ci_multiplier(trials: int) -> float:
    """§14.1 (OQ-51): half-width = this * bootstrap stderr.

    ``t(0.975, df = k - 1) * sqrt(k / (k - 1))`` for k trials; about 2.38 at
    k = 10. With fewer than two trials there is no interval and it is 0.
    """
    from scipy.stats import t as student_t

    if trials < _MIN_TRIALS_FOR_BOOTSTRAP:
        return 0.0
    return float(student_t.ppf(_CI_QUANTILE, trials - 1) * np.sqrt(trials / (trials - 1)))


def _bootstrap_stderr(mre, series, steps, trials, numboot, seed):
    """Standard error of m̂, from the package's own bootstrap over trials.

    mrestimator bootstraps by resampling trials, so a single continuous run gives
    it nothing to resample. The run is therefore presented as ``trials``
    consecutive trials purely to obtain the interval (OQ-46). ``steps`` is the
    same lag range the unsplit fit uses (§14.1).
    """
    if trials < _MIN_TRIALS_FOR_BOOTSTRAP:
        return 0.0
    trimmed = series[: (series.size // trials) * trials].reshape(trials, -1)
    try:
        rk = mre.coefficients(
            mre.input_handler(trimmed), steps=steps, dt=1, dtunit="bin",
            method="ts", numboot=numboot, seed=seed,
        )
        boot_fit = mre.fit(rk, fitfunc=mre.f_exponential, numboot=numboot)
    except Exception:  # noqa: BLE001 - a failed interval must not lose the estimate
        return 0.0
    raw = getattr(boot_fit, "mrestderr", None)
    if raw is None or not np.isfinite(raw):
        return 0.0
    return float(raw)


def avalanches(activity: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Avalanche sizes and durations (§5.2).

    An avalanche starts at a bin with at least one event and ends at the first
    bin with zero events. Size is total events, duration is bins.
    """
    counts = np.asarray(activity, dtype=np.int64)
    active = counts > 0
    if not active.any():
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)

    padded = np.concatenate([[False], active, [False]])
    edges = np.diff(padded.astype(np.int8))
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1)
    cumulative = np.concatenate([[0], np.cumsum(counts)])
    sizes = cumulative[ends] - cumulative[starts]
    durations = ends - starts
    return sizes.astype(np.int64), durations.astype(np.int64)


def fit_avalanche_sizes(sizes: np.ndarray) -> dict[str, Any]:
    """ML power-law fit, the two likelihood-ratio comparisons, and the §14 F5 pass test.

    Exponents are reported as positive alpha with p(x) proportional to x^(-alpha).

    The pass test for one run (§14 F5, which replaces the v2 §7.5 wording) is all of:

    * the power law is favoured over the exponential: R > 0 and p < 0.05;
    * the lognormal is **not significantly** favoured over the power law, i.e. it
      is not the case that R < 0 and p < 0.05 in that comparison;
    * the fitted range spans at least 2 decades.

    This test cannot tell a power law from a lognormal. It only refuses a sample
    in which the lognormal is the significantly better description.
    """
    import powerlaw

    sizes = np.asarray(sizes, dtype=np.float64)
    sizes = sizes[sizes > 0]
    if sizes.size < _MIN_AVALANCHES_FOR_FIT:
        return {
            "n_avalanches": int(sizes.size),
            "fitted": False,
            "note": f"only {sizes.size} avalanches; need at least {_MIN_AVALANCHES_FOR_FIT}",
        }

    # OQ-73 (§15.7): when the sizes take too few distinct values, powerlaw cannot
    # choose x_min (its search returns NaN) and the fit has no data. Such a run is
    # "not fitted", with the reason, exactly like the too-few-avalanches case above;
    # a criterion that needs it cannot be evaluated (PREREGISTRATION.md §4).
    try:
        fit = powerlaw.Fit(sizes, discrete=True, verbose=False)
        x_min = float(fit.xmin)
        if not np.isfinite(x_min):
            raise ValueError("no usable x_min")
        alpha = float(fit.power_law.alpha)
    except ValueError as exc:
        distinct = int(np.unique(sizes).size)
        return {
            "n_avalanches": int(sizes.size),
            "n_distinct_sizes": distinct,
            "fitted": False,
            "note": f"not fittable: the power-law fit is impossible with {distinct} distinct "
                    f"values (powerlaw: {exc})",
        }
    x_max = float(sizes.max())
    decades = float(np.log10(x_max / x_min)) if x_min > 0 else 0.0

    result: dict[str, Any] = {
        "n_avalanches": int(sizes.size),
        "fitted": True,
        "alpha": alpha,
        "xmin": x_min,
        "xmax": x_max,
        "decades": decades,
        "n_above_xmin": int(np.sum(sizes >= x_min)),
    }
    for alternative in ("exponential", "lognormal"):
        ratio, p_value = fit.distribution_compare(
            "power_law", alternative, normalized_ratio=True
        )
        result[alternative] = {"R": float(ratio), "p": float(p_value)}

    result["power_law_over_exponential"] = bool(
        result["exponential"]["R"] > 0 and result["exponential"]["p"] < _P_THRESHOLD
    )
    result["lognormal_significantly_favoured"] = bool(
        result["lognormal"]["R"] < 0 and result["lognormal"]["p"] < _P_THRESHOLD
    )
    result["spans_two_decades"] = bool(decades >= _DECADES_MIN_POINTS)
    result["passes_criterion_5_test"] = bool(
        result["power_law_over_exponential"]
        and not result["lognormal_significantly_favoured"]
        and result["spans_two_decades"]
    )
    result["note"] = _CRITERION_5_NOTE
    return result


_P_THRESHOLD = 0.05
_CRITERION_5_NOTE = "this test cannot tell a power law from a lognormal (§14 F5)"
_ZETA_ALPHA_MIN = 1.0  # a discrete power law needs alpha > 1 to be normalisable
_BRACKET_MAX_DOUBLINGS = 1024  # float64 overflows first; the loop always ends before this


def discrete_power_law_sample(
    alpha: float, x_min: float, n: int, rng: np.random.Generator
) -> np.ndarray:
    """``n`` draws from the exact discrete power law p(x) ∝ x^(-alpha), x >= x_min.

    Inverse-transform sampling on the exact tail function
    P(X >= x) = zeta(alpha, x) / zeta(alpha, x_min) (Hurwitz zeta): for a uniform
    r in (0, 1], the draw is the largest integer x with P(X >= x) >= r, found by
    doubling and then bisection. No continuous approximation is involved.
    """
    from scipy.special import zeta

    if not alpha > _ZETA_ALPHA_MIN:
        raise MeasureError(f"a discrete power law needs alpha > 1, got {alpha}")
    x_min = float(np.ceil(x_min))
    norm = zeta(alpha, x_min)
    target = 1.0 - rng.random(n)  # in (0, 1]

    def tail(x):
        return zeta(alpha, x) / norm

    low = np.full(n, x_min)  # tail(low) >= target always holds
    high = _DOUBLE * low
    for _ in range(_BRACKET_MAX_DOUBLINGS):
        grow = tail(high) >= target
        if not grow.any():
            break
        low = np.where(grow, high, low)
        high = np.where(grow, _DOUBLE * high, high)
    while True:
        open_ = (high - low) > 1.0
        if not open_.any():
            break
        middle = np.floor((low + high) / _DOUBLE)
        # beyond 2**53 neighbouring floats are more than 1 apart and the midpoint
        # can land on an end; such a bracket is as narrow as float64 allows
        stuck = (middle <= low) | (middle >= high)
        up = tail(middle) >= target
        low = np.where(open_ & ~stuck & up, middle, low)
        high = np.where(open_ & ~stuck & ~up, middle, high)
        high = np.where(open_ & stuck, low + 1.0, high)
    return low


def criterion_5_power(
    sizes: np.ndarray, *, n_synthetic: int, power_min: float, seed: int
) -> dict[str, Any]:
    """§14 F5 power check for one run: could the pass test pass, if it were a power law?

    ``n_synthetic`` semi-parametric samples are built from the run's own fit
    (Clauset, Shalizi & Newman 2009): each has the run's avalanche count; each
    value is, with probability n_tail / n, drawn from the exact discrete power law
    with the run's fitted alpha above its x_min, and otherwise resampled from the
    run's own avalanches below x_min. Every sample goes through the same fitting
    pipeline and the same pass test as the run. Power is the fraction passing; a
    run with power below ``power_min`` is UNDERPOWERED.
    """
    sizes = np.asarray(sizes, dtype=np.float64)
    sizes = sizes[sizes > 0]
    own = fit_avalanche_sizes(sizes)
    if not own["fitted"]:
        return {"computed": False, "note": own["note"]}

    rng = np.random.default_rng(seed)
    x_min = own["xmin"]
    alpha = own["alpha"]
    below = sizes[sizes < x_min]
    n = int(sizes.size)
    tail_probability = own["n_above_xmin"] / n

    passed = 0
    for _ in range(n_synthetic):
        from_tail = rng.random(n) < tail_probability
        sample = np.empty(n, dtype=np.float64)
        n_tail = int(from_tail.sum())
        sample[from_tail] = discrete_power_law_sample(alpha, x_min, n_tail, rng)
        if n_tail < n:
            sample[~from_tail] = rng.choice(below, size=n - n_tail, replace=True)
        if fit_avalanche_sizes(sample).get("passes_criterion_5_test", False):
            passed += 1

    power = passed / n_synthetic
    return {
        "computed": True,
        "n_synthetic": int(n_synthetic),
        "n_avalanches": n,
        "alpha": alpha,
        "xmin": x_min,
        "tail_fraction": tail_probability,
        "passed": int(passed),
        "power": power,
        "power_min": power_min,
        "underpowered": bool(power < power_min),
        "note": _CRITERION_5_NOTE,
    }


def fit_avalanche_durations(durations: np.ndarray) -> dict[str, Any]:
    """§5.2: the same ML fit and comparisons, on avalanche durations.

    Reported only. Durations are not part of any criterion (§7.5 is about sizes),
    so the pass-test fields are removed rather than left to be misread.
    """
    result = fit_avalanche_sizes(durations)
    for key in ("passes_criterion_5_test", "power_law_over_exponential",
                "lognormal_significantly_favoured", "spans_two_decades"):
        result.pop(key, None)
    if result.get("fitted"):
        result.pop("note", None)  # the criterion-5 caveat; durations feed no criterion
    if "n_avalanches" in result:
        result["n_durations"] = result.pop("n_avalanches")
    result["reported_only"] = "durations are reported, not a criterion (§5.2, §7.5)"
    return result


def circular_shift_surrogates(
    event_points: np.ndarray,
    event_bins: np.ndarray,
    n_bins: int,
    n_points: int,
    n_surrogates: int,
    seed: int,
) -> list[np.ndarray]:
    """§5.3: shift each point's event train circularly by an independent offset.

    Returns one activity series per surrogate. The per-point event *counts* are
    preserved exactly; only their timing moves, which is the point of the control.
    """
    rng = np.random.default_rng(seed)
    order = np.argsort(event_points, kind="stable")
    points_sorted = event_points[order]
    bins_sorted = event_bins[order]
    boundaries = np.searchsorted(points_sorted, np.arange(n_points + 1))

    surrogates = []
    for _ in range(n_surrogates):
        shifted = np.empty_like(bins_sorted)
        offsets = rng.integers(0, n_bins, size=n_points)
        for point in range(n_points):
            lo, hi = boundaries[point], boundaries[point + 1]
            if hi > lo:
                shifted[lo:hi] = (bins_sorted[lo:hi] + offsets[point]) % n_bins
        surrogates.append(np.bincount(shifted, minlength=n_bins).astype(np.int64))
    return surrogates


def firing_persistence(tail_activity: np.ndarray, quiet_run: int) -> int:
    """§5.4: bins from the pokes stopping to the first run of ``quiet_run`` empty bins."""
    counts = np.asarray(tail_activity, dtype=np.int64)
    empty = counts == 0
    run = 0
    for index, is_empty in enumerate(empty):
        run = run + 1 if is_empty else 0
        if run == quiet_run:
            return int(index - quiet_run + 1)
    return int(counts.shape[0])


def energy_persistence(tail_energy: np.ndarray, driven_mean: float, fraction: float) -> int:
    """§5.4: bins until stored energy falls below ``fraction`` of its driven mean."""
    energies = np.asarray(tail_energy, dtype=np.float64)
    if driven_mean <= 0:
        return 0
    below = np.flatnonzero(energies < fraction * driven_mean)
    return int(below[0]) if below.size else int(energies.shape[0])


def synthetic_driven_branching(
    m: float, n_bins: int, drive: float, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    """A[t+1] = Poisson(m * A[t]) + Poisson(drive), returning (activity, external).

    The external events play the part of poked fires, so the true m_direct of
    the stationary process is 1 - drive / mean(A) = m. Used to validate
    :func:`direct_branching_ratio` (§15 D2).
    """
    rng = np.random.default_rng(seed)
    activity = np.zeros(n_bins, dtype=np.int64)
    external = np.zeros(n_bins, dtype=np.int64)
    current = 0
    for index in range(n_bins):
        born = rng.poisson(m * current) if current else 0
        outside = int(rng.poisson(drive))
        current = int(born + outside)
        activity[index] = current
        external[index] = outside
    return activity, external


def synthetic_branching_process(
    m: float, n_bins: int, drive: float, seed: int
) -> np.ndarray:
    """A Poisson branching process of known m, for validating the MR pipeline.

    Each event in a bin independently produces Poisson(m) descendants in the next
    bin, plus a constant external drive. This is the object §5.1's estimator
    models, so recovering m from it checks the wiring rather than the substrate.
    """
    rng = np.random.default_rng(seed)
    activity = np.zeros(n_bins, dtype=np.int64)
    current = 0
    for index in range(n_bins):
        descendants = rng.poisson(m * current) if current else 0
        current = int(descendants + rng.poisson(drive))
        activity[index] = current
    return activity
