# Stage 3: in development, no results claimed.
"""Stage 3 cheap probes 1 and 2 of STAGE3_GROWTH_DESIGN_2026-11-25.md Â§6 (the author, 25 Nov 2026).
**Dev only, never counts; never used in a life.** Ports and a2 local calming are dev switches
named by the author for this probe; nothing here is on the whitelist.

Probe 1, ports only. The ceiling probe's setup (clamped world, energy held, layouts 101-103,
normal strengths, smell x1 and x5, 10 no-food windows then 6 food episodes, 76 windows, the same
start states and world seeds), with:

* nose ports: the world's smell pokes for a side go only to that side's k = 8 nose points, the
  8 points of input_L (input_R) nearest that region's centre as the layout defines it
  (Stage 1 Â§4.2: input_L and input_R share the input centre (0, 0, 0.7), split by the mirror
  plane). The world's smell rate is unchanged, so the same pokes land on 8 points instead of
  about 101 (recommended pick, design Â§3 A7: "the k points nearest that region's centre").
* muscle ports: the move is read from the 8 points of output_L (output_R) nearest that region's
  centre. In the clamped world Sage does not move, so this is a readout only.
* with and without a2 local calming (scripts/stage3_inhibition_probe_2026_11_25.py).

Every firing (point, step, poked) is logged for probe 2.

Probe 2, growth replay, no rewiring: offline, the A8 rule (design Â§3, readings R1-R5 confirmed
25 Nov) is applied to the logged firing of each probe-1 run; see `replay`.

  python scripts/stage3_ports_probe_2026_11_25.py run <start folder>
  python scripts/stage3_ports_probe_2026_11_25.py report <this run folder>
"""

from __future__ import annotations

import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from sage import config as config_mod, provenance, sim  # noqa: E402
from sage import stage3 as s3  # noqa: E402
import stage3_ceiling_probe_2026_11_24 as P  # noqa: E402
import stage3_inhibition_probe_2026_11_25 as I  # noqa: E402

LAYOUTS = P.LAYOUTS
SMELL = (1, 5)
VARIANTS = ("none", "a2")
K_PORT = 8                      # design Â§3 A7, recommended: the A2 neighbourhood size m_near
WORKERS = 3
LABEL = "Stage 3 ports probe (development run, not counted)"
OUT = REPO / "runs" / "stage3_ports_probe"
GUARD = OUT / "commit.json"
REPORT = REPO / "reports" / "stage3_ports_probe_2026-11-25"
MAX_LAYER = 5
LAYER_NAMES = ["nose", "1 hop", "2 hops", "3 hops", "4 hops", "5+ hops", "muscle"]
COLORS = {"none": "#8a8984", "a2": "#eb6834"}
INK, INK2 = "#0b0b0b", "#52514e"

# replay (probe 2): design Â§3 A8, recommended options first; the alternatives listed there are
# reported alongside because the recommended quiet spell gives too few onsets in 76 windows
H_STEPS = 3                     # onward steps
CANDIDATES = 8                  # the 8 nearest points (A2's local rule), without a thread already
MIN_ONSETS = 5
RATIO = 3.0                     # co-firing at least 3x what chance predicts


def ports(geom, cfg) -> dict[str, np.ndarray]:
    """k points of each port region nearest that region's centre (as the layout defines it)."""
    names = list(geom.region_names)
    centres = s3.region_centres(cfg)
    out = {}
    for port, reg in (("nose_L", "input_L"), ("nose_R", "input_R"), ("muscle_L", "output_L"), ("muscle_R", "output_R")):
        idx = np.flatnonzero(geom.region_id == names.index(reg))
        d = np.linalg.norm(geom.points[idx] - centres[names.index(reg)], axis=1)
        out[port] = np.sort(idx[np.argsort(d, kind="stable")[:K_PORT]])
    return out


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


