"""Step-kernel benchmark and the memory/time estimator (CLAUDE.md v2 §6, §13 D1).

This measures the real kernel on a real substrate at each N0 and reports the
frozen per-N0 constants alongside. It runs no pilot and no campaign: it is a
measurement of speed only, and the runs it makes are development runs that can
never feed §7.

``campaign_estimate`` turns measured queue speed into the **wall-clock** estimate
§13 D1 budgets against (150 wall-clock hours for Phase C on this laptop), with
the run plan of §14 F1-F4. It reports; it decides nothing.

Run it with::

    python -m sage.benchmark --sizes 2000 10000 --bins 20
"""

from __future__ import annotations

import argparse
import json
import platform
import time
from pathlib import Path
from typing import Any

import numpy as np

from . import config as config_mod
from . import geometry, interior, lines, provenance, sim

__all__ = ["benchmark_size", "campaign_estimate", "main"]

_SECONDS_PER_HOUR = 3600.0
_MS = 1000.0
_MB = 1024.0 * 1024.0
_WARMUP_BINS = 2  # first call compiles the kernel; never timed
_EVENT_CAPACITY_FACTOR = 4
PILOT_N0 = 2000            # §6 Phase A
PILOT_BINS_AFTER = 5000    # §6 Phase A
C3_MAX_VALUES = 9          # §6 C3: at most 9 G values at N_max
BUDGET_WALL_HOURS = 150.0  # §13 D1: Phase C cap, wall-clock hours on this laptop
PILOT_G_VALUES = 23        # §6 Phase A: 0.5 to 6.0 in steps of 0.25
SEEDS_PER_CONFIG = 3       # §6 Phase C; §14 E5 fixes them as 1, 2, 3
BOTH_MODES = 2             # §6 Phase A: the pilot runs excitable and linear directly
BAND_STEPS_EACH_SIDE = 2   # §14 F2, F3: the window plus 2 grid steps either side
F2_DIAGNOSTIC_VALUES = 5   # §14 F2: C2 excitable values when no seed has a C1 window
TRANSIENT_DIVISOR = 9      # 10% transient: driven bins = after + after // 9
NS_PER_S = 1e9
_DEFAULT_TIMED_BINS = 20
_DEFAULT_GAIN = 2.0
N0_PRIMARY = 5000          # §13 D3c: C1, C2, C4
N0_SMALL = 2000            # §6 C3


def _event_buffers(capacity: int):
    return (
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int8),
    )


