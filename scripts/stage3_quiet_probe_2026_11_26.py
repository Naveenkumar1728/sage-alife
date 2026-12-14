# Stage 3: in development, no results claimed.
"""Stage 3 quiet-background ports probe (the author, 26 Nov 2026). **Dev only, never counts; never
used in a life.** Ports, a2 local calming and A6 targets other than the locked 0.45 are dev
switches named by the author for this probe; nothing here is on the whitelist.

Hypothesis (design session): the hum is too busy, so extra input cannot change a point's rate and
the lean cannot pass on. Test: the ports probe of 25 Nov at a quieter background.

* Ports, noses apart (the author 26 Nov; reading confirmed): each set is the k = 8 points of its
  half-region nearest that half-region's centroid (mean position of its points), computed once
  from the layout: nose_L / nose_R from input_L / input_R, muscle_L / muscle_R from output_L /
  output_R.
* A6 targets 0.45 (the locked value; the dev start as is), 0.25 and 0.15 (dev values).
* Settle (proposal accepted 26 Nov, declared before any settle ran): from the dev start (each
  layout's top-up start state), with only the A6 target changed, in the 18 Nov settle's world
  (life mode, energy held, region-wide smell, the move read from the output regions; world seed
  layout x 1000 + 700), in chunks of 50 windows. Settled when, over the last 50 windows, the firing
  rate per point is within +-5% of the target AND the mean threshold moved by less than 0.5%. At
  least 100 windows, at most 400 (1 tau_theta); not settled by 400 -> the probe runs anyway,
  labelled "not settled".
* Probe: the ports probe's clamped world (energy held, 10 no-food windows then 6 food episodes,
  76 windows, world seed layout x 1000 + 500), smell x1 and x5, a2 on and off. Every run starts
  afresh from its target's start state.
* Readout per run: per point per window firings; per bin the fraction of points resting
  (rest counter > 0 at the bin's end).
* a2's reach records depend on the layout only; they are computed once per layout and reused
  (sim.build_sim's ``calming_records``).

Staged (the author 26 Nov): settles and probes first; the 1,000-window undriven tails wait.

  python scripts/stage3_quiet_probe_2026_11_26.py run <start folder>
  python scripts/stage3_quiet_probe_2026_11_26.py report <this run folder>
"""

from __future__ import annotations

import dataclasses
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from sage import config as config_mod, geometry, interior, lines, mechanisms, provenance, sim, snapshot  # noqa: E402
from sage import stage3 as s3  # noqa: E402
import stage3_ceiling_probe_2026_11_24 as P  # noqa: E402
import stage3_inhibition_probe_2026_11_25 as I  # noqa: E402
import stage3_ports_probe_2026_11_25 as Q  # noqa: E402

LAYOUTS = P.LAYOUTS
TARGETS = (0.45, 0.25, 0.15)
LOCKED_TARGET = 0.45
SMELL = (1, 5)
VARIANTS = ("none", "a2")
K_PORT = 8
WORKERS = 3
LABEL = "Stage 3 quiet-background ports probe (development run, not counted)"
OUT = REPO / "runs" / "stage3_quiet_probe"
GUARD = OUT / "commit.json"
REPORT = REPO / "reports" / "stage3_quiet_probe_2026-11-26"
SETTLE_SEED_BASE = 700
CHUNK = 50
SETTLE_MIN, SETTLE_MAX = 100, 400
RATE_TOL, THETA_TOL = 0.05, 0.005
STATE = ("buf", "line_pos", "rest", "u_prev", "poked", "rng_state", "theta_now", "homeo_rate", "homeo_hits", "step")
TARGET_COLORS = {0.45: "#0b3d7a", 0.25: "#2a78d6", 0.15: "#9ec5ef"}
INK, INK2 = "#0b0b0b", "#52514e"


def tname(t: float) -> str:
    return f"t{t:.2f}"


