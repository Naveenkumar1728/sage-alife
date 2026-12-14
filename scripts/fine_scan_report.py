"""Fine scan and F1(d): check and summarise the exploratory runs of 10 October 2026.

    python scripts/fine_scan_report.py --root runs/explore_2026-10-10 --pilot runs \\
        --out reports/fine_scan_summary.json

Reads finished run folders only. Exploratory; nothing here counts toward §7.

*Time to ignition* is the first bin in which at least half as many points fire
as the ceiling allows (bin_steps / (n_ref + 1) of all points). "Never" means no
bin of the run reached that.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
for entry in (str(REPO), str(REPO / "scripts")):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from sage import runner  # noqa: E402
import pilot_report  # noqa: E402

IGNITION_FRACTION_OF_CEILING = 0.5


def ignition(folder: Path, n0: int, ceiling: float) -> dict:
    with np.load(folder / "series.npz") as archive:
        activity = archive["activity"]
        poked = archive["poked"]
    status = json.loads((folder / "status.json").read_text(encoding="utf-8"))
    driven = int(status["driven_limit"])
    level = IGNITION_FRACTION_OF_CEILING * ceiling * n0
    above = np.flatnonzero(activity >= level)
    beyond = activity[:driven] - poked[:driven]
    return {
        "ignition_bin": int(above[0]) if above.size else None,
        "bins_at_or_above_half_ceiling": int(above.size),
        "max_events_in_a_bin": int(activity.max()),
        "max_fraction_of_ceiling": float(activity.max() / (ceiling * n0)),
        "largest_non_poke_count_in_a_bin_before_ignition": int(
            beyond[: (above[0] if above.size else driven)].max()),
        "driven_bins": driven,
    }


def compare_scaled(scaled_folder: Path, pilot_specs: list[dict]) -> list[dict]:
    """§14 F1(d): each G of the scaled run against the pilot's direct linear run."""
    rows = []
    for spec in sorted(pilot_specs, key=lambda s: s["gain"]):
        direct = Path(spec["folder"])
        mine = runner.scaled_folder(scaled_folder, spec["gain"])
        row = {"G": spec["gain"], "scaled_folder_exists": mine.is_dir()}
        if not mine.is_dir():
            rows.append(row)
            continue
        events_direct = runner.read_events(direct)
        events_scaled = runner.read_events(mine)
        same_shape = events_direct.shape == events_scaled.shape
        identical = bool(same_shape and np.array_equal(events_direct, events_scaled))
        row.update({
            "events_direct": int(events_direct.shape[0]),
            "events_scaled": int(events_scaled.shape[0]),
            "event_trains_identical": identical,
        })
        if not identical:
            # Size of the difference, as sets of (point, step, poked) rows.
            a = {tuple(r) for r in events_direct.tolist()}
            b = {tuple(r) for r in events_scaled.tolist()}
            row["only_in_direct"] = len(a - b)
            row["only_in_scaled"] = len(b - a)
            both = sorted(a ^ b, key=lambda r: r[1])
            row["first_differing_step"] = int(both[0][1]) if both else None
        with np.load(direct / "series.npz") as d, np.load(mine / "series.npz") as s:
            row["activity_identical"] = bool(np.array_equal(d["activity"], s["activity"]))
            row["per_region_identical"] = bool(np.array_equal(d["per_region"], s["per_region"]))
            scale = np.maximum(np.abs(d["energy"]), 1e-300)
            row["energy_max_relative_difference"] = float(
                np.max(np.abs(d["energy"] - s["energy"]) / scale))
        m_direct = json.loads((direct / "measurement.json").read_text(encoding="utf-8"))
        m_scaled = json.loads((mine / "measurement.json").read_text(encoding="utf-8"))
        row["m_hat_direct"] = m_direct["branching_ratio"].get("m")
        row["m_hat_scaled"] = m_scaled["branching_ratio"].get("m")
        row["m_hat_identical"] = (
            m_direct["branching_ratio"].get("m") == m_scaled["branching_ratio"].get("m")
            and m_direct["branching_ratio"].get("ci_low")
            == m_scaled["branching_ratio"].get("ci_low")
        )
        for key in ("firing_persistence_bins", "energy_persistence_bins"):
            row[f"{key}_identical"] = (
                m_direct["undriven_tail"][key] == m_scaled["undriven_tail"][key]
            )
        rows.append(row)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", required=True)
    parser.add_argument("--pilot", default="runs")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    root, pilot_root = Path(args.root), Path(args.pilot)
    queue = json.loads((root / "queue.json").read_text(encoding="utf-8"))["runs"]
    pilot_queue = json.loads((pilot_root / "queue.json").read_text(encoding="utf-8"))["runs"]
    reference = json.loads((root / "reference_N2000.json").read_text(encoding="utf-8"))
    pilot_reference = json.loads(
        (pilot_root / "reference_N2000.json").read_text(encoding="utf-8"))
    ceiling = reference["bin_steps"] / (reference["n_ref"] + 1)

    fine, failures = [], {}
    scaled_spec = None
    for spec in queue:
        if spec.get("scaled_gains"):
            scaled_spec = spec
            continue
        row, problems = pilot_report.check_run(spec)
        if problems:
            failures[spec["run_id"]] = problems
        else:
            row.update(ignition(Path(spec["folder"]), spec["n0"], ceiling))
        fine.append(row)
    fine.sort(key=lambda r: r["G"])

    # The pilot's neighbours, for the same table.
    neighbours = []
    for spec in pilot_queue:
        if spec["mode"] == "excitable" and spec["gain"] in (1.5, 1.75, 2.0, 2.25):
            row, _ = pilot_report.check_run(spec)
            row.update(ignition(Path(spec["folder"]), spec["n0"], ceiling))
            neighbours.append(row)

    f1d = None
    if scaled_spec is not None:
        status = json.loads(
            (Path(scaled_spec["folder"]) / "status.json").read_text(encoding="utf-8"))
        rows = compare_scaled(
            Path(scaled_spec["folder"]),
            [s for s in pilot_queue if s["mode"] == "linear"],
        )
        f1d = {
            "run_id": scaled_spec["run_id"],
            "state": status.get("state"),
            "elapsed_s": status.get("elapsed_s"),
            "gains_compared": len(rows),
            "all_event_trains_identical": all(r.get("event_trains_identical") for r in rows),
            "all_activity_identical": all(r.get("activity_identical") for r in rows),
            "all_m_hat_identical": all(r.get("m_hat_identical") for r in rows),
            "largest_energy_relative_difference": max(
                r.get("energy_max_relative_difference", 0.0) for r in rows),
            "events_compared": int(sum(r.get("events_direct", 0) for r in rows)),
            "rows": rows,
        }

    payload = {
        "what": "Fine scan and F1(d), 10 October 2026. Exploratory; never counts.",
        "same_frozen_constants_as_the_pilot": reference == pilot_reference,
        "ceiling_firing_fraction": ceiling,
        "ignition_rule": "first bin with at least half the ceiling's worth of points firing",
        "failures": failures,
        "fine_scan": fine,
        "pilot_neighbours": sorted(neighbours, key=lambda r: r["G"]),
        "f1d": f1d,
    }
    Path(args.out).write_text(json.dumps(payload, indent=1), encoding="utf-8")

    print(f"same frozen constants as the pilot: {payload['same_frozen_constants_as_the_pilot']}; "
          f"failures: {failures}")
    print("   G | m_hat [ci] | firing frac | not-poked share | fire persist | energy persist"
          " | ignition bin | max/ceiling | ms/bin")
    for r in sorted(fine + neighbours, key=lambda r: r["G"]):
        driven_events = r["events_total"] - r["tail_events"]
        share = (driven_events - r["events_poked"]) / driven_events
        print(f"  {r['G']:>6} | {r['m_hat']:.4f} [{r['ci_low']:.3f}, {r['ci_high']:.3f}] | "
              f"{r['firing_fraction_after_transient']:.4%} | {share:.4f} | "
              f"{r['firing_persistence_bins']:>4} | {r['energy_persistence_bins']:>4} | "
              f"{r['ignition_bin']} | {r['max_fraction_of_ceiling']:.3f} | {r['ms_per_bin']:.0f}"
              f" | commit {r['commit'][:7]}")
    if f1d:
        print(f"F1(d): {f1d['gains_compared']} G values, {f1d['events_compared']} events; "
              f"event trains identical: {f1d['all_event_trains_identical']}; activity identical: "
              f"{f1d['all_activity_identical']}; m_hat identical: {f1d['all_m_hat_identical']}; "
              f"largest energy difference {f1d['largest_energy_relative_difference']:.2e}; "
              f"run took {f1d['elapsed_s']:.0f}s")
        for r in f1d["rows"]:
            if not r.get("event_trains_identical"):
                print("  DIFFERS", r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
