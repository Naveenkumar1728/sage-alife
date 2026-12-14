# Stage 3: in development, no results claimed.
"""Stage 3 ceiling probe (the author, 24 Nov 2026). **Dev only, never counts; the probe is never
used in a life.**

Question: can the current learning rule's best possible end state, or a louder smell, make the
output regions lean toward the food? And where along the way from input to output is the
food-side lean lost?

Design (dev layouts 101-103 only):
* Strengths: "normal" (every thread 1) or "ceiling": threads only on a short (<= 3 hops)
  same-side path (input_L -> output_L or input_R -> output_R) at the rule's upper limit 2,
  threads only on a short crossed path at its lower limit 0.5, all others 1. Set by hand, for
  this probe only. "wide" (the author, 25 Nov): the same threads at 5 and 0.
* Smell: x1, x2, x5 the decided SMELL_MAX (a world setting), patched in the probe process only.
* World: clamped mode (food fixed at 3, 2, 1 steps in turn, Sage cannot move), energy held (no
  hunger pokes, no damage, no learning). The first 10 windows have no food (the noise baseline);
  then food episodes of 10 windows with 1 window between them, 6 episodes. 76 windows per run.
* Start: each layout's top-up start state of the 19 Nov dev checks (copied, with checksums);
  every run starts from it afresh. World seed = layout x 1000 + 500 (the same for all six runs of
  a layout).
* Per window, each point's firings are saved; the report groups points by hop distance from the
  input and by side of the mirror plane (x < 0 left, x > 0 right).

  python scripts/stage3_ceiling_probe_2026_11_24.py run <folder with layout*/topup and the reference>
  python scripts/stage3_ceiling_probe_2026_11_24.py run <folder> wide     # 25 Nov: the wide runs only
  python scripts/stage3_ceiling_probe_2026_11_24.py report <run folder> [<run folder> ...]

Runs from its own pinned copy; refuses a dirty tree or a changed commit. Output:
runs/stage3_ceiling_probe/ (git-ignored); report: reports/stage3_ceiling_probe_2026-11-24/.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import multiprocessing as mp
import shutil
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from sage import config, provenance, snapshot  # noqa: E402
from sage import stage3 as s3  # noqa: E402

LAYOUTS = (101, 102, 103)
STRENGTHS = ("normal", "ceiling", "wide")
# hand-set limits: (same-side-only short threads, crossed-only short threads). "wide" added 25 Nov.
LIMITS = {"ceiling": (s3.STRENGTH_MAX, s3.STRENGTH_MIN), "wide": (5.0, 0.0)}
SMELL = (1, 2, 5)
SHORT_HOPS = 3                   # as the 19 Nov reports: a short path is at most 3 hops, input to output
BASELINE_WINDOWS = 10            # the World's first gap: no food
EPISODES = 6
N_WINDOWS = BASELINE_WINDOWS + EPISODES * (s3.TIME_LIMIT_WINDOWS + 1)
WORLD_SEED_BASE = 500
WORKERS = 3
LABEL = "Stage 3 ceiling probe, never counts"
OUT = REPO / "runs" / "stage3_ceiling_probe"
GUARD = OUT / "commit.json"
REPORT = REPO / "reports" / "stage3_ceiling_probe_2026-11-24"
MAX_LAYER = 5                    # hop layers 1..4 and "5 or more"
COLORS = {1: "#9ec5ef", 2: "#2a78d6", 5: "#0b3d7a"}
INK, INK2 = "#0b0b0b", "#52514e"


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def setup():
    cfg = s3.stage3_config(config.load(REPO / "configs" / "baseline.toml"))
    return cfg, s3.get_reference(OUT, cfg)


def guard() -> None:
    info = provenance.git_info(REPO)
    if not info["complete"] or info["dirty"]:
        raise SystemExit(f"refusing to run: the tree is not clean ({'; '.join(info['notes'])})")
    OUT.mkdir(parents=True, exist_ok=True)
    if GUARD.is_file():
        old = json.loads(GUARD.read_text())["commit"]
        if old != info["commit"]:
            raise SystemExit(f"refusing to resume under different code ({info['commit']} vs {old})")
    else:
        GUARD.write_text(json.dumps({"commit": info["commit"]}))


def prepare(src: Path) -> None:
    rec = {"source": str(src), "files": {}}
    for seed in LAYOUTS:
        dst = OUT / f"layout{seed}" / "start"
        dst.mkdir(parents=True, exist_ok=True)
        for name in ("start.npz", "summary.json"):
            if not (dst / name).is_file():
                shutil.copy2(src / f"layout{seed}" / "topup" / name, dst / name)
            rec["files"][f"layout{seed}/start/{name}"] = _sha(dst / name)
    ref = src / s3.REFERENCE_FILE.format(n0=s3.N0)
    if not (OUT / ref.name).is_file():
        shutil.copy2(ref, OUT / ref.name)
    (OUT / "start_source.json").write_text(json.dumps(rec, indent=1))


def ceiling_gain(geom, hi: float = s3.STRENGTH_MAX, lo: float = s3.STRENGTH_MIN) -> tuple[np.ndarray, dict]:
    """Hand-set strengths: ``hi`` on short same-side-only threads, ``lo`` on short crossed-only."""
    import stage3_learning_dev_report_2026_11_19 as base
    assert base.SHORT_HOPS == SHORT_HOPS
    paths = base.path_threads(geom.n_points, geom.region_id.astype(int), list(geom.region_names),
                              geom.threads.astype(np.int64))
    same = paths["input_L->output_L"]["on_path"] | paths["input_R->output_R"]["on_path"]
    crossed = paths["input_L->output_R"]["on_path"] | paths["input_R->output_L"]["on_path"]
    g = np.ones(geom.threads.shape[0])
    g[same & ~crossed] = hi
    g[crossed & ~same] = lo
    return g, {"n_up": int((same & ~crossed).sum()), "n_down": int((crossed & ~same).sum()),
               "n_both": int((same & crossed).sum()), "n_threads": int(g.size),
               "shortest_hops": {k: v["shortest_hops"] for k, v in paths.items()}}


def run_one(seed: int, strength: str, smell: int) -> str:
    f = OUT / f"layout{seed}" / f"{strength}_x{smell}"
    if (f / "result.npz").is_file():
        return f"{seed} {strength} x{smell} already done"
    s3.SMELL_MAX = 20.0 * smell                 # the probe's own process only (a world setting)
    cfg, ref = setup()
    engine = s3.build_engine(cfg, ref, seed)
    snapshot.load_snapshot(OUT / f"layout{seed}" / "start" / "start.npz", engine)
    info = {}
    if strength in LIMITS:
        g, info = ceiling_gain(engine.geom, *LIMITS[strength])
        engine.thread_gain[:] = g
    W = s3.window_bins(engine)
    world = s3.World(engine, s3.WorldParams(mode="clamped", window_bins=W, energy_counted=False, gap_windows=1),
                     seed=seed * 1000 + WORLD_SEED_BASE)
    world.s.gap = BASELINE_WINDOWS              # the first 10 windows have no food: the noise baseline
    names = engine.geom.region_names
    region_of = engine.geom.region_id.astype(np.int64)
    ev = s3._events(engine.geom.n_points, engine.lines.bin_steps)
    counts = np.zeros((N_WINDOWS, engine.geom.n_points), np.int32)
    side = np.zeros(N_WINDOWS, np.int8)
    dist = np.zeros(N_WINDOWS, np.int8)
    smell_pokes = np.zeros(N_WINDOWS, np.int64)
    t0 = time.perf_counter()
    pc = np.zeros(engine.geom.n_points, np.int64)
    for w in range(N_WINDOWS):
        side[w], dist[w] = world.food_side(), world.distance()
        pc[:] = 0
        lr = np.zeros(2, np.int64)
        for _ in range(W):
            reg, _, pokes = s3.advance_bin(engine, world, ev, region_of, len(names), None, pc)
            lr += (reg[names.index("output_L")], reg[names.index("output_R")])
            smell_pokes[w] += pokes["L"] + pokes["R"]
        counts[w] = pc
        world.end_window(int(lr[0]), int(lr[1]))
    f.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(f / "result.npz", counts=counts, side=side, dist=dist, smell_pokes=smell_pokes,
                        x=engine.geom.points[:, 0], region_id=engine.geom.region_id,
                        threads=engine.geom.threads, gain=engine.thread_gain)
    (f / "config.json").write_text(json.dumps({"label": LABEL, "layout": seed, "strength": strength, "smell": smell,
                                               "smell_max": s3.SMELL_MAX, "window_bins": W, "n_windows": N_WINDOWS,
                                               "world_seed": seed * 1000 + WORLD_SEED_BASE, "ceiling": info,
                                               "region_names": list(names), "seconds": time.perf_counter() - t0,
                                               "commit": json.loads(GUARD.read_text())["commit"]}, indent=1))
    return f"{seed} {strength} x{smell}: {time.perf_counter() - t0:.0f} s"


def _job(a):
    return run_one(*a)


def run(src: Path, strengths=STRENGTHS) -> None:
    guard()
    prepare(Path(src))
    setup()
    jobs = [(s, st, sm) for st in strengths for sm in SMELL for s in LAYOUTS]
    with mp.get_context("spawn").Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, jobs):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all probe runs done; next: python scripts/stage3_ceiling_probe_2026_11_24.py report <run folder>")


# ---------------------------------------------------------------- report

def hop_layers(z, names) -> np.ndarray:
    """Layer per point: 0 = input; 1..MAX_LAYER = hops from the input (capped); -1 = output."""
    import stage3_learning_dev_report_2026_11_19 as base
    rid = z["region_id"]
    inp = np.flatnonzero((rid == names.index("input_L")) | (rid == names.index("input_R")))
    d = base.bfs(rid.size, z["threads"].astype(np.int64), inp)
    layer = np.minimum(d, MAX_LAYER)
    layer[(rid == names.index("output_L")) | (rid == names.index("output_R"))] = -1
    return layer


LAYER_NAMES = ["input", "1 hop", "2 hops", "3 hops", "4 hops", "5+ hops", "output"]


def leans(z, names) -> dict:
    """Food-side lean per layer: per food window, side x (right - left) / (right + left), averaged."""
    layer = hop_layers(z, names)
    right = z["x"] > 0
    c = z["counts"].astype(float)
    side, dist = z["side"].astype(int), z["dist"].astype(int)
    food = side != 0
    out = {}
    for k, nm in zip(list(range(0, MAX_LAYER + 1)) + [-1], LAYER_NAMES):
        m = layer == k
        R, L = c[:, m & right].sum(1), c[:, m & ~right].sum(1)
        tot = R + L
        idx = np.divide(R - L, tot, out=np.zeros_like(tot), where=tot > 0)
        r_, l_ = side == 1, side == -1
        # half the difference between food-right and food-left windows: a fixed left/right firing
        # imbalance (present with or without food) cancels, even when the two sides had unequal episodes
        lean = (idx[r_].mean() - idx[l_].mean()) / 2
        se = np.sqrt(idx[r_].var(ddof=1) / r_.sum() + idx[l_].var(ddof=1) / l_.sum()) / 2
        out[nm] = {"lean": float(lean), "se": float(se), "fixed_bias": float(idx[food].mean()),
                   "naive_lean": float((idx * side)[food].mean()), "windows_right": int(r_.sum()),
                   "windows_left": int(l_.sum()), "no_food_sd": float(idx[~food].std(ddof=1)), "points": int(m.sum()),
                   "by_distance": {int(d): float((idx[r_ & (dist == d)].mean() - idx[l_ & (dist == d)].mean()) / 2)
                                   for d in (1, 2, 3) if (r_ & (dist == d)).any() and (l_ & (dist == d)).any()}}
    out["move_toward"] = float(np.mean(np.sign(out_lr(z, names)[food]) * side[food] > 0))
    return out


def out_lr(z, names) -> np.ndarray:
    rid = z["region_id"]
    c = z["counts"]
    return c[:, rid == names.index("output_R")].sum(1).astype(float) - c[:, rid == names.index("output_L")].sum(1)


def report(folders) -> None:
    """``folders``: run folders, searched in order for each run (the 25 Nov wide runs live apart)."""
    folders = [Path(x) for x in folders]
    res = {"label": LABEL, "data": [str(x) for x in folders], "runs": {}}
    for seed in LAYOUTS:
        for st in STRENGTHS:
            for sm in SMELL:
                f = next(d / f"layout{seed}" / f"{st}_x{sm}" for d in folders
                         if (d / f"layout{seed}" / f"{st}_x{sm}" / "result.npz").is_file())
                cfgj = json.loads((f / "config.json").read_text())
                with np.load(f / "result.npz") as z:
                    zz = {k: z[k] for k in z.files}
                r = leans(zz, cfgj["region_names"])
                r["ceiling"] = cfgj["ceiling"]
                r["smell_pokes_per_food_window"] = float(zz["smell_pokes"][zz["side"] != 0].mean())
                rid = zz["region_id"]
                inp = (rid == cfgj["region_names"].index("input_L")) | (rid == cfgj["region_names"].index("input_R"))
                r["smell_share_of_input_firing"] = float(zz["smell_pokes"][zz["side"] != 0].sum()
                                                         / max(1, zz["counts"][zz["side"] != 0][:, inp].sum()))
                r["seconds"] = cfgj["seconds"]
                res["runs"][f"{seed}_{st}_x{sm}"] = r
    pooled = {}
    for st in STRENGTHS:
        for sm in SMELL:
            rr = [res["runs"][f"{s}_{st}_x{sm}"] for s in LAYOUTS]
            pooled[f"{st}_x{sm}"] = {nm: {"lean": float(np.mean([r[nm]["lean"] for r in rr])),
                                          "se": float(np.sqrt(np.sum([r[nm]["se"] ** 2 for r in rr])) / len(rr)),
                                          "per_layout": [round(r[nm]["lean"], 4) for r in rr]}
                                     for nm in LAYER_NAMES}
            pooled[f"{st}_x{sm}"]["move_toward"] = float(np.mean([r["move_toward"] for r in rr]))
            pooled[f"{st}_x{sm}"]["smell_share_of_input_firing"] = float(
                np.mean([r["smell_share_of_input_firing"] for r in rr]))
            inp = pooled[f"{st}_x{sm}"]["input"]["lean"]
            pooled[f"{st}_x{sm}"]["kept_vs_input"] = {nm: pooled[f"{st}_x{sm}"][nm]["lean"] / inp for nm in LAYER_NAMES}
    res["pooled"] = pooled
    res["no_food_sd_output"] = float(np.mean([r["output"]["no_food_sd"] for r in res["runs"].values()]))
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1))
    figure(pooled)
    for k, v in pooled.items():
        print(k, " ".join(f"{nm}={v[nm]['lean']:+.4f}" for nm in LAYER_NAMES), f"toward={v['move_toward']:.3f}",
              f"smell%={100 * v['smell_share_of_input_firing']:.1f}")


def figure(pooled: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 0.6,
                         "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42})
    fig, axs = plt.subplots(1, 3, figsize=(9.6, 2.8), sharey=True)
    x = np.arange(len(LAYER_NAMES))
    for ax, st, letter in zip(axs, STRENGTHS, "abc"):
        for sm in SMELL:
            p = pooled[f"{st}_x{sm}"]
            y = np.array([p[nm]["lean"] for nm in LAYER_NAMES])
            e = np.array([p[nm]["se"] for nm in LAYER_NAMES])
            ax.errorbar(x, y, yerr=1.96 * e, color=COLORS[sm], marker="o", ms=3.5, lw=1.6, capsize=2,
                        label=f"smell x{sm}")
        ax.axhline(0, color=INK2, lw=0.6)
        ax.set_xticks(x, LAYER_NAMES, rotation=30, ha="right")
        ax.set_title({"normal": "normal strengths (all 1)",
                      "ceiling": "ceiling (same-side paths 2, crossed 0.5)",
                      "wide": "wide limits (same-side paths 5, crossed 0)"}[st], fontsize=8, color=INK)
        ax.text(-0.12, 1.04, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", color=INK, va="bottom")
    axs[0].set_ylabel("lean toward the food side\n(food side - other) / both")
    axs[0].legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig(REPORT / "fig1_lean_by_layer.png", dpi=300)
    fig.savefig(REPORT / "fig1_lean_by_layer.pdf")
    plt.close(fig)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "run" and len(sys.argv) > 2:
        run(Path(sys.argv[2]), tuple(sys.argv[3:]) or STRENGTHS)
    elif cmd == "report":
        report(sys.argv[2:] or [OUT])
    else:
        raise SystemExit(__doc__)
