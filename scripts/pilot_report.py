"""Phase A pilot: completeness check and per-G summary (CLAUDE.md §6; §14 E8).

    python scripts/pilot_report.py --root runs --out reports/pilot_A_summary.json

Reads finished run folders only. It runs nothing and changes nothing in them.
The pilot is exploratory and never counts toward §7.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

EXPECTED_FILES = (
    "config.resolved.json", "config.source.toml", "seeds.json", "provenance.json",
    "status.json", "series.npz", "events.i64", "snapshot.npz", "measurement.json",
    "structure_report.json", "viz_data.json",
)
EVENT_ROW_BYTES = 3 * 8


def check_run(spec: dict) -> tuple[dict, list[str]]:
    """One run's summary row and the list of things wrong with it."""
    folder = Path(spec["folder"])
    problems: list[str] = []
    row = {"run_id": spec["run_id"], "mode": spec["mode"], "G": spec["gain"],
           "folder": str(folder)}
    if not folder.is_dir():
        return row, ["run folder missing"]
    for name in EXPECTED_FILES:
        if not (folder / name).is_file():
            problems.append(f"missing {name}")
    if problems:
        return row, problems

    status = json.loads((folder / "status.json").read_text(encoding="utf-8"))
    provenance = json.loads((folder / "provenance.json").read_text(encoding="utf-8"))
    measured = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))
    expected_bins = (spec["bins_after_transient"] + spec["bins_after_transient"] // 9
                     + spec["tail_bins"])

    if status.get("state") != "done":
        problems.append(f"state is {status.get('state')!r}")
    if status.get("bins_done") != expected_bins or status.get("total_bins") != expected_bins:
        problems.append(f"bins {status.get('bins_done')} of {status.get('total_bins')}, "
                        f"expected {expected_bins}")
    if status.get("stopped_early"):
        problems.append("stopped early (the pilot never stops early)")
    if "error" in status or "exit_code" in status:
        problems.append(f"status records an error: {status.get('error', status.get('exit_code'))}")
    git = provenance["git"]
    if git["dirty"] or not git["complete"]:
        problems.append("recorded tree was not clean")
    if provenance.get("provisional"):
        problems.append(f"provisional settings recorded: {provenance['provisional']}")

    with np.load(folder / "series.npz") as archive:
        activity = archive["activity"]
        poked = archive["poked"]
        blocked = archive["blocked"]
        energy = archive["energy"]
    if activity.shape[0] != expected_bins:
        problems.append(f"series has {activity.shape[0]} bins, expected {expected_bins}")
    if not np.all(np.isfinite(energy)):
        problems.append("stored energy is not finite somewhere")
    event_bytes = (folder / "events.i64").stat().st_size
    if event_bytes != int(activity.sum()) * EVENT_ROW_BYTES:
        problems.append(f"event log holds {event_bytes // EVENT_ROW_BYTES} events, "
                        f"series counts {int(activity.sum())}")
    driven = int(status.get("driven_limit", 0))
    if int(poked[driven:].sum()) != 0:
        problems.append("a poke landed in the undriven tail")
    if measured.get("bins_total") != expected_bins:
        problems.append("measurement.json covers a different number of bins")
    ratio = measured.get("branching_ratio", {})
    if "error" in ratio:
        problems.append(f"m-hat failed: {ratio['error']}")

    tail = measured.get("undriven_tail", {})
    # Runs before 10 Oct 2026 carry "tail_rounding"; later ones "rounding" by class.
    rounding = measured.get("tail_rounding") or {}
    by_class = measured.get("rounding") or {}
    tail_share = rounding.get("share_of_tail_pieces_over_threshold")
    if tail_share is None and "tail" in by_class:
        tail_share = by_class["tail"]["share_of_pieces_over_threshold"]
    internal_share = by_class.get("internal", {}).get("share_of_pieces_over_threshold")
    transient = driven - spec["bins_after_transient"]
    row.update({
        "commit": git["commit"],
        "elapsed_s": status.get("elapsed_s"),
        "ms_per_bin": 1000.0 * status["elapsed_s"] / expected_bins,
        "m_hat": ratio.get("m"),
        "ci_low": ratio.get("ci_low"),
        "ci_high": ratio.get("ci_high"),
        "ci_half_width": ratio.get("ci_half_width"),
        "converged": ratio.get("converged"),
        "tau_bins": ratio.get("tau_bins"),
        "mean_activity_per_bin": ratio.get("diagnostics", {}).get("mean_activity"),
        "mean_firing_fraction": measured.get("mean_firing_fraction"),
        "firing_fraction_after_transient": float(
            activity[transient:driven].mean() / spec["n0"]),
        "events_total": measured.get("events_total"),
        "events_poked": measured.get("events_poked"),
        "pokes_blocked": int(blocked.sum()),
        "firing_persistence_bins": tail.get("firing_persistence_bins"),
        "energy_persistence_bins": tail.get("energy_persistence_bins"),
        "tail_bins": tail.get("bins"),
        "tail_events": int(activity[driven:].sum()),
        "tail_rounding_share": tail_share,
        "internal_rounding_share": internal_share,
        "ci_note": ratio.get("ci_note"),
    })
    return row, problems


