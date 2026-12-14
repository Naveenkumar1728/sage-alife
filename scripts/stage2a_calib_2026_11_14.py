"""Stage 2a P3c calibration: same-start twins (dev check, never counts).

Approved by the author, 14 Nov 2026 (option C, step 1). Not part of Stage 2a's verdict, which
stays FAIL. Nothing here changes a rule.

Question: when two runs start from the SAME state and differ only in their pokes, how many
points does P3c flag between them? The 2a limit (126 of 2,000) assumed about 5% per point by
chance; the 2a runs from different starts flagged 126-392.

What runs: layout 0 (seed 0, the dev layout), 2,000 points, B2 + A6 at the locked numbers,
start G 1.45 (the middle start: it sits in two of the three 2a pairs). Three twins that
differ ONLY in poke seed:

  twin a: 1,000,003 (the usual poke seed for layout 0)
  twin b: 2,000,006
  twin c: 3,000,009

Same length and stops as a 2a run at 2,000 points: 3.5 tau_theta (293,913 bins); a snapshot
at the start of the settled half and at the 43 hold stops. Engine, layout of stops and the
P3c formula are taken from the main-run script unchanged.

  python scripts/stage2a_calib_2026_11_14.py run       # start or resume (Ctrl+C is safe)
  python scripts/stage2a_calib_2026_11_14.py status    # progress, read-only
  python scripts/stage2a_calib_2026_11_14.py analyse   # once all three are done

Each twin checkpoints every 10,000 bins (about 7 minutes); Ctrl+C loses at most that and the
same command resumes bitwise. The run refuses a dirty tree and refuses to resume under a
different commit than the one it started with (meant to run from its own pinned copy).
Output: runs/stage2a_calib/ (git-ignored).
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage2a_frozen as fz  # noqa: E402
import stage2a_main_2026_11_07 as mr  # noqa: E402
from sage import config, provenance, runner, sim, snapshot, stage2a_lock  # noqa: E402

SEED = 0  # layout 0, the dev layout
N0 = 2000
GAIN = 1.45
POKE_SEEDS = {"a": SEED + runner._POKE_SEED_OFFSET,
              "b": SEED + 2 * runner._POKE_SEED_OFFSET,
              "c": SEED + 3 * runner._POKE_SEED_OFFSET}
PAIRS = (("a", "b"), ("a", "c"), ("b", "c"))
WORKERS = 3
CHECK_EVERY = 10_000

# 2a numbers for comparison (reports/STAGE2A_MAIN_RUN_2026-11-08.md §3, §4)
TWO_A = {"limit": mr.P3C_LIMIT,
         "flagged_between_starts": {"1.00 vs 1.45": [131, 126, 146], "1.00 vs 2.00": [386, 359, 392],
                                    "1.45 vs 2.00": [149, 157, 174]}}

_TEST_ENV = "SAGE_CALIB_TEST_BINS"  # tests only: a short run of this many bins, own folder


def out_dir() -> Path:
    return REPO / "runs" / ("stage2a_calib_test" if os.environ.get(_TEST_ENV) else "stage2a_calib")


def twin_folder(t: str) -> Path:
    return out_dir() / f"twin_{t}"


def make_engine(poke_seed: int):
    """mr.make_engine(SEED, N0, GAIN, dev=True) with only the poke seed changed."""
    cfg = config.load(REPO / "configs" / "baseline.toml")
    spec = runner.RunSpec(run_id=f"stage2a_calib_s{SEED}_N{N0}_G{GAIN:.2f}_p{poke_seed}", leg="stage2a_calib",
                          n0=N0, gain=GAIN, mode="excitable", seed=SEED, r_poke=mr.R_POKE,
                          bins_after_transient=1, tail_bins=mr.TAIL_BINS, early_stop=False,
                          dev=True, reportable=False)
    run_cfg = config.apply_overrides(runner._run_config(cfg, spec), stage2a_lock.LOCKED_OVERRIDES)
    config.validate(run_cfg, for_run=True)
    runner.check_a6_allowed(run_cfg, spec)
    runner.check_mechanisms_allowed(run_cfg, spec)
    frozen = json.loads((REPO / "runs" / "phaseC" / f"reference_N{N0}.json").read_text())
    geom, _, table = runner.build_substrate(run_cfg, spec, frozen)
    return sim.build_sim(geom, table, run_cfg, poke_seed=int(poke_seed)), run_cfg


def total_bins(engine) -> int:
    if os.environ.get(_TEST_ENV):
        return int(os.environ[_TEST_ENV])
    return int(round(mr.RUN_TAU[N0] * stage2a_lock.A6["homeostasis.tau_theta"] / mr._bin_tu(engine)))


def twin_job(t: str) -> None:
    folder = twin_folder(t)
    if (folder / "run.npz").is_file():
        return
    engine, run_cfg = make_engine(POKE_SEEDS[t])
    lay = mr.layout(total_bins(engine))
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / "config.json").is_file():
        mr._write(folder / "config.json", {"resolved_config": run_cfg, "seed": SEED, "poke_seed": POKE_SEEDS[t],
                                           "n0": N0, "G": GAIN, "twin": t, "layout": lay,
                                           "provenance": provenance.collect(REPO)})
    t0 = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, lay["total"], stops=[lay["half"]] + lay["hold_stops"],
                                      state_marks=[], folder=folder, chunk=mr.CHUNK, smooth=mr.SMOOTH,
                                      fraction=mr.RHYTHM_FRACTION, record_every=mr.RECORD_EVERY,
                                      check_every=min(CHECK_EVERY, lay["total"]))
    fz._write_atomic(folder / "run.npz", activity=act, poked=pk, record=rec, theta_end=engine.theta_now,
                     half=lay["half"], total=lay["total"], hold_stops=np.array(lay["hold_stops"]),
                     bin_tu=mr._bin_tu(engine), gain=GAIN, seed=SEED, poke_seed=POKE_SEEDS[t],
                     seconds_last_session=time.perf_counter() - t0)
    fz.clear_progress(folder)


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


def plan() -> list[fz.Job]:
    return [fz.Job(key=f"twin_{t}", tier=0, order=i, fn="twin_job", args=(t,), out=twin_folder(t) / "run.npz",
                   long=True)
            for i, t in enumerate(POKE_SEEDS) if not (twin_folder(t) / "run.npz").is_file()]


def guard() -> None:
    """Clean committed tree; resume only under the commit the calibration started with."""
    git = provenance.git_info(REPO)
    out_dir().mkdir(parents=True, exist_ok=True)
    mf = out_dir() / "manifest.json"
    man = mr._load(mf) or {"sessions": []}
    if not git["complete"]:
        raise SystemExit("The calibration refuses to start: the working tree is dirty or has no commit ("
                         + "; ".join(git["notes"]) + ").")
    if man["sessions"] and man["sessions"][0]["commit"] != git["commit"]:
        raise SystemExit(f"The calibration started under commit {man['sessions'][0]['commit']}; the code is now at "
                         f"{git['commit']}. It refuses to resume under different code.")
    man["sessions"].append({"commit": git["commit"], "started_utc": provenance.utc_timestamp()})
    man.setdefault("what", "Stage 2a P3c calibration, same-start twins; dev check, never counts")
    man.setdefault("poke_seeds", POKE_SEEDS)
    man.setdefault("locked_physics", stage2a_lock.LOCKED_OVERRIDES)
    mr._write(mf, man)


def run() -> None:
    guard()
    t0 = time.perf_counter()
    print(f"Stage 2a P3c calibration (dev, never counts): {len(plan())} twin runs left. "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    if plan():
        with mp.Pool(WORKERS) as pool:
            fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    res = analyse()
    print("Finished in", round((time.perf_counter() - t0) / 3600, 2), "hours this session.", flush=True)
    print(json.dumps(res["p3c"], indent=1), flush=True)


def status() -> dict:
    out = {}
    for t in POKE_SEEDS:
        f = twin_folder(t)
        if (f / "run.npz").is_file():
            out[t] = "done"
            continue
        cfg = mr._load(f / "config.json")
        prog = f / "progress_series.npz"
        if cfg is None:
            out[t] = "not started"
            continue
        b = int(np.load(prog)["b"]) if prog.is_file() else 0
        out[t] = f"bin {b:,} of {cfg['layout']['total']:,} ({100 * b / cfg['layout']['total']:.0f}%) at last checkpoint"
    return out


# ---------------------------------------------------------------- analysis

def thetas(t: str) -> np.ndarray:
    """(43 hold stops, points) of theta_i / G."""
    rows = [mr.snapshot_array(twin_folder(t) / f"stop{k + 1}.npz", "theta_now") for k in range(1, mr.HOLD_STOPS + 1)]
    if any(r is None for r in rows):
        raise RuntimeError(f"twin {t} is not complete")
    return np.array(rows) / GAIN


def gap_fit(times: np.ndarray, gap: np.ndarray) -> dict:
    """floor + b exp(-(t - t0) / T), as in the 2a report §4. Returns the fit or why it failed."""
    from scipy.optimize import curve_fit
    f = lambda x, a, b, T: a + b * np.exp(-(x - times[0]) / T)  # noqa: E731
    try:
        p, _ = curve_fit(f, times, gap, p0=(float(gap[-1]), float(gap[0] - gap[-1]), 1.0), maxfev=20000)
        return {"floor": float(p[0]), "amplitude": float(p[1]), "decay_tau_theta": float(p[2])}
    except Exception as e:  # noqa: BLE001
        return {"failed": str(e)}


def pair_numbers(ta: np.ndarray, tb: np.ndarray, times: np.ndarray) -> dict:
    idx = [k - 1 for k in mr.BURST_STOP_INDEX]
    p3c = mr.p3c_flags(ta[idx], tb[idx])
    d = np.abs(np.log(ta) - np.log(tb)).mean(axis=1)
    signed = (np.log(ta) - np.log(tb)).mean(axis=1)
    sliding = []
    for s0 in range(0, mr.HOLD_STOPS - 16, 6):
        w = [s0 + 4 * i for i in range(5)]
        sliding.append({"window_end_tau_theta": round(float(times[w[-1]]), 3),
                        "flagged": mr.p3c_flags(ta[w], tb[w])["flagged"]})
    return {"p3c": p3c, "gap_first": float(d[0]), "gap_last": float(d[-1]),
            "gap_by_stop": [round(float(x), 5) for x in d], "signed_first": float(signed[0]),
            "signed_last": float(signed[-1]), "fit": gap_fit(times, d), "sliding_p3c": sliding}


def analyse() -> dict:
    th = {t: thetas(t) for t in POKE_SEEDS}
    with np.load(twin_folder("a") / "run.npz") as z:
        times = np.asarray(z["hold_stops"], float) * float(z["bin_tu"]) / stage2a_lock.A6["homeostasis.tau_theta"]
    pairs = {f"{a} vs {b}": pair_numbers(th[a], th[b], times) for a, b in PAIRS}
    res = {"what": "same-start twins, layout 0, 2,000 points, G 1.45; dev check, never counts",
           "poke_seeds": POKE_SEEDS, "stop_times_tau_theta": [round(float(x), 4) for x in times],
           "p3c": {k: v["p3c"] for k, v in pairs.items()}, "pairs": pairs, "two_a": TWO_A,
           "within_twin_sd_median": {t: float(np.median(np.log(th[t]).std(axis=0, ddof=1))) for t in th},
           "commit": provenance.git_info(REPO)["commit"]}
    mr._write(out_dir() / "calibration.json", res)
    return res


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "run":
        run()
    elif cmd == "status":
        print(json.dumps(status(), indent=1))
    elif cmd == "analyse":
        print(json.dumps(analyse()["p3c"], indent=1))
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
