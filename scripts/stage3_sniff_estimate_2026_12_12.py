# Stage 3: in development, no results claimed.
"""Does a bunch of smell pokes stay together on its way in? (12 Dec 2026, design only.)

The author's "sniffing" idea, estimated from the dev layouts' own wiring. **No Sage run:** no engine
step is taken, no hum, no firing rule over time. Layouts are built, their delay/loss tables read, and
one strike is followed only inside the point it arrives at (the §4.7 contact rule; waves that leave
the point are dropped). Saved thresholds and saved hum levels (10 Dec activation replay) are read.

Estimates, per dev layout (101-103), plain sum + a2 thresholds:
 A. wiring: how many nose points feed each 1-hop point, how many 1-hop points feed each 2-hop point, ...
 B. spread: the delay of every nose -> ... -> target path (thread delays only, relays fire at once on
    the first arrival); spread within one target; chance two paths land within 0 / 2 steps.
 C. strike size: the peak u one fresh strike makes, / the point's effective threshold.
 D. 1-hop firing: chance the point is pushed over threshold at the best step, when its nose
    neighbours fire once each within a bunch of W steps, against each strike arriving alone.
    The hum at that step is drawn from the saved free-step levels, split over the point's contacts
    at random with random signs (an assumption: the split was not saved). Single best step only.
 E. poke budget: how many of a sniff's pokes make a nose point fire (one firing per rest period).

  python scripts/stage3_sniff_estimate_2026_12_12.py <dim probe run folder> <activation run folder> <quiet probe run folder>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
import stage3_dim_probe_2026_12_06 as D  # noqa: E402
import stage3_learning_dev_report_2026_11_19 as base  # noqa: E402
import stage3_ports_probe_2026_11_25 as Q  # noqa: E402

OUT = REPO / "reports" / "stage3_sniff_design_2026-12-12"
T = 120                                  # steps a strike is followed inside the receiving point
WIDTHS = (1, 4, 8, 15, 29, 58, 146)      # bunch widths in steps (29 = 1 bin, 146 = the rest period)
N_MC = 400                               # random bunches per point and width
SEED = 20261212
NAMES = ["input_L", "input_R", "output_L", "output_R", "body", "ear", "voice"] + [f"interior_{i}" for i in range(6)]


def tables(e):
    ln = e.lines
    n_slots = ln.slot_arrive_line.size
    dest = np.full(ln.line_delay.size, -1, np.int64)
    dest[ln.slot_arrive_line] = np.arange(n_slots)
    junc_of_slot = np.repeat(np.arange(ln.junction_indptr.size - 1), np.diff(ln.junction_indptr))
    pt_of_junc = np.full(ln.junction_indptr.size - 1, -1, np.int64)
    for p in range(e.geom.n_points):
        pt_of_junc[ln.point_contact_junction[ln.point_contact_indptr[p]:ln.point_contact_indptr[p + 1]]] = p
    edges = {}                           # target -> list of (source, delay, entry slot, arriving size)
    for s in range(e.geom.n_points):
        if e.calm_flag[s] and not e.calm_excites:
            continue                     # with a2 a calming point sends no strike, only its calming
        for k in range(ln.point_inject_indptr[s], ln.point_inject_indptr[s + 1]):
            line = ln.slot_depart_line[ln.point_inject_slot[k]]
            t = int(pt_of_junc[junc_of_slot[dest[line]]])
            if t >= 0 and t != s:
                edges.setdefault(t, []).append((s, int(ln.line_delay[line]), int(dest[line]),
                                                float(e.amp * ln.line_atten[line])))
    return dest, edges


def response(e, dest, p: int, slot: int, amp: float) -> np.ndarray:
    """Contact pressures (contacts, T) inside point p after a wave ``amp`` arrives at ``slot`` at step 0."""
    ln = e.lines
    js = ln.point_contact_junction[ln.point_contact_indptr[p]:ln.point_contact_indptr[p + 1]]
    slots = (ln.junction_indptr[js][:, None] + np.arange(4)[None, :])
    where = {int(v): i for i, v in enumerate(slots.ravel())}
    w, ws = ln.slot_weight[slots], ln.junction_weight_sum[js]
    arr = np.zeros((slots.size, T + 1))
    arr[where[slot], 0] = amp
    dl = ln.slot_depart_line[slots.ravel()]
    to = np.array([where.get(int(dest[d]), -1) for d in dl])
    dly, att = ln.line_delay[dl], ln.line_atten[dl]
    out = np.zeros((js.size, T))
    for t in range(T):
        a = arr[:, t].reshape(-1, 4)
        pj = 2.0 * (w * a).sum(1) / ws
        out[:, t] = pj
        b = ((pj[:, None] - a).ravel()) * att
        for i in np.flatnonzero((to >= 0) & (b != 0.0) & (t + dly <= T)):
            arr[to[i], t + dly[i]] += b[i]
    return out


def waves(e, dest, p, slot, amp, k):
    """At step k of ONE strike's own echo (no hum): how many arriving waves, largest first, make 90% of u, and the
    largest one's share of u. The same count as the 10 Dec 'waves needed', for a single strike."""
    ln = e.lines
    js = ln.point_contact_junction[ln.point_contact_indptr[p]:ln.point_contact_indptr[p + 1]]
    slots = (ln.junction_indptr[js][:, None] + np.arange(4)[None, :])
    where = {int(v): i for i, v in enumerate(slots.ravel())}
    w, ws = ln.slot_weight[slots], ln.junction_weight_sum[js]
    arr = np.zeros((slots.size, k + 1))
    arr[where[slot], 0] = amp
    dl = ln.slot_depart_line[slots.ravel()]
    to = np.array([where.get(int(dest[d]), -1) for d in dl])
    for t in range(k + 1):
        a = arr[:, t].reshape(-1, 4)
        c = 2.0 * w * a / ws[:, None]
        pj = c.sum(1)
        b = (pj[:, None] - a).ravel() * ln.line_atten[dl]
        for i in np.flatnonzero((to >= 0) & (b != 0.0) & (t + ln.line_delay[dl] <= k)):
            arr[to[i], t + ln.line_delay[dl][i]] += b[i]
    al = np.sort((c * np.where(pj >= 0, 1.0, -1.0)[:, None]).ravel())[::-1]
    u = np.abs(pj).sum()
    return int(np.flatnonzero(np.cumsum(al) >= 0.9 * u - 1e-12)[0]) + 1, float(al[0] / u)


