# Stage 3: in development, no results claimed.
"""Stage 3 learning dev check (the author, 19 Nov 2026, later). **Dev only, never counts.**

Learning on vs off (twins: same layout, same start, same world seed), with the bigger tank
(start and refill to 3 food units, decided 19 Nov), on dev layouts 101-103 only. The learning
rule (path valence, STAGE3_SPEC_DRAFT.md §3.30) uses the recommended option for every number
(dev values, not decided). Nothing here is tuned to pass any test.

Steps:
  python scripts/stage3_learning_dev_2026_11_19.py prepare <19 Nov dev-lives folder>   # copy the settled states
  python scripts/stage3_learning_dev_2026_11_19.py topup     # 200 settle windows under the 19 Nov move rule
  python scripts/stage3_learning_dev_2026_11_19.py run       # the twin lives (Ctrl+C is safe; resumes)
  python scripts/stage3_learning_dev_2026_11_19.py status
  python scripts/stage3_learning_dev_2026_11_19.py report

Dev shortcuts, stated:
* Start: the 18 Nov settled state (2.5 tau_theta under the old move rule) plus a top-up of
  TOPUP_WINDOWS settle windows (energy held, food on, learning off) under the 19 Nov move rule.
  A counted life would be settled 2.5 tau_theta under the locked rules.
* The resting drain (the signal's starting average, decided 19 Nov: moves included) is the
  firing cost x firings per window + the move cost x moves per window over the top-up.
* Each thread's own starting average is its 30-window running average of strikes at the end
  of the top-up (started at 1; after 200 windows that start weighs (29/30)^200, about 0.1%).
* Firing cost per firing: as in the 19 Nov dev lives (the settled firing alone would use 1
  food unit in 100 windows). Move cost 0.02, food 1. No energy cap above the set-point (open).
* Point death in the final stretch (bottom 20%, decided 19 Nov) is not built: how fast and
  which points die is still open. Firing cost is scaled by all / living points, so the spend
  would not change.
Runs from its own pinned copy; refuses a dirty tree or a changed commit. Output:
runs/stage3_learning_dev/ (git-ignored).
"""

from __future__ import annotations

import hashlib
import json
import multiprocessing as mp
import shutil
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from sage import config, provenance, snapshot  # noqa: E402
from sage import stage3 as s3  # noqa: E402

LAYOUTS = (101, 102, 103)
PAIRS = 2                      # twin pairs per layout (learning on, learning off)
CAP_WINDOWS = 270              # dev life cap: keeps the whole check under 2 h (12 lives x 270 windows x 6.4 s / 3 workers)
TOPUP_WINDOWS = 200            # settle windows under the 19 Nov move rule
COST_UNIT = 1.0                # the firing cost: the settled firing alone uses this many food units ...
COST_WINDOWS = 100             # ... in this many windows (as in the 19 Nov dev lives)
TOPUP_SEED = 50                # world seed = layout * 1000 + TOPUP_SEED
WORLD_SEED_BASE = 200          # world seed = layout * 1000 + 200 + pair (the same for both twins)
WORKERS = 3
LABEL = "Stage 3 learning dev check, never counts"
OUT = REPO / "runs" / "stage3_learning_dev"
GUARD = OUT / "commit.json"
SETTLED = OUT / "settled"
CONDITIONS = ("on", "off")


def life_dir(seed: int, pair: int, cond: str) -> Path:
    return OUT / f"layout{seed}" / f"pair{pair:02d}_{cond}"


def topup_dir(seed: int) -> Path:
    return OUT / f"layout{seed}" / "topup"


def setup():
    cfg = s3.stage3_config(config.load(REPO / "configs" / "baseline.toml"))
    return cfg, s3.get_reference(OUT, cfg)


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def prepare(src: Path) -> None:
    """Copy each layout's 18 Nov settled state (as copied into the 19 Nov dev-lives folder)."""
    src = Path(src)
    record = {"source": str(src), "files": {}}
    for seed in LAYOUTS:
        dst = SETTLED / f"layout{seed}"
        dst.mkdir(parents=True, exist_ok=True)
        for name in ("settled.npz", "series.npz", "summary.json", "config.json"):
            shutil.copy2(src / "settled" / f"layout{seed}" / name, dst / name)
            record["files"][f"layout{seed}/{name}"] = _sha(dst / name)
    ref = src / s3.REFERENCE_FILE.format(n0=s3.N0)
    shutil.copy2(ref, OUT / ref.name)
    (SETTLED / "source.json").write_text(json.dumps(record, indent=1))
    print(f"copied the settled states of layouts {LAYOUTS} from {src}")


def firing_cost(seed: int) -> float:
    d = SETTLED / f"layout{seed}"
    W = json.loads((d / "summary.json").read_text())["window_bins"]
    with np.load(d / "series.npz") as z:
        per_bin = z["region_counts"].sum(1)
    per_window = float(per_bin[-200 * W:].sum() / 200)
    return COST_UNIT / (per_window * COST_WINDOWS)


