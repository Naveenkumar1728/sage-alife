"""§15.2 T2/T3: validate the own-echo test and classify the existing pilot data.

    python scripts/layout_validation_2026_10_18.py --n0 2000 [5000] \\
        --out reports/layout_validation_2026-10-18.json

Report only. Reads the finished Pilot A2 and fine-scan runs (seed 0); computes the
layout tests of seed 0 at each N0 asked for (cached in
``runs/layout_cache_2026-10-18``, git-ignored) with the same code a Phase C run
uses (``runner.get_layout``).

Per run:
* T2 validation -- the lone pacemakers the layout predicts at that G against the
  pacemakers observed in the tail (§15.1 P3): hits, misses, false alarms;
* a group test (diagnostic): the observed pacemakers made the only excitable
  points, every other point passive, each struck once; how many keep firing for
  200 bins (they cannot be lone if only the group sustains them);
* the draft T3 classification of the undriven tail (non-lone activity;
  dies / slow_fade / holds against the passive fade time), and the same with the
  observed P3 pacemakers removed instead, for comparison.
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

from sage import config, echo, measure, runner, sim  # noqa: E402

A2 = REPO / "runs" / "pilotA2_2026-10-14"
FINE = REPO / "runs" / "finescan_2026-10-16"
CACHE = REPO / "runs" / "layout_cache_2026-10-18"
GROUP_BINS = 200


def group_test(geom, table, cfg, points, gain, bins):
    if not points:
        return {"group": 0, "still_firing": 0}
    run_cfg = config.apply_overrides(cfg, {"firing.mode": "excitable", "firing.G": gain})
    engine = sim.build_sim(geom, table, run_cfg, poke_seed=1, r_poke=0.0)
    engine.point_theta = np.full(geom.n_points, np.inf)
    engine.point_theta[list(points)] = -1.0
    cap = 4 * geom.n_points
    ev = (np.zeros(cap, np.int64), np.zeros(cap, np.int64), np.zeros(cap, np.int8))
    engine.advance(1, ev)
    engine.point_theta[list(points)] = geom.point_theta[list(points)]
    last_half = set()
    total = bins * table.bin_steps
    done = 0
    while done < total:
        step = min(table.bin_steps * 10, total - done)
        n, _ = engine.advance(step, ev)
        done += step
        if done > total // 2:
            last_half.update(ev[0][:n].tolist())
    return {"group": len(points), "still_firing": len(last_half & set(points))}


def classify(events, ebins, driven, tail_bins, n0, cfg, removed, fast):
    keep = (ebins >= driven) & ~np.isin(events[:, 0], list(removed))
    quiet = measure.network_quiet(
        events[keep, 0], ebins[keep] - driven, tail_bins, n0,
        window=config.require(cfg, "measure.network_quiet_bins"),
        max_fraction=config.require(cfg, "measure.network_quiet_fraction"))
    return {"onset": quiet["onset_bins"], "class": measure.classify_tail(quiet["onset_bins"], fast),
            "largest_distinct": quiet["largest_distinct_points_in_a_stretch"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n0", type=int, nargs="+", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()
    cfg = config.load(args.config)
    theta = config.require(cfg, "firing.theta")
    out = {"what": "§15.2 T2 validation and T3 draft classification. Report only; seed 0.",
           "sizes": {}}
    for n0 in args.n0:
        specs = {}
        for root in (FINE, A2):  # the fine scan wins on duplicate runs
            for spec in runner.load_queue(root):
                if spec.n0 == n0 and spec.mode == "excitable" and not spec.scaled_gains:
                    specs.setdefault(round(spec.gain, 4), (spec, root))
        any_spec, any_root = next(iter(specs.values()))
        frozen = runner.get_reference_constants(any_root, cfg, n0)
        started = time.monotonic()
        layout = runner.get_layout(CACHE, cfg, any_spec, frozen, workers=args.workers)
        minutes = (time.monotonic() - started) / 60
        geom, _, table = runner.build_substrate(runner._run_config(cfg, any_spec), any_spec, frozen)
        rows = []
        for gain in sorted(specs):
            spec, root = specs[gain]
            folder = Path(spec.folder)
            driven = int(runner.read_status(folder)["driven_limit"])
            with np.load(folder / "series.npz") as archive:
                n_bins = int(archive["activity"].shape[0])
            tail_bins = n_bins - driven
            events = runner.read_events(folder)
            ebins = events[:, 1] // table.bin_steps
            observed = set(measure.pacemakers(events[ebins >= driven, 0], n0,
                                              config.require(cfg, "measure.pacemaker_min_tail_events")).tolist())
            lone = set(echo.lone_pacemakers(layout["echo"], geom.point_theta, gain, theta).tolist())
            measured = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))
            row = {
                "G": gain, "source": root.name,
                "m_direct": measured["m_direct"]["m"],
                "saturated": measured["saturation"]["saturated"],
                "observed_pacemakers": len(observed), "lone_predicted": len(lone),
                "hits": len(lone & observed), "misses": len(observed - lone),
                "false_alarms": len(lone - observed),
                "draft_layout": classify(events, ebins, driven, tail_bins, n0, cfg, lone,
                                         int(layout["fast_bins"])),
                "comparison_observed_p3_removed": classify(events, ebins, driven, tail_bins, n0,
                                                           cfg, observed, int(layout["fast_bins"])),
            }
            if 0 < len(observed) <= 300:
                row["group_test"] = group_test(geom, table, cfg, sorted(observed), gain, GROUP_BINS)
            rows.append(row)
            print(json.dumps({k: row[k] for k in ("G", "observed_pacemakers", "lone_predicted",
                                                  "hits", "misses", "false_alarms")}
                             | {"class": row["draft_layout"]["class"],
                                "onset": row["draft_layout"]["onset"],
                                "group": row.get("group_test")}), flush=True)
        out["sizes"][str(n0)] = {
            "layout_minutes": minutes,
            "fast_bins": int(layout["fast_bins"]),
            "fade_bins_sample": np.asarray(layout["fade_bins"]).astype(int).tolist(),
            "echo_window_end_steps": int(layout["echo_window_end_steps"]),
            "echo_quantiles": np.quantile(layout["echo"], [0, 0.05, 0.5, 0.95, 1]).tolist(),
            "rows": rows,
        }
    Path(args.out).write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
