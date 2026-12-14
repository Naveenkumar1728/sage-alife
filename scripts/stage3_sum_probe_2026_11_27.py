# Stage 3: in development, no results claimed.
"""Stage 3 plain-sum smell probe (the author, 27 Nov 2026). **Dev only, never counts; never used in
a life.** The activation-rule switch (act_mode 1, plain sum), the ports and a2 local calming are dev
switches; nothing here is on the whitelist.

Declared before any run:
* Start: each layout's sum edge-run end state (scripts/stage3_sum_edge_2026_11_27.py). The edge
  run saved no state, so it is replayed here exactly (same code, start, factor and world seed);
  its per-window record must equal the saved one bit for bit, else the job stops.
* Settle check: the quiet probe's rule (life world, energy held, world seed layout x 1000 + 700,
  chunks of 50 windows; settled when the last chunk's rate is within +-5% of 0.45 and the mean
  threshold moved < 0.5%), at least 50 windows here (the edge run already gave 200 under A6), at
  most 400. Not settled -> probes run anyway, labelled.
* Hum check: from the settled state, 50 windows with no world pokes at all (no-food world, energy
  held; the kernel's own pokes are off throughout). Logged per bin: firings.
* Probes: the quiet probe's clamped world (76 windows, ports apart, world seed layout x 1000 +
  500), a2 on and off, smell x1 and x5, each from the settled state. a2's reach records are the
  quiet probe's (they depend on the layout only).
* Readout as the quiet probe, plus per-window rate (silent window: < 0.1 x target).
* "Reaches further" (decides whether B0/B3 follow): a condition's reach = the furthest of
  1 hop ... 5+ hops, muscle whose pooled lean is > 0 with z >= 3 and positive on all 3 layouts
  (0 if none). The sum reaches further if, in any of the 4 conditions, its reach is beyond the
  built rule's at the locked 0.45 (quiet probe of 26 Nov).

  python scripts/stage3_sum_probe_2026_11_27.py run <start folder> <sum edge run folder> <quiet probe run folder>
  python scripts/stage3_sum_probe_2026_11_27.py report <this run folder> <quiet probe summary.json>
"""

from __future__ import annotations

import dataclasses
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

from sage import provenance, snapshot  # noqa: E402
from sage import stage3 as s3  # noqa: E402
import stage3_ceiling_probe_2026_11_24 as P  # noqa: E402
import stage3_inhibition_probe_2026_11_25 as I  # noqa: E402
import stage3_ports_probe_2026_11_25 as Q  # noqa: E402
import stage3_quiet_probe_2026_11_26 as QP  # noqa: E402
import stage3_sum_edge_2026_11_27 as E  # noqa: E402

LAYOUTS = (101, 102, 103)
TARGET = 0.45
ACT_MODE = 1                    # plain sum
SMELL = (1, 5)
VARIANTS = ("none", "a2")
WORKERS = 3
CHUNK = 50
SETTLE_MIN, SETTLE_MAX = 50, 400
RATE_TOL, THETA_TOL = 0.05, 0.005
HUM_WINDOWS = 50
SILENT = 0.1                    # x target, per window
Z_REACH = 3.0
LABEL = "Stage 3 plain-sum smell probe (development run, not counted)"
OUT = REPO / "runs" / "stage3_sum_probe"
GUARD = OUT / "commit.json"
REPORT = REPO / "reports" / "stage3_sum_probe_2026-11-27"
REACH_ORDER = Q.LAYER_NAMES[1:]   # 1 hop ... 5+ hops, muscle


def build(seed: int, calming: bool, records=None):
    cfg, ref = QP.config_for(TARGET, calming)
    e = QP.build(cfg, ref, seed, records)
    e.act_mode = ACT_MODE
    e.act_keep = 0.0
    e.act_v[:] = 0.0
    return e


def lay(seed: int) -> Path:
    return OUT / f"layout{seed}"


