# Stage 3: in development, no results claimed.
"""Stage 3 balanced-settle probe (the author, 6 Dec 2026). **Dev only, never counts; never used in
a life.** The plain-sum activation rule (act_mode 1), a2 local calming and the ports are dev
switches; nothing here is on the whitelist. B0/B3 are on hold.

Why: in the plain-sum probe of 27 Nov, a2 was switched on in a network settled without it; the
network fell nearly silent (rate about 0.08 vs 0.45), and the far-reaching lean came from that
near-silence. Here A6 first settles the network WITH a2 on.

Fix (6 Dec, before the re-run): the first run (runs/stage3_sum_a2_settle) settled and ran the hum
check with B1's un-localised (wide) reach; only its probes used a2. Its results are kept, labelled,
in reports/stage3_sum_a2_settle_2026-12-06_BUG_wide_calming/, and are not a2 results. The re-run
writes to runs/stage3_sum_a2_settle_fix. Nothing else changed.

Declared before any run:
* Start: each layout's plain-sum settled state (27 Nov, sage-s3dev12/runs/stage3_sum_probe).
* Settle, a2 on: the quiet probe's rule as before (life world, energy held, world seed
  layout x 1000 + 700, chunks of 50 windows; settled when the last chunk's rate is within +-5% of
  0.45 and the mean threshold moved < 0.5%; at least 100 windows, at most 400). Not settled ->
  the rest runs anyway, labelled.
* Hum check: from the a2-settled state, a2 on, 50 windows with no world pokes (no-food world,
  energy held).
* Probes: a2 on, smell x1 and x5, the quiet probe's clamped world (76 windows, ports apart),
  each from the a2-settled state. a2's reach records are the quiet probe's (layout only).
* Decision (the author's item 4):
  - the hum holds on a layout if none of its 50 hum-check windows is silent (rate < 0.1 x target);
  - the lean reaches 3+ hops in a condition if that condition's reach (the plain-sum probe's rule:
    the furthest of 1 hop ... muscle with pooled lean > 0, z >= 3, positive on all 3 layouts) is
    "3 hops" or further;
  - that condition's rate is within +-25% of the target if its pooled firing rate per point per
    time unit is in [0.75, 1.25] x 0.45.
  Ask about bundles only if the hum holds on all 3 layouts AND some smell condition meets both of
  the last two; otherwise stop and report.

  python scripts/stage3_sum_a2_settle_2026_12_06.py run <start folder> <sum probe run folder> <quiet probe run folder>
  python scripts/stage3_sum_a2_settle_2026_12_06.py report <this run folder> <sum probe summary.json>
"""

from __future__ import annotations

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

from sage import snapshot  # noqa: E402
from sage import stage3 as s3  # noqa: E402
import stage3_ceiling_probe_2026_11_24 as P  # noqa: E402
import stage3_inhibition_probe_2026_11_25 as I  # noqa: E402
import stage3_ports_probe_2026_11_25 as Q  # noqa: E402
import stage3_quiet_probe_2026_11_26 as QP  # noqa: E402
import stage3_sum_edge_2026_11_27 as E  # noqa: E402
import stage3_sum_probe_2026_11_27 as SP  # noqa: E402

LAYOUTS = (101, 102, 103)
TARGET = 0.45
SMELL = (1, 5)
WORKERS = 3
CHUNK = 50
SETTLE_MIN, SETTLE_MAX = 100, 400
RATE_TOL, THETA_TOL = 0.05, 0.005
HUM_WINDOWS = 50
SILENT = 0.1
RATE_BAND = 0.25
NEED_REACH = "3 hops"
LABEL = "Stage 3 balanced-settle probe, plain sum with a2 (development run, not counted)"
OUT = REPO / "runs" / "stage3_sum_a2_settle_fix"
REPORT = REPO / "reports" / "stage3_sum_a2_settle_2026-12-06"


def lay(seed: int) -> Path:
    return OUT / f"layout{seed}"


def a2_engine(seed: int):
    """a2 = B1 calming with its reach cut to direct thread neighbours (I.localise), exactly as the
    probes build it. (Fix of 6 Dec: the first run settled with the un-localised reach.)"""
    e = SP.build(seed, True, QP.load_records(seed))
    before = e.reach_target.size
    I.localise(e)
    if not e.reach_target.size < before:
        raise SystemExit(f"{seed}: a2 localisation removed no reach pairs")
    return e


