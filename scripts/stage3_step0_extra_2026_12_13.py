# Stage 3: in development, no results claimed.
"""Step 0, extra checks chosen AFTER seeing the declared result (13 Dec 2026). Saved firing times only.

A. Pairs again, with both strikes from poked nose firings (world timing), and added over a rest period.
B. Placebo: the arrival steps of poked strikes moved to a nose point on the same side that has no thread
   to the 1-hop point. Any "extra" here is bias or an indirect route, not the strike.
C. Where do the added firings go? Per 1-hop point, food near minus food far, per window: own firings,
   nose strikes in, crowd strikes in (all other neighbours), calming effects in from the nose and from
   the rest; split by whether a calming nose point reaches it.

  python scripts/stage3_step0_extra_2026_12_13.py <step 0 run folder> <dim probe run folder>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
import stage3_step0_2026_12_13 as Z  # noqa: E402


def load(seed, this, probe):
    cfg = json.loads((this / f"layout{seed}" / "config.json").read_text())
    with np.load(this / f"layout{seed}" / "events.npz") as z:
        ev = {k: z[k] for k in z.files}
    ev["step"], ev["poked"] = ev["step"].astype(np.int64), ev["poked"].astype(bool)
    with np.load(probe / f"layout{seed}" / "sum_x1" / "result.npz") as z:
        raw = {k: z[k] for k in ("nose_L", "nose_R", "muscle_L", "muscle_R", "region_id", "threads", "x")}
    lay = Z.Q.layers_raw(raw)
    hop1 = np.setdiff1d(np.flatnonzero(lay == 1), np.concatenate([raw["muscle_L"], raw["muscle_R"]]))
    order = np.lexsort((ev["step"], ev["point"]))
    cut = np.searchsorted(ev["point"][order], np.arange(lay.size + 1))
    return cfg, ev, raw, lay, hop1, [order[cut[p]:cut[p + 1]] for p in range(lay.size)]


def ab(seed, this, probe, rng):
    cfg, ev, raw, lay, hop1, tr = load(seed, this, probe)
    blocks = Z.food_blocks(ev["side"], cfg["window_steps"])
    n_ref, W = cfg["n_ref"], cfg["window_steps"]
    T = blocks[-1][1] - 3 * (n_ref + 1)
    senders = set(ev["edges"][:, 0].tolist())
    real, plac, rows = [], [], {"pair": [], "lone": []}
    for p in hop1:
        src = ev["edges"][(ev["edges"][:, 1] == p) & (lay[ev["edges"][:, 0]] == 0)]
        if not len(src):
            continue
        f, own = ev["step"][tr[p]], ev["step"][tr[p]][~ev["poked"][tr[p]]]
        linked = set(src[:, 0].tolist())
        sd = raw["nose_R"] if any(s in raw["nose_R"] for s in linked) else raw["nose_L"]
        threads_to = set(raw["threads"][(raw["threads"] == p).any(1)].ravel().tolist())
        others = [q for q in sd if q in senders and q not in threads_to]
        for kind, ss in (("real", [(s, d) for s, _, d in src]), ("plac", [(q, int(np.median(src[:, 2]))) for q in others])):
            for s, d in ss:
                i = tr[s][ev["poked"][tr[s]]]
                a = ev["step"][i] + d
                a = a[(a >= W) & (a < T)]
                z, _ = Z.point_rows(rng, a, np.ones(a.size, bool), f, own, n_ref, W, blocks, np.zeros(a.size))
                z["p"] = np.full(z["t"].size, p)
                (real if kind == "real" else plac).append(z)
        # pairs: both strikes poked, nothing else from the nose within 30 steps
        a = np.concatenate([ev["step"][tr[s]] + d for s, _, d in src])
        k = np.concatenate([ev["poked"][tr[s]] for s, _, d in src])
        o = np.argsort(a, kind="stable")
        a, k = a[o], k[o]
        if a.size < 4:
            continue
        gp, gn = np.diff(a, prepend=-10 ** 9), np.diff(a, append=10 ** 9)
        free = ~Z.resting(f, a, n_ref) & (a >= W) & (a < T)
        nk, n2, nx = np.append(k[1:], False), np.append(gn[1:], 10 ** 9), np.append(a[1:], 0)
        blk = np.array(blocks)
        for tag, m in (("pair", free & k & nk & (gn <= Z.PAIR) & (gp > Z.ALONE) & (n2 > Z.ALONE)),
                       ("lone", free & k & (gp > Z.ALONE) & (gn > Z.ALONE))):
            t = a[m]
            ln = (nx - a)[m] + Z.REACT if tag == "pair" else np.full(t.size, Z.REACT)
            b = np.searchsorted(blk[:, 1], t, side="right")
            kk, r = Z.rand_times(rng, t, np.maximum(blk[b, 0], W), np.minimum(blk[b, 1], T), f, n_ref)
            c = np.maximum(np.bincount(kk, minlength=t.size), 1)
            h = (Z.count_in(own, t, t + ln) > 0).astype(float)
            hb = np.bincount(kk, weights=(Z.count_in(own, r, r + ln[kk]) > 0).astype(float), minlength=t.size) / c
            n1 = Z.count_in(own, t, t + n_ref).astype(float)
            nb = np.bincount(kk, weights=Z.count_in(own, r, r + n_ref).astype(float), minlength=t.size) / c
            rows[tag].append(np.c_[np.full(t.size, p), t // W, h - hb, n1 - nb])
    out = {}
    for nm, R in (("real", real), ("placebo", plac)):
        c = {k: np.concatenate([r[k] for r in R]) for k in ("rest", "hit", "b_hit", "n1", "b1", "n3", "b3")}
        fr = ~c["rest"]
        out[nm] = {"n": int(fr.size), "rest": float(c["rest"].mean()), "extra": float(np.nanmean((c["hit"] - c["b_hit"])[fr])),
                   "added 1 rest": float(np.nanmean((c["n1"] - c["b1"])[fr])), "added 3 rests": float(np.nanmean((c["n3"] - c["b3"])[fr]))}
    pr, lo = np.concatenate(rows["pair"]), np.concatenate(rows["lone"])

    def pairs(w):
        tot = np.zeros(4)
        den = 0.0
        for p in np.unique(pr[:, 0]):
            a, b = pr[pr[:, 0] == p], lo[lo[:, 0] == p]
            wa, wb = w[a[:, 1].astype(int)], w[b[:, 1].astype(int)]
            if wa.sum() > 0 and wb.sum() > 0:
                tot += np.r_[(wa[:, None] * a[:, 2:]).sum(0), wa.sum() * (wb[:, None] * b[:, 2:]).sum(0) / wb.sum()]
                den += wa.sum()
        return tot / den
    nw = ev["side"].size
    v = pairs(np.ones(nw))
    bs = np.array([pairs(np.bincount(rng.integers(1, nw, nw - 1), minlength=nw).astype(float)) for _ in range(300)])
    dif = lambda q: np.array([q[..., 0] - 2 * q[..., 2], q[..., 1] - 2 * q[..., 3]])  # noqa: E731
    out["poked pairs"] = {"n": int(len(pr)), "pair extra": v[0], "lone extra": v[2], "pair added": v[1], "lone added": v[3],
                          "extra: pair - 2 lone": dif(v)[0], "se": dif(bs)[0].std(ddof=1),
                          "added: pair - 2 lone": dif(v)[1], "se added": dif(bs)[1].std(ddof=1)}
    return out


def c(seed, this, probe):
    cfg, ev, raw, lay, hop1, tr = load(seed, this, probe)
    W, side = cfg["window_steps"], ev["side"].astype(int)
    nw, n = side.size, lay.size
    cnt = np.zeros((nw, n))
    np.add.at(cnt, (ev["step"] // W, ev["point"]), 1.0)
    nose = lay == 0
    ed, cal = ev["edges"], ev["calming"]
    M = {"own firings": cnt[:, hop1]}
    for nm, tab, sel in (("nose strikes in", ed, nose), ("crowd strikes in", ed, ~nose),
                         ("calming in, nose", cal, nose), ("calming in, others", cal, ~nose)):
        A = np.zeros((n, n), np.float32)
        t = tab[sel[tab[:, 0]]]
        np.add.at(A, (t[:, 0], t[:, 1]), 1.0)
        M[nm] = cnt @ A[:, hop1]
    calmed = np.isin(hop1, cal[nose[cal[:, 0]], 1])
    struck = np.isin(hop1, ed[nose[ed[:, 0]], 1])
    sgn = np.sign(raw["x"][hop1]).astype(int)
    out = {}
    for g, m in (("struck, not calmed by nose", struck & ~calmed), ("struck and calmed by nose", struck & calmed),
                 ("only calmed by nose", ~struck & calmed), ("all 1-hop", struck | calmed)):
        idx = np.flatnonzero(m)
        out[g] = {"points": int(idx.size)} | {
            nm: {"far": float(np.mean([v[side == -sgn[i], i].mean() for i in idx])),
                 "near - far": float(np.mean([v[side == sgn[i], i].mean() - v[side == -sgn[i], i].mean() for i in idx]))}
            for nm, v in M.items()} if idx.size else {"points": 0}
    return out


if __name__ == "__main__":
    this, probe = Path(sys.argv[1]), Path(sys.argv[2])
    rng = np.random.default_rng(Z.SEED + 1)
    res = {s: {"AB": ab(s, this, probe, rng), "C": c(s, this, probe)} for s in Z.D.LAYOUTS}
    (Z.REPORT / "extra.json").write_text(json.dumps(res, indent=1, default=float))
    for s, r in res.items():
        print(s)
        for k, v in r["AB"].items():
            print("  ", k, {a: round(float(b), 4) for a, b in v.items()})
        for g, v in r["C"].items():
            print("  ", g, v["points"], {a: (round(b["far"], 1), round(b["near - far"], 2)) for a, b in v.items() if a != "points"})
