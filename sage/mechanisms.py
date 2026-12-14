"""Stage 2a candidate mechanisms B1 and B2 (STAGE2_SPEC.md §7). DEV-ONLY switches.

Neither is on the whitelist. Both are off by default; with both off the
substrate is exactly Stage 1 (and Stage 2a with A6), bit for bit. Until the author
approves one, a run with either on may only be a non-reportable dev run
(``runner.check_mechanisms_allowed``).

**B1, calming points** (``[calming]``). A fixed fraction of points is calming,
drawn once from the geometry stream after every Stage 1 draw (so the layout is
unchanged) and stored in the §13.1 type hook (``geom.point_type``). A calming
point decides to fire like any point, but sends NO strike down its threads
(OQ-80, 29 Oct 2026; activation is |p_J|, so a sign flip would not calm): only
its calming effect travels. ``calming.strike_excites = true`` keeps the 28 Oct
as-built reading (the strike unchanged, calming added), as a switch only. Every
point its strike would reach above a small amplitude is made harder to fire for
a short time: from the step the strike first arrives there above that amplitude, the
point's threshold is multiplied by (1 + h), where h jumps by ``raise`` and
decays back with the time constant ``duration_rest_periods`` x the rest period.
Raises from several calming firings add.

"Reaches above a small amplitude" is measured, not assumed: the strike of each
calming point is followed alone through the passive substrate (every other
point passive, exactly as the T2 own-echo test, ``sage/echo.py``). Point j is
reached if the strike alone ever makes j's activation u_j (largest |p_J| over
its contacts) exceed ``reach_amplitude`` x theta; the delay is the first step
it does. The junction physics is linear, so one computation per calming point
at unit strike serves every G: the strike is A = G x theta, and j is reached at
G if G x theta x u_j(unit strike) > reach_amplitude x theta.

The reach and delays are those of the strike the calming point would send,
measured as below, whether or not the strike is sent.

**B2, tired threads** (``[tiring]``). Each thread carries a resource R in
[0, 1], starting at 1. A firing sent down a thread (poked or not) is scaled by
its R. Each firing of either host uses up the fraction ``use_fraction`` of R;
R recovers toward 1 with the time constant ``recovery_rest_periods`` x the rest
period. Within one step every firing uses the resource as it stood at the start
of that step; the use is applied after the step's firings.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from . import config as config_mod
from . import echo, geometry

__all__ = [
    "MechanismError",
    "calming_on",
    "tiring_on",
    "draw_calming",
    "calming_points",
    "reach_records",
    "reach_table",
    "energy_bound_floor_reached",
    "without_stage2",
    "subset_records",
]


class MechanismError(Exception):
    """A B1 / B2 mechanism could not be set up."""


def _on(cfg: dict[str, Any], section: str) -> bool:
    return config_mod.has(cfg, f"{section}.enabled") and bool(
        config_mod.require(cfg, f"{section}.enabled"))


def calming_on(cfg: dict[str, Any]) -> bool:
    return _on(cfg, "calming")


def tiring_on(cfg: dict[str, Any]) -> bool:
    return _on(cfg, "tiring")


def draw_calming(geom, cfg: dict[str, Any], rng: np.random.Generator) -> None:
    """B1: mark the calming points in ``geom.point_type``, from the geometry stream.

    Called after the interior (whose last draw is theta_i, §15 D1), so nothing
    drawn before changes. One uniform number per point; a point is calming if
    its number is below the fraction, so a larger fraction keeps every point a
    smaller one marked (nested sets, comparable across fractions).
    """
    if not calming_on(cfg):
        return
    fraction = float(config_mod.require(cfg, "calming.fraction"))
    draws = rng.random(geom.n_points)
    calming = draws < fraction
    geom.point_type[calming] = geometry.POINT_TYPE_CALMING
    geom.stats["calming_points"] = int(calming.sum())
    geom.stats["calming_fraction_drawn"] = float(calming.mean())


def calming_points(geom) -> np.ndarray:
    return np.flatnonzero(geom.point_type == geometry.POINT_TYPE_CALMING)


_STAGE2_SECTIONS = ("homeostasis", "calming", "tiring")


def without_stage2(cfg: dict[str, Any]) -> dict[str, Any]:
    """A copy of ``cfg`` with A6, B1 and B2 removed (a passive single-strike engine)."""
    return {k: v for k, v in cfg.items() if k not in _STAGE2_SECTIONS}


def energy_bound_floor_reached(engine, floor: float) -> bool:
    """True once no contact anywhere can reach |p_J| > floor x A any more.

    |p_J| is a weighted mean of arrivals times 2, so |p_J| <= 2 max|a|, and every
    stored sample obeys w a^2 <= E. Hence |p_J| <= 2 sqrt(E / w_min). Loss only
    removes energy and the substrate is passive, so once this bound is below the
    floor it stays below.
    """
    w_min = float(np.min(engine.lines.line_weight))
    bound = 2.0 * np.sqrt(max(engine.energy(), 0.0) / w_min)
    return bound < floor * engine.amp


def reach_records(geom, table, cfg: dict[str, Any], sources, *, floor: float):
    """For each source point, the record-breaking arrivals of its lone strike.

    For source c, every other point passive: after the strike (step k = 0), at
    every step k the activation u_j of every point j, per unit strike. A record
    (k, j, value) is kept whenever u_j / A exceeds both ``floor`` and j's largest
    value so far. The first record of j above any level is then the first step
    the strike makes u_j exceed that level. Followed until the energy bound says
    no contact can exceed ``floor`` again.

    Returns (indptr, target, step, value): records of sources[i] are
    indptr[i]:indptr[i+1], in increasing step order.
    """
    # The passive engine steps the same line table a run will use: keep its state
    # and put it back afterwards, so computing the reach changes nothing else.
    saved_buf, saved_pos = table.buf.copy(), table.line_pos.copy()
    engine, events = echo._passive_engine(geom, table, without_stage2(cfg))
    sources = np.asarray(sources, dtype=np.int64)
    indptr = np.zeros(sources.size + 1, dtype=np.int64)
    targets, steps, values = [], [], []
    for i, c in enumerate(sources):
        echo._strike(engine, events, int(c))
        best = np.zeros(geom.n_points)
        k = 0
        count = 0
        while True:
            for _ in range(table.bin_steps):
                engine.advance(1, events)
                k += 1
                level = engine.u / engine.amp
                hit = np.flatnonzero((level > floor) & (level > best))
                if hit.size:
                    best[hit] = level[hit]
                    targets.append(hit)
                    steps.append(np.full(hit.size, k, dtype=np.int64))
                    values.append(level[hit].copy())
                    count += hit.size
            if energy_bound_floor_reached(engine, floor):
                break
        indptr[i + 1] = indptr[i] + count
    table.buf[:] = saved_buf
    table.line_pos[:] = saved_pos
    cat = lambda parts, dtype: (np.concatenate(parts).astype(dtype) if parts  # noqa: E731
                                else np.zeros(0, dtype=dtype))
    return (indptr, cat(targets, np.int64), cat(steps, np.int64), cat(values, np.float64))


def reach_table(records, sources, n_points: int, *, gain: float, reach_amplitude: float):
    """The B1 reach list at G: for every point, (target, delay in steps) pairs.

    Target j is reached by source c if G x u_j(unit strike) > reach_amplitude
    (both in units of theta); the delay is the first step that happens. Points
    that are not sources have empty lists. CSR: point p's pairs are
    indptr[p]:indptr[p+1].
    """
    indptr_r, target_r, step_r, value_r = records
    level = reach_amplitude / gain
    per_point = [None] * n_points
    for i, c in enumerate(np.asarray(sources, dtype=np.int64)):
        lo, hi = indptr_r[i], indptr_r[i + 1]
        tgt, stp, val = target_r[lo:hi], step_r[lo:hi], value_r[lo:hi]
        above = val > level
        tgt, stp = tgt[above], stp[above]
        # records are in step order: the first record of each target above the level
        _, first = np.unique(tgt, return_index=True)
        per_point[int(c)] = (tgt[first], stp[first])
    counts = np.array([0 if p is None else p[0].size for p in per_point], dtype=np.int64)
    indptr = np.zeros(n_points + 1, dtype=np.int64)
    np.cumsum(counts, out=indptr[1:])
    target = np.zeros(int(indptr[-1]), dtype=np.int64)
    delay = np.zeros(int(indptr[-1]), dtype=np.int64)
    for p, item in enumerate(per_point):
        if item is not None and item[0].size:
            target[indptr[p]:indptr[p + 1]] = item[0]
            delay[indptr[p]:indptr[p + 1]] = item[1]
    if delay.size and int(delay.min()) < 1:  # pragma: no cover - a strike arrives later
        raise MechanismError("a reach delay below one step")
    return indptr, target, delay


def subset_records(records, all_sources, sources):
    """The records of ``sources`` (a subset of ``all_sources``), in ``sources`` order.

    The calming sets are nested across fractions, so the records computed once
    for the largest fraction serve every smaller one.
    """
    indptr, target, step, value = records
    position = {int(c): i for i, c in enumerate(np.asarray(all_sources, dtype=np.int64))}
    parts_t, parts_s, parts_v = [], [], []
    out = np.zeros(len(sources) + 1, dtype=np.int64)
    for k, c in enumerate(np.asarray(sources, dtype=np.int64)):
        if int(c) not in position:
            raise MechanismError(f"point {int(c)} has no reach records")
        i = position[int(c)]
        lo, hi = indptr[i], indptr[i + 1]
        parts_t.append(target[lo:hi])
        parts_s.append(step[lo:hi])
        parts_v.append(value[lo:hi])
        out[k + 1] = out[k] + (hi - lo)
    cat = lambda parts, dtype: (np.concatenate(parts).astype(dtype) if parts  # noqa: E731
                                else np.zeros(0, dtype=dtype))
    return out, cat(parts_t, np.int64), cat(parts_s, np.int64), cat(parts_v, np.float64)