def run_one(seed: int, variant: str, smell: int, out: Path | None = None, n_windows: int | None = None) -> str:
    out = out or OUT / f"layout{seed}" / f"{variant}_x{smell}"
    if (out / "result.npz").is_file():
        return f"{seed} {variant} x{smell} already done"
    I.OUT = OUT
    s3.SMELL_MAX = 20.0 * smell
    t0 = time.perf_counter()
    engine, info = I.engine_for(seed, variant)
    t_build = time.perf_counter() - t0
    cfg, _ = P.setup()
    pt = ports(engine.geom, cfg)
    # log every firing: wrap advance (watch-only; the events are those the kernel already returns)
    log_p, log_s, log_k = [], [], []
    orig = sim.Sim.advance

    def logged(self, n_steps, events):
        k, b = orig(self, n_steps, events)
        if k:
            log_p.append(events[0][:k].astype(np.int16))
            log_s.append(events[1][:k].astype(np.int64))
            log_k.append(events[2][:k].astype(np.int8))
        return k, b
    sim.Sim.advance = logged
    n_w = n_windows or P.N_WINDOWS
    W = s3.window_bins(engine)
    world = s3.World(engine, s3.WorldParams(mode="clamped", window_bins=W, energy_counted=False, gap_windows=1),
                     seed=seed * 1000 + P.WORLD_SEED_BASE)
    world.s.gap = P.BASELINE_WINDOWS
    world.sets["L"], world.sets["R"] = pt["nose_L"], pt["nose_R"]       # nose ports
    names = engine.geom.region_names
    region_of = engine.geom.region_id.astype(np.int64)
    ev = s3._events(engine.geom.n_points, engine.lines.bin_steps)
    counts = np.zeros((n_w, engine.geom.n_points), np.int32)
    side = np.zeros(n_w, np.int8)
    dist = np.zeros(n_w, np.int8)
    smell_pokes = np.zeros(n_w, np.int64)
    pc = np.zeros(engine.geom.n_points, np.int64)
    step0 = engine.step
    for w in range(n_w):
        side[w], dist[w] = world.food_side(), world.distance()
        pc[:] = 0
        for _ in range(W):
            _, _, pokes = s3.advance_bin(engine, world, ev, region_of, len(names), None, pc)
            smell_pokes[w] += pokes["L"] + pokes["R"]
        counts[w] = pc
        world.end_window(int(pc[pt["muscle_L"]].sum()), int(pc[pt["muscle_R"]].sum()))
    sim.Sim.advance = orig
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "result.npz", counts=counts, side=side, dist=dist, smell_pokes=smell_pokes,
                        x=engine.geom.points[:, 0], points=engine.geom.points, region_id=engine.geom.region_id,
                        threads=engine.geom.threads, **pt)
    np.savez_compressed(out / "events.npz", point=np.concatenate(log_p), step=np.concatenate(log_s) - step0,
                        poked=np.concatenate(log_k), bin_steps=engine.lines.bin_steps, window_bins=W)
    (out / "config.json").write_text(json.dumps({"label": LABEL, "layout": seed, "variant": variant, "smell": smell,
                                                 "smell_max": s3.SMELL_MAX, "window_bins": W, "n_windows": n_w,
                                                 "k_port": K_PORT, "calming": info, "region_names": list(names),
                                                 "n_ref": int(engine.n_ref) if np.ndim(engine.n_ref) == 0 else None,
                                                 "build_seconds": t_build, "seconds": time.perf_counter() - t0},
                                                indent=1, default=float))
    return f"{seed} {variant} x{smell}: {time.perf_counter() - t0:.0f} s (build {t_build:.0f} s)"


def _job(a):
    return run_one(*a)


def run(src: Path) -> None:
    guard()
    P.OUT = OUT
    P.prepare(Path(src))
    jobs = [(s, v, sm) for v in ("a2", "none") for sm in SMELL for s in LAYOUTS]   # slow a2 builds first
    with mp.get_context("spawn").Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, jobs):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all ports probe runs done")


# ---------------------------------------------------------------- probe 1 readout

def layers(z) -> np.ndarray:
    import stage3_learning_dev_report_2026_11_19 as base
    nose = np.concatenate([z["nose_L"], z["nose_R"]])
    d = base.bfs(z["region_id"].size, z["threads"].astype(np.int64), nose)
    lay = np.minimum(d, MAX_LAYER)
    lay[np.concatenate([z["muscle_L"], z["muscle_R"]])] = -1
    return lay


def _lean(c, R, L, side):
    r, l_ = c[:, R].sum(1).astype(float), c[:, L].sum(1).astype(float)
    tot = r + l_
    idx = np.divide(r - l_, tot, out=np.zeros_like(tot), where=tot > 0)
    rr, ll = side == 1, side == -1
    return float((idx[rr].mean() - idx[ll].mean()) / 2), float(np.sqrt(idx[rr].var(ddof=1) / rr.sum()
                                                                     + idx[ll].var(ddof=1) / ll.sum()) / 2)


