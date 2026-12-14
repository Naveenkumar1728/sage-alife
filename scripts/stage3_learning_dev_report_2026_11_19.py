# Stage 3: in development, no results claimed.
"""Numbers and figures for the 19 Nov Stage 3 learning dev check (dev only, never counts).

  python scripts/stage3_learning_dev_report_2026_11_19.py [run folder]

Per layout and condition (learning on / off; twins share layout, start and world seed):
lifetimes, meals, food share, move rate, ties; the learned strengths (spread, how many at the
bounds); where the credit lands (REPORTED ONLY): the credit (signal x trace) summed over meal
windows, on threads that lie on a shortest path from the food-side input half to the output
on the same side (the output that moves Sage toward the food), against all threads, against
the crossed path, and how concentrated it is; and the gradient of control (REPORTED ONLY,
sage/control.py) for (a) smell after a move, (b) the next food's side (honesty check, must be
about 0), (c) inner-region activity. C > 0 shows Sage's actions affect things, not that Sage
knows it. Writes reports/stage3_learning_dev_2026-11-19/.
"""

from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from sage import control  # noqa: E402
from sage import stage3 as s3  # noqa: E402

LAYOUTS = (101, 102, 103)
CONDS = ("on", "off")
COLORS = {"on": "#d62728", "off": "#1f77b4"}
OUT = REPO / "reports" / "stage3_learning_dev_2026-11-19"
F = {k: i for i, k in enumerate(s3.WINDOW_FIELDS)}
L_ = {k: i for i, k in enumerate(s3.LEARN_FIELDS)}
SEED = 20261119
N_SHUFFLE = 1000
N_BOOT = 200
SHORT_HOPS = 3                 # declared before any life was seen: a "short path" is at most 3 hops, input to
                               # output through the thread (shortest paths are 1 hop via long threads, too few)
TOP_SHARE = 0.10               # concentration: the share of positive credit on the top 10% of threads


def load(data: Path) -> dict:
    out = {}
    for seed in LAYOUTS:
        lives = []
        for f in sorted((data / f"layout{seed}").glob("pair*")):
            if not (f / "summary.json").is_file():
                continue
            with np.load(f / "series.npz") as z:
                ser = {k: z[k].copy() for k in ("window", "region_counts", "learn")}
            with np.load(f / "learning_end.npz") as z:
                lrn = {k: z[k].copy() for k in z.files}
            cfg = json.loads((f / "config.json").read_text())
            lives.append({"summary": json.loads((f / "summary.json").read_text()), **ser, "learning_end": lrn,
                          "W": cfg["params"]["window_bins"], "regions": None})
        out[seed] = lives
    return out


def layout_graph(seed: int, data: Path):
    """Point graph (threads, undirected) and region ids: the layout rebuilt exactly from its seed."""
    from sage import config as config_mod

    cfg = s3.stage3_config(config_mod.load(REPO / "configs" / "baseline.toml"))
    ref = json.loads((data / s3.REFERENCE_FILE.format(n0=s3.N0)).read_text())
    g = s3.build_engine(cfg, ref, seed).geom
    return g.n_points, g.region_id.astype(int), list(g.region_names), g.threads.astype(np.int64)