def paths(edges, layer, hop: int) -> dict[int, np.ndarray]:
    """target at ``hop`` -> arrival step of each feeder's strike, if all nose points of a side fire at
    step 0 and every relay fires on its first arrival (best case: no waiting, no relay fails)."""
    cur = {int(s): np.zeros(1) for s in np.flatnonzero(layer == 0)}
    for h in range(1, hop + 1):
        nxt = {}
        for t in np.flatnonzero(layer == h):
            got = [np.array([cur[s].min() + d]) for s, d, _, _ in edges.get(int(t), []) if s in cur]
            if got:
                nxt[int(t)] = np.concatenate(got)
        cur = nxt
    return cur


def pair_chance(v: np.ndarray, tol: int) -> float:
    if v.size < 2:
        return np.nan
    i, j = np.triu_indices(v.size, 1)
    return float(np.mean(np.abs(v[i] - v[j]) <= tol))


def layout(seed: int, probe: Path, act: Path) -> dict:
    rng = np.random.default_rng(SEED + seed)
    D.OUT = probe
    D._init()
    e, _ = D.engine_for(seed, "sum")
    with np.load(probe / f"layout{seed}" / "sum_x1" / "result.npz") as z:
        raw = {k: z[k] for k in ("nose_L", "nose_R", "muscle_L", "muscle_R", "region_id", "threads")}
        rest_share = float(z["resting"].mean())
    with np.load(act / f"layout{seed}" / "sum_x1" / "result.npz") as z:
        hum = z["ratio"][~z["fired"].astype(bool)]
    lay = Q.layers_raw(raw)
    # each calming firing raises its targets by calm_raise, fading with time constant 1 / (1 - calm_keep) steps
    rate = 0.45 * 0.004045691888298822
    reached = e.reach_target.size / e.geom.n_points
    calm = float(reached * rate * e.calm_raise / (1.0 - e.calm_keep))
    dest, edges = tables(e)
    muscle = np.concatenate([raw["muscle_L"], raw["muscle_R"]])
    res = {"n_ref": int(e.n_ref), "bin_steps": int(e.lines.bin_steps), "amp": float(e.amp),
           "theta_mean": float(e.kernel_theta.mean()), "calm_mean": calm,
           "resting_share": rest_share, "muscle_hops": sorted(int(x) for x in lay[muscle])}
    flag = e.calm_flag.astype(bool)
    h1 = np.setdiff1d(np.flatnonzero(lay == 1), np.concatenate([raw["muscle_L"], raw["muscle_R"]]))
    calmed = set()
    for q in np.flatnonzero(flag & (lay == 0)):
        calmed |= set(e.reach_target[e.reach_indptr[q]:e.reach_indptr[q + 1]].tolist())
    res["nose_calming_points"] = {sd: int(flag[raw[f"nose_{sd}"]].sum()) for sd in "LR"}
    res["hop1_points"] = int(h1.size)
    res["hop1_calmed_by_a_nose_point"] = int(sum(int(q) in calmed for q in h1))
    with np.load(probe / f"layout{seed}" / "sum_x1" / "result.npz") as z:
        c = z["counts_seg"].sum(1)[z["side"] != 0].sum(0).astype(float)
    th_ = raw["threads"].astype(np.int64)
    inn = np.zeros(lay.size)
    sent = np.where(flag, 0.0, c)
    np.add.at(inn, th_[:, 0], sent[th_[:, 1]])
    np.add.at(inn, th_[:, 1], sent[th_[:, 0]])
    res["strikes_in_per_firing_hop1"] = float(inn[h1].sum() / c[h1].sum())
    # A, B
    for side in ("L", "R"):
        l1 = base.bfs(lay.size, raw["threads"].astype(np.int64), raw[f"nose_{side}"])
        res[side] = {}
        for h in (1, 2, 3):
            pa = paths(edges, l1, h)
            feeders = [v.size for v in pa.values()]
            multi = [v for v in pa.values() if v.size > 1]
            res[side][h] = {
                "points": len(pa), "points_wired": int((l1 == h).sum()), "feeders_mean": float(np.mean(feeders)),
                "share_2plus_feeders": float(np.mean(np.array(feeders) >= 2)),
                "share_3plus_feeders": float(np.mean(np.array(feeders) >= 3)),
                "delay_median": float(np.median(np.concatenate(list(pa.values())))),
                "front_p10_p90": [float(x) for x in np.quantile([v.min() for v in pa.values()], [.1, .9])],
                "multi_targets": len(multi),
                "range_within_target_median": float(np.median([np.ptp(v) for v in multi])) if multi else None,
                "sd_within_target": float(np.sqrt(np.mean([v.var(ddof=1) for v in multi]))) if multi else None,
                "pair_same_step": float(np.nanmean([pair_chance(v, 0) for v in multi])) if multi else None,
                "pair_within_2": float(np.nanmean([pair_chance(v, 2) for v in multi])) if multi else None}
    # C, D
    nose = np.flatnonzero(lay == 0)
    hop1 = np.setdiff1d(np.flatnonzero(lay == 1), muscle)
    lift = 1.0 + calm
    pk_step, first, need1, top1, leaky = [], [], [], [], []
    peaks, widths, single_p, mc = [], [], [], {W: [] for W in WIDTHS}
    alone, weight, base_p = [], [], float(np.mean(hum > 1.0))

    def cross(s: np.ndarray, n: int) -> float:
        """chance hum + strike pressures s (contacts) pass 1, hum split over contacts at random."""
        u = rng.choice(hum, n)
        sh = rng.dirichlet(np.ones(s.size), n) * rng.choice([-1.0, 1.0], (n, s.size)) * u[:, None]
        return float(np.mean(np.abs(sh + s[None, :]).sum(1) > 1.0))

    for p in hop1:
        th = float(e.kernel_theta[p]) * lift
        # only same-side nose feeders arrive in one sniff: do each side on its own
        for side in ("L", "R"):
            fe = [x for x in edges.get(int(p), []) if x[0] in set(raw[f"nose_{side}"].tolist())]
            if not fe:
                continue
            r = [response(e, dest, int(p), sl, a) / th for _, _, sl, a in fe]
            u1 = [np.abs(x).sum(0) for x in r]
            peaks += [float(x.max()) for x in u1]
            for x, y, (_, _, sl, a) in zip(r, u1, fe):
                k = int(np.argmax(y))
                pk_step.append(k)
                first.append(float(y[0]))
                w90, big = waves(e, dest, int(p), sl, a, k)
                need1.append(w90)
                top1.append(big)
            for x in r:                                      # leaky: one-bin fading memory of sum |p|
                v, m = 0.0, 0.0
                keep = np.exp(-1.0 / 29)
                for q in np.abs(x).sum(0) * th:
                    v = v * keep + (1 - keep) * q
                    m = max(m, v)
                leaky.append(m)
            widths += [int((x > 0.5 * x.max()).sum()) for x in u1]
            pa = [cross(x[:, int(np.argmax(y))], 4000) for x, y in zip(r, u1)]
            alone.append(float(np.sum(pa)))
            single_p += pa
            weight.append(len(fe))
            for W in WIDTHS:
                acc = 0.0
                for _ in range(N_MC):
                    t0 = rng.integers(0, W, len(fe)) + np.array([x[1] for x in fe])
                    t0 = t0 - t0.min()
                    tot = np.zeros((r[0].shape[0], T + int(t0.max())))
                    for x, t in zip(r, t0):
                        tot[:, t:t + T] += x * rng.choice([-1.0, 1.0])     # a strike's sign follows the local wave: + or -
                    best = tot[:, int(np.argmax(np.abs(tot).sum(0)))]
                    acc += cross(best, 10)
                mc[W].append(acc / N_MC)
    weight = np.array(weight)
    res["strike"] = {"peak_over_theta_median": float(np.median(peaks)), "p10": float(np.quantile(peaks, .1)),
                     "p90": float(np.quantile(peaks, .9)), "share_above_threshold_alone": float(np.mean(np.array(peaks) > 1)),
                     "first_step_over_theta_median": float(np.median(first)), "peak_step_median": float(np.median(pk_step)),
                     "waves_for_90pct_of_own_peak": {"median": float(np.median(need1)), "share_5plus": float(np.mean(np.array(need1) >= 5)),
                                                      "share_1": float(np.mean(np.array(need1) == 1))},
                     "largest_wave_share_of_peak_median": float(np.median(top1)),
                     "leaky_peak_u_median": float(np.median(leaky)),
                     "half_height_steps_median": float(np.median(widths)), "n": len(peaks),
                     "fire_chance_alone": float(np.mean(single_p)), "hum_alone_per_step": base_p}
    multi = weight >= 2
    res["hop1_groups"] = {"point_sides": int(weight.size), "with_2plus": int(multi.sum()), "max": int(weight.max())}
    res["bunch"] = {str(W): {"fire_chance_2plus": float(np.mean(np.array(mc[W])[multi])) if multi.any() else None}
                    for W in WIDTHS}
    res["hop1_2plus_expected_if_alone"] = float(np.mean(np.array(alone)[multi])) if multi.any() else None
    return res


