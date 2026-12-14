# Stage 3: in development, no results claimed.
"""Stage 3 summed-activation edge map (the author, 26-27 Nov 2026). **Dev only, never counts;
never used in a life.** The activation-rule switch (``sim.run_steps`` act_mode) is a dev switch,
not on the whitelist.

Why: on layout 101, every summed rule flipped between a saturated hum (2-3.8x the A6 target) and
silence within a few windows, with no steady middle; the approved warm start (thresholds x2-4)
gave silence for every rule. The author chose "map the edge first" (27 Nov): before any probe, see
whether A6 can hold a middle rate.

Rules (the author 26 Nov): S = sum over a point's contacts of p_J, |S|_1 = sum of |p_J|.
* sum (act_mode 1): u = |S|_1, strike sign = sign of S.
* leaky (2): unit-gain leaky sum of |S|_1, tau = one bin (bin_steps), reset to 0 on firing.
* signed_leaky (4): the same of S; a point fires only on a positive u and strikes +A.

Declared before any run:
* Start: each layout's dev start (top-up start state, built rule, settled at the locked 0.45),
  no ports, no calming, no bundle. World: the settle world (life mode, energy held, world seed
  layout x 1000 + 700). A6 at the locked numbers.
* Scan: for each factor f, from the start state, every threshold x f, 3 windows. Factors:
  sum 1.0-2.0 step 0.1; leaky 0.5-1.1 step 0.05; signed_leaky 0.3-1.1 step 0.1. A factor is
  "alive" if its 3rd window's rate is at least 0.1 x the target.
* Edge run: from the largest alive factor, 200 windows with A6 on (no stop rule). Logged per
  window: rate, mean threshold, empty-bin share; per bin, firings.
* Readout: whether the rate ever sits within +-25% of the target over a 50-window stretch,
  and how much of the run is silent (window rate < 0.1 x target).

  python scripts/stage3_sum_edge_2026_11_27.py run <start folder>
  python scripts/stage3_sum_edge_2026_11_27.py report <this run folder>
"""

from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from sage import provenance  # noqa: E402
from sage import stage3 as s3  # noqa: E402
import stage3_ceiling_probe_2026_11_24 as P  # noqa: E402
import stage3_quiet_probe_2026_11_26 as QP  # noqa: E402

LAYOUTS = (101, 102, 103)
TARGET = 0.45
RULES = {"sum": 1, "leaky": 2, "signed_leaky": 4}
FACTORS = {"sum": np.round(np.arange(1.0, 2.0001, 0.1), 2),
           "leaky": np.round(np.arange(0.5, 1.1001, 0.05), 2),
           "signed_leaky": np.round(np.arange(0.3, 1.1001, 0.1), 2)}
SCAN_WINDOWS = 3
ALIVE = 0.1                     # x target, the 3rd scan window's rate
EDGE_WINDOWS = 200
HOLD_BAND = 0.25                # +-, x target, over a 50-window stretch
HOLD_STRETCH = 50
SETTLE_SEED_BASE = 700
WORKERS = 3
LABEL = "Stage 3 summed-activation edge map (development run, not counted)"
OUT = REPO / "runs" / "stage3_sum_edge"
GUARD = OUT / "commit.json"
REPORT = REPO / "reports" / "stage3_sum_edge_2026-11-27"


def engine_for(seed: int, rule: str, factor: float):
    cfg, ref = QP.config_for(TARGET, False)
    e = QP.build(cfg, ref, seed)
    QP.load_state(e, OUT / f"layout{seed}" / "start" / "start.npz")
    e.theta_now *= factor
    e.act_mode = RULES[rule]
    e.act_keep = float(np.exp(-1.0 / e.lines.bin_steps)) if RULES[rule] in (2, 4) else 0.0
    e.act_v[:] = 0.0
    return e