def bfs(n: int, edges: np.ndarray, sources: np.ndarray) -> np.ndarray:
    adj = [[] for _ in range(n)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    d = np.full(n, -1, np.int64)
    q = deque(int(s) for s in sources)
    d[sources] = 0
    while q:
        u = q.popleft()
        for v in adj[u]:
            if d[v] < 0:
                d[v] = d[u] + 1
                q.append(v)
    return d


def path_threads(n, region, names, edges) -> dict:
    """For each (input half, output) pair, the threads on a shortest path between them."""
    idx = {nm: np.flatnonzero(region == names.index(nm)) for nm in ("input_L", "input_R", "output_L", "output_R")}
    dist = {nm: bfs(n, edges, v) for nm, v in idx.items()}
    out = {}
    for i_nm, o_nm in (("input_L", "output_L"), ("input_R", "output_R"), ("input_L", "output_R"),
                       ("input_R", "output_L")):
        di, do = dist[i_nm], dist[o_nm]
        D = int((di + do).min())
        a, b = edges[:, 0], edges[:, 1]
        through = np.minimum(di[a] + 1 + do[b], di[b] + 1 + do[a])
        out[f"{i_nm}->{o_nm}"] = {"shortest_hops": D, "through": through, "on_path": through <= SHORT_HOPS}
    return out


def concentration(c: np.ndarray) -> dict:
    pos = np.clip(c, 0, None)
    if pos.sum() <= 0:
        return {"top10_share": float("nan"), "gini": float("nan")}
    s = np.sort(pos)[::-1]
    k = max(1, int(round(TOP_SHARE * s.size)))
    srt = np.sort(pos)
    n = srt.size
    gini = float((2 * np.arange(1, n + 1) - n - 1) @ srt / (n * srt.sum()))
    return {"top10_share": float(s[:k].sum() / s.sum()), "gini": gini}


def credit_report(lives: list, paths: dict) -> dict:
    """Credit summed over meal windows by food side, over the layout's lives of one condition."""
    mL = sum(x["learning_end"]["credit_meal_L"] for x in lives)
    mR = sum(x["learning_end"]["credit_meal_R"] for x in lives)
    al = sum(x["learning_end"]["credit_all"] for x in lives)
    meals = {"L": sum(int(((x["window"][:, F["event"]] == s3.EV_EAT) & (x["window"][:, F["food_side"]] == s3.LEFT)).sum())
                      for x in lives),
             "R": sum(int(((x["window"][:, F["event"]] == s3.EV_EAT) & (x["window"][:, F["food_side"]] == s3.RIGHT)).sum())
                      for x in lives)}
    out = {"meals_left": meals["L"], "meals_right": meals["R"]}

    def enrich(c, mask):
        m = c.mean()
        return float(c[mask].mean() / m) if m > 0 else float("nan")

    for side, c in (("L", mL), ("R", mR)):
        same = paths[f"input_{side}->output_{side}"]["on_path"]
        other = "R" if side == "L" else "L"
        crossed = paths[f"input_{side}->output_{other}"]["on_path"]
        mirror = paths[f"input_{other}->output_{other}"]["on_path"]
        th_same = paths[f"input_{side}->output_{side}"]["through"]
        th_cross = paths[f"input_{side}->output_{other}"]["through"]
        only_same, only_cross = same & ~crossed, crossed & ~same
        m = c.mean()
        prof = {}
        for k in range(1, int(max(th_same.max(), th_cross.max())) + 1):
            s_k, x_k = th_same == k, th_cross == k
            prof[str(k)] = {"same_threads": int(s_k.sum()),
                            "same": float(c[s_k].mean() / m) if s_k.any() and m > 0 else None,
                            "crossed": float(c[x_k].mean() / m) if x_k.any() and m > 0 else None}
        out[f"meal_{side}"] = {
            "threads_only_same_side_short": int(only_same.sum()), "threads_only_crossed_short": int(only_cross.sum()),
            "enrichment_only_same_side_short": enrich(c, only_same),
            "enrichment_only_crossed_short": enrich(c, only_cross),
            "profile_by_hops": prof,
            "credit_total": float(c.sum()),
            "threads_on_same_side_path": int(same.sum()),
            "enrichment_same_side_path": enrich(c, same),
            "enrichment_crossed_path": enrich(c, crossed),
            "enrichment_other_side_path": enrich(c, mirror),
            **concentration(c),
        }
    out["all_windows"] = {"credit_total": float(al.sum()), **concentration(al)}
    return out


def outcomes(life: dict, life_id: int):
    """Per decided window: action, (a) smell-change outcome and context, (b) next food side,
    (c) inner activity bands; and the food episode id (for the block bootstrap)."""
    win = life["window"]
    n = win.shape[0]
    ev = win[:, F["event"]].astype(int)
    mv = win[:, F["move"]].astype(int)
    side = win[:, F["food_side"]].astype(int)
    dist = win[:, F["distance"]].astype(int)
    epi = life_id * 10000 + np.cumsum(ev == s3.EV_SPAWN)
    a_rows, b_rows, c_rows = [], [], []
    W = life["W"]
    names = s3.REGION_NAMES
    inner_cols = [names.index(r) for r in s3.INNER_REGIONS]
    rc = life["region_counts"]
    nwin = rc.shape[0] // W
    inner = rc[: nwin * W].reshape(nwin, W, -1)[:, :, inner_cols].sum((1, 2))
    edges = np.quantile(inner, [1 / 3, 2 / 3]) if inner.size else [0, 0]
    band = np.digitize(inner, edges)
    next_side = np.full(n, 0)
    upcoming = 0
    for t in range(n - 1, -1, -1):
        if ev[t] == s3.EV_SPAWN:
            upcoming = int(side[t + 1]) if t + 1 < n else 0
        next_side[t] = upcoming
    for t in range(n - 1):
        if ev[t] == s3.EV_DEATH:
            continue
        if side[t] != s3.STILL and ev[t] != s3.EV_VANISH:
            if ev[t] == s3.EV_EAT:
                o = -1
            else:
                d1 = dist[t + 1] if side[t + 1] != s3.STILL else dist[t]
                o = int(np.sign(d1 - dist[t]))
            a_rows.append((mv[t], o, side[t] * 10 + dist[t], epi[t]))
        if side[t] == s3.STILL and next_side[t] != 0:
            b_rows.append((mv[t], next_side[t], 0, epi[t]))
        if t + 1 < nwin:
            c_rows.append((mv[t], band[t + 1], band[t] * 2 + int(side[t] != s3.STILL), epi[t]))
    return [np.array(r, np.int64).reshape(-1, 4) for r in (a_rows, b_rows, c_rows)]


def gradient_of_control(lives: list, rng) -> dict:
    parts = {"a_smell_after_move": [], "b_next_food_side": [], "c_inner_activity": []}
    for i, x in enumerate(lives):
        for k, arr in zip(parts, outcomes(x, i)):
            parts[k].append(arr)
    out = {}
    for k, arrs in parts.items():
        d = np.concatenate(arrs) if arrs else np.zeros((0, 4), np.int64)
        if d.shape[0] < 20:
            out[k] = {"n": int(d.shape[0]), "note": "too few windows"}
            continue
        out[k] = control.control(d[:, 0], d[:, 1], d[:, 2], rng, n_shuffle=N_SHUFFLE, groups=d[:, 3], n_boot=N_BOOT)
    return out


def summarise(lives: list) -> dict:
    lived = np.array([x["summary"]["lived_windows"] for x in lives])
    died = np.array([x["summary"]["died"] for x in lives])
    meals = np.array([x["summary"]["meals"] for x in lives])
    resolved = sum(x["summary"]["meals"] + x["summary"]["vanished"] for x in lives)
    moves = sum(x["summary"]["moves_left"] + x["summary"]["moves_right"] for x in lives)
    ties = sum(x["summary"]["ties"] for x in lives)
    decided = moves + ties
    return {"lives": len(lives), "died": int(died.sum()), "lived_windows": lived.tolist(),
            "meals": meals.tolist(), "found_share": float(meals.sum() / max(resolved, 1)),
            "foods_resolved": int(resolved), "move_rate": moves / max(decided, 1), "tie_rate": ties / max(decided, 1),
            "left_share_of_moves": sum(x["summary"]["moves_left"] for x in lives) / max(moves, 1),
            "strength_end_mean": [x["summary"]["strength_end_mean"] for x in lives],
            "strength_end_sd": [x["summary"]["strength_end_sd"] for x in lives],
            "at_min_end": [x["summary"]["at_min_end"] for x in lives],
            "at_max_end": [x["summary"]["at_max_end"] for x in lives]}


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.dpi": 150, "savefig.bbox": "tight"})
    return plt


def _save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200)
    fig.savefig(OUT / f"{name}.pdf")
    _plt().close(fig)


