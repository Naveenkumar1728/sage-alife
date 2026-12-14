"""Gradient of control, C = I(action ; outcome | context) (STAGE3_SPEC_DRAFT.md §3.26).

**REPORTED ONLY.** It never changes Sage or a verdict. C > 0 shows that Sage's actions affect
things, not that Sage knows it.

* ``cmi``: the plug-in estimate on discrete counts, in bits, with the Miller-Madow bias
  correction on each of the four entropies, I(A;O|X) = H(A,X) + H(O,X) - H(A,O,X) - H(X).
* ``shuffle_null``: A shuffled within each context stratum (keeps how often each action
  happens in each context), n times.
* ``control``: C, the shuffle mean, C minus the shuffle mean, and the share of shuffles at or
  above C; optionally a block bootstrap over groups (food episodes) for an interval of C.

Checked on fake data (tests/test_control.py): no effect, a planted effect of known size, and
confounding only.
"""

from __future__ import annotations

import numpy as np

__all__ = ["cmi", "shuffle_null", "control", "exact_mi_copy"]

_LN2 = np.log(2.0)
N_SHUFFLE = 1000                  # shuffles for the null (§3.26)
CI_LOW = 0.025                    # a 95% bootstrap interval
CI_HIGH = 0.975


def _codes(*cols) -> np.ndarray:
    """One integer code per row for the joint value of the given discrete columns."""
    out = np.zeros(len(cols[0]), np.int64)
    for c in cols:
        _, inv = np.unique(np.asarray(c), return_inverse=True)
        out = out * (int(inv.max()) + 1 if inv.size else 1) + inv
    return out


def _h_mm(codes: np.ndarray) -> float:
    """Entropy in bits, plug-in plus the Miller-Madow correction (K - 1) / (2 N ln 2)."""
    n = codes.size
    if n == 0:
        return 0.0
    _, c = np.unique(codes, return_counts=True)
    p = c / n
    return float(-(p * np.log2(p)).sum() + (c.size - 1) / (2.0 * n * _LN2))


def cmi(a, o, x=None) -> float:
    """I(A ; O | X) in bits (Miller-Madow corrected). ``x`` None: no context."""
    a, o = np.asarray(a), np.asarray(o)
    x = np.zeros(a.size, np.int64) if x is None else np.asarray(x)
    return _h_mm(_codes(a, x)) + _h_mm(_codes(o, x)) - _h_mm(_codes(a, o, x)) - _h_mm(_codes(x))


def shuffle_null(a, o, x, n: int, rng: np.random.Generator) -> np.ndarray:
    """C with A shuffled within each context stratum, ``n`` times."""
    a, o = np.asarray(a), np.asarray(o)
    x = np.zeros(a.size, np.int64) if x is None else np.asarray(x)
    xc = _codes(x)
    strata = [np.flatnonzero(xc == v) for v in np.unique(xc)]
    out = np.empty(n)
    b = a.copy()
    for i in range(n):
        for idx in strata:
            b[idx] = a[idx][rng.permutation(idx.size)]
        out[i] = cmi(b, o, x)
    return out


def control(a, o, x, rng: np.random.Generator, n_shuffle: int = N_SHUFFLE, groups=None,
            n_boot: int = 0) -> dict:
    """C, its shuffle null, and (with ``groups`` and ``n_boot``) a block-bootstrap interval of
    C minus the shuffle mean, resampling whole groups (food episodes) with replacement."""
    a, o = np.asarray(a), np.asarray(o)
    x = np.zeros(a.size, np.int64) if x is None else np.asarray(x)
    c = cmi(a, o, x)
    null = shuffle_null(a, o, x, n_shuffle, rng)
    out = {"n": int(a.size), "C_bits": c, "null_mean": float(null.mean()), "C_minus_null": float(c - null.mean()),
           "p_shuffle": float((np.sum(null >= c) + 1) / (n_shuffle + 1)),
           "actions": {str(k): int(v) for k, v in zip(*np.unique(a, return_counts=True))}}
    if groups is not None and n_boot > 0:
        g = np.asarray(groups)
        ids = np.unique(g)
        members = [np.flatnonzero(g == i) for i in ids]
        boots = np.empty(n_boot)
        for k in range(n_boot):
            pick = rng.integers(0, ids.size, ids.size)
            idx = np.concatenate([members[i] for i in pick])
            boots[k] = cmi(a[idx], o[idx], x[idx]) - out["null_mean"]
        out["boot_95"] = [float(np.quantile(boots, CI_LOW)), float(np.quantile(boots, CI_HIGH))]
        out["groups"] = int(ids.size)
    return out


def exact_mi_copy(p_a: np.ndarray, err: float) -> float:
    """Exact I(A ; O) in bits when O copies A, except that with probability ``err`` it is drawn
    uniformly from the k values instead (for the planted-effect check)."""
    p_a = np.asarray(p_a, np.float64)
    k = p_a.size
    joint = np.zeros((k, k))
    for i in range(k):
        joint[i] = p_a[i] * err / k
        joint[i, i] += p_a[i] * (1 - err)
    po = joint.sum(0)
    nz = joint > 0
    return float((joint[nz] * np.log2(joint[nz] / np.outer(p_a, po)[nz])).sum())
