# Stage 3: in development, no results claimed.
"""Step 0 analysis (dev): known answers on made-up spike trains."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import stage3_step0_2026_12_13 as Z  # noqa: E402

N_REF, WIN = 146, 6177


def make(rng, p_fire, hum, p_pair=None, n_win=300, gap=700, pairs=True):
    """One point: hum chance per free step; each strike fires it with p_fire (a pair with p_pair) if free."""
    T = n_win * WIN
    t = np.cumsum(rng.integers(gap // 2, gap * 3 // 2, 2 * T // gap))
    t = t[t < T - 100]
    second = (rng.random(t.size) < 0.5) & pairs
    strikes = np.sort(np.concatenate([t, t[second] + 4]))
    force = {}
    for x, two in zip(t, second):
        force[int(x) + (6 if two else 3)] = (p_pair if two and p_pair is not None else p_fire)
    fire, last = [], -10 ** 9
    hum_t = np.flatnonzero(rng.random(T) < hum)
    for x in sorted(set(force) | set(hum_t.tolist())):
        if x - last <= N_REF:
            continue
        if x in force and rng.random() >= force[x]:
            continue
        fire.append(x)
        last = x
    fire = np.array(fire, np.int64)
    blocks = Z.food_blocks(np.zeros(n_win, np.int8), WIN)
    s, p = Z.point_rows(rng, strikes, np.ones(strikes.size, bool), fire, fire, N_REF, WIN, blocks, np.zeros(strikes.size))
    s["p"], p["p"] = np.zeros(s["t"].size, int), np.zeros(p["t"].size, int)
    return Z.measures(s, p, np.ones(s["t"].size), np.ones(p["t"].size))


def test_resting_matches_the_kernel_rule():
    f = np.array([100])
    t = np.array([99, 100, 101, 246, 247])
    assert Z.resting(f, t, N_REF).tolist() == [False, False, True, True, False]


def test_no_effect_gives_zero():
    m = make(np.random.default_rng(1), 0.0, 0.002)
    assert abs(m["all: free, extra"]) < 0.02
    assert abs(m["all: free, added over 1 rest"]) < 0.03


def test_effect_is_recovered_and_added_when_hum_is_low():
    m = make(np.random.default_rng(2), 0.4, 0.00005, pairs=False)
    assert abs(m["all: free lone, extra"] - 0.4) < 0.04
    assert m["all: free lone, added over 1 rest"] > 0.25


def test_replacement_when_hum_fires_anyway():
    m = make(np.random.default_rng(3), 0.4, 0.03, pairs=False)
    assert m["all: free lone, added over 1 rest"] < 0.15 * 0.4


def test_pair_test_sees_a_real_pair_bonus():
    yes = make(np.random.default_rng(4), 0.1, 0.0002, p_pair=0.6)
    no = make(np.random.default_rng(5), 0.1, 0.0002, p_pair=0.19)
    assert yes["pair - 2 x lone"] > 0.3
    assert abs(no["pair - 2 x lone"]) < 0.06


def test_calm_level():
    lev = Z.calm_level([np.array([10, 20])], np.array([9, 10, 20]), 0.9, 0.5)
    assert np.allclose(lev, [0.0, 0.5, 0.5 * 0.9 ** 10 + 0.5])
