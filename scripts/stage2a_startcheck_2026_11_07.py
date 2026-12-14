"""Stage 2a, 7 Nov 2026: the start check before the lock (option A). DEV ONLY; nothing
counts; no number is locked or changed by it.

Do the two lower starting strengths of the planned main run reach the same settled state as
G = 2.0 within the planned run length (2 tau_theta, decided 7 Nov), and do their tails hold? 2,000 points, layout seed 0,
B2 + A6 at the numbers to be locked (target 0.45), exactly as the planned main run:

- **A check first; a failure stops everything:** the 5 Nov target-0.45 tail at stop 1, +0
  (G = 2.0) is re-run from its saved snapshot; class, onset and firing count must match.
- **Two settling runs, G = 1.00 and 1.45,** each 2 tau_theta with pokes on. Each saves a
  snapshot at the 5 burst stops of the planned main run: stops 9, 17, 26, 34 and 43 of 43
  stops evenly spaced in the settled (second) half.
- **25 tails per G:** 5 per snapshot, starting 0, 100, 200, 300, 400 bins after it, then
  2,000 bins with pokes off and A6 on (the Stage 1 tail rule; T_fade 40 bins).

Reported per G (declared here, before the run; nothing is adjusted afterwards):
- settles (the planned P1a), at 2 tau_theta and, from the same run cut earlier, at 1.5 tau_theta: the settled-half rate within +/-5% of the target, and the network-mean
  threshold drifting less than 5% per tau_theta over the settled half;
- the rate in 5,000-bin blocks, and the first block within +/-5% of the target;
- tails held out of 25; the busiest held tail against the ceiling; the anti-cheat guard;
- points ever held at the floor or ceiling during the run (the planned P4 bound: under 1%);
- a preview of "same state from every start" (the planned P3c, limit 126 flagged points of
  2,000): G 1.00 vs 1.45 at the same stops; each against the 5 Nov G = 2.0 run. That run is
  exactly this run at G = 2.0 (2 tau_theta), so its settling figures are exact; its snapshots
  sit at 1.2 / 1.4 / 1.6 / 1.8 / 2.0 tau_theta against 1.21 / 1.40 / 1.60 / 1.79 / 2.0 here, so
  that threshold comparison is close but not exact.

One command, 3 worker processes. Each job writes its own file and is skipped once it exists;
the runs checkpoint every 10,000 bins. Ctrl+C stops safely; the same command resumes.
About 2.2 hours (about 3.3 with the x1.5 margin).

  python scripts/stage2a_startcheck_2026_11_07.py run       # everything (resumable)
  python scripts/stage2a_startcheck_2026_11_07.py summary   # rebuild the summary

Output: runs/stage2a_startcheck_2026-11-07/ (git-ignored); summary.json there.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import stage2a_holdrate_2026_11_05 as hr  # noqa: E402
from sage import measure, provenance, snapshot  # noqa: E402

NAME = "t0.45"
TARGET = 0.45
GAINS = (1.0, 1.45)
OUT = REPO / "runs" / "stage2a_startcheck_2026-11-07"
RUN_TAU = 2.0  # run length in tau_theta (the planned main run; 2 tau_theta decided 7 Nov)
CUT_TAU = 1.5  # also reported: the same run cut at 1.5 tau_theta
HOLD_STOPS = 43  # the planned main run's hold stops in the settled half
BURST_STOP_INDEX = (9, 17, 26, 34, 43)  # round(k x 43 / 5), k = 1..5
OFFSETS = (0, 100, 200, 300, 400)
SETTLE_TOL, DRIFT_TOL = 0.05, 0.05
BOUND_SHARE = 0.01
P3C_LIMIT = 126  # flagged points of 2,000 (9 comparisons; planned P3c)
BLOCK = 5000
WORKERS = 3
REF = hr.run_folder(NAME)  # the 5 Nov G = 2.0 target-0.45 run (2 tau_theta)
GATE = OUT / "checks" / "t0.45_G2.0_stop1_off0.json"
GATE_SAVED = hr.tail_path(NAME, 1, 0)


def run_folder(gain: float) -> Path:
    return OUT / f"a6_{NAME}_G{gain:.2f}"


def tail_path(gain: float, stop: int, off: int) -> Path:
    return OUT / f"G{gain:.2f}" / "tails" / f"stop{stop}_off{off}.json"


def layout(total: int) -> dict:
    """The planned main run's stops: 43 evenly spaced in the settled half (ending at the run's
    end), and the 5 burst stops among them."""
    half = total // 2
    hold = [half + int(round(k * (total - half) / HOLD_STOPS)) for k in range(1, HOLD_STOPS + 1)]
    return {"total": total, "half": half, "hold_stops": hold,
            "burst_stops": [hold[i - 1] for i in BURST_STOP_INDEX]}


def run_bins(bin_tu: float, tau_theta: float) -> int:
    return int(round(RUN_TAU * tau_theta / bin_tu))


# ---------------------------------------------------------------- jobs (run in workers)

def run_job(gain: float, folder) -> None:
    """One settling run: 2 tau_theta, pokes on, snapshots at the 5 burst stops. Resumable."""
    folder = Path(folder)
    if (folder / "run.npz").is_file():
        return
    engine = bb._engine(gain, hr.over(NAME))
    bin_tu = engine.lines.dt * engine.lines.bin_steps
    lay = layout(run_bins(bin_tu, float(hr.over(NAME)["homeostasis.tau_theta"])))
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, lay["total"], stops=lay["burst_stops"], state_marks=[],
                                      folder=folder, chunk=bb.CHUNK, smooth=bb.SMOOTH,
                                      fraction=bb.RHYTHM_FRACTION, record_every=bb.RECORD_EVERY,
                                      check_every=bb.CHECK_EVERY)
    fz._write_atomic(folder / "run.npz", activity=act, poked=pk, record=rec, theta=engine.theta_now,
                     hits=engine.homeo_hits, stops=np.array(lay["burst_stops"]), half=lay["half"],
                     total=lay["total"], bin_tu=bin_tu, gain=gain, setting=NAME,
                     seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(folder)


def tail_job(gain: float, stop: int, offset: int, out, compare_with=None, stop_file=None) -> None:
    sf = run_folder(gain) / f"stop{stop}.npz" if stop_file is None else stop_file
    hr.tail_job(NAME, stop, offset, out, compare_with, sf, gain=gain)


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


def plan() -> list[fz.Job]:
    jobs: list[fz.Job] = []

    def add(key, tier, order, fn, args, out, deps=(), long=False):
        if not Path(out).is_file():
            jobs.append(fz.Job(key, tier, order, fn, args, Path(out), tuple(deps), long))

    add("check: t0.45 G 2.0 stop 1 +0", 0, 0, "tail_job", (2.0, 1, 0, GATE, GATE_SAVED, REF / "stop1.npz"),
        GATE, deps=(REF / "stop1.npz", GATE_SAVED))
    for i, g in enumerate(GAINS):
        add(f"run G {g:.2f}", 1, i, "run_job", (g, run_folder(g)), run_folder(g) / "run.npz", deps=(GATE,))
    for g in GAINS:
        for stop in range(1, len(BURST_STOP_INDEX) + 1):
            for off in OFFSETS:
                add(f"tail G {g:.2f} stop {stop} +{off}", 2, off, "tail_job", (g, stop, off, tail_path(g, stop, off)),
                    tail_path(g, stop, off), deps=(GATE, run_folder(g) / "run.npz"))
    return jobs


# ---------------------------------------------------------------- measures

def settles(act: np.ndarray, record: np.ndarray, half: int, total: int, n: int, bin_tu: float,
            tau_theta: float, target: float) -> dict:
    """The planned P1a on bins [half, total): rate within +/-5% of the target, and the
    network-mean threshold's log drift per tau_theta below 5%."""
    a = act[half:total].astype(float)
    rate = float(a.sum() / (n * a.size * bin_tu) / target)
    rec = np.asarray(record, float)
    rec = rec[(rec[:, 0] >= half) & (rec[:, 0] <= total)]
    drift = None
    if rec.shape[0] >= 2:
        drift = float(abs(np.log(rec[-1, 1] / rec[0, 1])) / ((rec[-1, 0] - rec[0, 0]) * bin_tu / tau_theta))
    return {"settled_half_bins": [int(half), int(total)], "rate_over_target": rate,
            "rate_within_5pct": bool(abs(rate - 1) <= SETTLE_TOL),
            "theta_log_drift_per_tau_theta": drift,
            "drift_below_5pct": None if drift is None else bool(drift < DRIFT_TOL),
            "settles": None if drift is None else bool(abs(rate - 1) <= SETTLE_TOL and drift < DRIFT_TOL)}


