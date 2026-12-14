# Stage 3: in development, no results claimed.
"""Stage 3 inhibition probes a1 and a2 (the author, 25 Nov 2026). **Dev only, never counts; the
probes are never used in a life.** B1 (calming points) is a dev-only switch, not on the
whitelist; it is used here only because the author named these probes.

Same setup as the ceiling probe (scripts/stage3_ceiling_probe_2026_11_24.py): clamped world,
energy held, layouts 101-103, normal strengths (every thread 1), smell x1 and x5, 10 no-food
windows then 6 food episodes (76 windows), the same start states and world seeds. Added:

* a1, calming points as built (STAGE2_SPEC.md §7.1, proposed numbers §7.3): 20% of points are
  calming; a calming point that fires sends no strike; every point its lone strike would reach
  above 0.1 theta has its threshold raised by 50%, decaying over one rest period.
* a2, local calming: as a1, but a calming point reaches only the points it shares a thread with
  (its direct neighbours; dev value, decided 25 Nov from "nearby": inhibition acts where the
  point's own strike first lands). The reach delays are a1's.

Start: the B1 engine is built for the layout, then the start state (waves, rests, thresholds,
A6 and thread resources) is copied in from the top-up snapshot (snapshot.transplant_state plus
the B2 resource), with the calming state at rest. A control built the same way with calming off
must equal the ceiling probe's normal run, window for window (checked by `check`).

  python scripts/stage3_inhibition_probe_2026_11_25.py check <start folder>
  python scripts/stage3_inhibition_probe_2026_11_25.py run <start folder>
  python scripts/stage3_inhibition_probe_2026_11_25.py report <this run folder> <ceiling probe run folder>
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

from sage import config as config_mod, provenance, snapshot  # noqa: E402
from sage import stage3 as s3  # noqa: E402
import stage3_ceiling_probe_2026_11_24 as P  # noqa: E402

LAYOUTS = P.LAYOUTS
SMELL = (1, 5)
VARIANTS = ("a1", "a2")
# STAGE2_SPEC.md §7.3, the proposed B1 numbers (none locked)
B1 = {"calming.enabled": True, "calming.fraction": 0.20, "calming.reach_amplitude": 0.1,
      "calming.raise": 0.5, "calming.duration_rest_periods": 1.0, "calming.strike_excites": False}
WORKERS = 3
LABEL = "Stage 3 inhibition probe, never counts"
OUT = REPO / "runs" / "stage3_inhibition_probe"
GUARD = OUT / "commit.json"
REPORT = REPO / "reports" / "stage3_inhibition_probe_2026-11-25"
COLORS = {"none": "#8a8984", "a1": "#2a78d6", "a2": "#eb6834"}
INK, INK2 = "#0b0b0b", "#52514e"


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


def engine_for(seed: int, variant: str):
    """The layout's engine with calming per ``variant`` ("none", "a1", "a2"), in the start state."""
    P.OUT = OUT
    cfg, ref = P.setup()
    if variant != "none":
        cfg = config_mod.apply_overrides(cfg, B1)
    engine = s3.build_engine(cfg, ref, seed)
    start = OUT / f"layout{seed}" / "start" / "start.npz"
    snapshot.transplant_state(start, engine, ("buf", "line_pos", "rest", "u_prev", "poked", "rng_state",
                                              "theta_now", "homeo_rate", "homeo_hits", "step"))
    with np.load(start) as z:
        engine.tire_r[...] = z["tire_r"]
        engine.scale_rest[...] = z["scale_rest"]
    info = dict(engine.mech_settings.get("calming", {}))
    if variant == "a2":
        info.update(localise(engine))
    return engine, info


def localise(engine) -> dict:
    """a2: keep only reach pairs whose target shares a thread with the calming point."""
    th = engine.geom.threads.astype(np.int64)
    n = engine.geom.n_points
    nb = [set() for _ in range(n)]
    for a, b in th:
        nb[a].add(int(b))
        nb[b].add(int(a))
    ip, tg, dl = engine.reach_indptr, engine.reach_target, engine.reach_delay
    keep = np.zeros(tg.size, bool)
    for p in range(n):
        lo, hi = ip[p], ip[p + 1]
        if hi > lo:
            keep[lo:hi] = [int(t) in nb[p] for t in tg[lo:hi]]
    counts = np.array([keep[ip[p]:ip[p + 1]].sum() for p in range(n)], np.int64)
    new_ip = np.zeros(n + 1, np.int64)
    np.cumsum(counts, out=new_ip[1:])
    engine.reach_indptr, engine.reach_target, engine.reach_delay = new_ip, tg[keep].copy(), dl[keep].copy()
    x = engine.geom.points[:, 0]
    src = np.repeat(np.arange(n), counts)
    tgt = engine.reach_target
    calm = np.flatnonzero(counts > 0)
    return {"local": "direct thread neighbours", "reached_pairs_local": int(tgt.size),
            "reached_per_calming_point_local": float(tgt.size / max(1, (engine.calm_flag > 0).sum())),
            "share_pairs_crossing_mirror": float(np.mean((x[src] > 0) != (x[tgt] > 0))) if tgt.size else 0.0,
            "calming_points_reaching_any": int(calm.size)}


