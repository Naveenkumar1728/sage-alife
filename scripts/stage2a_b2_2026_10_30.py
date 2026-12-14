"""Stage 2a, 30 Oct night: B2 alone goes forward (STAGE2_SPEC.md §10; OQ-88, OQ-89). DEV ONLY.

Nothing here counts; no number is locked. N0 = 2,000, layout seed 0, G = 2.0, A6 at
its proposed numbers unless stated, B2 (tired threads) alone, B1 off.

One command, ``python scripts/stage2a_b2_2026_10_30.py night``, runs all of it on 3
worker processes. Every job writes its own output file and is skipped once that
file exists; the long A6 runs also checkpoint every 10,000 bins. So it can be
stopped at any time (Ctrl+C) and started again with the same command.

Order (STAGE2_SPEC.md §10: the OQ-89 runs finish first):

0. Checks; if any fails, everything stops.
   - One 28 Oct frozen start (G = 1.25, stop 4, rhythm start), B1 / B2 off. It must
     match the 28 Oct result exactly.
   - The 5 tails of the 29 Oct B2 run, re-run (A6 on, as on 29 Oct). Class, onset and
     firing count must match exactly. Per-point counts are kept for the group
     question.
1. OQ-89, all with B2 alone:
   a. Threshold ladder. At each of the 29 Oct B2 run's 5 stops: thresholds x 1.0,
      1.05, 1.1, 1.2 and 1.4, A6 frozen, pokes off, a 2,000-bin tail. If x 1.4 still
      holds at a stop, x 2.0 runs there, then x 2.8 if x 2.0 holds too.
   b. Replay of the 29 Oct B2 run from stop k to stop k + 1 (k = 1..4). It records
      who fired in the last 200 driven bins before stops 2..5, and checks the replay
      bit for bit against the saved run (firings per bin and the saved stop state).
      Stop 1 has no earlier snapshot, so it has no "who fired before" record.
   c. Part 3 again with A6 target 0.2 (dev only): one real-speed run (2 tau_theta),
      its 5 tails (A6 on) and its frozen test at the 5 stops. Who fired in the
      200 bins before each stop is recorded.
   The group question, for every tail with a "before" record: the share of tail
   firings from points that also fired in the last 100 driven bins, against new
   points (``stage2a_frozen.composition``).
2. OQ-88, B2 alone at x 0.5 and x 2 of each of its 2 numbers (4 variants):
   a. one A6 real-speed run per variant (target 0.4);
   b. the 28 Oct frozen re-test with B2 alone (15 threshold sets x 2 starts);
   c. per variant run: 5 tails and the frozen test at 5 stops;
   d. per variant: the Part 1 sweep (A6 off; coarse G plus one refinement round).
3. ``night_summary.json``.

Output: runs/stage2a_b2_2026-10-30/ (git-ignored).

Usage:
  python scripts/stage2a_b2_2026_10_30.py night      # all of it (resumable)
  python scripts/stage2a_b2_2026_10_30.py summary    # rebuild night_summary.json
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

SMOKE = os.environ.get("SAGE_B2_SMOKE") == "1"
if SMOKE:  # a test of this script only: tiny lengths, its own folders; never a result
    os.environ["SAGE_B1B2_SMOKE"] = "1"

import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
from sage import measure, provenance, snapshot  # noqa: E402

G, N0 = bb.PART3_G, bb.N0
OUT = REPO / "runs" / "stage2a_b2_2026-10-30"
SRC = bb.OUT / f"a6_B2_G{G}"  # the 29 Oct Part 3 run, B2 alone
LADDER, LADDER_MORE = (1.0, 1.05, 1.1, 1.2, 1.4), (2.0, 2.8)
PRE_BINS = 100  # "the last 100 driven bins" (OQ-89)
TARGET_LOW = 0.2
VARIANTS = ("B2_use_fraction_x0.5", "B2_use_fraction_x2",
            "B2_recovery_rest_periods_x0.5", "B2_recovery_rest_periods_x2")
CONTROL_28OCT = (1.25, 4, "rhythm")  # died at bin 309 on 28 Oct
WORKERS = 3
if SMOKE:
    OUT = REPO / "runs" / "stage2a_b2_smoke"
    SRC = OUT / "src_B2"  # a tiny stand-in for the 29 Oct run, made first
    PRE_BINS = 10


def a6(target: float | None = None) -> dict:
    over = bb._a6_over()
    return over if target is None else {**over, "homeostasis.target_rate": target}


RUNS = {"B2_target0.2": ("B2", TARGET_LOW), **{v: (v, None) for v in VARIANTS}}


def run_over(run: str) -> tuple[dict, str, dict]:
    setting, target = RUNS[run]
    return {**bb.SETTINGS[setting], **a6(target)}, setting, a6(target)


def run_folder(run: str) -> Path:
    return OUT / f"a6_{run}_G{G}"


SRC_OVER = {**bb.SETTINGS["B2"], **a6()}
GATE = (OUT / "control_28oct.json", OUT / "orig_tails" / "tail1.json")


def _write(path: Path, data) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".partial")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)


def _fx(f: float) -> str:
    return f"x{f:g}"


# ---------------------------------------------------------------- jobs (run in workers)

def a6_run_job(over: dict, folder) -> None:
    """One A6-on real-speed run to 2 tau_theta, resumable, with pre-stop counts."""
    folder = Path(folder)
    if (folder / "run.npz").is_file():
        return
    engine = bb._engine(G, over)
    total, half, stops, states, bin_tu = bb._part3_plan(engine)
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, total, stops=stops, state_marks=states,
                                      folder=folder, chunk=bb.CHUNK, smooth=bb.SMOOTH,
                                      fraction=bb.RHYTHM_FRACTION, record_every=bb.RECORD_EVERY,
                                      check_every=bb.CHECK_EVERY, pre_window=PRE_BINS)
    np.savez_compressed(folder / "run.npz", activity=act, poked=pk, record=rec,
                        theta=engine.theta_now, stops=np.array(stops), half=half, total=total,
                        bin_tu=bin_tu, target=over["homeostasis.target_rate"],
                        seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(folder)


def tail_job(over: dict, stop_path, out, factor: float = 1.0, freeze: bool = False,
             compare_with=None) -> None:
    """Pokes stop at a saved moment; 2,000-bin tail. ``factor`` scales every threshold;
    ``freeze`` sets A6's gain to 0 (thresholds fixed). Per-point counts per tail
    quarter go to ``out`` with .npz. ``compare_with``: a tail JSON that must match."""
    out = Path(out)
    engine = bb._engine(G, over)
    meta = snapshot.load_snapshot(stop_path, engine)
    if freeze:
        engine.homeo_gain = 0.0
    if factor != 1.0:
        engine.theta_now[:] *= factor
    theta0 = engine.theta_now.copy()
    engine.lam_step = 0.0
    n = engine.geom.n_points
    ev = bb._events(n)
    tact = np.zeros(bb.TAIL_BINS, np.int64)
    pts, bins = [], []
    t = time.perf_counter()
    bb._advance(engine, bb.TAIL_BINS, ev, tact, None, 0, pts, bins)
    p, b = np.concatenate(pts), np.concatenate(bins)
    quiet = measure.network_quiet(p, b, bb.TAIL_BINS, n, window=bb.QUIET_WINDOW,
                                  max_fraction=bb.QUIET_FRACTION)
    if freeze and not np.array_equal(engine.theta_now, theta0):
        raise RuntimeError(f"frozen thresholds moved in {out}")
    q = np.minimum(b * 4 // bb.TAIL_BINS, 3)
    counts = np.zeros((4, n), np.int64)
    np.add.at(counts, (q, p), 1)
    res = {"stop_file": str(stop_path), "bin": int(meta["meta"]["bin"]), "factor": factor,
           "a6_frozen": freeze, "class": measure.classify_tail(quiet["onset_bins"], bb.FAST_BINS),
           "onset": quiet["onset_bins"], "tail_events": int(tact.sum()),
           "mean_per_bin": float(tact.mean()),
           "mean_per_bin_by_quarter": [float(x.mean()) for x in np.array_split(tact, 4)],
           "seconds": time.perf_counter() - t}
    if compare_with is not None:
        old = json.loads(Path(compare_with).read_text())
        res["matches"] = {k: res[k] == old[k] for k in ("class", "onset", "tail_events")}
        if not all(res["matches"].values()):
            _write(out.with_name(out.stem + "_MISMATCH.json"), {"new": res, "old": old})
            raise RuntimeError(f"CHECK FAILED: the re-run tail {out.name} does not match {compare_with}; "
                               "everything stopped.")
    fz._write_atomic(out.with_suffix(".npz"), counts=counts)
    _write(out, res)


def replay_job(k: int, out) -> None:
    """Re-run the source run from stop k to stop k + 1, recording per-point counts in
    the 2 x PRE_BINS bins before stop k + 1, and check it bit for bit."""
    d = np.load(SRC / "run.npz")
    stops = [int(x) for x in d["stops"]]
    s0, s1 = stops[k - 1], stops[k]
    if s1 - s0 < 2 * PRE_BINS:
        raise ValueError("stops closer than 2 x PRE_BINS")
    engine = bb._engine(G, SRC_OVER)
    snapshot.load_snapshot(SRC / f"stop{k}.npz", engine)
    n = engine.geom.n_points
    ev = fz.events(n, bb.CHUNK)
    act, pk = np.zeros(s1 - s0, np.int64), np.zeros(s1 - s0, np.int64)
    lo, mid = s1 - s0 - 2 * PRE_BINS, s1 - s0 - PRE_BINS
    a, b = np.zeros(n, np.int64), np.zeros(n, np.int64)
    t = time.perf_counter()
    fz.advance_bins(engine, lo, ev, act, pk, 0, bb.CHUNK)
    fz.advance_bins(engine, PRE_BINS, ev, act, pk, lo, bb.CHUNK, counts=a)
    fz.advance_bins(engine, PRE_BINS, ev, act, pk, mid, bb.CHUNK, counts=b)
    with np.load(SRC / f"stop{k + 1}.npz") as z:
        same = {"activity": np.array_equal(act, d["activity"][s0:s1]),
                "poked": np.array_equal(pk, d["poked"][s0:s1]),
                "buf": np.array_equal(engine.lines.buf.view(np.uint64), z["buf"].view(np.uint64)),
                "line_pos": np.array_equal(engine.lines.line_pos, z["line_pos"]),
                "rest": np.array_equal(engine.rest, z["rest"]),
                "rng_state": np.array_equal(engine.rng_state, z["rng_state"]),
                "theta_now": np.array_equal(engine.theta_now.view(np.uint64), z["theta_now"].view(np.uint64)),
                "homeo_rate": np.array_equal(engine.homeo_rate, z["homeo_rate"]),
                "tire_r": np.array_equal(engine.tire_r, z["tire_r"])}
    if not all(same.values()):
        _write(Path(out).with_suffix(".MISMATCH.json"), same)
        raise RuntimeError(f"CHECK FAILED: replay from stop {k} does not match the saved run "
                           f"({[x for x, v in same.items() if not v]}); everything stopped.")
    fz._write_atomic(Path(out), counts=np.stack([a, b]), bin=np.int64(s1), window=np.int64(PRE_BINS),
                     seconds=np.float64(time.perf_counter() - t))


def frozen_job(setting: str, gain: float, a6_over: dict, stop_path, rhythm_path, out) -> None:
    _write(out, bb.frozen_start(setting, gain, stop_path, rhythm_path, a6=a6_over))


def control_job(out) -> None:
    g, stop, start = CONTROL_28OCT
    old = {(r["G"], r["thresholds_from_stop"], r["start"]): r for r in bb._28oct_frozen()}
    ref = old[(g, stop, start)]
    new = bb.frozen_start("none", g, bb.REALSPEED / f"G{g}" / f"stop{stop}.npz",
                          bb.REALSPEED / ref["rhythm_state_from"])
    if SMOKE:  # short run: compare with the 28 Oct code itself at the same length
        rs = bb._rs()
        rs.FROZEN_BINS = bb.FROZEN_BINS
        ref = rs.frozen(g, stop, start, ref["rhythm_state_from"])
    row = {"job": list(CONTROL_28OCT), "match": all(new[k] == ref[k] for k in bb._COMPARED),
           "new": {k: new[k] for k in bb._COMPARED}, "28oct": {k: ref[k] for k in bb._COMPARED}}
    if not row["match"]:
        _write(Path(out).with_name("control_28oct_MISMATCH.json"), row)
        raise RuntimeError("CHECK FAILED: the 28 Oct frozen start is not reproduced; everything stopped.")
    _write(out, row)


def sweep_job(name: str, gain: float, out) -> None:
    _write(out, {"setting": name, "numbers": bb.SETTINGS[name], "G": gain,
                 "pair": bb._pair((name, gain))})


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


# ---------------------------------------------------------------- the plan

def _rhythm_source(folder: Path):
    """The rhythm start's waves for a run's frozen test: its own last rhythm moment,
    else its last stop in rhythm, else the 29 Oct B2 run's last rhythm moment."""
    if (folder / "rhythm_state.npz").is_file():
        return folder / "rhythm_state.npz"
    d = np.load(folder / "run.npz")
    in_r = [i + 1 for i, b in enumerate(d["stops"])
            if fz.in_rhythm(d["activity"], int(b), N0, bb.SMOOTH, bb.RHYTHM_FRACTION)]
    if in_r:
        return folder / f"stop{in_r[-1]}.npz"
    return SRC / "rhythm_state.npz" if (SRC / "rhythm_state.npz").is_file() else None


