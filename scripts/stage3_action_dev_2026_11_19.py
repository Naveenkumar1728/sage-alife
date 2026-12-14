# Stage 3: in development, no results claimed.
"""Stage 3 action-credit dev check (the author, 19 Nov 2026, second message). **Dev only, never counts.**

Learning on vs off (twins: same layout, same start, same world seed) on dev layouts 101-103
only, with the 19 Nov (second message) rules: credit tied to the action (a thread's trace grows
with what it fed the winning output minus the losing one, on top of the relative-to-own-average
rule; no move threshold), the tank capped at 3 food units, and damage in the bottom 20% of the
reserve. Decided settings: trace fade 5 windows, change size 0.1, limits 0.5-2, own average =
30-window running mean, above-average only, learning changes the strike strength. Dev values
(STAGE3_SPEC_DRAFT.md §3.34): reach halves per thread hop; damage hazard linear in depth, scaled
so a Sage falling through the zone at the resting drain loses 10% of its points.

Steps:
  python scripts/stage3_action_dev_2026_11_19.py prepare <learning dev-check folder>   # copy the start states
  python scripts/stage3_action_dev_2026_11_19.py run       # the twin lives (Ctrl+C is safe; resumes)
  python scripts/stage3_action_dev_2026_11_19.py status
  python scripts/stage3_action_dev_2026_11_19.py report

Dev shortcuts, stated:
* Start: the same start states as the 19 Nov learning dev check (the 18 Nov settled state plus
  200 top-up windows under the 19 Nov move rule, energy held, learning off), copied with their
  checksums. The top-up does not depend on the tank cap, damage or the credit rule (energy held,
  no learning, no damage), so it is reused, not re-run. A counted life would be settled
  2.5 tau_theta under the locked rules.
* Resting drain, each thread's starting average and the firing cost: from that top-up, as in
  the 19 Nov learning dev check.
Runs from its own pinned copy; refuses a dirty tree or a changed commit. Output:
runs/stage3_action_dev/ (git-ignored).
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
PAIRS = 4                      # twin pairs per layout (learning on, learning off); §3.34 item 4
CAP_WINDOWS = 400              # dev life cap: twice the random mover's median life, so 1.5x is visible
WORLD_SEED_BASE = 300          # world seed = layout * 1000 + 300 + pair (the same for both twins; new worlds)
WORKERS = 3
LABEL = "Stage 3 action-credit dev check, never counts"
OUT = REPO / "runs" / "stage3_action_dev"
GUARD = OUT / "commit.json"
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
    """Copy each layout's top-up start state from the 19 Nov learning dev check."""
    src = Path(src)
    record = {"source": str(src), "source_commit": json.loads((src / "commit.json").read_text()), "files": {}}
    for seed in LAYOUTS:
        dst = topup_dir(seed)
        dst.mkdir(parents=True, exist_ok=True)
        for name in ("start.npz", "start_avg.npz", "summary.json", "series.npz"):
            shutil.copy2(src / f"layout{seed}" / "topup" / name, dst / name)
            record["files"][f"layout{seed}/topup/{name}"] = _sha(dst / name)
    ref = src / s3.REFERENCE_FILE.format(n0=s3.N0)
    shutil.copy2(ref, OUT / ref.name)
    (OUT / "start_source.json").write_text(json.dumps(record, indent=1))
    print(f"copied the top-up start states of layouts {LAYOUTS} from {src}")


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
    drain = top["resting_drain_per_window"]
    params = s3.WorldParams(mode="life", window_bins=s3.window_bins(engine), energy_counted=True,
                            firing_cost=top["firing_cost"], signal_start=-drain,
                            damage_rate=s3.damage_rate_for(s3.DAMAGE_SHARE, drain, s3.DAMAGE_SHAPE),
                            damage_shape=s3.DAMAGE_SHAPE)
    wseed = seed * 1000 + WORLD_SEED_BASE + pair
    world = s3.World(engine, params, seed=wseed)
    f.mkdir(parents=True, exist_ok=True)
    commit = json.loads(GUARD.read_text())["commit"]
    run_id = f"stage3_actiondev_L{seed}_p{pair:02d}_{cond}"
    if not (f / s3.LAYOUT_FILE).is_file():
        (f / s3.LAYOUT_FILE).write_text(json.dumps(s3.layout_payload(engine), separators=(",", ":")))
    damage = {"zone": s3.DAMAGE_ZONE, "share": s3.DAMAGE_SHARE, "shape": s3.DAMAGE_SHAPE, "rate": params.damage_rate}
    (f / "config.json").write_text(json.dumps({"label": LABEL, "run_id": run_id, "layout": seed, "pair": pair,
                                               "learning": cond, "learn_params": lp.__dict__, "world_seed": wseed,
                                               "params": params.__dict__, "topup": top, "cap_windows": CAP_WINDOWS,
                                               "setpoint": s3.SETPOINT, "tank_cap": s3.TANK_CAP, "damage": damage,
                                               "reference": ref, "resolved_config": cfg,
                                               "provenance": provenance.collect(REPO)}, indent=1, default=str))
    header = {"run": run_id, "commit": commit, "counts": False, "label": LABEL, "layout": seed, "life": pair,
              "learning": cond, "world_seed": wseed, "bin_tu": s3.bin_tu(engine), "window_bins": params.window_bins,
              "setpoint": s3.SETPOINT, "tank_cap": s3.TANK_CAP, "death_level": s3.DEATH_LEVEL,
              "damage_zone": s3.DAMAGE_ZONE, "hunger_cap": s3.HUNGER_CAP,
              "food_value": s3.FOOD_VALUE, "food_distance": s3.FOOD_DISTANCE, "time_limit": s3.TIME_LIMIT_WINDOWS,
              "smell_max": s3.SMELL_MAX, "cap_windows": CAP_WINDOWS, "n_points": engine.geom.n_points,
              "region_names": list(engine.geom.region_names)}
    frames = s3.FrameWriter(f / s3.FRAMES_FILE, header)
    t0 = time.perf_counter()
    ser = s3.drive(engine, world, CAP_WINDOWS, f, label=run_id, frames=frames, learner=learner,
                   on_checkpoint=lambda w: (f / "status.json").write_text(json.dumps({"windows_done": w})))
    s3.save_series(f / "series.npz", ser)
    np.savez(f / "learning_end.npz", **learner.state())
    np.savez(f / "damage.npz", dead_points=np.array(world.s.dead_points, np.int64),
             death_bins=np.array(world.s.death_windows, np.int64))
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
            "points_dead": len(world.s.dead_points), "food_wasted": float(world.s.food_wasted),
            "seconds": time.perf_counter() - t0}
    (f / "summary.json").write_text(json.dumps(summ, indent=1))
    (f / "status.json").write_text(json.dumps({"windows_done": int(win.shape[0]), "done": True}))
    s3.clear_progress(f)
    return (f"{seed} pair {pair} {cond}: {'died' if world.s.dead else 'cap'} after {win.shape[0]} windows, "
            f"{summ['meals']} meals, {summ['points_dead']} points dead")