def run_one(seed: int, variant: str, smell: int, out: Path | None = None, n_windows: int | None = None) -> str:
    out = out or OUT / f"layout{seed}" / f"{variant}_x{smell}"
    if (out / "result.npz").is_file():
        return f"{seed} {variant} x{smell} already done"
    s3.SMELL_MAX = 20.0 * smell
    t0 = time.perf_counter()
    engine, info = engine_for(seed, variant)
    t_build = time.perf_counter() - t0
    n_w = n_windows or P.N_WINDOWS
    W = s3.window_bins(engine)
    world = s3.World(engine, s3.WorldParams(mode="clamped", window_bins=W, energy_counted=False, gap_windows=1),
                     seed=seed * 1000 + P.WORLD_SEED_BASE)
    world.s.gap = P.BASELINE_WINDOWS
    names = engine.geom.region_names
    region_of = engine.geom.region_id.astype(np.int64)
    ev = s3._events(engine.geom.n_points, engine.lines.bin_steps)
    counts = np.zeros((n_w, engine.geom.n_points), np.int32)
    side = np.zeros(n_w, np.int8)
    dist = np.zeros(n_w, np.int8)
    smell_pokes = np.zeros(n_w, np.int64)
    pc = np.zeros(engine.geom.n_points, np.int64)
    for w in range(n_w):
        side[w], dist[w] = world.food_side(), world.distance()
        pc[:] = 0
        lr = np.zeros(2, np.int64)
        for _ in range(W):
            reg, _, pokes = s3.advance_bin(engine, world, ev, region_of, len(names), None, pc)
            lr += (reg[names.index("output_L")], reg[names.index("output_R")])
            smell_pokes[w] += pokes["L"] + pokes["R"]
        counts[w] = pc
        world.end_window(int(lr[0]), int(lr[1]))
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "result.npz", counts=counts, side=side, dist=dist, smell_pokes=smell_pokes,
                        x=engine.geom.points[:, 0], region_id=engine.geom.region_id,
                        threads=engine.geom.threads, gain=engine.thread_gain,
                        calming=(engine.calm_flag > 0) if variant != "none" else np.zeros(engine.geom.n_points, bool))
    (out / "config.json").write_text(json.dumps({"label": LABEL, "layout": seed, "variant": variant, "smell": smell,
                                                 "smell_max": s3.SMELL_MAX, "window_bins": W, "n_windows": n_w,
                                                 "calming": info, "region_names": list(names),
                                                 "build_seconds": t_build, "seconds": time.perf_counter() - t0},
                                                indent=1, default=float))
    return f"{seed} {variant} x{smell}: {time.perf_counter() - t0:.0f} s (build {t_build:.0f} s)"


def check(src: Path, tmp: Path, ceiling_runs: Path) -> None:
    """A control with calming off, built by transplant, must equal the ceiling probe's normal
    run for the first windows; a1 must differ."""
    P.OUT = OUT
    P.prepare(Path(src))
    n = 3
    run_one(101, "none", 1, tmp / "none", n)
    with np.load(tmp / "none" / "result.npz") as a, np.load(ceiling_runs / "layout101" / "normal_x1" / "result.npz") as b:
        same = np.array_equal(a["counts"], b["counts"][:n])
    print("control equals the ceiling probe's normal run:", same)
    if not same:
        raise SystemExit("transplant control differs; stop")


def _job(a):
    return run_one(*a)


def run(src: Path) -> None:
    guard()
    P.OUT = OUT
    P.prepare(Path(src))
    jobs = [(s, v, sm) for v in VARIANTS for sm in SMELL for s in LAYOUTS]
    with mp.get_context("spawn").Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, jobs):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all inhibition probe runs done")


