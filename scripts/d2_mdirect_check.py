"""§15 D2 / N1: validate m_direct and its block-jackknife interval on synthetic series.

    python scripts/d2_mdirect_check.py --out reports/d2_mdirect_check.json

Synthetic driven branching series A[t+1] = Poisson(m * A[t]) + Poisson(h), with
the external events standing in for poked fires (``measure.synthetic_driven_branching``),
put through exactly Sage's m_direct pipeline: the series is the driven part of a
run (length / 0.9 bins, so that ``length`` bins remain after the 10% transient),
the transient is dropped, and ``measure.direct_branching_ratio`` with the
configured number of blocks gives m_direct and its interval.

Cells: m in {0.90, 0.95, 0.98, 0.99, 0.995} x length in {5,000, 20,000} bins,
100 realisations each (capped by --max-minutes). Reported per cell: bias of
m_direct, coverage (share of intervals containing the true m), mean half-width.

h: the fast drive Sage's pilots use, r_poke x bin time at N0 = 2,000
(20 x 28 x 4.25296e-3 = 2.38 pokes per bin). A slow-drive table
(r_poke = 0.5, h = 0.06 per bin) is added for information only.

§15 N1: if mean coverage over the fast-drive cells is below 0.93, or any cell is
below 0.90, report before anything relies on the interval.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config, measure  # noqa: E402

M_VALUES = (0.90, 0.95, 0.98, 0.99, 0.995)
LENGTHS = (5000, 20000)
TRANSIENT_DIVISOR = 9  # length after the transient = 0.9 x driven length
COVERAGE_MEAN_MIN = 0.93  # §15 N1
COVERAGE_CELL_MIN = 0.90  # §15 N1


def cell(m, length, drive, realisations, settings, deadline):
    rows = []
    for index in range(realisations):
        if time.monotonic() > deadline:
            break
        seed = int(round(m * 1000)) * 1_000_000 + length * 10 + index
        activity, external = measure.synthetic_driven_branching(
            m, length + length // TRANSIENT_DIVISOR, drive, seed)
        rows.append(measure.direct_branching_ratio(
            activity, external, transient_fraction=settings["transient_fraction"],
            blocks=settings["blocks"]))
    estimates = np.array([r["m"] for r in rows])
    covered = np.array([r["ci_low"] <= m <= r["ci_high"] for r in rows])
    half = np.array([r["ci_half_width"] for r in rows])
    return {
        "m": m, "length": length, "drive_per_bin": drive, "realisations": len(rows),
        "mean_m_direct": float(estimates.mean()),
        "bias": float(estimates.mean() - m),
        "sd_m_direct": float(estimates.std(ddof=1)),
        "coverage": float(covered.mean()),
        "mean_half_width": float(half.mean()),
        "mean_sd_ratio": float(half.mean() / 2.262 / estimates.std(ddof=1)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    parser.add_argument("--realisations", type=int, default=100)
    parser.add_argument("--max-minutes", type=float, default=20.0)
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()

    cfg = config.load(args.config)
    settings = {
        "transient_fraction": config.require(cfg, "measure.transient_fraction"),
        "blocks": config.require(cfg, "measure.direct_ci_blocks"),
    }
    bin_time = 28 * 4.25296e-3  # N0 = 2,000 frozen clock (§14 E4)
    fast = config.require(cfg, "input.r_poke") * bin_time
    slow = config.require(cfg, "run.slow_drive_r_poke") * bin_time

    started = time.monotonic()
    deadline = started + args.max_minutes * 60.0
    fast_cells, slow_cells = [], []
    for m in M_VALUES:
        for length in LENGTHS:
            fast_cells.append(cell(m, length, fast, args.realisations, settings, deadline))
            print(json.dumps(fast_cells[-1]), flush=True)
    for m in M_VALUES:
        for length in LENGTHS:
            slow_cells.append(cell(m, length, slow, args.realisations, settings, deadline))
            print(json.dumps(slow_cells[-1]), flush=True)

    coverages = [c["coverage"] for c in fast_cells]
    verdict = {
        "mean_coverage": float(np.mean(coverages)),
        "min_cell_coverage": float(np.min(coverages)),
        "mean_coverage_threshold": COVERAGE_MEAN_MIN,
        "cell_coverage_threshold": COVERAGE_CELL_MIN,
        "meets_n1": bool(np.mean(coverages) >= COVERAGE_MEAN_MIN
                         and np.min(coverages) >= COVERAGE_CELL_MIN),
    }
    payload = {
        "what": "§15 D2/N1 validation of m_direct and its block-jackknife interval",
        "settings": settings,
        "fast_drive_cells": fast_cells,
        "slow_drive_cells_information_only": slow_cells,
        "verdict_fast_drive": verdict,
        "minutes": (time.monotonic() - started) / 60.0,
    }
    Path(args.out).write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(json.dumps(verdict), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