def config_for(target: float, calming: bool):
    cfg, ref = P.setup()
    cfg = config_mod.apply_overrides(cfg, {"homeostasis.target_rate": float(target)})
    if calming:
        cfg = config_mod.apply_overrides(cfg, I.B1)
    return cfg, ref


def build(cfg, ref, seed: int, records=None):
    """s3.build_engine, with B1's reach records passed in (identical code path otherwise)."""
    rng = np.random.default_rng(seed)
    geom = geometry.build_geometry(cfg, rng, layout=s3.mirrored_layout(cfg))
    inter = interior.build_interior(geom, cfg, rng, delta=ref["delta"])
    mechanisms.draw_calming(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg, frozen=ref)
    engine = sim.build_sim(geom, table, cfg, poke_seed=seed + s3._POKE_SEED_OFFSET, r_poke=0.0,
                           calming_records=records)
    if engine.lam_step != 0.0:
        raise sim.SimError("the kernel's own pokes must be off")
    return engine


def start_path(seed: int, target: float) -> Path:
    if target == LOCKED_TARGET:
        return OUT / f"layout{seed}" / "start" / "start.npz"
    return OUT / f"layout{seed}" / f"settle_{tname(target)}" / "settled.npz"


def load_state(engine, path: Path) -> None:
    snapshot.transplant_state(path, engine, STATE)
    with np.load(path) as z:
        engine.tire_r[...] = z["tire_r"]
        engine.scale_rest[...] = z["scale_rest"]


def ports(geom) -> dict[str, np.ndarray]:
    names = list(geom.region_names)
    out = {}
    for port, reg in (("nose_L", "input_L"), ("nose_R", "input_R"), ("muscle_L", "output_L"), ("muscle_R", "output_R")):
        idx = np.flatnonzero(geom.region_id == names.index(reg))
        c = geom.points[idx].mean(0)
        d = np.linalg.norm(geom.points[idx] - c, axis=1)
        out[port] = np.sort(idx[np.argsort(d, kind="stable")[:K_PORT]])
    return out


# ---------------------------------------------------------------- jobs

def reach_job(seed: int) -> str:
    f = OUT / f"layout{seed}" / "reach_records.npz"
    if f.is_file():
        return f"{seed} reach already done"
    t0 = time.perf_counter()
    cfg, ref = config_for(LOCKED_TARGET, True)
    rng = np.random.default_rng(seed)
    geom = geometry.build_geometry(cfg, rng, layout=s3.mirrored_layout(cfg))
    inter = interior.build_interior(geom, cfg, rng, delta=ref["delta"])
    mechanisms.draw_calming(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg, frozen=ref)
    amp = float(config_mod.require(cfg, "calming.reach_amplitude"))
    gain = float(config_mod.require(cfg, "firing.G"))
    rec = mechanisms.reach_records(geom, table, cfg, mechanisms.calming_points(geom), floor=amp / gain)
    tmp = f.with_suffix(".tmp.npz")
    np.savez(tmp, *rec)
    tmp.replace(f)
    return f"{seed} reach records: {time.perf_counter() - t0:.0f} s"


def load_records(seed: int):
    with np.load(OUT / f"layout{seed}" / "reach_records.npz") as z:
        return tuple(z[f"arr_{i}"] for i in range(len(z.files)))


