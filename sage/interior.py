"""Point interiors: the chord model (CLAUDE.md v2 §4.5; §13 D6; §14 E1, E2, §14.1).

Every point is a small ball of radius ``r_p = 0.4 * d_nn``. Each thread at that
point passes through the ball as a straight **chord**, offset from the centre by
a random vector perpendicular to the thread's direction. Each chord's offset is
drawn once and never redrawn (§14 E1). Where two chords touch, that is a
**contact**, a junction of four lines.

Two kinds of contact, and only two:

* **Core of three** -- whitelist item A4, a hard rule. Three chords are chosen
  uniformly at random in every point and all three pairs among them are
  contacts, whatever their gap. The only authored structure inside a point.
* **Extra contacts** -- geometry only. Any other pair is a contact if and only
  if its gap is below ``delta``. No other rule (§1 rule 1).

``delta`` is not a free parameter: it is calibrated by bisection so that the
mean number of contacts per point equals the mean number of threads per point,
then frozen per N0 on the reference geometry (§4.5, §4.10).

§14 E1, E2 -- trimmed chords: a contact is never at a chord end
---------------------------------------------------------------
A contact is where threads touch *along their length*. Every chord is trimmed by
``s_min`` at each end, and every contact -- core or extra -- sits at the closest
points between the two **trimmed** segments. The gap ``g`` of a pair is the
distance between those points. The shortest possible chord is 1.2 r_p (at
rho_max = 0.8), so every trimmed chord is at least 1.0 r_p long. Nothing can
abort, and every tail is at least ``s_min`` long by construction.

**Exactly parallel chords.** Their closest points are not unique: every point
of the stretch where the two segments run side by side is equally close. The
contact is put at the **midpoint of that overlapping parameter range**. Chords
are treated as parallel when ``1 - (u_a . u_b)^2 <= 1e-12``. If the two
segments do not overlap at all, the closest points are a pair of ends and are
unique, so nothing needs choosing.

**Core spacing.** Each core chord carries exactly two core contacts. If they are
closer than ``s_min`` along the chord they are moved apart symmetrically about
their midpoint to exactly ``s_min``, keeping their order, and then shifted
together along the chord if either would leave the trimmed segment. Each chord
is handled on its own: moving a contact's point on chord i does not move its
partner point on chord j.

**Coinciding core contacts (§14.1, OQ-49).** When the two sit at exactly the
same position -- which happens when both clamp onto the same trim line -- they
have no order to keep. A fair coin from the geometry RNG stream decides which
takes the outer place (nearer the chord end); the other goes ``s_min`` inward.
One coin per such chord, drawn in ascending chord order after the offsets and
the core choice, so a build is reproducible from its seed.

§13 D6 -- the spacing floor
---------------------------
Extras are tested in increasing order of gap, and "an existing contact" means
any contact already accepted on that chord, core or extra. This also makes the
delta calibration well posed: raising delta only appends candidates to the end
of the order, so the accepted set grows monotonically.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from . import config as config_mod
from .geometry import Geometry, draw_thresholds

__all__ = [
    "InteriorError",
    "Interior",
    "segment_closest_points",
    "draw_chord_offsets",
    "build_chords",
    "find_contacts",
    "calibrate_delta",
    "build_interior",
]

_DIM = 3
_PARALLEL_EPS = 1e-12  # below this the two chords are treated as parallel
_BISECTION_MAX_STEPS = 60
_DELTA_HI_FACTOR = 2.0  # a gap can never exceed the ball diameter, 2 * r_p
_DOUBLE = 2.0
_CORE_CONTACTS_PER_CHORD = 2  # with a core of three, each core chord meets the other two
_TRIM_LINE_TOLERANCE = 1e-9  # in units of s_min: "on a trim line", up to rounding
_GAP_REPORT_QUANTILES = (0.0, 0.25, 0.5, 0.75, 1.0)
_PERCENT = 100


class InteriorError(Exception):
    """A point interior could not be built, or violates §4.5."""


@dataclass
class Interior:
    """Chords and contacts for every point.

    A chord runs from ``origin - half * direction`` (its **exit**, where the
    thread ends in a free end) to ``origin + half * direction`` (its **entry**,
    facing the other host). Arc position ``s`` along a chord is measured from
    the exit, so ``s`` runs from 0 to ``2 * half`` in the direction the path is
    traversed from that point's free end inwards.
    """

    chord_point: np.ndarray  # (C,) point index
    chord_thread: np.ndarray  # (C,) thread index
    chord_origin: np.ndarray  # (C, 3)
    chord_dir: np.ndarray  # (C, 3) unit, pointing toward the other host
    chord_half: np.ndarray  # (C,) half-length
    chord_of_thread_end: np.ndarray  # (E, 2) chord index for thread e at endpoint 0/1
    core_chords: np.ndarray  # (N, core_size) chord indices of each point's core
    contact_chords: np.ndarray  # (K, 2) chord indices
    contact_s: np.ndarray  # (K, 2) arc position on each chord, from its exit
    contact_core: np.ndarray  # (K,) bool
    r_p: float
    delta: float
    s_min: float
    stats: dict[str, Any] = field(default_factory=dict)

    @property
    def n_chords(self) -> int:
        return int(self.chord_point.shape[0])

    @property
    def n_contacts(self) -> int:
        return int(self.contact_chords.shape[0])

    def chord_length(self) -> np.ndarray:
        return _DOUBLE * self.chord_half

    def contacts_per_chord(self) -> np.ndarray:
        counts = np.zeros(self.n_chords, dtype=np.int64)
        if self.n_contacts:
            np.add.at(counts, self.contact_chords[:, 0], 1)
            np.add.at(counts, self.contact_chords[:, 1], 1)
        return counts


def _orthonormal_basis(u: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Two unit vectors perpendicular to each row of ``u`` and to each other."""
    helper = np.zeros_like(u)
    least = np.argmin(np.abs(u), axis=1)
    helper[np.arange(u.shape[0]), least] = 1.0
    e1 = np.cross(u, helper)
    e1 /= np.linalg.norm(e1, axis=1, keepdims=True)
    e2 = np.cross(u, e1)
    return e1, e2


