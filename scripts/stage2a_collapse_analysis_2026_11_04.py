"""Stage 2a, 4 Nov 2026: analysis of ``stage2a_collapse_2026_11_04.py``. DEV ONLY; report-only.

1. **Density map** of the seed-0 layouts (2,000 and 5,000 points):
   - points nearby: the points within 2 d_nn, against random scattering;
   - threads per point;
   - **reach**: how many other points one lone firing can fire by itself at G = 2.0. It
     uses the 29 Oct single-strike records (796 of the 2,000 points, every other point
     passive), with the layout thresholds and with A6's thresholds at stop 4.
2. **Collapse:** what the hum does in the bins before it goes out (level, how many points
   fire, how spread out they are, what kind of points, thresholds, B2 resource, energy),
   against holding tails.
3. **Near-death dips:** stretches where the hum drops below 30% of its level; recovered or
   not; what kind of points carry the hum at its lowest.
4. **Flattening:** per-point firing against density with A6's thresholds, the layout
   thresholds and uniform thresholds (same mean, same state, same pokes).

Writes reports/stage2a_collapse_2026-11-04_summary.json and figures in
reports/figures_2026-11-04/.

Usage: python scripts/stage2a_collapse_analysis_2026_11_04.py
"""

from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import spearmanr

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
warnings.filterwarnings("ignore")

import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_collapse_2026_11_04 as cz  # noqa: E402
from sage import provenance, snapshot  # noqa: E402

SUMMARY = REPO / "reports" / "stage2a_collapse_2026-11-04_summary.json"
FIGS = REPO / "reports" / "figures_2026-11-04"
G = cz.G
DIP_LOW, DIP_BACK = 0.30, 0.70  # a dip: below 30% of the tail's own level; recovered: back above 70%
BEFORE = 300  # bins looked at before a collapse


def r3(x):
    return None if x is None else round(float(x), 3)


# ---------------------------------------------------------------- 1. density map

def layout(n0: int) -> dict:
    """Per-point layout measures for the seed-0 layout at n0 points, and A6's stop-4 thresholds."""
    engine = cz.make_engine(n0, 0.40)
    snapshot.load_snapshot(cz.stop4(n0), engine)
    g = engine.geom
    pts = g.points
    tree = cKDTree(pts)
    r = 2.0 * g.d_nn
    near = np.array([len(x) - 1 for x in tree.query_ball_point(pts, r)])
    radius = np.linalg.norm(pts, axis=1)
    deg = g.degrees()
    q = (r ** 3)  # share of the unit ball's volume inside radius r
    expected_interior = (n0 - 1) * q
    interior = radius < 1.0 - r
    # random scattering: counts in a fixed ball ~ Binomial(n0 - 1, q)
    random_cv = np.sqrt((1 - q) / expected_interior)
    adj = g.adjacency()
    two_hop = np.array([len(set(adj[i]).union(*[adj[j] for j in adj[i]]) - {i}) for i in range(n0)])
    return {"engine": engine, "near": near, "radius": radius, "degree": deg, "two_hop": two_hop,
            "interior": interior, "expected_near_interior": expected_interior, "random_cv": random_cv,
            "theta_layout": engine.point_theta.copy(), "theta_a6": engine.theta_now.copy(),
            "rate_a6": engine.homeo_rate.copy(), "region": g.region_id, "region_names": g.region_names,
            "points": pts, "threads": g.threads, "d_nn": g.d_nn, "r_near": r}


