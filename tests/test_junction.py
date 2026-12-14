"""Tests for the junction rule (CLAUDE.md §4.7, §9).

The two tests CLAUDE.md §9 names by hand are :func:`test_energy_conservation`
(T1) and :func:`test_equal_weight_transmission_and_reflection` (T2). The rest
guard the CSR kernel that ``sim.py`` will call every step.

All randomness is seeded (CLAUDE.md §1.6).
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import junction  # noqa: E402
from sage_testkit import assert_raises, rel_error  # noqa: E402

SEED = 20260921

# Tolerances. Energy conservation is algebraically exact, so what is left is
# floating-point error in p_J, which grows with the spread of the weights.
TOL_F64 = 1e-12
TOL_F64_EXTREME_WEIGHTS = 1e-8
TOL_F32 = 1e-5


def _random_junction(rng, n, stiffness_lo=0.1, stiffness_hi=10.0, dtype=np.float64):
    s = rng.uniform(stiffness_lo, stiffness_hi, size=n)
    w = junction.junction_weight(s).astype(dtype)
    a = rng.normal(size=n).astype(dtype)
    return a, w


def _random_table(rng, n_junctions, min_lines=3, max_lines=12, dtype=np.float64):
    """A CSR junction table with a realistic spread of junction sizes."""
    widths = rng.integers(min_lines, max_lines + 1, size=n_junctions)
    indptr = np.zeros(n_junctions + 1, dtype=np.int64)
    np.cumsum(widths, out=indptr[1:])
    n_ends = int(indptr[-1])
    s = rng.uniform(0.1, 10.0, size=n_ends)
    w = junction.junction_weight(s).astype(dtype)
    a = rng.normal(size=n_ends).astype(dtype)
    return a, w, indptr


def _reference_scatter(a, w, indptr):
    """Independent vectorised implementation, used only to cross-check.

    Written with ``np.add.reduceat`` rather than a loop so that a transcription
    error in the kernel cannot be mirrored here.
    """
    a64 = np.asarray(a, dtype=np.float64)
    w64 = np.asarray(w, dtype=np.float64)
    starts = np.asarray(indptr[:-1])
    wa = np.add.reduceat(w64 * a64, starts)
    ws = np.add.reduceat(w64, starts)
    p = 2.0 * wa / ws
    counts = np.diff(np.asarray(indptr))
    return p, np.repeat(p, counts) - a64


def _run_kernel(a, w, indptr):
    p_out = np.zeros(len(indptr) - 1, dtype=np.float64)
    b_out = np.zeros_like(a)
    junction.scatter_all(a, w, indptr, p_out, b_out)
    return p_out, b_out


# --------------------------------------------------------------------------
# T1 -- energy conservation (CLAUDE.md §4.7, §9)
# --------------------------------------------------------------------------


def test_energy_conservation():
    """sum(w a^2) in equals sum(w b^2) out, at every junction size."""
    rng = np.random.default_rng(SEED)
    for n in range(1, 21):
        for _ in range(20):
            a, w = _random_junction(rng, n)
            _, b = junction.scatter_one(a, w)
            e_in = junction.weighted_energy(a, w)
            e_out = junction.weighted_energy(b, w)
            assert rel_error(e_out, e_in) < TOL_F64, (
                f"n={n}: energy in {e_in!r}, out {e_out!r}"
            )


def test_energy_conservation_with_extreme_weight_ratios():
    """Conservation must not depend on the weights being similar."""
    rng = np.random.default_rng(SEED + 1)
    for n in (3, 6, 12):
        for _ in range(50):
            a, w = _random_junction(rng, n, stiffness_lo=1e-4, stiffness_hi=1e4)
            _, b = junction.scatter_one(a, w)
            e_in = junction.weighted_energy(a, w)
            e_out = junction.weighted_energy(b, w)
            assert rel_error(e_out, e_in) < TOL_F64_EXTREME_WEIGHTS, (
                f"n={n}: energy in {e_in!r}, out {e_out!r}, "
                f"weight ratio {w.max() / w.min():.3e}"
            )


def test_energy_conservation_in_the_csr_kernel():
    """The same identity, junction by junction, through the per-step kernel."""
    rng = np.random.default_rng(SEED + 2)
    a, w, indptr = _random_table(rng, n_junctions=200)
    _, b = _run_kernel(a, w, indptr)

    for j in range(len(indptr) - 1):
        lo, hi = int(indptr[j]), int(indptr[j + 1])
        e_in = junction.weighted_energy(a[lo:hi], w[lo:hi])
        e_out = junction.weighted_energy(b[lo:hi], w[lo:hi])
        assert rel_error(e_out, e_in) < TOL_F64, f"junction {j}: {e_in!r} -> {e_out!r}"


# --------------------------------------------------------------------------
# T2 -- equal-weight transmission and reflection (CLAUDE.md §4.7, §9)
# --------------------------------------------------------------------------


def test_equal_weight_transmission_and_reflection():
    """With equal weights: transmission is 2/n, reflection is 2/n - 1."""
    for n in range(2, 21):
        for stiffness in (0.25, 1.0, 4.0):
            w = np.full(n, junction.junction_weight(stiffness))
            for source in range(n):
                a = np.zeros(n)
                a[source] = 1.0
                p_j, b = junction.scatter_one(a, w)

                assert rel_error(p_j, 2.0 / n) < TOL_F64, f"n={n}: p_J={p_j!r}"

                for i in range(n):
                    want = (2.0 / n) - 1.0 if i == source else 2.0 / n
                    kind = "reflection" if i == source else "transmission"
                    assert rel_error(b[i], want) < TOL_F64, (
                        f"n={n}, s={stiffness}, source={source}, line={i}: "
                        f"{kind} was {b[i]!r}, expected {want!r}"
                    )


def test_reflection_term_is_not_simplified_away():
    """CLAUDE.md §4.7 forbids dropping the -a_i term.

    A single-line junction is the sharpest check: with n = 1 the rule gives
    b = 2a - a = a, a reflection coefficient of exactly 2/n - 1 = +1. If the
    reflection term were dropped, b would be 2a.
    """
    for amplitude in (1.0, -3.5, 0.25):
        a = np.array([amplitude])
        w = np.array([junction.junction_weight(1.0)])
        p_j, b = junction.scatter_one(a, w)
        assert rel_error(p_j, 2.0 * amplitude) < TOL_F64
        assert rel_error(b[0], amplitude) < TOL_F64, (
            f"reflection term missing: b={b[0]!r}, expected {amplitude!r}"
        )


def test_transmission_is_independent_of_the_common_weight():
    """2/n and 2/n - 1 hold for any single shared stiffness."""
    n = 7
    source = 2
    a = np.zeros(n)
    a[source] = 1.0
    results = []
    for stiffness in (1e-3, 0.5, 1.0, 2.0, 1e3):
        w = np.full(n, junction.junction_weight(stiffness))
        _, b = junction.scatter_one(a, w)
        results.append(b.copy())
    for b in results[1:]:
        assert np.allclose(b, results[0], rtol=0.0, atol=TOL_F64)


# --------------------------------------------------------------------------
# The junction value and the kernel
# --------------------------------------------------------------------------


def test_junction_value_matches_the_formula():
    """p_J = 2 * sum(w_i a_i) / sum(w_i), stated directly."""
    rng = np.random.default_rng(SEED + 3)
    for n in (1, 2, 3, 8, 19):
        for _ in range(20):
            a, w = _random_junction(rng, n)
            p_j, b = junction.scatter_one(a, w)
            want = 2.0 * float(np.sum(w * a)) / float(np.sum(w))
            assert rel_error(p_j, want) < TOL_F64
            assert np.allclose(b, p_j - a, rtol=0.0, atol=TOL_F64)


def test_kernel_matches_scatter_one():
    rng = np.random.default_rng(SEED + 4)
    a, w, indptr = _random_table(rng, n_junctions=150)
    p_out, b_out = _run_kernel(a, w, indptr)

    for j in range(len(indptr) - 1):
        lo, hi = int(indptr[j]), int(indptr[j + 1])
        p_ref, b_ref = junction.scatter_one(a[lo:hi], w[lo:hi])
        assert rel_error(p_out[j], p_ref) < TOL_F64
        assert np.allclose(b_out[lo:hi], b_ref, rtol=0.0, atol=TOL_F64)


def test_kernel_matches_independent_vectorised_reference():
    rng = np.random.default_rng(SEED + 5)
    a, w, indptr = _random_table(rng, n_junctions=300, min_lines=1, max_lines=20)
    p_out, b_out = _run_kernel(a, w, indptr)
    p_ref, b_ref = _reference_scatter(a, w, indptr)
    assert np.allclose(p_out, p_ref, rtol=0.0, atol=TOL_F64)
    assert np.allclose(b_out, b_ref, rtol=0.0, atol=TOL_F64)


def test_kernel_allows_b_out_to_alias_a():
    """sim.py may want to scatter in place; every a_i is read before any write."""
    rng = np.random.default_rng(SEED + 6)
    a, w, indptr = _random_table(rng, n_junctions=50)
    p_ref, b_ref = _reference_scatter(a, w, indptr)

    buffer = a.copy()
    p_out = np.zeros(len(indptr) - 1, dtype=np.float64)
    junction.scatter_all(buffer, w, indptr, p_out, buffer)

    assert np.allclose(p_out, p_ref, rtol=0.0, atol=TOL_F64)
    assert np.allclose(buffer, b_ref, rtol=0.0, atol=TOL_F64)


def test_zero_input_gives_zero_output():
    rng = np.random.default_rng(SEED + 7)
    _, w, indptr = _random_table(rng, n_junctions=40)
    a = np.zeros_like(w)
    p_out, b_out = _run_kernel(a, w, indptr)
    assert np.all(p_out == 0.0)
    assert np.all(b_out == 0.0)


def test_float32_storage_also_conserves_energy():
    """Storage dtype is still open (OQ-33); the rule must hold either way."""
    rng = np.random.default_rng(SEED + 8)
    a, w, indptr = _random_table(rng, n_junctions=100, dtype=np.float32)
    b_out = np.zeros_like(a)
    p_out = np.zeros(len(indptr) - 1, dtype=np.float64)
    junction.scatter_all(a, w, indptr, p_out, b_out)

    assert b_out.dtype == np.float32
    for j in range(len(indptr) - 1):
        lo, hi = int(indptr[j]), int(indptr[j + 1])
        e_in = junction.weighted_energy(a[lo:hi], w[lo:hi])
        e_out = junction.weighted_energy(b_out[lo:hi], w[lo:hi])
        assert rel_error(e_out, e_in) < TOL_F32, f"junction {j}: {e_in!r} -> {e_out!r}"


# --------------------------------------------------------------------------
# Weights, energy helper and build-time validation
# --------------------------------------------------------------------------


def test_junction_weight_is_one_over_root_stiffness():
    for s in (0.25, 1.0, 4.0, 100.0):
        assert rel_error(junction.junction_weight(s), 1.0 / np.sqrt(s)) < TOL_F64
    s = np.array([0.25, 1.0, 4.0])
    assert np.allclose(junction.junction_weight(s), [2.0, 1.0, 0.5], rtol=0.0, atol=TOL_F64)


def test_weighted_energy():
    a = np.array([1.0, -2.0, 3.0])
    w = np.array([0.5, 2.0, 1.0])
    assert rel_error(junction.weighted_energy(a, w), 0.5 + 8.0 + 9.0) < TOL_F64


def test_scatter_one_rejects_bad_input():
    assert_raises(ValueError, junction.scatter_one, np.array([]), np.array([]))
    assert_raises(ValueError, junction.scatter_one, np.array([1.0, 2.0]), np.array([1.0]))


def test_validate_junctions_accepts_a_good_table():
    rng = np.random.default_rng(SEED + 9)
    _, w, indptr = _random_table(rng, n_junctions=20)
    junction.validate_junctions(indptr, w, len(w))


def test_validate_junctions_rejects_an_empty_junction():
    indptr = np.array([0, 3, 3, 6], dtype=np.int64)
    w = np.ones(6)
    exc = assert_raises(ValueError, junction.validate_junctions, indptr, w, 6)
    assert "connect no lines" in str(exc)


def test_validate_junctions_rejects_bad_layout():
    w = np.ones(6)
    # indptr[0] must be 0
    assert_raises(ValueError, junction.validate_junctions, np.array([1, 4, 7]), w, 6)
    # indptr[-1] must equal n_line_ends
    assert_raises(ValueError, junction.validate_junctions, np.array([0, 3, 5]), w, 6)
    # must be non-decreasing
    assert_raises(ValueError, junction.validate_junctions, np.array([0, 4, 2, 6]), w, 6)
    # must be integral
    assert_raises(ValueError, junction.validate_junctions, np.array([0.0, 3.0, 6.0]), w, 6)
    # w must match n_line_ends
    assert_raises(ValueError, junction.validate_junctions, np.array([0, 3, 6]), np.ones(5), 6)


def test_validate_junctions_rejects_bad_weights():
    indptr = np.array([0, 3, 6], dtype=np.int64)

    w = np.ones(6)
    w[4] = 0.0
    exc = assert_raises(ValueError, junction.validate_junctions, indptr, w, 6)
    assert "strictly positive" in str(exc)

    w = np.ones(6)
    w[1] = -1.0
    assert_raises(ValueError, junction.validate_junctions, indptr, w, 6)

    w = np.ones(6)
    w[2] = np.nan
    exc = assert_raises(ValueError, junction.validate_junctions, indptr, w, 6)
    assert "finite" in str(exc)


# --------------------------------------------------------------------------
# The exact checks CLAUDE.md v2 §9 lists, named so they are easy to find
# --------------------------------------------------------------------------


def test_v2_energy_conservation_for_1_3_4_and_7_lines_equal_and_unequal_weights():
    """v2 §9: "junction energy conservation for 1, 3, 4 and 7 lines, equal and
    unequal weights"."""
    rng = np.random.default_rng(SEED + 10)
    for n in (1, 3, 4, 7):
        # equal weights
        for stiffness in (0.25, 1.0, 4.0):
            w = np.full(n, junction.junction_weight(stiffness))
            for _ in range(20):
                a = rng.normal(size=n)
                _, b = junction.scatter_one(a, w)
                e_in = junction.weighted_energy(a, w)
                e_out = junction.weighted_energy(b, w)
                assert rel_error(e_out, e_in) < TOL_F64, f"n={n}, equal weights"
        # unequal weights
        for _ in range(100):
            a, w = _random_junction(rng, n)
            _, b = junction.scatter_one(a, w)
            e_in = junction.weighted_energy(a, w)
            e_out = junction.weighted_energy(b, w)
            assert rel_error(e_out, e_in) < TOL_F64, f"n={n}, unequal weights"


