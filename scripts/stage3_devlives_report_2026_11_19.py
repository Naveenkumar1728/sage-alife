# Stage 3: in development, no results claimed.
"""Numbers and figures for the 19 Nov Stage 3 dev lives (dev only, never counts).

  python scripts/stage3_devlives_report_2026_11_19.py [run folder]

Per layout: how often Sage moves (and how often it ties), how often it finds food, and how
long its lives last, next to two references:
  * the luck table (a walker that moves every window, 50/50, food 3 steps, 10 windows);
  * a random mover matched to the layout's measured move rate (the author, 19 Nov), with the
    same world timing, the same firing drain per window as the layout's lives, the same move
    cost, food value, death at zero and cap. Simulated, 20,000 lives per layout, seed 20261119.
Writes reports/stage3_devlives_2026-11-19/ (summary.json, fig1-fig3 as PNG and PDF).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from sage import stage3 as s3  # noqa: E402

LAYOUTS = (101, 102, 103)
COLORS = ("#1f77b4", "#d62728", "#2ca02c")
OUT = REPO / "reports" / "stage3_devlives_2026-11-19"
F = {k: i for i, k in enumerate(s3.WINDOW_FIELDS)}
MOVER_LIVES = 20000
MOVER_SEED = 20261119


def load(data: Path) -> dict:
    out = {}
    for seed in LAYOUTS:
        lives = []
        for f in sorted((data / f"layout{seed}").glob("life*")):
            if not (f / "summary.json").is_file():
                continue
            with np.load(f / "series.npz") as z:
                win = z["window"].copy()
            cfg = json.loads((f / "config.json").read_text())
            lives.append({"summary": json.loads((f / "summary.json").read_text()), "window": win,
                          "firing_cost": cfg["params"]["firing_cost"], "cap": cfg["cap_windows"],
                          "gap": cfg["params"]["gap_windows"], "W": cfg["params"]["window_bins"]})
        out[seed] = lives
    return out


def luck(p_move: float, d: int = s3.FOOD_DISTANCE, T: int = s3.TIME_LIMIT_WINDOWS) -> float:
    """Exact chance that a walker (each window: move with probability p, left or right 50/50)
    reaches a point d steps away within T windows."""
    dist = {0: 1.0}
    hit = 0.0
    for _ in range(T):
        nxt: dict[int, float] = {}
        for x, pr in dist.items():
            for dx, q in ((0, 1 - p_move), (-1, p_move / 2), (1, p_move / 2)):
                if q == 0:
                    continue
                y = x + dx
                if abs(y) == d and y == d:
                    hit += pr * q
                else:
                    nxt[y] = nxt.get(y, 0.0) + pr * q
        dist = nxt
    return hit


def random_mover(p_move: float, drain: float, cap: int, gap: int, rng: np.random.Generator, n: int) -> dict:
    """The World's own order per window: firing drain over the window (death at zero), then the
    move (cost), eating, vanishing, the next food; death checked again after the move."""
    life = np.zeros(n, np.int64)
    meals = np.zeros(n, np.int64)
    foods = np.zeros(n, np.int64)
    vanished = np.zeros(n, np.int64)
    died = np.zeros(n, bool)
    for i in range(n):
        e, pos, food, age, g = s3.SETPOINT, 0, None, 0, gap
        for w in range(cap):
            e -= drain
            if e <= s3.DEATH_LEVEL:
                died[i] = True
                life[i] = w + 1
                break
            mv = 0
            if rng.random() < p_move:
                mv = -1 if rng.random() < 0.5 else 1
            if mv:
                pos += mv
                e -= s3.MOVE_COST
            if food is not None:
                if food == pos:
                    e += s3.FOOD_VALUE
                    meals[i] += 1
                    food, g = None, gap
                else:
                    age += 1
                    if age >= s3.TIME_LIMIT_WINDOWS:
                        food, g = None, gap
                        vanished[i] += 1
            else:
                g -= 1
                if g <= 0:
                    food, age = pos + (-1 if rng.random() < 0.5 else 1) * s3.FOOD_DISTANCE, 0
                    foods[i] += 1
            if e <= s3.DEATH_LEVEL:
                died[i] = True
                life[i] = w + 1
                break
        else:
            life[i] = cap
    return {"lived_windows": life, "meals": meals, "foods": foods, "vanished": vanished, "died": died}


def summarise(lives: list, rng: np.random.Generator) -> dict:
    lived = np.array([x["summary"]["lived_windows"] for x in lives])
    died = np.array([x["summary"]["died"] for x in lives])
    moves = sum(x["summary"]["moves_left"] + x["summary"]["moves_right"] for x in lives)
    left = sum(x["summary"]["moves_left"] for x in lives)
    ties = sum(x["summary"]["ties"] for x in lives)
    # a window is decided unless Sage died inside it (before the move); a death at a window's end
    # (after its move) still leaves that window decided
    decided = sum(x["window"].shape[0] - int(x["summary"]["died"] and x["summary"]["lived_bins"] % x["W"] != 0)
                  for x in lives)
    meals = sum(x["summary"]["meals"] for x in lives)
    resolved = sum(x["summary"]["meals"] + x["summary"]["vanished"] for x in lives)
    appeared = sum(x["summary"]["foods_appeared"] for x in lives)
    # firing drain per window, from the lives themselves
    drain = float(np.mean([x["firing_cost"] * x["summary"]["firings"] / (x["summary"]["lived_bins"] / x["W"])
                           for x in lives]))
    p_move = moves / decided
    cap, gap = lives[0]["cap"], lives[0]["gap"]
    mover = random_mover(p_move, drain, cap, gap, rng, MOVER_LIVES)
    # as for Sage: meals over foods resolved (eaten or vanished); a food still out at death is not counted
    mover_resolved_share = float(mover["meals"].sum() / max((mover["meals"] + mover["vanished"]).sum(), 1))
    return {
        "lives": len(lives), "died": int(died.sum()), "reached_cap": int((~died).sum()),
        "lived_windows": lived.tolist(), "lived_windows_median": float(np.median(lived)),
        "lived_windows_range": [int(lived.min()), int(lived.max())],
        "move_rate": p_move, "tie_rate": ties / decided, "left_share_of_moves": left / max(moves, 1),
        "windows_decided": decided, "foods_appeared": appeared, "foods_resolved": resolved, "meals": meals,
        "found_share": meals / max(resolved, 1),
        "luck_table_every_window": luck(1.0), "luck_at_measured_move_rate": luck(p_move),
        "firing_drain_per_window": drain,
        "random_mover": {"lives": MOVER_LIVES, "move_rate": p_move,
                         "lived_windows_median": float(np.median(mover["lived_windows"])),
                         "lived_windows_q10_q90": [float(np.quantile(mover["lived_windows"], 0.1)),
                                                   float(np.quantile(mover["lived_windows"], 0.9))],
                         "died_share": float(mover["died"].mean()),
                         "found_share": mover_resolved_share,
                         "lived_windows_sample": mover["lived_windows"][:2000].tolist()},
    }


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


def figures(data: dict, summ: dict) -> None:
    plt = _plt()
    fig, ax = plt.subplots(figsize=(4.2, 2.8))
    for i, (c, seed) in enumerate(zip(COLORS, LAYOUTS)):
        s = summ.get(str(seed))
        if not s:
            continue
        mv = np.array(s["random_mover"]["lived_windows_sample"])
        parts = ax.violinplot([mv], positions=[i], widths=0.7, showextrema=False)
        for b in parts["bodies"]:
            b.set_facecolor("0.85")
            b.set_alpha(1)
        x = i + (np.random.default_rng(0).random(len(s["lived_windows"])) - 0.5) * 0.25
        ax.plot(x, s["lived_windows"], "o", color=c, ms=3.5)
    ax.set_xticks(range(len(LAYOUTS)), [f"layout {s}" for s in LAYOUTS])
    ax.set(ylabel="life length (move windows)",
           title="Lives, learning off (dots) vs a random mover at the same move rate (grey)")
    ax.title.set_fontsize(8)
    _save(fig, "fig1_lifetimes")

    fig, ax = plt.subplots(figsize=(4.2, 2.8))
    for i, (c, seed) in enumerate(zip(COLORS, LAYOUTS)):
        s = summ.get(str(seed))
        if not s:
            continue
        ax.bar(i - 0.2, s["found_share"], 0.35, color=c, label="Sage, learning off" if i == 0 else None)
        ax.bar(i + 0.2, s["random_mover"]["found_share"], 0.35, color="0.7",
               label="random mover" if i == 0 else None)
    ax.axhline(summ[str(LAYOUTS[0])]["luck_table_every_window"], color="k", ls="--", lw=0.8,
               label="luck table (moves every window)")
    ax.set_xticks(range(len(LAYOUTS)), [f"layout {s}" for s in LAYOUTS])
    ax.set(ylabel="share of foods reached", title="Food found by chance")
    ax.legend(frameon=False, fontsize=7)
    _save(fig, "fig2_food_found")

    fig, ax = plt.subplots(len(LAYOUTS), 1, figsize=(7.2, 4.8), sharex=True)
    for a, c, seed in zip(ax, COLORS, LAYOUTS):
        for x in data[seed][:3]:
            win = x["window"]
            t = np.arange(win.shape[0]) + 1
            a.plot(t, win[:, F["energy"]], color=c, lw=0.8, alpha=0.9)
            eat = win[:, F["event"]] == s3.EV_EAT
            a.plot(t[eat], win[eat, F["energy"]], "^", color=c, ms=3)
        a.axhline(s3.DEATH_LEVEL, color="k", lw=0.6)
        a.set_ylabel(f"layout {seed}\nenergy")
    ax[-1].set_xlabel("move window")
    fig.suptitle("Energy in the first 3 lives per layout (triangles: meals; a life ends at zero)", fontsize=9)
    fig.tight_layout()
    _save(fig, "fig3_energy_traces")


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    data_dir = Path(argv[0]) if argv else REPO / "runs" / "stage3_devlives"
    data = load(data_dir)
    rng = np.random.default_rng(MOVER_SEED)
    summ = {}
    for seed in LAYOUTS:
        if data[seed]:
            s = summarise(data[seed], rng)
            summ[str(seed)] = s
    OUT.mkdir(parents=True, exist_ok=True)
    slim = {k: {kk: vv for kk, vv in v.items()} for k, v in summ.items()}
    for v in slim.values():
        v["random_mover"] = {k: x for k, x in v["random_mover"].items() if k != "lived_windows_sample"}
    (OUT / "summary.json").write_text(json.dumps({"label": "Stage 3 dev lives, never counts", "data": str(data_dir),
                                                  "layouts": slim}, indent=1))
    figures(data, summ)
    print(json.dumps(slim, indent=1))


if __name__ == "__main__":
    main()