def _twin_x(i: int, j: int, n: int) -> np.ndarray:
    """x positions of the n lives of condition j at layout i; pair k sits at the same offset
    in both conditions so the line joining twins meets both dots."""
    return i + (j - 0.5) * 0.3 + np.linspace(-0.05, 0.05, n)


def figures(data: dict, summ: dict) -> None:
    plt = _plt()
    fig, ax = plt.subplots(figsize=(4.4, 2.8))
    for i, seed in enumerate(LAYOUTS):
        for j, c in enumerate(CONDS):
            s = summ[str(seed)][c]
            x = _twin_x(i, j, len(s["lived_windows"]))
            ax.plot(x, s["lived_windows"], "o", color=COLORS[c], ms=4, label=f"learning {c}" if i == 0 else None)
        on, off = summ[str(seed)]["on"]["lived_windows"], summ[str(seed)]["off"]["lived_windows"]
        xo, xf = _twin_x(i, 0, len(on)), _twin_x(i, 1, len(off))
        for k, (a, b) in enumerate(zip(on, off)):
            ax.plot([xo[k], xf[k]], [a, b], color="0.7", lw=0.6, zorder=0)
    ax.set_xticks(range(len(LAYOUTS)), [f"layout {s}" for s in LAYOUTS])
    ax.set(ylabel="life length (move windows)", title="Twin lives: learning on vs off (lines join twins)")
    ax.title.set_fontsize(8)
    ax.legend(frameon=False, fontsize=7)
    _save(fig, "fig1_lifetimes")

    fig, axs = plt.subplots(len(LAYOUTS), 1, figsize=(7.2, 5.0), sharex=True)
    for a, seed in zip(axs, LAYOUTS):
        for x in data[seed]:
            if x["summary"]["learning"] != "on":
                continue
            lg = x["learn"][:x["summary"]["lived_windows"]]
            lg = lg[:int(np.sum(lg[:, L_["strength_mean"]] > 0))]  # the death window and later are empty
            t = np.arange(lg.shape[0]) + 1
            a.plot(t, lg[:, L_["strength_mean"]], color="#d62728", lw=0.8)
            a.fill_between(t, lg[:, L_["strength_mean"]] - lg[:, L_["strength_sd"]],
                           lg[:, L_["strength_mean"]] + lg[:, L_["strength_sd"]], color="#d62728", alpha=0.12, lw=0)
            eat = x["window"][:lg.shape[0], F["event"]] == s3.EV_EAT
            a.plot(t[eat], lg[eat, L_["strength_mean"]], "^", color="k", ms=2.5)
        a.axhline(1.0, color="k", lw=0.5)
        a.set_ylabel(f"layout {seed}\nstrength")
    axs[-1].set_xlabel("move window")
    fig.suptitle("Learned thread strength, learning on: mean ± sd over threads (triangles: meals)", fontsize=9)
    fig.tight_layout()
    _save(fig, "fig2_strengths")

    fig, ax = plt.subplots(figsize=(4.8, 2.8))
    labels, vals, cols = [], [], []
    for seed in LAYOUTS:
        for c in CONDS:
            cr = summ[str(seed)][f"credit_{c}"]
            for side in ("L", "R"):
                m = cr.get(f"meal_{side}", {})
                if m.get("credit_total", 0) != 0:
                    labels.append(f"{seed} {c} {side}")
                    vals.append((m["enrichment_same_side_path"], m["enrichment_crossed_path"]))
                    cols.append(COLORS[c])
    if vals:
        v = np.array(vals)
        x = np.arange(len(vals))
        ax.bar(x - 0.2, v[:, 0], 0.4, color=cols, label="same-side path")
        ax.bar(x + 0.2, v[:, 1], 0.4, color=cols, alpha=0.4, label="crossed path")
        ax.set_xticks(x, labels, rotation=60, fontsize=6)
    ax.axhline(1.0, color="k", lw=0.6, ls="--")
    ax.set(ylabel="credit per thread / mean", title="Where meal credit lands (1 = spread evenly)")
    ax.legend(frameon=False, fontsize=7)
    _save(fig, "fig3_credit_paths")


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    data_dir = Path(argv[0]) if argv else REPO / "runs" / "stage3_learning_dev"
    data = load(data_dir)
    rng = np.random.default_rng(SEED)
    summ = {}
    for seed in LAYOUTS:
        if not data[seed]:
            continue
        n, region, names, edges = layout_graph(seed, data_dir)
        paths = path_threads(n, region, names, edges)
        top = json.loads((data_dir / f"layout{seed}" / "topup" / "summary.json").read_text())
        s = {"topup": {k: top[k] for k in ("firing_cost", "firings_per_window", "moves_per_window",
                                           "resting_drain_firing", "resting_drain_moves",
                                           "resting_drain_per_window", "thread_avg_mean")},
             "paths": {k: {"shortest_hops": v["shortest_hops"], "threads_on_path": int(v["on_path"].sum())}
                       for k, v in paths.items()},
             "n_threads": int(edges.shape[0])}
        for c in CONDS:
            lives = [x for x in data[seed] if x["summary"]["learning"] == c]
            if not lives:
                continue
            s[c] = summarise(lives)
            s[f"credit_{c}"] = credit_report(lives, paths)
            s[f"control_{c}"] = gradient_of_control(lives, rng)
        summ[str(seed)] = s
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps({"label": "Stage 3 learning dev check, never counts",
                                                  "data": str(data_dir), "layouts": summ}, indent=1))
    if all(str(s) in summ and "on" in summ[str(s)] and "off" in summ[str(s)] for s in LAYOUTS):
        figures(data, summ)
    print(json.dumps(summ, indent=1)[:6000])


if __name__ == "__main__":
    main()
