"""Single-arrival firing thresholds, from geometry alone (design session, 10 Oct 2026).

    python scripts/fix_analysis.py --out reports/fix_analysis.json

Report only: no simulation is run, nothing in Sage is changed, and nothing is
recommended. Built on the reference geometries (calibration seed) at N0 = 2,000
and 5,000.

The quantity
------------
A point P fires and sends A = G * theta down each of its connected threads
(§4.8). On the thread to Q the injection leaves P's contact nearest that chord's
entry, travels one piece of length L to Q's contact nearest Q's entry, and is
attenuated once by exp(-alpha * L) (§4.9). It arrives alone on one of that
contact's four equal-weight lines, so p_J = 2 * a / 4 = a / 2 (§4.7), and Q's
activation is u = |p_J|. Q fires on that single arrival when u > theta_Q:

    G * theta * exp(-alpha * L) / 2 > theta_Q
    G* = 2 * exp(alpha * L) * theta_Q / theta          (the threshold gain)

A thread whose chord has no contact at either host cannot carry a firing at all
(P only injects into connected chords; with no contact at Q nothing is there to
receive), and its G* is infinite. Coinciding arrivals from several neighbours
are not counted: this is the single-arrival threshold only.

Energy persistence ("the hum")
------------------------------
Every wave travels at speed 1 and loses exp(-alpha * L) in amplitude over a
length L, and junctions are lossless, so stored energy decays as
exp(-2 * alpha * t). The time to fall to 1% is ln(100) / (2 * alpha). This is an
analytic estimate, checked against the pilot at alpha = 0.5.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config, geometry, interior, lines  # noqa: E402

ALPHAS = (0.5, 2.0, 5.0, 10.0, 20.0)  # 0.5 is the current physics
THETA_SPREADS = (0.10, 0.25, 0.50)
QUANTILES = (0.05, 0.25, 0.50, 0.75, 0.95)
COUNT_LEVELS = (0.5, 1.0, 2.0)  # expected transmitting threads per point
G_GRID = (1.5, 1.75, 2.0, 2.05, 2.1, 2.15, 2.2, 2.25, 2.5, 3.0, 4.0, 6.0, 10.0, 20.0, 50.0)
ANALYSIS_SEED = 20261010
ENERGY_FRACTION = 0.01  # §5.4


def thread_piece_lengths(geom, inter):
    """Length of the piece a firing travels on each thread; NaN if it cannot travel."""
    n_threads = geom.n_threads
    innermost = np.full(inter.n_chords, -np.inf)
    for side in (0, 1):
        np.maximum.at(innermost, inter.contact_chords[:, side], inter.contact_s[:, side])
    connected = np.isfinite(innermost)
    entry = inter.chord_origin + inter.chord_half[:, None] * inter.chord_dir
    chord_a = inter.chord_of_thread_end[:, 0]
    chord_b = inter.chord_of_thread_end[:, 1]
    cross = np.linalg.norm(entry[chord_a] - entry[chord_b], axis=1)
    length = np.full(n_threads, np.nan)
    both = connected[chord_a] & connected[chord_b]
    to_entry_a = 2.0 * inter.chord_half[chord_a] - innermost[chord_a]
    to_entry_b = 2.0 * inter.chord_half[chord_b] - innermost[chord_b]
    length[both] = (to_entry_a + cross + to_entry_b)[both]
    return length, both


def quantiles(values):
    finite = values[np.isfinite(values)]
    if finite.size == 0:
        return {}
    out = {f"p{int(round(q * 100)):02d}": float(np.quantile(finite, q)) for q in QUANTILES}
    out["min"] = float(finite.min())
    out["max"] = float(finite.max())
    return out


def gain_for_count(directed_g_star, n_points, level):
    """Smallest G at which the mean number of transmitting threads per point is ``level``.

    ``directed_g_star`` has one entry per (thread, direction); infinite where
    the thread cannot transmit.
    """
    needed = int(np.ceil(level * n_points))
    finite = np.sort(directed_g_star[np.isfinite(directed_g_star)])
    if needed > finite.size:
        return None
    return float(finite[needed - 1])


def summarise(directed, n_points, long_directed):
    """Everything reported for one scenario. ``directed`` is G* per (thread, direction)."""
    transmitting_max = float(np.isfinite(directed).sum() / n_points)
    levels = {f"{level:g}": gain_for_count(directed, n_points, level) for level in COUNT_LEVELS}
    result = {
        "g_star_all_transmitting_threads": quantiles(directed),
        "g_star_local": quantiles(directed[~long_directed]),
        "g_star_long": quantiles(directed[long_directed]),
        "ratio_p95_over_p05": None,
        "max_transmitting_threads_per_point": transmitting_max,
        "G_at_mean_transmitting_threads_per_point": levels,
        "fraction_of_threads_transmitting_at_G": {
            f"{g:g}": float(np.mean(directed < g)) for g in G_GRID
        },
        "mean_transmitting_threads_per_point_at_G": {
            f"{g:g}": float(np.sum(directed < g) / n_points) for g in G_GRID
        },
    }
    q = result["g_star_all_transmitting_threads"]
    if q:
        result["ratio_p95_over_p05"] = q["p95"] / q["p05"]
    g_one = levels["1"]
    if g_one is not None:
        result["long_threads_transmitting_at_G_for_count_1"] = float(
            np.mean(directed[long_directed] < g_one)) if long_directed.any() else None
        result["local_threads_transmitting_at_G_for_count_1"] = float(
            np.mean(directed[~long_directed] < g_one))
    if levels["0.5"] and levels["2"]:
        result["G_ratio_count_2_over_count_half"] = levels["2"] / levels["0.5"]
    return result


def analyse(cfg, n0):
    run_cfg = config.apply_overrides(cfg, {"points.n0": n0, "firing.G": 1.0})
    seed = config.require(run_cfg, "calibration.reference_seed")
    theta = float(config.require(run_cfg, "firing.theta"))
    rng = np.random.default_rng(seed)
    geom = geometry.build_geometry(run_cfg, rng)
    inter = interior.build_interior(geom, run_cfg, rng)
    table = lines.build_lines(geom, inter, run_cfg)

    length, both = thread_piece_lengths(geom, inter)
    # The same pieces the line table calls the thread class (§13 D7): a check.
    from_table = np.sort(table.piece_length[table.piece_class == lines.CLASS_THREAD])
    if not np.allclose(np.sort(length[both]), from_table, rtol=0, atol=1e-12):
        raise SystemExit("thread-piece lengths disagree with the line table")

    n_points, n_threads = geom.n_points, geom.n_threads
    long_thread = geom.thread_long
    # One entry per (thread, direction): direction 0 is A -> B, 1 is B -> A.
    receiver = np.concatenate([geom.threads[:, 1], geom.threads[:, 0]])
    sender = np.concatenate([geom.threads[:, 0], geom.threads[:, 1]])
    length_directed = np.concatenate([length, length])
    long_directed = np.concatenate([long_thread, long_thread])
    bin_time = table.bin_steps * table.dt

    result = {
        "n0": n0,
        "calibration_seed": int(seed),
        "threads": int(n_threads),
        "threads_long": int(long_thread.sum()),
        "threads_that_can_transmit": int(both.sum()),
        "fraction_that_can_transmit": float(both.mean()),
        "fraction_of_long_threads_that_can_transmit": float(both[long_thread].mean()),
        "piece_length": {
            "all": quantiles(length), "local": quantiles(length[~long_thread]),
            "long": quantiles(length[long_thread]),
        },
        "bin_time_units": bin_time,
        "theta": theta,
        "alpha": {},
        "theta_spread_at_alpha_0.5": {},
    }

    for alpha in ALPHAS:
        directed = np.where(np.isfinite(length_directed),
                            2.0 * np.exp(alpha * length_directed), np.inf)
        entry = summarise(directed, n_points, long_directed)
        time_to_1pct = np.log(1.0 / ENERGY_FRACTION) / (2.0 * alpha)
        entry["energy_time_to_1_percent_time_units"] = float(time_to_1pct)
        entry["energy_time_to_1_percent_bins"] = float(time_to_1pct / bin_time)
        entry["attenuation_over_median_local_piece"] = float(
            np.exp(-alpha * np.nanmedian(length[~long_thread])))
        entry["attenuation_over_median_long_piece"] = float(
            np.exp(-alpha * np.nanmedian(length[long_thread])))
        result["alpha"][f"{alpha:g}"] = entry

    # (c) per-point thresholds at the current alpha, both ways the amplitude could go.
    alpha_now = float(config.require(run_cfg, "signal.alpha"))
    base = np.where(np.isfinite(length_directed),
                    2.0 * np.exp(alpha_now * length_directed), np.inf)
    draw = np.random.default_rng(ANALYSIS_SEED)
    for spread in THETA_SPREADS:
        factor = draw.uniform(1.0 - spread, 1.0 + spread, size=n_points)
        fixed_amplitude = base * factor[receiver]  # A = G * theta_0 for every point
        own_amplitude = base * factor[receiver] / factor[sender]  # A = G * theta of the firer
        result["theta_spread_at_alpha_0.5"][f"{spread:g}"] = {
            "amplitude_G_times_nominal_theta": summarise(fixed_amplitude, n_points,
                                                         long_directed),
            "amplitude_G_times_firing_points_theta": summarise(own_amplitude, n_points,
                                                               long_directed),
        }
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    parser.add_argument("--sizes", type=int, nargs="+", default=[2000, 5000])
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()
    cfg = config.load(args.config)
    payload = {
        "what": "Single-arrival firing thresholds from geometry. Report only; no runs.",
        "g_star": "2 * exp(alpha * L) * theta_receiver / theta; infinite if the thread "
                  "has a contact-free chord at either host",
        "sizes": [analyse(cfg, n0) for n0 in args.sizes],
    }
    Path(args.out).write_text(json.dumps(payload, indent=1), encoding="utf-8")

    for size in payload["sizes"]:
        print(f"\nN0 = {size['n0']}: {size['threads_that_can_transmit']} of {size['threads']} "
              f"threads can transmit ({size['fraction_that_can_transmit']:.1%}); "
              f"long: {size['fraction_of_long_threads_that_can_transmit']:.1%}")
        print("  piece length  local", {k: round(v, 4) for k, v in size["piece_length"]["local"].items()})
        print("  piece length  long ", {k: round(v, 4) for k, v in size["piece_length"]["long"].items()})
        for alpha, e in size["alpha"].items():
            a, lo, lg = e["g_star_all_transmitting_threads"], e["g_star_local"], e["g_star_long"]
            print(f"  alpha {alpha:>4}: G* all p05 {a['p05']:.3g} p50 {a['p50']:.3g} p95 {a['p95']:.3g} | "
                  f"local p05 {lo['p05']:.3g} p50 {lo['p50']:.3g} p95 {lo['p95']:.3g} | "
                  f"long p05 {lg['p05']:.3g} p50 {lg['p50']:.3g} p95 {lg['p95']:.3g} | "
                  f"G for 0.5/1/2 per point {e['G_at_mean_transmitting_threads_per_point']} | "
                  f"long at G1 {e.get('long_threads_transmitting_at_G_for_count_1')} | "
                  f"energy 1% {e['energy_time_to_1_percent_bins']:.1f} bins")
        for spread, both_ways in size["theta_spread_at_alpha_0.5"].items():
            for name, e in both_ways.items():
                a = e["g_star_all_transmitting_threads"]
                print(f"  theta ±{float(spread):.0%} [{name}]: p05 {a['p05']:.3f} p50 {a['p50']:.3f} "
                      f"p95 {a['p95']:.3f} ratio {e['ratio_p95_over_p05']:.2f} | "
                      f"G for 0.5/1/2 per point {e['G_at_mean_transmitting_threads_per_point']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
