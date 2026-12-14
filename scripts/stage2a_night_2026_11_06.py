"""Stage 2a, 6 Nov 2026 night (OQ-108, options 2 and 3): target 0.45 before the lock.
DEV ONLY; nothing counts; no number is locked. B2 base, A6 (target 0.45), G = 2.0, seed 0.

Checks first; any failure stops everything:
- **2,000 points:** the target-0.45 tail at stop 5, +900 (5 Nov) is re-run from its saved
  snapshot; class, onset and firing count must equal the saved tail.
- **5,000 points:** the 2 Nov 5,000-point tail at stop 1, +0 (target 0.40) is re-run with
  this script's 5,000-point engine; it must equal the saved tail. This checks the engine
  the 5,000-point run below is built with.

**Option 2 first: prove 98% at 2,000 points.** 240 more target-0.45 tails, 24 per snapshot
of the 200-tail screen, from starts not used yet: snapshots 1-5 (the A6 run's stops; starts
0-900 used) at 1,000, 1,100, ..., 3,300 bins after the snapshot; snapshots 6-10 (the
continuation's stops; starts 0-2,900 used) at 3,000, 3,100, ..., 5,300. Then 2,000 bins with
pokes off and A6 on, as before.
- **Fixed size, one verdict at the end** (declared here, before the run): over all 440
  tails, 98% per tail is proven if the lower end of the 95% lifetime interval (exponential,
  exact chi-square, with the counts scaled to the effective number of independent states
  as in the screen) is at least 2,000 / -ln 0.98 = 98,997 bins. With the screen's one
  death, this holds if at most about 2 of the 240 new tails go out (3 in all, depending on
  when they go out).
- Also reported: the share that held (Clopper-Pearson), the effective states, troughs,
  saturation and the guard, as in the screen.

**Option 3 next: target 0.45 at 5,000 points** (seed 0, the 5,000-point reference geometry,
T_fade = 53 bins). It starts once no option-2 tail is left waiting.
- One A6 real-speed run to 2 tau_theta (227,908 bins, about 4 hours alone), stops at its
  own 5 points in the second half;
- 50 tails: at each stop, starts 0, 100, ..., 900 bins after it, then 2,000 bins with pokes
  off and A6 on. Every tail saves its firings.
- Reported: tails held, lifetime and share with exact intervals, troughs, saturation, the
  guard, the run's settling (rate against target, threshold drift per tau_theta, points at
  the floor), and the 2 Nov 5,000-point target-0.40 tails (24 of 25 held) alongside.
  50 tails can show only "at least about 93% per tail" if all hold: this is a check that
  the gain carries over, not a proof of 98%.

One command runs it all on 3 worker processes. Each job writes its own file and is skipped
once that file exists; the 5,000-point run checkpoints every 10,000 bins. Ctrl+C stops
safely; the same command resumes. About 8 hours in all: option 2 about 2 hours, the 5,000-point
run about 4 hours (alone on one worker), its 50 tails about 2 hours.

  python scripts/stage2a_night_2026_11_06.py run       # everything (resumable)
  python scripts/stage2a_night_2026_11_06.py summary   # rebuild the summary

Output: runs/stage2a_night_2026-11-06/ (git-ignored); summary.json there.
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

import stage2a_holdrate_2026_11_05 as hr  # noqa: E402
import stage2a_holdscreen_2026_11_05 as hs  # noqa: E402
import stage2a_night_2026_11_02 as n2  # noqa: E402
import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
from sage import measure, provenance, snapshot  # noqa: E402

NAME = "t0.45"
TARGET = 0.45
N_BIG = 5000
OUT = REPO / "runs" / "stage2a_night_2026-11-06"
WORKERS = 3
# option 2: 24 new starts per snapshot, none used before
OPT2_OFFSETS = {**{s: tuple(range(1000, 3400, 100)) for s in range(1, 6)},
                **{s: tuple(range(3000, 5400, 100)) for s in range(6, 11)}}
# option 3: 10 starts per stop, as the 5 Nov hold-rate run
OPT3_OFFSETS = tuple(range(0, 1000, 100))
GOOD_RATE_LIFETIME = float(-bb.TAIL_BINS / np.log(0.98))  # 98,997 bins

GATE2 = OUT / "checks" / "t0.45_N2000_stop5_off900.json"
GATE3 = OUT / "checks" / "t0.40_N5000_stop1_off0.json"
GATES = (GATE2, GATE3)
SAVED2 = hr.tail_path(NAME, 5, 900)
SAVED3 = n2.OUT / f"N{N_BIG}" / "tails" / "stop1_off0.json"


def big_folder(target: float = TARGET) -> Path:
    return OUT / f"a6_t{target:.2f}_N{N_BIG}_G{n2.G}"


def opt2_tail_path(stop: int, off: int) -> Path:
    return OUT / "opt2" / NAME / f"stop{stop}_off{off}.json"


def opt3_tail_path(stop: int, off: int) -> Path:
    return OUT / "opt3" / f"N{N_BIG}" / f"stop{stop}_off{off}.json"


def engine_big(target: float):
    """B2 + A6 at ``target``, G = 2.0, seed 0, at 5,000 points: the 2 Nov 5,000-point
    engine (``stage2a_night_2026_11_02.engine_n``) with only the target changed."""
    saved = n2.OVER
    try:
        n2.OVER = {**saved, "homeostasis.target_rate": target}
        return n2.engine_n(N_BIG)
    finally:
        n2.OVER = saved


# ---------------------------------------------------------------- jobs (run in workers)

def opt2_tail_job(stop: int, offset: int, out, compare_with=None) -> None:
    """A 2,000-point target-0.45 tail from the 200-tail screen's snapshot ``stop``."""
    hs.tail_job(NAME, stop, offset, out, compare_with)


