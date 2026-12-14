# Stage 3: in development, no results claimed.
"""Stage 3 step 0: what happens to each nose strike at a 1-hop point? (dev, never counts; 13 Dec 2026)

Approved by the author, 13 Dec 2026: run step 0 as declared in reports/STAGE3_SNIFF_DESIGN_2026-12-12.md
section 1c. 3 replays (plain sum + a2, smell 1x, no dim, layouts 101-103, 76 windows). No rule change:
the only addition is that every firing (point, step, poked) is written down. Each replay must equal its
saved run in every point, window and segment, else it stops.

Declared in 1c (unchanged): for every nose strike reaching a 1-hop point: (1) share landing on a resting
point; (2) for the rest, chance of firing within 10 steps against the same point at random times;
(3) the same for two nose strikes within 8 steps; (4) firings over the next rest period.
Declared reading: sniffing has a case if a pair within 8 steps adds clearly more firings than two lone
strikes (z >= 3, higher on all 3 layouts). If lone strikes fire points but add nothing over the next
rest period, the cause is replacement; then neither sniffing nor memory addresses it.

Details 1c left open, fixed here and committed BEFORE the run:
* Strike: every firing of a nose point that sends strikes (calming points send none), arriving after that
  thread's delay. 1-hop points: one thread from the nose, muscle ports left out. Window 0 is skipped
  (the rest state before the log starts is not known).
* Resting at step t: the point fired 1..n_ref steps earlier. Free = not resting.
* "Fires": an unpoked firing from the arrival step to 10 steps after it (11 steps).
* Random times: 20 per strike, same point, same block of 10 (or the no-food) windows, kept if free.
* extra = chance after a strike - chance at random times.
* Lone: no other nose strike reaches that point within 30 steps either side. Pair: exactly two within
  8 steps and no other within 30 steps of either; the first lands on a free point. A pair is scored
  from its first arrival to 10 steps after its second, with random times scored over the same length.
  Lone strikes are taken at the same points as the pairs, weighted to the pairs' mix of points.
  Pair test: pair extra - 2 x lone extra.
* Added over the next rest period: firings in the n_ref + 1 steps from arrival, minus the same at random
  free times. "Kept" = that / extra (1 = a firing really added, 0 = only moved).
  Also given, for context: the same over 3 rest periods.
* Errors: bootstrap over windows (400 draws) per layout; pooled = mean of the 3 layouts.
* Subsets reported beside the declared all-strike numbers: strikes from POKED nose firings (the world's
  timing, so not themselves caused by the hum: the cleaner test), and free strikes by calming at arrival
  (calmed = the point's threshold raised by 10% or more at that step).
* Verdict aid (shares of all strikes): lost to rest; free but no extra firing; extra firing that is only
  moved; firing really added. It is a description; the declared reading above decides the next step.

  python scripts/stage3_step0_2026_12_13.py run <dim probe run folder>
  python scripts/stage3_step0_2026_12_13.py report <this run folder> <dim probe run folder>
"""
from __future__ import annotations

import json
import multiprocessing as mp
import os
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
import stage3_sniff_estimate_2026_12_12 as SN  # noqa: E402

OUT = REPO / "runs" / "stage3_step0"
REPORT = REPO / "reports" / "stage3_step0_2026-12-13"
LABEL = "Stage 3 step 0 replay (development run, not counted)"
REACT, PAIR, ALONE, N_RAND, N_BOOT, SEED, CALMED = 10, 8, 30, 20, 400, 20261213, 0.10


# ---------------------------------------------------------------- run

