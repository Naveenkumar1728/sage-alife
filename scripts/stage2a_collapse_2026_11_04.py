"""Stage 2a, 4 Nov 2026: why a hum collapses late in a tail, and the author's dense-spot idea.
DEV ONLY; nothing counts; no number is locked; no rule or threshold is changed.

Two kinds of job, each re-making exactly something already run, now with more recorded:

1. **Tail replays.** A saved background tail (30 Oct targets 0.30 / 0.35 / 0.40 at 2,000
   points; 2 Nov at 5,000 points) is run again from its saved stop: the same offset with
   pokes on, then 2,000 bins with pokes off and A6 on. Recorded now: every firing (point,
   bin), and every 10 bins each point's threshold, each thread's B2 resource and the stored
   energy. Check, any failure stops everything: class, onset and firing count equal the
   saved tail's.
2. **Flattening.** From the target-0.40 run's stop 4 (2,000 and 5,000 points), 2,000 driven
   bins (pokes on) with A6's threshold changes switched off (its gain set to 0, so every
   threshold stays as set), three times with the same state and pokes but different
   thresholds, all with the same mean:
   - ``a6``: the thresholds A6 had reached at the stop;
   - ``layout``: each point's own layout threshold theta_i, rescaled to that mean;
   - ``uniform``: every point at that mean.
   Per-point firing counts are saved. Comparing them says how much A6 evens out dense
   spots (how much more a dense spot fires with and without A6's own thresholds).

One command, ``python scripts/stage2a_collapse_2026_11_04.py run``, does all of it on 3
worker processes (about 15-18 minutes). Each job writes its own file and is skipped once
that file exists; Ctrl+C stops safely; the same command resumes.

Output: runs/stage2a_collapse_2026-11-04/ (git-ignored). The analysis is in
``scripts/stage2a_collapse_analysis_2026_11_04.py``.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
warnings.filterwarnings("ignore")

import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import stage2a_night_2026_11_02 as n2  # noqa: E402
import stage2a_response_2026_10_30 as resp  # noqa: E402
import stage2a_twins as tw  # noqa: E402
from sage import measure, snapshot  # noqa: E402

G = bb.PART3_G
OUT = REPO / "runs" / "stage2a_collapse_2026-11-04"
EVERY = 10  # bins between state records
FLAT_BINS = 2000
WORKERS = 3
RESP = REPO / "runs" / "stage2a_response_2026-10-30"

# (n0, target, tail name): every tail that went out late or was rescued, plus holding ones
# from the same stops for comparison. 2,000 points unless n0 says otherwise.
TAILS = (
    [(2000, 0.40, f"stop4_off{o}") for o in (0, 100, 200, 300, 400)]
    + [(2000, 0.35, t) for t in ("stop2_off100", "stop2_off200", "stop2_off300", "stop2_off400",
                                 "stop3_off200", "stop5_off200", "stop5_off400",
                                 "stop1_off0", "stop2_off0", "stop4_off0")]
    + [(2000, 0.30, t) for t in ("stop1_off300", "stop2_off100", "stop2_off300", "stop3_off300",
                                 "stop5_off0", "stop4_off200")]
    + [(5000, 0.40, "stop4_off100")]
)
FLAT_MODES = ("a6", "layout", "uniform")


def saved_tail(n0: int, target: float, name: str) -> Path:
    if n0 == 5000:
        return n2.OUT / "N5000" / "tails" / f"{name}.json"
    return RESP / f"target{target:.2f}" / "tails" / f"{name}.json"


def make_engine(n0: int, target: float):
    return n2.engine_n(n0) if n0 != bb.N0 else bb._engine(G, resp.over(target))


def tail_out(n0, target, name) -> Path:
    return OUT / "tails" / f"N{n0}_t{target:.2f}_{name}.npz"


def flat_out(n0, mode) -> Path:
    return OUT / "flatten" / f"N{n0}_{mode}.npz"


def stop4(n0: int) -> Path:
    return (resp.SOURCE if n0 == bb.N0 else n2.big_folder()) / "stop4.npz"


# ---------------------------------------------------------------- jobs

def tail_job(n0: int, target: float, name: str, out) -> None:
    saved = json.loads(saved_tail(n0, target, name).read_text())
    engine = make_engine(n0, target)
    snapshot.load_snapshot(saved["stop_file"], engine)
    n = engine.geom.n_points
    off = int(saved["offset"])
    if off:
        fz.advance_bins(engine, off, fz.events(n, bb.CHUNK), np.zeros(off, np.int64), None, 0, bb.CHUNK)
    engine.lam_step = 0.0
    tb = bb.TAIL_BINS
    k = tb // EVERY
    theta = np.zeros((k, n), np.float32)
    tire = np.zeros((k, engine.tire_r.size), np.float32)
    energy = np.zeros(k)
    tact = np.zeros(tb, np.int64)
    pts, bins = [], []
    ev = bb._events(n)
    t = time.perf_counter()
    for i in range(k):
        theta[i] = engine.theta_now
        tire[i] = engine.tire_r
        energy[i] = engine.energy()
        bb._advance(engine, EVERY, ev, tact, None, i * EVERY, pts, bins)
    p, b = np.concatenate(pts), np.concatenate(bins)
    fast = saved.get("fast_bins", bb.FAST_BINS)
    quiet = measure.network_quiet(p, b, tb, n, window=bb.QUIET_WINDOW, max_fraction=bb.QUIET_FRACTION)
    got = {"class": measure.classify_tail(quiet["onset_bins"], fast), "onset": quiet["onset_bins"],
           "tail_events": int(tact.sum())}
    matches = {key: got[key] == saved[key] for key in got}
    if not all(matches.values()):
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).with_suffix(".MISMATCH.json").write_text(json.dumps({"got": got, "saved": saved}, indent=1))
        raise RuntimeError(f"CHECK FAILED: replayed tail {out} differs from the saved one; everything stopped.")
    fz._write_atomic(Path(out), points=p.astype(np.int32), bins=b.astype(np.int32), activity=tact,
                     theta=theta, tire_r=tire, energy=energy, every=EVERY, n0=n0, target=target,
                     fast_bins=fast, onset=-1 if got["onset"] is None else got["onset"],
                     cls=got["class"], seconds=time.perf_counter() - t)


def flatten_job(n0: int, mode: str, out) -> None:
    engine = make_engine(n0, 0.40)
    snapshot.load_snapshot(stop4(n0), engine)
    engine.homeo_gain = 0.0  # A6 sets no threshold during these bins
    mean = float(engine.theta_now.mean())
    if mode == "layout":
        engine.theta_now[:] = engine.point_theta * (mean / float(engine.point_theta.mean()))
    elif mode == "uniform":
        engine.theta_now[:] = mean
    elif mode != "a6":
        raise ValueError(mode)
    used = engine.theta_now.copy()
    t = time.perf_counter()
    act, pk, counts = tw.run_counts(engine, FLAT_BINS, bb.CHUNK)
    if not np.array_equal(engine.theta_now, used):
        raise RuntimeError("CHECK FAILED: a threshold moved with A6's gain at 0")
    fz._write_atomic(Path(out), per_point=counts.sum(axis=0).astype(np.int64), activity=act, poked=pk,
                     theta=used, mean_theta=mean, n0=n0, mode=mode, seconds=time.perf_counter() - t)


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


def plan() -> list[fz.Job]:
    jobs = []
    for j, (n0, target, name) in enumerate(TAILS):
        out = tail_out(n0, target, name)
        if not out.is_file():
            jobs.append(fz.Job(f"tail N{n0} target {target} {name}", 0, -1 if n0 != bb.N0 else j, "tail_job",
                               (n0, target, name, out), out, (), n0 != bb.N0))
    for n0 in (bb.N0, 5000):
        for m in FLAT_MODES:
            out = flat_out(n0, m)
            if not out.is_file():
                jobs.append(fz.Job(f"flatten N{n0} {m}", 0, 100, "flatten_job", (n0, m, out), out))
    return jobs


def run() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"{len(plan())} jobs left. Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    print("Finished in", round((time.perf_counter() - t) / 60, 1), "minutes; files in", OUT, flush=True)


if __name__ == "__main__":
    if (sys.argv[1] if len(sys.argv) > 1 else "") == "run":
        run()
    else:
        print(__doc__)