def crossing(gains, values, level):
    """First G at which ``values`` reaches ``level``, and the linear interpolation."""
    for index in range(len(gains)):
        if values[index] is not None and values[index] >= level:
            if index == 0:
                return {"level": level, "first_grid_G_at_or_above": gains[0],
                        "interpolated_G": None}
            lo, hi = values[index - 1], values[index]
            frac = (level - lo) / (hi - lo) if hi != lo else 0.0
            return {"level": level, "first_grid_G_at_or_above": gains[index],
                    "last_grid_G_below": gains[index - 1],
                    "interpolated_G": gains[index - 1] + frac * (gains[index] - gains[index - 1])}
    return {"level": level, "first_grid_G_at_or_above": None, "interpolated_G": None}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default="runs")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    root = Path(args.root)
    queue = json.loads((root / "queue.json").read_text(encoding="utf-8"))["runs"]
    rows, failures = [], {}
    for spec in queue:
        row, problems = check_run(spec)
        rows.append(row)
        if problems:
            failures[spec["run_id"]] = problems

    commits = sorted({r.get("commit") for r in rows if r.get("commit")})
    by_mode = {}
    for mode in ("excitable", "linear"):
        mine = sorted((r for r in rows if r["mode"] == mode), key=lambda r: r["G"])
        by_mode[mode] = mine
    excitable = by_mode["excitable"]
    gains = [r["G"] for r in excitable]
    m_values = [r.get("m_hat") for r in excitable]

    structure = json.loads(
        (Path(excitable[0]["folder"]) / "structure_report.json").read_text(encoding="utf-8")
    )
    payload = {
        "what": "Phase A pilot summary. Exploratory; never counts toward §7.",
        "runs_expected": len(queue),
        "runs_clean": len(queue) - len(failures),
        "failures": failures,
        "commits_recorded": commits,
        "crossings_excitable": [crossing(gains, m_values, level) for level in (0.95, 1.0, 1.05)],
        "excitable": excitable,
        "linear": by_mode["linear"],
        "structure": {
            "region_populations": structure["geometry"]["region_populations"],
            "d_nn_measured": structure["geometry"]["d_nn_measured"],
            "d_nn_expected": structure["geometry"]["d_nn_expected"],
            "d_nn_relative_error": structure["geometry"]["d_nn_relative_error"],
            "points_needing_widening": structure["geometry"]["points_needing_widening"],
            "long_fallbacks_to_local": structure["geometry"]["long_fallbacks_to_local"],
            "fraction_long": structure["geometry"]["fraction_long"],
            "thread_length_by_provenance": structure["thread_length_by_provenance"],
            "topology": structure["topology"],
            "mean_contacts_per_point": structure["interior"]["mean_contacts_per_point"],
            "unconnected_chord_fraction": structure["interior"]["unconnected_chord_fraction"],
            "core_coin_flips": structure["interior"]["core_coin_flips"],
            "rounding_error": structure["lines"]["rounding_error"],
            "warnings": structure["lines"].get("warnings", []),
        },
    }
    Path(args.out).write_text(json.dumps(payload, indent=1), encoding="utf-8")

    print(f"{payload['runs_clean']} of {len(queue)} runs clean; commits {commits}")
    for run_id, problems in failures.items():
        print(f"  PROBLEM {run_id}: {'; '.join(problems)}")
    for mode in ("excitable", "linear"):
        print(f"\n{mode}:  G | m_hat [ci] | firing frac | firing persist | energy persist"
              f" | tail events | ms/bin")
        for r in by_mode[mode]:
            if r.get("m_hat") is None:
                print(f"  {r['G']:>5}  (no measurement)")
                continue
            print(f"  {r['G']:>5} | {r['m_hat']:.4f} [{r['ci_low']:.4f}, {r['ci_high']:.4f}]"
                  f" | {r['firing_fraction_after_transient']:.4%} | "
                  f"{r['firing_persistence_bins']:>4} | {r['energy_persistence_bins']:>4} | "
                  f"{r['tail_events']:>7} | {r['ms_per_bin']:.0f}")
    for item in payload["crossings_excitable"]:
        print(item)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