def rate_blocks(act: np.ndarray, total: int, n: int, bin_tu: float, target: float) -> dict:
    blocks = [float(act[a:min(a + BLOCK, total)].sum() / (n * (min(a + BLOCK, total) - a) * bin_tu) / target)
              for a in range(0, total, BLOCK)]
    first = next((i for i, r in enumerate(blocks) if abs(r - 1) <= SETTLE_TOL), None)
    return {"block_bins": BLOCK, "rate_over_target": blocks,
            "first_block_within_5pct_starts_at_bin": None if first is None else first * BLOCK}


def p3c_flags(theta_a: np.ndarray, theta_b: np.ndarray) -> dict:
    """The planned P3c for one pair of starts. ``theta_a``, ``theta_b``: (stops, points)
    thresholds over G. A point is flagged if its two means differ by more than
    t(0.975, 2k - 2) x sqrt((s_a^2 + s_b^2) / k), k = stops per start."""
    k = theta_a.shape[0]
    if theta_b.shape[0] != k or k < 2:
        raise ValueError("needs the same number (>= 2) of stops per start")
    ma, mb = theta_a.mean(axis=0), theta_b.mean(axis=0)
    sa, sb = theta_a.std(axis=0, ddof=1), theta_b.std(axis=0, ddof=1)
    lim = stats.t.ppf(0.975, 2 * k - 2) * np.sqrt((sa ** 2 + sb ** 2) / k)
    flagged = np.abs(ma - mb) > lim
    return {"flagged": int(flagged.sum()), "of_points": int(flagged.size), "limit": P3C_LIMIT,
            "within_limit": bool(flagged.sum() <= P3C_LIMIT),
            "median_abs_mean_difference": float(np.median(np.abs(ma - mb))),
            "median_noise_interval": float(np.median(lim))}


