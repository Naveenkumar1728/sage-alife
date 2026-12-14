"""Stage 2a, 2 Nov 2026 night: the averaged response to a poke, then the 5,000-point check
(STAGE2_SPEC.md §12; OQ-94, OQ-96). DEV ONLY.

Nothing here counts; no number is locked. B2 (tired threads) alone at its base numbers,
B1 off, A6 at its proposed numbers with target 0.40 per point (OQ-95), G = 2.0, seed 0.

One command, ``python scripts/stage2a_night_2026_11_02.py night``, runs all of it on 3
worker processes. Every job writes its own output file and is skipped once that file
exists; the 5,000-point A6 run also checkpoints every 10,000 bins. It can be stopped at
any time (Ctrl+C) and started again with the same command; an unfinished burst job
starts again from its beginning.

Order (OQ-94 first):

1. OQ-94, 2,000 points, the 29 Oct B2 run (target 0.40). At each of its 5 stops the
   run carries on (pokes and A6 on) as the control. Every 100 bins (40 moments per stop,
   200 in all) two branches are taken from the control's exact state: one with 1 extra
   poke and one with 5 at the first step (the single poke is the first of the 5, at
   input points drawn from their own generator). Each branch runs 300 bins and is
   compared with the control over the same bins.
   Checks; any failure stops everything:
   - a branch with no burst equals the control bitwise, at each stop;
   - every branch's random stream equals the control's;
   - at stops 1-4 the control equals the saved run's firings per bin.
   Stop 1's job runs first and gates everything else. The 5,000-point A6 run (the
   longest job) then starts next to the remaining burst jobs; OQ-94 still ends first.
2. OQ-96, 5,000 points, seed 0, same per-point target 0.40: one A6 real-speed run
   (2 tau_theta), then at each of its 5 stops 5 background tails (starting 0, 100, 200,
   300, 400 bins after the stop; pokes off, A6 on, 2,000 bins; T_fade = 53 bins at
   5,000) and the spread of the driven background over the 2,000 bins after the stop.
3. ``night_summary.json``: the averaged extra activity after a burst, window by window,
   and when it returns for good inside (a) the band that averaging 200 background-only
   differences gives and (b) the burst-to-burst 95% interval; the pattern divergence
   (chaos), reported only; the 5,000-point background next to the 2,000-point one.

Output: runs/stage2a_2026-11-02/ (git-ignored).

Usage:
  python scripts/stage2a_night_2026_11_02.py night      # all of it (resumable)
  python scripts/stage2a_night_2026_11_02.py summary    # rebuild night_summary.json
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import shutil
import sys
import time
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
warnings.filterwarnings("ignore")

SMOKE = os.environ.get("SAGE_N2_SMOKE") == "1"
if SMOKE:  # a test of this script only: tiny lengths, its own folders; never a result
    os.environ["SAGE_B1B2_SMOKE"] = "1"

import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import stage2a_twins as tw  # noqa: E402
from sage import config, measure, provenance, runner, sim, snapshot  # noqa: E402

G, SEED, TARGET = bb.PART3_G, bb.SEED, 0.40
OUT = REPO / "runs" / "stage2a_2026-11-02"
SRC = bb.OUT / f"a6_B2_G{G}"  # the 29 Oct B2 run, target 0.40, 2,000 points
MOMENTS = tuple(range(0, 4000, 100))  # 40 per stop
LENGTH = 300
SIZES = (1, 5)
BURST_SEED = 20261102
WIDTH = 10  # window for "returns inside the band", as the Stage 1 quiet window
PAIRS = 20000  # random background-only pairs for the band
N_BIG = 5000
# T_fade per size: the frozen passive fade times (CLAUDE.md §15.3 U2: 40 bins at 2,000, 53 at 5,000)
FAST = {n: int(json.loads((REPO / "runs" / "phaseC" / f"passive_fade_N{n}.json").read_text())["fast_bins"])
        for n in (2000, 5000)}
TAIL_OFFSETS = (0, 100, 200, 300, 400)
SPREAD_BINS = 2000
WORKERS = 3
RESPONSE_NIGHT = REPO / "runs" / "stage2a_response_2026-10-30" / "night_summary.json"
if SMOKE:
    OUT = REPO / "runs" / "stage2a_n2_smoke"
    SRC = OUT / "src_B2"
    MOMENTS, LENGTH, PAIRS = (0, 10, 20, 30), 30, 500
    TAIL_OFFSETS, SPREAD_BINS = (0, 5, 10, 15, 20), 30

OVER = {**bb.SETTINGS["B2"], **bb._a6_over(), "homeostasis.target_rate": TARGET}


def engine_n(n0: int):
    """B2 + A6 (target 0.40), G = 2.0, seed 0, at ``n0`` points. At 2,000 points this is
    the 29 Oct run's engine (``bb._engine``)."""
    if n0 == bb.N0:
        return bb._engine(G, OVER)
    cfg = config.load(REPO / "configs" / "baseline.toml")
    spec = runner.RunSpec(run_id=f"n2_N{n0}", leg="stage2a_dev", n0=n0, gain=G, mode="excitable",
                          seed=SEED, r_poke=bb.R_POKE, bins_after_transient=bb.DRIVEN_BINS,
                          tail_bins=bb.TAIL_BINS, early_stop=False, dev=True, reportable=False)
    run_cfg = config.apply_overrides(runner._run_config(cfg, spec), OVER)
    config.validate(run_cfg, for_run=True)
    runner.check_a6_allowed(run_cfg, spec)
    runner.check_mechanisms_allowed(run_cfg, spec)
    frozen = json.loads((REPO / "runs" / "phaseC" / f"reference_N{n0}.json").read_text())
    geom, _, table = runner.build_substrate(run_cfg, spec, frozen)
    return sim.build_sim(geom, table, run_cfg, poke_seed=SEED + runner._POKE_SEED_OFFSET)


