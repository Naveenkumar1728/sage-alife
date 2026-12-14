# Stage 3: in development, no results claimed.
"""Stage 3 'room goes quiet' dim probe, and the whisper-vs-crowd measure (the author, 6 Dec 2026).
**Dev only, never counts; never used in a life.** The plain-sum rule (act_mode 1), a2 local
calming, the ports and the whole-body dim (sim dim_raise) are dev switches; nothing here is on
the whitelist. The dim is NOT linked to energy (the author: a later decision).

Declared before any run:

* Start states:
  - plain sum + a2: each layout's a2-settled state (6 Dec, sage-s3dev14/runs/stage3_sum_a2_settle_fix);
  - built (max) rule, no calming: the quiet probe's locked-target start (26 Nov, t0.45, healthy rate).
* World: the quiet probe's clamped world (76 windows, ports apart, world seed layout x 1000 + 500),
  smell x1 and x5, energy held. Each run starts from its start state.
* Dim (option 1, threshold raise): during the first L bins of every window (right after the
  window's move decision) every point's firing threshold gains D x its own threshold
  (sim dim_raise = D); then dim_raise = 0 for the rest of the window. Pokes still fire (a poke
  ignores the threshold). Settings: D in {0.1, 0.25}, L in {5, 10} bins (window = 213 bins;
  a bin is about one thread delay). Plain sum + a2 only.
  CHOSEN AFTER A SMOKE RUN (labelled): the first draft had D in {0.25, 0.5}, L in {20, 50}. In the
  3-window smoke run, D 0.5 for 50 bins silenced the network for good. A 4-window pre-check on
  layout 101 (no smell; scratch, not kept as a result) then showed D 0.25 for 20 or 50 bins also
  silences it for good, while D <= 0.1 (any length tried) and D 0.25 for 5 or 10 bins quiet it to
  about 0.1-0.5 x and it recovers within the window. The grid was moved to that surviving range.
  It was chosen from hum survival only; no lean was looked at.
* Controls (no dim): plain sum + a2, and built rule (no calming), smell x1 and x5. Each must
  reproduce its saved run's per-window firing counts exactly (else the job stops): this checks
  that the new switch at 0 and the extra recording change nothing.
* Recorded per window, in bin segments [0,5) [5,10) [10,20) [20,40) [40,213): each point's
  firings and the sum of its activation u sampled at every bin end.
* Phases: "during" = bins [0, L); "right after" = [L, 2L); "later" = [2L, 213).
* Readout per phase: lean by hop as the ports probe (side index, signed by the food side), the
  muscle lean, and over the whole window the move toward food (the world's own move rule).
* Hum: a setting fails the hum if any window is silent (window rate < 0.1 x target) or, in any
  window, the "later" rate is below 0.75 x target (not fully recovered before the next dim).
* Reach: as before, the furthest of 1 hop ... 5+ hops, muscle with pooled lean > 0, z >= 3 and
  positive on all 3 layouts.
* A setting (D, L, smell) PASSES if its hum holds AND its reach in "during" or "right after" is
  3 hops or further. "Reaches the muscles" is reported on its own (same rule at the muscle).
* Luck: a false pass needs z >= 3 at one of 4 layers (3 hops ... muscle) with all 3 layouts
  positive: at most about 0.5% per setting and phase, at most about 9% over all 8 settings x
  2 phases (an upper bound; the layers are correlated). Luck-fail: a true 3-hop lean of
  4.65 pooled SE or more fails by luck at most 5% of the time; the SE is the run's own, so this
  size is reported after the run (the phases are short, 5-10 bins, so it will be large).
* EXTRA (added 10 Dec, before the run; not part of the pass rule): the lean counted by firings
  (counted_leans), reported beside the declared index, with the share of windows with < 10
  firings in a hop group.
* Whisper vs crowd (Task A, direct): for points 1 hop from the nose, whisper = mean u when the
  food is on the point's side minus mean u when it is on the other side; crowd = mean u (food
  windows); ratio = sum of whispers / sum of crowds over the 1-hop points, per layout.

  python scripts/stage3_dim_probe_2026_12_06.py run <a2 settle run folder> <quiet probe run folder>
  python scripts/stage3_dim_probe_2026_12_06.py report <this run folder>
  python scripts/stage3_dim_probe_2026_12_06.py smoke <a2 settle run folder> <quiet probe run folder> <tmp folder>
"""