def settle_job(seed: int, target: float) -> str:
    f = OUT / f"layout{seed}" / f"settle_{tname(target)}"
    if (f / "settled.npz").is_file():
        return f"{seed} settle {target} already done"
    f.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    cfg, ref = config_for(target, False)
    engine = build(cfg, ref, seed)
    params = s3.WorldParams(mode="life", window_bins=s3.window_bins(engine), energy_counted=False)
    log_f = f / "chunks.json"
    chunks = json.loads(log_f.read_text()) if log_f.is_file() else []
    s3.clear_progress(f / "chunk_tmp")              # a chunk cut short restarts from the last finished one
    if chunks:                                         # resume after the last finished chunk
        load_state(engine, f / "chunk_state.npz")
        st = json.loads((f / "chunk_world.json").read_text())
        world = s3.World(engine, params, seed=seed * 1000 + SETTLE_SEED_BASE, state=s3.WorldState(**st))
        world.sync()
    else:
        load_state(engine, start_path(seed, LOCKED_TARGET))
        world = s3.World(engine, params, seed=seed * 1000 + SETTLE_SEED_BASE)
    tu = CHUNK * params.window_bins * s3.bin_tu(engine)
    n = engine.geom.n_points
    status = "not settled"
    done = sum(c["windows"] for c in chunks)
    if chunks and chunks[-1]["settled"]:
        status = "settled"
    while status != "settled" and done < SETTLE_MAX:
        th0 = float(engine.theta_now.mean())
        ser = s3.drive(engine, world, CHUNK, f / "chunk_tmp", label=f"{seed}_settle_{target}")
        s3.clear_progress(f / "chunk_tmp")
        th1 = float(engine.theta_now.mean())
        rate = float(ser["region_counts"].sum()) / (n * tu)
        done += CHUNK
        ok = abs(rate / target - 1) <= RATE_TOL and abs(th1 / th0 - 1) < THETA_TOL and done >= SETTLE_MIN
        chunks.append({"windows": CHUNK, "done": done, "rate": rate, "rate_over_target": rate / target,
                       "theta_mean_start": th0, "theta_mean_end": th1, "theta_change": th1 / th0 - 1,
                       "rest_fraction_end": float((engine.rest > 0).mean()), "settled": bool(ok)})
        snapshot.save_snapshot(f / "chunk_state.npz", engine, {"layout": seed, "target": target, "windows": done})
        (f / "chunk_world.json").write_text(json.dumps(dataclasses.asdict(world.state())))
        log_f.write_text(json.dumps(chunks, indent=1))
        status = "settled" if ok else status
    snapshot.save_snapshot(f / "settled.npz", engine, {"layout": seed, "target": target, "windows": done,
                                                       "status": status})
    (f / "summary.json").write_text(json.dumps({"label": LABEL, "layout": seed, "target": target, "status": status,
                                                "windows": done, "world_seed": seed * 1000 + SETTLE_SEED_BASE,
                                                "rule": {"chunk": CHUNK, "min": SETTLE_MIN, "max": SETTLE_MAX,
                                                         "rate_tol": RATE_TOL, "theta_tol": THETA_TOL},
                                                "seconds_last_session": time.perf_counter() - t0}, indent=1))
    return f"{seed} settle {target}: {status} after {done} windows, {time.perf_counter() - t0:.0f} s"


