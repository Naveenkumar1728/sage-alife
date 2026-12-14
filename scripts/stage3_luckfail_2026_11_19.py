# Stage 3: in development, no results claimed.
"""Preliminary luck-fail rates for the proposed Stage 3 rule book (STAGE3_RULEBOOK_PROPOSAL.md §8).

**Dev only, never counts.** The learning-off lifetimes and food outcomes come from the 19 Nov
dev lives (old dev energy numbers, dev layouts), so these are only a first look at how many
lives the real test would need. The real calculation is redone on the counted learning-off
lives, under the locked rules.

  python scripts/stage3_luckfail_2026_11_19.py [dev-lives folder]

Part 1 (lifetime, about 2x): twins are resampled from a layout's learning-off lifetimes; a
"good" learning life is an independent draw from the learning-off lifetimes, times k (k = 2
or 3), capped. A "learning-off" Sage
is drawn from the same distribution as its twins. The test is the proposed one: median ratio
>= r_min and a one-sided log-rank p < 0.05. Reported: how often a good Sage fails (by luck)
and how often a learning-off Sage passes (by luck), for 10/20/30/40 pairs per layout and
r_min = 2.0 / 1.5.

Part 2 (reach share vs the random mover) and Part 3 (late vs early reach share): a binomial
model per food episode, with the learning-off reach share measured in the dev lives, a
planted "good" share, and the episodes per life the planted lifetimes give.
Writes reports/stage3_luckfail_2026-11-19.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

LAYOUTS = (101, 102, 103)
SEED = 20261119
REPS = 2000
PAIRS = (10, 20, 30, 40)
EFFECTS = (2.0, 3.0)
RATIO_MIN = (2.0, 1.5)
ALPHA = 0.05
EPISODE_WINDOWS = 20         # dev world: at most 10 windows of food + a gap of 10


def logrank_one_sided(t1, d1, t0, d0) -> float:
    """One-sided log-rank p-value for 'group 1 lives longer than group 0' (censoring allowed)."""
    times = np.unique(np.concatenate([t1[d1], t0[d0]]))
    o_minus_e = 0.0
    var = 0.0
    for t in times:
        n1 = np.sum(t1 >= t)
        n0 = np.sum(t0 >= t)
        e1 = np.sum((t1 == t) & d1)
        e0 = np.sum((t0 == t) & d0)
        n, e = n1 + n0, e1 + e0
        if n < 2 or e == 0:
            continue
        o_minus_e += e1 - e * n1 / n
        var += e * (n1 / n) * (n0 / n) * (n - e) / (n - 1)
    if var <= 0:
        return 1.0
    z = o_minus_e / np.sqrt(var)          # negative z: fewer deaths in group 1 than expected
    return float(stats.norm.cdf(z))


def part1(off: np.ndarray, cap: int, rng) -> dict:
    out = {}
    for n in PAIRS:
        for rmin in RATIO_MIN:
            row = {}
            for k in (1.0,) + EFFECTS:
                passes = 0
                for _ in range(REPS):
                    twin = rng.choice(off, n)
                    life = rng.choice(off, n) * k        # drawn on its own, not from its twin
                    life_c, twin_c = np.minimum(life, cap), np.minimum(twin, cap)
                    ratio = np.median(life_c) / np.median(twin_c)
                    p = logrank_one_sided(life_c, life < cap, twin_c, twin < cap)
                    passes += (ratio >= rmin) and (p < ALPHA)
                row["learning_off_passes" if k == 1.0 else f"good_{k:g}x_fails"] = \
                    passes / REPS if k == 1.0 else 1 - passes / REPS
            out[f"pairs{n}_rmin{rmin:g}"] = row
    return out


def part2(share_off: float, episodes: float, rng, margin=0.15) -> dict:
    """Reach share of n learning lives vs a large random-mover reference (taken as exact)."""
    out = {}
    for n in PAIRS:
        good = min(0.99, share_off + margin)
        m = max(1, int(round(episodes)))
        fails = passes_off = 0
        for _ in range(REPS):
            g = rng.binomial(m, good, n)
            o = rng.binomial(m, share_off, n)
            # one-sided bootstrap over lives against the mover share (= share_off here)
            for arr, is_good in ((g, True), (o, False)):
                boots = rng.choice(arr, (400, n)).sum(1) / (m * n)
                p = np.mean(boots <= share_off)
                ok = p < ALPHA
                if is_good and not ok:
                    fails += 1
                if not is_good and ok:
                    passes_off += 1
        out[f"pairs{n}"] = {"episodes_per_life": m, "good_share": good, "good_fails": fails / REPS,
                            "learning_off_passes": passes_off / REPS}
    return out


def part3(share_off: float, episodes: float, rng, ratio=1.5) -> dict:
    out = {}
    m3 = max(3, int(round(episodes / 3)))
    for n in PAIRS:
        fails = passes_off = 0
        late_good = min(0.99, max(share_off * ratio, share_off + 0.15))   # planted: 1.5x, at least +0.15
        for _ in range(REPS):
            for late_p, is_good in ((late_good, True), (share_off, False)):
                early = rng.binomial(m3, share_off, n) / m3
                late = rng.binomial(m3, late_p, n) / m3
                r = late.mean() / max(early.mean(), 1e-9)
                d = late - early
                p = stats.wilcoxon(d, alternative="greater").pvalue if np.any(d != 0) else 1.0
                ok = (r >= ratio) and (p < ALPHA)
                if is_good and not ok:
                    fails += 1
                if not is_good and ok:
                    passes_off += 1
        out[f"pairs{n}"] = {"episodes_per_third": m3, "good_late_share": late_good, "good_fails": fails / REPS,
                            "learning_off_passes": passes_off / REPS}
    return out


def main(argv=None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    data = Path(argv[0]) if argv else REPO / "runs" / "stage3_devlives"
    rng = np.random.default_rng(SEED)
    res = {"label": "Stage 3 preliminary luck-fail, dev only, never counts", "reps": REPS, "alpha": ALPHA}
    for seed in LAYOUTS:
        lives = [json.loads((f / "summary.json").read_text()) for f in sorted((data / f"layout{seed}").glob("life*"))
                 if (f / "summary.json").is_file()]
        if not lives:
            continue
        cfg = json.loads((data / f"layout{seed}" / "life00" / "config.json").read_text())
        off = np.array([x["lived_windows"] for x in lives], float)
        meals = sum(x["meals"] for x in lives)
        resolved = sum(x["meals"] + x["vanished"] for x in lives)
        share = meals / max(resolved, 1)
        cap = cfg["cap_windows"]
        # a good Sage (2x lifetime) sees about twice the episodes of the median learning-off life
        episodes_good = 2 * np.median(off) / EPISODE_WINDOWS
        res[str(seed)] = {"learning_off_lifetimes": off.tolist(), "learning_off_share": share,
                          "part1": part1(off, cap, rng),
                          "part2": part2(share, episodes_good, rng),
                          "part3": part3(max(share, 0.02), episodes_good, rng)}
        print(seed, "done", flush=True)
    out = REPO / "reports" / "stage3_luckfail_2026-11-19.json"
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k not in LAYOUTS}, indent=1)[:4000])


if __name__ == "__main__":
    main()
