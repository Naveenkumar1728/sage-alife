"""Stage 2a dev runs at the PROPOSED speed, 28 Oct 2026 (STAGE2_SPEC.md §6). DEV ONLY: nothing counts.

Design session request (OQ-79 follow-up): test whether the rhythm/silence
alternation seen at 40 x speed persists at the proposed speed, with no speed-up.

- N0 = 2,000, layout seed 0, starts G = 1.25, 1.6, 2.0.
- A6 with the proposed (unlocked) numbers: target 0.4 per time unit, tau_theta
  10,000, tau_rate 25 time units, floor 0.25, ceiling 4. One speed throughout.
- Each run is driven for 2 x tau_theta. The second tau_theta is the "settled
  phase" (the 40 x preview settled within about 1 tau_theta; whether it has
  settled here is measured, not assumed).

Three parts:
1. settle: the three runs; full snapshots at 5 evenly spaced moments in the
   settled phase (its fifths, the last one being the end of the run), and every
   2,000 bins of the settled phase (to find rhythm and silence moments).
2. tails: from each of the 15 stop snapshots, the pokes stop and a 2,000-bin
   undriven tail runs, A6 still on at the same speed. Stage 1 tail classes.
3. frozen: diagnostic only, no new rule. The thresholds at each stop moment are
   frozen (A6 gain set to 0), pokes stay on, and the network starts from two
   states: "silent" (no waves, no rest counters) and "rhythm" (the wave state of
   a snapshot of the same run taken during rhythm, or of another start's run if
   this one was never in rhythm; same layout). 5,000 bins each. Does each
   start keep its state?

Rhythm = 12-bin mean activity of at least 2% of N0 per bin (as in the 28 Oct
report §3.4).

Usage:
  python scripts/stage2a_realspeed_2026_10_28.py bench [bins]
  python scripts/stage2a_realspeed_2026_10_28.py all
Output: runs/stage2a_realspeed_2026-10-28/ (git-ignored), summary.json there.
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

import stage2a_dev_2026_10_28 as base  # noqa: E402
from sage import config, provenance, runner, sim, snapshot  # noqa: E402

GAINS = base.GAINS
N0, SEED, TARGET = base.N0, base.SEED, base.TARGET
TAU_THETA, TAU_RATE = base.TAU_THETA, base.TAU_RATE
N_STOPS = 5
STATE_SNAP_EVERY = 2_000  # bins, settled phase only
RECORD_EVERY = 1_000  # bins between threshold / rate records and per-point count blocks
CHUNK = 100  # bins per kernel call
TAIL_BINS = base.TAIL_BINS
FROZEN_BINS = 5_000
SMOOTH, RHYTHM_FRACTION = 12, 0.02
OUT = REPO / "runs" / "stage2a_realspeed_2026-10-28"
# Smoke test of the script itself (tiny lengths, separate folder); never a result.
SMOKE = os.environ.get("SAGE_STAGE2A_SMOKE") == "1"
if SMOKE:
    STATE_SNAP_EVERY, RECORD_EVERY, TAIL_BINS, FROZEN_BINS = 300, 100, 300, 300
    OUT = REPO / "runs" / "stage2a_realspeed_smoke"
SMOKE_SETTLE_BINS = 2_000


def _engine(gain: float, settle_bins: int):
    cfg = config.load(REPO / "configs" / "baseline.toml")
    frozen = json.loads(base.FROZEN.read_text())
    spec = runner.RunSpec(run_id=f"realspeed_G{gain}", leg="stage2a_dev", n0=N0, gain=gain,
                          mode="excitable", seed=SEED, r_poke=base.R_POKE,
                          bins_after_transient=settle_bins, tail_bins=TAIL_BINS,
                          early_stop=False, dev=True, reportable=False)
    run_cfg = config.apply_overrides(runner._run_config(cfg, spec), base._a6(TAU_THETA, TAU_RATE))
    config.validate(run_cfg, for_run=True)
    runner.check_a6_allowed(run_cfg, spec)
    geom, _, table = runner.build_substrate(run_cfg, spec, frozen)
    engine = sim.build_sim(geom, table, run_cfg, poke_seed=SEED + runner._POKE_SEED_OFFSET)
    return engine, geom, table


def settle_bins(bin_tu: float) -> int:
    return SMOKE_SETTLE_BINS if SMOKE else int(round(2 * TAU_THETA / bin_tu))


def _run_bins(engine, table, n_bins, ev, activity, poked, b0, counts=None, block0=0):
    """Advance n_bins in chunks; fill per-bin activity / poked from bin b0 on."""
    n = engine.geom.n_points
    done = 0
    while done < n_bins:
        c = min(CHUNK, n_bins - done)
        step0 = engine.step
        k, _ = engine.advance(c * table.bin_steps, ev)
        bins = (ev[1][:k] - step0) // table.bin_steps
        activity[b0 + done:b0 + done + c] = np.bincount(bins, minlength=c)
        poked[b0 + done:b0 + done + c] = np.bincount(bins[ev[2][:k] == 1], minlength=c)
        if counts is not None:
            blk = (b0 + done - block0 + bins) // RECORD_EVERY
            np.add.at(counts, (blk, ev[0][:k]), 1)
        done += c


def _buffers(n):
    cap = CHUNK * n
    return (np.zeros(cap, np.int64), np.zeros(cap, np.int64), np.zeros(cap, np.int8))


def bench(gain: float, n_bins: int) -> dict:
    engine, geom, table = _engine(gain, n_bins)
    ev = _buffers(geom.n_points)
    act, pk = np.zeros(n_bins, np.int64), np.zeros(n_bins, np.int64)
    t = time.perf_counter()
    _run_bins(engine, table, n_bins, ev, act, pk, 0)
    sec = time.perf_counter() - t
    path = OUT / f"bench_G{gain}.npz"
    OUT.mkdir(parents=True, exist_ok=True)
    snapshot.save_snapshot(path, engine)
    size = path.stat().st_size
    path.unlink()
    return {"G": gain, "ms_per_bin": 1000 * sec / n_bins, "bins": n_bins,
            "settle_bins": settle_bins(table.dt * table.bin_steps), "snapshot_MB": size / 1e6,
            "mean_activity": float(act.mean())}


def settle(gain: float) -> str:
    engine, geom, table = _engine(gain, 0)
    n = geom.n_points
    bin_tu = table.dt * table.bin_steps
    total = settle_bins(bin_tu)
    half = total // 2
    stops = [half + int(round(k * (total - half) / N_STOPS)) for k in range(1, N_STOPS + 1)]
    states = list(range(half + STATE_SNAP_EVERY, total, STATE_SNAP_EVERY))
    marks = sorted(set(stops) | set(states) | set(range(0, total + 1, RECORD_EVERY)))
    ev = _buffers(n)
    act, pk = np.zeros(total, np.int64), np.zeros(total, np.int64)
    counts = np.zeros((total // RECORD_EVERY + 1, n), np.int32)
    rec_bins, th, rt = [], [], []
    folder = OUT / f"G{gain}"
    folder.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    b = 0
    for m in marks:
        if m > b:
            _run_bins(engine, table, m - b, ev, act, pk, b, counts)
            b = m
        if m % RECORD_EVERY == 0:
            rec_bins.append(m)
            th.append(engine.theta_now.copy())
            rt.append(engine.homeo_rate.copy())
        if m in stops:
            snapshot.save_snapshot(folder / f"stop{stops.index(m) + 1}.npz", engine, {"bin": m})
        if m in states:
            snapshot.save_snapshot(folder / f"state_{m}.npz", engine, {"bin": m})
    out = folder / "settle.npz"
    np.savez_compressed(
        out, gain=gain, activity=act, poked=pk, counts=counts, record_bins=np.array(rec_bins),
        theta=np.array(th), rate=np.array(rt), theta0=engine.point_theta.copy(),
        hits=engine.homeo_hits.copy(), stops=np.array(stops), states=np.array(states),
        region_id=geom.region_id, input_region=geom.region_names.index("input"),
        bin_tu=bin_tu, total=total, half=half, seconds=time.perf_counter() - started)
    return str(out)


def _in_rhythm(activity: np.ndarray, at_bin: int, n: int) -> bool:
    return bool(activity[max(0, at_bin - SMOOTH):at_bin].mean() >= RHYTHM_FRACTION * n)


def tail(gain: float, stop: int) -> dict:
    engine, geom, table = _engine(gain, 0)
    n = geom.n_points
    meta = snapshot.load_snapshot(OUT / f"G{gain}" / f"stop{stop}.npz", engine)
    engine.lam_step = 0.0
    theta_before = engine.theta_now.copy()
    ev = _buffers(n)
    act, pk = np.zeros(TAIL_BINS, np.int64), np.zeros(TAIL_BINS, np.int64)
    pts, bins = [], []
    for b in range(0, TAIL_BINS, CHUNK):
        step0 = engine.step
        k, _ = engine.advance(CHUNK * table.bin_steps, ev)
        bb = (ev[1][:k] - step0) // table.bin_steps
        act[b:b + CHUNK] = np.bincount(bb, minlength=CHUNK)
        pts.append(ev[0][:k].copy())
        bins.append(bb + b)
    pts, bins = np.concatenate(pts), np.concatenate(bins)
    move = engine.theta_now / theta_before - 1.0
    return {"G": gain, "stop": stop, "bin": int(meta["meta"]["bin"]),
            **base._tail_summary(pts, bins, 0, n),
            "tail_mean_activity_by_quarter": [float(act[i:i + 500].mean())
                                               for i in range(0, TAIL_BINS, TAIL_BINS // 4)],
            "tail_relative_theta_move": {"q05": float(np.quantile(move, 0.05)),
                                         "q50": float(np.quantile(move, 0.5)),
                                         "q95": float(np.quantile(move, 0.95))}}


def frozen(gain: float, stop: int, start: str, rhythm_snap: str | None) -> dict:
    """Thresholds of stop snapshot `stop`, frozen; pokes on; start silent or in rhythm."""
    engine, geom, table = _engine(gain, 0)
    n = geom.n_points
    folder = OUT / f"G{gain}"
    snapshot.load_snapshot(folder / f"stop{stop}.npz", engine)
    theta = engine.theta_now.copy()
    if start == "silent":
        engine.lines.buf[:] = 0.0
        engine.rest[:] = 0
        engine.u_prev[:] = 0.0
        engine.poked[:] = 0
    else:
        rng = engine.rng_state.copy()
        snapshot.load_snapshot(OUT / rhythm_snap, engine)  # its waves and rest counters
        engine.theta_now[:] = theta
        engine.rng_state[:] = rng  # the same poke sequence for both starts
    engine.homeo_gain = 0.0  # frozen thresholds: diagnostic only
    ev = _buffers(n)
    act, pk = np.zeros(FROZEN_BINS, np.int64), np.zeros(FROZEN_BINS, np.int64)
    _run_bins(engine, table, FROZEN_BINS, ev, act, pk, 0)
    assert np.array_equal(engine.theta_now, theta)
    rh = np.convolve(act, np.ones(SMOOTH) / SMOOTH, mode="full")[:FROZEN_BINS] >= RHYTHM_FRACTION * n
    return {"G": gain, "thresholds_from_stop": stop, "start": start,
            "rhythm_state_from": rhythm_snap if start == "rhythm" else None,
            "share_of_bins_in_rhythm": float(rh[SMOOTH:].mean()),
            "in_rhythm_last_500_bins": float(rh[-500:].mean()),
            "first_bin_in_rhythm": int(np.argmax(rh)) if rh.any() else None,
            "last_bin_in_rhythm": int(FROZEN_BINS - 1 - np.argmax(rh[::-1])) if rh.any() else None,
            "mean_activity_by_record_block": [float(act[i:i + 1000].mean())
                                           for i in range(0, FROZEN_BINS, RECORD_EVERY)]}


def _segments(flag: np.ndarray):
    """Start indices and lengths of runs of True."""
    d = np.diff(np.concatenate([[0], flag.astype(np.int8), [0]]))
    s, e = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
    return s, e - s


def analyse(paths: dict, tails: list, frozen_runs: list, bench_info) -> dict:
    out = {"what": "Stage 2a dev runs at the proposed speed (DEV ONLY, non-reportable; nothing counts)",
           "commit": provenance.git_info(REPO).get("commit"),
           "n0": N0, "seed": SEED, "gains": list(GAINS), "target_rate": TARGET,
           "tau_theta": TAU_THETA, "tau_rate": TAU_RATE, "floor": base.FLOOR, "ceiling": base.CEILING,
           "rhythm_definition": f"{SMOOTH}-bin mean activity >= {RHYTHM_FRACTION} x N0 per bin",
           "bench": bench_info, "runs": {}}
    data = {g: dict(np.load(p)) for g, p in paths.items()}
    for g, d in data.items():
        n = d["theta0"].size
        bin_tu, total, half = float(d["bin_tu"]), int(d["total"]), int(d["half"])
        tau_bins = TAU_THETA / bin_tu
        act, pk = d["activity"], d["poked"]
        sm = np.convolve(act, np.ones(SMOOTH) / SMOOTH, mode="full")[:total]
        rh = sm >= RHYTHM_FRACTION * n
        settled = slice(half, total)
        s, ln = _segments(rh[settled])
        silent_s, silent_ln = _segments(~rh[settled])
        # cycle = rhythm onset to next rhythm onset, excluding the first (cut) one
        cycles = np.diff(s) if s.size > 1 else np.array([])
        rate_series = []
        for a in range(0, total, 5000):
            z = act[a:a + 5000]
            rate_series.append({"bins": [a, min(a + 5000, total)],
                                "rate_over_target": float(z.sum() / (n * z.size * bin_tu) / TARGET),
                                "share_in_rhythm": float(rh[a:a + 5000].mean())})
        cnt = d["counts"]
        blocks_settled = slice(half // RECORD_EVERY, total // RECORD_EVERY)
        per_point = cnt[blocks_settled].sum(axis=0) / ((blocks_settled.stop - blocks_settled.start)
                                                       * RECORD_EVERY * bin_tu)
        rr = per_point / TARGET
        input_mask = d["region_id"] == int(d["input_region"])
        th, rb = d["theta"], d["record_bins"]
        i_half = int(np.searchsorted(rb, half))
        drift_2nd = np.log(th[-1] / th[i_half])
        drift_1st = np.log(th[i_half] / th[0])
        q = lambda x: {f"q{int(p * 100):02d}": float(np.quantile(x, p)) for p in (0.0, 0.05, 0.5, 0.95, 1.0)}
        mean_th = th.mean(axis=1) / g
        out["runs"][str(g)] = {
            "seconds": float(d["seconds"]), "settle_bins": total, "tau_theta_bins": tau_bins,
            "settled_phase_bins": [half, total],
            "settled_phase": {
                "rate_over_target": float(act[settled].sum() / (n * (total - half) * bin_tu) / TARGET),
                "m_direct": float(1.0 - pk[settled].sum() / act[settled].sum()),
                "share_of_time_in_rhythm": float(rh[settled].mean()),
                "share_of_firings_in_rhythm": float(act[settled][rh[settled]].sum() / act[settled].sum()),
                "rhythm_episodes": int(s.size), "rhythm_episode_bins": q(ln) if ln.size else None,
                "silent_episode_bins": q(silent_ln) if silent_ln.size else None,
                "cycle_bins": q(cycles) if cycles.size else None,
                "cycle_over_tau_theta": float(np.median(cycles) / tau_bins) if cycles.size else None,
                "firings_per_bin_in_rhythm": float(act[settled][rh[settled]].mean()) if rh[settled].any() else None,
                "firings_per_bin_in_silence": float(act[settled][~rh[settled]].mean()) if (~rh[settled]).any() else None,
                "per_point_rate_over_target": q(rr),
                "per_point_rate_cv": float(rr.std() / rr.mean()),
                "points_within_10pct_of_target": float(np.mean(np.abs(rr - 1) <= 0.1)),
                "points_within_50pct_of_target": float(np.mean(np.abs(rr - 1) <= 0.5)),
                "input_points_rate_over_target": q(rr[input_mask]),
            },
            "whole_run_share_in_rhythm": float(rh.mean()),
            "first_rhythm_bin": int(np.argmax(rh)) if rh.any() else None,
            "rate_series_5000_bins": rate_series,
            "mean_theta_over_G_every_1000_bins": [float(x) for x in mean_th],
            "theta_over_G_start": q(d["theta0"] / g), "theta_over_G_end": q(th[-1] / g),
            "theta_log_drift_first_half": q(drift_1st), "theta_log_drift_second_half": q(drift_2nd),
            "median_abs_log_drift_second_half": float(np.median(np.abs(drift_2nd))),
            "bounds": {"points_ever_at_floor": int(np.sum(d["hits"][:, 0] > 0)),
                       "points_ever_at_ceiling": int(np.sum(d["hits"][:, 1] > 0))},
            "stops": [{"stop": i + 1, "bin": int(b), "in_rhythm_at_stop": _in_rhythm(act, int(b), n)}
                      for i, b in enumerate(d["stops"])],
        }
    gs = sorted(data)
    out["same_state_from_every_start"] = {
        f"{a}_vs_{b}": {"median_abs_log_ratio_theta_over_G_end": float(np.median(np.abs(np.log(
            (data[a]["theta"][-1] / a) / (data[b]["theta"][-1] / b))))),
            "correlation": float(np.corrcoef(data[a]["theta"][-1], data[b]["theta"][-1])[0, 1])}
        for i, a in enumerate(gs) for b in gs[i + 1:]}
    out["tails"] = tails
    out["frozen_threshold_starts"] = frozen_runs
    (OUT / "summary.json").write_text(json.dumps(out, indent=2))
    return out


def _rhythm_snap(path: str) -> str | None:
    d = np.load(path)
    n = d["theta0"].size
    found = [int(b) for b in d["states"] if _in_rhythm(d["activity"], int(b), n)]
    stops_r = [i + 1 for i, b in enumerate(d["stops"]) if _in_rhythm(d["activity"], int(b), n)]
    folder = Path(path).parent.name
    if found:
        return f"{folder}/state_{found[-1]}.npz"
    if stops_r:
        return f"{folder}/stop{stops_r[-1]}.npz"
    return None


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "bench":
        nb = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
        with mp.Pool(len(GAINS)) as pool:
            print(json.dumps(pool.starmap(bench, [(g, nb) for g in GAINS]), indent=1))
        return
    t0 = time.perf_counter()
    with mp.Pool(len(GAINS)) as pool:
        paths = dict(zip(GAINS, pool.map(settle, GAINS)))
        print("settle done", round((time.perf_counter() - t0) / 60, 1), "min", flush=True)
        tails = pool.starmap(tail, [(g, s) for g in GAINS for s in range(1, N_STOPS + 1)])
        print("tails done", round((time.perf_counter() - t0) / 60, 1), "min", flush=True)
        jobs = []
        own = {g: _rhythm_snap(paths[g]) for g in GAINS}
        for g in GAINS:
            # A run never in rhythm borrows a rhythm wave state from another start's run
            # (same layout, so the same arrays); its own thresholds are kept.
            snap = own[g] or next((own[h] for h in GAINS if own[h]), None)
            for s in range(1, N_STOPS + 1):
                jobs.append((g, s, "silent", None))
                if snap is not None:
                    jobs.append((g, s, "rhythm", snap))
        frozen_runs = pool.starmap(frozen, jobs)
        print("frozen done", round((time.perf_counter() - t0) / 60, 1), "min", flush=True)
    analyse(paths, tails, frozen_runs, None)
    print("wrote", OUT / "summary.json")


if __name__ == "__main__":
    main()