def draw_chord_offsets(
    direction: np.ndarray, r_p: float, rho_max: float, rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray]:
    """Random perpendicular offsets and the resulting half-lengths (§4.5).

    The offset is uniform over a disk of radius ``rho_max * r_p`` perpendicular
    to ``direction``; the chord clipped to the ball then has half-length
    ``sqrt(r_p^2 - rho^2)``.
    """
    n = direction.shape[0]
    e1, e2 = _orthonormal_basis(direction)
    rho = rho_max * r_p * np.sqrt(rng.random(n))
    phi = _DOUBLE * np.pi * rng.random(n)
    offset = rho[:, None] * (np.cos(phi)[:, None] * e1 + np.sin(phi)[:, None] * e2)
    half = np.sqrt(np.maximum(r_p * r_p - rho * rho, 0.0))
    return offset, half


def build_chords(
    geom: Geometry, r_p: float, rho_max: float, rng: np.random.Generator
) -> tuple[np.ndarray, ...]:
    """One chord per (thread, host) pair (§4.5). Chords are grouped by point."""
    threads = geom.threads
    n_threads = threads.shape[0]

    host = np.concatenate([threads[:, 0], threads[:, 1]])
    other = np.concatenate([threads[:, 1], threads[:, 0]])
    thread_of_chord = np.concatenate([np.arange(n_threads), np.arange(n_threads)])
    end_of_chord = np.concatenate(
        [np.zeros(n_threads, dtype=np.int64), np.ones(n_threads, dtype=np.int64)]
    )

    order = np.argsort(host, kind="stable")
    host = host[order]
    other = other[order]
    thread_of_chord = thread_of_chord[order]
    end_of_chord = end_of_chord[order]

    direction = geom.points[other] - geom.points[host]
    norm = np.linalg.norm(direction, axis=1, keepdims=True)
    if np.any(norm == 0):
        raise InteriorError("a thread joins two coincident points; direction is undefined")
    direction = direction / norm

    offset, half = draw_chord_offsets(direction, r_p, rho_max, rng)
    origin = geom.points[host] + offset

    chord_of_thread_end = np.zeros((n_threads, _DOUBLE_INDEX), dtype=np.int64)
    chord_of_thread_end[thread_of_chord, end_of_chord] = np.arange(host.shape[0])

    return host, thread_of_chord, origin, direction, half, chord_of_thread_end


