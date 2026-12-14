"""Stage 2a, 5 Nov 2026: why one target-0.40 tail went quiet after only 22 bins
(diagnostic only; DEV ONLY; nothing counts; nothing changes).

The tail: the 30 Oct base run (B2 + A6 target 0.40, G = 2.0, 2,000 points, seed 0),
stop 3, 900 bins on with pokes, then pokes off (hold-rate run, 5 Nov).

1. Replay it exactly (class, onset and firing count must match the saved tail), recording
   the last 100 driven bins' firings, and in each of the first 100 tail bins: firings,
   distinct points, points resting, the mean B2 thread resource and the stored energy.
2. The same stop with the pokes stopping a little earlier or later (offsets 860-940,
   step 5): which of those tails go out, and where in the wave cycle the pokes stopped.

  python scripts/stage2a_quickdeath_2026_11_05.py      # about 5 minutes on 3 workers

Output: runs/stage2a_holdrate_2026-11-05/quickdeath/ (git-ignored); summary.json there.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import stage2a_holdrate_2026_11_05 as hr  # noqa: E402
from sage import measure, snapshot  # noqa: E402

OUT = hr.OUT / "quickdeath"
STOP, OFFSET = 3, 900
SHIFTS = tuple(o for o in range(860, 945, 5) if o != OFFSET)
PRE, EARLY = 100, 100  # driven bins kept before the stop; tail bins recorded bin by bin


def replay(offset: int) -> dict:
    engine = bb._engine(hr.G, hr.over("t0.40"))
    snapshot.load_snapshot(hr.run_folder("t0.40") / f"stop{STOP}.npz", engine)
    n = engine.geom.n_points
    dact = np.zeros(offset, np.int64)
    fz.advance_bins(engine, offset, fz.events(n, bb.CHUNK), dact, None, 0, bb.CHUNK)
    engine.lam_step = 0.0
    tb = bb.TAIL_BINS
    tact = np.zeros(tb, np.int64)
    pts, bins = [], []
    ev = bb._events(n)
    rest, tire, energy, distinct = [], [], [], []
    for i in range(EARLY):
        rest.append(int((engine.rest > 0).sum()))
        tire.append(float(engine.tire_r.mean()))
        energy.append(float(engine.energy()))
        k0 = len(pts)
        bb._advance(engine, 1, ev, tact, None, i, pts, bins)
        distinct.append(int(np.unique(pts[k0]).size) if len(pts) > k0 else 0)
    bb._advance(engine, tb - EARLY, ev, tact, None, EARLY, pts, bins)
    p, b = np.concatenate(pts), np.concatenate(bins)
    quiet = measure.network_quiet(p, b, tb, n, window=bb.QUIET_WINDOW, max_fraction=bb.QUIET_FRACTION)
    last_wave = None
    if quiet["onset_bins"] is not None:  # the last wave: its points, in the bins before the quiet stretch
        keep = b < quiet["onset_bins"]
        last_wave = int(np.unique(p[keep]).size)
    return {"offset": offset, "class": measure.classify_tail(quiet["onset_bins"], bb.FAST_BINS),
            "onset": quiet["onset_bins"], "tail_events": int(tact.sum()),
            "driven_last_bins": dact[-PRE:].tolist(), "tail_first_bins": tact[:EARLY].tolist(),
            "distinct_per_bin": distinct, "resting": rest, "mean_resource": tire, "energy": energy,
            "points_before_quiet": last_wave}


def _job(offset: int) -> dict:
    out = OUT / f"off{offset}.json"
    if out.is_file():
        return json.loads(out.read_text())
    r = replay(offset)
    hr._write(out, r)
    return r


def summarise(rows: dict[int, dict]) -> dict:
    saved = json.loads(hr.tail_path("t0.40", STOP, OFFSET).read_text())
    main = rows[OFFSET]
    matches = {k: main[k] == saved[k] for k in ("class", "onset", "tail_events")}
    out = {"what": "Why the t0.40 stop 3 +900 tail went quiet at bin 22 (diagnostic only)",
           "replay_matches_saved_tail": matches,
           "shifted_stops": {o: {"class": r["class"], "onset": r["onset"],
                                 "driven_last_10": r["driven_last_bins"][-10:],
                                 "tail_first_10": r["tail_first_bins"][:10]}
                             for o, r in sorted(rows.items())}}
    hr._write(OUT / "summary.json", out)
    return out


def main() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    with mp.Pool(3) as pool:
        res = pool.map(_job, (OFFSET,) + SHIFTS)
    s = summarise({r["offset"]: r for r in res})
    print(json.dumps(s["replay_matches_saved_tail"]), flush=True)
    for o, r in s["shifted_stops"].items():
        print(o, r["class"], r["onset"], flush=True)
    print("done in", round((time.perf_counter() - t) / 60, 1), "minutes", flush=True)


if __name__ == "__main__":
    main()
