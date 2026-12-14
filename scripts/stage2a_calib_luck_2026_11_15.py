"""Luck-fail rate of the proposed twin-referenced P3c rule (analysis only, never counts).

The author, 15 Nov 2026: if the starts truly end in the same state, how often would the rule
FAIL by chance? Uses the 14 Nov twin data (layout 0, G 1.45, 3 twins; dev, never counts).

Null model, fitted to the twins. At the 5 burst stops, each run's theta_i / G for point i is
    common_i,s  +  kappa * w_i * z_r,i  +  w_i * e_r,i,s
- common_i,s: the mean of the 3 twins (the shared drift, which every run has);
- w_i: the point's stop-to-stop wobble around its own run mean (pooled over the twins);
- z, e: independent standard normals (z is the run's lasting per-point offset);
- kappa: one number for all points, set so the model's mean twin-pair P3c count equals the
  observed one (109).
Under the null every run on a layout is exchangeable: the 3 runs at G 1.45 (start + 2 twins)
and the runs at G 1.00 and 2.00 are 5 draws from the same model.

Rules checked (the per-point P3c formula unchanged; only the limit and combination vary):
  max      a start pair fails if its count > the largest of the layout's 3 twin-pair counts;
  margin   ... > (1 + m) x that largest count;
  pooled   ... > the largest twin-pair count over all 3 layouts (9 twin pairs);
  twins5   4 extra twins per layout (10 twin pairs), limit = their largest.
Combination as 2a §6: a layout fails if any of its 3 start pairs fails; FAIL if all 3 layouts
fail; PASS only if every pair passes.

  python scripts/stage2a_calib_luck_2026_11_15.py [path to runs/stage2a_calib]
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import stats

CALIB = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("runs") / "stage2a_calib"
STOPS = (9, 17, 26, 34, 43)  # burst stops = hold stops; hold stop k is stop{k+1}.npz
GAIN = 1.45
REPS = 4000
SEED = 20261115
T8 = stats.t.ppf(0.975, 8)


def load() -> np.ndarray:
    runs = []
    for t in "abc":
        rows = []
        for k in STOPS:
            with np.load(CALIB / f"twin_{t}" / f"stop{k + 1}.npz") as z:
                rows.append(z["theta_now"] / GAIN)
        runs.append(rows)
    return np.array(runs)  # (3 runs, 5 stops, points)


def flags(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """P3c counts for stacks of pairs: a, b (..., 5, points) -> (...)."""
    ma, mb = a.mean(-2), b.mean(-2)
    sa, sb = a.std(-2, ddof=1), b.std(-2, ddof=1)
    return (np.abs(ma - mb) > T8 * np.sqrt((sa ** 2 + sb ** 2) / 5)).sum(-1)


def fit(x: np.ndarray):
    common = x.mean(0)  # (5, points)
    dev = x - x.mean(1, keepdims=True)  # around each run's own mean
    w = np.sqrt((dev ** 2).sum((0, 1)) / (3 * 4))  # pooled wobble sd per point
    return common, w


def simulate(common, w, kappa, n_runs, reps, rng):
    z = rng.standard_normal((reps, n_runs, 1, w.size))
    e = rng.standard_normal((reps, n_runs, 5, w.size))
    return common + w * (kappa * z + e)


def pair_counts(runs: np.ndarray, pairs) -> np.ndarray:
    return np.stack([flags(runs[:, i], runs[:, j]) for i, j in pairs], axis=1)  # (reps, pairs)


def calibrate_kappa(common, w, target, rng) -> float:
    lo, hi = 0.0, 2.0
    for _ in range(25):
        mid = (lo + hi) / 2
        sims = simulate(common, w, mid, 3, 300, rng)
        m = pair_counts(sims, [(0, 1), (0, 2), (1, 2)]).mean()
        lo, hi = (mid, hi) if m < target else (lo, mid)
    return (lo + hi) / 2


def main() -> None:
    rng = np.random.default_rng(SEED)
    x = load()
    observed = [int(flags(x[i], x[j])) for i, j in [(0, 1), (0, 2), (1, 2)]]
    common, w = fit(x)
    kappa = calibrate_kappa(common, w, float(np.mean(observed)), rng)

    # One layout = runs 0,1,2 at G 1.45 (0 = the start), 3 = G 1.00, 4 = G 2.00, 5.. = extra twins
    n_extra = 4  # for the twins5 variant: runs 5, 6 are twins 4 and 5 at G 1.45
    reps = REPS * 3  # 3 layouts per follow-up
    sims = simulate(common, w, kappa, 5 + n_extra - 2, reps, rng)
    start_pairs = [(3, 0), (3, 4), (0, 4)]  # 1.00v1.45, 1.00v2.00, 1.45v2.00
    twin3 = [(0, 1), (0, 2), (1, 2)]
    twin5 = list(combinations([0, 1, 2, 5, 6], 2))
    sp = pair_counts(sims, start_pairs).reshape(REPS, 3, 3)  # (follow-ups, layouts, pairs)
    t3 = pair_counts(sims, twin3).reshape(REPS, 3, 3)
    t5 = pair_counts(sims, twin5).reshape(REPS, 3, len(twin5))
    model_twin = t3.reshape(-1)

    def summary(fail_pair):  # (follow-ups, layouts, pairs) bool
        lay = fail_pair.any(-1)
        return {"pair": float(fail_pair.mean()), "layout": float(lay.mean()),
                "any_of_9": float(lay.any(-1).mean()), "verdict_FAIL": float(lay.all(-1).mean())}

    tmax = t3.max(-1, keepdims=True)
    res = {"observed_twin_counts": observed, "kappa": kappa,
           "model_twin_count_mean": float(model_twin.mean()), "model_twin_count_sd": float(model_twin.std()),
           "model_twin_count_range_5_95": [float(np.percentile(model_twin, 5)), float(np.percentile(model_twin, 95))],
           "reps_follow_ups": REPS,
           "rules": {}}
    res["rules"]["max of 3 twin pairs"] = summary(sp > tmax)
    for m in (0.1, 0.15, 0.2, 0.25, 0.3):
        res["rules"][f"margin {m:.2f} x max of 3"] = summary(sp > (1 + m) * tmax)
    pooled = t3.reshape(REPS, 9).max(-1)[:, None, None]
    res["rules"]["max of 9 pooled twin pairs"] = summary(sp > pooled)
    for m in (0.1, 0.15):
        res["rules"][f"margin {m:.2f} x max of 9 pooled"] = summary(sp > (1 + m) * pooled)
    res["rules"]["max of 10 twin pairs (4 extra twins)"] = summary(sp > t5.max(-1, keepdims=True))
    for m in (0.1, 0.15):
        res["rules"][f"margin {m:.2f} x max of 10"] = summary(sp > (1 + m) * t5.max(-1, keepdims=True))
    out = CALIB / "luck_fail.json"
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