def settle_job(seed: int) -> str:
    f = lay(seed) / "settle"
    if (f / "settled.npz").is_file():
        return f"{seed} settle already done"
    f.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    e = a2_engine(seed)
    QP.load_state(e, lay(seed) / "sum_settled.npz")
    params = s3.WorldParams(mode="life", window_bins=s3.window_bins(e), energy_counted=False)
    world = s3.World(e, params, seed=seed * 1000 + QP.SETTLE_SEED_BASE)
    tu = params.window_bins * s3.bin_tu(e)
    n = e.geom.n_points
    chunks, done, status = [], 0, "not settled"
    per_w = []
    while status != "settled" and done < SETTLE_MAX:
        th0 = float(e.theta_now.mean())
        pb, pw = E.windows(e, world, CHUNK)
        per_w.append(pw)
        th1 = float(e.theta_now.mean())
        rate = float(pb.sum()) / (n * CHUNK * tu)
        done += CHUNK
        ok = abs(rate / TARGET - 1) <= RATE_TOL and abs(th1 / th0 - 1) < THETA_TOL and done >= SETTLE_MIN
        chunks.append({"done": done, "rate_over_target": rate / TARGET, "theta_mean_end": th1,
                       "theta_change": th1 / th0 - 1, "silent_windows": int((pw[:, 0] < SILENT).sum()),
                       "rest_fraction_end": float((e.rest > 0).mean()), "settled": bool(ok)})
        status = "settled" if ok else status
    snapshot.save_snapshot(f / "settled.npz", e, {"layout": seed, "windows": done, "status": status})
    np.save(f / "per_w.npy", np.concatenate(per_w))
    (f / "summary.json").write_text(json.dumps({"label": LABEL, "layout": seed, "status": status, "windows": done,
                                                "chunks": chunks, "theta_mean": float(e.theta_now.mean())}, indent=1))
    return f"{seed} a2 settle: {status} after {done} windows, {time.perf_counter() - t0:.0f} s"


def hum_job(seed: int) -> str:
    f = lay(seed) / "hum.npz"
    if f.is_file():
        return f"{seed} hum already done"
    t0 = time.perf_counter()
    e = a2_engine(seed)
    QP.load_state(e, lay(seed) / "settle" / "settled.npz")
    world = s3.World(e, s3.WorldParams(mode="nofood", window_bins=s3.window_bins(e), energy_counted=False),
                     seed=seed * 1000 + QP.SETTLE_SEED_BASE)
    pb, pw = E.windows(e, world, HUM_WINDOWS)
    np.savez(f, per_bin=pb, per_w=pw)
    return f"{seed} a2 hum: {int((pw[:, 0] < SILENT).sum())} silent windows, {time.perf_counter() - t0:.0f} s"


def probe_job(seed: int, smell: int) -> str:
    return SP.probe_job(seed, "a2", smell)       # reads lay(seed)/settle/settled.npz under SP.OUT = OUT


def _job(a):
    kind, *rest = a
    return {"settle": settle_job, "hum": hum_job, "probe": probe_job}[kind](*rest)


def _init() -> None:
    P.OUT = OUT
    E.OUT = OUT
    QP.OUT = OUT
    SP.OUT = OUT
    SP.GUARD = OUT / "commit.json"


def run(src: Path, sum_dir: Path, quiet_dir: Path) -> None:
    _init()
    SP.guard()
    P.prepare(Path(src))
    for seed in LAYOUTS:
        if not (lay(seed) / "sum_settled.npz").is_file():
            shutil.copy2(Path(sum_dir) / f"layout{seed}" / "settle" / "settled.npz", lay(seed) / "sum_settled.npz")
        if not (lay(seed) / "reach_records.npz").is_file():
            shutil.copy2(Path(quiet_dir) / f"layout{seed}" / "reach_records.npz", lay(seed) / "reach_records.npz")
    stages = [[("settle", s) for s in LAYOUTS], [("hum", s) for s in LAYOUTS],
              [("probe", s, sm) for sm in SMELL for s in LAYOUTS]]
    with mp.get_context("spawn").Pool(WORKERS, initializer=_init) as pool:
        for jobs in stages:
            for msg in pool.imap_unordered(_job, jobs):
                print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all balanced-settle runs done")


# ---------------------------------------------------------------- report