def saved_checks(probe: Path) -> dict:
    """From saved counts: strikes a 1-hop point receives per firing; nose firings; spread of the counted lean;
    luck-pass from shuffled food sides (the real network, with no link between side label and firing)."""
    rng = np.random.default_rng(SEED)
    out = {}
    for sm in (1, 5):
        runs = []
        for s in D.LAYOUTS:
            with np.load(probe / f"layout{s}" / f"sum_x{sm}" / "result.npz") as z:
                d = {k: z[k] for k in z.files if k not in ("u_seg", "per_bin", "resting")}
            d["counts"] = d.pop("counts_seg").sum(1)
            runs.append(d)
        per, se, stats = [], [], []
        for d in runs:
            food = d["side"] != 0
            near = np.where(d["side"][:, None] == 1, d["counts"][:, d["nose_R"]], d["counts"][:, d["nose_L"]])[food].sum(1)
            per.append({"near_nose_firings_per_window_by_distance": {int(k): float(near[d["dist"][food] == k].mean()) for k in (3, 2, 1)},
                        "pokes_per_window_by_distance": {int(k): float(d["smell_pokes"][food][d["dist"][food] == k].mean()) for k in (3, 2, 1)}})
            lay_, right = Q.layers(d), d["x"] > 0
            grp = {h: (d["counts"][food][:, (lay_ == h) & right].sum(1).astype(float),
                       d["counts"][food][:, (lay_ == h) & ~right].sum(1).astype(float)) for h in (1, 2, 3)}
            stats.append((grp, d["side"][food].astype(int)))

        def leans(sides):
            L = np.zeros((3, 3)); S = np.zeros((3, 3))
            for i, (g, _) in enumerate(stats):
                for j, h in enumerate((1, 2, 3)):
                    r, l_ = g[h]
                    part, var = [], 0.0
                    for sd in (1, -1):
                        m = sides[i] == sd
                        tot = (r[m] + l_[m]).sum()
                        q = (r[m] - l_[m]).sum() / tot
                        part.append(q)
                        res_ = (r[m] - l_[m]) - q * (r[m] + l_[m])
                        var += (res_ ** 2).sum() * m.sum() / (m.sum() - 1) / tot ** 2
                    L[i, j], S[i, j] = (part[0] - part[1]) / 2, np.sqrt(var) / 2
            return L, S
        L, S = leans([x[1] for x in stats])
        chain = any3 = 0
        N = 20000
        for _ in range(N):
            l0, s0 = leans([rng.permutation(x[1]) for x in stats])
            zc = l0.mean(0) / (np.sqrt((s0 ** 2).sum(0)) / 3)
            ok = (zc >= 3) & (l0 > 0).all(0)
            chain += ok.all()
            any3 += ok[2]
        out[f"x{sm}"] = {"per_layout": per, "counted_lean_pooled": L.mean(0).tolist(),
                         "counted_lean_pooled_se": (np.sqrt((S ** 2).sum(0)) / 3).tolist(),
                         "luckpass_hop3_alone": any3 / N, "luckpass_hops_1_2_3_all": chain / N, "shuffles": N}
    return out


