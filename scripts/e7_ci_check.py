"""§14 E7: bias of m-hat and coverage of its confidence interval, on synthetic data.

Report only. Nothing here changes the estimator.

A driven branching process ``A[t+1] ~ Poisson(m * A[t] + h)`` of known m is put
through exactly the pipeline a Sage run goes through: ``measure.branching_ratio``
with the baseline config's transient fraction, lag limit, trial split and
bootstrap size. A series of "length" L is L bins after the transient, generated
as L + L // 9 bins from silence, the way ``runner`` lays a run out.

    python scripts/e7_ci_check.py --out reports/e7_ci_check.json --minutes 12

Cells are filled round-robin, one realisation of every cell at a time, so that
when the time budget runs out every cell holds the same number of realisations.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import sys
import time
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

M_VALUES = (0.90, 0.95, 0.98, 0.99, 0.995)
LENGTHS = (5000, 10000, 20000)
TRANSIENT_DIVISOR = 9  # runner._TRANSIENT_DIVISOR
TARGET_REALISATIONS = 100
HALF_WIDTH_TARGET = 0.01  # §13 D3a


def _one(task):
    m_index, length_index, realisation, drive, settings = task
    warnings.filterwarnings("ignore")
    sink = open(os.devnull, "w")  # the package prints progress bars
    sys.stdout = sink
    sys.stderr = sink
    from sage import measure

    m = M_VALUES[m_index]
    length = LENGTHS[length_index]
    seed = 1_000_000 * (m_index + 1) + 10_000 * (length_index + 1) + realisation
    series = measure.synthetic_branching_process(
        m, length + length // TRANSIENT_DIVISOR, drive, seed
    )
    result = measure.branching_ratio(
        series,
        transient_fraction=settings["transient_fraction"],
        max_lag_bins=settings["max_lag_bins"],
        bootstrap_trials=settings["bootstrap_trials"],
        bootstrap=settings["bootstrap_samples"],
        seed=realisation,
    )
    return {
        "m": m,
        "length": length,
        "realisation": realisation,
        "m_hat": result.m,
        "ci_low": result.ci_low,
        "ci_high": result.ci_high,
        "stderr": result.diagnostics.get("bootstrap_stderr"),
        "trials": result.diagnostics.get("bootstrap_trials"),
        "steps": result.diagnostics.get("steps"),
        "mean_activity": result.diagnostics.get("mean_activity"),
    }


def summarise(rows):
    cells = []
    for m in M_VALUES:
        for length in LENGTHS:
            cell = [r for r in rows if r["m"] == m and r["length"] == length]
            if not cell:
                continue
            m_hat = np.array([r["m_hat"] for r in cell])
            low = np.array([r["ci_low"] for r in cell])
            high = np.array([r["ci_high"] for r in cell])
            half = 0.5 * (high - low)
            cells.append({
                "m": m,
                "length": length,
                "realisations": len(cell),
                "mean_m_hat": float(m_hat.mean()),
                "bias": float(m_hat.mean() - m),
                "sd_m_hat": float(m_hat.std(ddof=1)) if len(cell) > 1 else None,
                "rmse": float(np.sqrt(np.mean((m_hat - m) ** 2))),
                "ci_coverage": float(np.mean((low <= m) & (m <= high))),
                "median_ci_half_width": float(np.median(half)),
                "fraction_half_width_at_most_target": float(np.mean(half <= HALF_WIDTH_TARGET)),
                "fraction_no_interval": float(np.mean(half == 0.0)),
                "mean_activity": float(np.mean([r["mean_activity"] for r in cell])),
            })
    return cells


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    parser.add_argument("--minutes", type=float, required=True, help="wall-clock budget")
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--drive", type=float, required=True, help="h, external events per bin")
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    parser.add_argument("--resume", action="store_true",
                        help="keep the realisations already in --out and add the missing ones")
    args = parser.parse_args()

    from sage import config

    cfg = config.load(args.config)
    settings = {
        "transient_fraction": config.require(cfg, "measure.transient_fraction"),
        "max_lag_bins": config.require(cfg, "measure.mr_max_lag_bins"),
        "bootstrap_trials": config.require(cfg, "measure.mr_bootstrap_trials"),
        "bootstrap_samples": config.require(cfg, "measure.mr_bootstrap_samples"),
    }

    deadline = time.monotonic() + args.minutes * 60.0
    started = time.monotonic()
    rows = []
    first = 0
    if args.resume and Path(args.out).is_file():
        earlier = json.loads(Path(args.out).read_text(encoding="utf-8"))
        if earlier["drive_h_per_bin"] != args.drive or earlier["pipeline"] != settings:
            raise SystemExit("--resume: the existing file was made with other settings")
        rows = earlier["rows"]
        first = earlier["realisations_per_cell"]
    with mp.Pool(args.workers) as pool:
        for realisation in range(first, TARGET_REALISATIONS):
            if time.monotonic() >= deadline:
                break
            tasks = [
                (mi, li, realisation, args.drive, settings)
                for mi in range(len(M_VALUES))
                for li in range(len(LENGTHS))
            ]
            rows.extend(pool.map(_one, tasks))

    payload = {
        "what": "§14 E7 synthetic check of m-hat bias and CI coverage. Report only.",
        "process": "A[t+1] ~ Poisson(m * A[t] + h), started from silence",
        "drive_h_per_bin": args.drive,
        "pipeline": settings,
        "length_means": "bins after the 10% transient; generated as L + L // 9 bins",
        "target_realisations_per_cell": TARGET_REALISATIONS,
        "realisations_per_cell": len(rows) // (len(M_VALUES) * len(LENGTHS)),
        "wall_seconds_last_invocation": time.monotonic() - started,
        "workers": args.workers,
        "cells": summarise(rows),
        "rows": rows,
    }
    Path(args.out).write_text(json.dumps(payload, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
