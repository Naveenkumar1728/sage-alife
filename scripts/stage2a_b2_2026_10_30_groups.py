"""Stage 2a, 30 Oct night: an extra look at the group question (OQ-89), from saved data.

DEV ONLY; nothing counts. Reads per-point firing counts already saved by
``stage2a_b2_2026_10_30.py night`` (no new runs) and writes
``reports/stage2a_b2_2026-10-30_groups.json``.

The share asked for ("tail firing from points that also fired in the last 100
driven bins") came out at 100% everywhere, because every point fires at least once
in any 100-bin window. This file therefore asks, per point, whether the points that
fired MORE before the stop also fire more in the tail:

* rank correlation (Spearman) of per-point counts:
  - between the two 100-bin driven windows before the stop (a reference),
  - between the 200 driven bins before the stop and the tail's first quarter (500 bins),
  - between the tail's first and last quarters (only where the last quarter fires);
* the share of tail firing from the 25% of points that fired most before the stop
  (25% would mean no preference).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent.parent
NIGHT = ROOT / "runs" / "stage2a_b2_2026-10-30"
OUT = ROOT / "reports" / "stage2a_b2_2026-10-30_groups.json"


def _r(a, b):
    if a.sum() == 0 or b.sum() == 0:
        return None
    return float(spearmanr(a, b)[0])


def measures(pre2: np.ndarray, tail: np.ndarray) -> dict:
    pre = pre2.sum(axis=0)
    whole = tail.sum(axis=0)
    top = np.argsort(-pre, kind="stable")[:pre.size // 4]
    return {
        "driven_vs_driven_r": _r(pre2[0], pre2[1]),
        "driven_vs_tail_q1_r": _r(pre, tail[0]),
        "tail_q1_vs_q4_r": _r(tail[0], tail[-1]),
        "tail_share_from_busiest_25pct_before_stop":
            float(whole[top].sum() / whole.sum()) if whole.sum() else None,
        "mean_driven_firings_per_point_in_200_bins": float(pre.mean()),
    }


def main() -> None:
    out = {"what": __doc__.strip().splitlines()[0], "rows": []}

    def add(source, stop, label, pre2, tail_path):
        with np.load(tail_path) as z:
            row = {"source": source, "stop": stop, "tail": label, **measures(pre2, z["counts"])}
        out["rows"].append(row)

    for k in range(2, 6):  # 29 Oct B2 run: stop 1 has no record before it
        with np.load(NIGHT / "replay" / f"pre_stop{k}.npz") as z:
            pre2 = z["counts"]
        add("29oct_B2", k, "A6 on", pre2, NIGHT / "orig_tails" / f"tail{k}.npz")
        for f in ("x1", "x1.05", "x1.1", "x1.2", "x1.4"):
            add("29oct_B2", k, f"ladder {f}", pre2, NIGHT / "ladder" / f"stop{k}_{f}.npz")
    for run in sorted(NIGHT.glob("a6_B2_*_G2.0")):
        with np.load(run / "pre_stop_counts.npz") as z:
            pre = z["counts"]
        for k in range(1, 6):
            add(run.name, k, "A6 on", pre[k - 1], run / f"tail{k}.npz")
    OUT.write_text(json.dumps(out, indent=1))
    for r in out["rows"]:
        f = {k: (None if v is None else round(v, 2)) for k, v in r.items()
             if isinstance(v, float) or v is None}
        print(r["source"], r["stop"], r["tail"], f)


if __name__ == "__main__":
    main()