def reach_counts(lay: dict) -> dict | None:
    """Reach of the 2,000-point sources: points one lone firing fires by itself."""
    path = bb.OUT / "reach_records.npz"
    if lay["near"].size != bb.N0 or not path.is_file():
        return None
    d = np.load(path)
    src, ip, tg, va = d["sources"], d["indptr"], d["target"], d["value"]
    best = []  # per source: (targets, largest u / A)
    for i in range(src.size):
        t, v = tg[ip[i]:ip[i + 1]], va[ip[i]:ip[i + 1]]
        m = np.zeros(bb.N0)
        np.maximum.at(m, t, v)
        best.append(m)
    best = np.array(best)
    best[np.arange(src.size), src] = 0.0  # a point does not count itself
    lay["best"] = best
    idx = np.full(bb.N0, -1)
    idx[src] = np.arange(src.size)
    lay["src_index"] = idx
    out = {"sources": src}
    for key in ("theta_layout", "theta_a6"):
        out[key] = (G * best > lay[key][None, :]).sum(axis=1)
    out["theta_layout_rescaled"] = (G * best > (lay["theta_layout"] * lay["theta_a6"].mean()
                                                / lay["theta_layout"].mean())[None, :]).sum(axis=1)
    return out


def describe(x) -> dict:
    x = np.asarray(x, float)
    return {"mean": r3(x.mean()), "cv": r3(x.std() / x.mean()) if x.mean() else None,
            "p05": r3(np.percentile(x, 5)), "p50": r3(np.median(x)), "p95": r3(np.percentile(x, 95)),
            "min": r3(x.min()), "max": r3(x.max())}


def density_map(lay: dict, reach: dict | None) -> dict:
    n0 = lay["near"].size
    near, interior = lay["near"], lay["interior"]
    reg = lay["region"]
    names = lay["region_names"]
    shell = lay["radius"] > 1.0 - lay["r_near"]
    out = {
        "points": n0, "d_nn": r3(lay["d_nn"]), "near_radius": r3(lay["r_near"]),
        "points_nearby": describe(near),
        "points_nearby_interior": describe(near[interior]),
        "points_nearby_expected_interior_random": r3(lay["expected_near_interior"]),
        "points_nearby_interior_cv_if_random": r3(lay["random_cv"]),
        "points_nearby_edge_shell_mean": r3(near[shell].mean()), "edge_shell_share": r3(shell.mean()),
        "threads_per_point": describe(lay["degree"]),
        "threads_per_point_counts": {int(k): int(v) for k, v in
                                     zip(*np.unique(lay["degree"], return_counts=True))},
        "points_within_two_threads": describe(lay["two_hop"]),
        "densest_10pct_vs_sparsest_10pct_nearby": r3(np.percentile(near, 90) / max(np.percentile(near, 10), 1)),
        "spearman_nearby_vs_threads": r3(spearmanr(near, lay["degree"])[0]),
        "regions": {names[i]: {"points": int((reg == i).sum()),
                               "points_nearby_mean": r3(near[reg == i].mean()),
                               "threads_per_point_mean": r3(lay["degree"][reg == i].mean())}
                    for i in range(len(names))},
    }
    if reach is not None:
        s = reach["sources"]
        out["reach"] = {
            "sources": int(s.size),
            "with_layout_thresholds": describe(reach["theta_layout"]),
            "with_layout_thresholds_rescaled_to_a6_mean": describe(reach["theta_layout_rescaled"]),
            "with_a6_thresholds_stop4": describe(reach["theta_a6"]),
            "share_reaching_none": {k: r3((reach[k] == 0).mean())
                                    for k in ("theta_layout", "theta_layout_rescaled", "theta_a6")},
            "spearman_reach_vs_threads": {k: r3(spearmanr(reach[k], lay["degree"][s])[0])
                                          for k in ("theta_layout", "theta_a6")},
            "spearman_reach_vs_nearby": {k: r3(spearmanr(reach[k], near[s])[0])
                                         for k in ("theta_layout", "theta_a6")},
        }
    out["a6_thresholds_vs_layout"] = {
        "theta_a6_over_layout": describe(lay["theta_a6"] / lay["theta_layout"]),
        "spearman_theta_a6_vs_threads": r3(spearmanr(lay["theta_a6"], lay["degree"])[0]),
        "spearman_theta_a6_vs_nearby": r3(spearmanr(lay["theta_a6"], near)[0]),
        "spearman_theta_a6_vs_layout_theta": r3(spearmanr(lay["theta_a6"], lay["theta_layout"])[0]),
        "share_at_floor_or_ceiling": None,
    }
    return out