# ---------------------------------------------------------------- jobs

def edge_job(seed: int, edge_dir: Path) -> str:
    f = lay(seed) / "edge_end.npz"
    if f.is_file():
        return f"{seed} edge end already done"
    t0 = time.perf_counter()
    with np.load(edge_dir / f"layout{seed}" / "sum" / "edge.npz") as z:
        saved, fac = z["per_w"], float(z["factor"])
    e = E.engine_for(seed, "sum", fac)
    _, pw = E.windows(e, s3.World(e, E.params(e), seed=seed * 1000 + E.SETTLE_SEED_BASE), saved.shape[0])
    if not np.array_equal(pw, saved):
        raise SystemExit(f"{seed}: the edge replay differs from the saved run; stopping")
    snapshot.save_snapshot(f, e, {"layout": seed, "factor": fac, "windows": int(saved.shape[0])})
    return f"{seed} edge replay identical (x{fac:g}, {saved.shape[0]} windows), {time.perf_counter() - t0:.0f} s"


def settle_job(seed: int) -> str:
    f = lay(seed) / "settle"
    if (f / "settled.npz").is_file():
        return f"{seed} settle already done"
    f.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    e = build(seed, False)
    QP.load_state(e, lay(seed) / "edge_end.npz")
    params = s3.WorldParams(mode="life", window_bins=s3.window_bins(e), energy_counted=False)
    world = s3.World(e, params, seed=seed * 1000 + QP.SETTLE_SEED_BASE)
    tu = params.window_bins * s3.bin_tu(e)
    n = e.geom.n_points
    chunks, done, status = [], 0, "not settled"
    while status != "settled" and done < SETTLE_MAX:
        th0 = float(e.theta_now.mean())
        pb, pw = E.windows(e, world, CHUNK)
        th1 = float(e.theta_now.mean())
        rate = float(pb.sum()) / (n * CHUNK * tu)
        done += CHUNK
        ok = abs(rate / TARGET - 1) <= RATE_TOL and abs(th1 / th0 - 1) < THETA_TOL and done >= SETTLE_MIN
        chunks.append({"done": done, "rate_over_target": rate / TARGET, "theta_change": th1 / th0 - 1,
                       "silent_windows": int((pw[:, 0] < SILENT).sum()), "rest_fraction_end": float((e.rest > 0).mean()),
                       "settled": bool(ok)})
        status = "settled" if ok else status
    snapshot.save_snapshot(f / "settled.npz", e, {"layout": seed, "windows": done, "status": status})
    (f / "summary.json").write_text(json.dumps({"label": LABEL, "layout": seed, "status": status, "windows": done,
                                                "chunks": chunks, "theta_mean": float(e.theta_now.mean())}, indent=1))
    return f"{seed} settle: {status} after {done} windows, {time.perf_counter() - t0:.0f} s"


def hum_job(seed: int) -> str:
    f = lay(seed) / "hum.npz"
    if f.is_file():
        return f"{seed} hum already done"
    t0 = time.perf_counter()
    e = build(seed, False)
    QP.load_state(e, lay(seed) / "settle" / "settled.npz")
    world = s3.World(e, s3.WorldParams(mode="nofood", window_bins=s3.window_bins(e), energy_counted=False),
                     seed=seed * 1000 + QP.SETTLE_SEED_BASE)
    pb, pw = E.windows(e, world, HUM_WINDOWS)
    np.savez(f, per_bin=pb, per_w=pw)
    return f"{seed} hum: last window {pw[-1, 0]:.2f}x, {time.perf_counter() - t0:.0f} s"


