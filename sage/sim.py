"""The per-step kernel (CLAUDE.md v2 §4.8, §4.11, §4.12, §4.15; §13 D2; §14 F1).

One step, in the order §4.15 fixes:

1. Read the arriving value on every line.
2. At every junction compute p_J and every departing b.
3. For every point compute u.
4. Apply pokes due this step.
5. Decide firing (and, in ``linear``, events).
6. Add injections to the relevant departing b.
7. Multiply every departing b by its line's attenuation factor.
8. Write every b into its ring buffer.
9. Set rest counters of points that fired to n_ref; decrement all others above 0.
10. Advance heads; increment step.

Steps 3, 5, 6 and 9 are fused into one pass over points, which is equivalent: u
does not depend on the pokes of step 4 (they are applied first), injection
happens after every u is known, and step 9 distinguishes points that fired in
this step from the rest by a flag rather than by ordering.

Structure (IMPLEMENTATION_PLAN.md IC-2, IC-3): the step is two phases. Phase A
reads every arrival and computes every departing wave into a scratch array;
phase B writes them back. Nothing is written to a ring buffer until every
arrival has been read, so a line whose delay is 1 step -- and whose read and
write slot therefore coincide -- is still correct, and the junction pass can be
parallelised without changing a single bit.

§13 D2 class (A) optimisations applied here
-------------------------------------------
* **Specialised junction loop.** After the tail collapse, every contact joins
  exactly four lines, so the hot loop is a fixed-size four-way scatter that the
  compiler can unroll. The handful of free-end junctions left over (only for
  threads with no contacts at either host) run in a generic loop afterwards.
* **Precomputed junction weight sums.** ``sum(w)`` never changes, so it is summed
  once at build time in the same index order. Bit-identical.
* **Absolute line positions.** The hot path reads ``line_pos[l]`` directly
  instead of ``line_start[l] + head[l]``: one array read per line-end instead of
  two plus an add.
* **int32 index arrays**, which roughly halves the index traffic.
* **No per-point sigma array.** The firing sign is computed where it is used.

``linear`` mode after §14 F1 and §14.1 (OQ-50)
----------------------------------------------
A poke is an event. It is never blocked: it always injects A with sigma = +1, is
always recorded as a poked event, and sets the point's event-rest counter to
n_ref. A threshold event is an upward crossing of the point's own threshold
theta_i by u while the event-rest counter is 0, and sets the counter too. A poke
and a crossing at the same point in the same step are one event, the poked one.

**Per-point thresholds (§15 D1).** Every point has its own threshold theta_i
(``point_theta``, part of the layout). Firing in ``excitable`` mode and events
in ``linear`` mode compare u with theta_i. The strike strength is the nominal
A = G * theta at every point.

**The scaled run (F1b).** ``linear`` mode is linear in A = G * theta, and the
pokes do not depend on G, so one simulation at G = 1 holds every G at once: the
waves at G are G times the waves at 1, and u crosses theta_i at G exactly when
the G = 1 run's u crosses theta_i / G. With ``scale_gain`` non-empty the kernel
therefore keeps, per point, one event-rest counter per G (``scale_rest``) and
records every event with the index of the G it belongs to. A poke is an event
for every G, and sets every G's counter.

The scaling is exact in real arithmetic. In floating point the G = 1 run's u
times G and a direct run's u can differ in the last bit, so a crossing that
lands within rounding of theta_i could in principle be decided differently; the
event trains are compared directly in the tests (§14 F1c).

Randomness (§4.13): the in-kernel PRNG is counter-based (SplitMix64). Its whole
state is one uint64 carried in and out, so a snapshot restores it exactly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
from numba import njit

from . import config as config_mod
from . import geometry as geometry_mod
from .geometry import Geometry
from .lines import Lines

__all__ = [
    "SimError",
    "Sim",
    "MODE_EXCITABLE",
    "MODE_LINEAR",
    "build_sim",
    "run_steps",
    "stored_energy",
]

MODE_EXCITABLE = 0
MODE_LINEAR = 1

_TWO = 2.0
_SPLITMIX_GAMMA = np.uint64(0x9E3779B97F4A7C15)
_SPLITMIX_MIX1 = np.uint64(0xBF58476D1CE4E5B9)
_SPLITMIX_MIX2 = np.uint64(0x94D049BB133111EB)
_SHIFT_30 = np.uint64(30)
_SHIFT_27 = np.uint64(27)
_SHIFT_31 = np.uint64(31)
_SHIFT_11 = np.uint64(11)
_TWO_POW_53_INV = 1.0 / 9007199254740992.0  # 2**-53
_POISSON_MAX_K = 64  # guard; lambda per step is ~0.01, so k > 2 is already absurd
_CONTACT_LINES = 4  # every contact junction joins exactly four lines (§4.7)


class SimError(Exception):
    """The simulation could not be built or stepped."""


@njit(cache=True, inline="always")
def _next_u64(state):
    state[0] = state[0] + _SPLITMIX_GAMMA
    z = state[0]
    z = (z ^ (z >> _SHIFT_30)) * _SPLITMIX_MIX1
    z = (z ^ (z >> _SHIFT_27)) * _SPLITMIX_MIX2
    return z ^ (z >> _SHIFT_31)


@njit(cache=True, inline="always")
def _next_uniform(state):
    """Uniform in [0, 1)."""
    return (_next_u64(state) >> _SHIFT_11) * _TWO_POW_53_INV


@njit(cache=True, inline="always")
def _poisson_small(lam, state):
    """Poisson draw by inversion. Exact, and cheap while lam is small."""
    u = _next_uniform(state)
    p = np.exp(-lam)
    cumulative = p
    k = 0
    while u > cumulative and k < _POISSON_MAX_K:
        k += 1
        p = p * lam / k
        cumulative += p
    return k


# Activation rules (dev-only switch, see run_steps)
ACT_MAX = 0  # as built: the largest |p_J|
ACT_SUM = 1
ACT_LEAKY = 2
ACT_SIGNED = 3
ACT_SIGNED_LEAKY = 4


@njit(cache=True)
def run_steps(
    n_steps,
    step0,
    buf,
    line_pos,
    line_start,
    line_stop,
    line_atten,
    n_contact_junctions,
    j_indptr,
    j_weight_sum,
    slot_arrive,
    slot_depart,
    slot_weight,
    b_slot,
    p_j,
    u,
    pc_indptr,
    pc_junction,
    pi_indptr,
    pi_slot,
    rest,
    u_prev,
    poked,
    mode,
    point_theta,
    amp,
    n_ref,
    input_points,
    lam_step,
    rng_state,
    ev_point,
    ev_step,
    ev_poked,
    scale_gain,
    scale_rest,
    ev_gain,
    homeo_on,
    homeo_rate,
    homeo_rate_keep,
    homeo_rate_add,
    homeo_gain,
    homeo_target,
    homeo_floor,
    homeo_ceiling,
    homeo_hits,
    calm_on,
    calm_flag,
    reach_indptr,
    reach_target,
    reach_delay,
    calm_raise,
    calm_keep,
    calm_h,
    calm_pend,
    calm_excites,
    tire_on,
    inject_thread,
    tire_r,
    tire_keep,
    tire_use_keep,
    tire_count,
    thread_gain,
    act_mode,
    act_keep,
    act_v,
    dim_raise=0.0,
):
    """Run up to ``n_steps`` steps. Returns (steps_done, n_events, blocked_pokes).

    ``point_theta[pt]`` is point pt's current threshold. With A6 off it is the
    Stage 1 theta_i (§15 D1) and is only read. With A6 on (``homeo_on``,
    excitable mode only) the kernel also updates it, see below.

    A6, self-steadying (STAGE2_SPEC.md §2, proposed). After the firing decision,
    every point updates two numbers of its own, from its own firing alone:

    * its running firing rate, an exponential average in firings per time unit:
      ``rate <- rate * homeo_rate_keep (+ homeo_rate_add if it fired)``, where
      keep = 1 - dt / tau_rate and add = 1 / tau_rate;
    * its threshold, which rises when the rate is above the shared target and
      falls when below, in proportion to the gap:
      ``theta <- theta * (1 + homeo_gain * (rate - target))``, with
      gain = dt / (tau_theta * target), then held inside [floor, ceiling].
      ``homeo_hits[pt, 0]`` / ``[pt, 1]`` count the steps the floor / ceiling held it.

    The new threshold is used from the next step on. Every firing counts, poked
    or not; a blocked poke is not a firing.

    B1, calming points (``calm_on``; dev only, ``sage/mechanisms.py``). Every point
    keeps a raise h: at each step h <- h * calm_keep + the raises arriving this
    step (``calm_pend[pt, step % L]``), and the point fires only if u exceeds
    theta * (1 + h). When a calming point (``calm_flag``) fires, each pair
    (j, d) of its reach list adds ``calm_raise`` to ``calm_pend[j, (step + d) % L]``.
    It sends no strike down its threads (OQ-80, 29 Oct 2026) unless
    ``calm_excites`` (the as-built 28 Oct reading, kept as a switch); a calming
    firing that sends no strike uses no thread resource (B2).

    B2, tired threads (``tire_on``; dev only). Each thread's resource first
    recovers, r <- 1 - (1 - r) * tire_keep; a firing's strike down each of its
    threads is scaled by that thread's r; after the step's firings, r is
    multiplied by tire_use_keep once for every host that fired.

    Stage 3 learning (dev only, ``sage/stage3.py``): with B2 on, a strike down a
    thread is also multiplied by that thread's ``thread_gain`` (its learned
    strength). It is all ones unless Stage 3 learning changes it, and x * 1.0 == x
    exactly, so with every gain at 1 the run is bit for bit the same as before.

    Activation rule (``act_mode``; DEV-ONLY switch, Stage 3 summation probe of
    26 Nov 2026, not on the whitelist). 0, as built (§4.8): u = the largest |p_J|
    over the point's contacts, sigma = the sign of that p_J. Otherwise, with
    S = sum over the point's contacts of p_J and |S|_1 = sum of |p_J|:
    1, sum: u = |S|_1, sigma = sign of S (+1 if S = 0);
    2, leaky sum: v <- v * act_keep + (1 - act_keep) * |S|_1, u = v, sigma = sign of S;
    3, signed sum: u = S, sigma = +1;
    4, signed leaky sum: v <- v * act_keep + (1 - act_keep) * S, u = v, sigma = +1.
    The leaky sums have unit gain (a steady input gives u = that input; the author,
    26 Nov). In 2 and 4 v (``act_v``) is set to 0 when the point fires.

    Whole-body dim (``dim_raise``; DEV-ONLY switch, Stage 3 'room goes quiet'
    probe of 6 Dec 2026, not on the whitelist). Every point's firing threshold
    gains ``dim_raise`` x its own threshold, on top of any calming raise:
    fire_theta = theta * (1 + h) + theta * dim_raise. It is the same for every
    point, changes nothing else, and is set from outside between calls. At 0
    (default) the code path is skipped and runs are bit for bit as before.

    ``scale_gain`` empty: an ordinary run. Non-empty (``linear`` only): the
    §14 F1 scaled run at G = 1, with ``scale_gain[g]`` the g-th G,
    ``scale_rest[point, g]`` its event-rest counter and ``ev_gain`` receiving
    that index for every event. The g-th G's event level at point pt is
    theta_i / G.

    Stops early if the event buffer fills, so the caller can drain it and resume;
    the state is left consistent at a step boundary either way.
    """
    n_junctions = j_indptr.shape[0] - 1
    n_points = rest.shape[0]
    n_lines = line_pos.shape[0]
    n_slots = slot_arrive.shape[0]
    ev_cap = ev_point.shape[0]
    n_scaled = scale_gain.shape[0]
    events_per_point = n_scaled if n_scaled > 0 else 1

    n_events = 0
    blocked = 0
    steps_done = 0

    for it in range(n_steps):
        # A point can fire at most once per step (once per G in a scaled run),
        # so this bounds the step.
        if n_events + n_points * events_per_point > ev_cap:
            break
        step = step0 + it

        # ---- 1, 2: contacts. Exactly four lines each (§13 D2), unrolled. ----
        for j in range(n_contact_junctions):
            base = j_indptr[j]
            e0 = base
            e1 = base + 1
            e2 = base + 2
            e3 = base + _CONTACT_LINES - 1
            a0 = buf[line_pos[slot_arrive[e0]]]
            a1 = buf[line_pos[slot_arrive[e1]]]
            a2 = buf[line_pos[slot_arrive[e2]]]
            a3 = buf[line_pos[slot_arrive[e3]]]
            weighted = (
                slot_weight[e0] * a0
                + slot_weight[e1] * a1
                + slot_weight[e2] * a2
                + slot_weight[e3] * a3
            )
            p = _TWO * weighted / j_weight_sum[j]
            p_j[j] = p
            b_slot[e0] = p - a0
            b_slot[e1] = p - a1
            b_slot[e2] = p - a2
            b_slot[e3] = p - a3

        # ---- 1, 2: everything else (free ends of contact-free threads) ----
        for j in range(n_contact_junctions, n_junctions):
            lo = j_indptr[j]
            hi = j_indptr[j + 1]
            weighted = 0.0
            for e in range(lo, hi):
                arrival = buf[line_pos[slot_arrive[e]]]
                b_slot[e] = arrival
                weighted += slot_weight[e] * arrival
            p = _TWO * weighted / j_weight_sum[j]
            p_j[j] = p
            for e in range(lo, hi):
                b_slot[e] = p - b_slot[e]

        # ---- 4: pokes due this step ----
        if lam_step > 0.0 and input_points.shape[0] > 0:
            count = _poisson_small(lam_step, rng_state)
            for _ in range(count):
                idx = int(_next_uniform(rng_state) * input_points.shape[0])
                if idx >= input_points.shape[0]:
                    idx = input_points.shape[0] - 1
                poked[input_points[idx]] = 1

        if tire_on:
            for th in range(tire_r.shape[0]):
                tire_r[th] = 1.0 - (1.0 - tire_r[th]) * tire_keep

        # ---- 3, 5, 6, 9: u, firing, injection, rest counters ----
        for pt in range(n_points):
            lo = pc_indptr[pt]
            hi = pc_indptr[pt + 1]
            best = 0.0
            best_signed = 0.0
            if act_mode == ACT_MAX:
                for c in range(lo, hi):
                    value = p_j[pc_junction[c]]
                    magnitude = value if value >= 0.0 else -value
                    if magnitude > best:
                        best = magnitude
                        best_signed = value
            else:
                total_abs = 0.0
                total = 0.0
                for c in range(lo, hi):
                    value = p_j[pc_junction[c]]
                    total += value
                    total_abs += value if value >= 0.0 else -value
                if act_mode == ACT_SUM:
                    best = total_abs
                    best_signed = total
                elif act_mode == ACT_LEAKY:
                    best = act_v[pt] * act_keep + (1.0 - act_keep) * total_abs
                    act_v[pt] = best
                    best_signed = total
                elif act_mode == ACT_SIGNED:
                    best = total
                    best_signed = 1.0
                else:
                    best = act_v[pt] * act_keep + (1.0 - act_keep) * total
                    act_v[pt] = best
                    best_signed = 1.0

            is_poked = poked[pt] == 1
            fired = False
            own_theta = point_theta[pt]  # §15 D1

            fire_theta = own_theta
            if calm_on:
                ring = step % calm_pend.shape[1]
                h = calm_h[pt] * calm_keep + calm_pend[pt, ring]
                calm_pend[pt, ring] = 0.0
                calm_h[pt] = h
                fire_theta = own_theta * (1.0 + h)
            if dim_raise != 0.0:
                # whole-body dim (DEV-ONLY switch, Stage 3 'room goes quiet' probe, 6 Dec 2026)
                fire_theta = fire_theta + own_theta * dim_raise

            if mode == 0:  # excitable
                if (best > fire_theta or is_poked) and rest[pt] == 0:
                    fired = True
                    injection = amp if best_signed >= 0.0 else -amp
                    if calm_on and calm_flag[pt] == 1 and not calm_excites:
                        pass  # OQ-80: a calming firing sends only its calming effect
                    elif tire_on:
                        for s in range(pi_indptr[pt], pi_indptr[pt + 1]):
                            th = inject_thread[s]
                            b_slot[pi_slot[s]] += injection * tire_r[th] * thread_gain[th]
                            tire_count[th] += 1
                    else:
                        for s in range(pi_indptr[pt], pi_indptr[pt + 1]):
                            b_slot[pi_slot[s]] += injection
                    if calm_on and calm_flag[pt] == 1:
                        width = calm_pend.shape[1]
                        for r in range(reach_indptr[pt], reach_indptr[pt + 1]):
                            calm_pend[reach_target[r], (step + reach_delay[r]) % width] += calm_raise
            elif n_scaled == 0:  # linear, one G
                if is_poked:
                    # §14 F1(a), §14.1: a poke is never blocked. It injects
                    # "exactly as a firing would", with sigma = +1 (§4.8), and
                    # below it sets the event-rest counter like any event.
                    fired = True
                    for s in range(pi_indptr[pt], pi_indptr[pt + 1]):
                        b_slot[pi_slot[s]] += amp
                elif u_prev[pt] <= own_theta and best > own_theta and rest[pt] == 0:
                    fired = True
            else:  # linear, the §14 F1 scaled run: every G at once
                if is_poked:
                    for s in range(pi_indptr[pt], pi_indptr[pt + 1]):
                        b_slot[pi_slot[s]] += amp
                previous = u_prev[pt]
                for g in range(n_scaled):
                    level = own_theta / scale_gain[g]
                    if is_poked:
                        happened = True
                    else:
                        happened = (
                            previous <= level and best > level and scale_rest[pt, g] == 0
                        )
                    if happened:
                        ev_point[n_events] = pt
                        ev_step[n_events] = step
                        ev_poked[n_events] = 1 if is_poked else 0
                        ev_gain[n_events] = g
                        n_events += 1
                        scale_rest[pt, g] = n_ref
                    elif scale_rest[pt, g] > 0:
                        scale_rest[pt, g] -= 1

            if fired:
                ev_point[n_events] = pt
                ev_step[n_events] = step
                ev_poked[n_events] = 1 if is_poked else 0
                n_events += 1
                rest[pt] = n_ref
                if act_mode == ACT_LEAKY or act_mode == ACT_SIGNED_LEAKY:
                    act_v[pt] = 0.0
            else:
                if is_poked and mode == 0:
                    blocked += 1  # only excitable mode can block a poke (§14 F1a)
                if rest[pt] > 0:
                    rest[pt] -= 1

            if homeo_on:
                # A6: this point's own rate, then its own threshold (STAGE2_SPEC.md §2).
                rate = homeo_rate[pt] * homeo_rate_keep
                if fired:
                    rate += homeo_rate_add
                homeo_rate[pt] = rate
                new_theta = own_theta * (1.0 + homeo_gain * (rate - homeo_target))
                if new_theta < homeo_floor:
                    new_theta = homeo_floor
                    homeo_hits[pt, 0] += 1
                elif new_theta > homeo_ceiling:
                    new_theta = homeo_ceiling
                    homeo_hits[pt, 1] += 1
                point_theta[pt] = new_theta

            u[pt] = best
            u_prev[pt] = best
            poked[pt] = 0

        if tire_on:
            for th in range(tire_r.shape[0]):
                for _ in range(tire_count[th]):
                    tire_r[th] *= tire_use_keep
                tire_count[th] = 0

        # ---- 7, 8: attenuate and write ----
        for e in range(n_slots):
            line = slot_depart[e]
            buf[line_pos[line]] = b_slot[e] * line_atten[line]

        # ---- 10: advance every line's read/write position ----
        for line in range(n_lines):
            nxt = line_pos[line] + 1
            line_pos[line] = line_start[line] if nxt == line_stop[line] else nxt

        steps_done += 1

    return steps_done, n_events, blocked


@njit(cache=True)
def stored_energy(buf, line_start, line_stop, line_weight):
    """Sum of w * a^2 over every sample in every ring buffer (§4.12)."""
    total = 0.0
    for line in range(line_start.shape[0]):
        partial = 0.0
        for k in range(line_start[line], line_stop[line]):
            value = buf[k]
            partial += value * value
        total += line_weight[line] * partial
    return total


@dataclass
class Sim:
    """A substrate ready to step, plus everything the kernel needs."""

    geom: Geometry
    lines: Lines
    mode: int
    theta: float  # nominal; the strike strength is G * theta (§4.8, §15 D1)
    amp: float
    n_ref: int
    lam_step: float
    input_points: np.ndarray
    rng_state: np.ndarray  # (1,) uint64, the whole PRNG state (§4.13)
    step: int = 0
    # §15 D1: each point's own threshold theta_i (a view of geom.point_theta). Part
    # of the layout: never changed, and the starting value of theta_now.
    point_theta: np.ndarray = field(default=None)  # type: ignore[assignment]
    # A6 on: each point's self-steadied threshold, which the kernel compares u with
    # and updates; it starts as a copy of point_theta. A6 off: None, and the kernel
    # reads point_theta exactly as in Stage 1 (see kernel_theta).
    theta_now: np.ndarray | None = None
    # A6 (STAGE2_SPEC.md §2): the switch, each point's running firing rate, the
    # floor / ceiling step counts, and the kernel coefficients (see run_steps).
    homeo_on: bool = False
    homeo_rate: np.ndarray = field(default=None)  # type: ignore[assignment]
    homeo_hits: np.ndarray = field(default=None)  # type: ignore[assignment]
    homeo_rate_keep: float = 0.0
    homeo_rate_add: float = 0.0
    homeo_gain: float = 0.0
    homeo_target: float = 0.0
    homeo_floor: float = 0.0
    homeo_ceiling: float = 0.0
    homeo_settings: dict[str, Any] = field(default_factory=dict)
    # B1 / B2 (dev-only candidate mechanisms, sage/mechanisms.py). Off: empty arrays.
    calm_on: bool = False
    calm_flag: np.ndarray = field(default=None)  # type: ignore[assignment]
    reach_indptr: np.ndarray = field(default=None)  # type: ignore[assignment]
    reach_target: np.ndarray = field(default=None)  # type: ignore[assignment]
    reach_delay: np.ndarray = field(default=None)  # type: ignore[assignment]
    calm_raise: float = 0.0
    calm_keep: float = 0.0
    calm_h: np.ndarray = field(default=None)  # type: ignore[assignment]
    calm_pend: np.ndarray = field(default=None)  # type: ignore[assignment]
    calm_excites: bool = False
    tire_on: bool = False
    inject_thread: np.ndarray = field(default=None)  # type: ignore[assignment]
    tire_r: np.ndarray = field(default=None)  # type: ignore[assignment]
    tire_keep: float = 0.0
    tire_use_keep: float = 0.0
    tire_count: np.ndarray = field(default=None)  # type: ignore[assignment]
    # Stage 3 learning (dev only): each thread's strength, multiplying its strikes (B2 on only)
    thread_gain: np.ndarray = field(default=None)  # type: ignore[assignment]
    # Activation rule (dev only, see run_steps): 0 = as built. act_v is the leaky sum.
    act_mode: int = 0
    act_keep: float = 0.0
    act_v: np.ndarray = field(default=None)  # type: ignore[assignment]
    # Whole-body dim (dev only, see run_steps): every point's firing threshold is raised by
    # dim_raise x its own threshold, on top of any calming raise. 0 = off (as built).
    dim_raise: float = 0.0
    mech_settings: dict[str, Any] = field(default_factory=dict)
    # §14 F1 scaled run: the G values and one event-rest counter per point per G.
    # Both empty for an ordinary run.
    scale_gain: np.ndarray = field(default=None)  # type: ignore[assignment]
    scale_rest: np.ndarray = field(default=None)  # type: ignore[assignment]
    scaled_gains: tuple = ()

    b_slot: np.ndarray = field(default=None)  # type: ignore[assignment]
    p_j: np.ndarray = field(default=None)  # type: ignore[assignment]
    u: np.ndarray = field(default=None)  # type: ignore[assignment]
    u_prev: np.ndarray = field(default=None)  # type: ignore[assignment]
    rest: np.ndarray = field(default=None)  # type: ignore[assignment]
    poked: np.ndarray = field(default=None)  # type: ignore[assignment]
    stats: dict[str, Any] = field(default_factory=dict)

    def advance(self, n_steps: int, events: tuple[np.ndarray, ...]):
        """Run ``n_steps`` steps, filling the given event arrays.

        ``events`` is (point, step, poked); a scaled run (§14 F1) takes a fourth
        array that receives the index of the G each event belongs to.
        """
        if self.scale_gain.shape[0]:
            if len(events) != _SCALED_EVENT_ARRAYS:
                raise SimError("a scaled run needs four event arrays: point, step, poked, gain")
            ev_point, ev_step, ev_poked, ev_gain = events
        else:
            ev_point, ev_step, ev_poked = events[0], events[1], events[2]
            ev_gain = _NO_GAIN_INDEX
        ln = self.lines
        done = 0
        total_events = 0
        total_blocked = 0
        while done < n_steps:
            steps, n_ev, blocked = run_steps(
                n_steps - done,
                self.step,
                ln.buf,
                ln.line_pos,
                ln.line_start,
                ln.line_stop,
                ln.line_atten,
                ln.n_contact_junctions,
                ln.junction_indptr,
                ln.junction_weight_sum,
                ln.slot_arrive_line,
                ln.slot_depart_line,
                ln.slot_weight,
                self.b_slot,
                self.p_j,
                self.u,
                ln.point_contact_indptr,
                ln.point_contact_junction,
                ln.point_inject_indptr,
                ln.point_inject_slot,
                self.rest,
                self.u_prev,
                self.poked,
                self.mode,
                self.kernel_theta,
                self.amp,
                self.n_ref,
                self.input_points,
                self.lam_step,
                self.rng_state,
                ev_point[total_events:],
                ev_step[total_events:],
                ev_poked[total_events:],
                self.scale_gain,
                self.scale_rest,
                ev_gain[total_events:],
                self.homeo_on,
                self.homeo_rate,
                self.homeo_rate_keep,
                self.homeo_rate_add,
                self.homeo_gain,
                self.homeo_target,
                self.homeo_floor,
                self.homeo_ceiling,
                self.homeo_hits,
                self.calm_on,
                self.calm_flag,
                self.reach_indptr,
                self.reach_target,
                self.reach_delay,
                self.calm_raise,
                self.calm_keep,
                self.calm_h,
                self.calm_pend,
                self.calm_excites,
                self.tire_on,
                self.inject_thread,
                self.tire_r,
                self.tire_keep,
                self.tire_use_keep,
                self.tire_count,
                self.thread_gain,
                self.act_mode,
                self.act_keep,
                self.act_v,
                self.dim_raise,
            )
            if steps == 0:
                raise SimError(
                    "the event buffer is too small to hold even one step; increase its capacity"
                )
            done += steps
            self.step += steps
            total_events += n_ev
            total_blocked += blocked
        return total_events, total_blocked

    @property
    def kernel_theta(self) -> np.ndarray:
        """The thresholds the kernel uses: theta_now with A6 on, else point_theta."""
        return self.theta_now if self.homeo_on else self.point_theta

    def energy(self) -> float:
        return stored_energy(
            self.lines.buf, self.lines.line_start, self.lines.line_stop, self.lines.line_weight
        )

    def firing_fraction(self, n_events: int, n_bins: int) -> float:
        """Mean fraction of points firing per bin (§5.4)."""
        if n_bins <= 0:
            return 0.0
        return n_events / (n_bins * self.geom.n_points)


_SCALED_EVENT_ARRAYS = 4
_GAIN_INDEX_DTYPE = np.int32
_NO_GAIN_INDEX = np.zeros(0, dtype=_GAIN_INDEX_DTYPE)
_SCALED_BASE_GAIN = 1.0  # §14 F1(b): the one simulation is run at G = 1


def build_sim(
    geom: Geometry,
    lines_table: Lines,
    cfg: dict[str, Any],
    *,
    poke_seed: int,
    r_poke: float | None = None,
    scaled_gains: tuple[float, ...] = (),
    calming_records=None,
) -> Sim:
    """Assemble a :class:`Sim` from a geometry and its line table.

    ``scaled_gains`` makes it the §14 F1 scaled run: ``linear`` mode at G = 1,
    recording the events of every G listed.

    ``calming_records`` (B1 only): the reach records of the calming points from
    ``mechanisms.reach_records``, to reuse across runs on one layout; computed
    here if not given.
    """
    mode_name = config_mod.require(cfg, "firing.mode")
    mode = MODE_EXCITABLE if mode_name == "excitable" else MODE_LINEAR
    theta = float(config_mod.require(cfg, "firing.theta"))
    gain = float(config_mod.require(cfg, "firing.G"))
    if r_poke is None:
        r_poke = float(config_mod.require(cfg, "input.r_poke"))
    poke_region = config_mod.require(cfg, "input.region")

    region_index = geom.region_names.index(poke_region)
    input_points = np.flatnonzero(geom.region_id == region_index).astype(np.int64)
    if input_points.size == 0:
        raise SimError(f"region {poke_region!r} contains no points; nothing can be poked")

    n_points = geom.n_points
    gains = tuple(float(g) for g in scaled_gains)
    if gains:
        if mode != MODE_LINEAR:
            raise SimError("the scaled run exists only in linear mode (§14 F1)")
        if gain != _SCALED_BASE_GAIN:
            raise SimError("the scaled run is simulated at G = 1 (§14 F1b)")
        if min(gains) <= 0.0:
            raise SimError("every scaled G must be positive")
    scale_gain = np.array(gains, dtype=np.float64)

    if geom.point_theta is None:
        raise SimError(
            "the geometry has no per-point thresholds; they are drawn by "
            "interior.build_interior from the geometry stream (§15 D1)"
        )
    point_theta = np.ascontiguousarray(geom.point_theta, dtype=np.float64)
    if point_theta.shape != (n_points,):
        raise SimError(f"point_theta has shape {point_theta.shape}, expected ({n_points},)")
    homeo = _homeostasis(cfg, mode, theta, float(lines_table.dt), gains)
    mech = _mechanisms(cfg, mode, gains, geom, lines_table, gain, calming_records)

    return Sim(
        geom=geom,
        lines=lines_table,
        mode=mode,
        theta=theta,
        amp=gain * theta,
        n_ref=int(lines_table.n_ref),
        lam_step=r_poke * lines_table.dt,
        input_points=input_points,
        rng_state=np.array([np.uint64(poke_seed)], dtype=np.uint64),
        b_slot=np.zeros(lines_table.n_slots, dtype=np.float64),
        p_j=np.zeros(lines_table.n_junctions, dtype=np.float64),
        u=np.zeros(n_points, dtype=np.float64),
        u_prev=np.zeros(n_points, dtype=np.float64),
        rest=np.zeros(n_points, dtype=np.int64),
        poked=np.zeros(n_points, dtype=np.int8),
        act_v=np.zeros(n_points, dtype=np.float64),
        point_theta=point_theta,
        # A6: thresholds start at their Stage 1 values (STAGE2_SPEC.md §2)
        theta_now=point_theta.copy() if homeo["on"] else None,
        homeo_on=homeo["on"],
        homeo_rate=np.zeros(n_points, dtype=np.float64),
        homeo_hits=np.zeros((n_points, _HIT_KINDS), dtype=np.int64),
        homeo_rate_keep=homeo["rate_keep"],
        homeo_rate_add=homeo["rate_add"],
        homeo_gain=homeo["gain"],
        homeo_target=homeo["target"],
        homeo_floor=homeo["floor"],
        homeo_ceiling=homeo["ceiling"],
        homeo_settings=homeo["settings"],
        **mech["fields"],
        mech_settings=mech["settings"],
        scale_gain=scale_gain,
        scale_rest=np.zeros((n_points, len(gains)), dtype=np.int64),
        scaled_gains=gains,
        stats={
            "scaled_gains": list(gains),
            "mode": mode_name,
            "theta": theta,
            "theta_rule": "per point, theta_i = theta * U[low, high] (§15 D1); A = G * theta",
            "G": gain,
            "amplitude": gain * theta,
            "n_ref": int(lines_table.n_ref),
            "r_poke": r_poke,
            "lambda_per_step": r_poke * lines_table.dt,
            "input_region_points": int(input_points.size),
            "contact_junctions": lines_table.n_contact_junctions,
            "other_junctions": lines_table.n_junctions - lines_table.n_contact_junctions,
            "homeostasis": homeo["settings"],
            "mechanisms": mech["settings"],
        },
    )


_HIT_KINDS = 2  # A6 bound counts per point: [floor, ceiling]
_RING_SPARE = 1  # B1: the raise ring holds every delay up to the longest, plus this step


def _mechanisms(cfg, mode, scaled, geom, table, gain, calming_records) -> dict[str, Any]:
    """B1 / B2 kernel arrays and coefficients (dev only, sage/mechanisms.py)."""
    from . import mechanisms  # local: mechanisms imports echo, which imports this module

    n = geom.n_points
    index = np.zeros(0, dtype=np.int64)
    fields = {
        "calm_on": False, "calm_flag": np.zeros(0, dtype=np.int8),
        "reach_indptr": index, "reach_target": index, "reach_delay": index,
        "calm_raise": 0.0, "calm_keep": 0.0, "calm_h": np.zeros(0),
        "calm_pend": np.zeros((0, _RING_SPARE)), "calm_excites": False,
        "tire_on": False, "inject_thread": index, "tire_r": np.zeros(0),
        "tire_keep": 0.0, "tire_use_keep": 0.0, "tire_count": index,
        "thread_gain": np.zeros(0),
    }
    settings = {"calming": {"enabled": False}, "tiring": {"enabled": False}}
    calm, tire = mechanisms.calming_on(cfg), mechanisms.tiring_on(cfg)
    if (calm or tire) and (mode != MODE_EXCITABLE or scaled):
        raise SimError("B1 and B2 are built for excitable mode only (STAGE2_SPEC.md §7)")
    rest_time = float(table.n_ref) * float(table.dt)
    if calm:
        reach_amplitude = float(config_mod.require(cfg, "calming.reach_amplitude"))
        raise_by = float(config_mod.require(cfg, "calming.raise"))
        duration = float(config_mod.require(cfg, "calming.duration_rest_periods"))
        excites = bool(config_mod.require(cfg, "calming.strike_excites"))
        sources = mechanisms.calming_points(geom)
        if calming_records is None:
            calming_records = mechanisms.reach_records(
                geom, table, cfg, sources, floor=reach_amplitude / gain)
        indptr, target, delay = mechanisms.reach_table(
            calming_records, sources, n, gain=gain, reach_amplitude=reach_amplitude)
        width = (int(delay.max()) if delay.size else 0) + _RING_SPARE
        fields.update({
            "calm_on": True,
            "calm_flag": (geom.point_type == geometry_mod.POINT_TYPE_CALMING).astype(np.int8),
            "reach_indptr": indptr, "reach_target": target, "reach_delay": delay,
            "calm_raise": raise_by,
            "calm_keep": float(np.exp(-float(table.dt) / (duration * rest_time))),
            "calm_h": np.zeros(n), "calm_pend": np.zeros((n, width)),
            "calm_excites": excites,
        })
        settings["calming"] = {
            "enabled": True,
            "fraction": float(config_mod.require(cfg, "calming.fraction")),
            "reach_amplitude": reach_amplitude, "raise": raise_by,
            "duration_rest_periods": duration,
            "strike_excites": excites,
            "calming_points": int(sources.size),
            "reached_pairs": int(target.size),
            "reached_per_calming_point_mean": float(target.size / max(sources.size, 1)),
            "longest_delay_steps": int(delay.max()) if delay.size else 0,
        }
    if tire:
        use = float(config_mod.require(cfg, "tiring.use_fraction"))
        recovery = float(config_mod.require(cfg, "tiring.recovery_rest_periods"))
        if table.point_inject_thread is None:  # pragma: no cover - built by build_lines
            raise SimError("the line table has no injection-to-thread map")
        n_threads = int(geom.threads.shape[0])
        fields.update({
            "tire_on": True,
            "inject_thread": np.ascontiguousarray(table.point_inject_thread, dtype=np.int64),
            "tire_r": np.ones(n_threads),
            "tire_keep": float(np.exp(-float(table.dt) / (recovery * rest_time))),
            "tire_use_keep": 1.0 - use,
            "tire_count": np.zeros(n_threads, dtype=np.int64),
            "thread_gain": np.ones(n_threads),
        })
        settings["tiring"] = {"enabled": True, "use_fraction": use,
                              "recovery_rest_periods": recovery}
    return {"fields": fields, "settings": settings}


def _homeostasis(cfg: dict[str, Any], mode: int, theta: float, dt: float,
                 scaled: tuple[float, ...]) -> dict[str, Any]:
    """The A6 kernel coefficients (STAGE2_SPEC.md §2), or "off".

    A config without a ``homeostasis`` section is a Stage 1 config, written
    before A6 existed: A6 is off. Otherwise the switch is required, and with it
    on, every one of its five numbers (config.REQUIRED_WHEN_A6_ON).
    """
    off = {"on": False, "rate_keep": 0.0, "rate_add": 0.0, "gain": 0.0, "target": 0.0,
           "floor": 0.0, "ceiling": 0.0, "settings": {"enabled": False}}
    if not config_mod.has(cfg, "homeostasis"):
        return off
    if not bool(config_mod.require(cfg, "homeostasis.enabled")):
        return off
    if mode != MODE_EXCITABLE or scaled:
        raise SimError("A6 is built for excitable mode only (OQ-75)")
    target = float(config_mod.require(cfg, "homeostasis.target_rate"))
    tau_theta = float(config_mod.require(cfg, "homeostasis.tau_theta"))
    tau_rate = float(config_mod.require(cfg, "homeostasis.tau_rate"))
    floor = float(config_mod.require(cfg, "homeostasis.floor"))
    ceiling = float(config_mod.require(cfg, "homeostasis.ceiling"))
    if not dt < tau_rate:
        raise SimError(f"tau_rate ({tau_rate}) must be longer than one step (dt = {dt})")
    if not floor < ceiling:
        raise SimError(f"the A6 floor ({floor}) must be below its ceiling ({ceiling})")
    return {
        "on": True,
        "rate_keep": 1.0 - dt / tau_rate,
        "rate_add": 1.0 / tau_rate,
        "gain": dt / (tau_theta * target),
        "target": target,
        "floor": floor * theta,
        "ceiling": ceiling * theta,
        "settings": {
            "enabled": True,
            "target_rate": target,
            "tau_theta": tau_theta,
            "tau_rate": tau_rate,
            "floor": floor,
            "ceiling": ceiling,
            "rule": "rate <- rate*(1-dt/tau_rate) + fired/tau_rate; "
                    "theta_i <- theta_i*(1 + dt*(rate-target)/(tau_theta*target)), "
                    "held in [floor, ceiling] x theta (STAGE2_SPEC.md §2, proposed)",
        },
    }

