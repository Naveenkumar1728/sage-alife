"""Pilot A2 (CLAUDE.md §15 D5): summarise the finished runs, and propose a Phase B grid.

    python scripts/pilot_a2_report.py --root runs/pilotA2_2026-10-14 \\
        --out reports/pilot_A2_summary.json

Reads finished run folders only. Exploratory; nothing here counts toward §7.

Per G: m_direct with its interval (§15 D2, N1 -- provisional, OQ-67), m-hat with
its interval and validity (§15 D2), the disagreement flag (|m_direct - m-hat| >
0.05), firing fraction against the ceiling and the saturation flag (§15 D3),
the undriven tail (firing persistence, self-sustaining, energy persistence) and
the ignition time: the first bin in which at least half as many points fire as
the ceiling allows (the 10 Oct fine-scan definition). "None" = never.

The crossing (OQ-62) is computed for N0 = 2,000 and, by the same rule, for the
five N0 = 5,000 runs. The Phase B grid proposal follows §15 D4; its free choices
(the candidate step sizes, the coarse step) are a proposal for the author.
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

from sage import runner  # noqa: E402

IGNITION_FRACTION_OF_CEILING = 0.5
WINDOW_LOW, WINDOW_HIGH = 0.95, 1.00
GRID_LOW_ANCHOR = 0.85  # §15 D4
GRID_MARGIN = 0.25  # §15 D4
GRID_MAX = 25  # §15 D4
FINE_STEP_CANDIDATES = (0.1, 0.05, 0.025, 0.02, 0.01, 0.005)  # proposal
COARSE_STEP = 0.25  # proposal


def _row(folder: Path, spec: dict, driven: int, ceiling: float) -> dict:
    measured = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))
    with np.load(folder / "series.npz") as archive:
        activity = archive["activity"]
    n0 = spec["n0"]
    above = np.flatnonzero(activity[:driven] >= IGNITION_FRACTION_OF_CEILING * ceiling * n0)
    direct = measured["m_direct"]
    ratio = measured["branching_ratio"]
    tail = measured.get("undriven_tail", {})
    sat = measured["saturation"]
    return {
        "G": float(measured["G"]), "n0": n0, "mode": spec["mode"],
        "m_direct": direct.get("m"), "m_direct_ci": [direct.get("ci_low"), direct.get("ci_high")],
        "m_hat": ratio.get("m"), "m_hat_ci": [ratio.get("ci_low"), ratio.get("ci_high")],
        "m_hat_valid": ratio.get("diagnostics", {}).get("validity", {}).get("valid"),
        "m_hat_amplitude_over_se": ratio.get("diagnostics", {}).get("validity", {}).get(
            "amplitude_over_stderr"),
        "disagreement_flagged": measured["m_comparison"].get("flagged"),
        "firing_fraction": measured["mean_firing_fraction"],
        "fraction_of_ceiling": sat["fraction_of_ceiling"],
        "saturated": sat["saturated"],
        "firing_persistence_bins": tail.get("firing_persistence_bins"),
        "self_sustaining": tail.get("self_sustaining"),
        "energy_persistence_bins": tail.get("energy_persistence_bins"),
        "ignition_bin": int(above[0]) if above.size else None,
        "events_total": measured["events_total"], "events_poked": measured["events_poked"],
    }


def collect(root: Path) -> dict:
    queue = runner.load_queue(root)
    out = {"A2a": [], "A2a_linear": [], "A2b": [], "A2c": []}
    for spec in queue:
        folder = Path(spec.folder)
        status = runner.read_status(folder)
        driven = int(status["driven_limit"])
        constants = json.loads((root / f"reference_N{spec.n0}.json").read_text(encoding="utf-8"))
        ceiling = constants["bin_steps"] / (constants["n_ref"] + 1)
        as_dict = {"n0": spec.n0, "mode": spec.mode}
        if spec.scaled_gains:
            for gain in spec.scaled_gains:
                out["A2a_linear"].append(_row(runner.scaled_folder(folder, gain), as_dict, driven,
                                              ceiling))
        else:
            out[spec.leg].append(_row(folder, as_dict, driven, ceiling))
    for rows in out.values():
        rows.sort(key=lambda r: r["G"])
    return out


def _records(rows):
    return {r["G"]: {"m_direct": r["m_direct"], "saturated": r["saturated"],
                     "self_sustaining": r["self_sustaining"]} for r in rows}


def crossing(rows, hi):
    return runner.a2_crossing(_records(rows), hi)


def _interp(g1, m1, g2, m2, target):
    if m2 == m1:
        return g1
    return g1 + (target - m1) * (g2 - g1) / (m2 - m1)


def _window_estimate(rows, high_anchor):
    """Where m_direct is expected to sit in [0.95, 1.00) and not be saturated,
    by linear interpolation between neighbouring runs; and the local slope there."""
    rows = sorted(rows, key=lambda r: r["G"])
    below = [r for r in rows if r["m_direct"] < WINDOW_LOW]
    if not below:
        return None
    last_low = below[-1]
    later = [r for r in rows if r["G"] > last_low["G"]]
    if not later:
        return None
    nxt = later[0]
    slope = (nxt["m_direct"] - last_low["m_direct"]) / (nxt["G"] - last_low["G"])
    g95 = _interp(last_low["G"], last_low["m_direct"], nxt["G"], nxt["m_direct"], WINDOW_LOW)
    g100 = g95 + (WINDOW_HIGH - WINDOW_LOW) / slope if slope > 0 else float("inf")
    return {"slope_dm_dG": slope, "slope_between": [last_low["G"], nxt["G"]],
            "G_at_0.95": g95, "G_at_1.00_or_upper_anchor": min(g100, high_anchor),
            "expected_width": max(0.0, min(g100, high_anchor) - g95)}


def _grid(low_anchor, high_anchor, rows):
    lower, upper = round(low_anchor - GRID_MARGIN, 4), round(high_anchor + GRID_MARGIN, 4)
    est = _window_estimate(rows, high_anchor)
    out = {"low_anchor": low_anchor, "high_anchor": high_anchor, "span": [lower, upper],
           "window_estimate": est}
    if lower >= upper:
        out.update({"grid": None, "note": "the span is empty (lower end above upper end)"})
        return out
    if est is None or not (lower <= est["G_at_0.95"] <= upper):
        out.update({"grid": None,
                    "note": "the expected window (m_direct 0.95-1.00, not saturated) lies "
                            "outside the span the rule gives"})
        return out
    fine = [st for st in FINE_STEP_CANDIDATES if st <= est["expected_width"] / 2]
    if not fine:
        out.update({"grid": None, "note": "no candidate step puts 2 values in the window"})
        return out
    step = fine[0]
    start = max(lower, np.floor(round((est["G_at_0.95"] - GRID_MARGIN) / step, 6)) * step)
    stop = min(upper, np.ceil(round(high_anchor / step, 6)) * step)
    values = set(np.round(np.arange(start, stop + step / 2, step), 4).tolist())
    values |= set(np.round(np.arange(lower, start, COARSE_STEP), 4).tolist())
    values |= set(np.round(np.arange(upper, stop, -COARSE_STEP), 4).tolist())
    grid = sorted(float(g) for g in values if g > 0)
    out.update({"grid": grid, "n_values": len(grid), "fits_25": len(grid) <= GRID_MAX,
                "fine_step": step, "fine_region": [float(start), float(stop)],
                "coarse_step": COARSE_STEP})
    return out


def propose_grid(rows) -> dict:
    """§15 D4 on the N0 = 2,000 excitable runs (coarse and fine together), as written;
    and, for information only, with saturated runs alone as the upper anchor."""
    rows = sorted(rows, key=lambda r: r["G"])
    low_anchor = max(r["G"] for r in rows if r["m_direct"] < GRID_LOW_ANCHOR)
    hot = min(r["G"] for r in rows if r["saturated"] or r["self_sustaining"])
    saturated = min(r["G"] for r in rows if r["saturated"])
    return {
        "as_written": _grid(low_anchor, hot, rows),
        "information_only_saturated_as_upper_anchor": _grid(low_anchor, saturated, rows),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    root = Path(args.root)
    data = collect(root)
    stage_b = json.loads((root / "a2_stage_b.json").read_text(encoding="utf-8"))
    stage_c = json.loads((root / "a2_stage_c.json").read_text(encoding="utf-8"))
    n2000 = data["A2a"] + data["A2b"]
    hi_5000 = max(r["G"] for r in data["A2c"])
    payload = {
        "what": "Pilot A2 (§15 D5). Exploratory; never counts toward §7.",
        "ci_note_m_direct": "provisional (§15 N1); validation misses the per-cell rule (OQ-67)",
        "ci_note_m_hat": "nominal 95% interval; measured coverage about 93% (E7 re-run)",
        "energy_note": "stored energy is computed on the collapsed stub representation (§13 D2)",
        "reference_constants": {n: json.loads((root / f"reference_N{n}.json").read_text(
            encoding="utf-8")) for n in (2000, 5000)},
        "stage_b_plan": stage_b, "stage_c_plan": stage_c,
        "crossing_N2000": stage_c,
        "crossing_N5000_same_rule": crossing(data["A2c"], hi_5000),
        "grid_proposal": propose_grid(n2000),
        "rows": data,
    }
    Path(args.out).write_text(json.dumps(payload, indent=1, default=float), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("stage_b_plan", "stage_c_plan",
                                                "crossing_N5000_same_rule", "grid_proposal")},
                     indent=1, default=float))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