from __future__ import annotations

import json
import os
import multiprocessing as mp
import shutil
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
import stage3_inhibition_probe_2026_11_25 as I  # noqa: E402
import stage3_ports_probe_2026_11_25 as Q  # noqa: E402
import stage3_quiet_probe_2026_11_26 as QP  # noqa: E402

LAYOUTS = (101, 102, 103)
TARGET = 0.45
SMELL = (1, 5)
DEPTHS = (0.1, 0.25)
LENGTHS = (5, 10)
SEG = (0, 5, 10, 20, 40)            # segment starts; the last runs to the window end
WORKERS = 3
SILENT = 0.1
RECOVER = 0.75
Z_REACH = 3.0
NEED = "3 hops"
LABEL = "Stage 3 dim probe (development run, not counted)"
OUT = REPO / "runs" / "stage3_dim_probe"
GUARD = OUT / "commit.json"
REPORT = REPO / "reports" / "stage3_dim_probe_2026-12-06"
REACH_ORDER = Q.LAYER_NAMES[1:]
FIG_L = 10                          # the figure shows the 10-bin dims


def lay(seed: int) -> Path:
    return OUT / f"layout{seed}"


def cond_name(rule: str, depth: float, length: int, smell: int) -> str:
    return f"{rule}_x{smell}" if depth == 0 else f"{rule}_d{depth:g}_L{length}_x{smell}"


def engine_for(seed: int, rule: str):
    if rule == "sum":
        cfg, ref = QP.config_for(TARGET, True)
        e = QP.build(cfg, ref, seed, QP.load_records(seed))
        e.act_mode, e.act_keep = 1, 0.0
        e.act_v[:] = 0.0
        info = dict(e.mech_settings.get("calming", {}))
        info.update(I.localise(e))
        QP.load_state(e, lay(seed) / "sum_a2_settled.npz")
    else:
        cfg, ref = QP.config_for(TARGET, False)
        e = QP.build(cfg, ref, seed)
        info = {}
        QP.load_state(e, lay(seed) / "built_start.npz")
    return e, info


