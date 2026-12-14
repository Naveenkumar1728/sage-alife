# Stage 3: in development, no results claimed.
"""Numbers and figures for the Stage 3 dev checks of 18 Nov 2026 (dev only, never counts).

  python scripts/stage3_devchecks_report_2026_11_18.py [data folder]

The data folder defaults to runs/stage3_dev (in the pinned copy the runs were made in).
Writes reports/stage3_dev_2026-11-18/summary.json and figures (PNG + PDF) next to it.
Reported only; nothing here changes Sage.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from sage import stage2a_lock  # noqa: E402
from sage import stage3 as s3  # noqa: E402

LAYOUTS = (101, 102, 103)
TAU_THETA = stage2a_lock.A6["homeostasis.tau_theta"]
TARGET = stage2a_lock.A6["homeostasis.target_rate"]
N = s3.N0
F = {name: i for i, name in enumerate(s3.WINDOW_FIELDS)}
OUT = REPO / "reports" / "stage3_dev_2026-11-18"
WARMUP = int(2 * s3.SIGNAL_TAU_WINDOWS)
COLORS = ("#1f77b4", "#d62728", "#2ca02c")


def load(data: Path, seed: int, job: str):
    f = data / f"layout{seed}" / job
    if not (f / "series.npz").is_file():
        return None
    z = dict(np.load(f / "series.npz"))
    z["summary"] = json.loads((f / "summary.json").read_text())
    W = z["summary"]["window_bins"]
    nw = z["window"].shape[0]
    z["per_window"] = z["region_counts"].reshape(nw, W, -1).sum(1)
    return z


def rate_over_target(counts, W, bin_tu):
    return counts / (N * W * bin_tu) / TARGET


def settle_summary(z) -> dict:
    W, bt = z["summary"]["window_bins"], z["summary"]["bin_tu"]
    tot = z["per_window"].sum(1)
    r = rate_over_target(tot, W, bt)
    nw = tot.size
    half = nw // 2
    th = z["theta"]
    half_bin = half * W
    rec = th[th[:, 0] >= half_bin]
    drift = float(abs(np.log(rec[-1, 1] / rec[0, 1])) / ((rec[-1, 0] - rec[0, 0]) * bt / TAU_THETA))
    rot = float(r[half:].mean())
    ign = np.flatnonzero(r >= 0.5)
    ev = z["window"][:, F["event"]]
    eat, van = int((ev == s3.EV_EAT).sum()), int((ev == s3.EV_VANISH).sum())
    return {"rate_over_target_last_half": rot, "theta_log_drift_per_tau_theta_last_half": drift,
            "p1a_pass": bool(abs(rot - 1) <= 0.05 and drift < 0.05),
            "ignition_tau_theta": None if ign.size == 0 else float(ign[0] * W * bt / TAU_THETA),
            "theta_mean_end": float(th[-1, 1]), "meals": eat, "vanished": van,
            "moves": int((z["window"][:, F["move"]] != 0).sum()), "windows": int(nw)}


def nominal(k: float) -> float:
    return math.erfc(k / math.sqrt(2))


def chance_summary(z) -> dict:
    w = z["window"]
    L, R = w[:, F["left"]], w[:, F["right"]]
    nofood = w[:, F["food_side"]] == 0
    out = {"windows": int(w.shape[0]), "no_food_windows": int(nofood.sum())}
    tot = L + R
    with np.errstate(divide="ignore", invalid="ignore"):
        z_ = np.where(tot > 0, (L - R) / np.sqrt(tot), 0.0)
    for k in (2.0, 3.0, 4.0):
        moved = np.abs(z_[nofood]) > k
        out[f"k{k:g}"] = {"observed": float(moved.mean()) if nofood.any() else None, "nominal": nominal(k),
                          "count": int(moved.sum())}
    d = (L - R)[nofood]
    out["fano_L_minus_R"] = float(d.var() / max(tot[nofood].mean(), 1e-12)) if nofood.any() else None
    out["mean_output_firing_per_window"] = float(tot.mean())
    ev = w[:, F["event"]]
    eat, van = int((ev == s3.EV_EAT).sum()), int((ev == s3.EV_VANISH).sum())
    out["meals"], out["vanished"] = eat, van
    out["reach_rate"] = eat / (eat + van) if eat + van else None
    food = ~nofood
    mv = w[food, F["move"]]
    side = w[food, F["food_side"]]
    out["moves_with_food"] = int((mv != 0).sum())
    out["moves_toward_food"] = int(((mv != 0) & (mv == side)).sum())
    return out


def smell_summary(z) -> dict:
    w = z["window"]
    names = z["summary"]["regions"]
    pw = z["per_window"]
    L, R = w[:, F["left"]], w[:, F["right"]]
    side, dist = w[:, F["food_side"]], w[:, F["distance"]]
    iL, iR = pw[:, names.index("input_L")], pw[:, names.index("input_R")]
    toward = np.where(side == s3.LEFT, L - R, R - L)
    in_toward = np.where(side == s3.LEFT, iL - iR, iR - iL)
    out = {}
    for d in (3, 2, 1):
        m = (side != 0) & (dist == d)
        n = int(m.sum())
        if n < 2:
            out[f"d{d}"] = {"windows": n}
            continue
        t = toward[m].astype(float)
        it = in_toward[m].astype(float)
        out[f"d{d}"] = {"windows": n, "smell_rate": s3.smell_rate(d),
                        "output_toward_mean": float(t.mean()), "output_toward_se": float(t.std(ddof=1) / math.sqrt(n)),
                        "output_z": float(t.mean() / (t.std(ddof=1) / math.sqrt(n))) if t.std() > 0 else None,
                        "input_toward_mean": float(it.mean()), "input_toward_se": float(it.std(ddof=1) / math.sqrt(n)),
                        "moves_toward": int((w[m, F["move"]] == side[m]).sum()),
                        "moves_away": int((w[m, F["move"]] == -side[m]).sum())}
    m0 = side == 0
    out["none"] = {"windows": int(m0.sum()), "output_abs_L_minus_R_mean": float(np.abs(L - R)[m0].mean())}
    return out


def nofood_summary(z) -> dict:
    w = z["window"]
    W, bt = z["summary"]["window_bins"], z["summary"]["bin_tu"]
    tot = z["per_window"].sum(1)
    r = rate_over_target(tot, W, bt)
    e, sig = w[:, F["energy"]], w[:, F["signal"]]
    hit = np.flatnonzero(e <= s3.FLOOR)
    k = 50
    return {"firing_cost": z["summary"]["firing_cost"], "energy_start": float(e[0]), "energy_end": float(e[-1]),
            "floor_reached_window": None if hit.size == 0 else int(hit[0]),
            "rate_over_target_first50": float(r[:k].mean()), "rate_over_target_last50": float(r[-k:].mean()),
            "rate_over_target_min": float(r.min()), "silent_windows": int((tot == 0).sum()),
            "hunger_pokes_last50_per_window": float(w[-k:, F["hunger_pokes"]].mean()),
            "signal_mean": float(sig.mean()), "signal_mean_first50": float(sig[:k].mean()),
            "signal_mean_last50": float(sig[-k:].mean()), "signal_sd": float(sig.std()),
            # the recent average starts at 0, so the first ~2 x its time scale read "bad" from start-up alone
            "signal_mean_after_warmup": float(sig[WARMUP:].mean()) if sig.size > WARMUP else None,
            "signal_share_negative_after_warmup": float((sig[WARMUP:] < 0).mean()) if sig.size > WARMUP else None,
            "signal_share_negative": float((sig < 0).mean())}


def inner_share(z, block=10):
    names = z["summary"]["regions"]
    pw = z["per_window"]
    inner = pw[:, [names.index(n) for n in s3.INNER_REGIONS]].sum(1)
    outp = pw[:, [names.index(n) for n in s3.OUTPUT_REGIONS]].sum(1)
    pop = z["summary"]["populations"]
    n_in = sum(pop[n] for n in s3.INNER_REGIONS)
    n_out = sum(pop[n] for n in s3.OUTPUT_REGIONS)
    nb = pw.shape[0] // block
    i_b = inner[: nb * block].reshape(nb, block).sum(1).astype(float)
    o_b = outp[: nb * block].reshape(nb, block).sum(1).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        share = i_b / (i_b + o_b)
        per_point = (i_b / n_in) / (i_b / n_in + o_b / n_out)
    return share, per_point


# ---------------------------------------------------------------- figures

def _plt():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "figure.dpi": 150, "savefig.bbox": "tight"})
    return plt


def _save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.png", dpi=200)
    fig.savefig(OUT / f"{name}.pdf")


def fig_settle(data):
    plt = _plt()
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8))
    for c, seed in zip(COLORS, LAYOUTS):
        z = data[seed].get("settle")
        if z is None:
            continue
        W, bt = z["summary"]["window_bins"], z["summary"]["bin_tu"]
        r = rate_over_target(z["per_window"].sum(1), W, bt)
        t = (np.arange(r.size) + 1) * W * bt / TAU_THETA
        ax[0].plot(t, r, color=c, lw=0.7, label=f"layout {seed}")
        th = z["theta"]
        ax[1].plot(th[:, 0] * bt / TAU_THETA, th[:, 1], color=c, lw=1)
    ax[0].axhline(1, color="k", lw=0.6, ls="--")
    ax[0].set(xlabel="time (τ_θ)", ylabel="firing rate / A6 target", title="a  Firing during settling")
    ax[0].legend(frameon=False, fontsize=7)
    ax[1].set(xlabel="time (τ_θ)", ylabel="mean threshold θ", title="b  Mean threshold")
    fig.suptitle("Stage 3 dev check (never counts): settling from a quiet start, no background pokes", fontsize=9, y=1.04)
    _save(fig, "fig1_settling")


def fig_chance(summ):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(3.6, 2.8))
    ks = (2.0, 3.0, 4.0)
    for i, (c, seed) in enumerate(zip(COLORS, LAYOUTS)):
        s = summ[seed].get("chance")
        if not s:
            continue
        obs = np.array([s[f"k{k:g}"]["observed"] or 0 for k in ks])
        xs = np.array(ks) + (i - 1) * 0.06
        ax.plot(xs[obs > 0], obs[obs > 0], "o", color=c, ms=4, label=f"layout {seed}")
        ax.plot(xs[obs == 0], np.full(int((obs == 0).sum()), 1e-4), "o", mfc="none", color=c, ms=4)
    ax.plot(ks, [nominal(k) for k in ks], "k--", lw=0.8, label="independent counts")
    ax.set_yscale("log")
    ax.text(3.75, 1.5e-4, "open circle: none seen", fontsize=6, ha="center")
    ax.set(xlabel="k in |L − R| > k √(L + R)", ylabel="share of no-food windows with a move",
           title="Move rule: chance moves (no food)")
    ax.legend(frameon=False, fontsize=7)
    _save(fig, "fig2_move_rule_chance")


def fig_smell(summ):
    plt = _plt()
    fig, ax = plt.subplots(1, 2, figsize=(7.2, 2.8))
    for i, (c, seed) in enumerate(zip(COLORS, LAYOUTS)):
        s = summ[seed].get("smell")
        if not s:
            continue
        ds = [d for d in (3, 2, 1) if "output_toward_mean" in s[f"d{d}"]]
        x = np.array([s3.smell_rate(d) for d in ds]) + (i - 1) * 0.5
        ax[0].errorbar(x, [s[f"d{d}"]["input_toward_mean"] for d in ds],
                       yerr=[2 * s[f"d{d}"]["input_toward_se"] for d in ds], fmt="o", color=c, ms=4,
                       label=f"layout {seed}")
        ax[1].errorbar(x, [s[f"d{d}"]["output_toward_mean"] for d in ds],
                       yerr=[2 * s[f"d{d}"]["output_toward_se"] for d in ds], fmt="o", color=c, ms=4)
    for a in ax:
        a.axhline(0, color="k", lw=0.6)
        a.set_xticks([s3.smell_rate(d) for d in (3, 2, 1)], ["6.7 (3 steps)", "13.3 (2)", "20 (1)"])
        a.set_xlabel("smell (pokes per time unit)")
    ax[0].set(ylabel="food side − other side, per window", title="a  Input halves")
    ax[1].set(ylabel="toward food − away, per window", title="b  Outputs (L vs R)")
    ax[0].legend(frameon=False, fontsize=7)
    fig.suptitle("Stage 3 dev check (never counts): does each smell level register? (mean ± 2 SE)", fontsize=9, y=1.04)
    _save(fig, "fig3_smell_levels")


def fig_nofood(data):
    plt = _plt()
    fig, ax = plt.subplots(2, 2, figsize=(7.2, 4.8), sharex=True)
    for c, seed in zip(COLORS, LAYOUTS):
        z = data[seed].get("nofood")
        if z is None:
            continue
        w = z["window"]
        W, bt = z["summary"]["window_bins"], z["summary"]["bin_tu"]
        x = np.arange(w.shape[0]) + 1
        ax[0, 0].plot(x, w[:, F["energy"]], color=c, lw=1, label=f"layout {seed}")
        ax[0, 1].plot(x, w[:, F["hunger"]], color=c, lw=1)
        ax[1, 0].plot(x, rate_over_target(z["per_window"].sum(1), W, bt), color=c, lw=0.7)
        ax[1, 1].plot(x, w[:, F["signal"]], color=c, lw=0.6)
    ax[0, 0].axhline(s3.FLOOR, color="k", lw=0.6, ls="--")
    ax[0, 0].set(ylabel="energy (food units)", title="a  Energy (never eats)")
    ax[0, 0].legend(frameon=False, fontsize=7)
    ax[0, 1].set(ylabel="hunger pokes per time unit", title="b  Hunger")
    ax[1, 0].axhline(1, color="k", lw=0.6, ls="--")
    ax[1, 0].set(xlabel="move window", ylabel="firing rate / A6 target", title="c  Firing")
    ax[1, 1].axhline(0, color="k", lw=0.6)
    ax[1, 1].set(xlabel="move window", ylabel="good/bad signal", title="d  Never-silent signal (recorded only)")
    fig.suptitle("Stage 3 dev check (never counts): a Sage that never eats", fontsize=9, y=1.01)
    fig.tight_layout()
    _save(fig, "fig4_never_eats")


def fig_share(data):
    plt = _plt()
    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    for c, seed in zip(COLORS, LAYOUTS):
        z = data[seed].get("settle")
        y = data[seed].get("chance")
        if z is None:
            continue
        sh = [inner_share(z)[0]] + ([inner_share(y)[0]] if y is not None else [])
        s = np.concatenate(sh)
        W, bt = z["summary"]["window_bins"], z["summary"]["bin_tu"]
        t = (np.arange(s.size) + 1) * 10 * W * bt / TAU_THETA
        ax.plot(t, s, color=c, lw=0.8, label=f"layout {seed}")
    ax.axvline(2.5, color="k", lw=0.6, ls=":")
    ax.text(2.52, ax.get_ylim()[0], " settled copy → chance run", fontsize=7, va="bottom")
    ax.set(xlabel="time (τ_θ)", ylabel="inner / (inner + output) firing",
           title="Re-anchoring watch (reported only): inner vs output share, blocks of 10 windows")
    ax.legend(frameon=False, fontsize=7)
    _save(fig, "fig5_inner_share")


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    args = [a for a in argv if a != "report"]
    data_dir = Path(args[0]) if args else REPO / "runs" / "stage3_dev"
    data = {s: {j: load(data_dir, s, j) for j in ("settle", "chance", "smell", "nofood")} for s in LAYOUTS}
    summ = {}
    for s in LAYOUTS:
        d = data[s]
        summ[s] = {
            "settle": settle_summary(d["settle"]) if d["settle"] is not None else None,
            "chance": chance_summary(d["chance"]) if d["chance"] is not None else None,
            "smell": smell_summary(d["smell"]) if d["smell"] is not None else None,
            "nofood": nofood_summary(d["nofood"]) if d["nofood"] is not None else None,
        }
        if d["settle"] is not None:
            summ[s]["populations"] = d["settle"]["summary"]["populations"]
            summ[s]["seconds_settle"] = d["settle"]["summary"]["seconds_last_session"]
            sh, pp = inner_share(d["settle"])
            summ[s]["inner_share_settle_last10blocks"] = float(np.nanmean(sh[-10:]))
            summ[s]["inner_share_per_point_settle_last10blocks"] = float(np.nanmean(pp[-10:]))
        nr = data_dir / f"layout{s}" / "nofood" / "not_run.json"
        if nr.is_file():
            summ[s]["nofood_not_run"] = json.loads(nr.read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    fig_settle(data)
    fig_chance(summ)
    fig_smell(summ)
    fig_nofood(data)
    fig_share(data)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