def report(this: Path, sum_summary: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    prev = json.loads(Path(sum_summary).read_text())["pooled"]
    res = {"label": LABEL, "data": str(this), "settle": {}, "hum": {}, "runs": {}, "pooled": {}, "decision": {}}
    for seed in LAYOUTS:
        res["settle"][str(seed)] = json.loads((this / f"layout{seed}" / "settle" / "summary.json").read_text())
        with np.load(this / f"layout{seed}" / "hum.npz") as z:
            pb, pw = z["per_bin"], z["per_w"]
        res["hum"][str(seed)] = {"rate_per_window": pw[:, 0].round(3).tolist(), "silent_windows": int((pw[:, 0] < SILENT).sum()),
                                 "empty_bin_share": float((pb == 0).mean()), "min": float(pw[:, 0].min()),
                                 "last_window": float(pw[-1, 0]), "holds": bool((pw[:, 0] >= SILENT).all())}
    for sm in SMELL:
        rr = []
        for seed in LAYOUTS:
            f = this / f"layout{seed}" / f"a2_x{sm}"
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
            r["rate_by_window"] = rate_w.round(3).tolist()
            res["runs"][f"{seed}_a2_x{sm}"] = r
            rr.append(r)
        k = f"a2_x{sm}"
        p = {nm: {"lean": float(np.mean([r[nm]["lean"] for r in rr])),
                  "se": float(np.sqrt(np.sum([r[nm]["se"] ** 2 for r in rr])) / len(rr)),
                  "per_layout": [round(r[nm]["lean"], 4) for r in rr]} for nm in Q.LAYER_NAMES + ["output regions"]}
        for f_ in ("move_toward", "move_tie", "firings_per_window", "rate_per_point_tu", "resting_fraction",
                   "silent_windows", "empty_bin_share", "muscle_fire_per_point_window", "nose_firings_per_point_window"):
            p[f_] = float(np.mean([r[f_] for r in rr]))
        p["reach"] = SP.reach(p)
        res["pooled"][k] = p
    order = ["none"] + SP.REACH_ORDER
    hum_all = all(h["holds"] for h in res["hum"].values())
    cond = {k: {"reach_3plus": order.index(p["reach"]) >= order.index(NEED_REACH),
                "rate_in_band": abs(p["rate_per_point_tu"] / TARGET - 1) <= RATE_BAND} for k, p in res["pooled"].items()}
    res["decision"] = {"hum_holds_all": hum_all, "conditions": cond,
                       "ask_about_bundles": bool(hum_all and any(c["reach_3plus"] and c["rate_in_band"] for c in cond.values()))}
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1, default=float))

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    x = np.arange(len(Q.LAYER_NAMES))
    for ax, sm in zip(axes, SMELL):
        for lab, p, col in (("a2 switched on unsettled (27 Nov)", prev[f"a2_x{sm}"], "#8a8984"),
                            ("a2 settled (this run)", res["pooled"][f"a2_x{sm}"], "#eb6834")):
            ax.errorbar(x, [p[nm]["lean"] for nm in Q.LAYER_NAMES], yerr=[1.96 * p[nm]["se"] for nm in Q.LAYER_NAMES],
                        color=col, marker="o", ms=3, lw=1.4, capsize=2, label=lab)
        ax.axhline(0, color="#52514e", lw=0.6)
        ax.set_xticks(x)
        ax.set_xticklabels(Q.LAYER_NAMES, rotation=30, ha="right")
        ax.set_title(f"plain sum, a2 local calming, smell x{sm}", fontsize=8)
    axes[0].set_ylabel("lean toward the food side")
    axes[0].legend(frameon=False, fontsize=7)
    fig.suptitle("development run, not counted", fontsize=7, color="#52514e")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(REPORT / f"fig1_lean_by_hop.{ext}", dpi=200)
    plt.close(fig)

    for s, v in res["settle"].items():
        print("settle", s, v["status"], v["windows"], [(c["done"], round(c["rate_over_target"], 3), round(c["theta_mean_end"], 3),
                                                        round(100 * c["theta_change"], 2), c["silent_windows"]) for c in v["chunks"]])
    for s, v in res["hum"].items():
        print("hum", s, {k: v[k] for k in ("holds", "silent_windows", "empty_bin_share", "min", "last_window")})
    for k, v in res["pooled"].items():
        print(k, " ".join(f"{nm}={v[nm]['lean']:+.3f}({v[nm]['lean'] / max(v[nm]['se'], 1e-12):.1f}){v[nm]['per_layout']}"
                          for nm in Q.LAYER_NAMES + ["output regions"]))
        print("   ", f"toward={v['move_toward']:.3f} tie={v['move_tie']:.3f} rate={v['rate_per_point_tu']:.3f}",
              f"rest={v['resting_fraction']:.3f} silent={v['silent_windows']:.1f} empty={v['empty_bin_share']:.3f}",
              f"muscle/pt/w={v['muscle_fire_per_point_window']:.1f} reach={v['reach']}")
    print("decision:", res["decision"])


def smoke(src: Path, sum_dir: Path, quiet_dir: Path, tmp: Path) -> None:
    global OUT, CHUNK, SETTLE_MIN, SETTLE_MAX, HUM_WINDOWS
    OUT, CHUNK, SETTLE_MIN, SETTLE_MAX, HUM_WINDOWS = tmp, 2, 2, 2, 2
    _init()
    P.prepare(Path(src))
    shutil.copy2(Path(sum_dir) / "layout101" / "settle" / "settled.npz", lay(101) / "sum_settled.npz")
    shutil.copy2(Path(quiet_dir) / "layout101" / "reach_records.npz", lay(101) / "reach_records.npz")
    print(settle_job(101))
    print(hum_job(101))
    print(SP.probe_job(101, "a2", 5, 3))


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
