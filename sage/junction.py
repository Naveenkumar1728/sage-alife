"""Lossless scattering junctions (CLAUDE.md §4.7).

At every contact junction, each step::

    a_i = wave arriving on connected line i
    w_i = junction weight of line i = 1 / sqrt(s_i)
    p_J = 2 * sum(w_i * a_i) / sum(w_i)
    b_i = p_J - a_i

Two properties follow, and both are confirmed numerically in
``tests/test_junction.py`` as CLAUDE.md §4.7 requires:

* energy is conserved: ``sum(w_i * a_i**2) == sum(w_i * b_i**2)``
* with equal weights, transmission from any line to any other is ``2/n`` and
  reflection back onto the arriving line is ``2/n - 1``

The reflection term is how a thread's own state changes as a consequence of
transmitting (CLAUDE.md §4.7). It is not simplified away anywhere in this
module.

Scope
-----
This module is deliberately free of state, configuration and I/O. It knows
nothing about threads, internal strings, points or regions: a junction is just
a contiguous run of line-ends. That is what lets the point-interior model stay
swappable (IMPLEMENTATION_PLAN.md §5) -- the geometry builder decides which
line-ends meet where, and this module only scatters.

Layout
------
``scatter_all`` takes the CSR layout that ``sim.py`` will use: flat per-line-end
arrays ``a`` and ``w``, and an ``indptr`` such that junction ``j`` owns the
line-ends ``indptr[j] .. indptr[j+1] - 1``. It is written so that
``numba.njit`` can be applied without restructuring -- plain loops, no Python
objects, no allocation inside the loop -- and it sums each junction's line-ends
in index order so that results stay bitwise reproducible under parallel
execution (IMPLEMENTATION_PLAN.md IC-2, IC-3; CLAUDE.md §4.13).

Numeric literals
----------------
The ``1`` and ``2`` below are structural constants of the junction rule as
written in CLAUDE.md §4.7, not tunable parameters, so they are not read from
config. ``tests/test_no_magic_numbers.py`` enforces that nothing else is.

Accumulation is in float64 regardless of the storage dtype of ``a`` and ``w``.
This is deterministic, it is what ``numba.njit`` produces for a ``0.0``
accumulator, and it keeps the energy identity tight even if float32 storage is
chosen (that choice is OPEN_QUESTIONS.md OQ-33).
"""

from __future__ import annotations

import numpy as np

__all__ = [
    "junction_weight",
    "scatter_one",
    "scatter_all",
    "weighted_energy",
    "validate_junctions",
]


def junction_weight(stiffness):
    """Junction weight of a line: ``w = 1 / sqrt(s)`` (CLAUDE.md §4.7).

    Accepts a scalar or an array. Stiffness must be strictly positive
    (CLAUDE.md §4.2); this is checked by :func:`validate_junctions` at build
    time rather than here, so that this stays a bare arithmetic helper.
    """
    return 1.0 / np.sqrt(stiffness)


def scatter_one(a, w):
    """Scatter a single junction. Returns ``(p_J, b)``.

    Reference implementation, used by tests and by anything that handles one
    junction at a time. The per-step kernel uses :func:`scatter_all` instead,
    which does not allocate.

    Parameters
    ----------
    a : array of the waves arriving on each connected line
    w : array of junction weights, same length as ``a``, all strictly positive

    Returns
    -------
    p_J : float, the junction value
    b : array of the departing waves, same shape and dtype as ``a``
    """
    a = np.asarray(a)
    w = np.asarray(w)
    if a.shape != w.shape:
        raise ValueError(f"a and w must have the same shape, got {a.shape} and {w.shape}")
    if a.size == 0:
        raise ValueError("a junction must connect at least one line")

    w_sum = float(np.sum(w, dtype=np.float64))
    wa_sum = float(np.sum(np.asarray(w, dtype=np.float64) * np.asarray(a, dtype=np.float64)))
    p_j = 2.0 * wa_sum / w_sum
    b = (p_j - a).astype(a.dtype, copy=False)
    return p_j, b