def big_run_job(target: float, folder) -> None:
    """One 5,000-point A6 real-speed run to 2 tau_theta, resumable."""
    folder = Path(folder)
    if (folder / "run.npz").is_file():
        return
    engine = engine_big(target)
    total, half, stops, states, bin_tu = bb._part3_plan(engine)
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, total, stops=stops, state_marks=states, folder=folder,
                                      chunk=bb.CHUNK, smooth=bb.SMOOTH, fraction=bb.RHYTHM_FRACTION,
                                      record_every=bb.RECORD_EVERY, check_every=bb.CHECK_EVERY)
    fz._write_atomic(folder / "run.npz", activity=act, poked=pk, record=rec, theta=engine.theta_now,
                     stops=np.array(stops), half=half, total=total, bin_tu=bin_tu, target=target,
                     n0=N_BIG, seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(folder)


def big_tail_job(target: float, stop_path, offset: int, out, compare_with=None) -> None:
    """``offset`` bins on from a saved 5,000-point stop (pokes and A6 on), then a 2,000-bin
    tail with pokes off and A6 on, classed with T_fade for 5,000 points. Saves every tail
    firing and each point's driven firings (as the 5 Nov tails)."""
    out = Path(out)
    engine = engine_big(target)
    meta = snapshot.load_snapshot(stop_path, engine)
    n = engine.geom.n_points
    driven = np.zeros(n, np.int64)
    if offset:
        fz.advance_bins(engine, offset, fz.events(n, bb.CHUNK), np.zeros(offset, np.int64), None, 0,
                        bb.CHUNK, counts=driven)
    engine.lam_step = 0.0
    tb = bb.TAIL_BINS
    tact = np.zeros(tb, np.int64)
    pts, bins = [], []
    t = time.perf_counter()
    bb._advance(engine, tb, bb._events(n), tact, None, 0, pts, bins)
    p, b = np.concatenate(pts), np.concatenate(bins)
    quiet = measure.network_quiet(p, b, tb, n, window=bb.QUIET_WINDOW, max_fraction=bb.QUIET_FRACTION)
    geom = engine.geom
    fast = n2.FAST[N_BIG]
    res = {"n0": n, "target": target, "stop_file": str(stop_path), "stop_bin": int(meta["meta"]["bin"]),
           "offset": offset, "fast_bins": fast,
           "class": measure.classify_tail(quiet["onset_bins"], fast),
           "onset": quiet["onset_bins"], "tail_events": int(tact.sum()),
           "mean_per_bin": float(tact.mean()),
           "mean_per_bin_by_quarter": [float(x.mean()) for x in np.array_split(tact, 4)],
           "guard": hr.guard(p, b, tb, geom.region_id, list(geom.region_names)),
           "driven_bins_before": offset,
           "driven_silent_regions": None if not offset else
           [geom.region_names[i] for i, c in enumerate(np.bincount(geom.region_id, weights=driven,
                                                                    minlength=len(geom.region_names)))
            if c == 0],
           "bin_steps": int(engine.lines.bin_steps), "n_ref": int(engine.n_ref),
           "seconds": time.perf_counter() - t}
    if compare_with is not None:
        old = json.loads(Path(compare_with).read_text())
        res["matches"] = {k: res[k] == old[k] for k in ("class", "onset", "tail_events")}
        if not all(res["matches"].values()):
            hr._write(out.with_name(out.stem + "_MISMATCH.json"), {"new": res, "old": old})
            raise RuntimeError(f"CHECK FAILED: the re-run tail {out} does not match {compare_with}; "
                               "everything stopped.")
    fz._write_atomic(out.with_suffix(".npz"), points=p.astype(np.int16), bins=b.astype(np.int16),
                     activity=tact, driven_counts=driven.astype(np.int32))
    hr._write(out, res)


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


# ---------------------------------------------------------------- the plan

def plan() -> list[fz.Job]:
    jobs: list[fz.Job] = []

    def add(key, tier, order, fn, args, out, deps=(), long=False):
        if not Path(out).is_file():
            jobs.append(fz.Job(key, tier, order, fn, args, Path(out), tuple(deps), long))

    add("check: t0.45 2,000 points stop 5 +900", 0, 0, "opt2_tail_job", (5, 900, GATE2, SAVED2), GATE2,
        deps=(hs.stop_file(NAME, 5), SAVED2))
    add("check: t0.40 5,000 points stop 1 +0", 0, 1, "big_tail_job",
        (0.40, n2.big_folder() / "stop1.npz", 0, GATE3, SAVED3), GATE3,
        deps=(n2.big_folder() / "stop1.npz", SAVED3))
    for stop, offs in OPT2_OFFSETS.items():
        for off in offs:
            out = opt2_tail_path(stop, off)
            add(f"option 2 tail stop {stop} +{off}", 1, off, "opt2_tail_job", (stop, off, out), out,
                deps=GATES + (hs.stop_file(NAME, stop),))
    # Option 3 runs after option 2: tier 2 starts only on a worker no option-2 tail is
    # waiting for (not ``long``, so it may start while the last option-2 tails finish).
    big = big_folder()
    add(f"option 3 run, {N_BIG} points", 2, 0, "big_run_job", (TARGET, big), big / "run.npz", deps=GATES)
    for i in range(1, 6):
        for off in OPT3_OFFSETS:
            out = opt3_tail_path(i, off)
            add(f"option 3 tail stop {i} +{off}", 3, off, "big_tail_job", (TARGET, big / f"stop{i}.npz", off, out),
                out, deps=GATES + (big / "run.npz",))
    return jobs


# ---------------------------------------------------------------- summary

def opt2_rows_spec() -> list[tuple[int, int, Path]]:
    """The screen's 200 target-0.45 tails plus the 240 new ones."""
    new = [(s, o, opt2_tail_path(s, o)) for s, offs in OPT2_OFFSETS.items() for o in offs]
    return hs.tail_rows_spec(NAME) + new


def proof_98(lifetime_effective: dict) -> dict:
    """The declared option-2 verdict: the 95% lifetime interval's lower end (effective
    counts) against 98,997 bins."""
    lo = float(lifetime_effective["interval_bins"][0])
    return {"lifetime_lower_95_bins": lo, "needed_bins": GOOD_RATE_LIFETIME,
            "proven_98": bool(lo >= GOOD_RATE_LIFETIME),
            "rule": "98% per tail proven iff the lower end of the 95% exact lifetime interval, with counts "
                    "scaled to the effective number of independent states, is >= 2,000 / -ln 0.98 bins; "
                    "fixed size (440 tails), one look"}


def opt2_summary() -> dict:
    s = hs.setting_summary(NAME, spec=opt2_rows_spec())
    if s.get("tails"):
        s["new_tails"] = sum(1 for st, o, p in opt2_rows_spec()[200:] if Path(p).is_file())
        if "lifetime_effective" in s:
            s["verdict"] = proof_98(s["lifetime_effective"])
    return s


def big_run_stats(folder: Path, target: float) -> dict | None:
    if not (folder / "run.npz").is_file():
        return None
    d = np.load(folder / "run.npz")
    act, pk, total, half = d["activity"], d["poked"], int(d["total"]), int(d["half"])
    bin_tu = float(d["bin_tu"])
    a = act[half:total].astype(float)
    m100 = a[:a.size // 100 * 100].reshape(-1, 100).mean(axis=1)
    theta = d["theta"]
    rec = np.asarray(d["record"], float)
    second = rec[rec[:, 0] >= half]
    drift = None
    if second.shape[0] >= 2:
        slope = np.polyfit(second[:, 0], second[:, 1], 1)[0]  # the run is 2 tau_theta: tau_theta = total / 2
        drift = float(abs(slope) * (total / 2) / second[:, 1].mean())
    floor = bb._a6_over()["homeostasis.floor"]
    rate = float(act[half:total].sum() / (N_BIG * (total - half) * bin_tu) / target)
    out = {"n0": N_BIG, "target": target, "bins": total, "bin_time_units": bin_tu,
           "mean_firings_per_bin_settled": float(a.mean()),
           "rate_over_target_settled": rate,
           "settles_rate_within_5pct": bool(abs(rate - 1) <= 0.05),
           "theta_drift_per_tau_theta_second_half": drift,
           "settles_theta_drift_below_5pct": None if drift is None else bool(drift < 0.05),
           "m_direct_settled": float(1 - pk[half:total].sum() / max(a.sum(), 1)),
           "cv_of_100_bin_means": float(m100.std() / m100.mean()) if m100.size else None,
           "share_of_bins_in_rhythm_settled": float(bb._rhythm_flags(act, N_BIG)[half:total].mean()),
           "mean_theta_over_G_end": float(theta.mean() / n2.G),
           "points_at_floor_end": int((theta <= floor * (1 + 1e-12)).sum()),
           "seconds_last_session": float(d["seconds_last_session"])}
    return out


def opt3_summary() -> dict:
    rows = []
    for i in range(1, 6):
        for off in OPT3_OFFSETS:
            r = hr._load(opt3_tail_path(i, off))
            if r is not None:
                rows.append({"stop": i, "offset": off, "path": opt3_tail_path(i, off), **r})
    out = {"run": big_run_stats(big_folder(), TARGET), "tails": len(rows)}
    if rows:
        tb = bb.TAIL_BINS
        held = [r for r in rows if r["class"] == "holds"]
        out["tail_class_counts"] = {c: [r["class"] for r in rows].count(c) for c in measure.TAIL_CLASSES}
        out["went_out"] = [{"stop": r["stop"], "offset": r["offset"], "onset": r["onset"], "class": r["class"]}
                           for r in rows if r["onset"] is not None]
        out["lifetime"] = hr.lifetime([r["onset"] for r in rows], tb)
        out["hold_share"] = hr.hold_share(len(held), len(rows))
        tr = [hs._npz_trough(r["path"], N_BIG) for r in rows]
        tr = [v for v in tr if v is not None]
        if tr:
            out["trough_median"] = float(np.median(tr))
            out["trough_below_2.5pct_of_points"] = int(sum(v < 0.025 * N_BIG for v in tr))  # 50 at 2,000 points
            out["troughs"] = [int(v) for v in tr]
        bs, nr = rows[0]["bin_steps"], rows[0]["n_ref"]
        if held:
            out["held_tail_saturation_busiest"] = measure.saturation(
                max(r["mean_per_bin"] for r in held) / N_BIG, bs, nr, 0.8)
            shares = [r["guard"]["share_of_points_firing"] for r in held]
            out["guard_held_tails"] = {
                "tails_checked": len(held), "share_of_points_firing_last_500_min": float(min(shares)),
                "tails_below_half": int(sum(s < hr.GUARD_HALF for s in shares)),
                "tails_with_a_silent_region": int(sum(bool(r["guard"]["silent_regions"]) for r in held)),
                "driven_silent_region_tails": int(sum(bool(r.get("driven_silent_regions")) for r in rows))}
        if out["run"] is not None:
            out["run"]["saturation_settled"] = measure.saturation(
                out["run"]["mean_firings_per_bin_settled"] / N_BIG, bs, nr, 0.8)
    base = [hr._load(n2.OUT / f"N{N_BIG}" / "tails" / f"stop{i}_off{o}.json")
            for i in range(1, 6) for o in n2.TAIL_OFFSETS]
    base = [r for r in base if r is not None]
    if base:
        out["for_comparison_2nov_target_0.40"] = {
            "tails": len(base),
            "tail_class_counts": {c: [r["class"] for r in base].count(c) for c in measure.TAIL_CLASSES},
            "lifetime": hr.lifetime([r["onset"] for r in base], bb.TAIL_BINS),
            "hold_share": hr.hold_share(sum(r["class"] == "holds" for r in base), len(base))}
    return out


def summary() -> dict:
    out = {"what": "Stage 2a, 6 Nov night: target 0.45 before the lock (OQ-108 options 2 and 3), seed 0, "
                   "G = 2.0, B2 base (DEV ONLY; nothing counts; no number locked)",
           "commit": provenance.git_info(REPO).get("commit"), "tail_bins": bb.TAIL_BINS,
           "checks": {"t0.45_N2000_stop5_off900": (hr._load(GATE2) or {}).get("matches"),
                      "t0.40_N5000_stop1_off0": (hr._load(GATE3) or {}).get("matches")},
           "option2_N2000": opt2_summary(),
           "option3_N5000": opt3_summary()}
    hr._write(OUT / "summary.json", out)
    return out


def run() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"6 Nov night (option 2, then option 3): {len(plan())} jobs left now. "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    s = summary()
    o2, o3 = s["option2_N2000"], s["option3_N5000"]
    print(f"option 2: {o2.get('tail_class_counts')}; proven 98%: {(o2.get('verdict') or {}).get('proven_98')}",
          flush=True)
    print(f"option 3: {o3.get('tail_class_counts')}", flush=True)
    print("Finished in", round((time.perf_counter() - t) / 3600, 2), "hours; results in",
          OUT / "summary.json", flush=True)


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