def density_figure(lays: dict, reach: dict | None) -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIGS.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(1, 3, figsize=(15, 5), facecolor="#111")
    lay = lays[2000]
    pts = lay["points"]
    slab = np.abs(pts[:, 1]) < 0.15  # a slice through the middle of the ball
    for a, (vals, title) in zip(ax, ((lay["near"], "points nearby (2 d_nn)"),
                                      (lay["degree"], "threads per point"),
                                      (lay["theta_a6"] / lay["theta_layout"], "A6 threshold / layout threshold"))):
        sc = a.scatter(pts[slab, 0], pts[slab, 2], c=vals[slab], s=14, cmap="inferno")
        a.set_title(f"2,000 points, middle slice: {title}", color="w", fontsize=9)
        a.set_aspect("equal"); a.set_facecolor("#111"); a.tick_params(colors="w")
        fig.colorbar(sc, ax=a, fraction=0.046)
    path = FIGS / "density_map_N2000.png"
    fig.savefig(path, dpi=110, bbox_inches="tight"); plt.close(fig)
    return str(path.relative_to(REPO))


# ---------------------------------------------------------------- 2-3. collapse and dips

def load_tail(path: Path) -> dict:
    d = np.load(path)
    return {k: d[k] for k in d.files}


def windows(tail: dict, lay: dict, w: int = 10) -> dict:
    """Per w-bin window: firings, distinct points, and what kind of points fire."""
    p, b = tail["points"].astype(np.int64), tail["bins"].astype(np.int64)
    nb = tail["activity"].size
    k = nb // w
    win = b // w
    n = lay["near"].size
    th = tail["threads"] if "threads" in tail else lay["threads"]
    out = {key: np.full(k, np.nan) for key in ("events", "distinct", "degree", "near", "radius", "spread",
                                               "theta_ratio", "tire_own", "edge_share", "reach",
                                               "reach_all")}
    best = lay.get("best") if n == bb.N0 else None
    out["events"] = np.bincount(win, minlength=k)[:k].astype(float)
    every = int(tail["every"])
    # mean B2 resource of each point's threads, at each record
    tire = tail["tire_r"]
    per_pt = np.zeros((tire.shape[0], n))
    np.add.at(per_pt.T, th[:, 0], tire.T); np.add.at(per_pt.T, th[:, 1], tire.T)
    per_pt /= lay["degree"][None, :]
    out["tire_all"] = per_pt.mean(axis=1)[(np.arange(k) * w) // every]
    out["theta_all_ratio"] = (tail["theta"] / lay["theta_layout"][None, :]).mean(axis=1)[(np.arange(k) * w) // every]
    out["energy"] = tail["energy"][(np.arange(k) * w) // every]
    order = np.argsort(win, kind="stable")
    edges = np.searchsorted(win[order], np.arange(k + 1))
    shell = lay["radius"] > 1.0 - lay["r_near"]
    for i in range(k):
        q = p[order[edges[i]:edges[i + 1]]]
        if q.size == 0:
            out["distinct"][i] = 0
            continue
        out["distinct"][i] = np.unique(q).size
        out["degree"][i] = lay["degree"][q].mean()
        out["near"][i] = lay["near"][q].mean()
        out["radius"][i] = lay["radius"][q].mean()
        xyz = lay["points"][q]
        out["spread"][i] = np.sqrt(((xyz - xyz.mean(axis=0)) ** 2).sum(axis=1).mean())
        rec = (i * w) // every
        out["theta_ratio"][i] = (tail["theta"][rec, q] / lay["theta_layout"][q]).mean()
        out["tire_own"][i] = per_pt[rec, q].mean()
        out["edge_share"][i] = shell[q].mean()
        if best is not None:
            reach = (G * best > tail["theta"][rec][None, :]).sum(axis=1)  # every source, at this moment
            si = lay["src_index"][q]
            si = si[si >= 0]
            out["reach_all"][i] = reach.mean()
            if si.size:
                out["reach"][i] = reach[si].mean()
    return out


def network_means(lay: dict) -> dict:
    xyz = lay["points"]
    return {"degree": r3(lay["degree"].mean()), "near": r3(lay["near"].mean()),
            "radius": r3(lay["radius"].mean()),
            "spread": r3(np.sqrt(((xyz - xyz.mean(axis=0)) ** 2).sum(axis=1).mean())),
            "edge_share": r3((lay["radius"] > 1.0 - lay["r_near"]).mean())}


def roll(x: np.ndarray, width: int) -> tuple[np.ndarray, np.ndarray]:
    """Rolling coefficient of variation and lag-1 autocorrelation of per-bin activity."""
    cv, ac = [], []
    for s in range(0, x.size - width + 1, width // 2):
        y = x[s:s + width].astype(float)
        cv.append(y.std() / y.mean() if y.mean() > 0 else np.nan)
        ac.append(np.corrcoef(y[:-1], y[1:])[0, 1] if y.std() > 0 else np.nan)
    return np.array(cv), np.array(ac)


def dips(win: dict, onset: int | None, w: int = 10) -> list[dict]:
    """Stretches where the window count is below DIP_LOW x the tail's level (its median over
    windows 5-30, the first 300 bins after the start effects), and how each ended."""
    ev = win["events"]
    level = float(np.median(ev[5:30]))
    low = ev < DIP_LOW * level
    out = []
    i = 0
    while i < ev.size:
        if not low[i]:
            i += 1
            continue
        j = i
        while j < ev.size and ev[j] < DIP_BACK * level:
            j += 1
        seg = slice(i, j)
        deepest = i + int(np.argmin(ev[seg]))
        recovered = j < ev.size
        out.append({"start_bin": i * w, "end_bin": j * w, "recovered": bool(recovered),
                    "deepest_bin": deepest * w, "deepest_events": float(ev[deepest]),
                    "deepest_share_of_level": r3(ev[deepest] / level),
                    "level": r3(level),
                    **{f"deepest_{k}": r3(win[k][deepest]) for k in ("distinct", "degree", "near",
                                                                     "radius", "spread", "edge_share",
                                                                     "theta_ratio", "tire_own", "reach",
                                                                     "reach_all")}})
        i = j
    return out


# ---------------------------------------------------------------- 4. flattening

def flattening(lay: dict, n0: int) -> dict | None:
    out = {}
    for mode in cz.FLAT_MODES:
        f = cz.flat_out(n0, mode)
        if not f.is_file():
            return None
        d = np.load(f)
        c = d["per_point"].astype(float)
        dense = lay["degree"] >= np.percentile(lay["degree"], 90)
        sparse = lay["degree"] <= np.percentile(lay["degree"], 10)
        crowd = lay["near"] >= np.percentile(lay["near"], 90)
        lonely = lay["near"] <= np.percentile(lay["near"], 10)
        out[mode] = {
            "firings_per_bin": r3(d["activity"].mean()),
            "per_point_cv": r3(c.std() / c.mean()),
            "random_firing_cv": r3(1 / np.sqrt(c.mean())),
            "silent_points": int((c == 0).sum()),
            "most_threads_10pct_over_fewest_10pct": r3(c[dense].mean() / max(c[sparse].mean(), 1e-9)),
            "most_crowded_10pct_over_least_10pct": r3(c[crowd].mean() / max(c[lonely].mean(), 1e-9)),
            "spearman_rate_vs_threads": r3(spearmanr(c, lay["degree"])[0]),
            "spearman_rate_vs_nearby": r3(spearmanr(c, lay["near"])[0]),
            "region_max_over_min": r3(max(c[lay["region"] == i].mean() for i in range(len(lay["region_names"])))
                                      / min(c[lay["region"] == i].mean() for i in range(len(lay["region_names"])))),
        }
    return out


# ---------------------------------------------------------------- main

def tails_part(lays: dict) -> dict:
    res = {"collapses": [], "holds": [], "dips": [], "early_warning": {}}
    cv_hold, ac_hold, cv_pre, ac_pre = [], [], [], []
    for n0, target, name in cz.TAILS:
        path = cz.tail_out(n0, target, name)
        if not path.is_file():
            continue
        t = load_tail(path)
        lay = lays[n0]
        win = windows(t, lay)
        onset = None if int(t["onset"]) < 0 else int(t["onset"])
        tag = {"n0": n0, "target": target, "tail": name, "class": str(t["cls"]), "onset": onset}
        for dp in dips(win, onset):
            res["dips"].append({**tag, **dp})
        act = t["activity"]
        cv, ac = roll(act, 100)
        if onset is None:
            cv_hold.extend(cv); ac_hold.extend(ac)
            res["holds"].append({**tag, "level": r3(np.median(win["events"][5:30]))})
            continue
        # windows before the collapse, as counted back from the network-quiet onset
        k = onset // 10
        lo = max(0, k - BEFORE // 10)
        seg = {key: [r3(v) for v in win[key][lo:k + 2]] for key in
               ("events", "distinct", "degree", "near", "radius", "spread", "edge_share",
                "theta_ratio", "tire_own", "tire_all", "energy", "reach", "reach_all")}
        pre = act[max(0, onset - BEFORE):onset]
        c2, a2 = roll(np.concatenate([act[:0], pre]), 100) if pre.size >= 100 else (np.array([]), np.array([]))
        cv_pre.extend(c2); ac_pre.extend(a2)
        after = act[onset:]
        last = last_firings(t, lay)
        res["collapses"].append({**tag, "first_window_shown_bin": lo * 10, "windows": seg,
                                 "firings_after_onset": int(after.sum()),
                                 "points_firing_after_onset": int(np.unique(t["points"][t["bins"] >= onset]).size),
                                 "firings_in_last_500_bins": int(act[-500:].sum()),
                                 "last_10_firings_before_quiet": last,
                                 "level": r3(np.median(win["events"][5:30]))})
    res["troughs"] = {}
    for n0 in lays:
        rows = []
        for nn, target, name in cz.TAILS:
            path = cz.tail_out(nn, target, name)
            if nn == n0 and path.is_file():
                rows += [{**r, "target": target, "tail": name} for r in troughs(load_tail(path), lays[n0])]
        res["troughs"][str(n0)] = trough_summary(rows, network_means(lays[n0]))
        res["troughs"][str(n0)]["rows"] = rows
        res["troughs"][str(n0)]["note"] = (
            "Use the depth counts only. The 'died' labels here mark the first trough at the network-quiet "
            "onset, but some hums relit after it; whether a deep trough relit is in near_death.")
    res["near_death"] = {}
    for n0 in lays:
        rows = []
        for nn, target, name in cz.TAILS:
            path = cz.tail_out(nn, target, name)
            if nn == n0 and path.is_file():
                rows += [{**r, "target": target, "tail": name} for r in near_deaths(load_tail(path), lays[n0])]
        res["near_death"][str(n0)] = {**near_death_summary(rows, lays[n0]), "rows": rows}
    res["early_warning"] = {
        "rolling_100bin_cv_holds": describe(np.array(cv_hold)[~np.isnan(cv_hold)]) if cv_hold else None,
        "rolling_100bin_cv_300_bins_before_collapse": describe(np.array(cv_pre)[~np.isnan(cv_pre)]) if cv_pre else None,
        "lag1_autocorr_holds": describe(np.array(ac_hold)[~np.isnan(ac_hold)]) if ac_hold else None,
        "lag1_autocorr_300_bins_before_collapse": describe(np.array(ac_pre)[~np.isnan(ac_pre)]) if ac_pre else None}
    return res


def main() -> None:
    lays = {n0: layout(n0) for n0 in (bb.N0, 5000)}
    reach = reach_counts(lays[bb.N0])
    out = {"what": "Stage 2a, 4 Nov 2026: late hum collapse and the dense-spot idea (DEV ONLY; report-only)",
           "commit": provenance.git_info(REPO).get("commit"),
           "density": {str(n0): density_map(lays[n0], reach if n0 == bb.N0 else None) for n0 in lays},
           "network_means": {str(n0): network_means(lays[n0]) for n0 in lays},
           "flattening": {str(n0): flattening(lays[n0], n0) for n0 in lays},
           "tails": tails_part(lays),
           "figures": [density_figure(lays, reach), collapse_figure()]}
    SUMMARY.write_text(json.dumps(out, indent=1))
    print("written", SUMMARY)



# ---------------------------------------------------------------- 5. troughs (added after the first look)
# The hum turned out to be a network-wide wave cycle of about 20 bins: a wave fires many
# points, then almost nothing fires until a few points ("sparks") start the next wave. A
# collapse is a trough whose sparks start no further wave. So each trough is examined.

SPARK_BINS = 3  # the trough: the 3 consecutive bins with the fewest firings in a cycle


def troughs(tail: dict, lay: dict) -> list[dict]:
    from scipy.signal import find_peaks
    act = tail["activity"].astype(float)
    s = np.convolve(act, np.ones(SPARK_BINS), mode="valid")  # s[i] = firings in bins i..i+2
    onset = None if int(tail["onset"]) < 0 else int(tail["onset"])
    end = s.size if onset is None else min(s.size, onset + 50)
    idx, _ = find_peaks(-s[:end], distance=12)
    p, b = tail["points"].astype(np.int64), tail["bins"].astype(np.int64)
    order = np.argsort(b, kind="stable")
    p, b = p[order], b[order]
    edges = np.searchsorted(b, np.arange(act.size + 1))
    shell = lay["radius"] > 1.0 - lay["r_near"]
    best = lay.get("best") if lay["near"].size == bb.N0 else None
    every = int(tail["every"])
    peaks = [float(s[max(0, i - 15):i].max()) if i > 0 else np.nan for i in idx]
    out = []
    for i, pk in zip(idx, peaks):
        if i < 20:
            continue  # the first cycle still carries the pokes' last effects
        q = p[edges[i]:edges[i + SPARK_BINS]]
        died = onset is not None and not (act[i + SPARK_BINS:].sum() > 0 and
                                          s[i + SPARK_BINS:].max(initial=0) > 0.5 * pk)
        row = {"bin": int(i), "firings_3_bins": float(s[i]), "previous_peak_3_bins": pk,
               "sparks": int(np.unique(q).size), "died": bool(died)}
        if q.size:
            row.update({"near": float(lay["near"][q].mean()), "degree": float(lay["degree"][q].mean()),
                        "edge_share": float(shell[q].mean()), "radius": float(lay["radius"][q].mean())})
            if best is not None:
                reach = (G * best > tail["theta"][i // every][None, :]).sum(axis=1)
                si = lay["src_index"][q]
                si = si[si >= 0]
                if si.size:
                    row["reach"] = float(reach[si].mean())
                    row["reach_network"] = float(reach.mean())
        out.append(row)
        if died:
            break
    if onset is not None and not any(r["died"] for r in out):
        # the last trough runs straight into silence, so it is no local minimum: the death
        # trough is the first 3-bin minimum after the last wave before the onset
        big = np.flatnonzero(s[:onset + 1] > 0.5 * np.nanmedian(peaks)) if peaks else np.array([])
        if big.size:
            j0 = int(big[-1])
            i = j0 + int(np.argmin(s[j0:min(s.size, onset + 20)]))
            q = p[edges[i]:edges[i + SPARK_BINS]]
            row = {"bin": i, "firings_3_bins": float(s[i]), "previous_peak_3_bins": float(s[j0]),
                   "sparks": int(np.unique(q).size), "died": True, "added_as_end_of_run": True}
            if q.size:
                row.update({"near": float(lay["near"][q].mean()), "degree": float(lay["degree"][q].mean()),
                            "edge_share": float(shell[q].mean()), "radius": float(lay["radius"][q].mean())})
            out.append(row)
    return out


def last_firings(tail: dict, lay: dict, k: int = 10) -> dict | None:
    """The last k firings before the hum went out (network-quiet onset)."""
    onset = int(tail["onset"])
    if onset < 0:
        return None
    p, b = tail["points"].astype(np.int64), tail["bins"].astype(np.int64)
    sel = b < onset + 10
    q = p[sel][np.argsort(b[sel], kind="stable")][-k:]
    shell = lay["radius"] > 1.0 - lay["r_near"]
    return {"near": r3(lay["near"][q].mean()), "degree": r3(lay["degree"][q].mean()),
            "edge_share": r3(shell[q].mean()), "radius": r3(lay["radius"][q].mean()),
            "regions": [lay["region_names"][r] for r in lay["region"][q]]}


def trough_summary(rows: list[dict], means: dict) -> dict:
    """Troughs grouped by depth; survivors against those that died."""
    if not rows:
        return {}
    depth = np.array([r["firings_3_bins"] for r in rows])
    died = np.array([r["died"] for r in rows])
    out = {"troughs": int(depth.size), "died": int(died.sum()),
           "depth_of_dying_troughs": sorted(float(x) for x in depth[died]),
           "network_means": means, "by_depth": []}
    for lo, hi in ((0, 5), (5, 10), (10, 20), (20, 40), (40, 80), (80, 1e9)):
        m = (depth >= lo) & (depth < hi)
        if not m.any():
            continue
        sub = [r for r, k in zip(rows, m) if k]
        def avg(key, rr):
            v = [r[key] for r in rr if key in r]
            return r3(np.mean(v)) if v else None
        live = [r for r in sub if not r["died"]]
        dead = [r for r in sub if r["died"]]
        out["by_depth"].append({
            "firings_in_trough_3_bins": f"{lo}-{hi if hi < 1e9 else 'more'}", "troughs": len(sub),
            "died": len(dead), "survival": r3(len(live) / len(sub)),
            "survivors": {k: avg(k, live) for k in ("sparks", "near", "degree", "edge_share", "reach",
                                                    "reach_network")},
            "died_ones": {k: avg(k, dead) for k in ("sparks", "near", "degree", "edge_share", "reach",
                                                    "reach_network")}})
    return out


# ---------------------------------------------------------------- 6. near-death moments (the dense-spot test)
DEEP = 10  # at most this many firings in 3 bins (0.5% of 2,000 points): a near-death trough
RELIT_WITHIN = 60  # bins: about 3 wave cycles
SPARK_WINDOW = (0, 3)  # the trough's own 3 bins: the points firing in them are its sparks


def near_deaths(tail: dict, lay: dict) -> list[dict]:
    """Every deep trough after a real wave: did a new wave come (relit) or not?"""
    act = tail["activity"].astype(float)
    s = np.convolve(act, np.ones(SPARK_BINS), mode="valid")
    p, b = tail["points"].astype(np.int64), tail["bins"].astype(np.int64)
    order = np.argsort(b, kind="stable")
    p, b = p[order], b[order]
    edges = np.searchsorted(b, np.arange(act.size + 1))
    shell = lay["radius"] > 1.0 - lay["r_near"]
    best = lay.get("best") if lay["near"].size == bb.N0 else None
    every = int(tail["every"])
    out, i = [], 20
    while i < s.size - 1:
        prev = s[max(0, i - 20):i].max()
        if s[i] <= DEEP and prev >= 100 and (i == 0 or s[i] <= s[i - 1]):
            nxt = s[i + 1:i + 1 + RELIT_WITHIN]
            relit = bool(nxt.size and nxt.max() >= 0.5 * prev)
            lo, hi = max(0, i + SPARK_WINDOW[0]), min(act.size, i + SPARK_WINDOW[1])
            q = np.unique(p[edges[lo]:edges[hi]])
            row = {"bin": int(i), "firings_3_bins": float(s[i]), "previous_peak": float(prev),
                   "relit": relit, "sparks": int(q.size), "censored": bool(i + RELIT_WITHIN >= s.size and not relit)}
            if q.size:
                row.update({"near": float(lay["near"][q].mean()), "near_max": float(lay["near"][q].max()),
                            "degree": float(lay["degree"][q].mean()), "degree_max": float(lay["degree"][q].max()),
                            "edge_share": float(shell[q].mean())})
                if best is not None:
                    reach = (G * best > tail["theta"][min(i // every, tail["theta"].shape[0] - 1)][None, :]).sum(axis=1)
                    si = lay["src_index"][q]
                    si = si[si >= 0]
                    row["reach_network_mean"] = float(reach.mean())
                    if si.size:
                        row["reach"] = float(reach[si].mean())
                        row["reach_max"] = float(reach[si].max())
            out.append(row)
            # skip to the end of this trough
            j = i
            while j < s.size - 1 and s[j + 1] <= DEEP:
                j += 1
            i = j + 1
            continue
        i += 1
    return out


def near_death_summary(rows: list[dict], lay: dict) -> dict:
    rows = [r for r in rows if not r["censored"]]
    def stats(rr):
        out = {"count": len(rr)}
        for k in ("firings_3_bins", "sparks", "near", "near_max", "degree", "degree_max", "edge_share",
                  "reach", "reach_max", "reach_network_mean"):
            v = [r[k] for r in rr if k in r]
            out[k] = r3(np.mean(v)) if v else None
        return out
    relit = [r for r in rows if r["relit"]]
    out_ = [r for r in rows if not r["relit"]]
    res = {"deep_trough_level": DEEP, "relit_within_bins": RELIT_WITHIN, "relit": stats(relit),
           "went_out": stats(out_),
           "network_mean": {"near": r3(lay["near"].mean()), "degree": r3(lay["degree"].mean()),
                            "edge_share": r3((lay["radius"] > 1.0 - lay["r_near"]).mean())}}
    # matched by depth: troughs with 1-5 sparks only (the "last spark" cases)
    few = [r for r in rows if 1 <= r["sparks"] <= 5]
    res["one_to_five_sparks"] = {"relit": stats([r for r in few if r["relit"]]),
                                 "went_out": stats([r for r in few if not r["relit"]])}
    # does relighting depend on a spark at a dense point? share relit when the densest spark is dense
    dense_cut = np.percentile(lay["degree"], 75)
    with_dense = [r for r in few if r.get("degree_max", 0) >= dense_cut]
    without = [r for r in few if r.get("degree_max", 0) < dense_cut]
    res["one_to_five_sparks_relit_share"] = {
        f"a spark at a point with >= {dense_cut:.0f} threads (top quarter)":
            [sum(r["relit"] for r in with_dense), len(with_dense)],
        "no such spark": [sum(r["relit"] for r in without), len(without)]}
    if any("reach_max" in r for r in few):
        rc = np.median([r["reach_max"] for r in few if "reach_max" in r])
        hi = [r for r in few if r.get("reach_max", -1) >= rc]
        lo = [r for r in few if 0 <= r.get("reach_max", -1) < rc]
        res["one_to_five_sparks_relit_share"][f"best spark reach >= {rc:.0f} (median)"] = [sum(r["relit"] for r in hi), len(hi)]
        res["one_to_five_sparks_relit_share"][f"best spark reach < {rc:.0f}"] = [sum(r["relit"] for r in lo), len(lo)]
    return res


def collapse_figure() -> str:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    FIGS.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(2, 1, figsize=(13, 6), facecolor="#111", sharex=True)
    for a, name, title in ((ax[0], "stop4_off300", "a tail that holds (target 0.40, stop 4, +300)"),
                           (ax[1], "stop4_off400", "the tail that went out (target 0.40, stop 4, +400)")):
        act = np.load(cz.tail_out(2000, 0.40, name))["activity"]
        a.plot(np.arange(1100, 1450), act[1100:1450], color="#ffb347", lw=0.9)
        a.set_facecolor("#111"); a.tick_params(colors="w")
        a.set_title(f"2,000 points: firings per bin, {title}", color="w", fontsize=9)
        a.set_ylabel("firings per bin", color="w")
    ax[1].set_xlabel("bins after the pokes stop", color="w")
    path = FIGS / "collapse_waves_N2000.png"
    fig.savefig(path, dpi=110, bbox_inches="tight"); plt.close(fig)
    return str(path.relative_to(REPO))


if __name__ == "__main__":
    main()