def probe_job(seed: int, target: float, variant: str, smell: int, out: Path | None = None,
              n_windows: int | None = None) -> str:
    out = out or OUT / f"layout{seed}" / f"{tname(target)}_{variant}_x{smell}"
    if (out / "result.npz").is_file():
        return f"{seed} {target} {variant} x{smell} already done"
    t0 = time.perf_counter()
    s3.SMELL_MAX = 20.0 * smell
    cfg, ref = config_for(target, variant == "a2")
    engine = build(cfg, ref, seed, load_records(seed) if variant == "a2" else None)
    info = dict(engine.mech_settings.get("calming", {}))
    if variant == "a2":
        info.update(I.localise(engine))
    load_state(engine, start_path(seed, target))
    pt = ports(engine.geom)
    n_w = n_windows or P.N_WINDOWS
    W = s3.window_bins(engine)
    world = s3.World(engine, s3.WorldParams(mode="clamped", window_bins=W, energy_counted=False, gap_windows=1),
                     seed=seed * 1000 + P.WORLD_SEED_BASE)
    world.s.gap = P.BASELINE_WINDOWS
    world.sets["L"], world.sets["R"] = pt["nose_L"], pt["nose_R"]
    names = engine.geom.region_names
    region_of = engine.geom.region_id.astype(np.int64)
    ev = s3._events(engine.geom.n_points, engine.lines.bin_steps)
    counts = np.zeros((n_w, engine.geom.n_points), np.int32)
    side = np.zeros(n_w, np.int8)
    dist = np.zeros(n_w, np.int8)
    smell_pokes = np.zeros(n_w, np.int64)
    resting = np.zeros(n_w * W, np.float32)
    pc = np.zeros(engine.geom.n_points, np.int64)
    for w in range(n_w):
        side[w], dist[w] = world.food_side(), world.distance()
        pc[:] = 0
        for j in range(W):
            _, _, pokes = s3.advance_bin(engine, world, ev, region_of, len(names), None, pc)
            smell_pokes[w] += pokes["L"] + pokes["R"]
            resting[w * W + j] = (engine.rest > 0).mean()
        counts[w] = pc
        world.end_window(int(pc[pt["muscle_L"]].sum()), int(pc[pt["muscle_R"]].sum()))
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "result.npz", counts=counts, side=side, dist=dist, smell_pokes=smell_pokes,
                        resting=resting, theta_mean=float(engine.theta_now.mean()),
                        x=engine.geom.points[:, 0], points=engine.geom.points, region_id=engine.geom.region_id,
                        threads=engine.geom.threads, **pt)
    (out / "config.json").write_text(json.dumps({"label": LABEL, "layout": seed, "target": target, "variant": variant,
                                                 "smell": smell, "smell_max": s3.SMELL_MAX, "window_bins": W,
                                                 "n_windows": n_w, "k_port": K_PORT, "calming": info,
                                                 "start": str(start_path(seed, target)),
                                                 "region_names": list(names), "bin_tu": s3.bin_tu(engine),
                                                 "seconds": time.perf_counter() - t0}, indent=1, default=float))
    return f"{seed} {target} {variant} x{smell}: {time.perf_counter() - t0:.0f} s"


def _job(a):
    kind, *rest = a
    return {"reach": reach_job, "settle": settle_job, "probe": probe_job}[kind](*rest)


def run(src: Path) -> None:
    Q.OUT = OUT
    guard()
    P.OUT = OUT
    P.prepare(Path(src))
    first = [("settle", s, t) for t in TARGETS if t != LOCKED_TARGET for s in LAYOUTS] + [("reach", s) for s in LAYOUTS]
    probes = [("probe", s, t, v, sm) for t in TARGETS for v in ("a2", "none") for sm in SMELL for s in LAYOUTS]
    with mp.get_context("spawn").Pool(WORKERS) as pool:
        for msg in pool.imap_unordered(_job, first):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
        for msg in pool.imap_unordered(_job, probes):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all quiet probe runs done (tails not run: staged)")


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


# ---------------------------------------------------------------- report