def _stop_thetas(folder: Path, gain: float, stops: int = 5) -> np.ndarray | None:
    files = [folder / f"stop{i}.npz" for i in range(1, stops + 1)]
    if not all(f.is_file() for f in files):
        return None
    out = []
    for f in files:
        with np.load(f) as z:
            out.append(z["theta_now"] / gain)
    return np.array(out)


def tails_summary(gain: float) -> dict:
    rows = [hr._load(tail_path(gain, s, o)) for s in range(1, len(BURST_STOP_INDEX) + 1) for o in OFFSETS]
    rows = [r for r in rows if r]
    if not rows:
        return {"tails": 0}
    held = [r for r in rows if r["class"] == "holds"]
    out = {"tails": len(rows), "held": len(held),
           "classes": {c: sum(r["class"] == c for r in rows) for c in ("dies", "slow_fade", "holds")},
           "went_out": [{"stop": int(Path(r["stop_file"]).stem[4:]), "offset": r["offset"], "onset": r["onset"],
                         "class": r["class"]} for r in rows if r["class"] != "holds"]}
    if held:
        out["busiest_held_saturation"] = measure.saturation(max(r["mean_per_bin"] for r in held) / bb.N0,
                                                            held[0]["bin_steps"], held[0]["n_ref"], 0.8)
        shares = [r["guard"]["share_of_points_firing"] for r in held]
        out["guard"] = {"share_of_points_firing_last_500_min": float(min(shares)),
                        "tails_below_half": int(sum(s < hr.GUARD_HALF for s in shares)),
                        "tails_with_a_silent_region": int(sum(bool(r["guard"]["silent_regions"]) for r in held)),
                        "driven_silent_region_tails": int(sum(bool(r.get("driven_silent_regions")) for r in rows))}
    return out