def _sweep_files(v: str) -> dict[float, Path]:
    folder = OUT / "sweeps" / v
    return {float(p.stem[1:]): p for p in folder.glob("G*.json")} if folder.is_dir() else {}


def plan() -> list[fz.Job]:
    jobs: list[fz.Job] = []

    def add(key, tier, order, fn, args, out, deps=(), long=False):
        if not Path(out).is_file():
            jobs.append(fz.Job(key, tier, order, fn, args, Path(out), tuple(deps), long))

    def after_run(tier, folder, over, setting, a6_over, tail_order, frozen_order, tag):
        """5 tails (A6 on) and the frozen test at 5 stops of a finished run."""
        done = folder / "run.npz"
        for i in range(1, 6):
            add(f"{tag} tail {i}", tier, tail_order, "tail_job",
                (over, folder / f"stop{i}.npz", folder / f"tail{i}.json"), folder / f"tail{i}.json",
                deps=GATE + (done,))
        rhythm = _rhythm_source(folder) if done.is_file() else None
        for i in range(1, 6):
            for start in ("silent", "rhythm"):
                out = folder / f"frozen_stop{i}_{start}.json"
                if start == "rhythm" and done.is_file() and rhythm is None:
                    if not out.is_file():
                        _write(out, {"start": "rhythm", "skipped": "no rhythm wave state found"})
                    continue
                add(f"{tag} frozen {i} {start}", tier, frozen_order, "frozen_job",
                    (setting, G, a6_over, folder / f"stop{i}.npz",
                     None if start == "silent" else rhythm, out), out, deps=GATE + (done,))

    # -1: smoke only, a tiny stand-in for the 29 Oct B2 run
    if SMOKE:
        add("smoke source run", -1, 0, "a6_run_job", (SRC_OVER, SRC), SRC / "run.npz", long=True)
        for i in range(1, 6):
            add(f"smoke source tail {i}", -1, 1, "tail_job",
                (SRC_OVER, SRC / f"stop{i}.npz", SRC / f"tail{i}.json"), SRC / f"tail{i}.json",
                deps=(SRC / "run.npz",))
    src_ready = tuple(SRC / f"tail{i}.json" for i in range(1, 6)) + (SRC / "run.npz",)

    # 0: checks
    add("check: 28 Oct frozen start", 0, 0, "control_job", (OUT / "control_28oct.json",),
        OUT / "control_28oct.json")
    for i in range(1, 6):
        out = OUT / "orig_tails" / f"tail{i}.json"
        add(f"check: 29 Oct B2 tail {i}", 0, i, "tail_job",
            (SRC_OVER, SRC / f"stop{i}.npz", out, 1.0, False, SRC / f"tail{i}.json"), out,
            deps=src_ready)

    # 1: OQ-89
    low = "B2_target0.2"
    over, setting, a6_low = run_over(low)
    add("OQ-89 run, target 0.2", 1, 0, "a6_run_job", (over, run_folder(low)),
        run_folder(low) / "run.npz", deps=GATE, long=True)
    for k in range(1, 5):
        out = OUT / "replay" / f"pre_stop{k + 1}.npz"
        add(f"OQ-89 replay to stop {k + 1}", 1, 1, "replay_job", (k, out), out, deps=GATE)
    for i in range(1, 6):
        factors = list(LADDER)
        for f in LADDER_MORE:  # "until one stops holding"
            prev = OUT / "ladder" / f"stop{i}_{_fx(factors[-1])}.json"
            if prev.is_file() and json.loads(prev.read_text())["class"] == "holds":
                factors.append(f)
            else:
                break
        for f in factors:
            out = OUT / "ladder" / f"stop{i}_{_fx(f)}.json"
            add(f"OQ-89 ladder stop {i} {_fx(f)}", 1, 2, "tail_job",
                (SRC_OVER, SRC / f"stop{i}.npz", out, f, True), out, deps=GATE)
    after_run(1, run_folder(low), over, setting, a6_low, 3, 4, "OQ-89 target 0.2")

    # 2: OQ-88
    for v in VARIANTS:
        over, setting, a6_v = run_over(v)
        add(f"OQ-88 run {v}", 2, 0, "a6_run_job", (over, run_folder(v)),
            run_folder(v) / "run.npz", deps=GATE, long=True)
    for r in bb._28oct_frozen():
        out = OUT / "refrozen_28oct_B2" / f"G{r['G']}_stop{r['thresholds_from_stop']}_{r['start']}.json"
        rhythm = bb.REALSPEED / r["rhythm_state_from"] if r["start"] == "rhythm" else None
        add(f"OQ-88 28 Oct re-test {out.stem}", 2, 1, "frozen_job",
            ("B2", r["G"], a6(), bb.REALSPEED / f"G{r['G']}" / f"stop{r['thresholds_from_stop']}.npz",
             rhythm, out), out, deps=GATE)
    for v in VARIANTS:
        over, setting, a6_v = run_over(v)
        after_run(2, run_folder(v), over, setting, a6_v, 2, 4, f"OQ-88 {v}")
        have = _sweep_files(v)
        todo = [g for g in bb.COARSE_G if g not in have]
        if not todo:
            todo = bb._refined({g: json.loads(p.read_text())["pair"] for g, p in have.items()})
        for g in todo:
            out = OUT / "sweeps" / v / f"G{g}.json"
            add(f"OQ-88 sweep {v} G={g}", 2, 3, "sweep_job", (v, g, out), out, deps=GATE)
    return jobs


