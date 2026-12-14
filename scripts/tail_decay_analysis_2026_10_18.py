"""Tail-decay analysis of 18 October 2026 (design-session request after the fine scan).

    python scripts/tail_decay_analysis_2026_10_18.py --out reports/tail_decay_2026-10-18.json

Report only: no new runs, nothing in the substrate, the measures or the rules is
changed. Reads the finished runs of Pilot A2 (`runs/pilotA2_2026-10-14`) and of the
16 October fine scan (`runs/finescan_2026-10-16`), both sizes (N0 = 2,000 and
5,000), seed 0, excitable; the Pilot A2 linear control (one F1 scaled run) is
added as a control. Where both folders hold the same simulation (same N0, G and
seed: N0 = 2,000 G = 1.5; N0 = 5,000 G = 1.3, 1.35) the fine-scan copy is used;
they are bit-for-bit the same run.

Per run:

1. The §15.1 P2 network-level tail result (recomputed from the event log with
   ``measure.network_quiet`` for Pilot A2 runs, which predate P2), and the mean
   events per bin in tail bins 1-50, 101-200, 451-500 and 951-1,000 (counted
   from the moment the pokes stop, 1-based), each divided by the mean events per
   bin over the last 1,000 driven bins (all events, poked fires included).
2. A decay fit A(t) = F + C * m_tail**t to the first 300 tail bins (t = 0..299),
   least squares (scipy curve_fit, bounds F >= 0, 0 <= m_tail <= 1.5).
   Uncertainty two ways: the curve-fit standard error, and a moving-block
   bootstrap of the residuals (blocks of 25 bins, 200 resamples; 2.5-97.5%
   range), which allows for the residuals' autocorrelation. F is also given as
   a fraction of the firing ceiling (ceiling x N0 events per bin). Fit quality:
   R^2 and the residual SD relative to the mean of A over the 300 bins.
   m_tail is "not identified" when C is within 2 curve-fit SE of 0 (a flat tail
   has no decay to measure).
3. m_direct alongside, from the run's measurement.
4. Supplementary (not asked for, added to separate lone pacemakers from the
   rest): the same tail fractions and the same fit on the activity of
   **non-pacemaker** points only (points with fewer than 100 tail firings,
   §15.1 P3), each fraction relative to their own mean over the last 1,000
   driven bins. Caveat: at high G most points are pacemakers, the remaining set
   is small and is selected for firing less in the tail, so its ratios are
   biased low there.

The descriptive label per G (decays / holds / no tail activity) is stated with
its rule in the report; it is description, not a criterion.
"""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config, measure, runner  # noqa: E402

A2 = REPO / "runs" / "pilotA2_2026-10-14"
FINE = REPO / "runs" / "finescan_2026-10-16"
TAIL_WINDOWS = ((1, 50), (101, 200), (451, 500), (951, 1000))  # 1-based, inclusive
BASELINE_BINS = 1000
FIT_BINS = 300
BLOCK = 25
BOOT = 200
BOOT_SEED = 20261018


def _model(t, floor, amplitude, m):
    return floor + amplitude * np.power(m, t)