def probe_job(seed: int, rule: str, depth: float, length: int, smell: int, n_windows: int | None = None,
              saved: str | None = None) -> str:
    name = cond_name(rule, depth, length, smell)
    out = lay(seed) / name
    if (out / "result.npz").is_file():
        return f"{seed} {name} already done"
    t0 = time.perf_counter()
    s3.SMELL_MAX = 20.0 * smell
    e, info = engine_for(seed, rule)
    pt = QP.ports(e.geom)
    n_w = n_windows or P.N_WINDOWS
    W = s3.window_bins(e)
    seg_of = np.searchsorted(np.array(SEG), np.arange(W), side="right") - 1
    world = s3.World(e, s3.WorldParams(mode="clamped", window_bins=W, energy_counted=False, gap_windows=1),
                     seed=seed * 1000 + P.WORLD_SEED_BASE)
    world.s.gap = P.BASELINE_WINDOWS
    world.sets["L"], world.sets["R"] = pt["nose_L"], pt["nose_R"]
    names = e.geom.region_names
    region_of = e.geom.region_id.astype(np.int64)
    ev = s3._events(e.geom.n_points, e.lines.bin_steps)
    n = e.geom.n_points
    counts = np.zeros((n_w, len(SEG), n), np.int32)
    u_sum = np.zeros((n_w, len(SEG), n), np.float64)
    side = np.zeros(n_w, np.int8)
    dist = np.zeros(n_w, np.int8)
    smell_pokes = np.zeros(n_w, np.int64)
    per_bin = np.zeros(n_w * W, np.int32)
    resting = np.zeros(n_w * W, np.float32)
    pc = np.zeros(n, np.int64)
    for w in range(n_w):
        side[w], dist[w] = world.food_side(), world.distance()
        win = np.zeros(n, np.int64)
        for j in range(W):
            e.dim_raise = depth if j < length else 0.0
            pc[:] = 0
            reg, _, pokes = s3.advance_bin(e, world, ev, region_of, len(names), None, pc)
            counts[w, seg_of[j]] += pc.astype(np.int32)
            u_sum[w, seg_of[j]] += e.u
            win += pc
            smell_pokes[w] += pokes["L"] + pokes["R"]
            per_bin[w * W + j] = reg.sum()
            resting[w * W + j] = (e.rest > 0).mean()
        world.end_window(int(win[pt["muscle_L"]].sum()), int(win[pt["muscle_R"]].sum()))
    e.dim_raise = 0.0
    same = None
    if saved is not None:
        with np.load(Path(saved) / "result.npz") as z:
            same = bool(np.array_equal(z["counts"], counts.sum(1)))
        if not same:
            raise SystemExit(f"{seed} {name}: the control differs from its saved run; stopping")
    out.mkdir(parents=True, exist_ok=True)
    # Power-cut safe (10 Dec, before the run; no change to any setting or readout): config first, then the
    # result to a temporary file renamed in one step, so a half-written file is never taken as a finished run.
    (out / "config.json").write_text(json.dumps({"label": LABEL, "layout": seed, "rule": rule, "depth": depth,
                                                 "length_bins": length, "smell": smell, "smell_max": s3.SMELL_MAX,
                                                 "window_bins": W, "segments": list(SEG), "n_windows": n_w,
                                                 "calming": info, "region_names": list(names),
                                                 "bin_tu": s3.bin_tu(e), "saved_control": saved,
                                                 "control_identical_to_saved": same,
                                                 "seconds": time.perf_counter() - t0}, indent=1, default=float))
    np.savez_compressed(out / "result_partial.npz", counts_seg=counts, u_seg=u_sum.astype(np.float32), side=side, dist=dist,
                        smell_pokes=smell_pokes, per_bin=per_bin, resting=resting,
                        theta_mean=float(e.theta_now.mean()), theta_end=e.kernel_theta.astype(np.float32),
                        x=e.geom.points[:, 0], points=e.geom.points,
                        region_id=e.geom.region_id, threads=e.geom.threads, **pt)
    os.replace(out / "result_partial.npz", out / "result.npz")
    return f"{seed} {name}: {time.perf_counter() - t0:.0f} s" + ("" if same is None else " (identical to saved)")


def _job(a):
    return probe_job(*a)


def _init() -> None:
    P.OUT = OUT
    QP.OUT = OUT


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


def prepare(a2_dir: Path, quiet_dir: Path) -> dict:
    """Copy the start states and reach records in; return the saved control folders."""
    saved = {}
    for seed in LAYOUTS:
        d = lay(seed)
        d.mkdir(parents=True, exist_ok=True)
        for src, dst in ((a2_dir / f"layout{seed}" / "settle" / "settled.npz", d / "sum_a2_settled.npz"),
                         (quiet_dir / f"layout{seed}" / "start" / "start.npz", d / "built_start.npz"),
                         (quiet_dir / f"layout{seed}" / "reach_records.npz", d / "reach_records.npz")):
            if not dst.is_file():
                shutil.copy2(src, dst)
        for sm in SMELL:
            saved[(seed, "sum", sm)] = str(a2_dir / f"layout{seed}" / f"a2_x{sm}")
            saved[(seed, "built", sm)] = str(quiet_dir / f"layout{seed}" / f"t0.45_none_x{sm}")
    return saved


def jobs(saved: dict) -> list:
    ctrl = [(s, r, 0.0, 0, sm, None, saved[(s, r, sm)]) for r in ("sum", "built") for sm in SMELL for s in LAYOUTS]
    dims = [(s, "sum", d, L, sm) for d in DEPTHS for L in LENGTHS for sm in SMELL for s in LAYOUTS]
    return ctrl + dims


def run(a2_dir: Path, quiet_dir: Path) -> None:
    _init()
    guard()
    saved = prepare(Path(a2_dir), Path(quiet_dir))
    with mp.get_context("spawn").Pool(WORKERS, initializer=_init) as pool:
        for msg in pool.imap_unordered(_job, jobs(saved)):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all dim probe runs done")


