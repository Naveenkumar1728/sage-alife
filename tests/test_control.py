"""Gradient of control (REPORTED ONLY, STAGE3_SPEC_DRAFT.md §3.26): the three checks on fake
data required before any real use: no effect, a planted effect of known size, confounding."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sage import control  # noqa: E402


def test_no_effect_flags_about_five_percent():
    rng = np.random.default_rng(1)
    flagged = 0
    sets = 200
    for _ in range(sets):
        x = rng.integers(0, 3, 300)
        a = rng.integers(0, 3, 300)
        o = rng.integers(0, 3, 300)
        r = control.control(a, o, x, rng, n_shuffle=199)
        flagged += r["p_shuffle"] < 0.05
        assert abs(r["C_minus_null"]) < 0.06
    assert 0.01 <= flagged / sets <= 0.10


def test_planted_effect_matches_exact_mi():
    rng = np.random.default_rng(2)
    for p_a, err in (([1 / 3] * 3, 0.2), ([0.02, 0.49, 0.49], 0.1), ([0.5, 0.5], 0.5)):
        p_a = np.array(p_a)
        n = 20000
        a = rng.choice(p_a.size, n, p=p_a)
        o = np.where(rng.random(n) < err, rng.integers(0, p_a.size, n), a)
        exact = control.exact_mi_copy(p_a, err)
        groups = np.arange(n) // 20
        r = control.control(a, o, None, rng, n_shuffle=50, groups=groups, n_boot=100)
        assert abs(r["C_bits"] - exact) < 0.01
        lo, hi = r["boot_95"]
        assert lo - 0.005 <= exact - r["null_mean"] <= hi + 0.005
        assert r["p_shuffle"] < 0.05


def test_confounding_only_is_removed_by_context():
    rng = np.random.default_rng(3)
    n = 6000
    x = rng.integers(0, 3, n)
    a = np.where(rng.random(n) < 0.8, x, rng.integers(0, 3, n))
    o = np.where(rng.random(n) < 0.8, x, rng.integers(0, 3, n))
    assert control.cmi(a, o) > 0.2                          # without context: a strong false effect
    r = control.control(a, o, x, rng, n_shuffle=199)
    assert abs(r["C_minus_null"]) < 0.005 and r["p_shuffle"] > 0.01
