"""Stage 2a candidate mechanisms B1 / B2: bistability sweeps (STAGE2_SPEC.md §7). DEV ONLY.

Nothing here counts; every number of B1 and B2 is a proposal, none is locked.
N0 = 2,000, layout seed 0 (poke seed + 1,000,003), A6 OFF unless stated.

For one setting (a mechanism and its numbers) and one G, the bistability test
runs the same network from two starts, with the same pokes:

* silent: no waves, no rest counters (mechanism state at rest: no raise, every
  resource 1);
* rhythm: the wave state of a network-wide rhythm, taken from a plain Stage 1
  run at G_RHYTHM after RHYTHM_BINS driven bins, with its waves scaled by
  G / G_RHYTHM (only theta / G matters to the dynamics); mechanism state at rest.

Each start is driven for DRIVEN_BINS bins, then the pokes stop and the undriven
tail runs (Stage 1 rules: dies / slow fade / holds, network-quiet = at most 1%
of N0 distinct points firing in 10 bins, T_fade = 40 bins at N0 = 2,000). The
tail stops early once its class is decided (a quiet stretch found), or after
TAIL_BINS bins (holds).

Outcome per start: its end state (rhythm if the 12-bin mean activity is at
least 2% of N0 per bin in more than half of the last END_BINS driven bins, as in
the 28 Oct reports), its mean activity there, m_direct over the driven bins
after the first END_BINS, and its tail class. Two stable states at G = the
silent start ends silent and the rhythm start ends in rhythm.

Grid: COARSE_G for every setting; then, automatically, REFINE_STEPS more values
in each coarse interval where the outcome changes (either start's end state or
tail class differs between neighbours).

Usage:
  python scripts/stage2a_b1b2_2026_10_29.py part1            # all of Part 1 (resumable)
  python scripts/stage2a_b1b2_2026_10_29.py records          # reach cache (B1)
  python scripts/stage2a_b1b2_2026_10_29.py sweep NAME [...]  # settings by name
  python scripts/stage2a_b1b2_2026_10_29.py a6 NAME G         # one A6-on run, real speed
  python scripts/stage2a_b1b2_2026_10_29.py summary
  python scripts/stage2a_b1b2_2026_10_29.py tonight            # 29 Oct night (OQ-85, OQ-86)

"tonight" (STAGE2_SPEC.md §9), in order, each step skipping what is already done,
so it can be stopped (Ctrl+C) and started again:
  1. control: two of the 28 Oct frozen starts re-run through the new code with
     B1 / B2 off; they must match the 28 Oct results exactly, or nothing else runs;
  2. refrozen: the 28 Oct frozen test (15 threshold sets x 2 starts, 5,000 bins)
     with B1 + B2 on (mechanism state at rest at each start);
  3. Part 3: one A6-on real-speed run (2 tau_theta) with B1 + B2 and one with B2
     alone, at G = PART3_G, checkpointed every CHECK_EVERY bins;
  4. for each Part 3 run: 5 undriven tails from its stops, and the frozen test at
     its 5 stops (silent and rhythm starts);
  5. tonight_summary.json.
Output: runs/stage2a_b1b2_2026-10-29/ (git-ignored).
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

from sage import config, measure, mechanisms, provenance, runner, sim, snapshot  # noqa: E402
import stage2a_frozen as fz  # noqa: E402

N0, SEED, R_POKE = 2000, 0, 20.0
FROZEN = REPO / "runs" / "phaseC" / "reference_N2000.json"
OUT = REPO / "runs" / "stage2a_b1b2_2026-10-29"

# ---- proposals (STAGE2_SPEC.md §7; none locked) ----
B1 = {"calming.enabled": True, "calming.fraction": 0.2, "calming.reach_amplitude": 0.1,
      "calming.raise": 0.5, "calming.duration_rest_periods": 1.0,
      "calming.strike_excites": False}  # OQ-80, 29 Oct: no excitatory strike
B2 = {"tiring.enabled": True, "tiring.use_fraction": 0.5, "tiring.recovery_rest_periods": 3.0}


def _variants() -> dict[str, dict]:
    out = {"none": {}, "B1": dict(B1), "B2": dict(B2), "B1B2": {**B1, **B2}}
    for base_name, base in (("B1", B1), ("B2", B2)):
        for key, value in base.items():
            if key.endswith(".enabled") or key.endswith(".strike_excites"):
                continue
            for factor, tag in ((0.5, "x0.5"), (2.0, "x2")):
                out[f"{base_name}_{key.split('.')[1]}_{tag}"] = {**base, key: value * factor}
    return out


SETTINGS = _variants()
PHASE1 = ("none", "B1", "B2", "B1B2")

COARSE_G = (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0)
REFINE_STEPS = 3  # extra values per changing coarse interval (evenly spaced inside it)
G_RHYTHM, RHYTHM_BINS = 3.0, 300
DRIVEN_BINS, TAIL_BINS, END_BINS = 2_000, 2_000, 500
CHUNK = 50
SMOOTH, RHYTHM_FRACTION = 12, 0.02
QUIET_WINDOW, QUIET_FRACTION, FAST_BINS = 10, 0.01, 40
# Reach cache: every calming point of the largest fraction used, followed down to
# the smallest reach amplitude at the largest G.
MAX_FRACTION = max(s.get("calming.fraction", 0.0) for s in SETTINGS.values())
MIN_REACH = min(s.get("calming.reach_amplitude", np.inf) for s in SETTINGS.values())
RECORD_FLOOR = MIN_REACH / max(COARSE_G)

# ---- tonight, 29 Oct (OQ-85, OQ-86) ----
REALSPEED = REPO / "runs" / "stage2a_realspeed_2026-10-28"  # the 28 Oct runs (thresholds, waves)
FROZEN_BINS = 5_000  # as on 28 Oct
PART3, PART3_G = ("B1B2", "B2"), 2.0  # G: the 28 Oct run nearest the mechanisms' edges
CHECK_EVERY, STATE_EVERY, RECORD_EVERY = 10_000, 2_000, 1_000
CONTROL_JOBS = ((2.0, 2, "silent"), (1.25, 4, "rhythm"))  # 28 Oct: one ignites, one dies

SMOKE = os.environ.get("SAGE_B1B2_SMOKE") == "1"
if SMOKE:  # a test of this script only: tiny lengths, its own folder; never a result
    OUT = REPO / "runs" / "stage2a_b1b2_smoke"
    COARSE_G, DRIVEN_BINS, TAIL_BINS, END_BINS, RHYTHM_BINS = (1.5, 3.0), 120, 80, 50, 60
    FROZEN_BINS, CHECK_EVERY, STATE_EVERY, RECORD_EVERY = 100, 100, 50, 100
    for _s in SETTINGS.values():  # few calming points, so the reach cache is quick
        if "calming.fraction" in _s:
            _s["calming.fraction"] *= 0.05
    MAX_FRACTION *= 0.05


def _spec(gain: float) -> runner.RunSpec:
    return runner.RunSpec(run_id=f"b1b2_G{gain}", leg="stage2a_dev", n0=N0, gain=gain,
                          mode="excitable", seed=SEED, r_poke=R_POKE,
                          bins_after_transient=DRIVEN_BINS, tail_bins=TAIL_BINS,
                          early_stop=False, dev=True, reportable=False)


def _run_cfg(gain: float, over: dict) -> tuple[dict, runner.RunSpec]:
    cfg = config.load(REPO / "configs" / "baseline.toml")
    spec = _spec(gain)
    run_cfg = config.apply_overrides(runner._run_config(cfg, spec), over)
    config.validate(run_cfg, for_run=True)
    runner.check_a6_allowed(run_cfg, spec)
    runner.check_mechanisms_allowed(run_cfg, spec)
    return run_cfg, spec


def _substrate(gain: float, over: dict):
    run_cfg, spec = _run_cfg(gain, over)
    geom, _, table = runner.build_substrate(run_cfg, spec, json.loads(FROZEN.read_text()))
    return run_cfg, geom, table


# ---------------------------------------------------------------- reach cache

def _records_part(args):
    part, sources = args
    run_cfg, geom, table = _substrate(1.0, {**B1, "calming.fraction": MAX_FRACTION})
    return part, mechanisms.reach_records(geom, table, run_cfg, sources, floor=RECORD_FLOOR)


def build_records(workers: int = 3) -> None:
    if (OUT / "reach_records.npz").is_file():
        print("reach records: already built, kept", flush=True)
        return
    _, geom, _ = _substrate(1.0, {**B1, "calming.fraction": MAX_FRACTION})
    sources = mechanisms.calming_points(geom)
    parts = np.array_split(sources, workers)
    t = time.perf_counter()
    with mp.Pool(workers) as pool:
        done = dict(pool.map(_records_part, list(enumerate(parts))))
    indptr = [np.zeros(1, np.int64)]
    targets, steps, values = [], [], []
    offset = 0
    for i in range(workers):
        ip, tg, st, va = done[i]
        indptr.append(ip[1:] + offset)
        offset += int(ip[-1])
        targets.append(tg); steps.append(st); values.append(va)
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "reach_records.npz", sources=sources,
                        indptr=np.concatenate(indptr), target=np.concatenate(targets),
                        step=np.concatenate(steps), value=np.concatenate(values),
                        floor=RECORD_FLOOR, fraction=MAX_FRACTION,
                        seconds=time.perf_counter() - t)
    print("reach records:", sources.size, "sources,", round((time.perf_counter() - t) / 60, 1), "min")


def _records_for(geom):
    data = np.load(OUT / "reach_records.npz")
    full = (data["indptr"], data["target"], data["step"], data["value"])
    return mechanisms.subset_records(full, data["sources"], mechanisms.calming_points(geom))


# ---------------------------------------------------------------- one test

def _engine(gain: float, over: dict):
    run_cfg, geom, table = _substrate(gain, over)
    records = _records_for(geom) if mechanisms.calming_on(run_cfg) else None
    engine = sim.build_sim(geom, table, run_cfg, poke_seed=SEED + runner._POKE_SEED_OFFSET,
                           calming_records=records)
    return engine


def _events(n):
    cap = CHUNK * n
    return (np.zeros(cap, np.int64), np.zeros(cap, np.int64), np.zeros(cap, np.int8))


def _advance(engine, n_bins, ev, act, pk, b0, pts=None, bins=None):
    bs = engine.lines.bin_steps
    done = 0
    while done < n_bins:
        c = min(CHUNK, n_bins - done)
        step0 = engine.step
        k, _ = engine.advance(c * bs, ev)
        bb = (ev[1][:k] - step0) // bs
        act[b0 + done:b0 + done + c] = np.bincount(bb, minlength=c)
        if pk is not None:
            pk[b0 + done:b0 + done + c] = np.bincount(bb[ev[2][:k] == 1], minlength=c)
        if pts is not None:
            pts.append(ev[0][:k].copy()); bins.append(bb + b0 + done)
        done += c


def rhythm_state():
    """Waves of a network-wide rhythm: plain Stage 1 at G_RHYTHM, from silence."""
    path = OUT / "rhythm_state.npz"
    if path.is_file():
        return dict(np.load(path))
    engine = _engine(G_RHYTHM, {})
    ev = _events(engine.geom.n_points)
    act = np.zeros(RHYTHM_BINS, np.int64)
    _advance(engine, RHYTHM_BINS, ev, act, None, 0)
    state = {"buf": engine.lines.buf.copy(), "line_pos": engine.lines.line_pos.copy(),
             "rest": engine.rest.copy(), "u_prev": engine.u_prev.copy(),
             "activity_last_50": act[-50:], "gain": G_RHYTHM}
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez(path, **state)
    return state


def _rhythm_flags(act, n):
    sm = np.convolve(act, np.ones(SMOOTH) / SMOOTH, mode="full")[:act.size]
    return sm >= RHYTHM_FRACTION * n


def one_start(name: str, gain: float, start: str, a6: dict | None = None) -> dict:
    over = dict(SETTINGS[name])
    engine = _engine(gain, over)
    n = engine.geom.n_points
    if start == "rhythm":
        st = rhythm_state()
        scale = gain / float(st["gain"])
        engine.lines.buf[:] = st["buf"] * scale
        engine.lines.line_pos[:] = st["line_pos"]
        engine.rest[:] = st["rest"]
        engine.u_prev[:] = st["u_prev"] * scale
    ev = _events(n)
    act, pk = np.zeros(DRIVEN_BINS, np.int64), np.zeros(DRIVEN_BINS, np.int64)
    t = time.perf_counter()
    _advance(engine, DRIVEN_BINS, ev, act, pk, 0)
    rh = _rhythm_flags(act, n)
    end = slice(DRIVEN_BINS - END_BINS, DRIVEN_BINS)
    after = slice(END_BINS, DRIVEN_BINS)
    # the undriven tail, stopped once its class is decided
    engine.lam_step = 0.0
    tail_act = np.zeros(TAIL_BINS, np.int64)
    pts, bins = [], []
    onset, done = None, 0
    while done < TAIL_BINS:
        c = min(CHUNK, TAIL_BINS - done)
        _advance(engine, c, ev, tail_act, None, done, pts, bins)
        done += c
        quiet = measure.network_quiet(np.concatenate(pts), np.concatenate(bins), done, n,
                                      window=QUIET_WINDOW, max_fraction=QUIET_FRACTION)
        if quiet["onset_bins"] is not None:
            onset = quiet["onset_bins"]
            break
    return {
        "setting": name, "G": gain, "start": start,
        "end_state": "rhythm" if rh[end].mean() > 0.5 else "silence",
        "end_share_in_rhythm": float(rh[end].mean()),
        "end_mean_activity": float(act[end].mean()),
        "driven_share_in_rhythm": float(rh[after].mean()),
        "m_direct": float(1.0 - pk[after].sum() / act[after].sum()) if act[after].sum() else None,
        "tail_class": measure.classify_tail(onset, FAST_BINS),
        "tail_quiet_onset_bins": onset, "tail_bins_run": done,
        "tail_events": int(tail_act[:done].sum()),
        "calming": engine.mech_settings["calming"], "tiring": engine.mech_settings["tiring"],
        "mean_resource_end": float(engine.tire_r.mean()) if engine.tire_on else None,
        "seconds": time.perf_counter() - t,
    }


def _pair(args):
    name, gain = args
    return [one_start(name, gain, "silent"), one_start(name, gain, "rhythm")]


def _outcome(pair) -> tuple:
    return tuple((r["end_state"], r["tail_class"]) for r in pair)


def _refined(results: dict[float, list]) -> list[float]:
    """The one refinement round: REFINE_STEPS values inside each COARSE interval whose
    ends differ in outcome. Only coarse neighbours are compared, so a finished sweep
    asks for nothing more when started again."""
    gs = [g for g in COARSE_G if g in results]
    extra = []
    for a, b in zip(gs, gs[1:]):
        if _outcome(results[a]) != _outcome(results[b]):
            extra += [round(a + (b - a) * k / (REFINE_STEPS + 1), 4)
                      for k in range(1, REFINE_STEPS + 1)]
    return [g for g in extra if g not in results]


def sweep(names, workers: int = 3) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rhythm_state()
    t0 = time.perf_counter()
    with mp.Pool(workers) as pool:
        for name in names:
            path = OUT / f"sweep_{name}.json"
            results = {}
            if path.is_file():
                results = {float(k): v for k, v in json.loads(path.read_text())["results"].items()}
            todo = [g for g in COARSE_G if g not in results]
            if not todo:
                todo = _refined(results)
            for rnd in range(2):
                # saved after every G, so stopping (Ctrl+C) loses at most the G values in progress
                for g, pair in zip(todo, pool.imap(_pair, [(name, g) for g in todo])):
                    results[g] = pair
                    path.write_text(json.dumps({"setting": name, "numbers": SETTINGS[name],
                                                "results": {str(k): results[k] for k in sorted(results)}},
                                               indent=1))
                    print(f"  {name} G={g}: silent -> {pair[0]['end_state']}/{pair[0]['tail_class']}, "
                          f"rhythm -> {pair[1]['end_state']}/{pair[1]['tail_class']}", flush=True)
                if rnd == 0:
                    todo = _refined(results)
                    if not todo:
                        break
            print(name, "done", round((time.perf_counter() - t0) / 60, 1), "min", flush=True)


# ---------------------------------------------------------------- summary

def summarise(name: str) -> dict:
    data = json.loads((OUT / f"sweep_{name}.json").read_text())
    rows = []
    for g in sorted(data["results"], key=float):
        s, r = data["results"][g]
        rows.append({"G": float(g),
                     "silent": [s["end_state"], round(s["end_mean_activity"], 1), s["tail_class"]],
                     "rhythm": [r["end_state"], round(r["end_mean_activity"], 1), r["tail_class"]],
                     "two_stable_states": s["end_state"] == "silence" and r["end_state"] == "rhythm",
                     "m_direct": [s["m_direct"], r["m_direct"]]})
    two = [x["G"] for x in rows if x["two_stable_states"]]
    slow = [x["G"] for x in rows if "slow_fade" in (x["silent"][2], x["rhythm"][2])]
    return {"setting": name, "numbers": data["numbers"], "rows": rows,
            "G_with_two_stable_states": two, "G_with_slow_fade": slow}


def summary() -> None:
    out = {"what": "Stage 2a B1/B2 sweeps (DEV ONLY; nothing counts; no number locked)",
           "commit": provenance.git_info(REPO).get("commit"), "settings": {}}
    for name in SETTINGS:
        if (OUT / f"sweep_{name}.json").is_file():
            out["settings"][name] = summarise(name)
    (OUT / "summary.json").write_text(json.dumps(out, indent=1))
    for name, s in out["settings"].items():
        print(name, "two states at", s["G_with_two_stable_states"], "slow fade at", s["G_with_slow_fade"])


# ---------------------------------------------------------------- A6 on, real speed

def _rs():
    """The 28 Oct real-speed module (its A6 numbers, tau_theta, and frozen test)."""
    argv = sys.argv
    sys.argv = [argv[0], "x"]
    try:
        import stage2a_realspeed_2026_10_28 as rs
    finally:
        sys.argv = argv
    return rs


def _a6_over() -> dict:
    rs = _rs()
    return rs.base._a6(rs.TAU_THETA, rs.TAU_RATE)


def frozen_start(setting: str, gain: float, stop_path, rhythm_path, a6: dict | None = None) -> dict:
    """One frozen-threshold start (fz.frozen_setup), FROZEN_BINS bins, pokes on.
    ``a6``: the A6 settings of the run the thresholds came from (default: the
    proposed numbers); the thresholds are frozen either way."""
    engine = _engine(gain, {**SETTINGS[setting], **(_a6_over() if a6 is None else a6)})
    n = engine.geom.n_points
    theta = fz.frozen_setup(engine, stop_path, rhythm_path)
    ev = _events(n)
    act, pk = np.zeros(FROZEN_BINS, np.int64), np.zeros(FROZEN_BINS, np.int64)
    t = time.perf_counter()
    fz.advance_bins(engine, FROZEN_BINS, ev, act, pk, 0, CHUNK)
    assert np.array_equal(engine.theta_now, theta), "frozen thresholds moved"
    return {"setting": setting, "G": gain, "start": "silent" if rhythm_path is None else "rhythm",
            "thresholds_from": str(stop_path),
            "rhythm_state_from": None if rhythm_path is None else str(rhythm_path),
            "bins": FROZEN_BINS,
            **fz.frozen_summary(act, n, SMOOTH, RHYTHM_FRACTION),
            "mean_activity": float(act.mean()),
            "mean_resource_end": float(engine.tire_r.mean()) if engine.tire_on else None,
            "seconds": time.perf_counter() - t}


def _frozen_job(args):
    return frozen_start(*args)


def _write(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".partial")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)


def _28oct_frozen() -> list[dict]:
    return json.loads((REALSPEED / "summary.json").read_text())["frozen_threshold_starts"]


_COMPARED = ("share_of_bins_in_rhythm", "in_rhythm_last_500_bins", "first_bin_in_rhythm",
             "last_bin_in_rhythm", "mean_activity_by_record_block")


def control(pool) -> None:
    """Two 28 Oct frozen starts through the new code, B1 / B2 off: must match exactly."""
    path = OUT / "control_28oct.json"
    if path.is_file() and json.loads(path.read_text())["all_match"]:
        print("control: already passed", flush=True)
        return
    old = {(r["G"], r["thresholds_from_stop"], r["start"]): r for r in _28oct_frozen()}
    jobs = []
    for g, stop, start in CONTROL_JOBS:
        ref = old[(g, stop, start)]
        rhythm = REALSPEED / ref["rhythm_state_from"] if start == "rhythm" else None
        jobs.append(("none", g, REALSPEED / f"G{g}" / f"stop{stop}.npz", rhythm))
    new = pool.map(_frozen_job, jobs)
    if SMOKE:  # short runs: compare with the 28 Oct code itself at the same length
        rs = _rs()
        rs.FROZEN_BINS = FROZEN_BINS
        refs = [rs.frozen(g, stop, start, old[(g, stop, start)]["rhythm_state_from"])
                for g, stop, start in CONTROL_JOBS]
    else:
        refs = [old[j] for j in CONTROL_JOBS]
    rows = [{"job": list(j), "match": all(a[k] == b[k] for k in _COMPARED),
             "new": {k: a[k] for k in _COMPARED}, "28oct": {k: b[k] for k in _COMPARED}}
            for j, a, b in zip(CONTROL_JOBS, new, refs)]
    ok = all(r["match"] for r in rows)
    _write(path, {"all_match": ok, "rows": rows})
    if not ok:
        raise SystemExit("CONTROL FAILED: the new frozen-test code does not reproduce 28 Oct; "
                         f"nothing else was run. See {path}")
    print("control: passed (28 Oct reproduced exactly)", flush=True)


def refrozen(pool) -> None:
    """OQ-85 (1): the 28 Oct frozen test, every threshold set and start, with B1 + B2 on."""
    folder = OUT / "refrozen_28oct"
    jobs, paths = [], []
    for r in _28oct_frozen():
        path = folder / f"G{r['G']}_stop{r['thresholds_from_stop']}_{r['start']}.json"
        if path.is_file():
            continue
        rhythm = REALSPEED / r["rhythm_state_from"] if r["start"] == "rhythm" else None
        jobs.append(("B1B2", r["G"], REALSPEED / f"G{r['G']}" / f"stop{r['thresholds_from_stop']}.npz",
                     rhythm))
        paths.append(path)
    for path, res in zip(paths, pool.imap(_frozen_job, jobs)):
        _write(path, res)
        print(f"  refrozen {path.stem}: in rhythm {res['share_of_bins_in_rhythm']:.2f} "
              f"(last 500 bins {res['in_rhythm_last_500_bins']:.2f})", flush=True)
    print("refrozen: done", flush=True)


def _part3_folder(name: str, gain: float) -> Path:
    return OUT / f"a6_{name}_G{gain}"


def _part3_plan(engine):
    rs = _rs()
    bin_tu = engine.lines.dt * engine.lines.bin_steps
    total = int(round(2 * rs.TAU_THETA / bin_tu)) if not SMOKE else 400
    half = total // 2
    stops = [half + int(round(k * (total - half) / 5)) for k in range(1, 6)]
    states = list(range(half + STATE_EVERY, total, STATE_EVERY))
    return total, half, stops, states, bin_tu


def part3_run(name: str, gain: float) -> str:
    """OQ-86: one A6-on run at real speed to 2 tau_theta; resumable."""
    folder = _part3_folder(name, gain)
    if (folder / "run.npz").is_file():
        return f"{name}: already done"
    engine = _engine(gain, {**SETTINGS[name], **_a6_over()})
    total, half, stops, states, bin_tu = _part3_plan(engine)
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, total, stops=stops, state_marks=states,
                                      folder=folder, chunk=CHUNK, smooth=SMOOTH,
                                      fraction=RHYTHM_FRACTION, record_every=RECORD_EVERY,
                                      check_every=CHECK_EVERY)
    np.savez_compressed(folder / "run.npz", activity=act, poked=pk, record=rec,
                        theta=engine.theta_now, stops=np.array(stops), half=half, total=total,
                        bin_tu=bin_tu, seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(folder)
    return f"{name}: run done"


def _part3_run_job(args):
    return part3_run(*args)


def _part3_tail(name: str, gain: float, i: int) -> dict:
    folder = _part3_folder(name, gain)
    engine = _engine(gain, {**SETTINGS[name], **_a6_over()})
    meta = snapshot.load_snapshot(folder / f"stop{i}.npz", engine)
    engine.lam_step = 0.0  # pokes stop; A6 stays on, as on 28 Oct
    n = engine.geom.n_points
    ev = _events(n)
    tact = np.zeros(TAIL_BINS, np.int64)
    pts, bins = [], []
    _advance(engine, TAIL_BINS, ev, tact, None, 0, pts, bins)
    quiet = measure.network_quiet(np.concatenate(pts), np.concatenate(bins), TAIL_BINS, n,
                                  window=QUIET_WINDOW, max_fraction=QUIET_FRACTION)
    return {"stop": i, "bin": int(meta["meta"]["bin"]),
            "class": measure.classify_tail(quiet["onset_bins"], FAST_BINS),
            "onset": quiet["onset_bins"], "tail_events": int(tact.sum())}


def _rhythm_source(name: str, gain: float):
    """The rhythm start's wave state for Part 3's frozen test: the run's own last
    rhythm moment; else its last stop in rhythm; else the other Part 3 run's; else
    the 28 Oct run at the same G; else none (the rhythm start is skipped, and said)."""
    own = _part3_folder(name, gain)
    if (own / "rhythm_state.npz").is_file():
        return own / "rhythm_state.npz"
    d = np.load(own / "run.npz")
    in_r = [i + 1 for i, b in enumerate(d["stops"])
            if fz.in_rhythm(d["activity"], int(b), N0, SMOOTH, RHYTHM_FRACTION)]
    if in_r:
        return own / f"stop{in_r[-1]}.npz"
    for other in PART3:
        p = _part3_folder(other, gain) / "rhythm_state.npz"
        if other != name and p.is_file():
            return p
    old = [r["rhythm_state_from"] for r in _28oct_frozen() if r["G"] == gain and r["rhythm_state_from"]]
    return REALSPEED / old[0] if old else None


def _part3_job(job):
    kind, args = job
    return _part3_tail(*args) if kind == "tail" else frozen_start(*args)


def part3_after(pool) -> None:
    """For each Part 3 run: 5 undriven tails and the frozen test at its 5 stops."""
    jobs, paths = [], []
    for name in PART3:
        folder = _part3_folder(name, PART3_G)
        for i in range(1, 6):
            if not (folder / f"tail{i}.json").is_file():
                jobs.append(("tail", (name, PART3_G, i)))
                paths.append(folder / f"tail{i}.json")
        rhythm = _rhythm_source(name, PART3_G)
        for i in range(1, 6):
            for start, src in (("silent", None), ("rhythm", rhythm)):
                path = folder / f"frozen_stop{i}_{start}.json"
                if path.is_file():
                    continue
                if start == "rhythm" and src is None:
                    _write(path, {"start": "rhythm", "skipped": "no rhythm wave state found"})
                    continue
                jobs.append(("frozen", (name, PART3_G, folder / f"stop{i}.npz", src)))
                paths.append(path)
    for path, (kind, args), out in zip(paths, jobs, pool.imap(_part3_job, jobs)):
        _write(path, out)
        if kind == "tail":
            print(f"  {args[0]} tail {args[2]}: {out['class']}", flush=True)
        else:
            print(f"  {args[0]} {path.stem}: in rhythm {out['share_of_bins_in_rhythm']:.2f} "
                  f"(last 500 bins {out['in_rhythm_last_500_bins']:.2f})", flush=True)
    print("Part 3 tails and frozen tests: done", flush=True)


def _part3_result(name: str, gain: float) -> dict:
    rs = _rs()
    folder = _part3_folder(name, gain)
    d = np.load(folder / "run.npz")
    act, pk, total, half = d["activity"], d["poked"], int(d["total"]), int(d["half"])
    bin_tu = float(d["bin_tu"])
    n = N0
    rh = _rhythm_flags(act, n)
    settled = slice(half, total)
    flags = rh[settled].astype(np.int8)
    onsets = int(np.sum(np.diff(np.concatenate([[0], flags])) == 1))
    tails = [json.loads((folder / f"tail{i}.json").read_text()) for i in range(1, 6)]
    for t, b in zip(tails, d["stops"]):
        t["in_rhythm_at_stop"] = fz.in_rhythm(act, int(b), n, SMOOTH, RHYTHM_FRACTION)
    frozen = [json.loads((folder / f"frozen_stop{i}_{st}.json").read_text())
              for i in range(1, 6) for st in ("silent", "rhythm")]
    in_r, out_r = act[settled][rh[settled]], act[settled][~rh[settled]]
    return {"setting": name, "numbers": SETTINGS[name], "G": gain, "bins": total,
            "share_in_rhythm_settled": float(rh[settled].mean()),
            "rhythm_onsets_settled": onsets,
            "firings_per_bin_in_rhythm": float(in_r.mean()) if in_r.size else None,
            "firings_per_bin_in_silence": float(out_r.mean()) if out_r.size else None,
            "rate_over_target_settled": float(act[settled].sum() / (n * (total - half) * bin_tu) / rs.TARGET),
            "m_direct_settled": float(1 - pk[settled].sum() / max(act[settled].sum(), 1)),
            "share_in_rhythm_by_5000_bins": [float(rh[i:i + 5000].mean()) for i in range(0, total, 5000)],
            "mean_theta_over_G_by_record": [[float(b), float(m) / gain] for b, m in d["record"]],
            "tails": tails,
            "frozen": [{k: f.get(k) for k in ("start", "thresholds_from", "rhythm_state_from",
                                               "share_of_bins_in_rhythm", "in_rhythm_last_500_bins",
                                               "first_bin_in_rhythm", "last_bin_in_rhythm",
                                               "mean_activity", "skipped")} for f in frozen]}


def tonight_summary() -> dict:
    old = {(r["G"], r["thresholds_from_stop"], r["start"]): r for r in _28oct_frozen()}
    refro = []
    for key, r in sorted(old.items()):
        new = json.loads((OUT / "refrozen_28oct" / f"G{key[0]}_stop{key[1]}_{key[2]}.json").read_text())
        refro.append({"G": key[0], "stop": key[1], "start": key[2],
                      "28oct_share_in_rhythm": r["share_of_bins_in_rhythm"],
                      "28oct_last_500": r["in_rhythm_last_500_bins"],
                      "B1B2_share_in_rhythm": new["share_of_bins_in_rhythm"],
                      "B1B2_last_500": new["in_rhythm_last_500_bins"],
                      "B1B2_mean_activity": new["mean_activity"]})
    out = {"what": "Stage 2a, 29 Oct night: OQ-85 / OQ-86 (DEV ONLY; nothing counts; no number locked)",
           "commit": provenance.git_info(REPO).get("commit"),
           "control": json.loads((OUT / "control_28oct.json").read_text()),
           "refrozen_28oct_B1B2": refro,
           "part3": {name: _part3_result(name, PART3_G) for name in PART3}}
    _write(OUT / "tonight_summary.json", out)
    return out


def tonight() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    build_records()
    with mp.Pool(3) as pool:
        control(pool)
        refrozen(pool)
        print("Part 3 runs: starting (checkpoint every", CHECK_EVERY, "bins)", flush=True)
        for msg in pool.imap_unordered(_part3_run_job, [(nm, PART3_G) for nm in PART3]):
            print(" ", msg, round((time.perf_counter() - t) / 60, 1), "min", flush=True)
        part3_after(pool)
    out = tonight_summary()
    for name, r in out["part3"].items():
        print(f"{name}: share of time in rhythm (settled) {r['share_in_rhythm_settled']:.2f}, "
              f"rhythm onsets {r['rhythm_onsets_settled']}", flush=True)
    print("Tonight finished in", round((time.perf_counter() - t) / 3600, 2), "hours; results in",
          OUT / "tonight_summary.json", flush=True)


def a6_run(name: str, gain: float) -> None:
    """One A6-on run at real speed, resumable (no tails or frozen test)."""
    print(part3_run(name, gain), flush=True)


def main() -> None:
    cmd = sys.argv[1]
    if cmd == "records":
        build_records()
    elif cmd == "sweep":
        sweep(sys.argv[2:] or list(PHASE1))
    elif cmd == "a6":
        a6_run(sys.argv[2], float(sys.argv[3]))
    elif cmd == "summary":
        summary()
    elif cmd == "part1":  # everything of Part 1 (OQ-84); safe to stop and start again
        t = time.perf_counter()
        build_records()
        sweep(list(PHASE1))
        summary()
        print("Part 1 finished in", round((time.perf_counter() - t) / 3600, 2), "hours", flush=True)
    elif cmd == "tonight":  # 29 Oct night (OQ-85, OQ-86); safe to stop and start again
        tonight()


if __name__ == "__main__":
    main()