def windows(e, world, n_w: int):
    """n_w life windows; returns per-bin firings and per-window (rate/target, theta mean, empty-bin share)."""
    W = world.p.window_bins
    names = e.geom.region_names
    region_of = e.geom.region_id.astype(np.int64)
    out_l, out_r = names.index("output_L"), names.index("output_R")
    ev = s3._events(e.geom.n_points, e.lines.bin_steps)
    tu = W * s3.bin_tu(e)
    per_bin = np.zeros(n_w * W, np.int32)
    per_w = np.zeros((n_w, 3))
    for w in range(n_w):
        lr = np.zeros(2, np.int64)
        for j in range(W):
            reg, _, _ = s3.advance_bin(e, world, ev, region_of, len(names), None, None)
            per_bin[w * W + j] = reg.sum()
            lr += (reg[out_l], reg[out_r])
            world.apply_damage(e.step // e.lines.bin_steps)
        world.end_window(int(lr[0]), int(lr[1]))
        b = per_bin[w * W:(w + 1) * W]
        per_w[w] = (b.sum() / (e.geom.n_points * tu) / TARGET, float(e.theta_now.mean()), float((b == 0).mean()))
    return per_bin, per_w


def params(e):
    return s3.WorldParams(mode="life", window_bins=s3.window_bins(e), energy_counted=False)


def job(seed: int, rule: str) -> str:
    f = OUT / f"layout{seed}" / rule
    if (f / "edge.npz").is_file():
        return f"{seed} {rule} already done"
    f.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    scan = []
    for fac in FACTORS[rule]:
        e = engine_for(seed, rule, float(fac))
        _, pw = windows(e, s3.World(e, params(e), seed=seed * 1000 + SETTLE_SEED_BASE), SCAN_WINDOWS)
        scan.append({"factor": float(fac), "rate_over_target": pw[:, 0].tolist(), "empty_bins": pw[:, 2].tolist(),
                     "alive": bool(pw[-1, 0] >= ALIVE)})
    (f / "scan.json").write_text(json.dumps(scan, indent=1))
    alive = [s["factor"] for s in scan if s["alive"]]
    if not alive:
        np.savez(f / "edge.npz", per_bin=np.zeros(0), per_w=np.zeros((0, 3)), factor=np.nan)
        return f"{seed} {rule}: no alive factor, {time.perf_counter() - t0:.0f} s"
    fac = max(alive)
    e = engine_for(seed, rule, fac)
    pb, pw = windows(e, s3.World(e, params(e), seed=seed * 1000 + SETTLE_SEED_BASE), EDGE_WINDOWS)
    np.savez(f / "edge.npz", per_bin=pb, per_w=pw, factor=fac)
    return f"{seed} {rule}: edge from x{fac}, last-50 rate {pw[-50:, 0].mean():.2f}x, {time.perf_counter() - t0:.0f} s"


def _job(a):
    return job(*a)


def guard() -> None:
    info = provenance.git_info(REPO)
    if not info["complete"] or info["dirty"]:
        raise SystemExit(f"refusing to run: the tree is not clean ({'; '.join(info['notes'])})")
    OUT.mkdir(parents=True, exist_ok=True)
    if GUARD.is_file():
        if json.loads(GUARD.read_text())["commit"] != info["commit"]:
            raise SystemExit("refusing to resume under different code")
    else:
        GUARD.write_text(json.dumps({"commit": info["commit"]}))


def run(src: Path) -> None:
    guard()
    P.OUT = OUT
    P.prepare(Path(src))
    jobs = [(s, r) for r in RULES for s in LAYOUTS]
    with mp.get_context("spawn").Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, jobs):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all edge runs done")


# ---------------------------------------------------------------- report

def classify(pw: np.ndarray) -> dict:
    r = pw[:, 0]
    holds = [i for i in range(0, r.size - HOLD_STRETCH + 1)
             if np.all(np.abs(r[i:i + HOLD_STRETCH] - 1.0) <= HOLD_BAND)]
    return {"held_middle": bool(holds), "first_hold_window": holds[0] if holds else None,
            "silent_windows": float((r < ALIVE).mean()), "saturated_windows": float((r > 2.0).mean()),
            "rate_first10": float(r[:10].mean()), "rate_last50": float(r[-50:].mean()),
            "rate_min": float(r.min()), "rate_max": float(r.max()),
            "theta_start": float(pw[0, 1]), "theta_end": float(pw[-1, 1]),
            "empty_bins_last50": float(pw[-50:, 2].mean())}


def report(this: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = {"label": LABEL, "data": str(this), "rules": {}}
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), sharey=True)
    colors = {101: "#0b3d7a", 102: "#2a78d6", 103: "#9ec5ef"}
    for ax, rule in zip(axes, RULES):
        res["rules"][rule] = {}
        for seed in LAYOUTS:
            f = this / f"layout{seed}" / rule
            scan = json.loads((f / "scan.json").read_text())
            with np.load(f / "edge.npz") as z:
                pw, fac = z["per_w"], float(z["factor"])
            c = classify(pw) if pw.size else {}
            res["rules"][rule][str(seed)] = {"scan": scan, "edge_factor": fac, **c}
            if pw.size:
                ax.plot(np.arange(1, pw.shape[0] + 1), pw[:, 0], color=colors[seed], lw=0.9, label=f"layout {seed} (x{fac:g})")
            print(rule, seed, "scan:", " ".join(f"x{s['factor']:g}:{s['rate_over_target'][-1]:.2f}" for s in scan))
            print("   ", f"edge x{fac:g}", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in c.items()})
        ax.axhspan(1 - HOLD_BAND, 1 + HOLD_BAND, color="#e8e7e2", zorder=0)
        ax.axhline(1.0, color="#52514e", lw=0.6)
        ax.set_title(rule.replace("_", " "), fontsize=8)
        ax.set_xlabel("window (A6 on)")
        ax.legend(fontsize=6, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=1)
    axes[0].set_ylabel("firing rate / target")
    fig.suptitle("development run, not counted", fontsize=7, color="#52514e")
    fig.tight_layout()
    REPORT.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(REPORT / f"fig1_rate_by_window.{ext}", dpi=200, bbox_inches="tight")
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(Path(sys.argv[2]))
    elif sys.argv[1] == "report":
        report(Path(sys.argv[2]))