def smoke(a2_dir: Path, quiet_dir: Path, tmp: Path) -> None:
    """End-to-end check outside the real runs: every job at 13 windows (3 with food), then the
    report into tmp (controls not compared with their saved runs)."""
    global OUT, REPORT
    OUT, REPORT = Path(tmp), Path(tmp) / "report"
    _init()
    saved = prepare(Path(a2_dir), Path(quiet_dir))
    js = [tuple(j[:5]) + (13,) for j in jobs(saved)]
    with mp.get_context("spawn").Pool(WORKERS, initializer=_smoke_init, initargs=(str(OUT),)) as pool:
        for msg in pool.imap_unordered(_job, js):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    report(OUT)


def _smoke_init(out: str) -> None:
    global OUT
    OUT = Path(out)
    _init()


# ---------------------------------------------------------------- report

def phase_bins(length: int, W: int) -> dict[str, tuple[int, int]]:
    return {"during": (0, length), "right after": (length, 2 * length), "later": (2 * length, W)}


def seg_sum(a: np.ndarray, lo: int, hi: int) -> np.ndarray:
    """Sum the segments that make up bins [lo, hi); the bounds must be segment edges."""
    edges = list(SEG)
    i, k = edges.index(lo), (edges.index(hi) if hi in edges else len(edges))
    return a[:, i:k].sum(1)


def phase_leans(z, names, counts) -> dict:
    zz = dict(z)
    zz["counts"] = counts
    out = Q.leans(zz, names)
    out["counted"] = counted_leans(zz)
    return out


def counted_leans(z) -> dict:
    """EXTRA readout, added 10 Dec before the run, NOT part of the pass rule: the lean counted by
    firings, (sum R - sum L) / (sum R + sum L) over food-right windows minus the same over
    food-left windows, halved. The declared index averages the ratio window by window, which a
    window with very few firings can swing (the 27 Nov near-silent lean was inflated that way)."""
    lay_ = Q.layers(z)
    right = z["x"] > 0
    c, side = z["counts"], z["side"].astype(int)
    out = {}
    for k, nm in zip(list(range(0, Q.MAX_LAYER + 1)) + [-1], Q.LAYER_NAMES):
        m = lay_ == k
        r, l_ = c[:, m & right].sum(1).astype(float), c[:, m & ~right].sum(1).astype(float)
        part = []
        for sd in (1, -1):
            t = (r[side == sd] + l_[side == sd]).sum()
            part.append((r[side == sd].sum() - l_[side == sd].sum()) / t if t > 0 else 0.0)
        tot = r[side != 0] + l_[side != 0]
        out[nm] = {"lean": float((part[0] - part[1]) / 2), "low_count_windows": float(np.mean(tot < 10))}
    return out


def whisper(z, counts_u, counts_n) -> dict:
    """Task A: direct (mean u) and strike-count whisper vs crowd for the 1-hop points."""
    lay_ = Q.layers(z)
    n = lay_.size
    p1 = np.flatnonzero(lay_ == 1)
    side = z["side"].astype(int)
    food = side != 0
    ps = np.sign(z["x"][p1]).astype(int)
    near = (side[:, None] == ps[None, :]) & food[:, None]
    far = (side[:, None] == -ps[None, :]) & food[:, None]
    u = counts_u[:, p1]
    wu = (u * near).sum(0) / near.sum(0) - (u * far).sum(0) / far.sum(0)
    cu = u[food].mean(0)
    th = z["threads"].astype(np.int64)
    adj = np.zeros((n, n), np.int8)
    adj[th[:, 0], th[:, 1]] = 1
    adj[th[:, 1], th[:, 0]] = 1
    nose = np.zeros(n, bool)
    nose[np.r_[z["nose_L"], z["nose_R"]]] = True
    c = counts_n.astype(float)
    sn = c @ (adj[:, p1] * nose[:, None])
    sa = c @ adj[:, p1]
    ws = (sn * near).sum(0) / near.sum(0) - (sn * far).sum(0) / far.sum(0)
    cs = sa[food].mean(0)
    return {"u_ratio": float(wu.sum() / cu.sum()), "u_whisper_over_sd": float(np.mean(wu / u[food].std(0, ddof=1))),
            "strike_ratio": float(ws.sum() / cs.sum()), "u_mean": float(cu.mean()), "points": int(p1.size)}


def reach(pooled: dict) -> str:
    far = "none"
    for nm in REACH_ORDER:
        p = pooled[nm]
        if p["lean"] > 0 and p["lean"] / max(p["se"], 1e-12) >= Z_REACH and all(v > 0 for v in p["per_layout"]):
            far = nm
    return far