def recount_quiet(quiet: Path) -> dict:
    """The quiet probe (26 Nov, built rule, lower A6 targets): lean index vs lean counted by firings."""
    out = {}
    for t in ("0.45", "0.25", "0.15"):
        for mode in ("none", "a2"):
            for sm in (1, 5):
                rr = []
                for s in D.LAYOUTS:
                    f = quiet / f"layout{s}" / f"t{t}_{mode}_x{sm}"
                    if not (f / "result.npz").is_file():
                        break
                    names = json.loads((f / "config.json").read_text()).get("region_names") or NAMES
                    with np.load(f / "result.npz") as z:
                        zz = {k: z[k] for k in z.files}
                    if zz["counts"].ndim == 3:
                        zz["counts"] = zz["counts"].sum(1)
                    r = Q.leans(zz, names)
                    r["counted"] = D.counted_leans(zz)
                    rr.append(r)
                if len(rr) == 3:
                    pl = D.pool(rr, [])
                    out[f"t{t}_{mode}_x{sm}"] = {"reach_index": D.reach(pl)} | {
                        h: {"index": round(pl[h]["lean"], 3), "counted": round(pl["counted"][h]["lean"], 3),
                            "counted_per_layout": pl["counted"][h]["per_layout"],
                            "low_count_windows": round(pl["counted"][h]["low_count_windows"], 2)}
                        for h in ("1 hop", "2 hops", "3 hops", "4 hops", "muscle")}
    return out


def budget(n_ref: int, dt_tu: float, rest: float) -> dict:
    """Pokes per sniff -> nose points that fire, 8 points a side, width <= rest period."""
    out = {}
    for sm in (1, 5):
        for d, r in ((3, 20 / 3), (2, 40 / 3), (1, 20.0)):
            for period in (7, 14):               # bins; the rest period is 5.03 bins
                n = r * sm * period * 29 * dt_tu
                out[f"x{sm} d{d} every {period} bins"] = {
                    "pokes_per_sniff": n, "nose_points_fired": 8 * (1 - np.exp(-n / 8)) * (1 - rest)}
    return out


if __name__ == "__main__":
    probe, act = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    res = {"label": "Design estimate from wiring; no Sage run", "layouts": {s: layout(s, probe, act) for s in D.LAYOUTS}}
    res["saved"] = saved_checks(probe)
    res["quiet_recount"] = recount_quiet(Path(sys.argv[3]).resolve())
    res["budget"] = budget(146, 0.004045691888298822, np.mean([v["resting_share"] for v in res["layouts"].values()]))
    (OUT / "estimate.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
