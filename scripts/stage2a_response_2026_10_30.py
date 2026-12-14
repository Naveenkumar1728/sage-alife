"""Stage 2a, 30 Oct (second) night: background and response to a poke (STAGE2_SPEC.md §11; OQ-92).

DEV ONLY. Nothing here counts; no number is locked. N0 = 2,000, layout seed 0,
G = 2.0, B2 (tired threads) alone at its base numbers, B1 off, A6 at real speed with
its proposed numbers except the target: 0.25, 0.30, 0.35 and 0.40.

One command, ``python scripts/stage2a_response_2026_10_30.py night``, runs all of it on
3 worker processes. Every job writes its own output file and is skipped once that file
exists; the long A6 runs also checkpoint every 10,000 bins. It can be stopped at any
time (Ctrl+C) and started again with the same command.

Order:

0. Checks; if any fails, everything stops.
   - The 29 Oct B2 run (target 0.40) stop 1 tail, re-run: class, onset and firing count
     must match 29 Oct exactly.
   - The 29 Oct run's stop 1 twin job: its control twin is the run carried on from the
     stop, so its firings per bin must equal the saved run's exactly.
1. One A6 real-speed run (2 tau_theta) each at targets 0.25, 0.30, 0.35. Target 0.40 is
   the 29 Oct B2 run (same settings and code; reproduced bitwise on 30 Oct).
2. For each target, at each of the run's 5 stops:
   a. Background tails: 5 per stop, starting 0, 100, 200, 300 and 400 bins after the
      stop (pokes and A6 running in between), each 2,000 bins with pokes off, A6 on.
   b. The twin test. A control twin carries on from the stop, pokes and A6 on, for
      2,000 bins. Three perturbed twins do the same, each with an extra burst of 1, 5
      or 25 pokes at the first step, at distinct input points drawn from their own
      generator. Everything else is identical, every random stream included; the
      script checks this. The control twin also gives the background level and how
      evenly it is spread over points and regions.
      The control twin of stops 1–4 must equal the saved run's firings per bin.
3. ``night_summary.json``.

Output: runs/stage2a_response_2026-10-30/ (git-ignored).

Usage:
  python scripts/stage2a_response_2026_10_30.py night      # all of it (resumable)
  python scripts/stage2a_response_2026_10_30.py summary    # rebuild night_summary.json
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import sys
import time
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
warnings.filterwarnings("ignore")

SMOKE = os.environ.get("SAGE_RESP_SMOKE") == "1"
if SMOKE:  # a test of this script only: tiny lengths, its own folders; never a result
    os.environ["SAGE_B1B2_SMOKE"] = "1"

import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import stage2a_twins as tw  # noqa: E402
from sage import measure, provenance, snapshot  # noqa: E402

G, N0 = bb.PART3_G, bb.N0
OUT = REPO / "runs" / "stage2a_response_2026-10-30"
TARGETS = (0.25, 0.30, 0.35, 0.40)
SOURCE_TARGET = 0.40
SOURCE = bb.OUT / f"a6_B2_G{G}"  # the 29 Oct B2 run, target 0.40
TAIL_OFFSETS = (0, 100, 200, 300, 400)
TWIN_BINS = bb.TAIL_BINS  # 2,000: "gone later but within 2,000 bins"
BURSTS = (1, 5, 25)  # extra pokes in one step; background is about 2.4 per bin
BURST_SEED = 20261030
WORKERS = 3
if SMOKE:
    OUT = REPO / "runs" / "stage2a_response_smoke"
    SOURCE = OUT / "src_B2"  # a tiny stand-in for the 29 Oct run, made first
    TAIL_OFFSETS = (0, 5, 10, 15, 20)
    TWIN_BINS = 30


def over(target: float) -> dict:
    return {**bb.SETTINGS["B2"], **bb._a6_over(), "homeostasis.target_rate": target}


def folder(target: float) -> Path:
    return SOURCE if target == SOURCE_TARGET else OUT / f"a6_B2_target{target:.2f}_G{G}"


def results(target: float) -> Path:
    return OUT / f"target{target:.2f}"


def _write(path: Path, data) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".partial")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)


# ---------------------------------------------------------------- jobs (run in workers)

def a6_run_job(target: float, out_folder) -> None:
    """One A6-on real-speed run to 2 tau_theta, resumable."""
    out_folder = Path(out_folder)
    if (out_folder / "run.npz").is_file():
        return
    o = over(target)
    engine = bb._engine(G, o)
    total, half, stops, states, bin_tu = bb._part3_plan(engine)
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, total, stops=stops, state_marks=states,
                                      folder=out_folder, chunk=bb.CHUNK, smooth=bb.SMOOTH,
                                      fraction=bb.RHYTHM_FRACTION, record_every=bb.RECORD_EVERY,
                                      check_every=bb.CHECK_EVERY)
    np.savez_compressed(out_folder / "run.npz", activity=act, poked=pk, record=rec,
                        theta=engine.theta_now, stops=np.array(stops), half=half, total=total,
                        bin_tu=bin_tu, target=target, seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(out_folder)


def tail_job(target: float, stop_path, offset: int, out, compare_with=None) -> None:
    """Drive ``offset`` bins on from a saved stop (pokes and A6 on), then stop the pokes:
    a 2,000-bin tail with A6 on."""
    engine = bb._engine(G, over(target))
    meta = snapshot.load_snapshot(stop_path, engine)
    n = engine.geom.n_points
    if offset:
        ev = fz.events(n, bb.CHUNK)
        fz.advance_bins(engine, offset, ev, np.zeros(offset, np.int64), None, 0, bb.CHUNK)
    engine.lam_step = 0.0
    ev = bb._events(n)
    tact = np.zeros(bb.TAIL_BINS, np.int64)
    pts, bins = [], []
    t = time.perf_counter()
    bb._advance(engine, bb.TAIL_BINS, ev, tact, None, 0, pts, bins)
    p, b = np.concatenate(pts), np.concatenate(bins)
    quiet = measure.network_quiet(p, b, bb.TAIL_BINS, n, window=bb.QUIET_WINDOW,
                                  max_fraction=bb.QUIET_FRACTION)
    res = {"stop_file": str(stop_path), "stop_bin": int(meta["meta"]["bin"]), "offset": offset,
           "class": measure.classify_tail(quiet["onset_bins"], bb.FAST_BINS),
           "onset": quiet["onset_bins"], "tail_events": int(tact.sum()),
           "mean_per_bin": float(tact.mean()),
           "mean_per_bin_by_quarter": [float(x.mean()) for x in np.array_split(tact, 4)],
           "seconds": time.perf_counter() - t}
    if compare_with is not None:
        old = json.loads(Path(compare_with).read_text())
        res["matches"] = {k: res[k] == old[k] for k in ("class", "onset", "tail_events")}
        if not all(res["matches"].values()):
            _write(Path(out).with_name(Path(out).stem + "_MISMATCH.json"), {"new": res, "old": old})
            raise RuntimeError(f"CHECK FAILED: the re-run tail {out} does not match {compare_with}; "
                               "everything stopped.")
    _write(out, res)


def twin_job(target: float, stop: int, out) -> None:
    """The twin test at one stop: a control twin and one perturbed twin per burst size."""
    out = Path(out)
    src = folder(target)
    stop_path = src / f"stop{stop}.npz"
    o = over(target)
    t = time.perf_counter()
    control = bb._engine(G, o)
    snapshot.load_snapshot(stop_path, control)
    geom = control.geom
    act_c, pk_c, cnt_c = tw.run_counts(control, TWIN_BINS, bb.CHUNK)
    d = np.load(src / "run.npz")
    s = int(d["stops"][stop - 1])
    if s + TWIN_BINS <= int(d["total"]):  # stops 1-4: the run itself carried on from here
        if not np.array_equal(act_c, d["activity"][s:s + TWIN_BINS]):
            raise RuntimeError(f"CHECK FAILED: the control twin at {stop_path} does not carry on "
                               "the saved run exactly; everything stopped.")
    res = {"target": target, "stop": stop, "stop_bin": s, "bins": TWIN_BINS,
           "control_matches_saved_run": bool(s + TWIN_BINS <= int(d["total"])) or None,
           "background": tw.background(act_c, cnt_c, geom.region_id, geom.region_names,
                                       control.lines.bin_steps, int(control.n_ref)),
           "bursts": {}}
    arrays = {"control_activity": act_c, "control_poked": pk_c,
              "control_points": np.nonzero(cnt_c)[1].astype(np.int16),
              "control_bins": np.nonzero(cnt_c)[0].astype(np.int16),
              "control_counts": cnt_c[np.nonzero(cnt_c)].astype(np.int8)}
    seed = (BURST_SEED, int(round(target * 100)), stop)
    for size in BURSTS:
        twin = bb._engine(G, o)
        snapshot.load_snapshot(stop_path, twin)
        pts = tw.burst_points(twin.input_points, size, seed)
        resting = int((twin.rest[pts] > 0).sum())
        act_p, pk_p, cnt_p = tw.run_counts(twin, TWIN_BINS, bb.CHUNK, burst=pts)
        if not np.array_equal(twin.rng_state, control.rng_state):
            raise RuntimeError("CHECK FAILED: the burst shifted a random stream; everything stopped.")
        diff = tw.difference(cnt_c, cnt_p, geom.region_id, geom.region_names,
                             window=bb.QUIET_WINDOW, max_fraction=bb.QUIET_FRACTION,
                             fast_bins=bb.FAST_BINS)
        series = diff.pop("series")
        same_end = {"buf": bool(np.array_equal(twin.lines.buf.view(np.uint64),
                                               control.lines.buf.view(np.uint64))),
                    "rest": bool(np.array_equal(twin.rest, control.rest)),
                    "theta_now": bool(np.array_equal(twin.theta_now.view(np.uint64),
                                                     control.theta_now.view(np.uint64))),
                    "tire_r": bool(np.array_equal(twin.tire_r, control.tire_r))}
        res["bursts"][str(size)] = {
            "burst_points": pts.tolist(), "burst_points_resting": resting,
            "extra_poked_firings_bin0": int(pk_p[0] - pk_c[0]),
            "state_identical_at_end": same_end,
            "max_wave_difference_at_end": float(np.abs(twin.lines.buf - control.lines.buf).max()),
            **diff}
        nz = np.nonzero(cnt_p)
        arrays.update({f"b{size}_activity": act_p, f"b{size}_poked": pk_p,
                       f"b{size}_points": nz[1].astype(np.int16), f"b{size}_bins": nz[0].astype(np.int16),
                       f"b{size}_counts": cnt_p[nz].astype(np.int8),
                       f"b{size}_n_diff": series["n_diff"], f"b{size}_signed": series["signed"],
                       f"b{size}_cum_reached": series["cum_reached"]})
    res["seconds"] = time.perf_counter() - t
    fz._write_atomic(out.with_suffix(".npz"), **arrays)
    _write(out, res)


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


# ---------------------------------------------------------------- the plan

GATE_TAIL = results(SOURCE_TARGET) / "tails" / "stop1_off0.json"
GATE_TWIN = results(SOURCE_TARGET) / "twins" / "stop1.json"
GATE = (GATE_TAIL, GATE_TWIN)


def plan() -> list[fz.Job]:
    jobs: list[fz.Job] = []

    def add(key, tier, order, fn, args, out, deps=(), long=False):
        if not Path(out).is_file():
            jobs.append(fz.Job(key, tier, order, fn, args, Path(out), tuple(deps), long))

    src_ready = (SOURCE / "run.npz", SOURCE / "tail1.json")
    if SMOKE:
        add("smoke source run", -1, 0, "a6_run_job", (SOURCE_TARGET, SOURCE), SOURCE / "run.npz", long=True)
        add("smoke source tail 1", -1, 1, "tail_job", (SOURCE_TARGET, SOURCE / "stop1.npz", 0,
                                                        SOURCE / "tail1.json"),
            SOURCE / "tail1.json", deps=(SOURCE / "run.npz",))

    add("check: 29 Oct stop 1 tail", 0, 0, "tail_job",
        (SOURCE_TARGET, SOURCE / "stop1.npz", 0, GATE_TAIL, SOURCE / "tail1.json"), GATE_TAIL, deps=src_ready)
    add("check: 29 Oct stop 1 twins", 0, 1, "twin_job", (SOURCE_TARGET, 1, GATE_TWIN), GATE_TWIN,
        deps=src_ready)

    for t in TARGETS:
        if t != SOURCE_TARGET:
            add(f"run target {t:.2f}", 1, 0, "a6_run_job", (t, folder(t)), folder(t) / "run.npz",
                deps=GATE, long=True)
    for t in TARGETS:
        done = (folder(t) / "run.npz",)
        for i in range(1, 6):
            out = results(t) / "twins" / f"stop{i}.json"
            add(f"target {t:.2f} twins stop {i}", 2, 0, "twin_job", (t, i, out), out, deps=GATE + done)
            for off in TAIL_OFFSETS:
                out = results(t) / "tails" / f"stop{i}_off{off}.json"
                add(f"target {t:.2f} tail stop {i} +{off}", 2, 1, "tail_job",
                    (t, folder(t) / f"stop{i}.npz", off, out), out, deps=GATE + done)
    return jobs


# ---------------------------------------------------------------- summary

def _load(path: Path):
    return json.loads(Path(path).read_text()) if Path(path).is_file() else None


def run_stats(target: float) -> dict | None:
    f = folder(target)
    if not (f / "run.npz").is_file():
        return None
    d = np.load(f / "run.npz")
    act, pk, total, half = d["activity"], d["poked"], int(d["total"]), int(d["half"])
    bin_tu = float(d["bin_tu"])
    a = act[half:total].astype(float)
    m100 = a[:a.size // 100 * 100].reshape(-1, 100).mean(axis=1)
    m1000 = a[:a.size // 1000 * 1000].reshape(-1, 1000).mean(axis=1) if a.size >= 1000 else m100
    rh = bb._rhythm_flags(act, N0)
    blocks = [float(rh[i:i + 5000].mean()) for i in range(0, total, 5000)]
    with np.load(f / "stop5.npz") as z:
        hits, rate, theta = z["homeo_hits"], z["homeo_rate"] / target, z["theta_now"]
    floor = bb._a6_over()["homeostasis.floor"]
    return {"target": target, "run_folder": str(f), "bins": total,
            "mean_firings_per_bin_settled": float(a.mean()),
            "cv_of_100_bin_means": float(m100.std() / m100.mean()),
            "cv_of_1000_bin_means": float(m1000.std() / m1000.mean()),
            "range_of_100_bin_means": [float(m100.min()), float(m100.max())],
            "rate_over_target_settled": float(act[half:total].sum() / (N0 * (total - half) * bin_tu) / target),
            "m_direct_settled": float(1 - pk[half:total].sum() / max(act[half:total].sum(), 1)),
            "first_5000_block_at_least_90pct_in_rhythm": next((i * 5000 for i, x in enumerate(blocks) if x >= 0.9), None),
            "mean_theta_over_G_end": float(theta.mean() / G),
            "theta_over_G_drift_last_10000_bins": [[float(b), float(m) / G] for b, m in d["record"]
                                                   if b >= total - 10_000],
            "points_at_floor_end": int((theta <= floor * (1 + 1e-12)).sum()),
            "points_ever_at_floor": int((hits[:, 0] > 0).sum()),
            "per_point_rate_over_target_q05_q50_q95": [float(x) for x in np.percentile(rate, [5, 50, 95])],
            "points_within_10pct_of_target": float((abs(rate - 1) < 0.1).mean())}


def target_summary(target: float) -> dict:
    tails = {}
    for i in range(1, 6):
        for off in TAIL_OFFSETS:
            r = _load(results(target) / "tails" / f"stop{i}_off{off}.json")
            tails[f"stop{i}_off{off}"] = None if r is None else {
                k: r[k] for k in ("class", "onset", "mean_per_bin", "mean_per_bin_by_quarter")}
    got = [v["class"] for v in tails.values() if v]
    twins = {}
    for i in range(1, 6):
        r = _load(results(target) / "twins" / f"stop{i}.json")
        if r is not None:
            twins[f"stop{i}"] = {"background": r["background"],
                                 "control_matches_saved_run": r["control_matches_saved_run"],
                                 "bursts": {k: {x: v[x] for x in v if x != "burst_points"}
                                            for k, v in r["bursts"].items()}}
    by_size = {}
    for size in map(str, BURSTS):
        rows = [v["bursts"][size] for v in twins.values()]
        by_size[size] = {"classes": [r["class"] for r in rows],
                         "gone_at_bin": [r["gone_at_bin"] for r in rows],
                         "share_of_points_reached": [r["share_of_points_reached"] for r in rows],
                         "late_over_decorrelated": [r["late_over_decorrelated"] for r in rows],
                         "extra_firings_by_bin": [r["extra_firings_by_bin"] for r in rows]}
    return {"run": run_stats(target), "tails": tails,
            "tail_class_counts": {c: got.count(c) for c in measure.TAIL_CLASSES},
            "twins": twins, "twins_by_burst_size": by_size}


def night_summary() -> dict:
    out = {"what": "Stage 2a, 30 Oct second night: background and response to a poke, B2 alone, "
                   "targets 0.25-0.40 (DEV ONLY; nothing counts; no number locked)",
           "commit": provenance.git_info(REPO).get("commit"),
           "bursts": list(BURSTS), "tail_offsets": list(TAIL_OFFSETS), "twin_bins": TWIN_BINS,
           "checks": {"stop1_tail_vs_29oct": (_load(GATE_TAIL) or {}).get("matches"),
                      "stop1_control_twin_vs_saved_run":
                          (_load(GATE_TWIN) or {}).get("control_matches_saved_run")},
           "targets": {f"{t:.2f}": target_summary(t) for t in TARGETS}}
    _write(OUT / "night_summary.json", out)
    return out


def night() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    left = plan()
    print(f"30 Oct second night: {len(left)} jobs left now (more appear as results arrive). "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    out = night_summary()
    for k, v in out["targets"].items():
        print(f"target {k}: tails {v['tail_class_counts']}; twins "
              + ", ".join(f"{s} pokes {r['classes']}" for s, r in v["twins_by_burst_size"].items()),
              flush=True)
    print("Night finished in", round((time.perf_counter() - t) / 3600, 2), "hours; results in",
          OUT / "night_summary.json", flush=True)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "night":
        night()
    elif cmd == "summary":
        night_summary()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