def test_v2_contact_is_four_lines_transmit_half_reflect_minus_half():
    """v2 §4.7, §9: a contact joins 4 lines; equal weights transmit 0.5, reflect -0.5.

    The chord model makes this the common case: a contact is both directions of
    chord i either side of q_i, and of chord j either side of q_j.
    """
    n_contact_lines = 4
    w = np.full(n_contact_lines, junction.junction_weight(1.0))
    for source in range(n_contact_lines):
        a = np.zeros(n_contact_lines)
        a[source] = 1.0
        p_j, b = junction.scatter_one(a, w)
        assert rel_error(p_j, 0.5) < TOL_F64
        for i in range(n_contact_lines):
            want = -0.5 if i == source else 0.5
            assert rel_error(b[i], want) < TOL_F64, (
                f"contact line {i} from source {source}: got {b[i]!r}, want {want!r}"
            )


def test_v2_free_end_is_one_line_and_reflects_everything():
    """v2 §4.1, §4.7, §9: a free end is a junction with one line; b = a."""
    rng = np.random.default_rng(SEED + 11)
    for stiffness in (0.25, 1.0, 4.0):
        w = np.array([junction.junction_weight(stiffness)])
        for _ in range(50):
            a = rng.normal(size=1)
            p_j, b = junction.scatter_one(a, w)
            assert rel_error(b[0], a[0]) < TOL_F64, f"free end: b={b[0]!r}, a={a[0]!r}"
            assert rel_error(p_j, 2.0 * a[0]) < TOL_F64
            assert rel_error(
                junction.weighted_energy(b, w), junction.weighted_energy(a, w)
            ) < TOL_F64