def guard() -> dict:
    info = provenance.git_info(REPO)
    if not info["complete"] or info["dirty"]:
        raise SystemExit(f"refusing to run: the tree is not clean ({'; '.join(info['notes'])})")
    OUT.mkdir(parents=True, exist_ok=True)
    if GUARD.is_file():
        old = json.loads(GUARD.read_text())["commit"]
        if old != info["commit"]:
            raise SystemExit(f"refusing to resume under different code ({info['commit']} vs {old})")
    else:
        GUARD.write_text(json.dumps({"commit": info["commit"]}))
    return info


def run_topup(seed: int) -> str:
    f = topup_dir(seed)
    if (f / "summary.json").is_file():
        return f"{seed} top-up already done"
    cfg, ref = setup()
    engine = s3.build_engine(cfg, ref, seed)
    snapshot.load_snapshot(SETTLED / f"layout{seed}" / "settled.npz", engine)
    params = s3.WorldParams(mode="life", window_bins=s3.window_bins(engine), energy_counted=False)
    world = s3.World(engine, params, seed=seed * 1000 + TOPUP_SEED)
    learner = s3.Learner(engine, s3.LearnParams(enabled=False), np.ones(engine.geom.n_threads))
    f.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    ser = s3.drive(engine, world, TOPUP_WINDOWS, f, label=f"{seed}_topup", learner=learner,
                   on_checkpoint=lambda w: (f / "status.json").write_text(json.dumps({"windows_done": w})))
    snapshot.save_snapshot(f / "start.npz", engine, {"layout": seed, "label": LABEL, "topup_windows": TOPUP_WINDOWS})
    np.savez(f / "start_avg.npz", avg=learner.avg)
    s3.save_series(f / "series.npz", ser)
    win = ser["window"]
    mv = win[:, s3.WINDOW_FIELDS.index("move")]
    cost = firing_cost(seed)
    firings_pw = float(ser["region_counts"].sum() / TOPUP_WINDOWS)
    moves_pw = float(np.mean(mv != s3.STILL))
    summ = {"layout": seed, "topup_windows": TOPUP_WINDOWS, "window_bins": params.window_bins,
            "bin_tu": s3.bin_tu(engine), "firing_cost": cost, "firings_per_window": firings_pw,
            "moves_per_window": moves_pw, "resting_drain_firing": cost * firings_pw,
            "resting_drain_moves": s3.MOVE_COST * moves_pw,
            "resting_drain_per_window": cost * firings_pw + s3.MOVE_COST * moves_pw,
            "thread_avg_mean": float(learner.avg.mean()), "thread_avg_min": float(learner.avg.min()),
            "seconds": time.perf_counter() - t0, "provenance": provenance.collect(REPO)}
    (f / "summary.json").write_text(json.dumps(summ, indent=1, default=str))
    s3.clear_progress(f)
    return f"{seed} top-up done: {summ['seconds'] / 60:.1f} min, drain {summ['resting_drain_per_window']:.4f}/window"


