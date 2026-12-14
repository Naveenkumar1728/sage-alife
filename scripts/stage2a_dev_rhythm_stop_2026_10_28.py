"""Stage 2a dev check, 28 Oct 2026. DEV ONLY: nothing here counts.

Follow-up to scripts/stage2a_dev_2026_10_28.py. There, all three tails began in
a quiet stretch and died at once. Here the same runs (G = 1.6 and 2.0, same
layout, pokes and A6 numbers) stop the pokes during a stretch of network-wide
rhythm instead: the preview phase runs until the first bin after bin 2,000 whose
12-bin mean activity is at least 2% of N0, then A6 switches to the proposed
timescales and the 2,000-bin undriven tail follows.

Usage: python scripts/stage2a_dev_rhythm_stop_2026_10_28.py
Writes runs/stage2a_dev_2026-10-28/rhythm_stop.json.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import sys
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
warnings.filterwarnings("ignore")

import stage2a_dev_2026_10_28 as base  # noqa: E402
from sage import config, runner, sim  # noqa: E402

GAINS = (1.6, 2.0)
SEARCH_FROM = 2000
SMOOTH = 12
RHYTHM_FRACTION = 0.02
SEARCH_LIMIT = 6000


def run_one(gain: float) -> dict:
    cfg = config.load(REPO / "configs" / "baseline.toml")
    frozen = json.loads(base.FROZEN.read_text())
    spec = runner.RunSpec(run_id=f"dev_G{gain}", leg="stage2a_dev", n0=base.N0, gain=gain,
                          mode="excitable", seed=base.SEED, r_poke=base.R_POKE,
                          bins_after_transient=SEARCH_LIMIT, tail_bins=base.TAIL_BINS,
                          early_stop=False, dev=True, reportable=False)
    run_cfg = config.apply_overrides(runner._run_config(cfg, spec),
                                     base._a6(base.TAU_THETA / base.SPEEDUP,
                                              base.TAU_RATE / base.SPEEDUP))
    runner.check_a6_allowed(run_cfg, spec)
    geom, _, table = runner.build_substrate(run_cfg, spec, frozen)
    engine = sim.build_sim(geom, table, run_cfg, poke_seed=base.SEED + runner._POKE_SEED_OFFSET)
    n = geom.n_points
    ev = (np.zeros(n * 4, np.int64), np.zeros(n * 4, np.int64), np.zeros(n * 4, np.int8))
    activity = []
    stop_at = None
    for b in range(SEARCH_LIMIT):
        k, _ = engine.advance(table.bin_steps, ev)
        activity.append(k)
        if b >= SEARCH_FROM and np.mean(activity[-SMOOTH:]) >= RHYTHM_FRACTION * n:
            stop_at = b + 1
            break
    if stop_at is None:
        return {"G": gain, "found_rhythm": False}
    base._set_speed(engine, base.TAU_THETA, base.TAU_RATE)
    engine.lam_step = 0.0
    theta_before = engine.theta_now.copy()
    pts, bins, tail = [], [], []
    for b in range(base.TAIL_BINS):
        k, _ = engine.advance(table.bin_steps, ev)
        tail.append(k)
        pts.append(ev[0][:k].copy())
        bins.append(np.full(k, b, np.int64))
    pts, bins = np.concatenate(pts), np.concatenate(bins)
    summary = base._tail_summary(pts, bins, 0, n)
    move = engine.theta_now / theta_before - 1.0
    tail = np.array(tail)
    return {"G": gain, "found_rhythm": True, "pokes_stopped_after_bin": stop_at,
            "activity_last_12_driven_bins": activity[-SMOOTH:],
            "tail": summary,
            "tail_activity_mean_by_500_bins": [float(tail[i:i + 500].mean())
                                               for i in range(0, base.TAIL_BINS, 500)],
            "tail_relative_theta_move": {"q05": float(np.quantile(move, 0.05)),
                                         "q50": float(np.quantile(move, 0.5)),
                                         "q95": float(np.quantile(move, 0.95))}}


def main() -> None:
    with mp.Pool(len(GAINS)) as pool:
        results = pool.map(run_one, GAINS)
    out = REPO / "runs" / "stage2a_dev_2026-10-28" / "rhythm_stop.json"
    out.write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
