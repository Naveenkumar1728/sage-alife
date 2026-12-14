"""Stage 2a dev runs, 28 Oct 2026 (STAGE2_SPEC.md §3 item 3). DEV ONLY: nothing here counts.

Three short runs at N0 = 2,000 on the pilot layout (seed 0; the Phase C seeds
1-3 are kept unseen), starting at G = 1.25, 1.6 and 2.0 (below, near and above
the Stage 1 edge on this layout). A6 is on with the PROPOSED target (0.4 per
time unit at N0 = 2,000), floor 0.25 x theta and ceiling 4 x theta.

The proposed speed (tau_theta = 10,000 time units) would need about 250,000 bins
to settle, far beyond a 20-minute budget. So each run has three phases:

1. preview, 12,000 driven bins with BOTH A6 timescales 40 x shorter than proposed
   (tau_theta 250, tau_rate 0.625 time units; their ratio kept at 400). This is a
   dev shortcut to look at the settled state cheaply. It is not a proposal, and
   no real run would ever switch speeds.
2. 1,000 driven bins at the proposed timescales (tau_theta 10,000, tau_rate 25);
3. the 2,000-bin undriven tail, A6 still running at the proposed timescales.

Usage: python scripts/stage2a_dev_2026_10_28.py [out_dir]
Writes one npz per run plus summary.json into out_dir
(default runs/stage2a_dev_2026-10-28, git-ignored).
"""

from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
warnings.filterwarnings("ignore")

from sage import config, measure, provenance, runner, sim  # noqa: E402

N0 = 2000
SEED = 0
GAINS = (1.25, 1.6, 2.0)
R_POKE = 20.0
TARGET = 0.4  # proposed: 40 x R_POKE / N0, so that m = 1 - R_POKE / (N0 x TARGET) = 0.975
FLOOR, CEILING = 0.25, 4.0
TAU_THETA, TAU_RATE = 10_000.0, 25.0  # proposed
SPEEDUP = 40.0  # dev shortcut for the preview phase only
PREVIEW_BINS, PROPOSED_DRIVEN_BINS, TAIL_BINS = 12_000, 1_000, 2_000
SNAP_EVERY = 100  # bins between threshold snapshots
FAST_BINS = 40  # passive fade time at N0 = 2,000 (PREREGISTRATION.md, frozen)
QUIET_WINDOW, QUIET_FRACTION = 10, 0.01
PACEMAKER_RATE = 0.1  # per bin (§15.3 U1)

FROZEN = REPO / "runs" / "phaseC" / "reference_N2000.json"
# Stage 1 runs on the same layout (seed 0, N0 = 2,000), A6 off, for comparison.
STAGE1_RUNS = {1.25: "runs/pilotA2_2026-10-14", 1.6: "runs/finescan_2026-10-16",
               2.0: "runs/finescan_2026-10-16"}


def _a6(tau_theta: float, tau_rate: float) -> dict:
    return {"homeostasis.enabled": True, "homeostasis.target_rate": TARGET,
            "homeostasis.tau_theta": tau_theta, "homeostasis.tau_rate": tau_rate,
            "homeostasis.floor": FLOOR, "homeostasis.ceiling": CEILING}


def _set_speed(engine, tau_theta: float, tau_rate: float) -> None:
    dt = engine.lines.dt
    engine.homeo_rate_keep = 1.0 - dt / tau_rate
    engine.homeo_rate_add = 1.0 / tau_rate
    engine.homeo_gain = dt / (tau_theta * TARGET)
    engine.homeo_settings = {**engine.homeo_settings, "tau_theta": tau_theta,
                             "tau_rate": tau_rate}


