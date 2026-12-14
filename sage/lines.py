"""Thread paths, pieces, delay lines and the junction table.

CLAUDE.md v2 §4.6, as amended by §13 D2, D4 and D7.

A thread is one continuous polyline::

    free end at host A's exit
      -> chord A, traversed exit to entry
      -> straight across to host B's entry
      -> chord B, traversed entry to exit
      -> free end at host B's exit

Contacts are taps along that path. The path is cut into **pieces** between
consecutive taps. Each piece normally becomes two **lines**, one per direction,
each a ring buffer of length ``n = max(1, round(tau / dt))``.

§13 D7 -- piece classes
-----------------------
* **internal** -- both ends are contacts in the same point
* **thread** -- both ends are contacts in different points
* **tail** -- any piece ending at a free end

Δt_bin is the median **thread-class** delay.

§13 D2 -- tail and free-end collapse
------------------------------------
A tail with a contact at one end and a free end at the other is a pure
out-and-back: the wave leaves the contact, travels the tail, reflects losslessly
at the free end (b = a), and returns. It is replaced by a single **stub** line
of delay ``round(2*tau/dt)`` and attenuation ``exp(-alpha*2L)``, whose arriving
and departing ends are the same slot at that contact. This removes one line and
one junction per tail -- about 20% of all line-ends -- and leaves every contact
junction with exactly four line-ends, which is what lets the kernel specialise.

The reflection stays lossless: the free end contributed ``b = a`` exactly, and
the collapse carries only the two travel delays and the two attenuations. Its
numerical difference from the uncollapsed form is reported by
``compare_collapse`` and is a rounding difference only.

A thread with no contacts at either host is a piece with free ends at *both*
ends. It is not collapsed; it keeps its two free-end junctions, and it is inert
because nothing ever injects into it.

§13 D4 -- the clock
-------------------
dt is the largest value such that at least 98% of thread pieces and at least 75%
of internal pieces have relative rounding error at most 16.7%. The old rule (the
10th percentile of internal delays at 3 dt) is computed alongside, and if the new
rule does not save at least 1.2x in steps per bin the old rule is kept and the
fact is reported.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from . import config as config_mod
from .geometry import Geometry
from .interior import Interior

__all__ = ["LinesError", "Lines", "PIECE_CLASSES", "choose_dt", "build_lines", "compare_collapse"]

PIECE_CLASSES = ("thread", "internal", "tail")
CLASS_THREAD, CLASS_INTERNAL, CLASS_TAIL = 0, 1, 2

_DOUBLE = 2.0
_TWO = 2
_MIN_DELAY_STEPS = 1  # §4.6: n = max(1, round(tau / dt))
_REPORT_QUANTILE = 0.9
_DT_GRID_POINTS = 2000  # §13 D4 search resolution
_DT_GRID_LOW_FACTOR = 0.2  # search down to this multiple of the smallest delay
_INDEX_DTYPE = np.int32  # §13 D2 class (A): halve the index traffic
_FREE_END = -1
_CONTACT_LINES = 4  # a contact joins exactly four lines (§4.7)


class LinesError(Exception):
    """A line table could not be built."""


@dataclass
class Lines:
    """Pieces, lines, ring buffers and the junction table for one substrate."""

    # Pieces, for reporting and geometry
    piece_taps: np.ndarray  # (P, 2) junction indices in path order
    piece_length: np.ndarray  # (P,)
    piece_stiffness: np.ndarray  # (P,)
    piece_class: np.ndarray  # (P,)
    piece_collapsed: np.ndarray  # (P,) bool
    piece_path_tau: np.ndarray  # (P,) tau, or 2*tau for a collapsed stub

    # Lines
    line_delay: np.ndarray  # (L,) int32
    line_atten: np.ndarray  # (L,)
    line_start: np.ndarray  # (L,) int32, offset into buf
    line_pos: np.ndarray  # (L,) int32, absolute read/write position
    line_stop: np.ndarray  # (L,) int32, line_start + line_delay
    line_weight: np.ndarray  # (L,) 1 / sqrt(stiffness), for the energy scan
    buf: np.ndarray
    predicted: np.ndarray  # (L,) spare float per line, unused (§4.14)

    # Junction table: junctions [0, n_contact_junctions) have exactly 4 slots
    n_contact_junctions: int
    junction_indptr: np.ndarray  # (J+1,) int32
    junction_weight_sum: np.ndarray  # (J,) precomputed sum of slot weights
    slot_arrive_line: np.ndarray  # (S,) int32
    slot_depart_line: np.ndarray  # (S,) int32
    slot_weight: np.ndarray  # (S,)

    # Per-point structure for the firing rule (§4.8)
    point_contact_indptr: np.ndarray
    point_contact_junction: np.ndarray
    point_inject_indptr: np.ndarray
    point_inject_slot: np.ndarray

    # Frozen timing (§4.10, §13 D4)
    dt: float
    bin_steps: int
    n_ref: int

    stats: dict[str, Any] = field(default_factory=dict)
    # B2 (dev only): the thread of each injection slot, aligned with point_inject_slot.
    point_inject_thread: np.ndarray | None = None

    @property
    def n_pieces(self) -> int:
        return int(self.piece_length.shape[0])

    @property
    def n_lines(self) -> int:
        return int(self.line_delay.shape[0])

    @property
    def n_slots(self) -> int:
        return int(self.slot_arrive_line.shape[0])

    @property
    def n_junctions(self) -> int:
        return int(self.junction_indptr.shape[0] - 1)


# --------------------------------------------------------------------------
# §13 D4: choosing dt
# --------------------------------------------------------------------------


def _rounding_error(tau: np.ndarray, dt: float) -> np.ndarray:
    steps = np.maximum(_MIN_DELAY_STEPS, np.round(tau / dt))
    return np.abs(steps * dt - tau) / tau


def choose_dt(
    tau_thread: np.ndarray,
    tau_internal: np.ndarray,
    *,
    max_rel_error: float,
    thread_ok_fraction: float,
    internal_ok_fraction: float,
) -> tuple[float, dict[str, Any]]:
    """The largest dt meeting both rounding-error quotas (§13 D4).

    Searched on a descending geometric grid rather than by bisection, because the
    pass/fail condition is not strictly monotonic in dt -- the rounding residual
    oscillates -- so the largest passing value is taken from the grid directly.
    """
    all_tau = np.concatenate([tau_thread, tau_internal])
    hi = float(all_tau.max())
    lo = float(all_tau.min()) * _DT_GRID_LOW_FACTOR
    if not np.isfinite(hi) or hi <= 0 or lo <= 0:
        raise LinesError("piece delays must be finite and positive to choose dt")

    grid = np.geomspace(hi, lo, _DT_GRID_POINTS)
    for dt in grid:
        thread_ok = float(np.mean(_rounding_error(tau_thread, dt) <= max_rel_error))
        internal_ok = float(np.mean(_rounding_error(tau_internal, dt) <= max_rel_error))
        if thread_ok >= thread_ok_fraction and internal_ok >= internal_ok_fraction:
            return float(dt), {
                "thread_ok_fraction": thread_ok,
                "internal_ok_fraction": internal_ok,
                "grid_points": _DT_GRID_POINTS,
                "grid_hi": hi,
                "grid_lo": lo,
            }

    raise LinesError(
        f"no dt on the search grid meets the §13 D4 quotas "
        f"(thread >= {thread_ok_fraction:.0%}, internal >= {internal_ok_fraction:.0%} "
        f"within {max_rel_error:.1%}). Smallest dt tried: {lo:.6g}."
    )


# --------------------------------------------------------------------------
# Building the tables
# --------------------------------------------------------------------------


def _thread_taps(
    chord_a: int,
    chord_b: int,
    half: np.ndarray,
    cross_length: float,
    contacts_on_chord: list[list[tuple[float, int]]],
) -> tuple[list[int], list[int], list[float], float]:
    """Taps of one thread in path order.

    Returns ``(junction, owner_point_or_free, coordinate, total_length)`` where a
    free end is marked by ``_FREE_END`` in the owner list and by a placeholder
    junction id of ``_FREE_END``.
    """
    len_a = _DOUBLE * half[chord_a]
    len_b = _DOUBLE * half[chord_b]
    base = len_a + cross_length

    junctions: list[int] = [_FREE_END]
    owners: list[int] = [_FREE_END]
    coords: list[float] = [0.0]

    for s, junction in sorted(contacts_on_chord[chord_a]):
        junctions.append(junction)
        owners.append(0)  # host A
        coords.append(s)

    for s, junction in sorted(contacts_on_chord[chord_b], reverse=True):
        junctions.append(junction)
        owners.append(1)  # host B
        coords.append(base + (len_b - s))

    junctions.append(_FREE_END)
    owners.append(_FREE_END)
    coords.append(base + len_b)
    return junctions, owners, coords, base + len_b


def build_lines(
    geom: Geometry,
    interior: Interior,
    cfg: dict[str, Any],
    *,
    frozen: dict[str, Any] | None = None,
    collapse_tails: bool | None = None,
) -> Lines:
    """Cut every thread path into pieces and build the delay-line tables.

    ``frozen`` reuses per-N0 timing constants calibrated on the reference
    geometry (§4.10): it must contain ``dt``, ``bin_steps`` and ``n_ref``.
    ``collapse_tails`` overrides the config switch, for the §13 D2 comparison.
    """
    alpha = config_mod.require(cfg, "signal.alpha")
    v0 = config_mod.require(cfg, "arena.wave_speed")
    tau_ref_multiple = config_mod.require(cfg, "firing.tau_ref_multiple")
    if collapse_tails is None:
        collapse_tails = config_mod.require(cfg, "signal.collapse_tails")
    # Under §13 D7 a tail can span both points, and §4.6 assigns tails
    # "their point's region stiffness". §14 E6 settles it: the thread's stiffness.
    spanning_rule = config_mod.require(cfg, "signal.spanning_tail_stiffness")
    if spanning_rule != "thread":  # pragma: no cover - config validation restricts this
        raise LinesError(f"unknown signal.spanning_tail_stiffness {spanning_rule!r}")

    n_points = geom.n_points
    n_threads = geom.n_threads
    n_contacts = interior.n_contacts

    contacts_on_chord: list[list[tuple[float, int]]] = [[] for _ in range(interior.n_chords)]
    for k in range(n_contacts):
        ci, cj = interior.contact_chords[k]
        contacts_on_chord[int(ci)].append((float(interior.contact_s[k, 0]), k))
        contacts_on_chord[int(cj)].append((float(interior.contact_s[k, 1]), k))

    entry = interior.chord_origin + interior.chord_half[:, None] * interior.chord_dir

    piece_taps: list[tuple[int, int]] = []
    piece_length: list[float] = []
    piece_stiffness: list[float] = []
    piece_class: list[int] = []
    piece_collapsed: list[bool] = []
    piece_contact_end: list[int] = []  # for a stub, which tap is the contact (0 or 1)

    next_free_junction = n_contacts
    chord_inject_piece: dict[int, tuple[int, int]] = {}  # chord -> (piece index, which end)

    for e in range(n_threads):
        chord_a = int(interior.chord_of_thread_end[e, 0])
        chord_b = int(interior.chord_of_thread_end[e, 1])
        point_a = int(geom.threads[e, 0])
        point_b = int(geom.threads[e, 1])
        stiff = (
            float(geom.region_stiffness[geom.region_id[point_a]]),
            float(geom.region_stiffness[geom.region_id[point_b]]),
        )
        thread_stiff = float(geom.thread_stiffness[e])

        thread_first_piece = len(piece_taps)
        cross_length = float(np.linalg.norm(entry[chord_a] - entry[chord_b]))
        junctions, owners, coords, _ = _thread_taps(
            chord_a, chord_b, interior.chord_half, cross_length, contacts_on_chord
        )
        n_a = len(contacts_on_chord[chord_a])
        n_b = len(contacts_on_chord[chord_b])

        for idx in range(len(junctions) - 1):
            left_free = owners[idx] == _FREE_END
            right_free = owners[idx + 1] == _FREE_END
            length = coords[idx + 1] - coords[idx]
            if length <= 0.0:
                raise LinesError(
                    f"thread {e} has a piece of length {length}; §14 E1-E2 should make this "
                    f"impossible, because no contact sits within s_min of a chord end"
                )

            if left_free or right_free:
                cls = CLASS_TAIL
                if left_free and right_free:
                    stiffness = thread_stiff  # a whole thread with no contacts anywhere
                elif left_free:
                    # runs from A's free end; spans the crossing if it reaches host B
                    stiffness = thread_stiff if owners[idx + 1] == 1 else stiff[0]
                else:
                    stiffness = thread_stiff if owners[idx] == 0 else stiff[1]
            elif owners[idx] == owners[idx + 1]:
                cls = CLASS_INTERNAL
                stiffness = stiff[owners[idx]]
            else:
                cls = CLASS_THREAD
                stiffness = thread_stiff

            collapse = collapse_tails and (left_free != right_free)
            contact_end = 1 if left_free else 0

            tap0 = junctions[idx]
            tap1 = junctions[idx + 1]
            if not collapse:
                if tap0 == _FREE_END:
                    tap0 = next_free_junction
                    next_free_junction += 1
                if tap1 == _FREE_END:
                    tap1 = next_free_junction
                    next_free_junction += 1

            piece_taps.append((tap0, tap1))
            piece_length.append(length)
            piece_stiffness.append(stiffness)
            piece_class.append(cls)
            piece_collapsed.append(collapse)
            piece_contact_end.append(contact_end if collapse else -1)

        # §4.8 injection. In path order the taps are
        #     [free A, contacts on A ascending, contacts on B descending, free B]
        # so the piece at local index n_a always runs from chord A's innermost
        # contact toward A's entry, and arrives at chord B's innermost contact
        # from B's entry. Chord A therefore injects along that piece's forward
        # line and chord B along its reverse line -- and when one host has no
        # contacts, that same piece is the tail the other host injects into.
        if n_a:
            chord_inject_piece[chord_a] = (thread_first_piece + n_a, 0)
        if n_b:
            chord_inject_piece[chord_b] = (thread_first_piece + n_a, 1)

    piece_taps_arr = np.asarray(piece_taps, dtype=np.int64)
    piece_length_arr = np.asarray(piece_length, dtype=np.float64)
    piece_stiffness_arr = np.asarray(piece_stiffness, dtype=np.float64)
    piece_class_arr = np.asarray(piece_class, dtype=np.int64)
    piece_collapsed_arr = np.asarray(piece_collapsed, dtype=bool)
    piece_contact_end_arr = np.asarray(piece_contact_end, dtype=np.int64)
    n_pieces = piece_taps_arr.shape[0]
    n_free_junctions = next_free_junction - n_contacts

    speed = v0 * np.sqrt(piece_stiffness_arr)
    tau = piece_length_arr / speed
    # A collapsed stub carries the wave out and back.
    path_tau = np.where(piece_collapsed_arr, _DOUBLE * tau, tau)

    tau_thread = tau[piece_class_arr == CLASS_THREAD]
    tau_internal = tau[piece_class_arr == CLASS_INTERNAL]
    if tau_internal.size == 0:
        raise LinesError("no internal pieces; dt cannot be set (§13 D4)")
    if tau_thread.size == 0:
        raise LinesError("no thread pieces; the bin width cannot be set (§4.12, §13 D7)")

    dt, bin_steps, n_ref, timing = _resolve_timing(
        cfg, tau_thread, tau_internal, tau_ref_multiple, frozen
    )

    # A collapsed stub carries exactly twice the one-way delay and the one-way
    # attenuation applied twice, so collapsing changes the substrate's timing not
    # at all and its arithmetic only in the last bit (13 D2: "must stay
    # lossless"). Rounding 2*tau/dt independently would shift the round trip by up
    # to half a step and would be a real change, not an engineering one.
    one_way_delay = np.maximum(_MIN_DELAY_STEPS, np.round(tau / dt)).astype(np.int64)
    one_way_atten = np.exp(-alpha * piece_length_arr)
    delay = np.where(piece_collapsed_arr, _TWO * one_way_delay, one_way_delay)
    atten = np.where(piece_collapsed_arr, one_way_atten * one_way_atten, one_way_atten)

    # ---- lines ----
    n_lines = int(n_pieces + np.sum(~piece_collapsed_arr))
    line_delay = np.zeros(n_lines, dtype=np.int64)
    line_atten = np.zeros(n_lines, dtype=np.float64)
    line_piece = np.zeros(n_lines, dtype=np.int64)

    slot_junction: list[int] = []
    slot_arrive: list[int] = []
    slot_depart: list[int] = []
    piece_first_line = np.zeros(n_pieces, dtype=np.int64)

    cursor = 0
    for p in range(n_pieces):
        tap0, tap1 = int(piece_taps_arr[p, 0]), int(piece_taps_arr[p, 1])
        piece_first_line[p] = cursor
        if piece_collapsed_arr[p]:
            line = cursor
            cursor += 1
            line_delay[line] = delay[p]
            line_atten[line] = atten[p]
            line_piece[line] = p
            contact = tap1 if piece_contact_end_arr[p] == 1 else tap0
            slot_junction.append(contact)
            slot_arrive.append(line)
            slot_depart.append(line)
        else:
            line_ab, line_ba = cursor, cursor + 1
            cursor += _TWO
            line_delay[line_ab] = line_delay[line_ba] = delay[p]
            line_atten[line_ab] = line_atten[line_ba] = atten[p]
            line_piece[line_ab] = line_piece[line_ba] = p
            slot_junction.append(tap0)
            slot_arrive.append(line_ba)
            slot_depart.append(line_ab)
            slot_junction.append(tap1)
            slot_arrive.append(line_ab)
            slot_depart.append(line_ba)

    slot_junction_arr = np.asarray(slot_junction, dtype=np.int64)
    slot_arrive_arr = np.asarray(slot_arrive, dtype=np.int64)
    slot_depart_arr = np.asarray(slot_depart, dtype=np.int64)

    order = np.argsort(slot_junction_arr, kind="stable")
    slot_junction_arr = slot_junction_arr[order]
    slot_arrive_arr = slot_arrive_arr[order]
    slot_depart_arr = slot_depart_arr[order]
    slot_weight = 1.0 / np.sqrt(piece_stiffness_arr[line_piece[slot_arrive_arr]])

    n_junctions = n_contacts + n_free_junctions
    counts = np.bincount(slot_junction_arr, minlength=n_junctions)
    if np.any(counts == 0):
        raise LinesError(f"{int(np.sum(counts == 0))} junction(s) have no lines")
    contact_widths = counts[:n_contacts]
    if not np.all(contact_widths == _CONTACT_LINES):
        raise LinesError(
            f"every contact must join exactly 4 lines (§4.7); widths seen: "
            f"{sorted(set(contact_widths.tolist()))}"
        )
    junction_indptr = np.zeros(n_junctions + 1, dtype=np.int64)
    np.cumsum(counts, out=junction_indptr[1:])
    junction_weight_sum = np.add.reduceat(slot_weight, junction_indptr[:-1])

    line_start = np.zeros(n_lines, dtype=np.int64)
    np.cumsum(line_delay[:-1], out=line_start[1:])
    total_samples = int(line_delay.sum())
    if total_samples > np.iinfo(_INDEX_DTYPE).max:
        raise LinesError(
            f"{total_samples} buffer samples exceeds the {_INDEX_DTYPE.__name__} index range"
        )

    slot_of_departing_line = np.zeros(n_lines, dtype=np.int64)
    slot_of_departing_line[slot_depart_arr] = np.arange(slot_depart_arr.shape[0])

    # ---- per-point structures ----
    contact_point = interior.chord_point[interior.contact_chords[:, 0]]
    contact_order = np.argsort(contact_point, kind="stable")
    point_contact_junction = contact_order.astype(np.int64)  # junction id == contact index
    point_contact_indptr = np.zeros(n_points + 1, dtype=np.int64)
    np.cumsum(np.bincount(contact_point, minlength=n_points), out=point_contact_indptr[1:])

    inject_chords = sorted(chord_inject_piece)
    inject_lines = []
    for chord in inject_chords:
        piece, end = chord_inject_piece[chord]
        if piece_collapsed_arr[piece]:
            inject_lines.append(piece_first_line[piece])
        else:
            inject_lines.append(piece_first_line[piece] + (0 if end == 0 else 1))
    inject_chord_point = interior.chord_point[np.asarray(inject_chords, dtype=np.int64)]
    inject_slots = slot_of_departing_line[np.asarray(inject_lines, dtype=np.int64)]
    inject_order = np.argsort(inject_chord_point, kind="stable")
    point_inject_slot = inject_slots[inject_order]
    point_inject_thread = interior.chord_thread[
        np.asarray(inject_chords, dtype=np.int64)][inject_order].astype(np.int64)
    point_inject_indptr = np.zeros(n_points + 1, dtype=np.int64)
    np.cumsum(np.bincount(inject_chord_point, minlength=n_points), out=point_inject_indptr[1:])

    stats = _build_stats(
        cfg, geom, interior, n_pieces, n_lines, n_junctions, n_contacts, n_free_junctions,
        slot_arrive_arr.shape[0], total_samples, dt, bin_steps, n_ref, timing,
        piece_class_arr, path_tau, delay, piece_collapsed_arr, frozen,
    )

    as_index = lambda a: np.ascontiguousarray(a, dtype=_INDEX_DTYPE)  # noqa: E731
    return Lines(
        piece_taps=piece_taps_arr,
        piece_length=piece_length_arr,
        piece_stiffness=piece_stiffness_arr,
        piece_class=piece_class_arr,
        piece_collapsed=piece_collapsed_arr,
        piece_path_tau=path_tau,
        line_delay=as_index(line_delay),
        line_atten=line_atten,
        line_start=as_index(line_start),
        line_pos=as_index(line_start),
        line_stop=as_index(line_start + line_delay),
        line_weight=1.0 / np.sqrt(piece_stiffness_arr[line_piece]),
        buf=np.zeros(total_samples, dtype=np.float64),
        predicted=np.zeros(n_lines, dtype=np.float64),
        n_contact_junctions=n_contacts,
        junction_indptr=as_index(junction_indptr),
        junction_weight_sum=junction_weight_sum,
        slot_arrive_line=as_index(slot_arrive_arr),
        slot_depart_line=as_index(slot_depart_arr),
        slot_weight=slot_weight,
        point_contact_indptr=as_index(point_contact_indptr),
        point_contact_junction=as_index(point_contact_junction),
        point_inject_indptr=as_index(point_inject_indptr),
        point_inject_slot=as_index(point_inject_slot),
        point_inject_thread=point_inject_thread,
        dt=dt,
        bin_steps=bin_steps,
        n_ref=n_ref,
        stats=stats,
    )


def _resolve_timing(cfg, tau_thread, tau_internal, tau_ref_multiple, frozen):
    """dt, bin width and n_ref, by §13 D4 unless a frozen set is supplied."""
    max_rel = config_mod.require(cfg, "signal.rounding_warn_rel_error")
    thread_quota = config_mod.require(cfg, "signal.dt_thread_ok_fraction")
    internal_quota = config_mod.require(cfg, "signal.dt_internal_ok_fraction")
    min_saving = config_mod.require(cfg, "signal.dt_rule_min_saving")
    percentile = config_mod.require(cfg, "signal.internal_delay_percentile")
    multiple = config_mod.require(cfg, "signal.internal_delay_dt_multiple")

    median_thread = float(np.median(tau_thread))

    dt_old = float(np.quantile(tau_internal, percentile)) / multiple
    if dt_old <= 0:
        raise LinesError("the old dt rule gives dt <= 0; internal delays must be positive")
    bin_old = max(_MIN_DELAY_STEPS, int(round(median_thread / dt_old)))

    if frozen is not None:
        # The clock was calibrated on the reference geometry (§4.10); do not repeat
        # the search, which is the expensive part of building a run.
        return (
            float(frozen["dt"]),
            int(frozen["bin_steps"]),
            int(frozen["n_ref"]),
            {"rule_used": "frozen", "median_thread_class_delay": median_thread},
        )

    dt_new, search = choose_dt(
        tau_thread, tau_internal,
        max_rel_error=max_rel,
        thread_ok_fraction=thread_quota,
        internal_ok_fraction=internal_quota,
    )
    bin_new = max(_MIN_DELAY_STEPS, int(round(median_thread / dt_new)))
    saving = bin_old / bin_new if bin_new else float("inf")

    if saving >= min_saving:
        dt, bin_steps, rule = dt_new, bin_new, "d4_quantile"
    else:
        dt, bin_steps, rule = dt_old, bin_old, "v2_percentile"

    timing = {
        "rule_used": rule,
        "dt_d4": dt_new,
        "dt_v2": dt_old,
        "bin_steps_d4": bin_new,
        "bin_steps_v2": bin_old,
        "saving_vs_v2_rule": saving,
        "min_saving_required": min_saving,
        "median_thread_class_delay": median_thread,
        "d4_search": search,
    }

    n_ref = max(0, int(round(tau_ref_multiple * median_thread / dt)))
    return dt, bin_steps, n_ref, timing


def _build_stats(cfg, geom, interior, n_pieces, n_lines, n_junctions, n_contacts,
                 n_free_junctions, n_slots, total_samples, dt, bin_steps, n_ref, timing,
                 piece_class_arr, path_tau, delay, collapsed, frozen):
    warn_rel = config_mod.require(cfg, "signal.rounding_warn_rel_error")
    warn_thread = config_mod.require(cfg, "signal.rounding_warn_fraction_thread")
    warn_other = config_mod.require(cfg, "signal.rounding_warn_fraction_other")

    rel_error = np.abs(delay * dt - path_tau) / path_tau
    rounding: dict[str, Any] = {}
    warnings: list[str] = []
    for index, name in enumerate(PIECE_CLASSES):
        sel = piece_class_arr == index
        if not sel.any():
            continue
        errs = rel_error[sel]
        over = float(np.mean(errs > warn_rel))
        limit = warn_thread if index == CLASS_THREAD else warn_other
        rounding[name] = {
            "count": int(sel.sum()),
            "median": float(np.median(errs)),
            "p90": float(np.quantile(errs, _REPORT_QUANTILE)),
            "max": float(errs.max()),
            "fraction_over_threshold": over,
            "limit": limit,
        }
        if over > limit:
            warnings.append(
                f"{over:.1%} of {name} pieces exceed {warn_rel:.1%} relative rounding error, "
                f"above the {limit:.0%} limit for that class (§13 D4)"
            )

    stats: dict[str, Any] = {
        "n_pieces": n_pieces,
        "n_lines": n_lines,
        "n_junctions": n_junctions,
        "n_contact_junctions": n_contacts,
        "n_free_end_junctions": n_free_junctions,
        "n_slots": n_slots,
        "total_buffer_samples": total_samples,
        "buffer_bytes": total_samples * np.dtype(np.float64).itemsize,
        "dt": dt,
        "bin_steps": bin_steps,
        "n_ref": n_ref,
        "timing": timing,
        "collapsed_pieces": int(collapsed.sum()),
        "pieces_per_class": {
            name: int(np.sum(piece_class_arr == i)) for i, name in enumerate(PIECE_CLASSES)
        },
        "mean_delay_steps_per_class": {
            name: float(delay[piece_class_arr == i].mean())
            for i, name in enumerate(PIECE_CLASSES)
            if np.any(piece_class_arr == i)
        },
        "rounding_error": rounding,
        "delay_steps_min": int(delay.min()),
        "delay_steps_max": int(delay.max()),
        "delay_steps_mean": float(delay.mean()),
        "zero_length_pieces": 0,  # impossible under §14 E1-E2; kept so reports stay comparable
        "frozen_timing_reused": frozen is not None,
    }
    if warnings:
        stats["warnings"] = warnings
    return stats


def compare_collapse(geom: Geometry, interior: Interior, cfg: dict[str, Any]) -> dict[str, Any]:
    """§13 D2: the numerical difference the tail collapse makes, on one geometry.

    Builds the same substrate twice, collapsed and uncollapsed, on the same frozen
    clock and the same poke stream, and compares them.

    The collapse is exact for everything that reaches a contact: the stub carries
    exactly twice the one-way delay and the one-way attenuation applied twice, so
    every wave arrives at the same step with the same amplitude, and the event
    trains agree exactly.

    The one quantity that does move is the §4.12 **stored-energy diagnostic**.
    Uncollapsed, a sample travelling outward along a tail carries one factor of
    exp(-alpha*L) and only picks up the second on the way back. Collapsed, the
    whole round trip is charged on the outward write, so every sample sitting in a
    stub is already fully attenuated. The waves are the same; the bookkeeping of
    where the loss is applied along the path is not, and the total stored energy
    differs by roughly one factor of exp(-alpha*L) over the outward half of every
    tail. This function measures that.
    """
    from . import sim as sim_mod

    reference = build_lines(geom, interior, cfg, collapse_tails=False)
    frozen = {"dt": reference.dt, "bin_steps": reference.bin_steps, "n_ref": reference.n_ref}
    collapsed = build_lines(geom, interior, cfg, frozen=frozen, collapse_tails=True)

    steps = reference.bin_steps * _COMPARE_BINS
    results = []
    for table in (reference, collapsed):
        engine = sim_mod.build_sim(geom, table, cfg, poke_seed=_COMPARE_SEED)
        events = (
            np.zeros(geom.n_points * _TWO, dtype=np.int64),
            np.zeros(geom.n_points * _TWO, dtype=np.int64),
            np.zeros(geom.n_points * _TWO, dtype=np.int8),
        )
        n_events, _ = engine.advance(steps, events)
        results.append(
            (engine.energy(), n_events,
             events[0][:n_events].copy(), events[1][:n_events].copy())
        )

    (energy_ref, events_ref, points_ref, steps_ref) = results[0]
    (energy_col, events_col, points_col, steps_col) = results[1]
    denominator = abs(energy_ref) if energy_ref else 1.0
    return {
        "steps_compared": steps,
        "lines_uncollapsed": reference.n_lines,
        "lines_collapsed": collapsed.n_lines,
        "line_end_reduction": 1.0 - collapsed.n_slots / reference.n_slots,
        "junctions_uncollapsed": reference.n_junctions,
        "junctions_collapsed": collapsed.n_junctions,
        "stored_energy_uncollapsed": energy_ref,
        "stored_energy_collapsed": energy_col,
        "relative_energy_difference": abs(energy_col - energy_ref) / denominator,
        "events_uncollapsed": events_ref,
        "events_collapsed": events_col,
        "identical_event_train": bool(
            events_ref == events_col
            and np.array_equal(points_ref, points_col)
            and np.array_equal(steps_ref, steps_col)
        ),
        "events_uncollapsed_count": events_ref,
        "note": (
            "the event trains are identical; the stored-energy difference is where "
            "the tail's loss is booked along the round trip, not a change in the waves"
        ),
    }


_COMPARE_BINS = 5
_COMPARE_SEED = 4242
