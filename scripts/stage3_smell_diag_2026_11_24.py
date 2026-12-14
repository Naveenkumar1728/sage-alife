# Stage 3: in development, no results claimed.
"""Diagnostics of 24 Nov 2026 (dev only, never counts; no new runs): on the 24 lives of the
19 Nov action-credit dev check.

  python scripts/stage3_smell_diag_2026_11_24.py [run folder]

1. How much the food-side smell reaches each region pair. Per move window with food out, the
   lateral index of a left/right region pair is (X_food_side - X_other) / (X_L + X_R): +1 when only
   the food side fires, 0 when both fire equally. For the outputs, index > 0 is exactly "the move
   goes toward the food" (§3.33 move rule). Reported per life, for inputs and outputs, by food
   distance, learning on vs off, first vs second half of life; with the same index in windows with
   no food (where it must be 0 on average) as the noise scale.
2. Why learning-on lives ate more without better-aimed moves: food episodes (spawn -> eat or
   vanish), find rate per episode, the first move of each episode, move persistence, and a
   random-walk model that uses only each condition's measured toward-rate and persistence.

Writes reports/stage3_smell_diag_2026-11-24/summary.json and figures.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from sage import stage3 as s3  # noqa: E402

LAYOUTS = (101, 102, 103)
PAIRS = 4
CONDS = ("on", "off")
OUT = REPO / "reports" / "stage3_smell_diag_2026-11-24"
SEED = 20261124
N_SIM = 200_000
COLORS = {"on": "#eb6834", "off": "#2a78d6"}
INK, INK2 = "#0b0b0b", "#52514e"


def load(data: Path) -> list[dict]:
    lives = []
    for lay in LAYOUTS:
        names = json.loads((data / f"layout{lay}" / "pair00_on" / "layout.json").read_text())["region_names"]
        for p in range(PAIRS):
            for c in CONDS:
                f = data / f"layout{lay}" / f"pair{p:02d}_{c}"
                with np.load(f / "series.npz", allow_pickle=True) as z:
                    fields = [str(x) for x in z["window_fields"]]
                    win, reg = z["window"].copy(), z["region_counts"].copy()
                summ = json.loads((f / "summary.json").read_text())
                n = summ["lived_windows"]
                wb = int(json.loads((f / "config.json").read_text()).get("window_bins", 0)) or summ["lived_bins"] // n
                full = min(n, reg.shape[0] // wb)
                per_win = reg[: full * wb].reshape(full, wb, -1).sum(1)
                lives.append({"layout": lay, "pair": p, "cond": c, "win": win[:n], "F": {k: i for i, k in enumerate(fields)},
                              "reg": per_win, "R": {k: i for i, k in enumerate(names)}, "summary": summ})
    return lives


def lateral(life: dict, a: str, b: str) -> np.ndarray:
    """(b - a) / (a + b) per window: + when the right-hand region fires more."""
    x, y = life["reg"][:, life["R"][a]].astype(float), life["reg"][:, life["R"][b]].astype(float)
    tot = x + y
    return np.divide(y - x, tot, out=np.zeros_like(tot), where=tot > 0)


def smell_link(life: dict) -> dict:
    w, F = life["win"], life["F"]
    n = life["reg"].shape[0]
    side, dist, ev = w[:n, F["food_side"]], w[:n, F["distance"]], w[:n, F["event"]]
    ok = ev != s3.EV_DEATH
    food = ok & (side != s3.STILL)
    none = ok & (side == s3.STILL)
    out = {"n_food": int(food.sum()), "n_none": int(none.sum())}
    for name, (a, b) in {"input": ("input_L", "input_R"), "output": ("output_L", "output_R")}.items():
        idx = lateral(life, a, b)
        toward = idx * side                      # + : the food side fires more
        out[name] = {"toward": float(toward[food].mean()), "noise_sd": float(idx[none].std()),
                     "no_food_mean": float(idx[none].mean()),
                     "by_distance": {int(d): float(toward[food & (dist == d)].mean()) for d in (1, 2, 3)
                                     if (food & (dist == d)).any()}}
        half = n // 2
        t = np.arange(n)
        out[name]["first_half"] = float(toward[food & (t < half)].mean()) if (food & (t < half)).any() else np.nan
        out[name]["second_half"] = float(toward[food & (t >= half)].mean()) if (food & (t >= half)).any() else np.nan
        # how much one window's output lean predicts the next, food or not: a slow internal drift
        out[name]["lag1_corr"] = float(np.corrcoef(idx[ok][:-1], idx[ok][1:])[0, 1])
    # the move itself, for comparison with the output index
    mv = w[:n, F["move"]]
    m = food & (mv != s3.STILL)
    out["move_toward"] = float(np.mean(mv[m] == side[m]))
    out["smell_share_of_input_firing"] = float(
        w[:n, F["smell_pokes"]][food].sum() / max(1, life["reg"][food][:, [life["R"]["input_L"], life["R"]["input_R"]]].sum()))
    return out


def episodes(life: dict) -> list[dict]:
    w, F = life["win"], life["F"]
    ev, mv, side = w[:, F["event"]], w[:, F["move"]], w[:, F["food_side"]]
    eps, start = [], None
    for t in range(len(w)):
        if ev[t] == s3.EV_SPAWN:
            start = t + 1                      # the food is out from the next window on
        elif start is not None and ev[t] in (s3.EV_EAT, s3.EV_VANISH):
            sd = side[start]
            moves = mv[start:t + 1]
            prev = mv[start - 1] if start >= 1 else s3.STILL
            eps.append({"found": ev[t] == s3.EV_EAT, "side": int(sd), "n": int(t + 1 - start),
                        "first_toward": bool(moves[0] == sd), "prev_toward": bool(prev == sd),
                        "toward_share": float(np.mean(moves == sd))})
            start = None
        elif ev[t] == s3.EV_DEATH:
            start = None
    return eps


def persistence(life: dict) -> float:
    mv = life["win"][:, life["F"]["move"]]
    mv = mv[mv != s3.STILL]
    return float(np.mean(mv[1:] == mv[:-1]))


def walk_find_rate(p_toward: float, rho: float, p_prev: float, rng, n=N_SIM) -> float:
    """Find rate of a two-state walker: the first move follows the move before spawn with
    probability rho (that move was toward with probability p_prev), else is toward with
    p_toward; later moves repeat the last with probability rho, else toward with p_toward
    (so the long-run toward rate stays p_toward). Food at 3 steps; 10 windows to reach it."""
    prev = np.where(rng.random(n) < p_prev, 1, -1)
    pos = np.zeros(n, int)
    found = np.zeros(n, bool)
    for _ in range(s3.TIME_LIMIT_WINDOWS):
        keep = rng.random(n) < rho
        fresh = np.where(rng.random(n) < p_toward, 1, -1)
        step = np.where(keep, prev, fresh)
        pos += np.where(found, 0, step)
        found |= pos == s3.FOOD_DISTANCE
        prev = step
    return float(found.mean())


def flip_p(d: np.ndarray) -> float:
    d = np.asarray(d, float)
    signs = np.array(list(itertools.product((-1.0, 1.0), repeat=d.size)))
    return float(np.mean(np.abs((signs * d).mean(1)) >= abs(d.mean()) - 1e-12))


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    data = Path(argv[0]) if argv else REPO / "runs" / "stage3_action_dev"
    lives = load(data)
    rng = np.random.default_rng(SEED)
    per = [dict(layout=x["layout"], pair=x["pair"], cond=x["cond"], **smell_link(x)) for x in lives]

    res = {"label": "Stage 3 smell diagnostics, 24 Nov 2026, dev only, never counts", "data": str(data)}
    # 1. the smell -> region link
    link = {}
    for c in CONDS:
        r = [x for x in per if x["cond"] == c]
        link[c] = {reg: {"toward_mean": float(np.mean([x[reg]["toward"] for x in r])),
                         "toward_per_life": [round(x[reg]["toward"], 4) for x in r],
                         "noise_sd": float(np.mean([x[reg]["noise_sd"] for x in r])),
                         "no_food_mean": float(np.mean([x[reg]["no_food_mean"] for x in r])),
                         "by_distance": {d: float(np.nanmean([x[reg]["by_distance"].get(d, np.nan) for x in r]))
                                         for d in (1, 2, 3)},
                         "first_half": float(np.nanmean([x[reg]["first_half"] for x in r])),
                         "second_half": float(np.nanmean([x[reg]["second_half"] for x in r])),
                         "lag1_corr": float(np.mean([x[reg]["lag1_corr"] for x in r])),
                         "p_vs_zero": flip_p(np.array([x[reg]["toward"] for x in r]))}
                   for reg in ("input", "output")}
        link[c]["move_toward"] = float(np.mean([x["move_toward"] for x in r]))
        link[c]["smell_share_of_input_firing"] = float(np.mean([x["smell_share_of_input_firing"] for x in r]))
    on = np.array([x["output"]["toward"] for x in per if x["cond"] == "on"])
    off = np.array([x["output"]["toward"] for x in per if x["cond"] == "off"])
    link["output_on_minus_off"] = {"mean": float((on - off).mean()), "p_pairs": flip_p(on - off)}
    res["smell_link"] = link
    res["per_life"] = per

    # 2. episodes, persistence, and the walk model
    ep = {}
    for c in CONDS:
        L = [x for x in lives if x["cond"] == c]
        es = [e for x in L for e in episodes(x)]
        rho = float(np.mean([persistence(x) for x in L]))
        moves = np.concatenate([x["win"][:, x["F"]["move"]] for x in L])
        sides = np.concatenate([x["win"][:, x["F"]["food_side"]] for x in L])
        m = (sides != s3.STILL) & (moves != s3.STILL)
        p_t = float(np.mean(moves[m] == sides[m]))
        p_first = float(np.mean([e["first_toward"] for e in es]))
        p_prev = float(np.mean([e["prev_toward"] for e in es]))
        ep[c] = {"episodes": len(es), "found": int(sum(e["found"] for e in es)),
                 "find_rate": float(np.mean([e["found"] for e in es])),
                 "first_move_toward": p_first, "move_before_spawn_toward": p_prev,
                 "persistence": rho, "persistence_per_life": [round(persistence(x), 4) for x in L],
                 "toward_all_food_windows": p_t,
                 "find_rate_found_vs_first": {
                     "first_toward": float(np.mean([e["found"] for e in es if e["first_toward"]])),
                     "first_away": float(np.mean([e["found"] for e in es if not e["first_toward"]]))},
                 "mean_toward_share_found": float(np.mean([e["toward_share"] for e in es if e["found"]])),
                 "mean_toward_share_missed": float(np.mean([e["toward_share"] for e in es if not e["found"]])),
                 "model_no_persistence": walk_find_rate(0.5, 0.0, 0.5, rng),
                 "model_own_persistence": walk_find_rate(0.5, max(0.0, 2 * rho - 1), 0.5, rng),
                 "model_own_rates": walk_find_rate(p_first, max(0.0, 2 * rho - 1), p_prev, rng)}
    # find rate per twin pair, on - off
    def fr(x):
        e = episodes(x)
        return np.mean([q["found"] for q in e]) if e else np.nan
    by = {(x["layout"], x["pair"], x["cond"]): x for x in lives}
    d_find = np.array([fr(by[(l_, p, "on")]) - fr(by[(l_, p, "off")]) for l_ in LAYOUTS for p in range(PAIRS)])
    d_pers = np.array([persistence(by[(l_, p, "on")]) - persistence(by[(l_, p, "off")]) for l_ in LAYOUTS for p in range(PAIRS)])
    ep["pairs"] = {"find_rate_diff_mean": float(np.nanmean(d_find)), "find_rate_p": flip_p(d_find[~np.isnan(d_find)]),
                   "persistence_diff_mean": float(d_pers.mean()), "persistence_p": flip_p(d_pers),
                   "corr_find_vs_persistence_diff": float(np.corrcoef(d_find, d_pers)[0, 1])}
    # all 24 lives: does a life's persistence go with its find rate?
    pers_all = np.array([persistence(x) for x in lives])
    find_all = np.array([fr(x) for x in lives])
    ep["corr_find_vs_persistence_lives"] = float(np.corrcoef(pers_all, find_all)[0, 1])
    res["episodes"] = ep

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(res, indent=1, default=float))
    figures(per, lives)
    print(json.dumps({k: v for k, v in res.items() if k != "per_life"}, indent=1, default=float))


def figures(per: list, lives: list) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 0.6,
                         "legend.frameon": False, "savefig.bbox": "tight", "pdf.fonttype": 42})
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.7), sharey=True)
    for ax, reg, letter in zip(axs, ("input", "output"), "ab"):
        for j, c in enumerate(CONDS):
            for k, d in enumerate((3, 2, 1)):
                vals = [x[reg]["by_distance"].get(d, np.nan) for x in per if x["cond"] == c]
                xs = k + (j - 0.5) * 0.28 + np.linspace(-0.06, 0.06, len(vals))
                ax.scatter(xs, vals, s=9, color=COLORS[c], alpha=0.55, linewidth=0)
                ax.plot([k + (j - 0.5) * 0.28 - 0.1, k + (j - 0.5) * 0.28 + 0.1], [np.nanmean(vals)] * 2,
                        color=COLORS[c], lw=2.2, label=f"learning {c}" if k == 0 else None)
        noise = np.mean([x[reg]["noise_sd"] for x in per])
        ax.axhspan(-noise, noise, color="#c3c2b7", alpha=0.35, lw=0)
        ax.axhline(0, color=INK2, lw=0.6)
        ax.set_xticks(range(3), ["3 steps\n(weak smell)", "2 steps", "1 step\n(strong smell)"])
        ax.set_title({"input": "input regions", "output": "output regions (decide the move)"}[reg], fontsize=8, color=INK)
        ax.text(-0.14, 1.04, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", color=INK, va="bottom")
    axs[0].set_ylabel("lean toward the food side\n(food side - other) / both")
    axs[0].legend(fontsize=7, loc="upper left")
    axs[1].text(2.45, noise, "window-to-window\nspread with no food", fontsize=6.5, color=INK2, ha="right", va="bottom")
    fig.tight_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "fig1_smell_lean.png", dpi=300)
    fig.savefig(OUT / "fig1_smell_lean.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