def run_one(gain: float, out_dir: str) -> str:
    cfg = config.load(REPO / "configs" / "baseline.toml")
    frozen = json.loads(FROZEN.read_text())
    spec = runner.RunSpec(run_id=f"dev_G{gain}", leg="stage2a_dev", n0=N0, gain=gain,
                          mode="excitable", seed=SEED, r_poke=R_POKE,
                          bins_after_transient=PREVIEW_BINS, tail_bins=TAIL_BINS,
                          early_stop=False, dev=True, reportable=False)
    run_cfg = config.apply_overrides(runner._run_config(cfg, spec),
                                     _a6(TAU_THETA / SPEEDUP, TAU_RATE / SPEEDUP))
    config.validate(run_cfg, for_run=True)
    runner.check_a6_allowed(run_cfg, spec)
    geom, _, table = runner.build_substrate(run_cfg, spec, frozen)
    engine = sim.build_sim(geom, table, run_cfg, poke_seed=SEED + runner._POKE_SEED_OFFSET)
    n = geom.n_points
    cap = n * 4
    ev = (np.zeros(cap, np.int64), np.zeros(cap, np.int64), np.zeros(cap, np.int8))
    total = PREVIEW_BINS + PROPOSED_DRIVEN_BINS + TAIL_BINS
    activity = np.zeros(total, np.int64)
    poked = np.zeros(total, np.int64)
    snaps, snap_bins, rate_snaps = [], [], []
    hits_at = {}
    ev_point, ev_bin = [], []
    started = time.perf_counter()
    for b in range(total):
        if b == PREVIEW_BINS:
            hits_at["preview_end"] = engine.homeo_hits.copy()
            _set_speed(engine, TAU_THETA, TAU_RATE)
        if b == PREVIEW_BINS + PROPOSED_DRIVEN_BINS:
            hits_at["driven_end"] = engine.homeo_hits.copy()
            engine.lam_step = 0.0  # pokes stop: the undriven tail
        if b % SNAP_EVERY == 0:
            snaps.append(engine.theta_now.copy())
            rate_snaps.append(engine.homeo_rate.copy())
            snap_bins.append(b)
        k, _ = engine.advance(table.bin_steps, ev)
        activity[b] = k
        poked[b] = int(np.sum(ev[2][:k] == 1))
        ev_point.append(ev[0][:k].copy())
        ev_bin.append(np.full(k, b, np.int64))
    snaps.append(engine.theta_now.copy())
    rate_snaps.append(engine.homeo_rate.copy())
    snap_bins.append(total)
    hits_at["end"] = engine.homeo_hits.copy()
    out = Path(out_dir) / f"dev_G{gain}.npz"
    np.savez_compressed(
        out, gain=gain, activity=activity, poked=poked,
        ev_point=np.concatenate(ev_point), ev_bin=np.concatenate(ev_bin),
        theta_snaps=np.array(snaps), rate_snaps=np.array(rate_snaps),
        snap_bins=np.array(snap_bins), theta0=engine.point_theta.copy(),
        region_id=geom.region_id, input_region=geom.region_names.index("input"),
        hits_preview_end=hits_at["preview_end"], hits_driven_end=hits_at["driven_end"],
        hits_end=hits_at["end"], bin_tu=table.dt * table.bin_steps,
        bin_steps=table.bin_steps, n_ref=engine.n_ref,
        seconds=time.perf_counter() - started)
    return str(out)


def _tail_summary(points, bins, start, n):
    sel = bins >= start
    tp, tb = points[sel], bins[sel] - start
    quiet = measure.network_quiet(tp, tb, TAIL_BINS, n, window=QUIET_WINDOW,
                                  max_fraction=QUIET_FRACTION)
    pm = measure.pacemakers(tp, n, int(round(PACEMAKER_RATE * TAIL_BINS)))
    return {"network_quiet_onset_bins": quiet["onset_bins"],
            "class": measure.classify_tail(quiet["onset_bins"], FAST_BINS),
            "tail_events": int(tp.size), "pacemakers": int(pm.size),
            "largest_distinct_points_in_10_bins": quiet["largest_distinct_points_in_a_stretch"]}