def scatter_all(a, w, indptr, p_out, b_out):
    """Scatter every junction, in place. The per-step kernel.

    Junction ``j`` owns the line-ends ``indptr[j] .. indptr[j+1] - 1``.

    Parameters
    ----------
    a : (n_line_ends,) waves arriving this step, one per line-end
    w : (n_line_ends,) junction weights, strictly positive
    indptr : (n_junctions + 1,) CSR offsets, non-decreasing, ``indptr[0] == 0``
    p_out : (n_junctions,) written with each junction's value p_J
    b_out : (n_line_ends,) written with the departing waves

    Notes
    -----
    Cost is O(number of line-ends), independent of any buffer length
    (CLAUDE.md §4.6). ``b_out`` may alias ``a``: every value of ``a`` in a
    junction is read into the accumulators before any of that junction's
    ``b_out`` entries are written.

    Call :func:`validate_junctions` once at build time. This function does not
    re-check its arguments, because it runs every step.
    """
    n_junctions = indptr.shape[0] - 1
    for j in range(n_junctions):
        lo = indptr[j]
        hi = indptr[j + 1]

        wa_sum = 0.0
        w_sum = 0.0
        for e in range(lo, hi):
            wa_sum += w[e] * a[e]
            w_sum += w[e]

        p_j = 2.0 * wa_sum / w_sum
        p_out[j] = p_j

        for e in range(lo, hi):
            b_out[e] = p_j - a[e]


def weighted_energy(a, w):
    """``sum(w_i * a_i**2)`` -- the quantity conserved by the junction rule.

    This is the junction energy of CLAUDE.md §4.7. It is *not* the per-bin
    subthreshold energy of §4.12, whose definition is still open
    (OPEN_QUESTIONS.md OQ-17).
    """
    a64 = np.asarray(a, dtype=np.float64)
    w64 = np.asarray(w, dtype=np.float64)
    return float(np.sum(w64 * a64 * a64))


def validate_junctions(indptr, w, n_line_ends):
    """Check a junction table once, at build time. Raises ``ValueError``.

    Verifies that the CSR layout is well formed, that no junction is empty, and
    that every weight is finite and strictly positive (which follows from
    stiffness ``s > 0``, CLAUDE.md §4.2).

    This does not check the minimum degree of §4.4 -- a junction's line count is
    a property of the point-interior model, and that belongs to ``geometry.py``.
    """
    indptr = np.asarray(indptr)
    w = np.asarray(w)

    if indptr.ndim != 1 or indptr.shape[0] < 2:
        raise ValueError(f"indptr must be 1-D with at least 2 entries, got shape {indptr.shape}")
    if not np.issubdtype(indptr.dtype, np.integer):
        raise ValueError(f"indptr must be an integer array, got dtype {indptr.dtype}")
    if indptr[0] != 0:
        raise ValueError(f"indptr[0] must be 0, got {indptr[0]}")
    if indptr[-1] != n_line_ends:
        raise ValueError(f"indptr[-1] must equal n_line_ends={n_line_ends}, got {indptr[-1]}")

    widths = np.diff(indptr)
    if np.any(widths < 0):
        raise ValueError("indptr must be non-decreasing")
    empty = np.flatnonzero(widths == 0)
    if empty.size:
        raise ValueError(
            f"{empty.size} junction(s) connect no lines, first at index {empty[0]}; "
            "every contact joins one thread end plus n-1 internal strings (CLAUDE.md §4.5)"
        )

    if w.shape != (n_line_ends,):
        raise ValueError(f"w must have shape ({n_line_ends},), got {w.shape}")
    if not np.all(np.isfinite(w)):
        raise ValueError("junction weights must all be finite")
    if np.any(w <= 0):
        bad = int(np.flatnonzero(w <= 0)[0])
        raise ValueError(
            f"junction weights must be strictly positive (w = 1/sqrt(s), s > 0), "
            f"got w[{bad}] = {w[bad]}"
        )
