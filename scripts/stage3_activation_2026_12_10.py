# Stage 3: in development, no results claimed.
"""Stage 3 activation readout for the dim probe (development run, never counts). 10 Dec 2026.

The author's 10 Dec request (after the dim probe was approved): "Include what the recorded activation
shows: how far 1-hop points' input sits below threshold, and whether firing depends on several
strikes arriving together (timing) rather than on how many arrive."

The dim probe records activation only once per bin, so the timing question needs a step-by-step
look. This script REPLAYS the dim probe's control runs (no dim; plain sum + a2 and built rule, smell
1x, 3 dev layouts) for all its windows, step by step, with no change to the physics: the
engine is advanced one step at a time (identical to advancing a bin at once) and, before each step,
the waves about to arrive at every contact of every 1-hop point are read. Each replay's per-window
firing counts must equal the saved control run's, else it stops.

Readouts (chosen after the probe finished, labelled as such; analysis only, nothing in Sage changes):
* ratio = u / firing threshold at every step the point is free to fire (not resting), where the
  threshold is the one the kernel uses that step (A6 threshold, times (1 + calming) when calming is on).
* contribution of one arriving wave to u: at a contact, p = 2 * sum(w a) / sum(w), so the wave on
  line k adds c_k = 2 w_k a_k / sum(w). Signed to agree with its contact's p (so it pushes u up when
  positive). Plain sum: u = sum over contacts of |p|, so every contact's waves count; built rule:
  u = the largest |p|, so only that contact's 4 waves count.
* needed = at an unpoked firing, the fewest arriving waves (largest first) whose contributions
  together exceed the threshold. 1 = one wave alone was enough; 2+ = several had to arrive in the
  same step (timing).
* top share = the largest single contribution / threshold at that firing.
* how many arrive: the total |contribution| reaching the point over the previous bin (29 steps,
  this step excluded). Its AUC for telling firing steps from non-firing ones (0.5 = no information,
  1 = perfect) says how much the amount arriving over a bin predicts firing.
Non-firing free steps are sampled (fixed analysis seed) to keep memory small; AUC is unaffected.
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
import stage3_dim_probe_2026_12_06 as D  # noqa: E402
import stage3_ports_probe_2026_11_25 as Q  # noqa: E402

N_WIN = 76                 # the whole run (10 no-food + 66 food windows), so each replay is checked against the full saved run
SAMPLE = 0.02              # share of non-firing free steps kept
HIST_STEPS = 29            # one bin
SEED = 20261210            # analysis sampling seed
OUT = REPO / "runs" / "stage3_activation"
REPORT = REPO / "reports" / "stage3_activation_2026-12-10"
LABEL = "Stage 3 activation readout (development run, not counted)"


def one_hop(z) -> np.ndarray:
    lay = Q.layers_raw(z)
    ports = np.concatenate([z["muscle_L"], z["muscle_R"]])
    pts = np.flatnonzero(lay == 1)
    return np.setdiff1d(pts, ports)


def replay(seed: int, rule: str, saved_dir: str) -> str:
    D._init()
    name = f"{rule}_x1"
    out = OUT / f"layout{seed}" / name
    if (out / "result.npz").is_file():
        return f"{seed} {name} already done"
    t0 = time.perf_counter()
    s3.SMELL_MAX = 20.0
    e, _ = D.engine_for(seed, rule)
    pt = D.QP.ports(e.geom)
    with np.load(Path(saved_dir) / "result.npz") as z:
        saved_counts = z["counts_seg"].sum(1)[:N_WIN]
        zz = {k: z[k] for k in ("nose_L", "nose_R", "muscle_L", "muscle_R", "region_id", "threads")}
    hop1 = one_hop(zz)
    ln = e.lines
    # contacts of each 1-hop point: arrays of (owner index, junction)
    owners, juncs = [], []
    for i, p in enumerate(hop1):
        for c in range(ln.point_contact_indptr[p], ln.point_contact_indptr[p + 1]):
            owners.append(i)
            juncs.append(ln.point_contact_junction[c])
    owners = np.array(owners)
    juncs = np.array(juncs)
    base = ln.junction_indptr[juncs]
    slots = base[:, None] + np.arange(4)[None, :]
    arr_lines = ln.slot_arrive_line[slots]
    wfac = 2.0 * ln.slot_weight[slots] / ln.junction_weight_sum[juncs][:, None]
    n1 = hop1.size
    max_mode = e.act_mode == 0
    rng = np.random.default_rng(SEED + seed)
    hist = np.zeros((HIST_STEPS, n1))
    hpos = 0
    rec = {k: [] for k in ("ratio", "fired", "mass", "needed", "top", "point")}
    orig = e.advance

    def stepwise(n_steps, ev):
        nonlocal hpos
        k_tot = 0
        for _ in range(n_steps):
            c = ln.buf[ln.line_pos[arr_lines]] * wfac             # (contacts, 4)
            p = c.sum(1)
            sgn = np.where(p >= 0, 1.0, -1.0)
            aligned = c * sgn[:, None]
            absc = np.abs(c).sum(1)
            mass_now = np.bincount(owners, weights=absc, minlength=n1)
            free = e.rest[hop1] == 0
            k, _ = orig(1, (ev[0][k_tot:], ev[1][k_tot:], ev[2][k_tot:]))
            fired = np.zeros(n1, bool)
            pk = np.zeros(n1, bool)
            if k:
                fp = ev[0][k_tot:k_tot + k]
                fk = ev[2][k_tot:k_tot + k]
                idx = np.searchsorted(hop1, fp)
                ok = (idx < n1) & (hop1[np.minimum(idx, n1 - 1)] == fp)
                fired[idx[ok]] = True
                pk[idx[ok]] = fk[ok].astype(bool)
            k_tot += k
            theta = e.kernel_theta[hop1].copy()
            if e.calm_on:
                theta *= 1.0 + e.calm_h[hop1]
            ratio = e.u[hop1] / theta
            past = hist.sum(0)
            keep = free & ~pk & (fired | (rng.random(n1) < SAMPLE))
            for i in np.flatnonzero(keep):
                rec["ratio"].append(ratio[i])
                rec["fired"].append(fired[i])
                rec["mass"].append(past[i] / theta[i])
                rec["point"].append(i)
                if fired[i]:
                    m = owners == i
                    if max_mode:
                        j = np.flatnonzero(m)[np.argmax(np.abs(p[m]))]
                        a = np.sort(aligned[j])[::-1]
                    else:
                        a = np.sort(aligned[m].ravel())[::-1]
                    cs = np.cumsum(a)
                    hit = np.flatnonzero(cs > theta[i])
                    rec["needed"].append(int(hit[0]) + 1 if hit.size else -1)
                    rec["top"].append(a[0] / theta[i])
                else:
                    rec["needed"].append(0)
                    rec["top"].append(np.nan)
            hist[hpos] = mass_now
            hpos = (hpos + 1) % HIST_STEPS
        return k_tot, 0

    e.advance = stepwise
    W = s3.window_bins(e)
    world = s3.World(e, s3.WorldParams(mode="clamped", window_bins=W, energy_counted=False, gap_windows=1),
                     seed=seed * 1000 + D.P.WORLD_SEED_BASE)
    world.s.gap = D.P.BASELINE_WINDOWS
    world.sets["L"], world.sets["R"] = pt["nose_L"], pt["nose_R"]
    region_of = e.geom.region_id.astype(np.int64)
    ev = s3._events(e.geom.n_points, e.lines.bin_steps)
    n = e.geom.n_points
    counts = np.zeros((N_WIN, n), np.int64)
    pc = np.zeros(n, np.int64)
    for w in range(N_WIN):
        world.food_side(), world.distance()
        win = np.zeros(n, np.int64)
        for _ in range(W):
            pc[:] = 0
            s3.advance_bin(e, world, ev, region_of, len(e.geom.region_names), None, pc)
            win += pc
        counts[w] = win
        world.end_window(int(win[pt["muscle_L"]].sum()), int(win[pt["muscle_R"]].sum()))
    same = bool(np.array_equal(counts, saved_counts))
    if not same:
        raise SystemExit(f"{seed} {name}: replay differs from the saved control run; stopping")
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps({"label": LABEL, "layout": seed, "rule": rule, "n_windows": N_WIN,
                                                 "sample": SAMPLE, "hist_steps": HIST_STEPS, "n_hop1": int(n1),
                                                 "identical_to_saved": same,
                                                 "seconds": time.perf_counter() - t0}, indent=1))
    np.savez_compressed(out / "result_partial.npz", hop1=hop1, **{k: np.array(v) for k, v in rec.items()})
    import os
    os.replace(out / "result_partial.npz", out / "result.npz")
    return f"{seed} {name}: {time.perf_counter() - t0:.0f} s (identical to saved)"


def _job(a):
    return replay(*a)


def run(probe_dir: Path) -> None:
    info = provenance.git_info(REPO)
    if not info["complete"] or info["dirty"]:
        raise SystemExit("refusing to run: the tree is not clean")
    D.OUT = Path(probe_dir)
    jobs = [(s, r, str(Path(probe_dir) / f"layout{s}" / f"{r}_x1")) for r in ("sum", "built") for s in D.LAYOUTS]
    with mp.get_context("spawn").Pool(3, initializer=_init_worker, initargs=(str(probe_dir),)) as pool:
        for msg in pool.imap_unordered(_job, jobs):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all activation replays done")


def _init_worker(probe_dir: str) -> None:
    D.OUT = Path(probe_dir)
    D._init()
    D.P.OUT = Path(probe_dir)
    D.QP.OUT = Path(probe_dir)


def auc(pos: np.ndarray, neg: np.ndarray) -> float:
    allv = np.concatenate([pos, neg])
    r = allv.argsort().argsort() + 1.0
    return float((r[:pos.size].sum() - pos.size * (pos.size + 1) / 2) / (pos.size * neg.size))


def report(this: Path) -> dict:
    REPORT.mkdir(parents=True, exist_ok=True)
    res = {}
    for r in ("sum", "built"):
        per = []
        for s in D.LAYOUTS:
            with np.load(this / f"layout{s}" / f"{r}_x1" / "result.npz") as z:
                f = z["fired"].astype(bool)
                ratio, mass, need, top = z["ratio"], z["mass"], z["needed"], z["top"]
            nf = ratio[~f]
            per.append({
                "layout": s, "firings": int(f.sum()),
                "ratio_free_median": float(np.median(nf)),
                "ratio_free_p90": float(np.quantile(nf, 0.9)),
                "ratio_free_p99": float(np.quantile(nf, 0.99)),
                "gap_free_median": float(1 - np.median(nf)),
                "needed_share": {str(k): float(np.mean(need[f] == k)) for k in (1, 2, 3, 4)} | {
                    "5+": float(np.mean(need[f] >= 5)), "none": float(np.mean(need[f] == -1))},
                "needed_median": float(np.median(need[f][need[f] > 0])) if (need[f] > 0).any() else None,
                "top_share_median": float(np.nanmedian(top[f])),
                "auc_bin_amount": auc(mass[f], mass[~f]),
                "mass_fire_median": float(np.median(mass[f])), "mass_free_median": float(np.median(mass[~f])),
            })
        res[r] = per
    (REPORT / "summary.json").write_text(json.dumps({"label": LABEL, "data": str(this), "results": res}, indent=1))
    return res


def figure(this: Path) -> None:
    """Paper figure: (a) how far below threshold 1-hop input sits when free to fire; (b) how many
    same-step arriving waves an unpoked firing needed."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cols = {"sum": ("plain sum + a2 (u = sum over contacts)", "#eb6834"),
            "built": ("built rule (u = largest contact)", "#8a8984")}
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(7.4, 3.3), gridspec_kw={"width_ratios": [1.3, 1]})
    edges = np.linspace(0, 1.3, 66)
    for r, (lab, col) in cols.items():
        ratio, need = [], []
        for s in D.LAYOUTS:
            with np.load(this / f"layout{s}" / f"{r}_x1" / "result.npz") as z:
                f = z["fired"].astype(bool)
                ratio.append(z["ratio"][~f])
                need.append(z["needed"][f])
        ratio, need = np.concatenate(ratio), np.concatenate(need)
        h, _ = np.histogram(np.clip(ratio, 0, 1.299), edges, density=True)
        ax0.plot(0.5 * (edges[1:] + edges[:-1]), h, color=col, lw=1.6, label=lab)
        ax0.axvline(np.median(ratio), color=col, lw=0.8, ls=":")
        share = [np.mean(need == k) for k in (1, 2, 3, 4)] + [np.mean(need >= 5)]
        off = -0.2 if r == "sum" else 0.2
        ax1.bar(np.arange(5) + off, share, 0.38, color=col, label=lab)
    ax0.axvline(1.0, color="#262624", lw=1.0)
    ax0.text(1.02, ax0.get_ylim()[1] * 0.9, "threshold", fontsize=7, color="#262624")
    ax0.set_xlabel("u / firing threshold (steps free to fire; dotted = median)", fontsize=8)
    ax0.set_ylabel("density", fontsize=8)
    ax0.set_title("(a) how far below threshold the input sits", fontsize=8.5)
    ax1.legend(fontsize=6.5, frameon=False, loc="center", bbox_to_anchor=(0.55, 0.62))
    ax1.set_xticks(range(5))
    ax1.set_xticklabels(["1", "2", "3", "4", "5+"])
    ax1.set_xlabel("arriving waves needed in the same step", fontsize=8)
    ax1.set_ylabel("share of firings", fontsize=8)
    ax1.set_title("(b) what a firing needed", fontsize=8.5)
    for ax in (ax0, ax1):
        ax.tick_params(labelsize=7)
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Points 1 hop from the nose, smell 1x, no dim; 3 layouts pooled. Development data, not counted.",
                 fontsize=6.5, color="#52514e")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(REPORT / f"fig2_activation.{ext}", dpi=200)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(Path(sys.argv[2]))
    else:
        print(json.dumps(report(Path(sys.argv[2])), indent=1))
        figure(Path(sys.argv[2]))