def leans(z, names) -> dict:
    lay = layers(z)
    right = z["x"] > 0
    c, side = z["counts"], z["side"].astype(int)
    out = {}
    for k, nm in zip(list(range(0, MAX_LAYER + 1)) + [-1], LAYER_NAMES):
        m = lay == k
        lean, se = _lean(c, m & right, m & ~right, side)
        out[nm] = {"lean": lean, "se": se, "points": int(m.sum())}
    rid = z["region_id"]
    lean, se = _lean(c, rid == names.index("output_R"), rid == names.index("output_L"), side)
    out["output regions"] = {"lean": lean, "se": se, "points": int(np.isin(rid, [names.index("output_L"), names.index("output_R")]).sum())}
    food = side != 0
    d = c[:, z["muscle_R"]].sum(1).astype(float) - c[:, z["muscle_L"]].sum(1)
    out["move_toward"] = float(np.mean(np.sign(d[food]) * side[food] > 0))
    out["move_tie"] = float(np.mean(d[food] == 0))
    out["food_windows"] = int(food.sum())
    nose = np.concatenate([z["nose_L"], z["nose_R"]])
    out["smell_share_of_nose_firing"] = float(z["smell_pokes"][food].sum() / max(1, c[food][:, nose].sum()))
    out["nose_firings_per_point_window"] = float(c[food][:, nose].mean())
    out["firings_per_window"] = float(c.sum(1).mean())
    out["nose_LR_thread_neighbours"] = int(sum(1 for a, b in z["threads"]
                                               if (a in set(z["nose_L"]) and b in set(z["nose_R"]))
                                               or (a in set(z["nose_R"]) and b in set(z["nose_L"]))))
    out["nose_x"] = [float(np.abs(z["x"][z["nose_L"]]).max()), float(np.abs(z["x"][z["nose_L"]]).mean())]
    out["muscle_hops_from_nose"] = sorted(set(int(v) for v in layers_raw(z)[np.concatenate([z["muscle_L"], z["muscle_R"]])]))
    return out


def layers_raw(z) -> np.ndarray:
    import stage3_learning_dev_report_2026_11_19 as base
    nose = np.concatenate([z["nose_L"], z["nose_R"]])
    return base.bfs(z["region_id"].size, z["threads"].astype(np.int64), nose)


# ---------------------------------------------------------------- probe 2: growth replay