def report(this: Path) -> None:
    res = {"label": LABEL, "data": str(this), "settles": {}, "runs": {}, "pooled": {}}
    for seed in LAYOUTS:
        for t in TARGETS:
            if t == LOCKED_TARGET:
                continue
            f = this / f"layout{seed}" / f"settle_{tname(t)}"
            res["settles"][f"{seed}_{tname(t)}"] = {"summary": json.loads((f / "summary.json").read_text()),
                                                    "chunks": json.loads((f / "chunks.json").read_text())}
    for t in TARGETS:
        for v in VARIANTS:
            for sm in SMELL:
                rr = []
                for seed in LAYOUTS:
                    f = this / f"layout{seed}" / f"{tname(t)}_{v}_x{sm}"
                    cj = json.loads((f / "config.json").read_text())
                    with np.load(f / "result.npz") as zf:
                        z = {k: zf[k] for k in zf.files}
                    r = Q.leans(z, cj["region_names"])
                    tu = cj["window_bins"] * cj["bin_tu"]
                    r["rate_per_point_tu"] = r["firings_per_window"] / (z["x"].size * tu)
                    r["resting_fraction"] = float(z["resting"].mean())
                    r["theta_mean_end"] = float(z["theta_mean"])
                    r["calming"] = cj["calming"]
                    res["runs"][f"{seed}_{tname(t)}_{v}_x{sm}"] = r
                    rr.append(r)
                k = f"{tname(t)}_{v}_x{sm}"
                res["pooled"][k] = {nm: {"lean": float(np.mean([r[nm]["lean"] for r in rr])),
                                         "se": float(np.sqrt(np.sum([r[nm]["se"] ** 2 for r in rr])) / len(rr)),
                                         "per_layout": [round(r[nm]["lean"], 4) for r in rr]}
                                    for nm in Q.LAYER_NAMES + ["output regions"]}
                for f_ in ("move_toward", "move_tie", "smell_share_of_nose_firing", "nose_firings_per_point_window",
                           "firings_per_window", "rate_per_point_tu", "resting_fraction", "nose_LR_thread_neighbours"):
                    res["pooled"][k][f_] = float(np.mean([r[f_] for r in rr]))
                res["pooled"][k]["muscle_hops_from_nose"] = sorted({h for r in rr for h in r["muscle_hops_from_nose"]})
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1, default=float))
    figure(res["pooled"])
    for k, v in res["settles"].items():
        print(k, v["summary"]["status"], v["summary"]["windows"],
              [(c["done"], round(c["rate_over_target"], 3), round(100 * c["theta_change"], 2)) for c in v["chunks"]])
    for k, v in res["pooled"].items():
        print(k, " ".join(f"{nm}={v[nm]['lean']:+.4f}({v[nm]['lean'] / max(v[nm]['se'], 1e-12):.1f})"
                          for nm in Q.LAYER_NAMES + ["output regions"]),
              f"toward={v['move_toward']:.3f} tie={v['move_tie']:.3f} fire/win={v['firings_per_window']:.0f}",
              f"rate={v['rate_per_point_tu']:.3f} rest={v['resting_fraction']:.3f}",
              f"pokes/nosefire={v['smell_share_of_nose_firing']:.2f} noseLR={v['nose_LR_thread_neighbours']:.1f}")


def figure(pooled: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": INK2, "xtick.color": INK2, "ytick.color": INK2})
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.4), sharey="row")
    x = np.arange(len(Q.LAYER_NAMES))
    for r, v in enumerate(VARIANTS):
        for c, sm in enumerate(SMELL):
            ax = axes[r, c]
            for t in TARGETS:
                p = pooled[f"{tname(t)}_{v}_x{sm}"]
                y = [p[nm]["lean"] for nm in Q.LAYER_NAMES]
                e = [1.96 * p[nm]["se"] for nm in Q.LAYER_NAMES]
                ax.errorbar(x, y, yerr=e, color=TARGET_COLORS[t], marker="o", ms=3, lw=1.4, capsize=2,
                            label=f"A6 target {t}")
            ax.axhline(0, color=INK2, lw=0.6)
            ax.set_xticks(x)
            ax.set_xticklabels(Q.LAYER_NAMES, rotation=30, ha="right")
            ax.set_title(f"{'no calming' if v == 'none' else 'a2 local calming'}, smell x{sm}", fontsize=8, color=INK)
            ax.text(-0.12, 1.06, "abcd"[2 * r + c], transform=ax.transAxes, fontsize=10, fontweight="bold")
        axes[r, 0].set_ylabel("lean toward the food side")
    axes[0, 0].legend(frameon=False, fontsize=7)
    fig.suptitle("development run, not counted", fontsize=7, color=INK2)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(REPORT / f"fig1_lean_by_layer.{ext}", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(Path(sys.argv[2]))
    elif cmd == "smoke":         # smoke <start folder> <tmp>: tiny settle + probes, outside OUT's runs
        tmp = Path(sys.argv[3])
        OUT = tmp
        P.OUT = OUT
        P.prepare(Path(sys.argv[2]))
        CHUNK, SETTLE_MIN, SETTLE_MAX = 2, 2, 4
        print(settle_job(101, 0.15))
        print(probe_job(101, 0.15, "none", 5, tmp / "p_none", 3))
        print(probe_job(101, 0.45, "none", 1, tmp / "p_045", 3))
    elif cmd == "report":
        report(Path(sys.argv[2]))
    else:
        raise SystemExit(__doc__)