def replay(seed: int, probe: str) -> str:
    out = OUT / f"layout{seed}"
    if (out / "events.npz").is_file():
        return f"{seed} already done"
    t0 = time.perf_counter()
    D.OUT = Path(probe)
    D._init()
    s3.SMELL_MAX = 20.0
    e, _ = D.engine_for(seed, "sum")
    pt = D.QP.ports(e.geom)
    with np.load(Path(probe) / f"layout{seed}" / "sum_x1" / "result.npz") as z:
        saved, n_w = z["counts_seg"], z["side"].size
    _, edges = SN.tables(e)
    W = s3.window_bins(e)
    seg_of = np.searchsorted(np.array(D.SEG), np.arange(W), side="right") - 1
    world = s3.World(e, s3.WorldParams(mode="clamped", window_bins=W, energy_counted=False, gap_windows=1),
                     seed=seed * 1000 + D.P.WORLD_SEED_BASE)
    world.s.gap = D.P.BASELINE_WINDOWS
    world.sets["L"], world.sets["R"] = pt["nose_L"], pt["nose_R"]
    log, orig, start = [], e.advance, int(e.step)

    def advance(n_steps, ev):
        k, b = orig(n_steps, ev)
        if k:
            log.append((ev[0][:k].astype(np.int32), (ev[1][:k] - start).astype(np.int32), ev[2][:k].astype(np.int8)))
        return k, b

    e.advance = advance
    region_of = e.geom.region_id.astype(np.int64)
    ev = s3._events(e.geom.n_points, e.lines.bin_steps)
    n = e.geom.n_points
    counts = np.zeros_like(saved)
    pc = np.zeros(n, np.int64)
    side, theta = np.zeros(n_w, np.int8), np.zeros((n_w, n), np.float32)
    for w in range(n_w):
        side[w] = world.food_side()
        theta[w] = e.kernel_theta
        win = np.zeros(n, np.int64)
        for j in range(W):
            pc[:] = 0
            s3.advance_bin(e, world, ev, region_of, len(e.geom.region_names), None, pc)
            counts[w, seg_of[j]] += pc.astype(counts.dtype)
            win += pc
        world.end_window(int(win[pt["muscle_L"]].sum()), int(win[pt["muscle_R"]].sum()))
    if not np.array_equal(counts, saved):
        raise SystemExit(f"{seed}: replay differs from the saved run; stopping")
    ed = np.array([(s, t, d) for t, v in edges.items() for s, d, _, _ in v], np.int64)
    cal = np.array([(s, e.reach_target[r], e.reach_delay[r]) for s in range(n)
                    for r in range(e.reach_indptr[s], e.reach_indptr[s + 1])], np.int64)
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps({
        "label": LABEL, "layout": seed, "identical_to_saved": True, "n_ref": int(e.n_ref), "window_steps": W * e.lines.bin_steps,
        "n_windows": n_w, "calm_keep": float(e.calm_keep), "calm_raise": float(e.calm_raise),
        "git": provenance.git_info(REPO)["commit"], "seconds": time.perf_counter() - t0}, indent=1))
    np.savez_compressed(out / "partial.npz", point=np.concatenate([x[0] for x in log]),
                        step=np.concatenate([x[1] for x in log]), poked=np.concatenate([x[2] for x in log]),
                        side=side, theta=theta, edges=ed, calming=cal)
    os.replace(out / "partial.npz", out / "events.npz")
    return f"{seed}: {time.perf_counter() - t0:.0f} s (identical to saved)"


def _job(a):
    return replay(*a)


def run(probe: Path) -> None:
    info = provenance.git_info(REPO)
    if not info["complete"] or info["dirty"]:
        raise SystemExit("refusing to run: the tree is not clean")
    with mp.get_context("spawn").Pool(3) as pool:
        for msg in pool.imap_unordered(_job, [(s, str(Path(probe).resolve())) for s in D.LAYOUTS]):
            print(time.strftime("%H:%M:%S"), msg, flush=True)
    print("all step 0 replays done")


# ---------------------------------------------------------------- analysis (one point's trains)

def resting(fire: np.ndarray, t: np.ndarray, n_ref: int) -> np.ndarray:
    """True where the point fired 1..n_ref steps before t. ``fire`` sorted."""
    i = np.searchsorted(fire, t, side="left") - 1
    last = np.where(i >= 0, fire[np.maximum(i, 0)], -10 ** 9)
    return t - last <= n_ref