def run_life(seed: int, pair: int, cond: str) -> str:
    f = life_dir(seed, pair, cond)
    if (f / "summary.json").is_file():
        return f"{seed} pair {pair} {cond} already done"
    cfg, ref = setup()
    top = json.loads((topup_dir(seed) / "summary.json").read_text())
    engine = s3.build_engine(cfg, ref, seed)
    snapshot.load_snapshot(topup_dir(seed) / "start.npz", engine)                  # a fresh copy
    with np.load(topup_dir(seed) / "start_avg.npz") as z:
        start_avg = z["avg"].copy()
    lp = s3.LearnParams(enabled=(cond == "on"))
    learner = s3.Learner(engine, lp, start_avg)
    params = s3.WorldParams(mode="life", window_bins=s3.window_bins(engine), energy_counted=True,
                            firing_cost=top["firing_cost"], signal_start=-top["resting_drain_per_window"])
    wseed = seed * 1000 + WORLD_SEED_BASE + pair
    world = s3.World(engine, params, seed=wseed)
    f.mkdir(parents=True, exist_ok=True)
    commit = json.loads(GUARD.read_text())["commit"]
    run_id = f"stage3_learndev_L{seed}_p{pair:02d}_{cond}"
    if not (f / s3.LAYOUT_FILE).is_file():
        (f / s3.LAYOUT_FILE).write_text(json.dumps(s3.layout_payload(engine), separators=(",", ":")))
    (f / "config.json").write_text(json.dumps({"label": LABEL, "run_id": run_id, "layout": seed, "pair": pair,
                                               "learning": cond, "learn_params": lp.__dict__, "world_seed": wseed,
                                               "params": params.__dict__, "topup": top, "cap_windows": CAP_WINDOWS,
                                               "setpoint": s3.SETPOINT, "reference": ref, "resolved_config": cfg,
                                               "provenance": provenance.collect(REPO)}, indent=1, default=str))
    header = {"run": run_id, "commit": commit, "counts": False, "label": LABEL, "layout": seed, "life": pair,
              "learning": cond, "world_seed": wseed, "bin_tu": s3.bin_tu(engine), "window_bins": params.window_bins,
              "setpoint": s3.SETPOINT, "death_level": s3.DEATH_LEVEL, "hunger_cap": s3.HUNGER_CAP,
              "food_value": s3.FOOD_VALUE, "food_distance": s3.FOOD_DISTANCE, "time_limit": s3.TIME_LIMIT_WINDOWS,
              "smell_max": s3.SMELL_MAX, "cap_windows": CAP_WINDOWS, "n_points": engine.geom.n_points,
              "region_names": list(engine.geom.region_names)}
    frames = s3.FrameWriter(f / s3.FRAMES_FILE, header)
    t0 = time.perf_counter()
    ser = s3.drive(engine, world, CAP_WINDOWS, f, label=run_id, frames=frames, learner=learner,
                   on_checkpoint=lambda w: (f / "status.json").write_text(json.dumps({"windows_done": w})))
    s3.save_series(f / "series.npz", ser)
    np.savez(f / "learning_end.npz", **learner.state())
    win = ser["window"]
    F = {k: i for i, k in enumerate(s3.WINDOW_FIELDS)}
    ev = win[:, F["event"]]
    mv = win[:, F["move"]]
    summ = {"run_id": run_id, "layout": seed, "pair": pair, "learning": cond, "died": bool(world.s.dead),
            "lived_windows": int(win.shape[0]), "lived_bins": int(ser["lived_bins"]),
            "foods_appeared": int((ev == s3.EV_SPAWN).sum()), "meals": int((ev == s3.EV_EAT).sum()),
            "vanished": int((ev == s3.EV_VANISH).sum()), "moves_left": int((mv == s3.LEFT).sum()),
            "moves_right": int((mv == s3.RIGHT).sum()), "ties": int(((mv == s3.STILL) & (ev != s3.EV_DEATH)).sum()),
            "firings": int(ser["region_counts"].sum()), "strength_end_mean": float(engine.thread_gain.mean()),
            "strength_end_sd": float(engine.thread_gain.std()),
            "at_min_end": int((engine.thread_gain <= lp.strength_min).sum()),
            "at_max_end": int((engine.thread_gain >= lp.strength_max).sum()),
            "seconds": time.perf_counter() - t0}
    (f / "summary.json").write_text(json.dumps(summ, indent=1))
    (f / "status.json").write_text(json.dumps({"windows_done": int(win.shape[0]), "done": True}))
    s3.clear_progress(f)
    return (f"{seed} pair {pair} {cond}: {'died' if world.s.dead else 'cap'} after {win.shape[0]} windows, "
            f"{summ['meals']} meals")


def _job(a):
    return run_topup(a[0]) if a[1] == "topup" else run_life(*a)


def _pool(jobs):
    ctx = mp.get_context("spawn")
    with ctx.Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, jobs):
            print(time.strftime("%H:%M:%S"), msg, flush=True)


def topup() -> None:
    guard()
    if not (SETTLED / "source.json").is_file():
        raise SystemExit("no settled states: run 'prepare <19 Nov dev-lives folder>' first")
    setup()
    _pool([(s, "topup") for s in LAYOUTS])


def run() -> None:
    guard()
    for s in LAYOUTS:
        if not (topup_dir(s) / "summary.json").is_file():
            raise SystemExit("run 'topup' first")
    setup()
    _pool([(s, p, c) for p in range(PAIRS) for s in LAYOUTS for c in CONDITIONS])
    print("all learning dev lives done; next: python scripts/stage3_learning_dev_2026_11_19.py report")


def status() -> None:
    done = 0
    for s in LAYOUTS:
        t = topup_dir(s)
        if (t / "summary.json").is_file():
            print(f"layout {s} top-up: done")
        elif (t / "status.json").is_file():
            print(f"layout {s} top-up: {json.loads((t / 'status.json').read_text())['windows_done']} windows")
        for p in range(PAIRS):
            for c in CONDITIONS:
                f = life_dir(s, p, c)
                if (f / "summary.json").is_file():
                    done += 1
                    m = json.loads((f / "summary.json").read_text())
                    print(f"layout {s} pair {p} {c}: {'died' if m['died'] else 'cap'} at window "
                          f"{m['lived_windows']}, {m['meals']} meals")
                elif (f / "status.json").is_file():
                    print(f"layout {s} pair {p} {c}: running, "
                          f"{json.loads((f / 'status.json').read_text())['windows_done']} windows")
    print(f"{done} of {len(LAYOUTS) * PAIRS * len(CONDITIONS)} lives done")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "prepare":
        prepare(Path(sys.argv[2]))
    elif cmd == "topup":
        topup()
    elif cmd == "run":
        run()
    elif cmd == "status":
        status()
    elif cmd == "report":
        sys.path.insert(0, str(REPO / "scripts"))
        import stage3_learning_dev_report_2026_11_19 as rep  # noqa: E402

        rep.main()
    else:
        raise SystemExit(__doc__)