def onsets_of(times: np.ndarray, quiet: int) -> np.ndarray:
    """R1: a signal firing that follows a quiet spell of at least ``quiet`` steps (the first one counts)."""
    if times.size == 0:
        return times
    gap = np.diff(np.concatenate([[-np.iinfo(np.int64).max // 2], times]))
    return times[gap >= quiet] if quiet > 0 else times


def follows(src_t: np.ndarray, tgt_t: np.ndarray, delta: int) -> np.ndarray:
    """For each source time, the first firing time of the target in (t, t + delta], or -1."""
    i = np.searchsorted(tgt_t, src_t, side="right")
    ok = i < tgt_t.size
    t = np.full(src_t.size, -1, np.int64)
    t[ok] = tgt_t[i[ok]]
    t[(t >= 0) & (t > src_t + delta)] = -1
    return t


def replay(z, e, quiet: int, delta: int, n_steps: int, rng: np.random.Generator | None = None,
           test: str = "ratio") -> dict:
    """Apply A8 (R1-R5) offline. Signal events at a nose point are its poked firings (smell only:
    energy is held, so there are no hunger pokes); onsets per R1. A pair (i, j) sprouts when j is
    one of i's 8 nearest points without a thread to i, i has at least MIN_ONSETS events, and j
    fires within ``delta`` steps after at least RATIO times as many of them as j's own rate
    predicts (and at least once); with ``test = "z"``, the listed alternative: binomial z > 2.
    Onward (R3): j's events are its firings that followed i's
    events; up to H_STEPS steps. If ``rng`` is given, every source's events are replaced by as many
    uniformly random times (the chance control)."""
    pts = z["points"]
    n = pts.shape[0]
    order = np.lexsort((e["step"], e["point"]))
    p_sorted, s_sorted = e["point"][order].astype(np.int64), e["step"][order]
    starts = np.searchsorted(p_sorted, np.arange(n + 1))
    fire = [s_sorted[starts[i]:starts[i + 1]] for i in range(n)]
    pk = e["poked"][order].astype(bool)
    rate = np.array([f.size for f in fire]) / n_steps
    p_follow = 1.0 - np.exp(-rate * delta)
    tree = cKDTree(pts)
    _, nn = tree.query(pts, k=CANDIDATES + 1)
    has = set()
    for a, b in z["threads"]:
        has.add((int(a), int(b)))
        has.add((int(b), int(a)))
    res = {"steps": []}
    sources = {}
    for side in ("L", "R"):
        for i in z[f"nose_{side}"]:
            t = s_sorted[starts[i]:starts[i + 1]][pk[starts[i]:starts[i + 1]]]
            on = onsets_of(t, quiet)
            if rng is not None:
                on = np.sort(rng.integers(0, n_steps, on.size))
            sources[(int(i), side)] = on
    res["onsets_per_nose_point"] = float(np.mean([v.size for v in sources.values()]))
    sprouts_all = []
    ratios = []
    # reference: what an existing thread gives (nose point -> its thread neighbours among its 8 nearest)
    thr_ratio = []
    for (i, side), ev_t in sources.items():
        for j in nn[i, 1:]:
            if (i, int(j)) in has and ev_t.size:
                ex = ev_t.size * p_follow[int(j)]
                thr_ratio.append(int((follows(ev_t, fire[int(j)], delta) >= 0).sum()) / ex if ex > 0 else np.nan)
    for h in range(1, H_STEPS + 1):
        nxt = {}
        tested = passed = 0
        sp = []
        for (i, side), ev_t in sources.items():
            if ev_t.size < MIN_ONSETS:
                continue
            for j in nn[i, 1:]:
                j = int(j)
                if (i, j) in has:
                    continue
                tested += 1
                ft = follows(ev_t, fire[j], delta)
                c = int((ft >= 0).sum())
                exp = ev_t.size * p_follow[j]
                if h == 1:
                    ratios.append(c / exp if exp > 0 else np.nan)
                ok = (c >= 1 and c >= RATIO * exp) if test == "ratio" else                     (exp > 0 and (c - exp) / np.sqrt(exp * (1 - p_follow[j])) > 2.0)
                if ok:
                    passed += 1
                    sp.append((i, j, side, h))
                    jt = np.unique(ft[ft >= 0])
                    key = (j, side)
                    nxt[key] = np.union1d(nxt.get(key, np.zeros(0, np.int64)), jt)
        res["steps"].append({"step": h, "sources": len(sources), "sources_with_enough_events":
                             int(sum(v.size >= MIN_ONSETS for v in sources.values())),
                             "pairs_tested": tested, "sprouts": passed})
        sprouts_all += sp
        sources = nxt
    res["sprouts"] = len(sprouts_all)
    res["step1_candidate_ratio"] = {"mean": float(np.nanmean(ratios)) if ratios else None,
                                    "max": float(np.nanmax(ratios)) if ratios else None, "n": len(ratios)}
    res["existing_thread_ratio"] = {"mean": float(np.nanmean(thr_ratio)) if thr_ratio else None,
                                    "max": float(np.nanmax(thr_ratio)) if thr_ratio else None, "n": len(thr_ratio)}
    # chains and direction: where do the sprouts of each side end, compared with the muscle ports
    mL, mR = pts[z["muscle_L"]].mean(0), pts[z["muscle_R"]].mean(0)
    for side in ("L", "R"):
        tg = [j for (_, j, s, h) in sprouts_all if s == side]
        deep = [j for (_, j, s, h) in sprouts_all if s == side and h == H_STEPS]
        res[f"from_nose_{side}"] = {
            "sprouts": len(tg), "reached_step_3": len(deep),
            "targets_on_left_half": int(np.sum(pts[tg, 0] < 0)) if tg else 0,
            "targets_on_right_half": int(np.sum(pts[tg, 0] > 0)) if tg else 0,
            "closer_to_left_muscle": int(np.sum(np.linalg.norm(pts[tg] - mL, axis=1) < np.linalg.norm(pts[tg] - mR, axis=1))) if tg else 0,
            "mean_z_of_targets": float(pts[tg, 2].mean()) if tg else None,
            "muscle_points_reached": int(np.isin(tg, np.concatenate([z["muscle_L"], z["muscle_R"]])).sum()) if tg else 0}
    return res


def replays(z, e, n_ref: int) -> dict:
    """The quiet-spell and "right after" options of design §3, each with its chance control (same
    counts, random times). Quiet spell: one move window (recommended) or none; a quiet spell of
    one rest period is the same as none here, since a point never fires twice within a rest period.
    Delta: one bin (recommended), two bins, one rest period."""
    bs, W = int(e["bin_steps"]), int(e["window_bins"])
    n_steps = int(z["counts"].shape[0]) * W * bs
    out = {}
    for qn, q in (("q = one move window", W * bs), ("q = none (every poke)", 0)):
        for dn, d in (("delta = one bin", bs), ("delta = two bins", 2 * bs), ("delta = one rest period", n_ref)):
            for tn, t in (("3x chance", "ratio"), ("z > 2", "z")):
                real = replay(z, e, q, d, n_steps, None, t)
                ctrl = replay(z, e, q, d, n_steps, np.random.default_rng(12345), t)
                out[f"{qn}, {dn}, {tn}"] = {"real": real, "chance_control": ctrl}
    return out


def report(this: Path) -> None:
    res = {"label": LABEL, "data": str(this), "runs": {}, "pooled": {}}
    for v in VARIANTS:
        for sm in SMELL:
            rr = []
            for seed in LAYOUTS:
                f = this / f"layout{seed}" / f"{v}_x{sm}"
                cj = json.loads((f / "config.json").read_text())
                with np.load(f / "result.npz") as zf, np.load(f / "events.npz") as ef:
                    z = {k: zf[k] for k in zf.files}
                    e = {k: ef[k] for k in ef.files}
                r = leans(z, cj["region_names"])
                n_ref = cj.get("n_ref") or 0
                r["replay"] = replays(z, e, int(n_ref))
                r["calming"] = cj["calming"]
                res["runs"][f"{seed}_{v}_x{sm}"] = r
                rr.append(r)
                print(seed, v, sm, "done", flush=True)
            k = f"{v}_x{sm}"
            res["pooled"][k] = {nm: {"lean": float(np.mean([r[nm]["lean"] for r in rr])),
                                     "se": float(np.sqrt(np.sum([r[nm]["se"] ** 2 for r in rr])) / len(rr)),
                                     "per_layout": [round(r[nm]["lean"], 4) for r in rr]}
                                for nm in LAYER_NAMES + ["output regions"]}
            for f_ in ("move_toward", "move_tie", "smell_share_of_nose_firing", "nose_firings_per_point_window",
                       "firings_per_window"):
                res["pooled"][k][f_] = float(np.mean([r[f_] for r in rr]))
            res["pooled"][k]["food_windows"] = int(np.sum([r["food_windows"] for r in rr]))
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1, default=float))
    figure(res["pooled"])
    for k, v in res["pooled"].items():
        print(k, " ".join(f"{nm}={v[nm]['lean']:+.4f}({v[nm]['lean'] / max(v[nm]['se'], 1e-12):.1f})"
                          for nm in LAYER_NAMES + ["output regions"]),
              f"toward={v['move_toward']:.3f} tie={v['move_tie']:.3f} smell%nose={100 * v['smell_share_of_nose_firing']:.0f}",
              f"fire/win={v['firings_per_window']:.0f}")


def figure(pooled: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    x = np.arange(len(LAYER_NAMES))
    for ax, sm, lab in zip(axes, SMELL, "ab"):
        for v, name in (("none", "ports, no calming"), ("a2", "ports + a2 local calming")):
            p = pooled[f"{v}_x{sm}"]
            y = [p[nm]["lean"] for nm in LAYER_NAMES]
            e = [1.96 * p[nm]["se"] for nm in LAYER_NAMES]
            ax.errorbar(x, y, yerr=e, color=COLORS[v], marker="o", ms=3.5, lw=1.6, capsize=2, label=name)
        ax.axhline(0, color=INK2, lw=0.6)
        ax.set_xticks(x)
        ax.set_xticklabels(LAYER_NAMES, rotation=30, ha="right")
        ax.set_title(f"smell x{sm}", fontsize=8, color=INK)
        ax.text(-0.12, 1.06, lab, transform=ax.transAxes, fontsize=10, fontweight="bold")
    axes[0].set_ylabel("lean toward the food side\n(food side - other) / both")
    axes[0].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(REPORT / f"fig1_lean_by_layer.{ext}", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(Path(sys.argv[2]))
    elif cmd == "smoke":            # smoke <start folder> <tmp> [variant]: 3 windows, outside OUT's runs
        P.OUT = OUT
        P.prepare(Path(sys.argv[2]))
        print(run_one(101, sys.argv[4] if len(sys.argv) > 4 else "none", 5, Path(sys.argv[3]), 3))
    elif cmd == "report":
        report(Path(sys.argv[1 + 1]))
    else:
        raise SystemExit(__doc__)