def _job(a):
    return run_life(*a)


def _pool(jobs):
    ctx = mp.get_context("spawn")
    with ctx.Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, jobs):
            print(time.strftime("%H:%M:%S"), msg, flush=True)


def run() -> None:
    guard()
    for s in LAYOUTS:
        if not (topup_dir(s) / "summary.json").is_file():
            raise SystemExit("run 'prepare <learning dev-check folder>' first")
    setup()
    _pool([(s, p, c) for p in range(PAIRS) for s in LAYOUTS for c in CONDITIONS])
    print("all action-credit dev lives done; next: python scripts/stage3_action_dev_2026_11_19.py report")


def status() -> None:
    done = 0
    for s in LAYOUTS:
        if not (topup_dir(s) / "summary.json").is_file():
            print(f"layout {s}: start state not copied yet")
        for p in range(PAIRS):
            for c in CONDITIONS:
                f = life_dir(s, p, c)
                if (f / "summary.json").is_file():
                    done += 1
                    m = json.loads((f / "summary.json").read_text())
                    print(f"layout {s} pair {p} {c}: {'died' if m['died'] else 'cap'} at window "
                          f"{m['lived_windows']}, {m['meals']} meals, {m['points_dead']} points dead")
                elif (f / "status.json").is_file():
                    print(f"layout {s} pair {p} {c}: running, "
                          f"{json.loads((f / 'status.json').read_text())['windows_done']} windows")
    print(f"{done} of {len(LAYOUTS) * PAIRS * len(CONDITIONS)} lives done")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "prepare":
        prepare(Path(sys.argv[2]))
    elif cmd == "run":
        run()
    elif cmd == "status":
        status()
    elif cmd == "report":
        sys.path.insert(0, str(REPO / "scripts"))
        import stage3_action_dev_report_2026_11_19 as rep  # noqa: E402

        rep.main()
    else:
        raise SystemExit(__doc__)