def report(this: Path, ceiling: Path) -> None:
    res = {"label": LABEL, "data": [str(this), str(ceiling)], "runs": {}, "pooled": {}}
    for v in ("none",) + VARIANTS:
        for sm in SMELL:
            rr = []
            for seed in LAYOUTS:
                f = (ceiling / f"layout{seed}" / f"normal_x{sm}") if v == "none" else (this / f"layout{seed}" / f"{v}_x{sm}")
                cj = json.loads((f / "config.json").read_text())
                with np.load(f / "result.npz") as z:
                    zz = {k: z[k] for k in z.files}
                r = P.leans(zz, cj["region_names"])
                rid = zz["region_id"]
                food = zz["side"] != 0
                inp = np.isin(rid, [cj["region_names"].index("input_L"), cj["region_names"].index("input_R")])
                r["smell_share_of_input_firing"] = float(zz["smell_pokes"][food].sum() / max(1, zz["counts"][food][:, inp].sum()))
                r["firings_per_window"] = float(zz["counts"].sum(1).mean())
                out_ = np.isin(rid, [cj["region_names"].index("output_L"), cj["region_names"].index("output_R")])
                lr = P.out_lr(zz, cj["region_names"])
                tot = zz["counts"][:, out_].sum(1)
                r["output_decisiveness"] = float(np.mean(np.abs(lr) / np.maximum(tot, 1)))
                r["calming"] = cj.get("calming", {})
                res["runs"][f"{seed}_{v}_x{sm}"] = r
                rr.append(r)
            k = f"{v}_x{sm}"
            res["pooled"][k] = {nm: {"lean": float(np.mean([r[nm]["lean"] for r in rr])),
                                     "se": float(np.sqrt(np.sum([r[nm]["se"] ** 2 for r in rr])) / len(rr)),
                                     "per_layout": [round(r[nm]["lean"], 4) for r in rr]} for nm in P.LAYER_NAMES}
            res["pooled"][k]["move_toward"] = float(np.mean([r["move_toward"] for r in rr]))
            res["pooled"][k]["firings_per_window"] = float(np.mean([r["firings_per_window"] for r in rr]))
            res["pooled"][k]["output_decisiveness"] = float(np.mean([r["output_decisiveness"] for r in rr]))
            res["pooled"][k]["smell_share_of_input_firing"] = float(np.mean([r["smell_share_of_input_firing"] for r in rr]))
            inp_lean = res["pooled"][k]["input"]["lean"]
            res["pooled"][k]["kept_vs_input"] = {nm: res["pooled"][k][nm]["lean"] / inp_lean for nm in P.LAYER_NAMES}
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1, default=float))
    figure(res["pooled"])
    for k, v in res["pooled"].items():
        print(k, " ".join(f"{nm}={v[nm]['lean']:+.4f}" for nm in P.LAYER_NAMES),
              f"out95=±{1.96 * v['output']['se']:.4f} toward={v['move_toward']:.3f} fire/win={v['firings_per_window']:.0f}",
              f"decisive={v['output_decisiveness']:.3f} smell%={100 * v['smell_share_of_input_firing']:.1f}")


def figure(pooled: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 0.6,
                         "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42})
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.8), sharey=True)
    x = np.arange(len(P.LAYER_NAMES))
    labels = {"none": "no calming", "a1": "a1: calming as built", "a2": "a2: local calming"}
    for ax, sm, letter in zip(axs, SMELL, "ab"):
        for v in ("none",) + VARIANTS:
            p = pooled[f"{v}_x{sm}"]
            y = np.array([p[nm]["lean"] for nm in P.LAYER_NAMES])
            e = np.array([p[nm]["se"] for nm in P.LAYER_NAMES])
            ax.errorbar(x, y, yerr=1.96 * e, color=COLORS[v], marker="o", ms=3.5, lw=1.6, capsize=2, label=labels[v])
        ax.axhline(0, color=INK2, lw=0.6)
        ax.set_xticks(x, P.LAYER_NAMES, rotation=30, ha="right")
        ax.set_title(f"smell x{sm}", fontsize=8, color=INK)
        ax.text(-0.12, 1.04, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", color=INK, va="bottom")
    axs[0].set_ylabel("lean toward the food side\n(food side - other) / both")
    axs[0].legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig(REPORT / "fig1_lean_by_layer.png", dpi=300)
    fig.savefig(REPORT / "fig1_lean_by_layer.pdf")
    plt.close(fig)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check" and len(sys.argv) > 3:
        check(Path(sys.argv[2]), OUT / "check", Path(sys.argv[3]))
    elif cmd == "run" and len(sys.argv) > 2:
        run(Path(sys.argv[2]))
    elif cmd == "report" and len(sys.argv) > 3:
        report(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        raise SystemExit(__doc__)
