"""Stage 2a, 30 Oct second night: the average extra firings after a burst, from saved data.

DEV ONLY; nothing counts. Reads the twin files written by
``stage2a_response_2026_10_30.py night`` (no new runs) and writes
``reports/stage2a_response_2026-10-30_extra.json``.

For each target and burst size, over the stops where the burst had an effect (at least
one extra poked firing in bin 0): the mean over stops of (perturbed - control) firings
per bin, for each of bins 0-11 and for longer windows. The spread across the 5 stops,
once the twins have drifted apart (bins 1,000-2,000), is reported for scale. It is not a
significance test: activity ripples with a period of about 20 bins, so bins are not
independent.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
NIGHT = ROOT / "runs" / "stage2a_response_2026-10-30"
OUT = ROOT / "reports" / "stage2a_response_2026-10-30_extra.json"
TARGETS = ("0.25", "0.30", "0.35", "0.40")
SIZES = (1, 5, 25)
WINDOWS = ((0, 3), (3, 10), (10, 40), (40, 200), (200, 2000))


def main() -> None:
    out = {"what": __doc__.strip().splitlines()[0], "rows": []}
    for t in TARGETS:
        for s in SIZES:
            series, extra = [], []
            for stop in range(1, 6):
                j = json.loads((NIGHT / f"target{t}" / "twins" / f"stop{stop}.json").read_text())
                e = j["bursts"][str(s)]["extra_poked_firings_bin0"]
                if e == 0:
                    continue
                with np.load(NIGHT / f"target{t}" / "twins" / f"stop{stop}.npz") as z:
                    series.append(z[f"b{s}_signed"].astype(float))
                extra.append(e)
            S = np.array(series)
            m = S.mean(axis=0)
            row = {"target": float(t), "burst": s, "stops_with_effect": len(S),
                   "mean_extra_pokes_fired": float(np.mean(extra)),
                   "mean_extra_per_bin_bins_0_11": [round(float(x), 2) for x in m[:12]],
                   "mean_extra_total": {f"{a}-{b}": round(float(m[a:b].sum()), 1) for a, b in WINDOWS},
                   "spread_per_bin_once_apart": float(S[:, 1000:].std())}
            out["rows"].append(row)
            print(t, s, row["stops_with_effect"], row["mean_extra_pokes_fired"],
                  row["mean_extra_per_bin_bins_0_11"][:6], row["mean_extra_total"])
    OUT.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