def pool(rr: list[dict], keys) -> dict:
    out = {nm: {"lean": float(np.mean([r[nm]["lean"] for r in rr])),
                "se": float(np.sqrt(np.sum([r[nm]["se"] ** 2 for r in rr])) / len(rr)),
                "per_layout": [round(r[nm]["lean"], 4) for r in rr]} for nm in Q.LAYER_NAMES}
    for k in keys:
        out[k] = float(np.mean([r[k] for r in rr]))
    out["counted"] = {nm: {"lean": float(np.mean([r["counted"][nm]["lean"] for r in rr])),
                           "per_layout": [round(r["counted"][nm]["lean"], 4) for r in rr],
                           "low_count_windows": float(np.mean([r["counted"][nm]["low_count_windows"] for r in rr]))}
                      for nm in Q.LAYER_NAMES}
    return out


def report(this: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = {"label": LABEL, "data": str(this), "controls": {}, "settings": {}, "whisper": {}}
    conds = [("sum", 0.0, 0), ("built", 0.0, 0)] + [("sum", d, L) for d in DEPTHS for L in LENGTHS]
    for rule, d, L in conds:
        for sm in SMELL:
            name = cond_name(rule, d, L, sm)
            per_phase = {}
            hum = {"silent_windows": 0, "unrecovered_windows": 0, "min_window_rate": 9.0, "min_later_rate": 9.0}
            moves, wh = [], []
            for seed in LAYOUTS:
                f = this / f"layout{seed}" / name
                cj = json.loads((f / "config.json").read_text())
                with np.load(f / "result.npz") as zf:
                    z = {k: zf[k] for k in zf.files}
                W, bt, n = cj["window_bins"], cj["bin_tu"], z["x"].size
                cs, us = z["counts_seg"], z["u_seg"].astype(np.float64)
                whole = cs.sum(1)
                r_all = phase_leans(z, cj["region_names"], whole)
                moves.append({"toward": r_all["move_toward"], "tie": r_all["move_tie"]})
                rate_w = whole.sum(1) / (n * W * bt) / TARGET
                hum["silent_windows"] += int((rate_w < SILENT).sum())
                hum["min_window_rate"] = min(hum["min_window_rate"], float(rate_w.min()))
                Lp = L if L else max(LENGTHS)           # controls: also read in each setting's bins
                phases = phase_bins(Lp, W)
                if L:
                    lo, hi = phases["later"]
                    later = seg_sum(cs, lo, hi).sum(1) / (n * (hi - lo) * bt) / TARGET
                    hum["unrecovered_windows"] += int((later < RECOVER).sum())
                    hum["min_later_rate"] = min(hum["min_later_rate"], float(later.min()))
                wh.append({"whole": whisper(z, us.sum(1) / W, whole),
                           "during": whisper(z, seg_sum(us, *phases["during"]) / Lp, seg_sum(cs, *phases["during"]))})
                for ph, (lo, hi) in phases.items():
                    c = seg_sum(cs, lo, hi)
                    r = phase_leans(z, cj["region_names"], c)
                    r["rate_over_target"] = float(c.sum() / (n * (hi - lo) * bt * c.shape[0]) / TARGET)
                    per_phase.setdefault(ph, []).append(r)
                    if L == 0:                          # controls in every setting's bins
                        for L2 in LENGTHS:
                            for ph2, (lo2, hi2) in phase_bins(L2, W).items():
                                if ph2 != "later":
                                    c2 = seg_sum(cs, lo2, hi2)
                                    r2 = phase_leans(z, cj["region_names"], c2)
                                    r2["rate_over_target"] = float(c2.sum() / (n * (hi2 - lo2) * bt * c2.shape[0]) / TARGET)
                                    per_phase.setdefault(f"{ph2} (L{L2})", []).append(r2)
            pooled = {ph: pool(rr, ["rate_over_target"]) for ph, rr in per_phase.items()}
            for ph in pooled:
                pooled[ph]["reach"] = reach(pooled[ph])
            entry = {"phases": pooled, "hum": hum,
                     "move_toward": float(np.mean([m["toward"] for m in moves])),
                     "move_tie": float(np.mean([m["tie"] for m in moves])),
                     "whisper": wh}
            if L:
                order = ["none"] + REACH_ORDER
                hum_ok = hum["silent_windows"] == 0 and hum["unrecovered_windows"] == 0
                far = max((pooled[ph]["reach"] for ph in ("during", "right after")), key=order.index)
                entry["hum_holds"] = hum_ok
                entry["reach_best"] = far
                entry["reaches_muscle"] = any(pooled[ph]["reach"] == "muscle" for ph in ("during", "right after"))
                entry["passes"] = bool(hum_ok and order.index(far) >= order.index(NEED))
                se3 = max(pooled[ph]["3 hops"]["se"] for ph in ("during", "right after"))
                entry["luckfail_5pct_size_3hops"] = 4.65 * se3
                res["settings"][name] = entry
            else:
                res["controls"][name] = entry
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1, default=float))
    figure(res)
    for k, v in list(res["controls"].items()) + list(res["settings"].items()):
        print(k, {kk: v[kk] for kk in ("move_toward", "move_tie")}, v["hum"],
              {kk: v.get(kk) for kk in ("hum_holds", "reach_best", "reaches_muscle", "passes", "luckfail_5pct_size_3hops")})
        for ph, p in v["phases"].items():
            print("   ", f"{ph:20s}", " ".join(f"{nm}={p[nm]['lean']:+.3f}({p[nm]['lean'] / max(p[nm]['se'], 1e-12):.1f})"
                                             for nm in Q.LAYER_NAMES), p["reach"], f"{p.get('rate_over_target', float('nan')):.2f}")
        print("    whisper", [(round(w["whole"]["u_ratio"], 3), round(w["whole"]["strike_ratio"], 3),
                               round(w["during"]["u_ratio"], 3), round(w["during"]["strike_ratio"], 3)) for w in v["whisper"]])


