"""§14 E11: milliseconds per bin, with 1 and with 3 runs at once.

    python scripts/e11_queue_speed.py --n0 20000 --bins 30 --workers 1 3 --out reports/e11_N20000.json

Report only. Each worker is its own process, as in the run queue. It builds the
reference geometry at that size (calibration seed, which also calibrates delta
and the clock), warms the kernel up, waits until every worker is ready, and then
times the per-bin work the queue does: one bin of steps, the stored-energy scan,
and the per-region event count. Checkpoints (one per 250 bins) are not included.

The bins are timed in blocks, and the spread across blocks is reported, because
this laptop slows down under sustained load: the same work can take two to three
times longer a minute later. The median block is the headline figure.

``--scaled K`` also times a §14 F1 scaled linear run carrying K values of G
against a direct linear run, to give the cost factor the estimate needs.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

WARMUP_BINS = 2
BLOCK_BINS = 5


def _worker(args):
    n0, bins, gain, mode, scaled, config_path, barrier = args
    from sage import config, geometry, interior, lines, sim

    cfg = config.apply_overrides(
        config.load(config_path),
        {"points.n0": n0, "firing.G": gain, "firing.mode": mode},
    )
    seed = config.require(cfg, "calibration.reference_seed")
    started = time.perf_counter()
    rng = np.random.default_rng(seed)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    build_s = time.perf_counter() - started

    engine = sim.build_sim(geom, table, cfg, poke_seed=seed, scaled_gains=tuple(scaled))
    capacity = geom.n_points * 4 * max(1, len(scaled))
    events = [np.zeros(capacity, dtype=np.int64), np.zeros(capacity, dtype=np.int64),
              np.zeros(capacity, dtype=np.int8)]
    if scaled:
        events.append(np.zeros(capacity, dtype=np.int32))
    events = tuple(events)
    n_regions = len(geom.region_names)

    engine.advance(table.bin_steps * WARMUP_BINS, events)
    engine.energy()
    barrier.wait()

    total_events = 0
    blocks = []
    started = time.perf_counter()
    for index in range(bins):
        if index % BLOCK_BINS == 0:
            block_started = time.perf_counter()
        n_events, _ = engine.advance(table.bin_steps, events)
        engine.energy()
        if n_events:
            np.bincount(geom.region_id[events[0][:n_events]], minlength=n_regions)
        total_events += n_events
        if index % BLOCK_BINS == BLOCK_BINS - 1:
            blocks.append(1000.0 * (time.perf_counter() - block_started) / BLOCK_BINS)
    elapsed = time.perf_counter() - started
    return {
        "ms_per_bin": 1000.0 * elapsed / bins,
        "ms_per_bin_blocks": blocks,
        "ms_per_step": 1000.0 * elapsed / (bins * table.bin_steps),
        "build_s": build_s,
        "bin_steps": table.bin_steps,
        "dt": table.dt,
        "n_lines": table.n_lines,
        "n_slots": table.n_slots,
        "buffer_mb": table.buf.nbytes / (1024.0 * 1024.0),
        "events": total_events,
    }


def measure(n0, bins, workers, gain, mode, scaled, config_path):
    with mp.Manager() as manager:
        barrier = manager.Barrier(workers)
        with mp.Pool(workers) as pool:
            results = pool.map(
                _worker, [(n0, bins, gain, mode, scaled, config_path, barrier)] * workers
            )
    per_bin = [r["ms_per_bin"] for r in results]
    blocks = [b for r in results for b in r["ms_per_bin_blocks"]]
    return {
        "ms_per_bin_block_median": float(np.median(blocks)),
        "ms_per_bin_block_min": float(np.min(blocks)),
        "ms_per_bin_block_max": float(np.max(blocks)),
        "workers": workers,
        "mode": mode,
        "G": gain,
        "scaled_gains": len(scaled),
        "ms_per_bin_each": per_bin,
        "ms_per_bin_mean": float(np.mean(per_bin)),
        "ms_per_step_mean": float(np.mean([r["ms_per_step"] for r in results])),
        "build_s_mean": float(np.mean([r["build_s"] for r in results])),
        "bin_steps": results[0]["bin_steps"],
        "dt": results[0]["dt"],
        "n_lines": results[0]["n_lines"],
        "buffer_mb": results[0]["buffer_mb"],
        "events_mean": float(np.mean([r["events"] for r in results])),
        "bins_timed": bins,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n0", type=int, required=True)
    parser.add_argument("--bins", type=int, required=True)
    parser.add_argument("--workers", type=int, nargs="+", default=[1, 3])
    parser.add_argument("--gain", type=float, default=2.0)
    parser.add_argument("--scaled", type=int, default=0)
    parser.add_argument("--out", required=True)
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()

    rows = []
    for workers in args.workers:
        row = measure(args.n0, args.bins, workers, args.gain, "excitable", [], args.config)
        rows.append(row)
        print(f"N0={args.n0} excitable G={args.gain} workers={workers}: "
              f"{row['ms_per_bin_mean']:.1f} ms/bin each (blocks: median "
              f"{row['ms_per_bin_block_median']:.1f}, min {row['ms_per_bin_block_min']:.1f}, "
              f"max {row['ms_per_bin_block_max']:.1f}) "
              f"({row['bin_steps']} steps/bin, build {row['build_s_mean']:.1f}s)", flush=True)
    if len(rows) > 1:
        base = rows[0]["ms_per_bin_block_median"]
        for row in rows[1:]:
            row["throughput_vs_one_worker"] = (
                row["workers"] * base / row["ms_per_bin_block_median"]
            )

    scaled_rows = []
    if args.scaled:
        gains = [round(1.0 + 0.1 * k, 4) for k in range(args.scaled)]
        direct = measure(args.n0, args.bins, 1, 1.0, "linear", [], args.config)
        scaled = measure(args.n0, args.bins, 1, 1.0, "linear", gains, args.config)
        scaled["cost_factor_vs_direct_linear"] = (
            scaled["ms_per_bin_block_median"] / direct["ms_per_bin_block_median"]
        )
        scaled_rows = [direct, scaled]
        print(f"N0={args.n0} linear direct {direct['ms_per_bin_block_median']:.1f} ms/bin; scaled "
              f"with {args.scaled} G values {scaled['ms_per_bin_block_median']:.1f} ms/bin "
              f"(x{scaled['cost_factor_vs_direct_linear']:.2f})", flush=True)

    Path(args.out).write_text(
        json.dumps({"what": "§14 E11 queue speed. Report only.", "n0": args.n0,
                    "excitable": rows, "linear_scaled": scaled_rows}, indent=1),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
