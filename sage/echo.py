"""Layout tests run before any simulation (CLAUDE.md §15.2 T2, T3; §15.3 U1, U2).

Since §15.3 U1 the own-echo test is a **diagnostic only**: it is not part of the
criteria and not computed in Phase C. The passive fade time is the "dies
quickly" limit of the criteria (U2), measured on each N0's reference geometry.

**Own echo (T2).** For each point i: start from a silent substrate, let point i
fire once exactly as a firing does (§4.8: A x sigma on the departing line toward
the entry of each of its connected chords, sigma = +1), keep **every other point
passive** (they scatter but never fire), and follow i's own activation u_i -- the
largest |p_J| over its contacts -- once its rest period is over. ``echo_i`` is
the largest u_i / A over the steps at which i could fire again:

    k = n_ref + 1  ...  k = window_end

counted from the firing step (at k = n_ref + 1 its rest counter is back to 0).
``window_end`` is fixed by the pacemaker definition of §15.1 P3: a pacemaker
fires at least ``pacemaker_min_tail_rate`` times per tail bin (§15.3 U1), i.e.
on average again within bin_steps / rate steps; a point that re-fires on its own
echo within that time would meet that rate alone.

The junction physics is linear and every other point is passive, so u_i scales
with A = G x theta: point i is a **lone pacemaker at G** if
G x theta x echo_i > theta_i. One computation per point gives every G.

**Passive fade time (T3).** The same single-strike simulation, followed until
the substrate's stored energy falls below ``energy_fraction`` (1%, the §5.4
convention) of its value right after the strike: the time the passive medium
takes to forget one firing. Computed for a fixed random sample of points; the
median, in whole bins, is the "dies quickly" limit of the draft criteria.

Both use the real step kernel (``sim.run_steps``) on the real line table, so the
physics is exactly a run's. Nothing here reaches a run: the results are inputs
to the measurement of a finished run's undriven tail.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from . import config as config_mod
from . import sim

__all__ = ["EchoError", "echo_window_end", "own_echo", "lone_pacemakers", "passive_fade_bins"]

_EVENT_CAPACITY_FACTOR = 4
_FIRE_NOW = -1.0  # a threshold below any |p_J|: the struck point fires on the first step
_NEVER = np.inf  # a threshold no wave reaches: the point stays passive


class EchoError(Exception):
    """A layout test could not be carried out."""


def echo_window_end(cfg: dict[str, Any], bin_steps: int) -> int:
    """§15.2 T2: the last step after a firing at which a re-firing counts (the pacemaker
    rate's interval, §15.3 U1). Independent of the tail length."""
    rate = float(config_mod.require(cfg, "measure.pacemaker_min_tail_rate"))
    return int(round(int(bin_steps) / rate))


def _passive_engine(geom, table, cfg):
    run_cfg = config_mod.apply_overrides(cfg, {"firing.mode": "excitable", "firing.G": 1.0})
    engine = sim.build_sim(geom, table, run_cfg, poke_seed=1, r_poke=0.0)
    engine.point_theta = np.full(geom.n_points, _NEVER)  # a copy: geom keeps the real ones
    capacity = geom.n_points * _EVENT_CAPACITY_FACTOR
    events = (np.zeros(capacity, np.int64), np.zeros(capacity, np.int64),
              np.zeros(capacity, np.int8))
    return engine, events


def _strike(engine, events, point: int) -> None:
    """Silence everything, then let ``point`` fire once (step k = 0)."""
    engine.lines.buf[:] = 0.0
    engine.rest[:] = 0
    engine.u[:] = 0.0
    engine.u_prev[:] = 0.0
    engine.poked[:] = 0
    engine.point_theta[:] = _NEVER
    engine.point_theta[point] = _FIRE_NOW
    n_events, _ = engine.advance(1, events)
    if n_events != 1 or int(events[0][0]) != point:  # pragma: no cover - a kernel change
        raise EchoError(f"point {point} did not fire alone on the first step")
    engine.point_theta[point] = _NEVER


def own_echo(geom, table, cfg: dict[str, Any], points=None) -> np.ndarray:
    """echo_i per unit strike for each point in ``points`` (all points if None)."""
    engine, events = _passive_engine(geom, table, cfg)
    n_ref = int(table.n_ref)
    end = echo_window_end(cfg, table.bin_steps)
    if end < n_ref + 1:
        raise EchoError(f"the echo window ends at step {end}, before the rest period ends")
    chosen = np.arange(geom.n_points) if points is None else np.asarray(points, dtype=np.int64)
    out = np.zeros(chosen.size, dtype=np.float64)
    for index, point in enumerate(chosen):
        _strike(engine, events, int(point))  # the firing is step k = 0
        engine.advance(n_ref, events)  # k = 1 .. n_ref: still resting, cannot fire
        best = 0.0
        for _ in range(n_ref + 1, end + 1):  # k = n_ref + 1 .. end: could fire again
            engine.advance(1, events)
            best = max(best, float(engine.u[point]))
        out[index] = best / engine.amp
    return out


def lone_pacemakers(echo: np.ndarray, point_theta: np.ndarray, gain: float,
                    theta: float) -> np.ndarray:
    """§15.2 T2: indices of the points whose own echo alone re-fires them at G."""
    return np.flatnonzero(gain * theta * np.asarray(echo) > np.asarray(point_theta))


def passive_fade_bins(geom, table, cfg: dict[str, Any], points, *, energy_fraction: float,
                      max_bins: int) -> np.ndarray:
    """Bins until a single strike's stored energy falls below ``energy_fraction`` of its
    value right after the strike, for each point in ``points``; ``max_bins`` + 1 if it
    never does within ``max_bins``."""
    engine, events = _passive_engine(geom, table, cfg)
    out = np.zeros(len(points), dtype=np.int64)
    for index, point in enumerate(points):
        _strike(engine, events, int(point))
        start = engine.energy()
        out[index] = max_bins + 1
        for b in range(1, max_bins + 1):
            engine.advance(table.bin_steps, events)
            if engine.energy() < energy_fraction * start:
                out[index] = b
                break
    return out
