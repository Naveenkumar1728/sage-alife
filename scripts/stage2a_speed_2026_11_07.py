"""Stage 2a, 7 Nov 2026: measure the speed at 5,000 and 10,000 points under a full 3-worker
load. DEV ONLY; nothing counts.

B2 + A6 at target 0.45, G = 2.0, pokes on, seeds 0, 1, 2 (one per worker, all three at once).
Each worker builds its engine, runs WARM bins (compiling and leaving the start), then times
TIMED bins. The first bins after a cold start are not the settled state, so the 10,000-point
figure is read as a ratio to the 5,000-point one measured the same way, applied to the
5,000-point speeds measured on settled runs (6 Nov night).

  python scripts/stage2a_speed_2026_11_07.py      # about 12-15 minutes
"""

from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_night_2026_11_02 as n2  # noqa: E402
from sage import config, runner, sim  # noqa: E402

WARM, TIMED = 300, 1000
OUT = REPO / "runs" / "stage2a_speed_2026-11-07"


def engine(n0: int, seed: int):
    over = {**n2.OVER, "homeostasis.target_rate": 0.45}
    cfg = config.load(REPO / "configs" / "baseline.toml")
    spec = runner.RunSpec(run_id=f"speed_N{n0}_s{seed}", leg="stage2a_dev", n0=n0, gain=n2.G,
                          mode="excitable", seed=seed, r_poke=bb.R_POKE,
                          bins_after_transient=bb.DRIVEN_BINS, tail_bins=bb.TAIL_BINS,
                          early_stop=False, dev=True, reportable=False)
    run_cfg = config.apply_overrides(runner._run_config(cfg, spec), over)
    config.validate(run_cfg, for_run=True)
    runner.check_a6_allowed(run_cfg, spec)
    runner.check_mechanisms_allowed(run_cfg, spec)
    frozen = json.loads((REPO / "runs" / "phaseC" / f"reference_N{n0}.json").read_text())
    geom, _, table = runner.build_substrate(run_cfg, spec, frozen)
    return sim.build_sim(geom, table, run_cfg, poke_seed=seed + runner._POKE_SEED_OFFSET)


def one(args) -> dict:
    n0, seed = args
    t = time.perf_counter()
    e = engine(n0, seed)
    build = time.perf_counter() - t
    n = e.geom.n_points
    ev = bb._events(n)
    act = np.zeros(WARM + TIMED, np.int64)
    bb._advance(e, WARM, ev, act, None, 0)
    t = time.perf_counter()
    bb._advance(e, TIMED, ev, act, None, WARM)
    sec = time.perf_counter() - t
    return {"n0": n0, "seed": seed, "build_s": build, "ms_per_bin": 1000 * sec / TIMED,
            "firings_per_bin_timed": float(act[WARM:].mean())}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    res = []
    for n0 in (5000, 10000):
        with mp.Pool(3) as pool:
            r = pool.map(one, [(n0, s) for s in (0, 1, 2)])
        res += r
        print(n0, [round(x["ms_per_bin"], 1) for x in r], flush=True)
    m5 = np.mean([x["ms_per_bin"] for x in res if x["n0"] == 5000])
    m10 = np.mean([x["ms_per_bin"] for x in res if x["n0"] == 10000])
    out = {"what": "speed under a 3-worker load, B2 + A6 target 0.45, G 2.0, cold start (DEV ONLY)",
           "warm_bins": WARM, "timed_bins": TIMED, "runs": res,
           "mean_ms_per_bin": {"5000": m5, "10000": m10}, "ratio_10000_to_5000": m10 / m5}
    (OUT / "speed.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["mean_ms_per_bin"]), "ratio", round(m10 / m5, 2), flush=True)


if __name__ == "__main__":
    main()