def figure(res: dict) -> None:
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.6), sharey=True)
    x = np.arange(len(Q.LAYER_NAMES))
    cols = {0.1: "#e8a33d", 0.25: "#c2410c"}
    for r_, ph in enumerate(("during", "right after")):
        for c, sm in enumerate(SMELL):
            ax = axes[r_, c]
            ref = res["controls"][f"sum_x{sm}"]["phases"][f"{ph} (L{FIG_L})"]
            ax.errorbar(x, [ref[nm]["lean"] for nm in Q.LAYER_NAMES], yerr=[1.96 * ref[nm]["se"] for nm in Q.LAYER_NAMES],
                        color="#52514e", marker="o", ms=3, lw=1.4, capsize=2, label="no dim (same bins)")
            for d in DEPTHS:
                p = res["settings"][cond_name("sum", d, FIG_L, sm)]["phases"][ph]
                ax.errorbar(x, [p[nm]["lean"] for nm in Q.LAYER_NAMES], yerr=[1.96 * p[nm]["se"] for nm in Q.LAYER_NAMES],
                            color=cols[d], marker="o", ms=3, lw=1.4, capsize=2,
                            label=f"dim: thresholds +{int(100 * d)}% for {FIG_L} bins")
            ax.axhline(0, color="#8a8984", lw=0.6)
            ax.set_xticks(x)
            ax.set_xticklabels(Q.LAYER_NAMES, rotation=30, ha="right")
            ax.set_title(f"smell x{sm}, {ph} the dim (bins {'0-%d' % FIG_L if ph == 'during' else '%d-%d' % (FIG_L, 2 * FIG_L)})", fontsize=8)
        axes[r_, 0].set_ylabel("lean toward the food side")
    leg = axes[0, 0].legend(fontsize=7, frameon=True)
    leg.get_frame().set(facecolor="white", edgecolor="none", alpha=1.0)
    fig.suptitle("Plain sum + a2 local calming, settled; 3 layouts pooled; bars 95%. Development run, not counted.",
                 fontsize=7, color="#52514e")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(REPORT / f"fig1_lean_by_hop_dim.{ext}", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(Path(sys.argv[2]), Path(sys.argv[3]))
    elif cmd == "report":
        report(Path(sys.argv[2]))
    elif cmd == "smoke":
        smoke(Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]))
    else:
        raise SystemExit(__doc__)