def count_in(x: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    """How many of sorted x lie in [lo, hi]."""
    return np.searchsorted(x, hi, side="right") - np.searchsorted(x, lo, side="left")


def rand_times(rng, t, block_lo, block_hi, fire, n_ref):
    """(strike index, time): N_RAND draws per strike inside its block, kept where the point is free."""
    k = np.repeat(np.arange(t.size), N_RAND)
    r = rng.integers(block_lo[k], block_hi[k])
    ok = ~resting(fire, r, n_ref)
    return k[ok], r[ok]


def point_rows(rng, strikes, poked_strike, fire, own, n_ref, win, blocks, calm_at):
    """One point. strikes: sorted arrival steps; fire: all its firings; own: its unpoked firings.
    Returns per-strike records and per-pair records (dicts of arrays). Random-time means are per strike."""
    T = blocks[-1][1]
    keep = (strikes >= win) & (strikes < T - 3 * (n_ref + 1))
    gap_prev = np.diff(strikes, prepend=-10 ** 9)
    gap_next = np.diff(strikes, append=10 ** 9)
    blk = np.array(blocks)
    b = np.searchsorted(blk[:, 1], strikes, side="right").clip(0, len(blk) - 1)
    lo, hi = np.maximum(blk[b, 0], win), np.minimum(blk[b, 1], T - 3 * (n_ref + 1))
    rest = resting(fire, strikes, n_ref)

    def score(t, length):
        return (count_in(own, t, t + length) > 0).astype(float)

    def base(sel, length_of):
        k, r = rand_times(rng, strikes[sel], lo[sel], hi[sel], fire, n_ref)
        m = np.maximum(np.bincount(k, minlength=sel.sum()), 1)
        have = np.bincount(k, minlength=sel.sum()) > 0
        f = lambda v: np.where(have, np.bincount(k, weights=v, minlength=sel.sum()) / m, np.nan)  # noqa: E731
        ln = length_of[k] if np.ndim(length_of) else length_of
        return (f(score(r, ln)), f(count_in(own, r, r + n_ref).astype(float)),
                f(count_in(own, r, r + 3 * (n_ref + 1) - 1).astype(float)))

    s = {"t": strikes[keep], "rest": rest[keep], "poked": poked_strike[keep],
         "lone": ((gap_prev > ALONE) & (gap_next > ALONE))[keep], "calm": calm_at[keep],
         "hit": score(strikes, REACT)[keep], "n1": count_in(own, strikes, strikes + n_ref)[keep].astype(float),
         "n3": count_in(own, strikes, strikes + 3 * (n_ref + 1) - 1)[keep].astype(float)}
    for nm in ("b_hit", "b1", "b3"):
        s[nm] = np.full(keep.sum(), np.nan)
    fr = keep & ~rest
    if fr.any() and lo[fr].size:
        s_fr = ~s["rest"]
        s["b_hit"][s_fr], s["b1"][s_fr], s["b3"][s_fr] = base(fr, REACT)
    nxt = np.append(strikes[1:], 10 ** 9)
    nxt2 = np.append(gap_next[1:], 10 ** 9)
    first = keep & ~rest & (gap_next <= PAIR) & (gap_prev > ALONE) & (nxt2 > ALONE)
    p = {"t": strikes[first], "hit": np.zeros(0), "b_hit": np.zeros(0)}
    if first.any():
        ln = (nxt - strikes)[first] + REACT
        p["hit"], p["b_hit"] = score(strikes[first], ln), base(first, ln)[0]
    return s, p


def food_blocks(side: np.ndarray, win: int) -> list[tuple[int, int]]:
    """Runs of windows with the same food side, at most 10 long, as step ranges."""
    edge, out = 0, []
    for w in range(1, side.size + 1):
        if w == side.size or side[w] != side[edge] or w - edge == 10:
            out.append((edge * win, w * win))
            edge = w
    return out


def calm_level(src_steps: list[np.ndarray], t: np.ndarray, keep: float, up: float) -> np.ndarray:
    """The point's calming level at steps t, from the arrival steps of calming effects."""
    if not src_steps:
        return np.zeros(t.size)
    a = np.sort(np.concatenate(src_steps))
    lev, h, last = np.zeros(a.size), 0.0, 0
    for i, x in enumerate(a):
        h = h * keep ** (x - last) + up
        last = x
        lev[i] = h
    i = np.searchsorted(a, t, side="right") - 1
    return np.where(i >= 0, lev[np.maximum(i, 0)] * keep ** (t - a[np.maximum(i, 0)]).clip(0), 0.0)


def analyse(seed: int, this: Path, probe: Path, rng) -> dict:
    cfg = json.loads((this / f"layout{seed}" / "config.json").read_text())
    with np.load(this / f"layout{seed}" / "events.npz") as z:
        point, step, poked, side = z["point"], z["step"].astype(np.int64), z["poked"].astype(bool), z["side"]
        edges, cal = z["edges"], z["calming"]
    with np.load(probe / f"layout{seed}" / "sum_x1" / "result.npz") as z:
        raw = {k: z[k] for k in ("nose_L", "nose_R", "muscle_L", "muscle_R", "region_id", "threads")}
    lay = Q.layers_raw(raw)
    hop1 = np.setdiff1d(np.flatnonzero(lay == 1), np.concatenate([raw["muscle_L"], raw["muscle_R"]]))
    order = np.lexsort((step, point))
    cut = np.searchsorted(point[order], np.arange(lay.size + 1))
    tr = lambda p: order[cut[p]:cut[p + 1]]  # noqa: E731
    blocks = food_blocks(side, cfg["window_steps"])
    S, P = [], []
    for p in hop1:
        src = edges[(edges[:, 1] == p) & (lay[edges[:, 0]] == 0)]
        if not len(src):
            continue
        a = np.concatenate([step[tr(s)] + d for s, _, d in src])
        k = np.concatenate([poked[tr(s)] for s, _, d in src])
        o = np.argsort(a, kind="stable")
        a, k = a[o], k[o]
        lev = calm_level([step[tr(s)] + d for s, _, d in cal[cal[:, 1] == p]], a, cfg["calm_keep"], cfg["calm_raise"])
        f = tr(p)
        s_, p_ = point_rows(rng, a, k, step[f], step[f][~poked[f]], cfg["n_ref"], cfg["window_steps"], blocks, lev)
        s_["p"], p_["p"] = np.full(s_["t"].size, p), np.full(p_["t"].size, p)
        S.append(s_)
        P.append(p_)
    cat = lambda R: {k: np.concatenate([r[k] for r in R]) for k in R[0]}  # noqa: E731
    S, P = cat(S), cat(P)
    S["w"], P["w"] = S["t"] // cfg["window_steps"], P["t"] // cfg["window_steps"]
    return {"S": S, "P": P, "n_w": side.size}


def measures(S: dict, P: dict, ws: np.ndarray, wp: np.ndarray) -> dict:
    """All numbers of one layout; ws, wp = bootstrap weights per strike / pair."""
    def mean(v, m):
        m = m & np.isfinite(v)
        d = ws[m].sum()
        return float((ws[m] * v[m]).sum() / d) if d > 0 else np.nan

    out, every = {}, np.ones(S["t"].size, bool)
    for nm, m in (("all", every), ("poked", S["poked"])):
        fr = m & ~S["rest"]
        out[f"{nm}: share on resting point"] = mean(S["rest"].astype(float), m)
        for tag, sel in (("free", fr), ("free lone", fr & S["lone"]), ("free calmed", fr & (S["calm"] >= CALMED)),
                         ("free not calmed", fr & (S["calm"] < CALMED))):
            hit, b = mean(S["hit"], sel), mean(S["b_hit"], sel)
            n1, n3 = mean(S["n1"] - S["b1"], sel), mean(S["n3"] - S["b3"], sel)
            out |= {f"{nm}: {tag}, fires": hit, f"{nm}: {tag}, random": b, f"{nm}: {tag}, extra": hit - b,
                    f"{nm}: {tag}, added over 1 rest": n1, f"{nm}: {tag}, added over 3 rests": n3}
        out[f"{nm}: share of free strikes calmed"] = mean((S["calm"] >= CALMED).astype(float), fr)
        r, x, a = (out[f"{nm}: share on resting point"], out[f"{nm}: free, extra"], out[f"{nm}: free, added over 1 rest"])
        out |= {f"{nm}: SHARE lost to rest": r, f"{nm}: SHARE free, no extra firing": (1 - r) * (1 - x),
                f"{nm}: SHARE moved only": (1 - r) * (x - a), f"{nm}: SHARE really added": (1 - r) * a}
    # pairs against lone strikes at the same points, weighted to the pairs' points
    num = lone = den = 0.0
    sel = ~S["rest"] & S["lone"] & np.isfinite(S["b_hit"])
    okp = np.isfinite(P["b_hit"])
    for p in np.unique(P["p"][okp]):
        a, b = okp & (P["p"] == p), sel & (S["p"] == p)
        wa, wb = wp[a].sum(), ws[b].sum()
        if wa > 0 and wb > 0:
            num += (wp[a] * (P["hit"] - P["b_hit"])[a]).sum()
            lone += wa * (ws[b] * (S["hit"] - S["b_hit"])[b]).sum() / wb
            den += wa
    out |= {"pair extra": num / den if den else np.nan, "lone extra at pair points": lone / den if den else np.nan}
    out["pair - 2 x lone"] = out["pair extra"] - 2 * out["lone extra at pair points"]
    return out


def report(this: Path, probe: Path) -> dict:
    rng = np.random.default_rng(SEED)
    per, boot, n = [], [], []
    for s in D.LAYOUTS:
        a = analyse(s, this, probe, rng)
        S, P = a["S"], a["P"]
        per.append(measures(S, P, np.ones(S["t"].size), np.ones(P["t"].size)))
        n.append({"strikes": int(S["t"].size), "poked": int(S["poked"].sum()), "pairs": int(P["t"].size),
                  "free lone": int((~S["rest"] & S["lone"]).sum())})
        bb = []
        for _ in range(N_BOOT):
            w = np.bincount(rng.integers(1, a["n_w"], a["n_w"] - 1), minlength=a["n_w"]).astype(float)
            bb.append(measures(S, P, w[S["w"]], w[P["w"]]))
        boot.append(bb)
    res = {}
    for k in per[0]:
        v = [x[k] for x in per]
        se = float(np.sqrt(sum(np.nanvar([b[k] for b in bb], ddof=1) for bb in boot)) / 3)
        res[k] = {"mean": float(np.mean(v)), "se": se, "z": float(np.mean(v) / se) if se > 0 else None,
                  "per_layout": [round(x, 4) for x in v]}
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps({"label": LABEL, "n": n, "results": res}, indent=1))
    print(json.dumps(n))
    for k, v in res.items():
        print(f"{k:44s} {v['mean']:+.4f}  se {v['se']:.4f}  {v['per_layout']}")
    return res


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(Path(sys.argv[2]))
    else:
        report(Path(sys.argv[2]), Path(sys.argv[3]))