def benchmark_size(
    cfg: dict[str, Any],
    n0: int,
    *,
    gain: float,
    bins: int,
    seed: int,
    mode: str = "excitable",
) -> dict[str, Any]:
    """Build the substrate at ``n0`` and time the kernel over ``bins`` bins."""
    run_cfg = config_mod.apply_overrides(
        cfg, {"points.n0": n0, "firing.G": gain, "firing.mode": mode}
    )

    timings: dict[str, float] = {}
    rng = np.random.default_rng(seed)

    start = time.perf_counter()
    geom = geometry.build_geometry(run_cfg, rng)
    timings["geometry_s"] = time.perf_counter() - start

    start = time.perf_counter()
    inter = interior.build_interior(geom, run_cfg, rng)
    timings["interior_s"] = time.perf_counter() - start

    start = time.perf_counter()
    table = lines.build_lines(geom, inter, run_cfg)
    timings["lines_s"] = time.perf_counter() - start

    engine = sim.build_sim(geom, table, run_cfg, poke_seed=seed)
    capacity = geom.n_points * _EVENT_CAPACITY_FACTOR
    events = _event_buffers(capacity)

    start = time.perf_counter()
    engine.advance(table.bin_steps * _WARMUP_BINS, events)
    timings["warmup_and_compile_s"] = time.perf_counter() - start

    steps = table.bin_steps * bins
    start = time.perf_counter()
    total_events = 0
    total_blocked = 0
    done = 0
    while done < steps:
        chunk = min(table.bin_steps, steps - done)
        n_ev, blocked = engine.advance(chunk, events)
        total_events += n_ev
        total_blocked += blocked
        done += chunk
    elapsed = time.perf_counter() - start

    start = time.perf_counter()
    energy = engine.energy()
    energy_s = time.perf_counter() - start

    n_slots = table.n_slots
    per_step_ms = _MS * elapsed / steps
    per_slot_ns = NS_PER_S * elapsed / (steps * n_slots)

    buffer_bytes = table.buf.nbytes
    other_bytes = sum(
        arr.nbytes
        for arr in (
            table.line_delay, table.line_atten, table.line_start, table.line_pos,
            table.line_stop, table.line_weight, table.predicted,
            table.slot_arrive_line, table.slot_depart_line, table.slot_weight,
            table.junction_indptr, table.junction_weight_sum, table.piece_length,
            table.piece_stiffness, table.piece_class, table.piece_taps,
            engine.b_slot, engine.p_j, engine.u, engine.u_prev,
            engine.rest, engine.poked,
        )
    )

    return {
        "n0": n0,
        "mode": mode,
        "G": gain,
        "seed": seed,
        "build_times": timings,
        "substrate": {
            "d_nn": geom.d_nn,
            "r_p": inter.r_p,
            "delta_over_r_p": inter.stats["delta_over_r_p"],
            "mean_contacts_per_point": inter.stats["mean_contacts_per_point"],
            "unconnected_chord_fraction": inter.stats["unconnected_chord_fraction"],
            "n_threads": geom.n_threads,
            "n_pieces": table.n_pieces,
            "n_lines": table.n_lines,
            "n_slots": n_slots,
            "n_junctions": table.n_junctions,
            "zero_length_pieces": table.stats["zero_length_pieces"],
            "collapsed_pieces": table.stats["collapsed_pieces"],
            "n_contact_junctions": table.n_contact_junctions,
            "total_buffer_samples": table.stats["total_buffer_samples"],
        },
        "frozen_timing": {
            "dt": table.dt,
            "bin_steps": table.bin_steps,
            "n_ref": table.n_ref,
            "timing": table.stats["timing"],
        },
        "memory": {
            "buffer_mb": buffer_bytes / _MB,
            "tables_mb": other_bytes / _MB,
            "total_mb": (buffer_bytes + other_bytes) / _MB,
        },
        "speed": {
            "bins_timed": bins,
            "steps_timed": steps,
            "elapsed_s": elapsed,
            "ms_per_step": per_step_ms,
            "ns_per_line_end": per_slot_ns,
            "steps_per_second": steps / elapsed,
            "energy_scan_s": energy_s,
            "events": total_events,
            "blocked_pokes": total_blocked,
        },
        "warnings": table.stats.get("warnings", []),
    }


