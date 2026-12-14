"""Stage 2a main run (STAGE2A_RULEBOOK.md, LOCKED 7 Nov 2026).

Every number here is the rule book's; nothing is chosen in this file. Layouts 1-3 at
2,000 points (starts G 1.00 / 1.45 / 2.00, 3.5 tau_theta) and 5,000 points (G 2.00,
2 tau_theta), B2 + A6 at the locked numbers (``sage/stage2a_lock.py``).

The jobs (resumable: each writes its own file and is skipped once it exists; the long runs
checkpoint every 10,000 bins; Ctrl+C stops safely and the same command resumes):

1. **Exact-match checks first** (rule book §8): a saved dev tail at 2,000 points and one at
   5,000 points are re-run from their snapshots through this script's own engine and tail
   code; class, onset and firing count must match. A failure stops everything.
2. **One run per condition** (layout, size, start): pokes on, A6 and B2 on, from the
   layout's starting state. Snapshots at the start of the settled half and at the 43 hold
   stops; each point's firings in the 500 driven bins before every stop; mean threshold
   every 1,000 bins and at every stop.
3. **Hold tails in batches** (§4.1, P1b): batch 1 (+0 at every stop), then batch 2 (+100),
   then batch 3 (+200 everywhere, +300 at the even stops), each only if the looks so far
   have not decided; no further tail is started once 9 are out.
4. **Bursts** (§4.2, P2) at the 5 burst stops: 20 moments x (1 and 5 extra pokes), twins
   from the control's exact state, every random stream checked.
5. **Frozen tests** (§4.3, P3b) at burst stops 1 and 5, silent and rhythm starts; the
   rhythm wave state comes from plain Stage 1 at G 3.0 after 300 bins on the same layout.
6. **The 5,000-point leg** is planned only once the 2,000-point leg is complete, and is
   skipped if the verdict is already FAIL there (§6).
7. **The verdict** (§5-§6): ``verdict.json`` and ``VERDICT.md`` in the output folder.

A counted run refuses to start from a dirty working tree or without a commit, and refuses
to resume under a different commit than the one it started with.

  python scripts/stage2a_main_2026_11_07.py run       # the counted main run (the author starts it)
  python scripts/stage2a_main_2026_11_07.py trial     # the short trial: seed 0, never counts
  python scripts/stage2a_main_2026_11_07.py verdict   # rebuild the verdict from saved results
  python scripts/stage2a_main_2026_11_07.py trial-verdict

Output: runs/stage2a_main/ (counted) or runs/stage2a_main_trial/ (trial); git-ignored.

**The trial** (seed 0, dev runs, never counted) runs every job type through the same code
with shorter lengths: runs of 4,000 bins at both sizes, tails of 100 bins after offsets of
0 / 10 / 20 / 30 bins, 2 burst moments per stop, frozen tests of 300 bins. It always runs
the 5,000-point leg, and reports what the skip rule would have done. Its results say
nothing about Sage; it only shows the machinery works end to end.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import shutil
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage2a_frozen as fz  # noqa: E402
import stage2a_twins as tw  # noqa: E402
from sage import config, measure, provenance, runner, sim, snapshot, stage2a_lock  # noqa: E402

# ---------------------------------------------------------------- the rule book's numbers

SEEDS = (1, 2, 3)  # §4: never replaced
TRIAL_SEED = 0
SIZES = (2000, 5000)  # counted in the verdict
STARTS = {2000: (1.00, 1.45, 2.00), 5000: (2.00,)}
RUN_TAU = {2000: 3.5, 5000: 2.0}  # run length in tau_theta (OQ-112, OQ-110 choice 7)
R_POKE = 20.0
HOLD_STOPS = 43
BURST_STOP_INDEX = (9, 17, 26, 34, 43)  # round(k x 43 / 5)
FROZEN_BURST_STOPS = (1, 5)  # burst stops 1 and 5 = hold stops 9 and 43
OFFSETS = (0, 100, 200, 300)
BATCHES = (
    tuple((k, 0) for k in range(1, HOLD_STOPS + 1)),
    tuple((k, 100) for k in range(1, HOLD_STOPS + 1)),
    tuple((k, 200) for k in range(1, HOLD_STOPS + 1)) + tuple((k, 300) for k in range(2, HOLD_STOPS, 2)),
)
PASS_AT = (0, 2, 8)  # pass at the look after batch 1, 2, 3 if at most this many are out
FAIL_AT = 9  # fail as soon as this many are out
TAIL_BINS = 2000
QUIET_WINDOW, QUIET_FRACTION = 10, 0.01
T_FADE = {2000: 40, 5000: 53, 10000: 68}
GUARD_LAST, GUARD_HALF = 500, 0.5
PRE_WINDOW = 500  # P1d: the driven bins before each hold stop
MOMENTS = tuple(range(0, 2000, 100))  # 20 burst moments per burst stop
BURST_SIZES = (1, 5)
BURST_SEED = 20261107
P2_WINDOW = 10
P2_LEVEL = 0.981  # 24 curves (OQ-110 re-derivation)
FROZEN_BINS = 5000
G_RHYTHM, RHYTHM_BINS = 3.0, 300
SMOOTH, RHYTHM_FRACTION = 12, 0.02
SETTLE_TOL, DRIFT_TOL = 0.05, 0.05
SATURATED = 0.8  # of the ceiling
SWING_BLOCK, SWING_TOL = 1000, 0.25
P3C_LIMIT = 126  # of 2,000 points
P3C_STOPS = len(BURST_STOP_INDEX)
BOUND_SHARE = 0.01
CHUNK = 50
RECORD_EVERY, CHECK_EVERY = 1000, 10_000
WORKERS = 3

# The exact-match checks (§8): saved dev tails (seed 0, target 0.45, G 2.0), each re-run
# from its snapshot with this script's engine.
GATES = {
    2000: (REPO / "runs" / "stage2a_holdrate_2026-11-05" / "a6_t0.45_G2.0" / "stop1.npz",
           REPO / "runs" / "stage2a_holdrate_2026-11-05" / "t0.45" / "tails" / "stop1_off0.json"),
    5000: (REPO / "runs" / "stage2a_night_2026-11-06" / "a6_t0.45_N5000_G2.0" / "stop1.npz",
           REPO / "runs" / "stage2a_night_2026-11-06" / "opt3" / "N5000" / "stop1_off0.json"),
}


@dataclass(frozen=True)
class Settings:
    trial: bool
    out: Path
    seeds: tuple
    run_bins: dict | None  # None: from RUN_TAU
    tail_bins: int
    offset_scale: float
    moments: tuple
    frozen_bins: int
    check_every: int


def _settings(trial: bool) -> Settings:
    if trial:
        return Settings(True, REPO / "runs" / "stage2a_main_trial", (TRIAL_SEED,), {2000: 4000, 5000: 4000},
                        100, 0.1, (0, 100), 300, 1000)
    return Settings(False, REPO / "runs" / "stage2a_main", SEEDS, None, TAIL_BINS, 1.0, MOMENTS,
                    FROZEN_BINS, CHECK_EVERY)


_TRIAL_ENV = "SAGE_STAGE2A_MAIN_TRIAL"
S = _settings(os.environ.get(_TRIAL_ENV) == "1")


def _use(trial: bool) -> None:
    """Set the mode here and for every worker started after this (they read the env)."""
    global S
    os.environ[_TRIAL_ENV] = "1" if trial else "0"
    S = _settings(trial)


# ---------------------------------------------------------------- layout of one run

def run_bins(n0: int, bin_tu: float, tau_theta: float = stage2a_lock.A6["homeostasis.tau_theta"]) -> int:
    if S.run_bins is not None:
        return int(S.run_bins[n0])
    return int(round(RUN_TAU[n0] * tau_theta / bin_tu))


def layout(total: int) -> dict:
    """§4: 43 hold stops evenly spaced in the settled half (the last at the run's end)."""
    half = total // 2
    hold = [half + int(round(k * (total - half) / HOLD_STOPS)) for k in range(1, HOLD_STOPS + 1)]
    return {"total": total, "half": half, "hold_stops": hold,
            "burst_stops": [hold[i - 1] for i in BURST_STOP_INDEX]}


def t_return(bin_tu: float) -> int:
    """T_return = tau_rate in bins (OQ-110 choice 4)."""
    return int(round(stage2a_lock.A6["homeostasis.tau_rate"] / bin_tu))


def follow_up(bin_tu: float) -> int:
    return int(round(1.5 * t_return(bin_tu)))


def offset_bins(off: int) -> int:
    return int(round(off * S.offset_scale))


# ---------------------------------------------------------------- paths

def run_folder(seed: int, n0: int, gain: float) -> Path:
    return S.out / f"N{n0}" / f"seed{seed}" / f"G{gain:.2f}"


def drive_folder(seed, n0, gain) -> Path:
    return run_folder(seed, n0, gain) / "run"


def run_file(seed, n0, gain) -> Path:
    return drive_folder(seed, n0, gain) / "run.npz"


def half_snapshot(seed, n0, gain) -> Path:
    return drive_folder(seed, n0, gain) / "stop1.npz"  # the drive's first stop is the half


def hold_snapshot(seed, n0, gain, k: int) -> Path:
    return drive_folder(seed, n0, gain) / f"stop{k + 1}.npz"


def tail_path(seed, n0, gain, k, off) -> Path:
    return run_folder(seed, n0, gain) / "tails" / f"stop{k}_off{off}.json"


def burst_path(seed, n0, gain, j) -> Path:
    return run_folder(seed, n0, gain) / "bursts" / f"burststop{j}.json"


def frozen_path(seed, n0, gain, j, start) -> Path:
    return run_folder(seed, n0, gain) / "frozen" / f"burststop{j}_{start}.json"


def rhythm_path(seed, n0) -> Path:
    return S.out / "rhythm" / f"seed{seed}_N{n0}.npz"


def gate_path(n0) -> Path:
    return S.out / "checks" / f"gate_N{n0}.json"


def _write(path: Path, data) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".partial")
    tmp.write_text(json.dumps(data, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    tmp.replace(path)


def _load(path: Path):
    path = Path(path)
    return json.loads(path.read_text()) if path.is_file() else None


# ---------------------------------------------------------------- engines

def make_engine(seed: int, n0: int, gain: float, physics: str = "locked", dev: bool | None = None):
    """The engine for one condition. ``physics``: "locked" (B2 + A6 at the locked numbers)
    or "stage1" (plain Stage 1, for the frozen test's rhythm wave state). Counted runs are
    reportable; the trial and the checks are dev runs. Returns (engine, run config)."""
    dev = S.trial if dev is None else dev
    cfg = config.load(REPO / "configs" / "baseline.toml")
    spec = runner.RunSpec(run_id=f"stage2a_main_s{seed}_N{n0}_G{gain:.2f}", leg="stage2a_main", n0=n0,
                          gain=gain, mode="excitable", seed=seed, r_poke=R_POKE,
                          bins_after_transient=1, tail_bins=TAIL_BINS, early_stop=False,
                          dev=dev, reportable=not dev)
    over = stage2a_lock.LOCKED_OVERRIDES if physics == "locked" else {}
    run_cfg = config.apply_overrides(runner._run_config(cfg, spec), over)
    config.validate(run_cfg, for_run=True)
    runner.check_a6_allowed(run_cfg, spec)
    runner.check_mechanisms_allowed(run_cfg, spec)
    frozen = json.loads((REPO / "runs" / "phaseC" / f"reference_N{n0}.json").read_text())
    geom, _, table = runner.build_substrate(run_cfg, spec, frozen)
    engine = sim.build_sim(geom, table, run_cfg, poke_seed=seed + runner._POKE_SEED_OFFSET)
    return engine, run_cfg


def _bin_tu(engine) -> float:
    return float(engine.lines.dt * engine.lines.bin_steps)


# ---------------------------------------------------------------- jobs (run in workers)

def run_tail(engine, stop_path: Path, offset: int, tail_bins: int, fast: int) -> tuple[dict, dict]:
    """``offset`` driven bins on from a snapshot, then ``tail_bins`` with pokes off (A6 and B2
    on). Holds = no network-quiet stretch anywhere in it (the Stage 1 class "holds")."""
    meta = snapshot.load_snapshot(stop_path, engine)
    n = engine.geom.n_points
    driven = np.zeros(n, np.int64)
    if offset:
        fz.advance_bins(engine, offset, fz.events(n, CHUNK), np.zeros(offset, np.int64), None, 0, CHUNK,
                        counts=driven)
    engine.lam_step = 0.0
    tact = np.zeros(tail_bins, np.int64)
    pts, bins = [], []
    ev = fz.events(n, CHUNK)
    bs = engine.lines.bin_steps
    done = 0
    while done < tail_bins:
        c = min(CHUNK, tail_bins - done)
        step0 = engine.step
        k, _ = engine.advance(c * bs, ev)
        b = (ev[1][:k] - step0) // bs
        tact[done:done + c] = np.bincount(b, minlength=c)
        pts.append(ev[0][:k].copy())
        bins.append(b + done)
        done += c
    p, b = np.concatenate(pts), np.concatenate(bins)
    quiet = measure.network_quiet(p, b, tail_bins, n, window=QUIET_WINDOW, max_fraction=QUIET_FRACTION)
    geom = engine.geom
    last = min(GUARD_LAST, tail_bins)
    keep = b >= tail_bins - last
    fired = np.zeros(n, bool)
    fired[p[keep]] = True
    per_region = np.bincount(geom.region_id[p[keep]], minlength=len(geom.region_names))
    res = {"stop_file": str(stop_path), "stop_bin": int(meta["meta"]["bin"]), "offset": int(offset),
           "tail_bins": int(tail_bins), "fast_bins": int(fast),
           "class": measure.classify_tail(quiet["onset_bins"], fast), "onset": quiet["onset_bins"],
           "tail_events": int(tact.sum()), "mean_per_bin": float(tact.mean()),
           "guard": {"share_of_points_firing": float(fired.mean()),
                     "silent_regions": [geom.region_names[i] for i in range(len(geom.region_names))
                                        if per_region[i] == 0],
                     "last_bins": int(last)},
           "bin_steps": int(engine.lines.bin_steps), "n_ref": int(engine.n_ref)}
    res["held"] = res["class"] == "holds"
    arrays = {"points": p.astype(np.int16), "bins": b.astype(np.int16), "activity": tact,
              "driven_counts": driven.astype(np.int32)}
    return res, arrays


def gate_job(n0: int, out) -> None:
    stop_path, saved = GATES[n0]
    engine, _ = make_engine(0, n0, 2.0, dev=True)
    t = time.perf_counter()
    res, _ = run_tail(engine, stop_path, 0, TAIL_BINS, T_FADE[n0])
    old = json.loads(Path(saved).read_text())
    res["compared_with"] = str(saved)
    res["matches"] = {k: res[k] == old[k] for k in ("class", "onset", "tail_events")}
    res["seconds"] = time.perf_counter() - t
    if not all(res["matches"].values()):
        _write(Path(out).with_name(Path(out).stem + "_MISMATCH.json"), {"new": res, "old": old})
        raise RuntimeError(f"CHECK FAILED: the re-run tail at {n0} points does not match {saved}; "
                           "everything stopped.")
    _write(out, res)


def rhythm_job(seed: int, n0: int, out) -> None:
    """§4.3: a network-wide rhythm wave state, plain Stage 1 at G 3.0 after 300 bins from silence."""
    engine, _ = make_engine(seed, n0, G_RHYTHM, physics="stage1")
    act = np.zeros(RHYTHM_BINS, np.int64)
    fz.advance_bins(engine, RHYTHM_BINS, fz.events(engine.geom.n_points, CHUNK), act, None, 0, CHUNK)
    fz._write_atomic(Path(out), buf=engine.lines.buf.copy(), line_pos=engine.lines.line_pos.copy(),
                     rest=engine.rest.copy(), u_prev=engine.u_prev.copy(), activity=act, gain=G_RHYTHM)


def run_job(seed: int, n0: int, gain: float) -> None:
    folder = drive_folder(seed, n0, gain)
    if (folder / "run.npz").is_file():
        return
    engine, run_cfg = make_engine(seed, n0, gain)
    bin_tu = _bin_tu(engine)
    lay = layout(run_bins(n0, bin_tu))
    folder.mkdir(parents=True, exist_ok=True)
    cfg_file = folder / "config.json"
    if not cfg_file.is_file():
        _write(cfg_file, {"resolved_config": run_cfg, "seed": seed, "poke_seed": seed + runner._POKE_SEED_OFFSET,
                          "n0": n0, "G": gain, "trial": S.trial, "layout": lay,
                          "provenance": provenance.collect(REPO)})
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, lay["total"], stops=[lay["half"]] + lay["hold_stops"],
                                      state_marks=[], folder=folder, chunk=CHUNK, smooth=SMOOTH,
                                      fraction=RHYTHM_FRACTION, record_every=RECORD_EVERY,
                                      check_every=S.check_every, pre_window=PRE_WINDOW)
    fz._write_atomic(folder / "run.npz", activity=act, poked=pk, record=rec, theta_end=engine.theta_now,
                     hits_end=engine.homeo_hits, half=lay["half"], total=lay["total"],
                     hold_stops=np.array(lay["hold_stops"]), bin_tu=bin_tu, gain=gain, seed=seed, n0=n0,
                     seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(folder)


def tail_job(seed: int, n0: int, gain: float, k: int, off: int, out) -> None:
    engine, _ = make_engine(seed, n0, gain)
    t = time.perf_counter()
    res, arrays = run_tail(engine, hold_snapshot(seed, n0, gain, k), offset_bins(off), S.tail_bins, T_FADE[n0])
    res.update({"hold_stop": k, "offset_label": off, "seconds": time.perf_counter() - t})
    fz._write_atomic(Path(out).with_suffix(".npz"), **arrays)
    _write(out, res)


def burst_job(seed: int, n0: int, gain: float, j: int, out) -> None:
    """§4.2 at burst stop ``j``: the moments x (1 and 5 extra pokes)."""
    out = Path(out)
    t = time.perf_counter()
    k = BURST_STOP_INDEX[j - 1]
    stop_path = hold_snapshot(seed, n0, gain, k)
    probe, _ = make_engine(seed, n0, gain)
    bin_tu = _bin_tu(probe)
    length = follow_up(bin_tu)
    bursts = []
    for m in range(len(S.moments)):
        five = tw.burst_points(probe.input_points, max(BURST_SIZES),
                               (BURST_SEED, seed, n0, int(round(100 * gain)), j, m))
        bursts.append({s: five[:s] for s in BURST_SIZES})
    tmp = S.out / "tmp" / f"s{seed}_N{n0}_G{gain:.2f}_b{j}"
    if tmp.is_dir():
        shutil.rmtree(tmp)  # left by a stopped job; it starts again from its beginning
    res = tw.burst_train(lambda: make_engine(seed, n0, gain)[0], stop_path, moments=S.moments, length=length,
                         bursts=bursts, chunk=CHUNK, tmp=tmp, region_id=probe.geom.region_id)
    shutil.rmtree(tmp, ignore_errors=True)
    with np.load(run_file(seed, n0, gain)) as d:
        s0 = int(d["hold_stops"][k - 1])
        act, total = d["activity"], int(d["total"])
    n = min(res["control_activity"].size, total - s0)
    matches = bool(np.array_equal(res["control_activity"][:n], act[s0:s0 + n])) if n > 0 else None
    if matches is False:
        raise RuntimeError(f"CHECK FAILED: the burst control at {stop_path} does not carry on the saved run; "
                           "everything stopped.")
    arrays = {"control_activity": res["control_activity"], "control_poked": res["control_poked"],
              "moments": res["moments"], "control_region": res["control_region"]}
    for s, r in res["sizes"].items():
        arrays.update({f"b{s}_{key}": v for key, v in r.items()})
        arrays[f"b{s}_points"] = np.array([b[s] for b in bursts])
    fz._write_atomic(out.with_suffix(".npz"), **arrays)
    _write(out, {"burst_stop": j, "hold_stop": k, "stop_bin": s0, "moments": list(S.moments),
                 "follow_up_bins": length, "t_return_bins": t_return(bin_tu), "sizes": list(BURST_SIZES),
                 "zero_branch_matches_control": res["zero_branch_matches_control"],
                 "control_matches_saved_run": matches, "control_bins_compared": int(max(n, 0)),
                 "decorrelated_reference_mean": res["decorrelated_reference_mean"],
                 "seconds": time.perf_counter() - t})


def frozen_job(seed: int, n0: int, gain: float, j: int, start: str, out) -> None:
    """§4.3 at burst stop ``j``: thresholds frozen at the stop's values, pokes on."""
    engine, _ = make_engine(seed, n0, gain)
    stop_path = hold_snapshot(seed, n0, gain, BURST_STOP_INDEX[j - 1])
    fz.frozen_setup(engine, stop_path, None)  # stop's thresholds and poke stream; no waves; B2 at rest
    if start == "rhythm":
        with np.load(rhythm_path(seed, n0)) as st:
            if st["buf"].shape != engine.lines.buf.shape:
                raise RuntimeError("the rhythm wave state does not fit this network")
            scale = gain / float(st["gain"])
            engine.lines.buf[:] = st["buf"] * scale
            engine.lines.line_pos[:] = st["line_pos"]
            engine.rest[:] = st["rest"]
            engine.u_prev[:] = st["u_prev"] * scale
    n = engine.geom.n_points
    act, pk = np.zeros(S.frozen_bins, np.int64), np.zeros(S.frozen_bins, np.int64)
    t = time.perf_counter()
    fz.advance_bins(engine, S.frozen_bins, fz.events(n, CHUNK), act, pk, 0, CHUNK)
    summ = fz.frozen_summary(act, n, SMOOTH, RHYTHM_FRACTION)
    _write(out, {"burst_stop": j, "start": start, "bins": S.frozen_bins, **summ,
                 "end_state": "active" if summ["in_rhythm_last_500_bins"] > 0.5 else "silent",
                 "seconds": time.perf_counter() - t})


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


# ---------------------------------------------------------------- P1b: the batched hold test

def hold_status(held: dict) -> dict:
    """``held``: {(hold stop, offset): True / False} for the tails done so far. Returns the
    decision ("pass", "fail" or None while open) and how many batches are needed now."""
    out, n = 0, 0
    for b, batch in enumerate(BATCHES):
        res = [held.get(t) for t in batch]
        out += sum(r is False for r in res)
        done = sum(r is not None for r in res)
        if out >= FAIL_AT:
            return {"decision": "fail", "batches": b + 1, "out": out, "tails": n + done}
        if done < len(batch):
            return {"decision": None, "batches": b + 1, "out": out, "tails": n + done}
        n += len(batch)
        if out <= PASS_AT[b]:
            return {"decision": "pass", "batches": b + 1, "out": out, "tails": n}
    raise AssertionError("unreachable: the last look always decides")


def held_map(seed, n0, gain) -> dict:
    held = {}
    for batch in BATCHES:
        for k, off in batch:
            r = _load(tail_path(seed, n0, gain, k, off))
            if r is not None:
                held[(k, off)] = bool(r["held"])
    return held


# ---------------------------------------------------------------- the plan

def conditions(n0: int) -> list[tuple[int, int, float]]:
    return [(seed, n0, g) for seed in S.seeds for g in STARTS[n0]]


def _condition_complete(seed, n0, g) -> bool:
    if not run_file(seed, n0, g).is_file():
        return False
    if hold_status(held_map(seed, n0, g))["decision"] is None:
        return False
    if not all(burst_path(seed, n0, g, j).is_file() for j in range(1, len(BURST_STOP_INDEX) + 1)):
        return False
    return all(frozen_path(seed, n0, g, j, s).is_file() for j in FROZEN_BURST_STOPS for s in ("silent", "rhythm"))


_LEG_VERDICT: dict[int, str] = {}


def leg_done(n0: int) -> bool:
    return all(_condition_complete(*c) for c in conditions(n0))


def legs() -> list[int]:
    """2,000 points first; 5,000 only once 2,000 is complete and not already FAIL (§6).
    The trial always runs both."""
    out = [2000]
    if leg_done(2000):
        if 2000 not in _LEG_VERDICT:
            _LEG_VERDICT[2000] = evaluate(sizes=(2000,))["verdict"]
        if S.trial or _LEG_VERDICT[2000] != "FAIL":
            out.append(5000)
    return out


def plan() -> list[fz.Job]:
    jobs: list[fz.Job] = []

    def add(key, tier, order, fn, args, out, deps=()):
        if not Path(out).is_file():
            jobs.append(fz.Job(key, tier, order, fn, args, Path(out), tuple(deps), False))

    gates = []
    for n0 in SIZES:
        stop_path, saved = GATES[n0]
        add(f"check: {n0} points", 0, 0, "gate_job", (n0, gate_path(n0)), gate_path(n0), deps=(stop_path, saved))
        gates.append(gate_path(n0))
    for leg_i, n0 in enumerate(legs()):
        base = 10 * leg_i
        for seed in S.seeds:
            add(f"rhythm state seed {seed} {n0}", base + 1, 1, "rhythm_job", (seed, n0, rhythm_path(seed, n0)),
                rhythm_path(seed, n0), deps=gates)
        for i, (seed, _, g) in enumerate(conditions(n0)):
            name = f"seed {seed} {n0} G {g:.2f}"
            rf = run_file(seed, n0, g)
            add(f"run {name}", base + 1, 0, "run_job", (seed, n0, g), rf, deps=gates)
            st = hold_status(held_map(seed, n0, g))
            if st["decision"] is None:
                for b in range(st["batches"]):
                    for k, off in BATCHES[b]:
                        tp = tail_path(seed, n0, g, k, off)
                        add(f"tail {name} batch {b + 1} stop {k} +{off}", base + 2, 10 * b + 1, "tail_job",
                            (seed, n0, g, k, off, tp), tp, deps=(rf,))
            for j in range(1, len(BURST_STOP_INDEX) + 1):
                bp = burst_path(seed, n0, g, j)
                add(f"bursts {name} burst stop {j}", base + 2, 2, "burst_job", (seed, n0, g, j, bp), bp, deps=(rf,))
            for j in FROZEN_BURST_STOPS:
                for s in ("silent", "rhythm"):
                    fp = frozen_path(seed, n0, g, j, s)
                    add(f"frozen {name} burst stop {j} {s}", base + 2, 3, "frozen_job", (seed, n0, g, j, s, fp),
                        fp, deps=(rf, rhythm_path(seed, n0)))
    return jobs


# ---------------------------------------------------------------- measures (rule book §5)

def settles(act, record, half: int, total: int, n: int, bin_tu: float, tau_theta: float, target: float) -> dict:
    """P1a over bins [half, total)."""
    a = np.asarray(act[half:total], float)
    rate = float(a.sum() / (n * a.size * bin_tu) / target)
    rec = np.asarray(record, float)
    rec = rec[(rec[:, 0] >= half) & (rec[:, 0] <= total)]
    drift = None
    if rec.shape[0] >= 2:
        drift = float(abs(np.log(rec[-1, 1] / rec[0, 1])) / ((rec[-1, 0] - rec[0, 0]) * bin_tu / tau_theta))
    ok = None if drift is None else bool(abs(rate - 1) <= SETTLE_TOL and drift < DRIFT_TOL)
    return {"rate_over_target": rate, "theta_log_drift_per_tau_theta": drift, "pass": ok}


def swing(act, half: int, total: int) -> dict:
    """P3a: every whole 1,000-bin block of the settled half within +/-25% of their average."""
    a = np.asarray(act[half:total], float)
    nb = a.size // SWING_BLOCK
    if nb < 2:
        return {"blocks": nb, "pass": None}
    m = a[:nb * SWING_BLOCK].reshape(nb, SWING_BLOCK).mean(axis=1)
    dev = float(np.max(np.abs(m / m.mean() - 1))) if m.mean() > 0 else None
    return {"blocks": int(nb), "largest_deviation": dev,
            "pass": None if dev is None else bool(dev <= SWING_TOL)}


def response(signed: np.ndarray, t_ret: int, level: float = P2_LEVEL, width: int = P2_WINDOW) -> dict:
    """P2 for one burst size. ``signed``: (bursts in time order, bins) extra firings."""
    w = tw.window_sums(np.asarray(signed, float), width)
    a, b = w[0::2], w[1::2]
    _, la, ha = tw.burst_interval(a, level)
    _, lb, hb = tw.burst_interval(b, level)
    outside = ((la > 0) & (lb > 0)) | ((ha < 0) & (hb < 0))
    back = tw.gone_for_good(~outside)
    ret = None if back is None else int(back * width)
    return {"bursts": int(w.shape[0]), "windows": int(w.shape[1]), "level": level,
            "outside_windows_at_bin": [int(i) * width for i in np.flatnonzero(outside)],
            "return_bin": ret, "t_return_bins": int(t_ret), "runaway": bool(outside[-1]),
            "pass": bool(ret is not None and ret <= t_ret)}


def p3c_flags(theta_a: np.ndarray, theta_b: np.ndarray, limit: int = P3C_LIMIT) -> dict:
    """P3c for one pair of starts: (stops, points) arrays of theta_i / G."""
    k = theta_a.shape[0]
    if theta_b.shape[0] != k or k < 2:
        raise ValueError("needs the same number (>= 2) of stops per start")
    ma, mb = theta_a.mean(axis=0), theta_b.mean(axis=0)
    sa, sb = theta_a.std(axis=0, ddof=1), theta_b.std(axis=0, ddof=1)
    lim = stats.t.ppf(0.975, 2 * k - 2) * np.sqrt((sa ** 2 + sb ** 2) / k)
    flagged = int((np.abs(ma - mb) > lim).sum())
    return {"flagged": flagged, "of_points": int(ma.size), "limit": limit, "pass": bool(flagged <= limit)}


def bounds(hits_half: np.ndarray, hits_end: np.ndarray) -> dict:
    """P4: points held at the floor or ceiling at any step of the settled half."""
    during = (np.asarray(hits_end) - np.asarray(hits_half)) > 0
    ever = during.any(axis=1)
    return {"points_at_floor": int(during[:, 0].sum()), "points_at_ceiling": int(during[:, 1].sum()),
            "share": float(ever.mean()), "pass": bool(ever.mean() < BOUND_SHARE)}


def _all(values) -> bool | None:
    """Every part passes: True; any fails: False; else (something missing) None."""
    values = list(values)
    if any(v is False for v in values):
        return False
    if not values or any(v is None for v in values):
        return None
    return True


def condition_result(seed: int, n0: int, g: float) -> dict:
    """P1, P2, P3a/b and P4 for one condition (P3c is per layout, in :func:`evaluate`)."""
    out: dict = {"seed": seed, "n0": n0, "G": g}
    rf = run_file(seed, n0, g)
    if not rf.is_file():
        return {**out, "missing": "run", "P1": None, "P2": None, "P3_ab": None, "P4": None}
    with np.load(rf) as d:
        act, rec, half, total = d["activity"], d["record"], int(d["half"]), int(d["total"])
        bin_tu, hits_end = float(d["bin_tu"]), d["hits_end"]
        hold_stops = [int(x) for x in d["hold_stops"]]
        poked, theta_end = d["poked"], d["theta_end"]
    bs = stage2a_bin_steps(n0)
    n = n0
    nref = stage2a_n_ref(n0)
    tau = stage2a_lock.A6["homeostasis.tau_theta"]
    target = stage2a_lock.A6["homeostasis.target_rate"]
    p1a = settles(act, rec, half, total, n, bin_tu, tau, target)
    # P1b
    hs = hold_status(held_map(seed, n0, g))
    tails = [_load(tail_path(seed, n0, g, k, off)) for batch in BATCHES for k, off in batch]
    tails = [t for t in tails if t]
    held = [t for t in tails if t["held"]]
    p1b = {**hs, "pass": None if hs["decision"] is None else hs["decision"] == "pass"}
    # P1c
    sat_run = measure.saturation(float(np.mean(act[half:total])) / n, bs, nref, SATURATED)
    sat_tails = [measure.saturation(t["mean_per_bin"] / n, bs, nref, SATURATED)["saturated"] for t in held]
    p1c = {"settled_half_fraction_of_ceiling": sat_run["fraction_of_ceiling"],
           "held_tails_saturated": int(sum(sat_tails)),
           "pass": bool(not sat_run["saturated"] and not any(sat_tails))}
    # P1d
    pre_file = drive_folder(seed, n0, g) / "pre_stop_counts.npz"
    probe_regions = region_ids(seed, n0)
    driven_silent = None
    if pre_file.is_file():
        with np.load(pre_file) as p:
            counts = p["counts"]  # (1 + 43 stops, 2 windows, points); index 0 is the half
        reg, names = probe_regions
        driven_silent = [k for k in range(1, HOLD_STOPS + 1)
                         if (np.bincount(reg, weights=counts[k, 1], minlength=len(names)) == 0).any()]
    tails_silent = sum(bool(t["guard"]["silent_regions"]) for t in held)
    tails_half = sum(t["guard"]["share_of_points_firing"] < GUARD_HALF for t in held)
    p1d = {"hold_stops_with_a_silent_region_driven": driven_silent,
           "held_tails_with_a_silent_region": int(tails_silent),
           "held_tails_below_half_of_points": int(tails_half),
           "min_share_of_points_firing_held_tails":
               float(min(t["guard"]["share_of_points_firing"] for t in held)) if held else None,
           "pass": None if driven_silent is None else bool(not driven_silent and not tails_silent and not tails_half)}
    out["P1_parts"] = {"a": p1a, "b": p1b, "c": p1c, "d": p1d}
    out["P1"] = _all(x["pass"] for x in (p1a, p1b, p1c, p1d))
    # P2
    files = [burst_path(seed, n0, g, j) for j in range(1, len(BURST_STOP_INDEX) + 1)]
    p2 = {}
    if all(f.is_file() for f in files):
        t_ret = _load(files[0])["t_return_bins"]
        for s in BURST_SIZES:
            rows = []
            for f in files:
                with np.load(f.with_suffix(".npz")) as z:
                    rows.append(z[f"b{s}_signed"])
            p2[f"size{s}"] = response(np.concatenate(rows, axis=0), t_ret)
        out["P2"] = _all(v["pass"] for v in p2.values())
    else:
        out["P2"] = None
    out["P2_parts"] = p2
    # P3a, P3b
    p3a = swing(act, half, total)
    splits = []
    for j in FROZEN_BURST_STOPS:
        a, b = _load(frozen_path(seed, n0, g, j, "silent")), _load(frozen_path(seed, n0, g, j, "rhythm"))
        splits.append(None if a is None or b is None else a["end_state"] != b["end_state"])
    p3b = {"split_at_frozen_stops": splits,
           "pass": None if None in splits else bool(sum(splits) < 2)}
    out["P3_parts"] = {"a": p3a, "b": p3b}
    out["P3_ab"] = _all((p3a["pass"], p3b["pass"]))
    # P4
    hits_half = snapshot_array(half_snapshot(seed, n0, g), "homeo_hits")
    p4 = bounds(hits_half, hits_end) if hits_half is not None else {"pass": None}
    out["P4_parts"] = p4
    out["P4"] = p4["pass"]
    # reported only
    out["reported"] = {"m_direct_settled": float(1 - poked[half:total].sum() / max(act[half:total].sum(), 1)),
                       "mean_theta_over_G_end": float(theta_end.mean() / g),
                       "held_tails": len(held), "tails": len(tails),
                       "first_hold_stop_bin": hold_stops[0]}
    return out


def snapshot_array(path: Path, name: str):
    if not Path(path).is_file():
        return None
    with np.load(path) as z:
        return z[name] if name in z.files else None


def _reference(n0: int) -> dict:
    return json.loads((REPO / "runs" / "phaseC" / f"reference_N{n0}.json").read_text())


def stage2a_bin_steps(n0: int) -> int:
    return int(_reference(n0)["bin_steps"])


def stage2a_n_ref(n0: int) -> int:
    return int(_reference(n0)["n_ref"])


_REGIONS: dict = {}


def region_ids(seed: int, n0: int):
    if (seed, n0) not in _REGIONS:
        engine, _ = make_engine(seed, n0, 2.0)
        _REGIONS[(seed, n0)] = (engine.geom.region_id.copy(), list(engine.geom.region_names))
    return _REGIONS[(seed, n0)]


def p3c_layout(seed: int) -> dict:
    """P3c at 2,000 points for one layout: each pair of starts at the 5 burst stops."""
    n0 = 2000
    thetas = {}
    for g in STARTS[n0]:
        rows = [snapshot_array(hold_snapshot(seed, n0, g, k), "theta_now") for k in BURST_STOP_INDEX]
        thetas[g] = None if any(r is None for r in rows) else np.array(rows) / g
    pairs = {}
    gs = STARTS[n0]
    for i in range(len(gs)):
        for j in range(i + 1, len(gs)):
            a, b = thetas[gs[i]], thetas[gs[j]]
            pairs[f"{gs[i]:.2f} vs {gs[j]:.2f}"] = {"pass": None} if a is None or b is None else p3c_flags(a, b)
    return {"pairs": pairs, "pass": _all(v["pass"] for v in pairs.values())}


def verdict_from(table: dict) -> tuple[str, list[str]]:
    """§6. ``table``: {size: {seed: {"P1".."P4": True / False / None}}} with each value the
    layout's result over its starts (fails if any start fails). Returns (verdict, reasons)."""
    reasons = []
    for n0, by_seed in table.items():
        for p in ("P1", "P2", "P3", "P4"):
            vals = [by_seed[s][p] for s in by_seed]
            if vals and all(v is False for v in vals):
                reasons.append(f"{p} fails on every layout at {n0} points")
    if reasons:
        return "FAIL", reasons
    every = [v for by_seed in table.values() for d in by_seed.values() for v in d.values()]
    if every and all(v is True for v in every):
        return "PASS", ["every pass condition holds for every condition"]
    for n0, by_seed in table.items():
        for p in ("P1", "P2", "P3", "P4"):
            vals = {s: by_seed[s][p] for s in by_seed}
            if any(v is None for v in vals.values()):
                reasons.append(f"{p} at {n0} points cannot be evaluated on layout(s) "
                               f"{[s for s, v in vals.items() if v is None]}")
            elif any(v is False for v in vals.values()):
                reasons.append(f"{p} at {n0} points: layouts disagree "
                               f"(fails on {[s for s, v in vals.items() if v is False]})")
    return "INCONCLUSIVE", reasons


def evaluate(sizes=None) -> dict:
    """Every condition's results and the §6 verdict over ``sizes`` (default: every size
    the plan ran; a skipped 5,000-point leg is stated)."""
    sizes = tuple(sizes) if sizes is not None else None
    run_sizes = sizes or tuple(n0 for n0 in SIZES if any(run_file(*c).is_file() for c in conditions(n0)) or n0 == 2000)
    conds, table = {}, {}
    for n0 in run_sizes:
        table[n0] = {}
        for seed in S.seeds:
            per_start = []
            for g in STARTS[n0]:
                r = condition_result(seed, n0, g)
                conds[f"N{n0}_seed{seed}_G{g:.2f}"] = r
                per_start.append(r)
            layout_res = {p: _all(r[p] for r in per_start) for p in ("P1", "P2", "P4")}
            p3 = [r["P3_ab"] for r in per_start]
            if n0 == 2000 and len(STARTS[n0]) > 1:
                pc = p3c_layout(seed)
                conds[f"N{n0}_seed{seed}_P3c"] = pc
                p3.append(pc["pass"])
            layout_res["P3"] = _all(p3)
            table[n0][seed] = layout_res
    verdict, reasons = verdict_from(table)
    skipped = None
    if sizes is None and 5000 not in run_sizes and leg_done(2000):
        if verdict == "FAIL":
            skipped = "the 5,000-point leg was skipped: the verdict was already FAIL at 2,000 points (rule book §6)"
        else:
            verdict, reasons = "INCONCLUSIVE", reasons + ["the 5,000-point leg has not run"]
    elif sizes is None and 5000 not in run_sizes:
        verdict, reasons = "INCONCLUSIVE", reasons + ["the 2,000-point leg is not complete"]
    return {"verdict": verdict, "reasons": reasons, "sizes": list(run_sizes), "skipped": skipped,
            "layout_table": {str(k): {str(s): v for s, v in d.items()} for k, d in table.items()},
            "conditions": conds}


# ---------------------------------------------------------------- the verdict file

AFTER_DATA = ("target 0.45 rather than 0.40 (6 Nov, OQ-108); the 2,000-point run length 3.5 tau_theta "
              "rather than 2 (7 Nov, OQ-111/OQ-112); P4 counted over the settled half only (7 Nov, OQ-111)")


def _yn(v) -> str:
    return {True: "pass", False: "FAIL", None: "cannot be evaluated"}[v]


def write_verdict() -> dict:
    res = evaluate()
    res["trial"] = S.trial
    res["commit"] = provenance.git_info(REPO).get("commit")
    res["what_skip_rule_did"] = (None if not S.trial else
                                 f"at 2,000 points the verdict was {_LEG_VERDICT.get(2000) or evaluate(sizes=(2000,))['verdict']}; "
                                 "the counted run would skip 5,000 points after a FAIL there (the trial runs it anyway)")
    _write(S.out / "verdict.json", res)
    lines = []
    if S.trial:
        lines += ["# Stage 2a main run — TRIAL (seed 0, shortened; NEVER COUNTS)", "",
                  "**This is the trial of the machinery, not a result.** Seed 0, every length shortened. "
                  "Nothing here says anything about Sage.", ""]
    else:
        lines += ["# Stage 2a — the verdict", ""]
    lines += [f"**Verdict: {res['verdict']}**", ""]
    lines += [f"- {r}" for r in res["reasons"]]
    if res["skipped"]:
        lines += [f"- {res['skipped']}"]
    if res["what_skip_rule_did"]:
        lines += [f"- {res['what_skip_rule_did']}"]
    lines += ["", "**What this covers:** layouts " + ", ".join(str(s) for s in S.seeds) + " at "
              + " and ".join(f"{n:,}" for n in res["sizes"]) + " points, under `STAGE2A_RULEBOOK.md` (LOCKED 7 Nov 2026). "
              "10,000 points is a declared follow-up, reported beside this verdict.",
              "", "**Decided after seeing dev data** (rule book §11): " + AFTER_DATA + ".",
              "", "A PASS would show only that this substrate, with self-steadying and tired threads, keeps a "
              "stable background and answers a poke without running away at these sizes. It shows nothing about "
              "meaning, cognition or consciousness.", "",
              "The A6-off comparison (Stage 1 physics, from the Phase C runs) is reported in the run's report, "
              "not here; it is never pass/fail.", "",
              "## By layout (a condition fails on a layout if it fails for any start there)", "",
              "| Size | Layout | P1 | P2 | P3 | P4 |", "|---|---|---|---|---|---|"]
    for n0, by_seed in res["layout_table"].items():
        for s, d in by_seed.items():
            lines.append(f"| {int(n0):,} | {s} | " + " | ".join(_yn(d[p]) for p in ("P1", "P2", "P3", "P4")) + " |")
    lines += ["", "## By condition", "",
              "| Condition | P1a settles | P1b holds | P1c | P1d | P2 (1 / 5 pokes) | P3a | P3b | P4 |",
              "|---|---|---|---|---|---|---|---|---|"]
    for key, r in res["conditions"].items():
        if "P1_parts" not in r:
            continue
        p1 = r["P1_parts"]
        p2 = r["P2_parts"]
        p2s = " / ".join(_yn(p2[f"size{s}"]["pass"]) if f"size{s}" in p2 else "—" for s in BURST_SIZES)
        a = p1["a"]
        lines.append(
            f"| {key} | {_yn(a['pass'])} (rate {a['rate_over_target']:.3f}, drift "
            f"{(a['theta_log_drift_per_tau_theta'] or 0) * 100:.1f}%) | {_yn(p1['b']['pass'])} "
            f"({p1['b']['out']} out of {p1['b']['tails']}) | {_yn(p1['c']['pass'])} | {_yn(p1['d']['pass'])} | {p2s} | "
            f"{_yn(r['P3_parts']['a']['pass'])} | {_yn(r['P3_parts']['b']['pass'])} | {_yn(r['P4'])} |")
    pcs = {k: v for k, v in res["conditions"].items() if k.endswith("_P3c")}
    if pcs:
        lines += ["", "## P3c, same state from every start (2,000 points; limit 126 flagged points)", ""]
        for k, v in pcs.items():
            lines.append(f"- {k}: " + "; ".join(f"{p}: {x.get('flagged', '—')} flagged ({_yn(x['pass'])})"
                                                 for p, x in v["pairs"].items()))
    (S.out / "VERDICT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return res


# ---------------------------------------------------------------- commands

def _manifest_guard() -> None:
    """A counted run needs a clean, committed tree, and resumes only under the commit it
    started with. The trial records the commit and allows a dirty tree (said so)."""
    git = provenance.git_info(REPO)
    S.out.mkdir(parents=True, exist_ok=True)
    mf = S.out / "manifest.json"
    man = _load(mf) or {"sessions": []}
    if not S.trial:
        if not git["complete"]:
            raise SystemExit("The counted Stage 2a run refuses to start: the working tree is dirty or has no "
                             "commit (" + "; ".join(git["notes"]) + "). Commit first.")
        if man["sessions"] and man["sessions"][0]["commit"] != git["commit"]:
            raise SystemExit(f"The counted run started under commit {man['sessions'][0]['commit']}; the code is "
                             f"now at {git['commit']}. It refuses to resume under different code.")
    man["sessions"].append({"commit": git["commit"], "dirty": git["dirty"], "started_utc": provenance.utc_timestamp(),
                            "trial": S.trial})
    man.setdefault("rule_book", "STAGE2A_RULEBOOK.md (LOCKED 7 Nov 2026)")
    man.setdefault("locked_physics", stage2a_lock.LOCKED_OVERRIDES)
    _write(mf, man)


def run(trial: bool) -> None:
    _use(trial)
    _manifest_guard()
    t = time.perf_counter()
    what = "TRIAL (seed 0, shortened; never counts)" if trial else "the counted main run"
    print(f"Stage 2a main run, {what}: {len(plan())} jobs ready to plan now (more are added as results arrive). "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    res = write_verdict()
    print(f"Verdict{' (TRIAL, never counts)' if trial else ''}: {res['verdict']}", flush=True)
    for r in res["reasons"]:
        print("  -", r, flush=True)
    print("Finished this session in", round((time.perf_counter() - t) / 3600, 2), "hours; see",
          S.out / "VERDICT.md", flush=True)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd in ("run", "trial"):
        run(cmd == "trial")
    elif cmd in ("verdict", "trial-verdict"):
        _use(cmd == "trial-verdict")
        print(write_verdict()["verdict"])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
