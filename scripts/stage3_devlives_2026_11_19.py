# Stage 3: in development, no results claimed.
"""Stage 3 dev lives (the author, 19 Nov 2026). **Dev only, never counts.**

With the 19 Nov move rule (the side that fires more moves Sage; a tie stays still), learning
off (nothing learns: learning is not built), on dev layouts 101, 102 and 103: how often Sage
moves, how often it finds food by chance, and how long its lives last.

Each life starts as a fresh copy of the layout's settled state from the 18 Nov dev checks
(2.5 tau_theta, saved before any life). Those states were settled under the old move rule
(|L - R| > 3 sqrt(L + R)); this is a dev shortcut, stated in the report. Energy starts at the
set-point and is counted; Sage dies at zero (decided 19 Nov). Point death in the final stretch
is not built (where the stretch starts is still open); with firing cost scaled by all / living
points, it would not change the spend. Every life writes watch-only frames for the live window.

  python scripts/stage3_devlives_2026_11_19.py prepare <18 Nov run folder>   # copy the settled states in
  python scripts/stage3_devlives_2026_11_19.py run       # start or resume (Ctrl+C is safe)
  python scripts/stage3_devlives_2026_11_19.py status    # progress, read-only
  python scripts/stage3_devlives_2026_11_19.py report    # numbers + figures from saved lives

Runs from its own pinned copy; refuses a dirty tree or a changed commit. Output:
runs/stage3_devlives/ (git-ignored).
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
from sage import stage2a_lock  # noqa: E402

LAYOUTS = (101, 102, 103)
LIVES = 10                     # per layout
CAP_WINDOWS = 400              # dev life cap: 1 tau_theta
TAU_THETA = stage2a_lock.A6["homeostasis.tau_theta"]
STARVE_TAU = 0.25              # dev firing cost: set-point to zero in 0.25 tau_theta at the settled rate (as 18 Nov)
RESTING_LAST_WINDOWS = 200     # the resting drain: the settled firing over the last 200 windows of settling
WORLD_SEED_BASE = 100          # world seed = layout * 1000 + 100 + life
WORKERS = 3
LABEL = "Stage 3 dev life, never counts"
OUT = REPO / "runs" / "stage3_devlives"
GUARD = OUT / "commit.json"
SETTLED = OUT / "settled"


def life_dir(seed: int, life: int) -> Path:
    return OUT / f"layout{seed}" / f"life{life:02d}"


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
    """Copy each layout's settled state (and its settling record) from the 18 Nov dev check."""
    src = Path(src)
    record = {"source": str(src), "files": {}}
    for seed in LAYOUTS:
        dst = SETTLED / f"layout{seed}"
        dst.mkdir(parents=True, exist_ok=True)
        for name in ("settled.npz", "series.npz", "summary.json", "config.json"):
            a = src / f"layout{seed}" / "settle" / name
            shutil.copy2(a, dst / name)
            record["files"][f"layout{seed}/{name}"] = _sha(dst / name)
    ref = src / s3.REFERENCE_FILE.format(n0=s3.N0)
    shutil.copy2(ref, OUT / ref.name)
    (SETTLED / "source.json").write_text(json.dumps(record, indent=1))
    print(f"copied the settled states of layouts {LAYOUTS} from {src}")


def settled_numbers(seed: int) -> dict:
    d = SETTLED / f"layout{seed}"
    summ = json.loads((d / "summary.json").read_text())
    W, bt = summ["window_bins"], summ["bin_tu"]
    with np.load(d / "series.npz") as z:
        per_bin = z["region_counts"].sum(1)
    per_window = float(per_bin[-RESTING_LAST_WINDOWS * W:].sum() / RESTING_LAST_WINDOWS)
    cost = (s3.SETPOINT - s3.DEATH_LEVEL) / (per_window * STARVE_TAU * TAU_THETA / (W * bt))
    return {"window_bins": W, "bin_tu": bt, "settled_firings_per_window": per_window, "firing_cost": float(cost),
            "resting_drain_per_window": float(cost * per_window)}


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