def fit_decay(a: np.ndarray, rng) -> dict:
    from scipy.optimize import curve_fit

    a = np.asarray(a, dtype=np.float64)
    t = np.arange(a.size, dtype=np.float64)
    out = {"fit_bins": int(a.size), "mean_A": float(a.mean())}
    if not a.any():
        out.update({"fitted": False, "note": "no tail activity in the fitted bins"})
        return out
    top = float(a.max())
    floor0 = float(a[-50:].mean())
    p0 = (floor0, max(a[:5].mean() - floor0, 1e-6), 0.9)
    bounds = ([0.0, -2 * top - 1, 0.0], [2 * top + 1, 2 * top + 1, 1.5])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            popt, pcov = curve_fit(_model, t, a, p0=p0, bounds=bounds, maxfev=20000)
        except Exception as exc:  # noqa: BLE001
            out.update({"fitted": False, "note": f"fit failed: {exc}"})
            return out
    floor, amp, m = (float(v) for v in popt)
    se = np.sqrt(np.clip(np.diag(pcov), 0, np.inf)) if pcov is not None else [np.nan] * 3
    fitted = _model(t, *popt)
    resid = a - fitted
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((a - a.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")

    # moving-block bootstrap of residuals
    boots = []
    n_blocks = int(np.ceil(a.size / BLOCK))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for _ in range(BOOT):
            starts = rng.integers(0, a.size - BLOCK + 1, size=n_blocks)
            idx = (starts[:, None] + np.arange(BLOCK)[None, :]).ravel()[: a.size]
            sample = np.clip(fitted + resid[idx], 0, None)
            try:
                bp, _ = curve_fit(_model, t, sample, p0=popt, bounds=bounds, maxfev=20000)
                boots.append(bp[2])
            except Exception:  # noqa: BLE001
                continue
    identified = bool(np.isfinite(se[1]) and abs(amp) > 2 * se[1])
    out.update({
        "fitted": True, "F": floor, "C": amp, "m_tail": m,
        "se_F": float(se[0]), "se_C": float(se[1]), "se_m_tail": float(se[2]),
        "m_tail_bootstrap_95": ([float(np.percentile(boots, 2.5)),
                                 float(np.percentile(boots, 97.5))] if len(boots) >= 20 else None),
        "bootstrap_fits": len(boots),
        "r_squared": r2,
        "residual_sd_over_mean": float(resid.std() / a.mean()),
        "m_tail_identified": identified,
    })
    return out


def run_rows(root: Path, cfg, rng) -> list[dict]:
    rows = []
    for spec in runner.load_queue(root):
        folder = Path(spec.folder)
        driven = int(runner.read_status(folder)["driven_limit"])
        constants = json.loads((root / f"reference_N{spec.n0}.json").read_text(encoding="utf-8"))
        bin_steps, n_ref = constants["bin_steps"], constants["n_ref"]
        ceiling_events = spec.n0 * bin_steps / (n_ref + 1)
        targets = ([(runner.scaled_folder(folder, g), g, "linear") for g in spec.scaled_gains]
                   if spec.scaled_gains else [(folder, spec.gain, spec.mode)])
        for path, gain, mode in targets:
            with np.load(path / "series.npz") as archive:
                activity = archive["activity"].astype(np.float64)
            measured = json.loads((path / "measurement.json").read_text(encoding="utf-8"))
            tail = activity[driven:]
            baseline = float(activity[max(0, driven - BASELINE_BINS):driven].mean())
            fractions = {f"{lo}-{hi}": (float(tail[lo - 1:hi].mean()) / baseline if baseline else None)
                         for lo, hi in TAIL_WINDOWS}
            events = runner.read_events(path)
            ebins = events[:, 1] // bin_steps
            in_tail = ebins >= driven
            quiet = measure.network_quiet(
                events[in_tail, 0], ebins[in_tail] - driven, int(tail.size), spec.n0,
                window=config.require(cfg, "measure.network_quiet_bins"),
                max_fraction=config.require(cfg, "measure.network_quiet_fraction"))
            pace = measure.pacemakers(events[in_tail, 0], spec.n0,
                                      config.require(cfg, "measure.pacemaker_min_tail_events"))
            fit = fit_decay(tail[:FIT_BINS], rng)
            if fit.get("fitted"):
                fit["F_over_ceiling"] = fit["F"] / ceiling_events
            # supplementary: non-pacemaker points only
            other = np.bincount(ebins[~np.isin(events[:, 0], pace)],
                                minlength=activity.size)[:activity.size].astype(np.float64)
            other_base = float(other[max(0, driven - BASELINE_BINS):driven].mean())
            other_tail = other[driven:]
            other_fractions = {f"{lo}-{hi}": (float(other_tail[lo - 1:hi].mean()) / other_base
                                              if other_base else None)
                               for lo, hi in TAIL_WINDOWS}
            other_fit = fit_decay(other_tail[:FIT_BINS], rng)
            if other_fit.get("fitted"):
                other_fit["F_over_ceiling"] = other_fit["F"] / ceiling_events
            rows.append({
                "source": root.name, "n0": spec.n0, "G": float(gain), "mode": mode,
                "m_direct": measured["m_direct"]["m"],
                "saturated": measured["saturation"]["saturated"],
                "fraction_of_ceiling": measured["saturation"]["fraction_of_ceiling"],
                "driven_mean_events_per_bin_last_1000": baseline,
                "ceiling_events_per_bin": ceiling_events,
                "tail_fraction_of_driven": fractions,
                "network_quiet_onset_bins": quiet["onset_bins"],
                "self_sustaining_network": quiet["self_sustaining"],
                "pacemakers": int(pace.size),
                "pacemaker_events_per_bin_floor_estimate": float(pace.size * bin_steps / (n_ref + 1)),
                "fit": fit,
                "non_pacemaker": {
                    "share_of_driven_events_last_1000": (other_base / baseline) if baseline else None,
                    "tail_fraction_of_own_driven": other_fractions,
                    "fit": other_fit,
                },
            })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()
    cfg = config.load(args.config)
    rng = np.random.default_rng(BOOT_SEED)
    rows = run_rows(FINE, cfg, rng) + run_rows(A2, cfg, rng)
    seen, unique = set(), []
    for r in rows:  # fine scan first, so it wins on duplicates
        key = (r["n0"], round(r["G"], 4), r["mode"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(r)
    unique.sort(key=lambda r: (r["mode"], r["n0"], r["G"]))
    Path(args.out).write_text(json.dumps({
        "what": "Tail-decay analysis, 18 Oct 2026. Report only; exploratory data; one seed.",
        "fit_model": "A(t) = F + C * m_tail**t, t = 0..299 tail bins",
        "rows": unique}, indent=1), encoding="utf-8")
    print(f"{len(unique)} runs written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