_DOUBLE_INDEX = 2


def segment_closest_points(
    p_a: np.ndarray,
    u_a: np.ndarray,
    h_a: np.ndarray,
    p_b: np.ndarray,
    u_b: np.ndarray,
    h_b: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Closest points between two batches of segments.

    Segment k is ``p[k] + t * u[k]`` for ``t`` in ``[-h[k], +h[k]]``, ``u`` a
    unit vector. Returns ``(t_a, t_b, gap)``.

    Exactly parallel segments (§14 E1): the closest points are not unique where
    the two run side by side, and the midpoint of the overlapping parameter
    range is returned. Segment b, projected on to line a, covers
    ``[c - h_b, c + h_b]`` with ``c = u_a . (p_b - p_a)``; the overlap is that
    interval intersected with ``[-h_a, +h_a]``.
    """
    r = p_a - p_b
    b = np.einsum("ij,ij->i", u_a, u_b)
    d = np.einsum("ij,ij->i", u_a, r)
    e = np.einsum("ij,ij->i", u_b, r)
    denom = 1.0 - b * b
    parallel = denom <= _PARALLEL_EPS
    safe = np.where(parallel, 1.0, denom)

    overlap_lo = np.maximum(-h_a, -d - h_b)
    overlap_hi = np.minimum(h_a, -d + h_b)
    midpoint = np.where(overlap_lo <= overlap_hi, (overlap_lo + overlap_hi) / _DOUBLE, 0.0)

    t_a = np.where(parallel, midpoint, (b * e - d) / safe)
    t_a = np.clip(t_a, -h_a, h_a)
    t_b = np.clip(b * t_a + e, -h_b, h_b)
    t_a = np.clip(b * t_b - d, -h_a, h_a)

    gap = np.linalg.norm((p_a + t_a[:, None] * u_a) - (p_b + t_b[:, None] * u_b), axis=1)
    return t_a, t_b, gap


def _point_chord_blocks(chord_point: np.ndarray, n_points: int) -> np.ndarray:
    """CSR offsets into the chord arrays, one block per point."""
    counts = np.bincount(chord_point, minlength=n_points)
    offsets = np.zeros(n_points + 1, dtype=np.int64)
    np.cumsum(counts, out=offsets[1:])
    return offsets


def _all_pairs(offsets: np.ndarray) -> np.ndarray:
    """Every within-point pair of chord indices, as a (P, 2) array."""
    pairs = []
    for lo, hi in zip(offsets[:-1], offsets[1:]):
        n = int(hi - lo)
        if n < _DOUBLE_INDEX:
            continue
        i, j = np.triu_indices(n, k=1)
        pairs.append(np.stack([i + lo, j + lo], axis=1))
    if not pairs:
        return np.zeros((0, 2), dtype=np.int64)
    return np.concatenate(pairs).astype(np.int64)


def _choose_core(offsets: np.ndarray, core_size: int, rng: np.random.Generator) -> np.ndarray:
    """``core_size`` chords chosen uniformly at random in each point (A4)."""
    n_points = offsets.shape[0] - 1
    core = np.zeros((n_points, core_size), dtype=np.int64)
    for pt in range(n_points):
        lo, hi = int(offsets[pt]), int(offsets[pt + 1])
        n = hi - lo
        if n < core_size:
            raise InteriorError(
                f"point {pt} has only {n} chords; the core of {core_size} needs at least "
                f"that many (§1a A4, §4.5). topology.min_degree should have prevented this."
            )
        core[pt] = lo + rng.choice(n, size=core_size, replace=False)
    return core


def _core_pair_indices(core_size: int) -> list[tuple[int, int]]:
    return [(a, b) for a in range(core_size) for b in range(a + 1, core_size)]


def _space_core_contacts(
    pair_chords: np.ndarray,
    pair_t: np.ndarray,
    pair_gap: np.ndarray,
    core_mask: np.ndarray,
    half_trim: np.ndarray,
    s_min: float,
    r_p: float,
    rng: np.random.Generator,
) -> dict[str, Any]:
    """§14 E1 core spacing and the §14.1 coin. Modifies ``pair_t`` in place.

    ``pair_t[k, side]`` is the position of pair k's contact on its chord
    ``pair_chords[k, side]``, measured from the chord's centre, so the trimmed
    segment is ``[-half_trim, +half_trim]``.
    """
    core_pairs = np.flatnonzero(core_mask)
    n_sides = pair_chords.shape[1]
    # One row per (core contact, side): which chord it sits on.
    entry_pair = np.repeat(core_pairs, n_sides)
    entry_side = np.tile(np.arange(n_sides), core_pairs.size)
    entry_chord = pair_chords[entry_pair, entry_side]

    order = np.argsort(entry_chord, kind="stable")
    entry_pair, entry_side, entry_chord = entry_pair[order], entry_side[order], entry_chord[order]
    if entry_chord.size % _CORE_CONTACTS_PER_CHORD or np.any(
        entry_chord[0::_CORE_CONTACTS_PER_CHORD] != entry_chord[1::_CORE_CONTACTS_PER_CHORD]
    ):
        raise InteriorError(
            "every core chord must carry exactly two core contacts (§14 E1); "
            "the core-spacing rule is only defined for a core of three"
        )
    first_pair, second_pair = entry_pair[0::2], entry_pair[1::2]
    first_side, second_side = entry_side[0::2], entry_side[1::2]
    chord = entry_chord[0::2]  # ascending chord order
    limit = half_trim[chord]

    x0 = pair_t[first_pair, first_side].copy()
    x1 = pair_t[second_pair, second_side].copy()
    placed = np.concatenate([x0, x1])
    placed_limit = np.concatenate([limit, limit])
    tolerance = _TRIM_LINE_TOLERANCE * s_min
    on_trim_as_placed = float(np.mean(np.abs(placed) >= placed_limit - tolerance))

    separation = x1 - x0
    close = np.abs(separation) < s_min
    tied = separation == 0.0

    # §14.1 (OQ-49): one fair coin per chord whose two core contacts coincide,
    # in ascending chord order. True: the first contact takes the outer place.
    coins = rng.random(int(tied.sum())) < _COIN_FAIR
    first_takes_outer = np.zeros(chord.shape[0], dtype=bool)
    first_takes_outer[tied] = coins

    half_gap = s_min / _DOUBLE
    centre = np.clip(
        (x0 + x1) / _DOUBLE, -(limit - half_gap), limit - half_gap
    )
    # Not tied: keep the order they already have along the chord.
    first_is_higher = separation < 0.0
    # Tied: "outer" is the place nearer the chord end, i.e. further from the
    # chord's centre. With the pair centred on ``centre`` that is the higher
    # place when centre >= 0 and the lower place otherwise.
    outer_is_higher = centre >= 0.0
    first_is_higher = np.where(tied, first_takes_outer == outer_is_higher, first_is_higher)

    new_first = np.where(first_is_higher, centre + half_gap, centre - half_gap)
    new_second = np.where(first_is_higher, centre - half_gap, centre + half_gap)
    pair_t[first_pair[close], first_side[close]] = new_first[close]
    pair_t[second_pair[close], second_side[close]] = new_second[close]

    final = np.concatenate([pair_t[first_pair, first_side], pair_t[second_pair, second_side]])
    final_on_trim = np.abs(final) >= placed_limit - tolerance
    both_sides = np.abs(pair_t[core_pairs]) >= half_trim[pair_chords[core_pairs]] - tolerance

    gaps = pair_gap[core_pairs]
    return {
        "core_contacts": int(core_pairs.size),
        "core_chords": int(chord.shape[0]),
        "core_gap_over_r_p": {
            f"q{int(q * _PERCENT):03d}": float(np.quantile(gaps, q) / r_p)
            for q in _GAP_REPORT_QUANTILES
        },
        "core_gap_mean_over_r_p": float(gaps.mean() / r_p),
        # "fraction of core contacts sitting on a trim line", both ways of counting
        "core_contact_ends_on_trim_line_as_placed": on_trim_as_placed,
        "core_contact_ends_on_trim_line": float(np.mean(final_on_trim)),
        "core_contacts_touching_a_trim_line": float(np.mean(both_sides.any(axis=1))),
        "core_spacing_adjustments": int(close.sum()),
        "core_spacing_adjustments_fraction_of_core_chords": float(np.mean(close)),
        "core_coin_flips": int(tied.sum()),
        "core_coin_flips_fraction_of_core_chords": float(np.mean(tied)),
    }


_COIN_FAIR = 0.5


def _accept_extras(
    candidate_order: np.ndarray,
    pair_chords: np.ndarray,
    pair_s: np.ndarray,
    n_chords: int,
    core_mask: np.ndarray,
    s_min: float,
) -> np.ndarray:
    """Apply the spacing floor, in the given candidate order (§13 D6).

    Core contacts are placed first and are never skipped. Each candidate extra
    is tested against every contact already accepted on either of its chords.
    """
    on_chord: list[list[float]] = [[] for _ in range(n_chords)]
    for k in np.flatnonzero(core_mask):
        ci, cj = pair_chords[k]
        on_chord[ci].append(float(pair_s[k, 0]))
        on_chord[cj].append(float(pair_s[k, 1]))

    accept = core_mask.copy()
    for k in candidate_order:
        ci, cj = pair_chords[k]
        s_i = float(pair_s[k, 0])
        s_j = float(pair_s[k, 1])
        if any(abs(s_i - s) < s_min for s in on_chord[ci]):
            continue
        if any(abs(s_j - s) < s_min for s in on_chord[cj]):
            continue
        accept[k] = True
        on_chord[ci].append(s_i)
        on_chord[cj].append(s_j)
    return accept


def _contacts_for_delta(
    delta: float,
    pair_chords: np.ndarray,
    pair_s: np.ndarray,
    pair_gap: np.ndarray,
    gap_order: np.ndarray,
    core_mask: np.ndarray,
    n_chords: int,
    s_min: float,
) -> np.ndarray:
    """Accept mask for a given delta: core contacts plus extras within delta (§14 E2)."""
    selector = (pair_gap[gap_order] < delta) & ~core_mask[gap_order]
    return _accept_extras(gap_order[selector], pair_chords, pair_s, n_chords, core_mask, s_min)


def calibrate_delta(
    pair_chords: np.ndarray,
    pair_s: np.ndarray,
    pair_gap: np.ndarray,
    core_mask: np.ndarray,
    n_chords: int,
    n_points: int,
    target_contacts_per_point: float,
    s_min: float,
    r_p: float,
    tolerance: float,
) -> tuple[float, np.ndarray, dict[str, Any]]:
    """Bisect delta so mean contacts per point hits the target (§4.5)."""
    gap_order = np.argsort(pair_gap, kind="stable")

    def mean_contacts(delta: float) -> tuple[float, np.ndarray]:
        mask = _contacts_for_delta(
            delta, pair_chords, pair_s, pair_gap, gap_order, core_mask, n_chords, s_min
        )
        return float(mask.sum()) / n_points, mask

    lo, hi = 0.0, _DELTA_HI_FACTOR * r_p
    hi_value, hi_mask = mean_contacts(hi)
    if hi_value < target_contacts_per_point * (1.0 - tolerance):
        return hi, hi_mask, {
            "delta_over_r_p": hi / r_p,
            "mean_contacts_per_point": hi_value,
            "target_contacts_per_point": target_contacts_per_point,
            "relative_error": abs(hi_value - target_contacts_per_point)
            / target_contacts_per_point,
            "converged": False,
            "steps": 0,
            "note": "target unreachable: every chord pair the spacing floor allows is a contact",
        }

    best_delta, best_mask = lo, mean_contacts(lo)[1]
    steps = 0
    for steps in range(1, _BISECTION_MAX_STEPS + 1):
        mid = (lo + hi) / _DOUBLE
        value, mask = mean_contacts(mid)
        best_delta, best_mask = mid, mask
        if abs(value - target_contacts_per_point) <= tolerance * target_contacts_per_point:
            break
        if value < target_contacts_per_point:
            lo = mid
        else:
            hi = mid

    achieved = float(best_mask.sum()) / n_points
    return best_delta, best_mask, {
        "delta_over_r_p": best_delta / r_p,
        "mean_contacts_per_point": achieved,
        "target_contacts_per_point": target_contacts_per_point,
        "relative_error": abs(achieved - target_contacts_per_point) / target_contacts_per_point,
        "converged": abs(achieved - target_contacts_per_point)
        <= tolerance * target_contacts_per_point,
        "steps": steps,
    }


def find_contacts(
    geom: Geometry,
    chord_point: np.ndarray,
    origin: np.ndarray,
    direction: np.ndarray,
    half: np.ndarray,
    core: np.ndarray,
    cfg: dict[str, Any],
    r_p: float,
    s_min: float,
    delta: float | None,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float, dict[str, Any]]:
    """Contacts for every point (§4.5, §13 D6, §14 E1, E2).

    ``delta = None`` calibrates it; a value reuses a frozen one (§4.10). ``rng``
    is the geometry stream; it is used only for the §14.1 coins.
    """
    tolerance = config_mod.require(cfg, "point_interior.delta_tolerance")
    n_points = geom.n_points
    n_chords = chord_point.shape[0]
    offsets = _point_chord_blocks(chord_point, n_points)

    pair_chords = _all_pairs(offsets)
    if pair_chords.shape[0] == 0:
        raise InteriorError("no chord pairs; every point must host at least 3 threads (§4.4)")

    # §14 E1, E2: every chord is trimmed by s_min at each end, and every closest
    # point and every gap is taken between the trimmed segments.
    half_trim = half - s_min
    if np.any(half_trim <= 0.0):
        raise InteriorError(
            "a chord is no longer than 2 * s_min, so nothing is left after trimming; "
            "rho_max and s_min_factor must leave every trimmed chord a positive length"
        )

    i, j = pair_chords[:, 0], pair_chords[:, 1]
    t_i, t_j, gap = segment_closest_points(
        origin[i], direction[i], half_trim[i], origin[j], direction[j], half_trim[j]
    )
    pair_t = np.stack([t_i, t_j], axis=1)

    pair_lookup = {(int(a), int(b)): k for k, (a, b) in enumerate(pair_chords)}
    core_mask = np.zeros(pair_chords.shape[0], dtype=bool)
    for pt in range(core.shape[0]):
        chosen = core[pt]
        for a_idx, b_idx in _core_pair_indices(core.shape[1]):
            a, b = int(chosen[a_idx]), int(chosen[b_idx])
            core_mask[pair_lookup[(a, b) if a < b else (b, a)]] = True

    core_info = _space_core_contacts(
        pair_chords, pair_t, gap, core_mask, half_trim, s_min, r_p, rng
    )
    # Arc position from the chord's exit, which is what the piece table uses.
    pair_s = pair_t + np.stack([half[i], half[j]], axis=1)

    target = _DOUBLE * geom.n_threads / n_points  # mean threads per point (§4.5)

    if delta is None:
        delta, accept, info = calibrate_delta(
            pair_chords, pair_s, gap, core_mask, n_chords, n_points,
            target, s_min, r_p, tolerance,
        )
    else:
        gap_order = np.argsort(gap, kind="stable")
        accept = _contacts_for_delta(
            delta, pair_chords, pair_s, gap, gap_order, core_mask, n_chords, s_min
        )
        achieved = float(accept.sum()) / n_points
        info = {
            "delta_over_r_p": delta / r_p,
            "mean_contacts_per_point": achieved,
            "target_contacts_per_point": target,
            "relative_error": abs(achieved - target) / target,
            "reused_frozen_delta": True,
        }

    within_delta = (gap < delta) & ~core_mask
    info["extras_within_delta"] = int(within_delta.sum())
    info["extras_accepted"] = int(np.sum(accept & ~core_mask))
    info["extras_skipped_by_spacing_floor"] = int(
        within_delta.sum() - info["extras_accepted"]
    )
    info["s_min"] = s_min
    info.update(core_info)

    keep = np.flatnonzero(accept)
    return pair_chords[keep], pair_s[keep], core_mask[keep], delta, info


def build_interior(
    geom: Geometry,
    cfg: dict[str, Any],
    rng: np.random.Generator,
    *,
    delta: float | None = None,
) -> Interior:
    """Build every point's chords and contacts (§4.5, §13 D6, §14 E1, E2)."""
    r_p_factor = config_mod.require(cfg, "point_interior.r_p_factor")
    rho_max = config_mod.require(cfg, "point_interior.rho_max")
    core_size = config_mod.require(cfg, "point_interior.core_size")
    s_min_factor = config_mod.require(cfg, "point_interior.s_min_factor")
    model = config_mod.require(cfg, "point_interior.model")
    if model != "chord":  # pragma: no cover - config validation restricts this
        raise InteriorError(f"unknown point_interior.model {model!r}")

    r_p = r_p_factor * geom.d_nn
    s_min = s_min_factor * r_p

    chord_point, chord_thread, origin, direction, half, chord_of_thread_end = build_chords(
        geom, r_p, rho_max, rng
    )
    offsets = _point_chord_blocks(chord_point, geom.n_points)
    core = _choose_core(offsets, core_size, rng)

    contact_chords, contact_s, contact_core, delta, info = find_contacts(
        geom, chord_point, origin, direction, half, core, cfg, r_p, s_min, delta, rng
    )

    interior = Interior(
        chord_point=chord_point,
        chord_thread=chord_thread,
        chord_origin=origin,
        chord_dir=direction,
        chord_half=half,
        chord_of_thread_end=chord_of_thread_end,
        core_chords=core,
        contact_chords=contact_chords,
        contact_s=contact_s,
        contact_core=contact_core,
        r_p=r_p,
        delta=delta,
        s_min=s_min,
        stats=dict(info),
    )

    per_chord = interior.contacts_per_chord()
    unconnected = int(np.sum(per_chord == 0))
    connected_per_point = np.bincount(chord_point[per_chord > 0], minlength=geom.n_points)

    interior.stats.update(
        {
            "r_p": r_p,
            "r_p_over_d_nn": r_p_factor,
            "n_chords": int(chord_point.shape[0]),
            "n_contacts": int(contact_chords.shape[0]),
            "chord_length_mean": float(np.mean(_DOUBLE * half)),
            "chord_length_over_r_p_mean": float(np.mean(_DOUBLE * half) / r_p),
            "contacts_per_chord_mean": float(per_chord.mean()),
            "unconnected_chords": unconnected,
            "unconnected_chord_fraction": float(unconnected) / chord_point.shape[0],
            "connected_threads_per_point_min": int(connected_per_point.min()),
            "connected_threads_per_point_mean": float(connected_per_point.mean()),
        }
    )

    min_connected = interior.stats["connected_threads_per_point_min"]
    if min_connected < core_size:
        raise InteriorError(
            f"a point has only {min_connected} connected threads; the core of {core_size} "
            f"guarantees at least that many (§4.5)"
        )

    # §15 D1: the per-point firing thresholds are the geometry stream's last draw,
    # so nothing drawn before them changes.
    draw_thresholds(geom, cfg, rng)

    return interior