# ---------------------------------------------------------------- summary

def _load(path: Path):
    return json.loads(Path(path).read_text()) if Path(path).is_file() else None


def _tail_counts(json_path: Path):
    p = Path(json_path).with_suffix(".npz")
    return np.load(p)["counts"] if p.is_file() else None


def _composition(pre, json_path):
    tail = _tail_counts(json_path)
    return None if pre is None or tail is None else fz.composition(pre, tail)


def _replay_pre(i: int):
    p = OUT / "replay" / f"pre_stop{i}.npz"
    return np.load(p)["counts"] if p.is_file() else None


def run_result(run: str) -> dict | None:
    folder = run_folder(run)
    if not (folder / "run.npz").is_file():
        return None
    over, setting, a6_over = run_over(run)
    target = a6_over["homeostasis.target_rate"]
    d = np.load(folder / "run.npz")
    act, pk, total, half = d["activity"], d["poked"], int(d["total"]), int(d["half"])
    bin_tu = float(d["bin_tu"])
    rh = bb._rhythm_flags(act, N0)
    st = slice(half, total)
    a = act[st].astype(float)
    m1000 = a[:a.size // 1000 * 1000].reshape(-1, 1000).mean(axis=1) if a.size >= 1000 else a
    m100 = a[:a.size // 100 * 100].reshape(-1, 100).mean(axis=1) if a.size >= 100 else a
    blocks = [float(rh[i:i + 5000].mean()) for i in range(0, total, 5000)]
    settle = next((i * 5000 for i, x in enumerate(blocks) if x >= 0.9), None)
    pre = np.load(folder / "pre_stop_counts.npz")["counts"]
    with np.load(folder / "stop5.npz") as z:
        hits, rate, theta = z["homeo_hits"], z["homeo_rate"] / target, z["theta_now"]
    tails = []
    for i in range(1, 6):
        t = _load(folder / f"tail{i}.json")
        if t is not None:
            t = {k: t[k] for k in ("bin", "class", "onset", "tail_events", "mean_per_bin",
                                   "mean_per_bin_by_quarter")}
            t["in_rhythm_at_stop"] = fz.in_rhythm(act, int(d["stops"][i - 1]), N0, bb.SMOOTH,
                                                  bb.RHYTHM_FRACTION)
            t["composition"] = _composition(pre[i - 1], folder / f"tail{i}.json")
        tails.append(t)
    frozen = []
    for i in range(1, 6):
        for start in ("silent", "rhythm"):
            f = _load(folder / f"frozen_stop{i}_{start}.json")
            frozen.append(None if f is None else
                          {"stop": i, **{k: f.get(k) for k in ("start", "rhythm_state_from",
                                                               "share_of_bins_in_rhythm",
                                                               "in_rhythm_last_500_bins",
                                                               "first_bin_in_rhythm", "mean_activity",
                                                               "skipped")}})
    return {"run": run, "setting": setting, "numbers": bb.SETTINGS[setting], "target": target,
            "G": G, "bins": total,
            "mean_firings_per_bin_settled": float(a.mean()),
            "cv_of_100_bin_means": float(m100.std() / m100.mean()) if m100.mean() else None,
            "cv_of_1000_bin_means": float(m1000.std() / m1000.mean()) if m1000.mean() else None,
            "range_of_100_bin_means": [float(m100.min()), float(m100.max())],
            "share_in_rhythm_settled": float(rh[st].mean()),
            "rate_over_target_settled": float(act[st].sum() / (N0 * (total - half) * bin_tu) / target),
            "m_direct_settled": float(1 - pk[st].sum() / max(act[st].sum(), 1)),
            "first_5000_block_at_least_90pct_in_rhythm": settle,
            "share_in_rhythm_by_5000_bins": blocks,
            "mean_theta_over_G_end": float(theta.mean() / G),
            "theta_over_G_drift_last_10000_bins":
                [[float(b), float(m) / G] for b, m in d["record"] if b >= total - 10_000],
            "points_at_floor_end": int((theta <= a6_over["homeostasis.floor"] * (1 + 1e-12)).sum()),
            "points_ever_at_floor": int((hits[:, 0] > 0).sum()),
            "points_ever_at_ceiling": int((hits[:, 1] > 0).sum()),
            "per_point_rate_over_target_q05_q50_q95": [float(x) for x in np.percentile(rate, [5, 50, 95])],
            "points_within_10pct_of_target": float((abs(rate - 1) < 0.1).mean()),
            "tails": tails, "frozen": frozen}


def _sweep_summary(v: str) -> dict:
    rows = []
    for g, p in sorted(_sweep_files(v).items()):
        s, r = json.loads(p.read_text())["pair"]
        rows.append({"G": g, "silent": [s["end_state"], round(s["end_mean_activity"], 1), s["tail_class"]],
                     "rhythm": [r["end_state"], round(r["end_mean_activity"], 1), r["tail_class"]],
                     "two_stable_states": s["end_state"] == "silence" and r["end_state"] == "rhythm",
                     "m_direct": [s["m_direct"], r["m_direct"]]})
    return {"setting": v, "numbers": bb.SETTINGS[v], "rows": rows,
            "G_with_two_stable_states": [x["G"] for x in rows if x["two_stable_states"]],
            "G_with_slow_fade": [x["G"] for x in rows if "slow_fade" in (x["silent"][2], x["rhythm"][2])]}


def night_summary() -> dict:
    ladder = {}
    for i in range(1, 6):
        rows = {}
        for f in LADDER + LADDER_MORE:
            t = _load(OUT / "ladder" / f"stop{i}_{_fx(f)}.json")
            if t is not None:
                rows[_fx(f)] = {"class": t["class"], "onset": t["onset"], "mean_per_bin": t["mean_per_bin"],
                                "mean_per_bin_by_quarter": t["mean_per_bin_by_quarter"],
                                "composition": _composition(_replay_pre(i), OUT / "ladder" / f"stop{i}_{_fx(f)}.json")}
        first = next((k for k, r in rows.items() if r["class"] != "holds"), None)
        ladder[f"stop{i}"] = {"first_factor_not_holding": first, "factors": rows}
    orig = []
    for i in range(1, 6):
        t = _load(OUT / "orig_tails" / f"tail{i}.json")
        orig.append(None if t is None else
                    {"stop": i, "class": t["class"], "tail_events": t["tail_events"],
                     "matches_29oct": t.get("matches"),
                     "mean_per_bin_by_quarter": t["mean_per_bin_by_quarter"],
                     "composition": _composition(_replay_pre(i), OUT / "orig_tails" / f"tail{i}.json")})
    replay = {f"stop{k}": (OUT / "replay" / f"pre_stop{k}.npz").is_file() for k in range(2, 6)}
    old = {(r["G"], r["thresholds_from_stop"], r["start"]): r for r in bb._28oct_frozen()}
    refro = []
    for key, r in sorted(old.items()):
        new = _load(OUT / "refrozen_28oct_B2" / f"G{key[0]}_stop{key[1]}_{key[2]}.json")
        refro.append({"G": key[0], "stop": key[1], "start": key[2],
                      "28oct_share_in_rhythm": r["share_of_bins_in_rhythm"],
                      "28oct_last_500": r["in_rhythm_last_500_bins"],
                      "B2_share_in_rhythm": None if new is None else new["share_of_bins_in_rhythm"],
                      "B2_last_500": None if new is None else new["in_rhythm_last_500_bins"],
                      "B2_mean_activity": None if new is None else new["mean_activity"]})
    out = {"what": "Stage 2a, 30 Oct night: OQ-88 / OQ-89, B2 alone (DEV ONLY; nothing counts; no number locked)",
           "commit": provenance.git_info(REPO).get("commit"),
           "checks": {"control_28oct": _load(OUT / "control_28oct.json"),
                      "29oct_tails_rerun": orig, "replay_bitwise_to_stops": replay},
           "oq89": {"ladder_29oct_B2_stops": ladder, "target_0.2": run_result("B2_target0.2")},
           "oq88": {"refrozen_28oct_B2": refro,
                    "variant_runs": {v: run_result(v) for v in VARIANTS},
                    "sweeps": {v: _sweep_summary(v) for v in VARIANTS}}}
    _write(OUT / "night_summary.json", out)
    return out


def night() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    left = plan()
    print(f"30 Oct night: {len(left)} jobs left now (more appear as results arrive). "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    out = night_summary()
    lad = out["oq89"]["ladder_29oct_B2_stops"]
    print("ladder, first factor not holding per stop:",
          {k: v["first_factor_not_holding"] for k, v in lad.items()}, flush=True)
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