def run_life(seed: int, life: int) -> str:
    f = life_dir(seed, life)
    if (f / "series.npz").is_file():
        return f"{seed} life {life} already done"
    cfg, ref = setup()
    nums = settled_numbers(seed)
    engine = s3.build_engine(cfg, ref, seed)
    snapshot.load_snapshot(SETTLED / f"layout{seed}" / "settled.npz", engine)        # a fresh copy
    params = s3.WorldParams(mode="life", window_bins=s3.window_bins(engine), energy_counted=True,
                            firing_cost=nums["firing_cost"], signal_start=-nums["resting_drain_per_window"])
    if params.window_bins != nums["window_bins"]:
        raise RuntimeError("window length differs from the settled run")
    wseed = seed * 1000 + WORLD_SEED_BASE + life
    world = s3.World(engine, params, seed=wseed)
    f.mkdir(parents=True, exist_ok=True)
    commit = json.loads(GUARD.read_text())["commit"]
    run_id = f"stage3_devlife_L{seed}_{life:02d}"
    if not (f / s3.LAYOUT_FILE).is_file():
        (f / s3.LAYOUT_FILE).write_text(json.dumps(s3.layout_payload(engine), separators=(",", ":")))
    (f / "config.json").write_text(json.dumps({"label": LABEL, "run_id": run_id, "layout": seed, "life": life,
                                               "world_seed": wseed, "params": params.__dict__, "settled": nums,
                                               "cap_windows": CAP_WINDOWS, "reference": ref, "resolved_config": cfg,
                                               "provenance": provenance.collect(REPO)}, indent=1, default=str))
    header = {"run": run_id, "commit": commit, "counts": False, "label": LABEL, "layout": seed, "life": life,
              "world_seed": wseed, "bin_tu": s3.bin_tu(engine), "window_bins": params.window_bins,
              "setpoint": s3.SETPOINT, "death_level": s3.DEATH_LEVEL, "hunger_cap": s3.HUNGER_CAP,
              "food_value": s3.FOOD_VALUE, "food_distance": s3.FOOD_DISTANCE, "time_limit": s3.TIME_LIMIT_WINDOWS,
              "smell_max": s3.SMELL_MAX, "cap_windows": CAP_WINDOWS, "n_points": engine.geom.n_points,
              "region_names": list(engine.geom.region_names)}
    frames = s3.FrameWriter(f / s3.FRAMES_FILE, header)
    t0 = time.perf_counter()
    ser = s3.drive(engine, world, CAP_WINDOWS, f, label=run_id, frames=frames,
                   on_checkpoint=lambda w: (f / "status.json").write_text(json.dumps({"windows_done": w})))
    s3.save_series(f / "series.npz", ser)
    win = ser["window"]
    F = {k: i for i, k in enumerate(s3.WINDOW_FIELDS)}
    ev = win[:, F["event"]]
    mv = win[:, F["move"]]
    summ = {"run_id": run_id, "layout": seed, "life": life, "died": bool(world.s.dead),
            "lived_windows": int(win.shape[0]), "lived_bins": int(ser["lived_bins"]),
            "lived_tau_theta": ser["lived_bins"] * s3.bin_tu(engine) / TAU_THETA,
            "foods_appeared": int((ev == s3.EV_SPAWN).sum()), "meals": int((ev == s3.EV_EAT).sum()),
            "vanished": int((ev == s3.EV_VANISH).sum()), "moves_left": int((mv == s3.LEFT).sum()),
            "moves_right": int((mv == s3.RIGHT).sum()), "ties": int(((mv == s3.STILL) & (ev != s3.EV_DEATH)).sum()),
            "firings": int(ser["region_counts"].sum()), "seconds": time.perf_counter() - t0}
    (f / "summary.json").write_text(json.dumps(summ, indent=1))
    (f / "status.json").write_text(json.dumps({"windows_done": int(win.shape[0]), "done": True}))
    s3.clear_progress(f)
    return f"{seed} life {life}: {'died' if world.s.dead else 'cap'} after {win.shape[0]} windows, {summ['meals']} meals"


def _job(a):
    return run_life(*a)


def run() -> None:
    guard()
    if not (SETTLED / "source.json").is_file():
        raise SystemExit("no settled states: run 'prepare <18 Nov run folder>' first")
    setup()
    jobs = [(s, k) for k in range(LIVES) for s in LAYOUTS]
    ctx = mp.get_context("spawn")
    with ctx.Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, jobs):
            print(msg, flush=True)
    print("all dev lives done; next: python scripts/stage3_devlives_2026_11_19.py report")


def status() -> None:
    done = 0
    for s in LAYOUTS:
        for k in range(LIVES):
            f = life_dir(s, k)
            if (f / "summary.json").is_file():
                done += 1
                m = json.loads((f / "summary.json").read_text())
                print(f"layout {s} life {k}: {'died' if m['died'] else 'cap'} at window {m['lived_windows']}, "
                      f"{m['meals']} meals")
            elif (f / s3.FRAMES_FILE).is_file():
                print(f"layout {s} life {k}: running")
    print(f"{done} of {len(LAYOUTS) * LIVES} lives done")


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
        import stage3_devlives_report_2026_11_19 as rep  # noqa: E402

        rep.main()
    else:
        raise SystemExit(__doc__)
