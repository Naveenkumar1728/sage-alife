"""§14 E3 / E4: build many seeds at one size, check the invariants, report.

    python scripts/e3_build_matrix.py --n0 2000 --seeds 0-19 --out reports/e3_builds_N2000.json

The reference geometry (calibration seed, §4.10) is built first: it calibrates
delta and the clock, which every other seed at that size then reuses frozen --
exactly what a run does. Every build is checked for the §14 E3 invariants:

* every contact point is at least s_min from its chord's ends;
* every pair of contacts on one chord is at least s_min apart;
* every internal and tail piece is at least s_min long.

An abort or a failed check is recorded, never patched around. Build time is per
seed; peak memory is the process's peak working set, so run one size per process.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config, geometry, interior, lines  # noqa: E402

TOLERANCE = 1e-12


def check_invariants(inter, table) -> dict:
    minima = {}
    ends = []
    for side in (0, 1):
        chord = inter.contact_chords[:, side]
        s_pos = inter.contact_s[:, side]
        ends.append(s_pos.min())
        ends.append((2.0 * inter.chord_half[chord] - s_pos).min())
    minima["contact_to_chord_end_over_s_min"] = float(min(ends) / inter.s_min)

    chord_all = inter.contact_chords.reshape(-1)
    s_all = inter.contact_s.reshape(-1)
    order = np.lexsort((s_all, chord_all))
    same = chord_all[order][1:] == chord_all[order][:-1]
    minima["contact_spacing_over_s_min"] = float(np.diff(s_all[order])[same].min() / inter.s_min)

    for cls in (lines.CLASS_INTERNAL, lines.CLASS_TAIL):
        name = lines.PIECE_CLASSES[cls]
        minima[f"{name}_piece_over_s_min"] = float(
            table.piece_length[table.piece_class == cls].min() / inter.s_min
        )
    limit = 1.0 - TOLERANCE / inter.s_min
    failed = [key for key, value in minima.items() if value < limit]
    return {"minima": minima, "failed": failed}


def peak_memory_mb() -> float | None:
    try:
        import psutil

        info = psutil.Process().memory_info()
        return float(getattr(info, "peak_wset", info.rss)) / (1024.0 * 1024.0)
    except ImportError:
        return None


def parse_seeds(text: str) -> list[int]:
    seeds: list[int] = []
    for part in text.split(","):
        if "-" in part:
            lo, hi = part.split("-")
            seeds.extend(range(int(lo), int(hi) + 1))
        else:
            seeds.append(int(part))
    return seeds


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n0", type=int, required=True)
    parser.add_argument("--seeds", required=True, help="e.g. 0-19 or 0-3,999")
    parser.add_argument("--out", required=True)
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()

    cfg = config.apply_overrides(
        config.load(args.config), {"points.n0": args.n0, "firing.G": 1.0}
    )
    reference_seed = config.require(cfg, "calibration.reference_seed")
    seeds = [s for s in parse_seeds(args.seeds) if s != reference_seed]

    frozen = None
    delta = None
    builds = []
    reference = {}
    for seed in [reference_seed] + seeds:
        entry = {"seed": seed, "reference": seed == reference_seed}
        started = time.perf_counter()
        try:
            rng = np.random.default_rng(seed)
            geom = geometry.build_geometry(cfg, rng)
            t_geometry = time.perf_counter()
            inter = interior.build_interior(geom, cfg, rng, delta=delta)
            t_interior = time.perf_counter()
            table = lines.build_lines(geom, inter, cfg, frozen=frozen)
            t_lines = time.perf_counter()
        except Exception as exc:  # noqa: BLE001 - an abort is the thing being counted
            entry.update({"built": False, "error": f"{type(exc).__name__}: {exc}"})
            builds.append(entry)
            print(f"seed {seed}: ABORTED {entry['error']}", flush=True)
            if seed == reference_seed:
                break
            continue

        check = check_invariants(inter, table)
        entry.update({
            "built": True,
            "seconds": {
                "geometry": t_geometry - started,
                "interior": t_interior - t_geometry,
                "lines": t_lines - t_interior,
                "total": t_lines - started,
            },
            "invariants": check,
            "mean_contacts_per_point": inter.stats["mean_contacts_per_point"],
            "unconnected_chord_fraction": inter.stats["unconnected_chord_fraction"],
            "core_spacing_adjustments": inter.stats["core_spacing_adjustments"],
            "core_coin_flips": inter.stats["core_coin_flips"],
            "core_coin_flips_fraction_of_core_chords":
                inter.stats["core_coin_flips_fraction_of_core_chords"],
            "core_contact_ends_on_trim_line": inter.stats["core_contact_ends_on_trim_line"],
            "extras_skipped_by_spacing_floor": inter.stats["extras_skipped_by_spacing_floor"],
            "n_lines": table.n_lines,
            "buffer_mb": table.stats["buffer_bytes"] / (1024.0 * 1024.0),
            "rounding_over_threshold": {
                name: value["fraction_over_threshold"]
                for name, value in table.stats["rounding_error"].items()
            },
            "warnings": table.stats.get("warnings", []),
        })
        builds.append(entry)
        print(f"seed {seed}: built in {entry['seconds']['total']:.1f}s, "
              f"invariants {'OK' if not check['failed'] else 'FAILED ' + str(check['failed'])}",
              flush=True)

        if seed == reference_seed:
            frozen = {"dt": table.dt, "bin_steps": table.bin_steps, "n_ref": table.n_ref}
            delta = inter.delta
            reference = {
                "delta_over_r_p": inter.stats["delta_over_r_p"],
                "dt": table.dt,
                "bin_steps": table.bin_steps,
                "n_ref": table.n_ref,
                "timing": table.stats["timing"],
                "pieces": table.n_pieces,
                "lines": table.n_lines,
                "core": {k: v for k, v in inter.stats.items() if k.startswith("core_")},
                "extras_within_delta": inter.stats["extras_within_delta"],
                "extras_accepted": inter.stats["extras_accepted"],
                "extras_skipped_by_spacing_floor":
                    inter.stats["extras_skipped_by_spacing_floor"],
            }

    built = [b for b in builds if b.get("built")]
    payload = {
        "what": "§14 E3 build matrix and §14 E4 reference constants",
        "n0": args.n0,
        "seeds": [b["seed"] for b in builds],
        "aborts": [b["seed"] for b in builds if not b.get("built")],
        "invariant_failures": [b["seed"] for b in built if b["invariants"]["failed"]],
        "build_seconds_mean": float(np.mean([b["seconds"]["total"] for b in built])) if built else None,
        "build_seconds_max": float(np.max([b["seconds"]["total"] for b in built])) if built else None,
        "peak_memory_mb": peak_memory_mb(),
        "reference": reference,
        "builds": builds,
    }
    Path(args.out).write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(f"N0={args.n0}: {len(built)}/{len(builds)} built, aborts {payload['aborts']}, "
          f"invariant failures {payload['invariant_failures']}, "
          f"peak memory {payload['peak_memory_mb']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
