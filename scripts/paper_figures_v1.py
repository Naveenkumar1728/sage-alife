"""Paper figures for Sage v1 (the author, 25 Nov 2026). Saved data only: no new runs.

Two steps:

  python scripts/paper_figures_v1.py extract     # read saved run data, write compact data files
  python scripts/paper_figures_v1.py draw        # draw figures 1-6 from those files (PNG + PDF)

`extract` reads (read only):
* Stage 1 Phase C run folders (backup copy, <backup>/phaseC; the copies were checked by
  SHA-256 on 8 Nov) and the Phase C reference file for N0 = 2,000;
* Stage 2a main run (~/sage/runs/stage2a_main) and the P3c follow-up run
  (~/sage-followup/runs/stage2a_followup);
* the Stage 3 inhibition probe summary in this repo (reports/stage3_inhibition_probe_2026-11-25).
It writes reports/paper_figures_v1/data/. Figure 1 rebuilds one Stage 1 layout from its seed
(a build, not a run) and checks it equals the saved layout point for point.

Example runs are chosen by rules stated in captions.md, never by looking at results.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

PHASE_C = REPO / "runs" / "phaseC_full"      # the Phase C run folders (not in this repository)
PHASE_C_KEPT = REPO / "runs" / "phaseC"
MAIN_2A = REPO / "runs" / "stage2a_main" / "N2000"
FOLLOW_2A = REPO / "runs" / "stage2a_followup"
INHIB = REPO / "reports" / "stage3_inhibition_probe_2026-11-25" / "summary.json"
OUT = REPO / "reports" / "paper_figures_v1"
DATA = OUT / "data"
TAU_THETA = 10_000.0               # stage2a_lock.A6["homeostasis.tau_theta"], time units
TWIN_FLOOR = 0.0037                # 14 Nov calibration: mean |d log theta| between same-start twins

# one palette for every figure
C = {"dies": "#2a78d6", "slow_fade": "#f0a020", "holds": "#c8372d", "saturated": "#5b1a14",
     "not_run": "#ffffff",
     2000: "#9ec5ef", 5000: "#2a78d6", 10000: "#0b3d7a",
     "none": "#8a8984", "a2": "#eb6834",
     "pair_start": "#c8372d", "pair_mid": "#f0a020", "pair_twin": "#8a8984",
     "ink": "#0b0b0b", "ink2": "#52514e", "grid": "#e4e3df"}
SEED_MARK = {1: "o", 2: "s", 3: "^"}
LEG_N0 = {"C3": 2000, "C1": 5000, "C3max": 10000}
DEV = "development run, not counted"


# ------------------------------------------------------------------------------------------ extract

def extract_stage1() -> None:
    rows = []
    for f in sorted(PHASE_C.iterdir()):
        if not f.is_dir() or "_excitable_" not in f.name:
            continue
        leg = f.name.split("_")[1]
        if leg not in LEG_N0:
            continue
        cfg = json.loads((f / "config.resolved.json").read_text())
        m = json.loads((f / "measurement.json").read_text())
        n0 = int(cfg["points"]["n0"])
        assert n0 == LEG_N0[leg], (f.name, n0)
        md = m["m_direct"]
        rows.append({"leg": leg, "n0": n0, "seed": int(cfg["seed"] if "seed" in cfg else f.name.rsplit("_s", 1)[1]),
                     "G": float(m["G"]), "tail_class": m["undriven_tail"]["class"],
                     "saturated": bool(m["saturation"]["saturated"]), "early_stopped": bool(m["stopped_early"]),
                     "m_direct": md["m"], "ci_low": md.get("ci_low"), "ci_high": md.get("ci_high"),
                     "quiet_onset_bins": m["undriven_tail"].get("network_quiet_onset_bins"),
                     "run_id": m["run_id"]})
    grid = json.loads((PHASE_C_KEPT / "verdict.json").read_text())["grid"]
    verdict = json.loads((PHASE_C_KEPT / "verdict.json").read_text())
    (DATA / "stage1_phaseC.json").write_text(json.dumps({"source": str(PHASE_C), "grid": grid, "runs": rows,
                                                        "verdict": verdict["verdict"],
                                                        "criterion_4": {s: verdict["per_seed"][s]["4"]["detail"]
                                                                        for s in verdict["per_seed"]}}, indent=1))
    print("stage 1 runs:", len(rows))


def extract_layout() -> None:
    """Figure 1: rebuild the layout of Phase C seed 1 at N0 = 2,000 (rule: the first counted seed
    at the smallest size) and check it against the saved viewer file."""
    from sage import geometry, interior
    run = next(f for f in sorted(PHASE_C.iterdir()) if f.name.endswith("_C3_excitable_G1.45_s1"))
    cfg = json.loads((run / "config.resolved.json").read_text())
    ref = json.loads((PHASE_C_KEPT / "reference_N2000.json").read_text())
    rng = np.random.default_rng(1)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng, delta=ref["delta"])
    viz = json.loads((run / "viz_data.json").read_text())
    same = np.allclose(np.array(viz["points"]), geom.points, atol=5.1e-5, rtol=0)   # the viewer file rounds to 4 decimals
    print("rebuilt layout equals the saved viewer layout:", same)
    if not same:
        raise SystemExit("rebuilt layout differs from the saved one; stop")
    # the point nearest the arena centre (rule), its chords and contacts
    p = int(np.argmin(np.linalg.norm(geom.points, axis=1)))
    ch = np.flatnonzero(inter.chord_point == p)
    ends = []
    for c in ch:
        o, u, h = inter.chord_origin[c], inter.chord_dir[c], inter.chord_half[c]
        ends.append([o - h * u, o + h * u])          # exit, entry (entry faces the other host)
    contacts, core = [], []
    for k in range(inter.contact_chords.shape[0]):
        a, b = inter.contact_chords[k]
        if a in ch:
            ca, sa = a, inter.contact_s[k, 0]
            cb, sb = b, inter.contact_s[k, 1]
            pa = inter.chord_origin[ca] + inter.chord_dir[ca] * (sa - inter.chord_half[ca])
            pb = inter.chord_origin[cb] + inter.chord_dir[cb] * (sb - inter.chord_half[cb])
            contacts.append((pa + pb) / 2)
            core.append(bool(inter.contact_core[k]))
    np.savez_compressed(DATA / "fig1_layout.npz", points=geom.points, region_id=geom.region_id,
                        region_names=np.array(geom.region_names), threads=geom.threads,
                        thread_long=np.asarray(geom.thread_long if hasattr(geom, "thread_long") else viz["thread_long"]),
                        point=p, centre=geom.points[p], r_p=inter.r_p, chord_ends=np.array(ends),
                        contacts=np.array(contacts), contact_core=np.array(core), run=run.name)
    print("interior point", p, "chords", len(ch), "contacts", len(contacts), "core", int(np.sum(core)))


def extract_2a() -> None:
    # figure 4: rule: layout 1, the middle start G 1.45 (the first layout, the start between the other two)
    f = MAIN_2A / "seed1" / "G1.45"
    with np.load(f / "run" / "run.npz") as z:
        act = z["activity"].astype(float)
        bin_tu = float(z["bin_tu"])
        hold = z["hold_stops"].astype(int)
    block = 1000
    n = act.size // block * block
    mean = act[:n].reshape(-1, block).mean(1)
    with np.load(f / "tails" / "stop43_off0.npz") as z:
        tail_act = z["activity"].astype(float)
    tj = json.loads((f / "tails" / "stop43_off0.json").read_text())
    stop_bin = int(tj["stop_bin"])
    driven = act[stop_bin - 2000:stop_bin]           # the run's own last 2,000 driven bins before the stop
    np.savez_compressed(DATA / "fig4_stage2a_firing.npz", block_mean=mean, block=block, bin_tu=bin_tu,
                        tau_theta=TAU_THETA, n_bins=act.size, hold_first=hold[0], tail=tail_act, driven=driven,
                        tail_class=tj["class"], n0=2000)
    # figure 5: gap between start pairs per hold stop, main run and follow-up
    out = {"main": {}, "followup": {}}
    for seed in (1, 2, 3):
        th = {}
        for g in ("G1.00", "G1.45", "G2.00"):
            # theta_i / G, as the 2a P3c formula (scripts/stage2a_followup_2026_11_16.py thetas)
            th[g] = np.array([np.load(MAIN_2A / f"seed{seed}" / g / "run" / f"stop{k + 1}.npz")["theta_now"]
                              for k in range(1, 44)]) / float(g[1:])
        with np.load(MAIN_2A / f"seed{seed}" / "G1.45" / "run" / "run.npz") as z:
            times = (z["hold_stops"].astype(float) * float(z["bin_tu"]) / TAU_THETA).tolist()
        out["main"][seed] = {"times": times, "pairs": {
            f"{a} vs {b}": np.abs(np.log(th[a]) - np.log(th[b])).mean(1).tolist()
            for a, b in (("G1.00", "G1.45"), ("G1.00", "G2.00"), ("G1.45", "G2.00"))}}
    fv = json.loads((FOLLOW_2A / "verdict.json").read_text())
    for seed in ("20", "21", "22"):
        with np.load(FOLLOW_2A / f"seed{seed}" / "G1.45" / "run.npz") as z:
            times = (z["hold_stops"].astype(float) * float(z["bin_tu"]) / TAU_THETA).tolist()
        out["followup"][seed] = {"times": times, "pairs": {k: v["gap_by_stop"]
                                                           for k, v in fv["reported"][seed]["pairs"].items()}}
    out["twin_floor"] = TWIN_FLOOR
    (DATA / "fig5_p3c_gap.json").write_text(json.dumps(out))
    print("2a extracted")


def extract_stage3() -> None:
    s = json.loads(INHIB.read_text())
    keep = {k: v for k, v in s["pooled"].items() if k.split("_")[0] in ("none", "a2")}
    (DATA / "fig6_stage3_lean.json").write_text(json.dumps({"source": str(INHIB.relative_to(REPO)), "pooled": keep}, indent=1))


# ------------------------------------------------------------------------------------------ draw

def _style():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": C["ink2"], "xtick.color": C["ink2"],
                         "ytick.color": C["ink2"], "axes.labelcolor": C["ink"], "figure.facecolor": "white",
                         "axes.facecolor": "white", "savefig.facecolor": "white"})
    return plt


def _save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=220, bbox_inches="tight")


def _label(ax, s, x=-0.1, y=1.04):
    ax.text(x, y, s, transform=ax.transAxes, fontsize=10, fontweight="bold", color=C["ink"])


REGION_COLORS = ["#c8372d", "#2a78d6", "#0b3d7a", "#bdbcb6", "#a8a7a1", "#d0cfca", "#b3b2ac", "#c6c5c0", "#9f9e98"]


def fig1(plt):
    z = np.load(DATA / "fig1_layout.npz", allow_pickle=False)
    pts, rid, names = z["points"], z["region_id"], [str(x) for x in z["region_names"]]
    th, lg = z["threads"], z["thread_long"].astype(bool)
    fig = plt.figure(figsize=(7.4, 3.6))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    for i, (a, b) in enumerate(th):
        if not lg[i] and i % 6:                       # every 6th local thread, all long threads
            continue
        ax.plot(*np.c_[pts[a], pts[b]], color="#e07b2a" if lg[i] else "#c9c8c3", lw=0.5 if lg[i] else 0.3,
                alpha=0.8 if lg[i] else 0.5)
    for r, nm in enumerate(names):
        m = rid == r
        lab = nm if nm in ("input", "output_L", "output_R") else ("interior (6 regions)" if nm == "interior_0" else None)
        ax.scatter(*pts[m].T, s=1.5, color=REGION_COLORS[r], depthshade=False, label=lab)
    ax.plot([], [], color="#e07b2a", lw=0.8, label=f"long thread (all {int(lg.sum())})")
    ax.plot([], [], color="#c9c8c3", lw=0.8, label="local thread (1 in 6 shown)")
    ax.set_box_aspect((1, 1, 1))
    for f_ in (ax.set_xlim, ax.set_ylim, ax.set_zlim):
        f_(-1, 1)
    ax.set_xticks([-1, 0, 1]); ax.set_yticks([-1, 0, 1]); ax.set_zticks([-1, 0, 1])
    ax.view_init(elev=14, azim=-60)
    # legend below the ball, clear of the points (fix of 26 Nov 2026), on a white background so
    # nothing behind it can hide "1 in 6 shown" (6 Dec 2026)
    leg = ax.legend(loc="upper center", fontsize=6, frameon=True, markerscale=4, ncol=2, bbox_to_anchor=(0.5, -0.07))
    leg.get_frame().set(facecolor="white", edgecolor="none", alpha=1.0)
    ax.set_title("2,000 points in a unit ball", fontsize=8)
    ax.text2D(-0.02, 0.98, "a", transform=ax.transAxes, fontsize=10, fontweight="bold")
    # interior sketch
    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    cen, r = z["centre"], float(z["r_p"])
    u, v = np.mgrid[0:2 * np.pi:30j, 0:np.pi:16j]
    ax2.plot_wireframe(cen[0] + r * np.cos(u) * np.sin(v), cen[1] + r * np.sin(u) * np.sin(v),
                       cen[2] + r * np.cos(v), color="#d6d5d0", lw=0.3)
    for k, (ex, en) in enumerate(z["chord_ends"]):
        ax2.plot(*np.c_[ex, en], color="#52514e", lw=1.0)
        ax2.scatter(*en, s=6, color="#2a78d6", depthshade=False)
        ax2.scatter(*ex, s=6, color="#8a8984", marker="x", depthshade=False)
    cc, core = z["contacts"], z["contact_core"].astype(bool)
    if cc.size:
        ax2.scatter(*cc[core].T, s=22, color="#c8372d", depthshade=False, label="core contact (3 per point)")
        if (~core).any():
            ax2.scatter(*cc[~core].T, s=22, color="#f0a020", depthshade=False, label="extra contact (gap < δ)")
    ax2.scatter([], [], s=6, color="#2a78d6", label="chord entry (toward other host)")
    ax2.scatter([], [], s=6, color="#8a8984", marker="x", label="chord exit (free end)")
    for f_, i in ((ax2.set_xlim, 0), (ax2.set_ylim, 1), (ax2.set_zlim, 2)):
        f_(cen[i] - r, cen[i] + r)
    ax2.set_box_aspect((1, 1, 1))
    ax2.set_xticks([]); ax2.set_yticks([]); ax2.set_zticks([])
    ax2.view_init(elev=20, azim=-50)
    leg2 = ax2.legend(loc="upper center", fontsize=6, frameon=True, ncol=2, bbox_to_anchor=(0.5, -0.07))
    leg2.get_frame().set(facecolor="white", edgecolor="none", alpha=1.0)
    ax2.set_title(f"inside one point: {len(z['chord_ends'])} chords", fontsize=8)
    ax2.text2D(-0.02, 0.98, "b", transform=ax2.transAxes, fontsize=10, fontweight="bold")
    fig.tight_layout()
    _save(fig, "fig1_layout_and_point")
    plt.close(fig)
    return {"point": int(z["point"]), "chords": int(len(z["chord_ends"])), "contacts": int(cc.shape[0]),
            "core": int(core.sum()), "run": str(z["run"]), "long_threads": int(lg.sum()), "threads": int(lg.size)}


def _stage1():
    return json.loads((DATA / "stage1_phaseC.json").read_text())


def fig2(plt):
    from matplotlib.patches import Patch
    d = _stage1()
    grid = d["grid"]
    rows = [(n0, s) for n0 in (2000, 5000, 10000) for s in (1, 2, 3)]
    fig, ax = plt.subplots(figsize=(7.4, 3.0))
    look = {(r["n0"], r["seed"], r["G"]): r for r in d["runs"]}
    for yi, (n0, s) in enumerate(rows):
        for xi, g in enumerate(grid):
            r = look.get((n0, s, g))
            if r is None:
                col, hatch = C["not_run"], "////"
            else:
                col = C["saturated"] if r["saturated"] else C[r["tail_class"]]
                hatch = None
            ax.add_patch(plt.Rectangle((xi, yi), 0.94, 0.9, facecolor=col, edgecolor=C["grid"] if r is None else "none",
                                       hatch=hatch, lw=0.4))
            if r is not None and r["early_stopped"]:
                ax.plot(xi + 0.47, yi + 0.45, marker=".", color="white", ms=3)
    ax.set_xlim(0, len(grid)); ax.set_ylim(len(rows), 0)
    ax.set_xticks(np.arange(len(grid)) + 0.47)
    ax.set_xticklabels([f"{g:g}" for g in grid], rotation=90, fontsize=6.5)
    ax.set_yticks(np.arange(len(rows)) + 0.45)
    ax.set_yticklabels([f"N0 {n0:,}, seed {s}" for n0, s in rows], fontsize=7)
    ax.set_xlabel("strike strength G (final grid; spacing is not uniform)")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.legend(handles=[Patch(color=C["dies"], label="dies quickly"), Patch(color=C["slow_fade"], label="slow fade (window)"),
                       Patch(color=C["holds"], label="holds"), Patch(color=C["saturated"], label="saturated"),
                       Patch(facecolor="white", edgecolor=C["grid"], hatch="////", label="not run (band only)"),
                       plt.Line2D([], [], color=C["ink2"], marker=".", lw=0, ms=6, label="early-stopped")],
              ncol=6, fontsize=6.5, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout()
    _save(fig, "fig2_stage1_tail_outcome")
    plt.close(fig)
    counts = {}
    for r in d["runs"]:
        k = "saturated" if r["saturated"] else r["tail_class"]
        counts[k] = counts.get(k, 0) + 1
    return {"runs": len(d["runs"]), "classes": counts, "early_stopped": sum(r["early_stopped"] for r in d["runs"])}


def fig3(plt):
    d = _stage1()
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.9), gridspec_kw={"width_ratios": [1, 1.3]})
    for ax, (lo, hi), lab in zip(axes, ((0.95, 2.0), (1.33, 1.56)), "ab"):
        for n0, dx in ((2000, -0.003), (5000, 0.0), (10000, 0.003)):
            for s in (1, 2, 3):
                rr = sorted([r for r in d["runs"] if r["n0"] == n0 and r["seed"] == s and lo <= r["G"] <= hi],
                            key=lambda r: r["G"])
                if not rr:
                    continue
                g = np.array([r["G"] for r in rr]) + (dx if lab == "b" else 0)
                m = np.array([r["m_direct"] for r in rr])
                el = np.array([r["m_direct"] - (r["ci_low"] if r["ci_low"] is not None else r["m_direct"]) for r in rr])
                eh = np.array([(r["ci_high"] if r["ci_high"] is not None else r["m_direct"]) - r["m_direct"] for r in rr])
                early = np.array([r["early_stopped"] for r in rr])
                ax.plot(g, m, color=C[n0], lw=0.8, alpha=0.7)
                ax.errorbar(g[~early], m[~early], yerr=[el[~early], eh[~early]], fmt=SEED_MARK[s], ms=2.6,
                            color=C[n0], lw=0.6, capsize=0)
                if early.any():
                    ax.plot(g[early], m[early], SEED_MARK[s], ms=2.6, mfc="white", mec=C[n0], lw=0)
        for y in (0.95, 1.0):
            ax.axhline(y, color=C["ink2"], lw=0.5, ls=":")
        ax.set_xlabel("strike strength G")
        _label(ax, lab, -0.14)
    axes[0].set_ylabel("direct branching ratio m_direct\n(1 − poked fires / all fires)")
    axes[1].set_title("zoom on the edge", fontsize=8)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=C[n], lw=1.5, label=f"N0 = {n:,}") for n in (2000, 5000, 10000)]
    h += [Line2D([], [], color=C["ink2"], marker=SEED_MARK[s], lw=0, ms=3, label=f"seed {s}") for s in (1, 2, 3)]
    h += [Line2D([], [], color=C["ink2"], marker="o", mfc="white", lw=0, ms=3, label="early-stopped")]
    axes[0].legend(handles=h, fontsize=6, frameon=False, loc="lower right")
    fig.tight_layout()
    _save(fig, "fig3_stage1_branching_ratio")
    plt.close(fig)
    return {}


def fig4(plt):
    z = np.load(DATA / "fig4_stage2a_firing.npz")
    n0 = int(z["n0"])
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.7), gridspec_kw={"width_ratios": [2.2, 1]})
    ax = axes[0]
    blk, bin_tu, tau = int(z["block"]), float(z["bin_tu"]), float(z["tau_theta"])
    t = (np.arange(z["block_mean"].size) + 0.5) * blk * bin_tu / tau
    ax.plot(t, z["block_mean"] / n0 * 100, color=C["ink"], lw=0.8)
    ax.axvline(int(z["hold_first"]) * bin_tu / tau, color=C["ink2"], lw=0.5, ls=":")
    ax.text(int(z["hold_first"]) * bin_tu / tau, ax.get_ylim()[1] if False else 0.98, " hold checks begin", fontsize=6,
            color=C["ink2"], transform=ax.get_xaxis_transform(), va="top")
    ax.set_xlabel("time (τ_θ, threshold time constant)")
    ax.set_ylabel(f"firings per bin, % of {n0:,} points\n(mean over {blk:,}-bin blocks)")
    ax.set_ylim(bottom=0)
    _label(ax, "a", -0.1)
    ax = axes[1]
    nb = z["driven"].size
    x = np.arange(-nb, z["tail"].size)
    y = np.r_[z["driven"], z["tail"]] / n0 * 100
    ax.plot(x, y, color=C["ink"], lw=0.3)
    ax.axvline(0, color=C["holds"], lw=0.8)
    ax.text(0, 0.98, " pokes stop", fontsize=6, color=C["holds"], transform=ax.get_xaxis_transform(), va="top")
    ax.set_xlabel("bins from the last hold check")
    ax.set_ylim(bottom=0)
    ax.set_title(f"last hold check: {str(z['tail_class'])}", fontsize=8)
    _label(ax, "b", -0.15)
    fig.tight_layout()
    _save(fig, "fig4_stage2a_firing")
    plt.close(fig)
    return {"tail_class": str(z["tail_class"])}


def fig5(plt):
    d = json.loads((DATA / "fig5_p3c_gap.json").read_text())
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.9), sharey=True)
    style = {"G1.00 vs G2.00": (C["pair_start"], "-"), "G1.00 vs G1.45": (C["pair_start"], "--"),
             "G1.45 vs G2.00": (C["pair_mid"], "-")}
    for ax, key, lab, title in ((axes[0], "main", "a", "main run (layouts 1-3, 3.5 τ_θ)"),
                                (axes[1], "followup", "b", "follow-up (layouts 20-22, 5 τ_θ)")):
        for seed, v in d[key].items():
            t = np.array(v["times"])
            for pair, gap in v["pairs"].items():
                if pair in style:
                    col, ls = style[pair]
                    lw = 0.9
                else:
                    col, ls, lw = C["pair_twin"], "-", 0.6
                ax.plot(t, np.array(gap) * 100, color=col, ls=ls, lw=lw, alpha=0.85)
        ax.axhline(d["twin_floor"] * 100, color=C["ink"], lw=0.7, ls=":")
        ax.text(ax.get_xlim()[0] if False else 0.02, d["twin_floor"] * 100, " twin floor 0.37%", fontsize=6,
                transform=ax.get_yaxis_transform(), va="bottom")
        ax.set_xlabel("time (τ_θ)")
        ax.set_title(title, fontsize=8)
        _label(ax, lab, -0.12)
    axes[0].set_ylabel("per-point threshold gap between two runs\nmean |Δ log(θ/G)|, %")
    axes[0].set_ylim(bottom=0)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=st[0], ls=st[1], label=p) for p, st in style.items()]
    h.append(Line2D([], [], color=C["pair_twin"], label="same-start twins (G1.45)"))
    axes[1].legend(handles=h, fontsize=6, frameon=False, loc="upper right")
    fig.tight_layout()
    _save(fig, "fig5_stage2a_p3c_gap")
    plt.close(fig)
    return {}


def fig6(plt):
    d = json.loads((DATA / "fig6_stage3_lean.json").read_text())["pooled"]
    layers = ["input", "1 hop", "2 hops", "3 hops", "4 hops", "5+ hops", "output"]
    fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.7), gridspec_kw={"width_ratios": [1, 1, 1]})
    x = np.arange(len(layers))
    for ax, sm, lab in ((axes[0], 1, "a"), (axes[1], 5, "b")):
        for v, name in (("none", "no calming"), ("a2", "local calming (a2)")):
            p = d[f"{v}_x{sm}"]
            ax.errorbar(x, [p[k]["lean"] for k in layers], yerr=[1.96 * p[k]["se"] for k in layers],
                        color=C[v], marker="o", ms=3, lw=1.3, capsize=1.5, label=name)
        ax.axhline(0, color=C["ink2"], lw=0.5)
        ax.set_xticks(x); ax.set_xticklabels(layers, rotation=35, ha="right")
        ax.set_title(f"smell ×{sm}", fontsize=8)
        _label(ax, lab, -0.2)
    axes[0].set_ylabel("food-side lean\n(food side − other) / both")
    axes[0].legend(fontsize=6, frameon=False)
    ax = axes[2]
    for sm, ls in ((1, "--"), (5, "-")):
        for v in ("none", "a2"):
            p = d[f"{v}_x{sm}"]
            ax.errorbar(x[1:], [p[k]["lean"] for k in layers[1:]], yerr=[1.96 * p[k]["se"] for k in layers[1:]],
                        color=C[v], ls=ls, marker="o", ms=2.5, lw=1.0, capsize=1.5)
    ax.axhline(0, color=C["ink2"], lw=0.5)
    ax.set_xticks(x[1:]); ax.set_xticklabels(layers[1:], rotation=35, ha="right")
    ax.set_title("1 hop onward, zoomed (dashed ×1, solid ×5)", fontsize=7)
    _label(ax, "c", -0.2)
    fig.text(0.99, 0.01, DEV, ha="right", fontsize=6, color=C["ink2"], style="italic")
    fig.tight_layout()
    _save(fig, "fig6_stage3_lean_by_hop")
    plt.close(fig)
    return {}


def draw() -> None:
    plt = _style()
    info = {}
    for f in (fig1, fig2, fig3, fig4, fig5, fig6):
        info[f.__name__] = f(plt)
        print(f.__name__, info[f.__name__])
    (DATA / "draw_info.json").write_text(json.dumps(info, indent=1))


if __name__ == "__main__":
    DATA.mkdir(parents=True, exist_ok=True)
    if sys.argv[1] == "extract":
        for step in sys.argv[2:] or ["stage1", "layout", "2a", "stage3"]:
            {"stage1": extract_stage1, "layout": extract_layout, "2a": extract_2a, "stage3": extract_stage3}[step]()
    elif sys.argv[1] == "draw":
        draw()