def probe_job(seed: int, variant: str, smell: int, n_windows: int | None = None) -> str:
    out = lay(seed) / f"{variant}_x{smell}"
    if (out / "result.npz").is_file():
        return f"{seed} {variant} x{smell} already done"
    t0 = time.perf_counter()
    s3.SMELL_MAX = 20.0 * smell
    QP.OUT = OUT
    e = build(seed, variant == "a2", QP.load_records(seed) if variant == "a2" else None)
    info = dict(e.mech_settings.get("calming", {}))
    if variant == "a2":
        info.update(I.localise(e))
    QP.load_state(e, lay(seed) / "settle" / "settled.npz")
    pt = QP.ports(e.geom)
    n_w = n_windows or P.N_WINDOWS
    W = s3.window_bins(e)
    world = s3.World(e, s3.WorldParams(mode="clamped", window_bins=W, energy_counted=False, gap_windows=1),
                     seed=seed * 1000 + P.WORLD_SEED_BASE)
    world.s.gap = P.BASELINE_WINDOWS
    world.sets["L"], world.sets["R"] = pt["nose_L"], pt["nose_R"]
    names = e.geom.region_names
    region_of = e.geom.region_id.astype(np.int64)
    ev = s3._events(e.geom.n_points, e.lines.bin_steps)
    counts = np.zeros((n_w, e.geom.n_points), np.int32)
    side = np.zeros(n_w, np.int8)
    dist = np.zeros(n_w, np.int8)
    smell_pokes = np.zeros(n_w, np.int64)
    resting = np.zeros(n_w * W, np.float32)
    per_bin = np.zeros(n_w * W, np.int32)
    pc = np.zeros(e.geom.n_points, np.int64)
    for w in range(n_w):
        side[w], dist[w] = world.food_side(), world.distance()
        pc[:] = 0
        for j in range(W):
            reg, _, pokes = s3.advance_bin(e, world, ev, region_of, len(names), None, pc)
            smell_pokes[w] += pokes["L"] + pokes["R"]
            resting[w * W + j] = (e.rest > 0).mean()
            per_bin[w * W + j] = reg.sum()
        counts[w] = pc
        world.end_window(int(pc[pt["muscle_L"]].sum()), int(pc[pt["muscle_R"]].sum()))
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "result.npz", counts=counts, side=side, dist=dist, smell_pokes=smell_pokes,
                        resting=resting, per_bin=per_bin, theta_mean=float(e.theta_now.mean()),
                        x=e.geom.points[:, 0], points=e.geom.points, region_id=e.geom.region_id,
                        threads=e.geom.threads, **pt)
    (out / "config.json").write_text(json.dumps({"label": LABEL, "layout": seed, "variant": variant, "smell": smell,
                                                 "act_mode": ACT_MODE, "smell_max": s3.SMELL_MAX, "window_bins": W,
                                                 "n_windows": n_w, "calming": info, "region_names": list(names),
                                                 "bin_tu": s3.bin_tu(e), "seconds": time.perf_counter() - t0},
                                                indent=1, default=float))
    return f"{seed} {variant} x{smell}: {time.perf_counter() - t0:.0f} s"


def _job(a):
    kind, *rest = a
    return {"edge": edge_job, "settle": settle_job, "hum": hum_job, "probe": probe_job}[kind](*rest)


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


def run(src: Path, edge_dir: Path, quiet_dir: Path) -> None:
    guard()
    P.OUT = OUT
    E.OUT = OUT
    P.prepare(Path(src))
    for seed in LAYOUTS:
        dst = lay(seed) / "reach_records.npz"
        if not dst.is_file():
            shutil.copy2(Path(quiet_dir) / f"layout{seed}" / "reach_records.npz", dst)
    stages = [[("edge", s, Path(edge_dir)) for s in LAYOUTS], [("settle", s) for s in LAYOUTS],
              [("hum", s) for s in LAYOUTS],
              [("probe", s, v, sm) for v in ("a2", "none") for sm in SMELL for s in LAYOUTS]]
    with mp.get_context("spawn").Pool(WORKERS, initializer=_init) as pool:
        for jobs in stages:
            for msg in pool.imap_unordered(_job, jobs):
                print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all sum probe runs done")