def _stage1(gain: float) -> dict | None:
    root = REPO / STAGE1_RUNS[gain]
    for folder in sorted(root.glob("*")):
        m = folder / "measurement.json"
        if not m.is_file():
            continue
        rec = json.loads(m.read_text())
        st = json.loads((folder / "status.json").read_text()) if (folder / "status.json").is_file() else {}
        n0 = json.loads((folder / "structure_report.json").read_text())["geometry"]["n_points"] \
            if (folder / "structure_report.json").is_file() else None
        if abs(rec.get("G", -1) - gain) < 1e-9 and rec.get("mode") == "excitable" and n0 == N0:
            # Recomputed from the run's own event log with the same functions as above.
            tail_bins = int(rec["undriven_tail"]["bins"])
            driven = int(rec["bins_total"]) - tail_bins
            events = runner.read_events(folder)
            bin_steps = json.loads(FROZEN.read_text())["bin_steps"]
            bins = events[:, 1] // bin_steps
            sel = bins >= driven
            tp, tb = events[sel, 0], bins[sel] - driven
            quiet = measure.network_quiet(tp, tb, tail_bins, N0, window=QUIET_WINDOW,
                                          max_fraction=QUIET_FRACTION)
            pm = measure.pacemakers(tp, N0, int(round(PACEMAKER_RATE * tail_bins)))
            return {"folder": folder.name, "mean_firing_fraction": rec.get("mean_firing_fraction"),
                    "m_direct": rec.get("m_direct", {}).get("m"),
                    "tail_bins": tail_bins, "pacemakers": int(pm.size),
                    "network_quiet_onset_bins": quiet["onset_bins"],
                    "class": measure.classify_tail(quiet["onset_bins"], FAST_BINS)
                    + (" (1,000-bin tail)" if tail_bins != TAIL_BINS else "")}
    return None


