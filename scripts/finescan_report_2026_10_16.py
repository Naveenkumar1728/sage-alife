"""Fine scan of 16 October 2026 (§15.1 P5): summary, crossings, windows, grid options.

    python scripts/finescan_report_2026_10_16.py --out reports/finescan_2026-10-16_summary.json

Reads finished run folders only (the fine scan, and Pilot A2 for the N0 = 2,000
values the D4 rule also uses). Pilot A2 predates the §15.1 P2 network-level tail
rule and the P3 pacemaker report, so for its runs both are recomputed here from
the event logs with the same functions every new run uses. Exploratory; nothing
here counts toward §7.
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

from sage import config, measure, runner  # noqa: E402

FINE = REPO / "runs" / "finescan_2026-10-16"
A2 = REPO / "runs" / "pilotA2_2026-10-14"
WINDOW_LOW, WINDOW_HIGH = 0.95, 1.00
SPACING = 0.025  # §15.1 P5: the criterion-4 preview spacing
D4_LOW_ANCHOR, D4_MARGIN, D4_MAX = 0.85, 0.25, 25  # §15 D4


def row_for(folder: Path, spec, root: Path, cfg) -> dict:
    measured = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))
    status = runner.read_status(folder)
    driven = int(status["driven_limit"])
    with np.load(folder / "series.npz") as archive:
        n_bins = int(archive["activity"].shape[0])
    if "pacemakers" in measured:
        quiet = measured["undriven_tail"]["network_quiet"]
        pace = measured["pacemakers"]
        without = pace["m_direct_without_pacemakers"]["m"]
        n_pace = pace["count"]
        share = pace["share_of_driven_events"]
        recomputed = False
    else:  # Pilot A2: recompute P2 and P3 from the event log
        bins_per = json.loads((root / f"reference_N{spec.n0}.json").read_text(
            encoding="utf-8"))["bin_steps"]
        events = runner.read_events(folder)
        event_bins = events[:, 1] // bins_per
        in_tail = event_bins >= driven
        quiet = measure.network_quiet(
            events[in_tail, 0], event_bins[in_tail] - driven, n_bins - driven, spec.n0,
            window=config.require(cfg, "measure.network_quiet_bins"),
            max_fraction=config.require(cfg, "measure.network_quiet_fraction"))
        with np.load(folder / "series.npz") as archive:
            activity, poked = archive["activity"], archive["poked"]
        pace = runner._pacemaker_summary(cfg, spec, activity, poked, events, event_bins,
                                         driven, n_bins - driven, None,
                                         config.require(cfg, "measure.transient_fraction"))
        without = pace["m_direct_without_pacemakers"]["m"]
        n_pace = pace["count"]
        share = pace["share_of_driven_events"]
        recomputed = True
    ratio = measured["branching_ratio"]
    return {
        "source": root.name, "n0": spec.n0, "G": float(spec.gain),
        "m_direct": measured["m_direct"]["m"],
        "m_direct_ci": [measured["m_direct"].get("ci_low"), measured["m_direct"].get("ci_high")],
        "m_direct_without_pacemakers": without,
        "firing_fraction": measured["mean_firing_fraction"],
        "fraction_of_ceiling": measured["saturation"]["fraction_of_ceiling"],
        "saturated": measured["saturation"]["saturated"],
        "network_quiet_onset_bins": quiet["onset_bins"],
        "self_sustaining_network": quiet["self_sustaining"],
        "largest_distinct_points_in_a_stretch": quiet["largest_distinct_points_in_a_stretch"],
        "raw_firing_persistence_bins": measured["undriven_tail"]["firing_persistence_bins"],
        "pacemakers": n_pace, "pacemaker_share_of_driven_events": share,
        "m_hat": ratio.get("m"),
        "m_hat_valid": ratio.get("diagnostics", {}).get("validity", {}).get("valid"),
        "m_hat_flagged": measured["m_comparison"].get("flagged"),
        "p2_p3_recomputed_from_events": recomputed,
    }


def collect(cfg) -> list[dict]:
    rows = []
    for root in (FINE, A2):
        for spec in runner.load_queue(root):
            if spec.scaled_gains:
                continue
            rows.append(row_for(Path(spec.folder), spec, root, cfg))
    return rows


def crossing(rows, target):
    rows = sorted(rows, key=lambda r: r["G"])
    for a, b in zip(rows, rows[1:]):
        if a["m_direct"] < target <= b["m_direct"]:
            slope = (b["m_direct"] - a["m_direct"]) / (b["G"] - a["G"])
            return {"G": a["G"] + (target - a["m_direct"]) / slope, "between": [a["G"], b["G"]],
                    "local_slope_per_unit_G": slope}
    return None


def window(rows):
    inside = [r["G"] for r in sorted(rows, key=lambda r: r["G"])
              if WINDOW_LOW <= r["m_direct"] < WINDOW_HIGH and not r["saturated"]]
    gains = sorted(r["G"] for r in rows)
    positions = [gains.index(g) for g in inside]
    contiguous = positions == list(range(positions[0], positions[-1] + 1)) if positions else None
    return {"values": inside, "contiguous_on_the_scan": contiguous}


def on_spacing(low, high):
    return [round(low + k * SPACING, 4)
            for k in range(int(round((high - low) / SPACING)) + 1)]


def criterion2_preview(rows, window_values):
    low = min(window_values) if window_values else None
    out = []
    for r in sorted(rows, key=lambda r: r["G"]):
        if low is not None and r["G"] < low:
            onset = r["network_quiet_onset_bins"]
            out.append({"G": r["G"], "m_direct": r["m_direct"], "quiet_onset_bins": onset,
                        "quiet_within_50": onset is not None and onset <= 50,
                        "pacemakers": r["pacemakers"]})
    return out


def d4_as_written(rows):
    low_anchor = max(r["G"] for r in rows if r["m_direct"] < D4_LOW_ANCHOR)
    hot = min(r["G"] for r in rows if r["saturated"] or r["self_sustaining_network"])
    return {"highest_G_with_m_direct_below_0.85": low_anchor,
            "lowest_saturated_or_network_self_sustaining_G": hot,
            "span": [round(low_anchor - D4_MARGIN, 4), round(hot + D4_MARGIN, 4)]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()
    cfg = config.load(args.config)
    rows = collect(cfg)

    by_size = {}
    for n0 in (2000, 5000):
        fine = [r for r in rows if r["n0"] == n0 and r["source"] == FINE.name]
        allr = {r["G"]: r for r in rows if r["n0"] == n0}  # fine scan wins on duplicates
        for r in fine:
            allr[r["G"]] = r
        combined = sorted(allr.values(), key=lambda r: r["G"])
        win = window(fine)
        sat = [r["G"] for r in combined if r["saturated"]]
        by_size[n0] = {
            "crossing_0.95": crossing(fine, WINDOW_LOW),
            "crossing_1.00": crossing(fine, WINDOW_HIGH),
            "crossing_0.95_without_pacemakers": crossing(
                [dict(r, m_direct=r["m_direct_without_pacemakers"]) for r in fine], WINDOW_LOW),
            "max_m_direct": max(r["m_direct"] for r in fine),
            "lowest_saturated_G": min(sat) if sat else None,
            "window_on_the_scan": win,
            "criterion_2_preview": criterion2_preview(combined, win["values"]),
            "d4_as_written": d4_as_written(combined) if n0 == 2000 else None,
        }
    w2, w5 = by_size[2000]["window_on_the_scan"]["values"], by_size[5000]["window_on_the_scan"][
        "values"]
    shared_measured = sorted(set(w2) & set(w5))
    inferred_5000 = on_spacing(min(w5), max(w5)) if w5 else []
    shared_at_spacing = sorted(set(w2) & set(inferred_5000))
    payload = {
        "what": "Fine scan of 16 Oct 2026 (§15.1 P5). Exploratory; never counts toward §7.",
        "ci_note_m_direct": "5,000-bin intervals are indicative only (§15.1 P4, OQ-67)",
        "by_size": by_size,
        "criterion_4_preview": {
            "window_N2000": w2, "window_N5000_measured_at_0.05": w5,
            "shared_measured_at_both": shared_measured,
            "shared_at_0.025_spacing_assuming_N5000_window_is_its_measured_range":
                shared_at_spacing,
        },
        "rows": sorted(rows, key=lambda r: (r["n0"], r["G"], r["source"])),
    }
    Path(args.out).write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(json.dumps({k: payload[k] for k in ("by_size", "criterion_4_preview")}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
