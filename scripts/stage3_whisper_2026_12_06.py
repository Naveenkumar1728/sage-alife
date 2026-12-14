# Stage 3: in development, no results claimed.
"""Whisper vs crowd from saved probe data (the author, 6 Dec 2026, Task A item 1). **Dev only, never
counts; reads saved runs only, runs nothing.**

Declared before computing:
* Points: those 1 hop (one thread) from the nose ports, muscle ports excluded; each on its side
  of the mirror (x > 0 right).
* Input, counted in strikes: a firing sends one strike of strength A down each of the host's
  threads, so a point's input from a neighbour in a window is that neighbour's firings.
  nose input = strikes from nose neighbours; all input ("crowd") = strikes from all thread
  neighbours. Loss along one thread is under 4% at these lengths and is ignored; so are waves
  that come from further than one thread (they make the crowd larger, so this ratio is if
  anything too high).
* Whisper of a point = mean nose input in food windows with the food on its side minus the mean
  in food windows with the food on the other side (the extra the nose's lean sends it).
* Crowd = its mean all-neighbour input over food windows.
* Ratio per layout = sum of whispers / sum of crowds over its 1-hop points. Also reported: the
  whisper divided by the window-to-window spread (SD) of the crowd input, averaged over points.
* Runs read: built (max) rule at targets 0.45, 0.25 and 0.15, with and without a2 (quiet probe,
  26 Nov; the lower targets were added after seeing the first table, to see whether the ratio
  tracks the reach);
  plain sum without a2 and with a2 unsettled (27 Nov); plain sum with a2 settled (6 Dec).

  python scripts/stage3_whisper_2026_12_06.py <quiet probe run> <sum probe run> <a2 settle run>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage3_dim_probe_2026_12_06 as D  # noqa: E402

LAYOUTS = (101, 102, 103)
SMELL = (1, 5)
REPORT = REPO / "reports" / "stage3_whisper_2026-12-06"


def main(quiet: Path, sump: Path, a2: Path) -> None:
    conds = {"built, no calming": (quiet, "t0.45_none_x{m}"), "built, a2 (unsettled)": (quiet, "t0.45_a2_x{m}"),
             "built, no calming, target 0.25": (quiet, "t0.25_none_x{m}"),
             "built, a2, target 0.25": (quiet, "t0.25_a2_x{m}"),
             "built, no calming, target 0.15": (quiet, "t0.15_none_x{m}"),
             "built, a2, target 0.15": (quiet, "t0.15_a2_x{m}"),
             "plain sum, no calming": (sump, "none_x{m}"), "plain sum, a2 unsettled": (sump, "a2_x{m}"),
             "plain sum, a2 settled": (a2, "a2_x{m}")}
    res = {"label": "whisper vs crowd from saved runs (development, not counted)", "conditions": {}}
    for name, (root, pat) in conds.items():
        for m in SMELL:
            per, lean_runs = [], []
            for s in LAYOUTS:
                f = root / f"layout{s}" / pat.format(m=m)
                cj = json.loads((f / "config.json").read_text())
                with np.load(f / "result.npz") as zf:
                    z = {k: zf[k] for k in zf.files}
                c = z["counts"]
                w = D.whisper(z, c.astype(float), c)        # u not saved: the strike ratio is the measure
                n = z["x"].size
                rate = float(c.sum(1).mean() / (n * cj["window_bins"] * cj["bin_tu"]))
                lay_ = D.Q.layers(z)
                p1 = np.flatnonzero(lay_ == 1)
                lean_runs.append(D.Q.leans(z, cj["region_names"]))
                per.append({"layout": s, "ratio": w["strike_ratio"], "rate_per_point_tu": rate,
                            "whisper_over_sd": _sd_ratio(z, p1), "points_1hop": int(p1.size)})
            pooled = D.pool(lean_runs, [])
            res["conditions"][f"{name}, x{m}"] = {"per_layout": per, "reach": D.reach(pooled),
                                                 "lean": {k: pooled[k]["lean"] for k in D.Q.LAYER_NAMES},
                                                 "ratio_mean": float(np.mean([p["ratio"] for p in per])),
                                                 "rate_mean": float(np.mean([p["rate_per_point_tu"] for p in per])),
                                                 "whisper_over_sd_mean": float(np.mean([p["whisper_over_sd"] for p in per]))}
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1))
    for k, v in res["conditions"].items():
        print(f"{k:40s} ratio {' '.join(f'{p['ratio']:.3f}' for p in v['per_layout'])} (mean {v['ratio_mean']:.3f})"
              f"  whisper/SD {v['whisper_over_sd_mean']:.2f}  rate {v['rate_mean']:.3f}  reach {v['reach']}")


def _sd_ratio(z, p1) -> float:
    n = z["x"].size
    th = z["threads"].astype(np.int64)
    adj = np.zeros((n, n), np.int8)
    adj[th[:, 0], th[:, 1]] = 1
    adj[th[:, 1], th[:, 0]] = 1
    nose = np.zeros(n, bool)
    nose[np.r_[z["nose_L"], z["nose_R"]]] = True
    c = z["counts"].astype(float)
    sn, sa = c @ (adj[:, p1] * nose[:, None]), c @ adj[:, p1]
    side = z["side"].astype(int)
    food = side != 0
    ps = np.sign(z["x"][p1]).astype(int)
    near = (side[:, None] == ps[None, :]) & food[:, None]
    far = (side[:, None] == -ps[None, :]) & food[:, None]
    wh = (sn * near).sum(0) / near.sum(0) - (sn * far).sum(0) / far.sum(0)
    return float(np.mean(wh / sa[food].std(0, ddof=1)))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*(Path(a) for a in sys.argv[1:4]))