def run_summary(folder: Path, n: int = bb.N0, total: int | None = None) -> dict | None:
    """Settling measures of one run; ``total`` (bins) cuts a longer run to its first part."""
    if not (folder / "run.npz").is_file():
        return None
    with np.load(folder / "run.npz") as d:
        act, rec, bin_tu = d["activity"], d["record"], float(d["bin_tu"])
        hits = d["hits"] if "hits" in d.files else None
        gain = float(d["gain"]) if "gain" in d.files else 2.0
        theta_end = d["theta"]
    tau = float(hr.over(NAME)["homeostasis.tau_theta"])
    total = run_bins(bin_tu, tau) if total is None else total
    half = total // 2
    out = {"G": gain, "bins": int(total), **settles(act, rec, half, total, n, bin_tu, tau, TARGET),
           "rate_blocks": rate_blocks(act, total, n, bin_tu, TARGET),
           "settles_if_cut_at_1.5_tau_theta": (lambda c: settles(act, rec, c // 2, c, n, bin_tu, tau, TARGET)
                                               if c <= total else None)(int(round(CUT_TAU * tau / bin_tu))),
           "first_bin_with_activity_above_1pct_of_points":
               int(np.argmax(act[:total] >= 0.01 * n)) if (act[:total] >= 0.01 * n).any() else None,
           "mean_theta_over_G_end": float(theta_end.mean() / gain) if total == act.size else None}
    if hits is not None:
        ever = (hits > 0).any(axis=1)
        out["bounds"] = {"points_ever_at_floor": int((hits[:, 0] > 0).sum()),
                         "points_ever_at_ceiling": int((hits[:, 1] > 0).sum()),
                         "share_ever_at_a_bound": float(ever.mean()),
                         "below_1pct": bool(ever.mean() < BOUND_SHARE)}
    return out


def summary() -> dict:
    out = {"what": "Stage 2a start check, 7 Nov 2026 (option A): G 1.00 and 1.45 at target 0.45, 2,000 points, "
                   "seed 0, B2 + A6, 2 tau_theta (DEV ONLY; nothing counts; no number locked or changed)",
           "commit": provenance.git_info(REPO).get("commit"),
           "check_t0.45_G2.0_stop1_off0": (hr._load(GATE) or {}).get("matches"),
           "starts": {}}
    thetas = {}
    for g in GAINS:
        s = run_summary(run_folder(g)) or {}
        s["tails"] = tails_summary(g)
        out["starts"][f"{g:.2f}"] = s
        thetas[g] = _stop_thetas(run_folder(g), g)
    ref = run_summary(REF, total=None)
    if ref is not None:
        ref.pop("mean_theta_over_G_end", None)
        ref["note"] = ("the 5 Nov run is exactly a 2 tau_theta run at G 2.0; its snapshots are at nearly "
                       "the same times; no bounds record was kept for it")
    out["G2.00_from_5_Nov_run"] = ref
    thetas[2.0] = _stop_thetas(REF, 2.0)
    pairs = {}
    for a, b, exact in ((1.0, 1.45, True), (1.0, 2.0, False), (1.45, 2.0, False)):
        if thetas[a] is not None and thetas[b] is not None:
            pairs[f"{a:.2f} vs {b:.2f}"] = {**p3c_flags(thetas[a], thetas[b]),
                                             "same_stop_times": exact}
    out["same_state_preview"] = pairs
    hr._write(OUT / "summary.json", out)
    return out


def run() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"7 Nov start check (G 1.00 and 1.45, target 0.45): {len(plan())} jobs left now. "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    s = summary()
    for g, v in s["starts"].items():
        print(f"G {g}: settles {v.get('settles')}; tails held {v['tails'].get('held')} of {v['tails'].get('tails')}",
              flush=True)
    print("Finished in", round((time.perf_counter() - t) / 3600, 2), "hours; results in", OUT / "summary.json",
          flush=True)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "run":
        run()
    elif cmd == "summary":
        summary()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
