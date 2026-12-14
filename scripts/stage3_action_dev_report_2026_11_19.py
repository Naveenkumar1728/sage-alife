# Stage 3: in development, no results claimed.
"""Numbers and figures for the 19 Nov (second message) Stage 3 action-credit dev check
(dev only, never counts).

  python scripts/stage3_action_dev_report_2026_11_19.py [run folder]

Per layout and condition (learning on / off; twins share layout, start and world seed):
lifetimes (paired on - off, with a bootstrap interval over pairs; lives at the cap are cut
there, so differences are floors), meals, food lost to the tank cap, points lost to damage,
move rate, the share of moves toward the food while food is out (whole life, first and second
half), learned strengths; where the meal credit lands (REPORTED ONLY): mean credit per thread
on threads short (<= 3 hops) only on the same-side path (food-side input -> the output that
moves Sage toward the food) and only on the crossed path, divided by the mean |credit| per
thread, with the learning-off twins (credit counted, never applied) as the control; and the
gradient of control (REPORTED ONLY; C > 0 shows Sage's actions affect things, not that Sage
knows it). Writes reports/stage3_action_dev_2026-11-19/.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

from sage import stage3 as s3  # noqa: E402
import stage3_learning_dev_report_2026_11_19 as base  # noqa: E402  (load, paths, gradient of control)

LAYOUTS = base.LAYOUTS
CONDS = ("on", "off")
# reference categorical palette (dataviz skill, references/palette.md), slots 1 and 2; slot 3 and 7 for paths
COLORS = {"on": "#eb6834", "off": "#2a78d6"}
PATH_COLORS = {"same": "#1baf7a", "crossed": "#6250d6"}
INK, INK2 = "#0b0b0b", "#52514e"
OUT = REPO / "reports" / "stage3_action_dev_2026-11-19"
F = base.F
L_ = base.L_
SEED = 20261120
N_BOOT_PAIRS = 10000
CI = (0.025, 0.975)


def load(data: Path) -> dict:
    out = base.load(data)
    for seed in LAYOUTS:
        for x in out[seed]:
            f = data / f"layout{seed}" / f"pair{x['summary']['pair']:02d}_{x['summary']['learning']}"
            with np.load(f / "damage.npz") as z:
                x["dead_points"] = z["dead_points"].copy()
            x["cap"] = json.loads((f / "config.json").read_text())["cap_windows"]
    return out


def toward_food(life: dict) -> dict:
    win = life["window"]
    mv, side, ev = win[:, F["move"]], win[:, F["food_side"]], win[:, F["event"]]
    ok = (side != s3.STILL) & (mv != s3.STILL) & (ev != s3.EV_DEATH)
    idx = np.flatnonzero(ok)
    half = win.shape[0] // 2

    def share(m):
        return float(np.mean(mv[m] == side[m])) if m.sum() else float("nan")

    first = ok & (np.arange(win.shape[0]) < half)
    second = ok & (np.arange(win.shape[0]) >= half)
    return {"n": int(idx.size), "all": share(ok), "first_half": share(first), "second_half": share(second)}


def credit_scores(lives: list, paths: dict) -> dict:
    """Mean meal credit per thread on same-side-only and crossed-only short threads / mean |credit|."""
    out = {}
    for side in ("L", "R"):
        c = sum(x["learning_end"][f"credit_meal_{side}"] for x in lives)
        other = "R" if side == "L" else "L"
        same = paths[f"input_{side}->output_{side}"]["on_path"]
        crossed = paths[f"input_{side}->output_{other}"]["on_path"]
        scale = float(np.abs(c).mean())
        if scale == 0.0:
            out[side] = {"meals": 0}
            continue
        out[side] = {"same": float(c[same & ~crossed].mean() / scale), "crossed": float(c[crossed & ~same].mean() / scale),
                     "all": float(c.mean() / scale), "n_same": int((same & ~crossed).sum()),
                     "n_crossed": int((crossed & ~same).sum())}
    sides = [v for v in out.values() if "same" in v]
    out["mean"] = {k: float(np.mean([v[k] for v in sides])) for k in ("same", "crossed")} if sides else {}
    return out


def paired(data: dict, rng) -> dict:
    """On - off life length over all twin pairs, with a bootstrap interval over pairs."""
    rows = []
    for seed in LAYOUTS:
        by = {(x["summary"]["pair"], x["summary"]["learning"]): x for x in data[seed]}
        for p in sorted({k[0] for k in by}):
            if (p, "on") in by and (p, "off") in by:
                on, off = by[(p, "on")]["summary"], by[(p, "off")]["summary"]
                rows.append((seed, p, on["lived_windows"], off["lived_windows"], on["meals"], off["meals"],
                             on["died"], off["died"]))
    if not rows:
        return {}
    r = np.array([row[2:6] for row in rows], np.float64)
    diff = r[:, 0] - r[:, 1]
    boots = np.array([diff[rng.integers(0, diff.size, diff.size)].mean() for _ in range(N_BOOT_PAIRS)])
    ratio = [r[k, 0].sum() / r[k, 1].sum() for k in (rng.integers(0, diff.size, diff.size) for _ in range(N_BOOT_PAIRS))]
    # exact two-sided sign-flip test: with few pairs the percentile bootstrap interval runs too narrow
    signs = np.array(list(itertools.product((-1.0, 1.0), repeat=diff.size)))
    flip_p = float(np.mean(np.abs((signs * diff).mean(axis=1)) >= abs(diff.mean()) - 1e-12))
    return {"pairs": len(rows), "rows": [list(map(lambda v: v if not isinstance(v, np.generic) else v.item(), row))
                                         for row in rows],
            "sign_flip_p": flip_p,
            "mean_life_on": float(r[:, 0].mean()), "mean_life_off": float(r[:, 1].mean()),
            "mean_diff": float(diff.mean()), "diff_ci95": [float(np.quantile(boots, CI[0])), float(np.quantile(boots, CI[1]))],
            "ratio": float(r[:, 0].sum() / r[:, 1].sum()),
            "ratio_ci95": [float(np.quantile(ratio, CI[0])), float(np.quantile(ratio, CI[1]))],
            "on_longer": int((diff > 0).sum()), "off_longer": int((diff < 0).sum()), "equal": int((diff == 0).sum()),
            "meals_on": int(r[:, 2].sum()), "meals_off": int(r[:, 3].sum()),
            "died_on": int(sum(row[6] for row in rows)), "died_off": int(sum(row[7] for row in rows))}


def survival(lives: list, cap: int):
    """Share still alive after each window (Kaplan-Meier with lives at the cap censored there)."""
    t = np.array([x["summary"]["lived_windows"] for x in lives])
    d = np.array([x["summary"]["died"] for x in lives])
    grid = np.arange(cap + 1)
    s, out = 1.0, []
    for g in grid:
        at_risk = int((t >= g).sum())
        deaths = int(((t == g) & d).sum())
        if at_risk:
            s *= 1 - deaths / at_risk
        out.append(s)
    return grid, np.array(out)


# ---------------------------------------------------------------- figures (paper-ready)

def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                         "xtick.color": INK2, "ytick.color": INK2, "axes.linewidth": 0.6,
                         "lines.linewidth": 2.0, "legend.frameon": False, "figure.dpi": 150,
                         "savefig.bbox": "tight", "pdf.fonttype": 42})
    return plt


def _save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=300)
    fig.savefig(OUT / f"{name}.pdf")
    _plt().close(fig)


def _panel(ax, letter):
    ax.text(-0.14, 1.04, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", color=INK, va="bottom")


def figures(data: dict, summ: dict, pair: dict) -> None:
    plt = _plt()
    cap = max(x["cap"] for s in LAYOUTS for x in data[s])

    # fig 1: (a) paired lifetimes, (b) survival curves
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.7), gridspec_kw={"width_ratios": [1.15, 1]})
    for i, seed in enumerate(LAYOUTS):
        by = {(x["summary"]["pair"], x["summary"]["learning"]): x["summary"] for x in data[seed]}
        ps = sorted({k[0] for k in by})
        off = np.linspace(-0.08, 0.08, len(ps))
        for k, p in enumerate(ps):
            xs = (i - 0.17 + off[k], i + 0.17 + off[k])
            ys = (by[(p, "on")]["lived_windows"], by[(p, "off")]["lived_windows"])
            a.plot(xs, ys, color="#c3c2b7", lw=0.8, zorder=1)
            for x_, y_, c in zip(xs, ys, CONDS):
                capped = not by[(p, c)]["died"]
                a.scatter([x_], [y_], s=22, zorder=2, color="white" if capped else COLORS[c], edgecolor=COLORS[c],
                          linewidth=1.4)
    a.axhline(cap, color=INK2, lw=0.6, ls=":")
    a.text(-0.45, cap, "life cap", color=INK2, fontsize=7, va="bottom", ha="left")
    a.set_xticks(range(len(LAYOUTS)), [f"layout {s}" for s in LAYOUTS])
    a.set_xlim(-0.5, len(LAYOUTS) - 0.5)
    a.set_ylabel("life length (move windows)")
    a.scatter([], [], s=22, color=COLORS["on"], label="learning on")
    a.scatter([], [], s=22, color=COLORS["off"], label="learning off")
    a.scatter([], [], s=22, color="white", edgecolor=INK2, label="reached cap (alive)")
    a.legend(fontsize=7, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, handletextpad=0.2, columnspacing=0.8)
    _panel(a, "a")
    for c in CONDS:
        lives = [x for s in LAYOUTS for x in data[s] if x["summary"]["learning"] == c]
        g, sv = survival(lives, cap)
        b.step(g, sv, where="post", color=COLORS[c], label=f"learning {c} (n = {len(lives)})")
    b.set(xlabel="move window", ylabel="share of lives still alive", ylim=(0, 1.02), xlim=(0, cap))
    b.legend(fontsize=7, loc="lower left")
    if pair:
        b.text(0.98, 0.97, f"on/off mean life {pair['ratio']:.2f}x\n95% CI {pair['ratio_ci95'][0]:.2f}-"
                           f"{pair['ratio_ci95'][1]:.2f} ({pair['pairs']} pairs)\n"
                           f"exact sign-flip p = {pair['sign_flip_p']:.3f}",
               transform=b.transAxes, ha="right", va="top", fontsize=7, color=INK)
    _panel(b, "b")
    fig.tight_layout()
    _save(fig, "fig1_lifetimes")

    # fig 2: toward-food share of moves, first vs second half of life
    fig, ax = plt.subplots(figsize=(3.6, 2.6))
    for j, c in enumerate(CONDS):
        first = np.array([toward_food(x)["first_half"] for s in LAYOUTS for x in data[s] if x["summary"]["learning"] == c])
        second = np.array([toward_food(x)["second_half"] for s in LAYOUTS for x in data[s] if x["summary"]["learning"] == c])
        xs = np.array([0, 1]) + (j - 0.5) * 0.12
        for f_, s_ in zip(first, second):
            ax.plot(xs, (f_, s_), color=COLORS[c], alpha=0.25, lw=0.8)
        ax.plot(xs, (np.nanmean(first), np.nanmean(second)), color=COLORS[c], marker="o", ms=5, label=f"learning {c}")
    ax.axhline(0.5, color=INK2, lw=0.6, ls=":")
    ax.text(1.45, 0.503, "chance", color=INK2, fontsize=7, va="bottom", ha="right")
    ax.set_xticks([0, 1], ["first half\nof life", "second half\nof life"])
    ax.set_xlim(-0.3, 1.45)
    ax.set_ylabel("moves toward the food\n(share, while food is out)")
    ax.legend(fontsize=7, loc="upper left")
    _save(fig, "fig2_toward_food")

    # fig 3: where meal credit lands, same-side vs crossed, learning on and off
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.6), sharey=True)
    for ax, c, letter in zip(axs, CONDS, "ab"):
        x = np.arange(len(LAYOUTS))
        for k, (path, dx) in enumerate((("same", -0.19), ("crossed", 0.19))):
            vals = [summ[str(s)][f"credit_{c}"]["mean"].get(path, np.nan) for s in LAYOUTS]
            ax.bar(x + dx, vals, 0.36, color=PATH_COLORS[path],
                   label={"same": "same-side path (food input -> output toward food)",
                          "crossed": "crossed path (food input -> other output)"}[path] if c == "on" else None)
        ax.axhline(0, color=INK2, lw=0.6)
        ax.set_xticks(x, [f"layout {s}" for s in LAYOUTS])
        ax.set_title(f"learning {c}" + (" (credit counted, never applied)" if c == "off" else ""), fontsize=8,
                     color=INK)
        _panel(ax, letter)
    axs[0].set_ylabel("meal credit per thread\n/ mean |credit| per thread")
    fig.legend(fontsize=7, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    fig.tight_layout()
    _save(fig, "fig3_credit_paths")

    # fig 4: learned strength over life (learning on)
    fig, axs = plt.subplots(len(LAYOUTS), 1, figsize=(7.0, 4.8), sharex=True)
    for ax, seed in zip(axs, LAYOUTS):
        for x in data[seed]:
            if x["summary"]["learning"] != "on":
                continue
            lg = x["learn"][:x["summary"]["lived_windows"]]
            lg = lg[:int(np.sum(lg[:, L_["strength_mean"]] > 0))]
            t = np.arange(lg.shape[0]) + 1
            m, sd = lg[:, L_["strength_mean"]], lg[:, L_["strength_sd"]]
            ax.plot(t, sd, color=COLORS["on"], lw=1.0, alpha=0.9)
            eat = x["window"][:lg.shape[0], F["event"]] == s3.EV_EAT
            ax.plot(t[eat], sd[eat], "o", ms=2.5, color=INK, zorder=3)
        ax.set_ylabel(f"layout {seed}\nspread (sd)")
    axs[0].set_title("Learned thread strength, learning on: spread across threads over each life (dots: meals)",
                     fontsize=8, color=INK, loc="left")
    axs[-1].set_xlabel("move window")
    fig.tight_layout()
    _save(fig, "fig4_strength_spread")


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    data_dir = Path(argv[0]) if argv else REPO / "runs" / "stage3_action_dev"
    data = load(data_dir)
    rng = np.random.default_rng(SEED)
    summ = {}
    for seed in LAYOUTS:
        if not data[seed]:
            continue
        n, region, names, edges = base.layout_graph(seed, data_dir)
        paths = base.path_threads(n, region, names, edges)
        top = json.loads((data_dir / f"layout{seed}" / "topup" / "summary.json").read_text())
        s = {"resting_drain_per_window": top["resting_drain_per_window"]}
        for c in CONDS:
            lives = [x for x in data[seed] if x["summary"]["learning"] == c]
            if not lives:
                continue
            s[c] = base.summarise(lives)
            s[c]["points_dead"] = [x["summary"]["points_dead"] for x in lives]
            s[c]["food_wasted"] = [x["summary"]["food_wasted"] for x in lives]
            s[c]["toward_food"] = [toward_food(x) for x in lives]
            s[f"credit_{c}"] = credit_scores(lives, paths)
            s[f"control_{c}"] = base.gradient_of_control(lives, rng)
        summ[str(seed)] = s
    pair = paired(data, rng)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps({"label": "Stage 3 action-credit dev check, never counts",
                                                  "data": str(data_dir), "paired": pair, "layouts": summ}, indent=1))
    if all(str(s) in summ and "on" in summ[str(s)] and "off" in summ[str(s)] for s in LAYOUTS):
        figures(data, summ, pair)
    print(json.dumps(pair, indent=1))


if __name__ == "__main__":
    main()
