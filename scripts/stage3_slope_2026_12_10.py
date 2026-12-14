# Stage 3: in development, no results claimed.
"""Response slope of 1-hop points, from saved probe data (the author, 10 Dec 2026). **Dev only, never
counts; reads saved runs only, runs nothing.**

Declared before computing:
* Points: 1 hop from the nose ports (muscle ports excluded), as in the whisper measure.
* Input in a window = strikes from all thread neighbours (their firings in that window); nose
  input = strikes from nose neighbours (stage3_whisper_2026_12_06.py).
* Transfer slope (primary): for each point, (its mean firings per window with the food on its
  side - with the food on the other side) / (its mean nose input near - far); pooled as the sum of
  the numerators over the sum of the denominators. The food side is set by the world, so this is
  the firing a point adds per extra strike that the smell actually sends it.
* Window-to-window slope (secondary, labelled): within each point, the regression of its firings
  per window on its all-neighbour input per window (food windows, both centred on the point's own
  means), pooled. Confounded: a point's own firing also drives its neighbours.
* Ceiling: a point can fire at most once per rest period plus one step, i.e. window steps /
  (n_ref + 1) = 213 x 29 / 147 = 42.0 firings per window. Reported: mean firings per window of
  the 1-hop points, its share of the ceiling, and the share of point-windows at >= 90% of it.
* Runs: as the whisper measure (built rule at targets 0.45 / 0.25 / 0.15 with and without a2;
  plain sum without a2, a2 unsettled, a2 settled).
* Figure: firings per window against all-neighbour input per window (both relative to the
  point's own mean), binned, for the healthy-hum and near-silent runs, built and plain sum.

  python scripts/stage3_slope_2026_12_10.py <quiet probe run> <sum probe run> <a2 settle run>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage3_ports_probe_2026_11_25 as Q  # noqa: E402

LAYOUTS = (101, 102, 103)
SMELL = (1, 5)
BIN_STEPS, N_REF = 29, 146
REPORT = REPO / "reports" / "stage3_slope_2026-12-10"


def one(z, W: int) -> dict:
    lay_ = Q.layers(z)
    n = lay_.size
    p1 = np.flatnonzero(lay_ == 1)
    th = z["threads"].astype(np.int64)
    adj = np.zeros((n, n), np.int8)
    adj[th[:, 0], th[:, 1]] = 1
    adj[th[:, 1], th[:, 0]] = 1
    nose = np.zeros(n, bool)
    nose[np.r_[z["nose_L"], z["nose_R"]]] = True
    c = z["counts"].astype(float)
    side = z["side"].astype(int)
    food = side != 0
    ps = np.sign(z["x"][p1]).astype(int)
    near = (side[:, None] == ps[None, :]) & food[:, None]
    far = (side[:, None] == -ps[None, :]) & food[:, None]
    f = c[:, p1]
    sn = c @ (adj[:, p1] * nose[:, None])
    sa = c @ adj[:, p1]
    mean = lambda a, m: (a * m).sum(0) / m.sum(0)  # noqa: E731
    df, dn = mean(f, near) - mean(f, far), mean(sn, near) - mean(sn, far)
    fx, sx = f[food] - f[food].mean(0), sa[food] - sa[food].mean(0)
    ceiling = W * BIN_STEPS / (N_REF + 1)
    ff = f[food]
    return {"transfer_slope": float(df.sum() / dn.sum()), "window_slope": float((fx * sx).sum() / (sx * sx).sum()),
            "fire_per_window": float(ff.mean()), "ceiling_share": float(ff.mean() / ceiling),
            "share_near_ceiling": float((ff >= 0.9 * ceiling).mean()), "extra_nose_input": float(dn.mean()),
            "extra_firing": float(df.mean()), "input_per_window": float(sa[food].mean()),
            "xy": (sx.ravel() / max(sa[food].mean(), 1e-12), fx.ravel() / max(ff.mean(), 1e-12))}


def main(quiet: Path, sump: Path, a2: Path) -> None:
    conds = {"built, no calming, target 0.45": (quiet, "t0.45_none_x{m}"),
             "built, a2 (unsettled), target 0.45": (quiet, "t0.45_a2_x{m}"),
             "built, no calming, target 0.25": (quiet, "t0.25_none_x{m}"),
             "built, a2, target 0.25": (quiet, "t0.25_a2_x{m}"),
             "built, no calming, target 0.15": (quiet, "t0.15_none_x{m}"),
             "built, a2, target 0.15": (quiet, "t0.15_a2_x{m}"),
             "plain sum, no calming": (sump, "none_x{m}"),
             "plain sum, a2 unsettled (near-silent)": (sump, "a2_x{m}"),
             "plain sum, a2 settled": (a2, "a2_x{m}")}
    res, xy = {"label": "1-hop response slope from saved runs (development, not counted)",
               "ceiling_per_window": 213 * BIN_STEPS / (N_REF + 1), "conditions": {}}, {}
    for name, (root, pat) in conds.items():
        for m in SMELL:
            per = []
            for s in LAYOUTS:
                f = root / f"layout{s}" / pat.format(m=m)
                cj = json.loads((f / "config.json").read_text())
                with np.load(f / "result.npz") as zf:
                    z = {k: zf[k] for k in zf.files}
                r = one(z, cj["window_bins"])
                r["rate_per_point_tu"] = float(z["counts"].sum(1).mean() / (z["x"].size * cj["window_bins"] * cj["bin_tu"]))
                xy[(name, m, s)] = r.pop("xy")
                r["layout"] = s
                per.append(r)
            keys = [k for k in per[0] if k != "layout"]
            res["conditions"][f"{name}, x{m}"] = {"per_layout": per, **{k + "_mean": float(np.mean([p[k] for p in per]))
                                                                       for k in keys}}
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "summary.json").write_text(json.dumps(res, indent=1))
    for k, v in res["conditions"].items():
        print(f"{k:44s} transfer {' '.join(f'{p['transfer_slope']:.3f}' for p in v['per_layout'])}"
              f" | window {v['window_slope_mean']:.3f} | fire/w {v['fire_per_window_mean']:.1f}"
              f" ({100 * v['ceiling_share_mean']:.0f}% of ceiling, {100 * v['share_near_ceiling_mean']:.1f}% near)"
              f" | extra nose in {v['extra_nose_input_mean']:.1f} -> extra fire {v['extra_firing_mean']:.2f}"
              f" | input/w {v['input_per_window_mean']:.0f} | rate {v['rate_per_point_tu_mean']:.3f}")
    figure(res, xy)


def figure(res: dict, xy: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax0, ax1) = plt.subplots(1, 2, figsize=(7.4, 3.6), gridspec_kw={"width_ratios": [1.25, 1]})
    show = [("built, no calming, target 0.45", "built, healthy hum", "#8a8984"),
            ("plain sum, no calming", "plain sum, healthy hum", "#e8a33d"),
            ("plain sum, a2 settled", "plain sum + a2, healthy hum", "#eb6834"),
            ("built, no calming, target 0.15", "built, quiet (target 0.15)", "#3a6ea5"),
            ("plain sum, a2 unsettled (near-silent)", "plain sum + a2, near-silent", "#2a9d5b")]
    for row, (name, lab, col) in enumerate(show):
        for k, m in enumerate(SMELL):
            v = res["conditions"][f"{name}, x{m}"]
            y = row + (0.15 if m == 1 else -0.15)
            vals = [p["transfer_slope"] for p in v["per_layout"]]
            ax0.plot(vals, [y] * 3, "o", ms=3, color=col, alpha=0.45, mfc="none" if m == 5 else col)
            ax0.plot([v["transfer_slope_mean"]], [y], "D" if m == 1 else "s", ms=5, color=col,
                     mfc=col if m == 1 else "white")
    ax0.axvline(0, color="#52514e", lw=0.6)
    ax0.set_yticks(range(len(show)))
    ax0.set_yticklabels([lab for _, lab, _ in show], fontsize=7)
    ax0.invert_yaxis()
    ax0.set_xlabel("extra firings per extra nose strike\n(food on the point's side vs the other side)", fontsize=7)
    ax0.set_title("(a) response of 1-hop points to the smell's extra input", fontsize=8)
    ax0.plot([], [], "D", color="#52514e", label="smell x1 (mean; dots = layouts)")
    ax0.plot([], [], "s", color="#52514e", mfc="white", label="smell x5")
    ax0.legend(fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.26), ncol=2, frameon=False)
    edges = np.linspace(-0.6, 0.6, 13)
    mid = (edges[:-1] + edges[1:]) / 2
    for name, lab, col in show:
        x = np.concatenate([xy[(name, 1, s)][0] for s in LAYOUTS])
        y = np.concatenate([xy[(name, 1, s)][1] for s in LAYOUTS])
        idx = np.digitize(x, edges) - 1
        ok = [(i, y[idx == i]) for i in range(mid.size) if (idx == i).sum() >= 30]
        ax1.plot([mid[i] for i, _ in ok], [v.mean() for _, v in ok], marker="o", ms=2.5, lw=1.2, color=col, label=lab)
    ax1.axhline(0, color="#8a8984", lw=0.6)
    ax1.axvline(0, color="#8a8984", lw=0.6)
    ax1.set_xlabel("input in a window, relative to the point's mean", fontsize=7)
    ax1.set_ylabel("firing in that window, relative to its mean", fontsize=7)
    ax1.set_title("(b) window to window, smell x1 (confounded;\ncolours as in (a))", fontsize=8)
    for ax in (ax0, ax1):
        ax.tick_params(labelsize=7)
    fig.suptitle("Points 1 hop from the nose; 3 layouts. Development data, not counted.", fontsize=6.5, color="#52514e")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(REPORT / f"fig1_response_slope.{ext}", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*(Path(a) for a in sys.argv[1:4]))
