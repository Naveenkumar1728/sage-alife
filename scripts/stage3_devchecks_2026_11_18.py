# Stage 3: in development, no results claimed.
"""Stage 3 dev checks (the author, 18 Nov 2026). **Dev only, never counts.**

Dev layouts 101, 102, 103 (mirrored, 2,000 points, locked A6 + B2, G 1.45). No background
pokes: smell and hunger only. Per layout:

  settle   2.5 tau_theta (1,000 move windows), the world as in a life (food, smell, moves),
           energy held at the set-point (no hunger pokes); saved BEFORE any life as settled.npz
  chance   1 tau_theta (400 windows) from a fresh copy of settled.npz: the move rule's
           chance rate (windows with no food) and how often food is reached
  smell    0.5 tau_theta (200 windows), food clamped at 3, 2, 1 steps in turn, Sage cannot move:
           does each smell level register (input side, output L - R)?
  nofood   0.5 tau_theta (200 windows), no food ever, energy counted from the set-point (dev
           firing cost: set-point to floor in 0.25 tau_theta at the settled firing rate): does a
           Sage that never eats drift toward silence?

  python scripts/stage3_devchecks_2026_11_18.py run      # start or resume (Ctrl+C is safe)
  python scripts/stage3_devchecks_2026_11_18.py status   # progress, read-only
  python scripts/stage3_devchecks_2026_11_18.py report   # figures + numbers from saved runs

Runs from its own pinned copy; refuses a dirty tree or a changed commit. Output:
runs/stage3_dev/ (git-ignored).

History: these checks ran at commit 602cece with the old move rule (|L - R| > 3 sqrt(L + R)).
Since 19 Nov ``sage.stage3.move_of`` has no threshold, so re-running this script at a later
commit would not repeat the 18 Nov checks; use the pinned copy at 602cece for that.
"""

from __future__ import annotations

import json
import multiprocessing as mp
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
TAU_THETA = stage2a_lock.A6["homeostasis.tau_theta"]
TARGET = stage2a_lock.A6["homeostasis.target_rate"]
WINDOWS = {"settle": 1000, "chance": 400, "smell": 200, "nofood": 200}
MODES = {"settle": "life", "chance": "life", "smell": "clamped", "nofood": "nofood"}
WORLD_SEED = {"settle": 0, "chance": 1, "smell": 2, "nofood": 3}
STARVE_TAU = 0.25          # dev: set-point to floor in 0.25 tau_theta at the settled rate
WORKERS = 3
LABEL = "Stage 3 dev check, never counts"
OUT = REPO / "runs" / "stage3_dev"
GUARD = OUT / "commit.json"


def folder(seed: int, job: str) -> Path:
    return OUT / f"layout{seed}" / job


def setup():
    cfg = s3.stage3_config(config.load(REPO / "configs" / "baseline.toml"))
    return cfg, s3.get_reference(OUT, cfg)


def guard() -> None:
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


def _status(f: Path, job: str, done: int) -> None:
    (f / "status.json").write_text(json.dumps({"job": job, "windows_done": done, "of": WINDOWS[job],
                                               "time": time.strftime("%Y-%m-%d %H:%M:%S")}))


class SilentSettle(RuntimeError):
    pass


def firing_cost(seed: int) -> float:
    with np.load(folder(seed, "settle") / "series.npz") as z:
        per_bin = z["region_counts"].sum(1)
    w = int(z_w(seed))
    last = per_bin[-200 * w:].mean()
    if last <= 0:
        raise SilentSettle(f"layout {seed}: the settled Sage is silent; no firing cost can be set")
    bins = STARVE_TAU * TAU_THETA / bin_tu_of(seed)
    return float((s3.SETPOINT - s3.FLOOR) / (last * bins))


def z_w(seed: int) -> int:
    return json.loads((folder(seed, "settle") / "summary.json").read_text())["window_bins"]


def bin_tu_of(seed: int) -> float:
    return json.loads((folder(seed, "settle") / "summary.json").read_text())["bin_tu"]


def run_job(seed: int, job: str) -> str:
    f = folder(seed, job)
    if (f / "series.npz").is_file():
        return f"{seed} {job} already done"
    cfg, ref = setup()
    engine = s3.build_engine(cfg, ref, seed)
    if job != "settle":
        snapshot.load_snapshot(folder(seed, "settle") / "settled.npz", engine)   # a fresh copy
    counted = job == "nofood"
    if counted:
        try:
            firing_cost(seed)
        except SilentSettle as exc:
            f.mkdir(parents=True, exist_ok=True)
            (f / "not_run.json").write_text(json.dumps({"reason": str(exc)}))
            return str(exc)
    params = s3.WorldParams(mode=MODES[job], window_bins=s3.window_bins(engine), energy_counted=counted,
                            firing_cost=firing_cost(seed) if counted else 0.0)
    world = s3.World(engine, params, seed=seed * 1000 + WORLD_SEED[job])
    f.mkdir(parents=True, exist_ok=True)
    (f / "config.json").write_text(json.dumps({"label": LABEL, "layout": seed, "job": job, "params": params.__dict__,
                                               "world_seed": seed * 1000 + WORLD_SEED[job], "reference": ref,
                                               "resolved_config": cfg, "provenance": provenance.collect(REPO)},
                                              indent=1, default=str))
    t0 = time.perf_counter()
    ser = s3.drive(engine, world, WINDOWS[job], f, label=f"{seed}_{job}",
                   on_checkpoint=lambda w: _status(f, job, w))
    if job == "settle":
        snapshot.save_snapshot(f / "settled.npz", engine, {"layout": seed, "label": LABEL, "windows": WINDOWS[job]})
    s3.save_series(f / "series.npz", ser, theta_end=engine.theta_now)
    (f / "summary.json").write_text(json.dumps({"window_bins": params.window_bins, "bin_tu": s3.bin_tu(engine),
                                                "seconds_last_session": time.perf_counter() - t0,
                                                "regions": list(engine.geom.region_names),
                                                "populations": engine.geom.stats["region_populations"],
                                                "firing_cost": params.firing_cost}))
    _status(f, job, WINDOWS[job])
    s3.clear_progress(f)
    return f"{seed} {job} done in {(time.perf_counter() - t0) / 3600:.2f} h"


def _job(a):
    return run_job(*a)


def run() -> None:
    guard()
    setup()                                  # writes the mirrored reference once, before the workers
    ctx = mp.get_context("spawn")
    with ctx.Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, [(s, "settle") for s in LAYOUTS]):
            print(msg, flush=True)
        later = [(s, j) for j in ("chance", "smell", "nofood") for s in LAYOUTS]
        for msg in pool.imap_unordered(_job, later):
            print(msg, flush=True)
    print("all dev checks done; next: python scripts/stage3_devchecks_2026_11_18.py report")


def status() -> None:
    for s in LAYOUTS:
        for j in WINDOWS:
            f = folder(s, j)
            if (f / "series.npz").is_file():
                print(f"layout {s} {j:7s} done")
            elif (f / "status.json").is_file():
                st = json.loads((f / "status.json").read_text())
                print(f"layout {s} {j:7s} {st['windows_done']}/{st['of']} windows (as of {st['time']})")
            else:
                print(f"layout {s} {j:7s} not started")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "run":
        run()
    elif cmd == "status":
        status()
    elif cmd == "report":
        sys.path.insert(0, str(REPO / "scripts"))
        import stage3_devchecks_report_2026_11_18 as rep  # noqa: E402

        rep.main()
    else:
        raise SystemExit(__doc__)