def _engine_2000():
    return engine_n(bb.N0)


def big_folder() -> Path:
    return OUT / f"a6_B2_target{TARGET:.2f}_N{N_BIG}_G{G}"


def _write(path: Path, data) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".partial")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)


# ---------------------------------------------------------------- jobs (run in workers)

def a6_run_job(n0: int, folder) -> None:
    """One A6-on real-speed run to 2 tau_theta, resumable."""
    folder = Path(folder)
    if (folder / "run.npz").is_file():
        return
    engine = engine_n(n0)
    total, half, stops, states, bin_tu = bb._part3_plan(engine)
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, total, stops=stops, state_marks=states,
                                      folder=folder, chunk=bb.CHUNK, smooth=bb.SMOOTH,
                                      fraction=bb.RHYTHM_FRACTION, record_every=bb.RECORD_EVERY,
                                      check_every=bb.CHECK_EVERY)
    np.savez_compressed(folder / "run.npz", activity=act, poked=pk, record=rec,
                        theta=engine.theta_now, stops=np.array(stops), half=half, total=total,
                        bin_tu=bin_tu, target=TARGET, n0=n0,
                        seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(folder)


def burst_job(stop: int, out) -> None:
    """OQ-94 at one stop of the 2,000-point run: 40 moments x (1 and 5 extra pokes)."""
    out = Path(out)
    t = time.perf_counter()
    probe = _engine_2000()
    bursts = []
    for k in range(len(MOMENTS)):
        five = tw.burst_points(probe.input_points, max(SIZES), (BURST_SEED, stop, k))
        bursts.append({s: five[:s] for s in SIZES})
    tmp = OUT / "tmp" / f"stop{stop}"
    if tmp.is_dir():
        shutil.rmtree(tmp)  # left by a stopped job; it starts again from its beginning
    res = tw.burst_train(_engine_2000, SRC / f"stop{stop}.npz", moments=MOMENTS, length=LENGTH,
                         bursts=bursts, chunk=bb.CHUNK, tmp=tmp)
    shutil.rmtree(tmp, ignore_errors=True)
    d = np.load(SRC / "run.npz")
    s0 = int(d["stops"][stop - 1])
    n = res["control_activity"].size
    matches = None
    if s0 + n <= int(d["total"]):
        matches = bool(np.array_equal(res["control_activity"], d["activity"][s0:s0 + n]))
        if not matches:
            raise RuntimeError(f"CHECK FAILED: the control at stop {stop} does not carry on the saved run; "
                               "everything stopped.")
    arrays = {"control_activity": res["control_activity"], "control_poked": res["control_poked"],
              "moments": res["moments"]}
    for s, r in res["sizes"].items():
        arrays.update({f"b{s}_{k}": v for k, v in r.items()})
        arrays[f"b{s}_points"] = np.array([b[s] for b in bursts])
    fz._write_atomic(out.with_suffix(".npz"), **arrays)
    _write(out, {"stop": stop, "stop_bin": s0, "moments": list(MOMENTS), "length": LENGTH,
                 "sizes": list(SIZES), "zero_branch_matches_control": res["zero_branch_matches_control"],
                 "control_matches_saved_run": matches,
                 "decorrelated_reference_mean": res["decorrelated_reference_mean"],
                 "seconds": time.perf_counter() - t})


def tail_job(n0: int, stop_path, offset: int, out) -> None:
    """Drive ``offset`` bins on from a saved stop (pokes and A6 on), then stop the pokes:
    a 2,000-bin tail with A6 on, classed with T_fade for ``n0``."""
    engine = engine_n(n0)
    meta = snapshot.load_snapshot(stop_path, engine)
    n = engine.geom.n_points
    if offset:
        fz.advance_bins(engine, offset, fz.events(n, bb.CHUNK), np.zeros(offset, np.int64), None, 0, bb.CHUNK)
    engine.lam_step = 0.0
    tact = np.zeros(bb.TAIL_BINS, np.int64)
    pts, bins = [], []
    t = time.perf_counter()
    bb._advance(engine, bb.TAIL_BINS, bb._events(n), tact, None, 0, pts, bins)
    p, b = np.concatenate(pts), np.concatenate(bins)
    quiet = measure.network_quiet(p, b, bb.TAIL_BINS, n, window=bb.QUIET_WINDOW,
                                  max_fraction=bb.QUIET_FRACTION)
    _write(out, {"n0": n0, "stop_file": str(stop_path), "stop_bin": int(meta["meta"]["bin"]),
                 "offset": offset, "fast_bins": FAST[n0],
                 "class": measure.classify_tail(quiet["onset_bins"], FAST[n0]),
                 "onset": quiet["onset_bins"], "tail_events": int(tact.sum()),
                 "mean_per_bin": float(tact.mean()),
                 "mean_per_bin_by_quarter": [float(x.mean()) for x in np.array_split(tact, 4)],
                 "seconds": time.perf_counter() - t})


def spread_job(n0: int, stop_path, out) -> None:
    """The driven background over the bins after a stop: level and evenness."""
    engine = engine_n(n0)
    snapshot.load_snapshot(stop_path, engine)
    act, _, counts = tw.run_counts(engine, SPREAD_BINS, bb.CHUNK)
    g = engine.geom
    res = tw.background(act, counts, g.region_id, g.region_names, engine.lines.bin_steps, int(engine.n_ref))
    fz._write_atomic(Path(out).with_suffix(".npz"), per_point=counts.sum(axis=0), activity=act)
    _write(out, {"n0": n0, "stop_file": str(stop_path), **res})


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


# ---------------------------------------------------------------- the plan

GATE = (OUT / "bursts" / "stop1.json",)


def plan() -> list[fz.Job]:
    jobs: list[fz.Job] = []

    def add(key, tier, order, fn, args, out, deps=(), long=False):
        if not Path(out).is_file():
            jobs.append(fz.Job(key, tier, order, fn, args, Path(out), tuple(deps), long))

    src_ready = (SRC / "run.npz",)
    if SMOKE:
        add("smoke source run", -1, 0, "a6_run_job", (bb.N0, SRC), SRC / "run.npz", long=True)
    add("OQ-94 bursts stop 1 (gate)", 0, 0, "burst_job", (1, GATE[0]), GATE[0], deps=src_ready)
    for i in range(2, 6):
        out = OUT / "bursts" / f"stop{i}.json"
        add(f"OQ-94 bursts stop {i}", 1, 1, "burst_job", (i, out), out, deps=GATE + src_ready)
    # The 5,000-point run is the longest job, so it starts as soon as the check has passed,
    # next to the burst jobs (4 burst jobs on 2 workers end as soon as on 3).
    big = big_folder()
    add(f"OQ-96 run, {N_BIG} points", 1, 0, "a6_run_job", (N_BIG, big), big / "run.npz",
        deps=GATE, long=True)
    done = (big / "run.npz",)
    for i in range(1, 6):
        out = OUT / f"N{N_BIG}" / "spread" / f"stop{i}.json"
        add(f"OQ-96 spread stop {i}", 2, 1, "spread_job", (N_BIG, big / f"stop{i}.npz", out), out,
            deps=GATE + done)
        for off in TAIL_OFFSETS:
            out = OUT / f"N{N_BIG}" / "tails" / f"stop{i}_off{off}.json"
            add(f"OQ-96 tail stop {i} +{off}", 2, 2, "tail_job", (N_BIG, big / f"stop{i}.npz", off, out),
                out, deps=GATE + done)
    return jobs


# ---------------------------------------------------------------- summary

def _load(path: Path):
    return json.loads(Path(path).read_text()) if Path(path).is_file() else None


def _r(x, nd=3):
    return None if x is None else round(float(x), nd)


def split_half(w: np.ndarray) -> dict:
    """Do the two halves of the bursts (alternate moments) tell the same story? A window
    is a replicated excursion if both halves' 95% intervals exclude 0 on the same side."""
    a, b = w[0::2], w[1::2]
    ma, la, ha = tw.burst_interval(a)
    mb, lb, hb = tw.burst_interval(b)
    up = (la > 0) & (lb > 0)
    down = (ha < 0) & (hb < 0)
    late = slice(4, None)
    return {"split_half_correlation_windows_from_bin_40":
                _r(np.corrcoef(ma[late], mb[late])[0, 1]) if w.shape[1] > 5 else None,
            "replicated_excursions_up_at_bin": [int(i) * WIDTH for i in np.flatnonzero(up)],
            "replicated_excursions_down_at_bin": [int(i) * WIDTH for i in np.flatnonzero(down)]}


def response_summary() -> dict | None:
    files = [OUT / "bursts" / f"stop{i}.npz" for i in range(1, 6)]
    if not all(f.is_file() for f in files):
        return None
    z = [np.load(f) for f in files]
    js = [_load(OUT / "bursts" / f"stop{i}.json") for i in range(1, 6)]
    segs = np.concatenate([np.stack([d["control_activity"][m:m + LENGTH] for m in d["moments"]]) for d in z])
    lo_bg, hi_bg = tw.background_band(segs, WIDTH, PAIRS, (BURST_SEED, 0))
    decor = float(np.mean([j["decorrelated_reference_mean"] for j in js]))
    out = {"bursts_per_size": int(segs.shape[0]), "length_bins": LENGTH, "window_bins": WIDTH,
           "checks": {"zero_branch_matches_control": [j["zero_branch_matches_control"] for j in js],
                      "control_matches_saved_run": [j["control_matches_saved_run"] for j in js]},
           "background_band_per_window": {"lo": [_r(x, 2) for x in lo_bg], "hi": [_r(x, 2) for x in hi_bg]},
           "sizes": {}}
    for s in SIZES:
        signed = np.concatenate([d[f"b{s}_signed"] for d in z]).astype(float)
        extra0 = np.concatenate([d[f"b{s}_extra_poked_bin0"] for d in z])
        n_diff = np.concatenate([d[f"b{s}_n_diff"] for d in z])
        reached = np.concatenate([d[f"b{s}_reached"] for d in z])
        half = np.concatenate([d[f"b{s}_half_bin"] for d in z])

        def block(sel):
            w = tw.window_sums(signed[sel], WIDTH)
            mean, lo, hi = tw.burst_interval(w)
            in_ci = (lo <= 0) & (hi >= 0)
            in_bg = (mean >= lo_bg) & (mean <= hi_bg)
            r_ci, r_bg = tw.gone_for_good(in_ci), tw.gone_for_good(in_bg)
            return {"bursts": int(sel.sum()),
                    "mean_extra_per_bin_bins_0_19": [_r(x, 2) for x in signed[sel][:, :20].mean(axis=0)],
                    "window_mean_extra": [_r(x, 2) for x in mean],
                    "window_ci_lo": [_r(x, 2) for x in lo], "window_ci_hi": [_r(x, 2) for x in hi],
                    "returned_inside_background_band_from_bin": None if r_bg is None else r_bg * WIDTH,
                    "returned_inside_burst_interval_from_bin": None if r_ci is None else r_ci * WIDTH,
                    "windows_outside_background_band": [int(i) * WIDTH for i in np.flatnonzero(~in_bg)],
                    "windows_outside_burst_interval": [int(i) * WIDTH for i in np.flatnonzero(~in_ci)],
                    "total_extra_bins_0_3": _r(signed[sel][:, :3].sum(axis=1).mean(), 2),
                    "total_extra_bins_3_10": _r(signed[sel][:, 3:10].sum(axis=1).mean(), 2),
                    "total_extra_bins_10_end": _r(signed[sel][:, 10:].sum(axis=1).mean(), 2),
                    "total_extra_bins_10_end_ci_halfwidth":
                        _r(1.96 * signed[sel][:, 10:].sum(axis=1).std(ddof=1) / np.sqrt(sel.sum()), 2),
                    **split_half(w),
                    "smallest_detectable_extra_per_bin_after_bin_40":
                        _r(np.median((hi - lo)[4:]) / 2 / WIDTH, 2) if w.shape[1] > 4 else None}
        eff = extra0 > 0
        out["sizes"][str(s)] = {
            "blocked_bursts": int((extra0 == 0).sum()),
            "mean_extra_pokes_fired": _r(extra0.mean(), 2),
            "all_bursts": block(np.ones(extra0.size, bool)),
            "bursts_that_fired": block(eff),
            "pattern_divergence_reported_only": {
                "share_of_points_reached_mean_min": [_r(reached[eff].mean()), _r(reached[eff].min())],
                "bursts_reaching_every_point": int((reached[eff] >= 1).sum()),
                "bin_half_the_points_reached_median_range":
                    [_r(np.median(half[eff & (half >= 0)]), 1) if (eff & (half >= 0)).any() else None,
                     int(half[eff & (half >= 0)].min()) if (eff & (half >= 0)).any() else None,
                     int(half[eff & (half >= 0)].max()) if (eff & (half >= 0)).any() else None],
                "bursts_never_reaching_half": int((eff & (half < 0)).sum()),
                "points_firing_differently_last_50_bins_over_decorrelated":
                    _r(n_diff[eff][:, -50:].mean() / decor) if decor else None}}
    return out


def run_stats(folder: Path, n0: int) -> dict | None:
    if not (folder / "run.npz").is_file():
        return None
    d = np.load(folder / "run.npz")
    act, pk, total, half = d["activity"], d["poked"], int(d["total"]), int(d["half"])
    bin_tu = float(d["bin_tu"])
    a = act[half:total].astype(float)
    m100 = a[:a.size // 100 * 100].reshape(-1, 100).mean(axis=1)
    m1000 = a[:a.size // 1000 * 1000].reshape(-1, 1000).mean(axis=1) if a.size >= 1000 else m100
    rh = bb._rhythm_flags(act, n0)
    blocks = [float(rh[i:i + 5000].mean()) for i in range(0, total, 5000)]
    with np.load(folder / "stop5.npz") as z:
        hits, rate, theta = z["homeo_hits"], z["homeo_rate"] / TARGET, z["theta_now"]
    floor = bb._a6_over()["homeostasis.floor"]
    return {"n0": n0, "bins": total, "bin_time_units": bin_tu,
            "mean_firings_per_bin_settled": float(a.mean()),
            "mean_firings_per_point_per_bin_settled": float(a.mean() / n0),
            "cv_of_100_bin_means": float(m100.std() / m100.mean()),
            "cv_of_1000_bin_means": float(m1000.std() / m1000.mean()),
            "rate_over_target_settled": float(act[half:total].sum() / (n0 * (total - half) * bin_tu) / TARGET),
            "m_direct_settled": float(1 - pk[half:total].sum() / max(act[half:total].sum(), 1)),
            "first_5000_block_at_least_90pct_in_rhythm": next((i * 5000 for i, x in enumerate(blocks) if x >= 0.9), None),
            "mean_theta_over_G_end": float(theta.mean() / G),
            "theta_over_G_drift_last_10000_bins": [[float(b), float(m) / G] for b, m in d["record"]
                                                   if b >= total - 10_000],
            "points_at_floor_end": int((theta <= floor * (1 + 1e-12)).sum()),
            "points_ever_at_floor": int((hits[:, 0] > 0).sum()),
            "points_ever_at_ceiling": int((hits[:, 1] > 0).sum()),
            "per_point_rate_over_target_q05_q50_q95": [float(x) for x in np.percentile(rate, [5, 50, 95])],
            "points_within_10pct_of_target": float((abs(rate - 1) < 0.1).mean()),
            "seconds_last_session": float(d["seconds_last_session"])}


def big_summary() -> dict:
    tails, spread = {}, {}
    for i in range(1, 6):
        for off in TAIL_OFFSETS:
            r = _load(OUT / f"N{N_BIG}" / "tails" / f"stop{i}_off{off}.json")
            tails[f"stop{i}_off{off}"] = None if r is None else {
                k: r[k] for k in ("class", "onset", "mean_per_bin", "mean_per_bin_by_quarter")}
        spread[f"stop{i}"] = _load(OUT / f"N{N_BIG}" / "spread" / f"stop{i}.json")
    got = [v["class"] for v in tails.values() if v]
    ref = _load(RESPONSE_NIGHT)
    at_2000 = None
    if ref is not None:
        t = ref["targets"]["0.40"]
        at_2000 = {"run": t["run"], "tail_class_counts": t["tail_class_counts"],
                   "background_by_stop": {k: v["background"] for k, v in t["twins"].items()}}
    return {"run": run_stats(big_folder(), N_BIG), "tails": tails,
            "tail_class_counts": {c: got.count(c) for c in measure.TAIL_CLASSES},
            "spread": spread, "for_comparison_2000_points_target_0.40": at_2000}


def night_summary() -> dict:
    out = {"what": "Stage 2a, 2 Nov 2026 night: OQ-94 (averaged response to 1 and 5 extra pokes, "
                   "200 bursts, 2,000 points, target 0.40) and OQ-96 (5,000 points, same per-point "
                   "target) (DEV ONLY; nothing counts; no number locked)",
           "commit": provenance.git_info(REPO).get("commit"),
           "oq94": response_summary(), "oq96_N5000": big_summary()}
    _write(OUT / "night_summary.json", out)
    return out


def night() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    left = plan()
    print(f"2 Nov night: {len(left)} jobs left now (more appear as results arrive). "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    out = night_summary()
    r = out["oq94"]
    if r is not None:
        for s, v in r["sizes"].items():
            a = v["all_bursts"]
            print(f"OQ-94, {s} extra poke(s): back inside the background band from bin "
                  f"{a['returned_inside_background_band_from_bin']}, inside the burst interval from bin "
                  f"{a['returned_inside_burst_interval_from_bin']}", flush=True)
    print(f"OQ-96, {N_BIG} points: tails {out['oq96_N5000']['tail_class_counts']}", flush=True)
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