def analyse(paths: list[str], out_dir: Path) -> dict:
    runs = {}
    data = {float(np.load(p)["gain"]): dict(np.load(p)) for p in paths}
    gains = sorted(data)
    for g in gains:
        d = data[g]
        n = d["theta0"].size
        bin_tu = float(d["bin_tu"])
        act, pk = d["activity"], d["poked"]
        window = 500
        series = []
        for s in range(0, PREVIEW_BINS + PROPOSED_DRIVEN_BINS, window):
            a = act[s:s + window].sum()
            series.append({"bins": [s, s + window],
                           "rate_per_point_per_time_unit": a / (n * window * bin_tu),
                           "rate_over_target": a / (n * window * bin_tu) / TARGET,
                           "m_direct": 1.0 - pk[s:s + window].sum() / a if a else None})
        last = slice(PREVIEW_BINS - 4000, PREVIEW_BINS)
        pts, bns = d["ev_point"], d["ev_bin"]
        in_last = (bns >= last.start) & (bns < last.stop)
        per_point_rate = np.bincount(pts[in_last], minlength=n) / (4000 * bin_tu)
        snaps, sb = d["theta_snaps"], d["snap_bins"]
        i_prev = int(np.searchsorted(sb, PREVIEW_BINS))
        i_drv = int(np.searchsorted(sb, PREVIEW_BINS + PROPOSED_DRIVEN_BINS))
        th_prev, th_drv, th_end = snaps[i_prev], snaps[i_drv], snaps[-1]
        tail_move = th_end / th_drv - 1.0
        driven_move = th_drv / th_prev - 1.0
        input_mask = d["region_id"] == int(d["input_region"])
        q = lambda x: {f"q{int(p * 100):02d}": float(np.quantile(x, p)) for p in (0.0, 0.05, 0.5, 0.95, 1.0)}
        hits = {}
        for name in ("hits_preview_end", "hits_driven_end", "hits_end"):
            h = d[name]
            hits[name] = {"points_ever_at_floor": int(np.sum(h[:, 0] > 0)),
                          "points_ever_at_ceiling": int(np.sum(h[:, 1] > 0)),
                          "floor_steps": int(h[:, 0].sum()), "ceiling_steps": int(h[:, 1].sum())}
        hits["proposed_phase_only"] = {
            "points_at_floor": int(np.sum(d["hits_end"][:, 0] > d["hits_preview_end"][:, 0])),
            "points_at_ceiling": int(np.sum(d["hits_end"][:, 1] > d["hits_preview_end"][:, 1]))}
        driven_pm = int(np.sum(np.bincount(pts[in_last], minlength=n) >= PACEMAKER_RATE * 4000))
        runs[g] = {
            "seconds": float(d["seconds"]),
            "rate_series": series,
            "last_4000_preview_bins": {
                "rate_over_target": float(act[last].sum() / (n * 4000 * bin_tu) / TARGET),
                "m_direct": float(1.0 - pk[last].sum() / act[last].sum()),
                "mean_firing_fraction": float(act[last].sum() / (n * 4000)),
                "per_point_rate_over_target": q(per_point_rate / TARGET),
                "points_within_50pct_of_target": float(np.mean(np.abs(per_point_rate / TARGET - 1) <= 0.5)),
                "input_points_rate_over_target": q(per_point_rate[input_mask] / TARGET),
                "points_firing_at_least_0.1_per_bin": driven_pm},
            "theta_over_G_start": q(d["theta0"] / g),
            "theta_over_G_preview_end": q(th_prev / g),
            "proposed_speed_driven_1000_bins_relative_move": q(driven_move),
            "tail_relative_move": q(tail_move),
            "tail_points_moving_more_than_5pct": int(np.sum(np.abs(tail_move) > 0.05)),
            "tail": _tail_summary(pts, bns, PREVIEW_BINS + PROPOSED_DRIVEN_BINS, n),
            "bounds": hits,
            "stage1_same_layout_A6_off": _stage1(g),
        }
    # Same state from every start? Compare theta_i / G between the starts over time.
    snaps = {g: data[g]["theta_snaps"] / g for g in gains}
    sb = data[gains[0]]["snap_bins"]
    pairs = [(a, b) for i, a in enumerate(gains) for b in gains[i + 1:]]
    tau_fast_bins = (TAU_THETA / SPEEDUP) / float(data[gains[0]]["bin_tu"])
    convergence = []
    for k in range(0, int(np.searchsorted(sb, PREVIEW_BINS)) + 1, 10):
        row = {"bin": int(sb[k]), "tau_theta_fast_elapsed": float(sb[k] / tau_fast_bins)}
        for a, b in pairs:
            x, y = snaps[a][k], snaps[b][k]
            row[f"{a}_vs_{b}"] = {
                "median_abs_log_ratio": float(np.median(np.abs(np.log(x / y)))),
                "mean_ratio": float(np.mean(x) / np.mean(y)),
                "correlation": float(np.corrcoef(x, y)[0, 1])}
        convergence.append(row)
    summary = {"what": "Stage 2a dev runs (DEV ONLY, non-reportable; nothing counts)",
               "commit": provenance.git_info(REPO).get("commit"),
               "n0": N0, "seed": SEED, "gains": list(gains), "r_poke": R_POKE,
               "target_rate": TARGET, "floor": FLOOR, "ceiling": CEILING,
               "proposed_tau_theta": TAU_THETA, "proposed_tau_rate": TAU_RATE,
               "preview_speedup": SPEEDUP, "phases_bins": [PREVIEW_BINS, PROPOSED_DRIVEN_BINS, TAIL_BINS],
               "tau_theta_fast_in_bins": tau_fast_bins,
               "runs": {str(g): runs[g] for g in gains}, "same_state_from_every_start": convergence}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2))
    return summary


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "runs" / "stage2a_dev_2026-10-28"
    out_dir.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    with mp.Pool(len(GAINS)) as pool:
        paths = pool.starmap(run_one, [(g, str(out_dir)) for g in GAINS])
    print("runs done in", round((time.perf_counter() - started) / 60, 1), "min")
    analyse(paths, out_dir)
    print("wrote", out_dir / "summary.json")


if __name__ == "__main__":
    main()