def campaign_estimate(
    ms_per_bin: dict[int, float],
    cfg: dict[str, Any],
    *,
    grid_size: int,
    run_length_bins: int | None = None,
    window_values: int,
    workers: int,
    build_seconds: dict[int, float],
    finalise_seconds: float,
    fit_seconds: float,
    checkpoint_bins: int,
    c4_extra_values: int = 0,
    scaled_linear_cost_factor: float = 1.0,
    n_max: int | None = None,
) -> dict[str, Any]:
    """Estimated wall-clock hours for Phase A and Phase C (§13 D1; §14 F1-F4).

    ``ms_per_bin`` is the measured cost of one bin of the real queue (recording,
    energy scan and checkpoints included) for **each of ``workers`` concurrent
    runs**, per N0. An unmeasured size is scaled linearly in N0 from the nearest
    measured one, which is optimistic above the cache size.

    The run plan is §14's:

    * C1: excitable at every grid value; ``linear`` is one simulation at G = 1 per
      seed, giving every grid G by exact scaling (F1).
    * C2: excitable only on the union of the C1 windows plus 2 grid steps either
      side, clipped to the grid (F2); ``linear`` again one scaled run per seed. If
      ``window_values`` is 0 (criterion 1 fails), the 5 diagnostic values of F2.
    * C3: N0 = 2,000 on the full grid, and N_max on at most 9 values if ``n_max``
      is given (it is left out while OQ-48 is open).
    * C4: the same band as C2, plus ``c4_extra_values`` for F3's extension rule.

    ``run_length_bins`` defaults to ``run.bins_after_transient``: §14.2 fixes the
    Phase C run length at 20,000 bins after the transient, replacing §13 D3a.

    ``window_values`` is not known before C1 has run, so it is an input.
    ``scaled_linear_cost_factor`` is the cost of an F1 scaled run relative to a
    direct run; it has not been measured, because F1 is not built (OQ-50).

    Early stopping (§13 D3b) is **not** credited, so C1 and C4 are upper bounds;
    its checks are charged, at ``fit_seconds`` each.
    """
    tail_bins = config_mod.require(cfg, "run.undriven_tail_bins")
    stop_after = config_mod.require(cfg, "run.early_stop_after_bins")
    if run_length_bins is None:
        run_length_bins = config_mod.require(cfg, "run.bins_after_transient")

    def cost_ms(n0: int) -> float:
        if n0 in ms_per_bin:
            return ms_per_bin[n0]
        reference = min(ms_per_bin, key=lambda m: abs(np.log(m) - np.log(n0)))
        return ms_per_bin[reference] * n0 / reference

    def build_s(n0: int) -> float:
        if n0 in build_seconds:
            return build_seconds[n0]
        reference = min(build_seconds, key=lambda m: abs(np.log(m) - np.log(n0)))
        return build_seconds[reference] * n0 / reference

    def run_hours(n0: int, bins_after: int, *, early_stop_checks: bool,
                  factor: float = 1.0) -> float:
        driven = bins_after + bins_after // TRANSIENT_DIVISOR
        seconds = (driven + tail_bins) * cost_ms(n0) * factor / _MS
        seconds += build_s(n0) + finalise_seconds
        if early_stop_checks:
            first = bins_after // TRANSIENT_DIVISOR + stop_after
            checks = max(0, (driven - first) // checkpoint_bins + 1)
            seconds += checks * fit_seconds
        return seconds / _SECONDS_PER_HOUR

    if window_values > 0:
        band = min(grid_size, window_values + 2 * BAND_STEPS_EACH_SIDE)
    else:
        band = min(grid_size, F2_DIAGNOSTIC_VALUES)
    c4_band = min(grid_size, band + c4_extra_values)
    scaled = scaled_linear_cost_factor

    pilot_runs = PILOT_G_VALUES * BOTH_MODES
    phase_a = pilot_runs * run_hours(PILOT_N0, PILOT_BINS_AFTER, early_stop_checks=False)

    legs: dict[str, tuple[int, int, float]] = {
        "C1 excitable (N0=5,000, every grid G)": (
            N0_PRIMARY, SEEDS_PER_CONFIG * grid_size,
            run_hours(N0_PRIMARY, run_length_bins, early_stop_checks=True)),
        "C1 linear by scaling (N0=5,000, one run per seed, F1)": (
            N0_PRIMARY, SEEDS_PER_CONFIG,
            run_hours(N0_PRIMARY, run_length_bins, early_stop_checks=False, factor=scaled)),
        "C2 excitable (N0=5,000, slow drive, window band, F2)": (
            N0_PRIMARY, SEEDS_PER_CONFIG * band,
            run_hours(N0_PRIMARY, run_length_bins, early_stop_checks=False)),
        "C2 linear by scaling (N0=5,000, slow drive, one run per seed, F1)": (
            N0_PRIMARY, SEEDS_PER_CONFIG,
            run_hours(N0_PRIMARY, run_length_bins, early_stop_checks=False, factor=scaled)),
        "C3 finite size (N0=2,000, every grid G)": (
            N0_SMALL, SEEDS_PER_CONFIG * grid_size,
            run_hours(N0_SMALL, run_length_bins, early_stop_checks=False)),
        "C4 heterogeneity (N0=5,000, window band, F3)": (
            N0_PRIMARY, SEEDS_PER_CONFIG * c4_band,
            run_hours(N0_PRIMARY, run_length_bins, early_stop_checks=True)),
    }
    if n_max is not None:
        values = min(C3_MAX_VALUES, band)
        legs[f"C3 finite size (N0={n_max:,}, at most 9 values)"] = (
            n_max, SEEDS_PER_CONFIG * values,
            run_hours(n_max, run_length_bins, early_stop_checks=False))

    breakdown = {
        name: {
            "n0": n0,
            "runs": runs,
            "hours_per_run": per_run,
            "wall_hours": runs * per_run / workers,
        }
        for name, (n0, runs, per_run) in legs.items()
    }
    phase_c = sum(item["wall_hours"] for item in breakdown.values())

    return {
        "units": "wall-clock hours on this laptop (§13 D1)",
        "workers": workers,
        "grid_size": grid_size,
        "run_length_bins": run_length_bins,
        "window_values_assumed": window_values,
        "band_values": band,
        "c4_band_values": c4_band,
        "n_max": n_max,
        "phase_a": {"runs": pilot_runs, "wall_hours": phase_a / workers},
        "phase_c": {
            "runs": sum(item["runs"] for item in breakdown.values()),
            "wall_hours": phase_c,
            "breakdown": breakdown,
        },
        "budget_wall_hours": BUDGET_WALL_HOURS,
        "within_budget": phase_c <= BUDGET_WALL_HOURS,
        "notes": [
            "early stopping (§13 D3b) is not credited: C1 and C4 are upper bounds",
            "F4 ordering (all of C1 before any C2 or C4) does not change the total",
            "the scaled linear run's cost factor is assumed, not measured (F1 not built)",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sage step-kernel benchmark (v2 §6)")
    parser.add_argument("--config", default="configs/baseline.toml")
    parser.add_argument("--sizes", type=int, nargs="+", default=[N0_SMALL, N0_PRIMARY])
    parser.add_argument("--bins", type=int, default=_DEFAULT_TIMED_BINS)
    parser.add_argument("--gain", type=float, default=_DEFAULT_GAIN)
    parser.add_argument("--mode", default="excitable")
    parser.add_argument("--out", default=None, help="write the full report as JSON here")
    args = parser.parse_args(argv)

    cfg = config_mod.load(args.config)
    config_mod.validate(cfg)
    calibration_seed = config_mod.require(cfg, "calibration.reference_seed")

    results = []
    for n0 in args.sizes:
        print(f"--- N0 = {n0} ---", flush=True)
        result = benchmark_size(
            cfg, n0, gain=args.gain, bins=args.bins, seed=calibration_seed, mode=args.mode
        )
        results.append(result)
        sub, frozen, mem, speed = (
            result["substrate"], result["frozen_timing"], result["memory"], result["speed"]
        )
        print(f"  build: geometry {result['build_times']['geometry_s']:.2f}s  "
              f"interior {result['build_times']['interior_s']:.2f}s  "
              f"lines {result['build_times']['lines_s']:.2f}s")
        print(f"  pieces {sub['n_pieces']:,}  lines {sub['n_lines']:,}  "
              f"junctions {sub['n_junctions']:,} ({sub['n_contact_junctions']:,} contacts)  "
              f"collapsed {sub['collapsed_pieces']:,}  buffer {sub['total_buffer_samples']:,}")
        print(f"  delta {sub['delta_over_r_p']:.4f} r_p   contacts/point "
              f"{sub['mean_contacts_per_point']:.3f}   unconnected chords "
              f"{sub['unconnected_chord_fraction']:.1%}")
        tm = frozen['timing']
        print(f"  dt {frozen['dt']:.6g}   bin {frozen['bin_steps']} steps   "
              f"n_ref {frozen['n_ref']} steps   rule {tm['rule_used']}")
        if 'saving_vs_v2_rule' in tm:
            print(f"  D4 clock: bin {tm['bin_steps_d4']} steps vs old rule "
                  f"{tm['bin_steps_v2']} steps -> saving {tm['saving_vs_v2_rule']:.2f}x")
        print(f"  memory {mem['total_mb']:.1f} MB  "
              f"(buffers {mem['buffer_mb']:.1f} MB, tables {mem['tables_mb']:.1f} MB)")
        print(f"  SPEED {speed['ms_per_step']:.3f} ms/step   "
              f"{speed['ns_per_line_end']:.1f} ns per line-end   "
              f"{speed['steps_per_second']:.0f} steps/s")
        print(f"  events {speed['events']:,} over {speed['steps_timed']:,} steps; "
              f"energy scan {speed['energy_scan_s'] * _MS:.1f} ms per bin")
        for warning in result["warnings"]:
            print(f"  WARNING: {warning}")

    report = {
        "timestamp_utc": provenance.utc_timestamp(),
        "machine": {
            "processor": platform.processor(),
            "system": f"{platform.system()} {platform.release()}",
        },
        "packages": provenance.package_versions(),
        "results": results,
    }
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"\nwrote {args.out}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