def _init() -> None:
    P.OUT = OUT
    E.OUT = OUT
    QP.OUT = OUT


# ---------------------------------------------------------------- report

def reach(pooled: dict, per_layout_key: str = "per_layout") -> str:
    far = "none"
    for nm in REACH_ORDER:
        p = pooled[nm]
        if p["lean"] > 0 and p["lean"] / max(p["se"], 1e-12) >= Z_REACH and all(v > 0 for v in p[per_layout_key]):
            far = nm
    return far


def report(this: Path, quiet_summary: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    built = json.loads(Path(quiet_summary).read_text())["pooled"]
    res = {"label": LABEL, "data": str(this), "settle": {}, "hum": {}, "runs": {}, "pooled": {}, "reach": {}}
    tu = None
    for seed in LAYOUTS:
        res["settle"][str(seed)] = json.loads((this / f"layout{seed}" / "settle" / "summary.json").read_text())
        with np.load(this / f"layout{seed}" / "hum.npz") as z:
            pb, pw = z["per_bin"], z["per_w"]
        empty = (pb == 0).astype(int)
        runs = np.diff(np.flatnonzero(np.diff(np.r_[0, empty, 0])))[::2] if empty.any() else np.zeros(1, int)
        res["hum"][str(seed)] = {"rate_per_window": pw[:, 0].round(3).tolist(), "silent_windows": int((pw[:, 0] < SILENT).sum()),
                                 "empty_bin_share": float(empty.mean()), "longest_empty_run_bins": int(runs.max()),
                                 "last_window": float(pw[-1, 0])}
    for v in VARIANTS:
        for sm in SMELL:
            rr = []
            for seed in LAYOUTS:
                f = this / f"layout{seed}" / f"{v}_x{sm}"
                cj = json.loads((f / "config.json").read_text())
                with np.load(f / "result.npz") as zf:
                    z = {k: zf[k] for k in zf.files}
                r = Q.leans(z, cj["region_names"])
                tu = cj["window_bins"] * cj["bin_tu"]
                rate_w = z["counts"].sum(1) / (z["x"].size * tu) / TARGET
                r["rate_per_point_tu"] = r["firings_per_window"] / (z["x"].size * tu)
                r["resting_fraction"] = float(z["resting"].mean())
                r["silent_windows"] = int((rate_w < SILENT).sum())
                r["empty_bin_share"] = float((z["per_bin"] == 0).mean())
                r["muscle_fire_per_point_window"] = float(z["counts"][:, np.r_[z["muscle_L"], z["muscle_R"]]].mean())
                r["theta_mean_end"] = float(z["theta_mean"])
                res["runs"][f"{seed}_{v}_x{sm}"] = r
                rr.append(r)
            k = f"{v}_x{sm}"
            res["pooled"][k] = {nm: {"lean": float(np.mean([r[nm]["lean"] for r in rr])),
                                     "se": float(np.sqrt(np.sum([r[nm]["se"] ** 2 for r in rr])) / len(rr)),
                                     "per_layout": [round(r[nm]["lean"], 4) for r in rr]}
                                for nm in Q.LAYER_NAMES + ["output regions"]}
            for f_ in ("move_toward", "move_tie", "firings_per_window", "rate_per_point_tu", "resting_fraction",
                       "silent_windows", "empty_bin_share", "muscle_fire_per_point_window",
                       "nose_firings_per_point_window"):
                res["pooled"][k][f_] = float(np.mean([r[f_] for r in rr]))
            b = built[f"t0.45_{k}"]
            res["reach"][k] = {"sum": reach(res["pooled"][k]), "built": reach(b)}
    order = ["none"] + REACH_ORDER
    res["reaches_further"] = any(order.index(r["sum"]) > order.index(r["built"]) for r in res["reach"].values())
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1, default=float))

    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), sharey="row")
    x = np.arange(len(Q.LAYER_NAMES))
    for r_, v in enumerate(VARIANTS):
        for c, sm in enumerate(SMELL):
            ax = axes[r_, c]
            for lab, p, col in (("built rule (26 Nov)", built[f"t0.45_{v}_x{sm}"], "#8a8984"),
                                ("plain sum", res["pooled"][f"{v}_x{sm}"], "#eb6834")):
                ax.errorbar(x, [p[nm]["lean"] for nm in Q.LAYER_NAMES], yerr=[1.96 * p[nm]["se"] for nm in Q.LAYER_NAMES],
                            color=col, marker="o", ms=3, lw=1.4, capsize=2, label=lab)
            ax.axhline(0, color="#52514e", lw=0.6)
            ax.set_xticks(x)
            ax.set_xticklabels(Q.LAYER_NAMES, rotation=30, ha="right")
            ax.set_title(f"{'no calming' if v == 'none' else 'a2 local calming'}, smell x{sm}", fontsize=8)
        axes[r_, 0].set_ylabel("lean toward the food side")
    axes[0, 0].legend(frameon=False, fontsize=7)
    fig.suptitle("development run, not counted", fontsize=7, color="#52514e")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(REPORT / f"fig1_lean_by_hop.{ext}", dpi=200)
    plt.close(fig)

    for s, v in res["settle"].items():
        print("settle", s, v["status"], v["windows"], [(c["done"], round(c["rate_over_target"], 3),
                                                        round(100 * c["theta_change"], 2), c["silent_windows"]) for c in v["chunks"]])
    for s, v in res["hum"].items():
        print("hum", s, {k: v[k] for k in ("silent_windows", "empty_bin_share", "longest_empty_run_bins", "last_window")},
              "min", min(v["rate_per_window"]))
    for k, v in res["pooled"].items():
        b = built[f"t0.45_{k}"]
        print(k, " ".join(f"{nm}={v[nm]['lean']:+.3f}({v[nm]['lean'] / max(v[nm]['se'], 1e-12):.1f})[built {b[nm]['lean']:+.3f}]"
                          for nm in Q.LAYER_NAMES + ["output regions"]))
        print("   ", f"toward={v['move_toward']:.3f} tie={v['move_tie']:.3f} rate={v['rate_per_point_tu']:.3f}",
              f"rest={v['resting_fraction']:.3f} silent={v['silent_windows']:.1f} empty={v['empty_bin_share']:.3f}",
              f"muscle/pt/w={v['muscle_fire_per_point_window']:.1f} nose/pt/w={v['nose_firings_per_point_window']:.1f}",
              "reach", res["reach"][k], f"[built toward={b['move_toward']:.3f} rate={b['rate_per_point_tu']:.3f} rest={b['resting_fraction']:.3f}]")
    print("reaches further:", res["reaches_further"])


def smoke(src: Path, edge_dir: Path, quiet_dir: Path, tmp: Path) -> None:
    """Tiny end-to-end check outside the real runs (edge replay of 2 windows is not compared)."""
    global OUT, CHUNK, SETTLE_MIN, SETTLE_MAX, HUM_WINDOWS
    OUT, CHUNK, SETTLE_MIN, SETTLE_MAX, HUM_WINDOWS = tmp, 2, 2, 2, 2
    _init()
    P.prepare(Path(src))
    shutil.copy2(Path(quiet_dir) / "layout101" / "reach_records.npz", lay(101) / "reach_records.npz")
    e = E.engine_for(101, "sum", 1.7)
    snapshot.save_snapshot(lay(101) / "edge_end.npz", e, {"smoke": True})
    print(settle_job(101))
    print(hum_job(101))
    print(probe_job(101, "a2", 5, 3))
    print(probe_job(101, "none", 1, 3))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
    elif cmd == "report":
        report(Path(sys.argv[2]), Path(sys.argv[3]))
    elif cmd == "smoke":
        smoke(*(Path(a) for a in sys.argv[2:6]))
    else:
        raise SystemExit(__doc__)
