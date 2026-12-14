"""The run queue (CLAUDE.md §13 D1, §13.1).

The author starts, stops and resumes this himself. Three commands, and nothing else
to remember:

    python -m sage.runner start      start or resume the queue
    python -m sage.runner status     runs done, runs left, hours remaining
    python -m sage.runner plan       build (or rebuild) the queue without running

Stopping is Ctrl+C. Every run snapshots at least every ``snapshot_interval_minutes``
and at the end of every chunk, snapshots are written to a temporary file and moved
into place, and a stopped run resumes **bitwise-identically** from its last
snapshot. Nothing finished is ever lost.

How it is arranged
------------------
The supervisor (``start``) owns the queue and launches at most
``min(max_parallel_cap, physical cores - 1)`` **worker subprocesses**, one per
run. Each worker owns exactly one run folder and does not touch any other. On
Ctrl+C the supervisor writes a stop flag and waits; each worker notices it at its
next chunk boundary, snapshots, and exits. That is why stopping is safe: the
supervisor never has to kill anything mid-write.

Every few minutes the supervisor regenerates ``dashboard.html`` (§13.1). The
dashboard is presentation only. It is written by the supervisor, never read by a
worker, and nothing in it can reach the simulation.
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import warnings
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from . import config as config_mod
from . import dashboard as dashboard_mod
from . import export as export_mod
from . import echo as echo_mod
from . import geometry, interior, lines, mechanisms, measure, provenance, runfolder, sim, snapshot
from . import stage2a_lock

__all__ = [
    "RunSpec",
    "build_pilot_queue",
    "build_smoke_queue",
    "load_queue",
    "save_queue",
    "execute_run",
    "finalise_run",
    "main",
]

_QUEUE_NAME = "queue.json"
_STOP_NAME = "STOP"
_STATUS_NAME = "status.json"
_WORKER_LOG = "worker.log"
_SNAPSHOT_NAME = "snapshot.npz"
_SERIES_NAME = "series.npz"
_EVENTS_NAME = "events.i64"
_SECONDS_PER_MINUTE = 60.0
_SECONDS_PER_HOUR = 3600.0
_POLL_SECONDS = 2.0
_EVENT_COLUMNS = 3  # point, step, poked
_SCALED_EVENT_COLUMNS = 4  # point, step, poked, index of the G (§14 F1 scaled run)
_EVENT_CAPACITY_FACTOR = 4
_PILOT_G_START = 0.5
_PILOT_G_STOP = 6.0
_PILOT_G_STEP = 0.25
_PILOT_SEED = 0
_BINS_PER_CHUNK = 250  # a chunk is also a stop point and a dashboard update point
_G_DECIMALS = 4  # the pilot grid is a multiple of 0.25; round away float noise


@dataclass
class RunSpec:
    """One run in the queue. Everything needed to build and resume it."""

    run_id: str
    leg: str
    n0: int
    gain: float
    mode: str
    seed: int
    r_poke: float
    bins_after_transient: int
    tail_bins: int
    early_stop: bool
    dev: bool
    folder: str = ""
    reportable: bool = True
    # §14 F1(b): a linear run at G = 1 that yields every G listed here by exact
    # scaling. Empty for an ordinary (direct) run.
    scaled_gains: list[float] = field(default_factory=list)
    # §6 C4: interior-region stiffness drawn at random, once per seed.
    heterogeneous: bool = False

    @property
    def total_bins(self) -> int:
        transient = self.bins_after_transient // _TRANSIENT_DIVISOR
        return self.bins_after_transient + transient + self.tail_bins


_TRANSIENT_DIVISOR = 9  # 10% transient: total = after/(1-0.1) = after * 10/9


def build_pilot_queue(cfg: dict[str, Any], *, dev: bool) -> list[RunSpec]:
    """Phase A (§6): N0 = 2,000, G 0.5 to 6.0 step 0.25, both modes, seed 0.

    §14 E8: every pilot run ends with the same undriven tail as a Phase C run.
    """
    bins = config_mod.require(cfg, "run.pilot_bins_after_transient")
    tail = _PILOT_TAIL_BINS  # §14 E8: the pilots ran with 1,000; Phase C uses 2,000 (§15.3 U3)
    r_poke = config_mod.require(cfg, "input.r_poke")

    values = np.round(
        np.arange(_PILOT_G_START, _PILOT_G_STOP + _PILOT_G_STEP / 2, _PILOT_G_STEP), _G_DECIMALS
    )
    specs = []
    for mode in ("excitable", "linear"):
        for gain in values:
            specs.append(
                RunSpec(
                    run_id=f"pilotA_{mode}_G{gain:g}_s{_PILOT_SEED}",
                    leg="A",
                    n0=_PILOT_N0,
                    gain=float(gain),
                    mode=mode,
                    seed=_PILOT_SEED,
                    r_poke=float(r_poke),
                    bins_after_transient=int(bins),
                    tail_bins=int(tail),  # §14 E8; exploratory, never counts
                    early_stop=False,  # §13 D3b: pilot runs are exploratory, never stopped early
                    dev=dev,
                    reportable=False,  # §6: the pilot never counts toward §7
                )
            )
    return specs


_PILOT_N0 = 2000  # §6 Phase A
# §14 E8: every pilot run (Phase A, A2 and the exploratory scans) ended with a
# 1,000-bin undriven tail. Phase C's tail is run.undriven_tail_bins (2,000, §15.3 U3).
_PILOT_TAIL_BINS = 1000
# Open questions that make a reportable pilot wrong to start. Empty when none do.
# OQ-49 and OQ-50 were answered on 3 Oct 2026 (§14.1) and are built in and tested.
_PILOT_BLOCKED_BY: tuple[str, ...] = ()
_SMOKE_N0 = 400
_SMOKE_BINS = 5000
_SMOKE_TAIL = 30
_SMOKE_GAINS = (2.0, 4.0)


def build_smoke_queue(cfg: dict[str, Any]) -> list[RunSpec]:
    """A tiny development queue, for checking the machinery end to end.

    Never reportable, never counts toward anything. It exists so that queue,
    stop, resume, measure and export can be exercised in a minute rather than a
    week.
    """
    r_poke = config_mod.require(cfg, "input.r_poke")
    return [
        RunSpec(
            run_id=f"smoke_{mode}_G{gain:g}",
            leg="smoke",
            n0=_SMOKE_N0,
            gain=float(gain),
            mode=mode,
            seed=1,
            r_poke=float(r_poke),
            bins_after_transient=_SMOKE_BINS,
            tail_bins=_SMOKE_TAIL,
            early_stop=False,
            dev=True,
            reportable=False,
        )
        for mode, gain in (("excitable", g) for g in _SMOKE_GAINS)
    ]


# --------------------------------------------------------------------------
# Phase A2: the second pilot (§15 D5). Exploratory; never counts toward §7.
# --------------------------------------------------------------------------

_A2_N0 = 2000  # §15 D5(a), (b)
_A2_N0_LARGE = 5000  # §15 D5(c)
_A2_SEED = 0  # §15 D5(a); D5(c) seed 0 as well (OQ-61)
_A2_G_START = 0.5  # §15 D5(a)
_A2_G_STOP = 4.0
_A2_G_STEP = 0.25
_A2_FINE_STEP = 0.025  # §15 D5(b), (c)
_A2_FINE_MAX_RUNS = 12  # §15 D5(b); beyond it, the smallest multiple of 0.025 that fits (OQ-63)
_A2_FINE_BELOW = 0.9  # §15 D5(b): "from below 0.9 to saturated or self-sustaining"
_A2_LARGE_VALUES = 5  # §15 D5(c): 5 G values centred on the crossing
_A2_LEGS = ("A2a", "A2b", "A2c")


def _a2_spec(leg: str, gain: float, n0: int, cfg: dict[str, Any], *, dev: bool,
             mode: str = "excitable", scaled_gains: list[float] | None = None) -> RunSpec:
    if scaled_gains:
        run_id = f"pilot{leg}_linear_scaled_N{n0}_s{_A2_SEED}"
    else:
        run_id = f"pilot{leg}_{mode}_N{n0}_G{gain:g}_s{_A2_SEED}"
    return RunSpec(
        run_id=run_id, leg=leg, n0=n0, gain=float(gain), mode=mode, seed=_A2_SEED,
        r_poke=float(config_mod.require(cfg, "input.r_poke")),
        bins_after_transient=int(config_mod.require(cfg, "run.pilot_bins_after_transient")),
        tail_bins=_PILOT_TAIL_BINS,  # as Pilot A2 ran (15 Oct 2026)
        early_stop=False, dev=dev, reportable=False,  # exploratory, never counts (§15 D5)
        scaled_gains=list(scaled_gains or []),
    )


def build_pilot_a2a_queue(cfg: dict[str, Any], *, dev: bool) -> list[RunSpec]:
    """§15 D5(a): N0 = 2,000, seed 0, excitable, G 0.5 to 4.0 step 0.25, pilot length
    plus tail; linear mode by one §14 F1 scaled run carrying the same G values."""
    values = [float(g) for g in np.round(
        np.arange(_A2_G_START, _A2_G_STOP + _A2_G_STEP / 2, _A2_G_STEP), _G_DECIMALS)]
    specs = [_a2_spec("A2a", g, _A2_N0, cfg, dev=dev) for g in values]
    specs.append(_a2_spec("A2a", _SCALED_BASE_GAIN, _A2_N0, cfg, dev=dev, mode="linear",
                          scaled_gains=values))
    return specs



def a2_fine_gains(coarse: dict[float, dict[str, Any]]) -> dict[str, Any]:
    """§15 D5(b): where the fine scan goes, from the coarse runs of D5(a).

    ``hi`` is the lowest coarse G that is saturated or self-sustaining; ``lo`` is
    the highest coarse G below it with m_direct < 0.9. The fine scan is every
    multiple of 0.025 strictly between them; if that is more than 12 runs, the
    step is the smallest multiple of 0.025 that fits in 12 (OQ-63).
    """
    gains = sorted(coarse)
    hot = [g for g in gains if coarse[g]["saturated"] or coarse[g]["self_sustaining"]]
    if not hot:
        raise SystemExit("§15 D5(b): no coarse G is saturated or self-sustaining; no interval")
    hi = hot[0]
    below = [g for g in gains if g < hi and coarse[g]["m_direct"] is not None
             and coarse[g]["m_direct"] < _A2_FINE_BELOW]
    if not below:
        raise SystemExit("§15 D5(b): no coarse G below the first saturated or self-sustaining "
                         "one has m_direct < 0.9; no interval")
    lo = below[-1]
    multiple = 1
    while True:
        step = round(_A2_FINE_STEP * multiple, _G_DECIMALS)
        count = int(np.ceil(round((hi - lo) / step, _G_DECIMALS))) - 1
        if count <= _A2_FINE_MAX_RUNS:
            break
        multiple += 1
    values = [float(round(lo + k * step, _G_DECIMALS)) for k in range(1, count + 1)]
    return {"lo": lo, "hi": hi, "step": step, "gains": [g for g in values if g < hi],
            "rule": "multiples of the step strictly between the highest coarse G with "
                    "m_direct < 0.9 and the lowest saturated-or-self-sustaining G (§15 D5b)"}


def build_pilot_a2b_queue(cfg: dict[str, Any], gains: list[float], *, dev: bool) -> list[RunSpec]:
    """§15 D5(b): the fine scan, N0 = 2,000, seed 0, excitable."""
    return [_a2_spec("A2b", g, _A2_N0, cfg, dev=dev) for g in gains]


def a2_crossing(fine: dict[float, dict[str, Any]], hi: float) -> dict[str, Any]:
    """§15 D5(c), as answered (OQ-62): the first G on the fine scan with
    0.95 <= m_direct < 1.00 and not saturated; else the lowest saturated or
    self-sustaining G (on the fine scan, or ``hi`` from D5(a) if none is)."""
    for gain in sorted(fine):
        if _d5_in_window(fine[gain]):
            return {"crossing": gain, "by": "first fine-scan G inside the window"}
    hot = [g for g in sorted(fine) if fine[g]["saturated"] or fine[g]["self_sustaining"]]
    return {"crossing": hot[0] if hot else hi,
            "by": "lowest saturated-or-self-sustaining G (no fine-scan G in the window)"}


_D5_WINDOW_LOW = 0.95  # §15 D3 as it stood when Pilot A2 ran (14 Oct 2026)
_D5_WINDOW_HIGH = 1.00


def _d5_in_window(record: dict[str, Any]) -> bool:
    """The window as §15 D3 defined it when Pilot A2 was planned and run: 0.95 <=
    m_direct < 1.00, not saturated. Kept so the finished pilot's planning stays
    reproducible; the current window is :func:`in_window` (§15.2 T1)."""
    m = record["m_direct"]
    return m is not None and _D5_WINDOW_LOW <= m < _D5_WINDOW_HIGH and not record["saturated"]


def build_pilot_a2c_queue(cfg: dict[str, Any], crossing: float, *, dev: bool) -> list[RunSpec]:
    """§15 D5(c): N0 = 5,000, seed 0, excitable, 5 G in steps of 0.025 centred on the crossing."""
    half = _A2_LARGE_VALUES // 2
    gains = [float(round(crossing + k * _A2_FINE_STEP, _G_DECIMALS))
             for k in range(-half, half + 1)]
    return [_a2_spec("A2c", g, _A2_N0_LARGE, cfg, dev=dev) for g in gains]


def plan_pilot_a2(stage: str, root: Path, cfg: dict[str, Any], existing: list[RunSpec], *,
                  dev: bool) -> list[RunSpec]:
    """The runs one A2 stage adds (§15 D5). Stages b and c wait for the earlier ones."""
    if stage == "A2A":
        return build_pilot_a2a_queue(cfg, dev=dev)
    coarse = run_results([s for s in existing if s.leg == "A2a"], "A2a",
                         require_tail_class=False)[_A2_SEED]
    fine_plan = a2_fine_gains(coarse)
    if stage == "A2B":
        _write_plan_note(root, "a2_stage_b.json", fine_plan)
        return build_pilot_a2b_queue(cfg, fine_plan["gains"], dev=dev)
    fine = run_results([s for s in existing if s.leg == "A2b"], "A2b",
                       require_tail_class=False)[_A2_SEED]
    crossing = a2_crossing(fine, fine_plan["hi"])
    _write_plan_note(root, "a2_stage_c.json", crossing)
    return build_pilot_a2c_queue(cfg, crossing["crossing"], dev=dev)


def _write_plan_note(root: Path, name: str, payload: dict[str, Any]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / name).write_text(json.dumps({"written_utc": provenance.utc_timestamp(), **payload},
                                        indent=2), encoding="utf-8")


# --------------------------------------------------------------------------
# Phase C (§6; §13 D3; §14 E5, F1-F4; §14.2)
# --------------------------------------------------------------------------

_PHASE_C_SEEDS = (1, 2, 3)  # §14 E5: never replaced
_C3_SMALL_N0 = 2000  # §6 C3
_BAND_STEPS = 2  # §14 F2, F3: the window plus 2 grid steps either side
_F2_DIAGNOSTIC_VALUES = 5  # §14 F2, §15 N3: when no seed has a C1 window
# §15.2 T1: the window is defined by undriven-tail behaviour, not by m_direct.
# Questions the window and band rules wait on. While any is listed, planning C2
# or C4 for reportable runs is refused. OQ-57, OQ-58 and OQ-60 were settled by
# §15 (14 Oct 2026) and the F2/F3 restatements by §15 N2 and N3.
_PHASE_C_BANDS_BLOCKED_BY: tuple[str, ...] = ()
PHASE_C_STAGES = ("C1", "C3", "C2", "C4", "C3MAX")
# §15.3, IC-18: reportable Phase C runs could not be planned until the pre-registration
# sign-off was recorded. Released by the sign-off commit, 20 Oct 2026 (§15.5):
# PREREGISTRATION.md is APPROVED and frozen.
_PHASE_C_AWAITING_SIGNOFF = False

# Stage 2a (STAGE2_SPEC.md §2, §5): until the lock, A6 was dev-only. Released by the lock
# commit, 7 Nov 2026 (STAGE2A_RULEBOOK.md §2): A6 and B2 are on the whitelist, and a run
# that is not a dev run must use exactly the locked numbers (sage/stage2a_lock.py).
_A6_AWAITING_APPROVAL = False


def _on(run_cfg: dict[str, Any], section: str) -> bool:
    return (config_mod.has(run_cfg, f"{section}.enabled")
            and bool(config_mod.require(run_cfg, f"{section}.enabled")))


def check_a6_allowed(run_cfg: dict[str, Any], spec: "RunSpec") -> None:
    """A run that is not a dev run may use A6 only at its locked numbers."""
    if not _on(run_cfg, "homeostasis") or (spec.dev and not spec.reportable):
        return
    if _A6_AWAITING_APPROVAL:
        raise SystemExit(
            "A6 (self-steadying) is switched on, but its numbers are not approved yet "
            "(STAGE2_SPEC.md §2). Only dev runs may use it until the author approves them."
        )
    bad = stage2a_lock.mismatches(run_cfg, stage2a_lock.A6)
    if bad:
        raise SystemExit(
            f"A6 is on with numbers that differ from the locked ones ({', '.join(bad)}); "
            "only dev runs may change them (STAGE2A_RULEBOOK.md §2)."
        )


def check_mechanisms_allowed(run_cfg: dict[str, Any], spec: "RunSpec") -> None:
    """B1 (calming) is dev-only: not on the whitelist. B2 (tiring) is on the whitelist
    since the lock (7 Nov 2026), and a run that is not a dev run must use its locked
    numbers (STAGE2A_RULEBOOK.md §2)."""
    if spec.dev and not spec.reportable:
        return
    if _on(run_cfg, "calming"):
        raise SystemExit(
            "calming (B1, a Stage 2a candidate mechanism) is a dev-only switch "
            "(STAGE2_SPEC.md §7); it is not on the whitelist."
        )
    if _on(run_cfg, "tiring"):
        bad = stage2a_lock.mismatches(run_cfg, stage2a_lock.B2)
        if bad:
            raise SystemExit(
                f"tiring (B2) is on with numbers that differ from the locked ones "
                f"({', '.join(bad)}); only dev runs may change them (STAGE2A_RULEBOOK.md §2)."
            )


def final_grid(cfg: dict[str, Any]) -> list[float]:
    """The frozen final G grid (§6 Phase B), or a refusal if it is not set yet."""
    if not config_mod.has(cfg, "run.final_grid"):
        raise SystemExit(
            "Phase C needs the final grid, which PREREGISTRATION.md §2.4 fixes after the "
            "pilot (CLAUDE.md §6 Phase B). 'run.final_grid' is not set."
        )
    return [float(g) for g in config_mod.require(cfg, "run.final_grid")]


def _phase_c_spec(leg: str, mode: str, gain: float, seed: int, n0: int, r_poke: float,
                  cfg: dict[str, Any], *, early_stop: bool, dev: bool,
                  scaled_gains: list[float] | None = None,
                  heterogeneous: bool = False) -> RunSpec:
    if scaled_gains:
        run_id = f"{leg}_linear_scaled_s{seed}"
    else:
        run_id = f"{leg}_{mode}_G{gain:g}_s{seed}"
    return RunSpec(
        run_id=run_id, leg=leg, n0=n0, gain=float(gain), mode=mode, seed=seed,
        r_poke=float(r_poke),
        bins_after_transient=int(config_mod.require(cfg, "run.bins_after_transient")),
        tail_bins=int(config_mod.require(cfg, "run.undriven_tail_bins")),
        early_stop=early_stop, dev=dev, reportable=not dev,
        scaled_gains=list(scaled_gains or []), heterogeneous=heterogeneous,
    )


def build_c1_queue(cfg: dict[str, Any], *, dev: bool) -> list[RunSpec]:
    """C1 primary: every grid G, seeds 1-3, excitable; linear by scaling (§14 F1)."""
    grid = final_grid(cfg)
    n0 = config_mod.require(cfg, "points.n0")
    r_poke = config_mod.require(cfg, "input.r_poke")
    specs = [
        _phase_c_spec("C1", "excitable", gain, seed, n0, r_poke, cfg, early_stop=True, dev=dev)
        for seed in _PHASE_C_SEEDS for gain in grid
    ]
    specs += [
        _phase_c_spec("C1", "linear", _SCALED_BASE_GAIN, seed, n0, r_poke, cfg,
                      early_stop=False, dev=dev, scaled_gains=grid)
        for seed in _PHASE_C_SEEDS
    ]
    return specs


def build_c3_queue(cfg: dict[str, Any], *, dev: bool) -> list[RunSpec]:
    """C3 finite size at N0 = 2,000: the full grid, excitable. May run at any time (F4).

    The N_max part of C3 is planned separately, as stage C3MAX (§15.3 U4).
    """
    grid = final_grid(cfg)
    r_poke = config_mod.require(cfg, "input.r_poke")
    return [
        _phase_c_spec("C3", "excitable", gain, seed, _C3_SMALL_N0, r_poke, cfg,
                      early_stop=False, dev=dev)
        for seed in _PHASE_C_SEEDS for gain in grid
    ]


def build_c3max_queue(cfg: dict[str, Any], band: list[float], *, dev: bool) -> list[RunSpec]:
    """C3 at N_max (§15.3 U4): excitable on the band, with bracket-extension rounds."""
    n0 = config_mod.require(cfg, "run.n_max")
    r_poke = config_mod.require(cfg, "input.r_poke")
    return [
        _phase_c_spec("C3max", "excitable", gain, seed, n0, r_poke, cfg, early_stop=False,
                      dev=dev)
        for seed in _PHASE_C_SEEDS for gain in band
    ]


def build_c2_queue(cfg: dict[str, Any], band: list[float], *, dev: bool) -> list[RunSpec]:
    """C2 slow drive: excitable on the band only (§14 F2); linear by scaling, every G."""
    grid = final_grid(cfg)
    n0 = config_mod.require(cfg, "points.n0")
    r_poke = config_mod.require(cfg, "run.slow_drive_r_poke")
    specs = [
        _phase_c_spec("C2", "excitable", gain, seed, n0, r_poke, cfg, early_stop=False, dev=dev)
        for seed in _PHASE_C_SEEDS for gain in band
    ]
    specs += [
        _phase_c_spec("C2", "linear", _SCALED_BASE_GAIN, seed, n0, r_poke, cfg,
                      early_stop=False, dev=dev, scaled_gains=grid)
        for seed in _PHASE_C_SEEDS
    ]
    return specs


def build_c4_queue(cfg: dict[str, Any], band: list[float], *, dev: bool) -> list[RunSpec]:
    """C4 heterogeneity: excitable on the band only (§14 F3), stiffness drawn per seed."""
    n0 = config_mod.require(cfg, "points.n0")
    r_poke = config_mod.require(cfg, "input.r_poke")
    return [
        _phase_c_spec("C4", "excitable", gain, seed, n0, r_poke, cfg, early_stop=True,
                      dev=dev, heterogeneous=True)
        for seed in _PHASE_C_SEEDS for gain in band
    ]


_SCALED_BASE_GAIN = 1.0  # §14 F1(b): the one linear simulation is run at G = 1


def run_results(specs: list[RunSpec], what: str, *,
                require_tail_class: bool = True) -> dict[int, dict[float, dict[str, Any]]]:
    """The numbers the window and band rules use, for every finished direct excitable run.

    ``{seed: {G: {"tail_class", "saturated", "m_direct", "m_hat", "firing_fraction"}}}``.
    ``tail_class`` is the §15.2 T1 / §15.3 U2 classification of the undriven tail
    (dies, slow_fade, holds), from all of the run's activity. Refuses if any run in ``specs``, of any kind, is not done
    (§14 F4 for the Phase C legs).
    """
    if not specs:
        raise SystemExit(f"no {what} runs are in the queue")
    unfinished = [s.run_id for s in specs if read_status(Path(s.folder)).get("state") != "done"]
    if unfinished:
        raise SystemExit(
            f"{len(unfinished)} {what} run(s) are not finished (first: {unfinished[0]}). "
            f"All {what} runs must finish first (CLAUDE.md §14 F4)."
        )
    results: dict[int, dict[float, dict[str, Any]]] = {}
    for spec in specs:
        if spec.mode != "excitable" or spec.scaled_gains:
            continue
        measured = json.loads(
            (Path(spec.folder) / "measurement.json").read_text(encoding="utf-8")
        )
        tail = measured.get("undriven_tail", {})
        if require_tail_class and "class" not in tail:
            raise SystemExit(f"{spec.run_id} was measured before §15.3; it has no tail class")
        ratio = measured.get("branching_ratio", {})
        results.setdefault(spec.seed, {})[spec.gain] = {
            "tail_class": tail.get("class"),
            "self_sustaining": bool(tail.get("self_sustaining", False)),  # §15.1 P2 (D5)
            "saturated": bool(measured["saturation"]["saturated"]),
            "m_direct": measured["m_direct"]["m"],
            "m_hat": ratio.get("m"),
            "firing_fraction": float(measured["mean_firing_fraction"]),
        }
    return results


def leg_results(specs: list[RunSpec], leg: str) -> dict[int, dict[float, dict[str, Any]]]:
    """:func:`run_results` for one Phase C leg."""
    return run_results([s for s in specs if s.leg == leg], leg)


def in_window(record: dict[str, Any]) -> bool:
    """§15.3 U2 criterion 1, one run: the tail fades slowly; not saturated."""
    return record["tail_class"] == "slow_fade" and not record["saturated"]


def dies(record: dict[str, Any]) -> bool:
    """§15.2 T3: the undriven tail dies quickly (and the run is not saturated)."""
    return record["tail_class"] == "dies" and not record["saturated"]


def holds_or_saturated(record: dict[str, Any]) -> bool:
    """§15.2 T3: above the window -- the network holds after the pokes stop, or is saturated."""
    return record["tail_class"] == "holds" or record["saturated"]


def window_indices(grid: list[float], by_gain: dict[float, dict[str, Any]]) -> list[int]:
    """Criterion 1 (§15.3 U2) for one seed: grid positions inside the window.

    PREREGISTRATION.md §3 criterion 1: the slow-fade, unsaturated grid G must
    "form one contiguous range of at least one value". If they do not, criterion 1
    fails for this seed and the seed has no window -- exactly like a seed with no
    slow-fade value -- so it adds nothing to the union of C1 windows (§2.4). Empty
    in both cases. (Before 22 Oct 2026 a split set stopped planning instead.)
    """
    inside = [i for i, gain in enumerate(grid) if in_window(by_gain[gain])]
    if inside and inside != list(range(inside[0], inside[-1] + 1)):
        return []
    return inside


def window_centre(grid: list[float], by_gain: dict[float, dict[str, Any]]) -> float | None:
    """§15.2 T4: the centre of one seed's window, the midpoint of its lowest and highest G."""
    inside = window_indices(grid, by_gain)
    if not inside:
        return None
    return (grid[inside[0]] + grid[inside[-1]]) / 2


def centre_shift_per_doubling(centre_a: float, n0_a: int, centre_b: float, n0_b: int) -> float:
    """§15.2 T4: change in window centre per doubling of N0, between two sizes."""
    return (centre_b - centre_a) / float(np.log2(n0_b / n0_a))


def band_indices(n_grid: int, window: set[int]) -> list[int]:
    """§14 F2, F3: the window plus 2 grid steps either side, clipped to the grid."""
    band = set()
    for index in window:
        band.update(range(max(0, index - _BAND_STEPS), min(n_grid, index + _BAND_STEPS + 1)))
    return sorted(band)


def transition_midpoint(grid: list[float], by_gain: dict[float, dict[str, Any]]) -> float | None:
    """§15.2 T7 (N3): where one seed's tail changes from dying to holding.

    The midpoint between the highest grid G that dies and the lowest grid G
    above it that holds or is saturated; None if either is missing.
    """
    dying = [g for g in grid if dies(by_gain[g])]
    if not dying:
        return None
    above = [g for g in grid if g > max(dying) and holds_or_saturated(by_gain[g])]
    if not above:
        return None
    return (max(dying) + min(above)) / 2


def _f2_fallback(grid: list[float], c1: dict[int, dict[float, dict[str, Any]]]) -> list[float]:
    """§14 F2 / §15.1 N3 as restated by §15.2 T7: no seed has a C1 window.

    The 5 grid G nearest the seed-mean point where the tail changes from dying to
    holding (:func:`transition_midpoint`), excluding any G at which a seed is
    saturated (§15.1 P4). Refuses if a seed has no such change on the grid.
    """
    midpoints = [transition_midpoint(grid, c1[seed]) for seed in sorted(c1)]
    if any(m is None for m in midpoints):
        raise SystemExit("§15.2 T7: a seed has no die-to-hold change on the grid; "
                         "the F2 diagnostic values cannot be placed")
    centre = float(np.mean(midpoints))
    usable = [i for i, g in enumerate(grid)
              if not any(c1[seed][g]["saturated"] for seed in c1)]
    chosen = sorted(usable, key=lambda i: (abs(grid[i] - centre), i))[:_F2_DIAGNOSTIC_VALUES]
    return sorted(grid[i] for i in chosen)


def c2_band(grid: list[float], c1: dict[int, dict[float, dict[str, Any]]]) -> dict[str, Any]:
    """§14 F2 with the §15.2 window: where the C2 excitable runs go, from finished C1 runs."""
    union: set[int] = set()
    windows = {}
    for seed, by_gain in c1.items():
        found = window_indices(grid, by_gain)
        windows[seed] = [grid[i] for i in found]
        union.update(found)
    if union:
        chosen = band_indices(len(grid), union)
        return {"windows": windows, "band": [grid[i] for i in chosen], "diagnostics_only": False}
    return {"windows": windows, "band": _f2_fallback(grid, c1), "diagnostics_only": True}


def bracket_extension(grid: list[float], band: list[float],
                      results: dict[int, dict[float, dict[str, Any]]]) -> dict[str, Any]:
    """§14 F3 / §15.1 N2 as restated by §15.2 T7, on the leg's own results; used for C4,
    and since §15.3 U4 for C2 and the N_max leg of C3.

    For every seed the band's lowest G must die, and its highest G must hold or
    be saturated. A side that fails is extended by 2 grid steps, until both hold
    or the grid ends.
    """
    positions = sorted(grid.index(g) for g in band)
    low, high = positions[0], positions[-1]
    low_holds = all(dies(by_gain[grid[low]]) for by_gain in results.values())
    high_holds = all(holds_or_saturated(by_gain[grid[high]]) for by_gain in results.values())
    add: list[int] = []
    if not low_holds:
        add += list(range(max(0, low - _BAND_STEPS), low))
    if not high_holds:
        add += list(range(high + 1, min(len(grid), high + _BAND_STEPS + 1)))
    return {
        "low_side_holds": bool(low_holds),
        "high_side_holds": bool(high_holds),
        "low_side_at_grid_end": low == 0,
        "high_side_at_grid_end": high == len(grid) - 1,
        "add": [grid[i] for i in add],
        "complete": not add,
    }


c4_extension = bracket_extension  # the name F3 introduced; same rule
_BANDED_LEGS = {"C2": "C2", "C4": "C4", "C3MAX": "C3max"}


def plan_phase_c(stage: str, root: Path, cfg: dict[str, Any], existing: list[RunSpec], *,
                 dev: bool) -> list[RunSpec]:
    """The runs one Phase C stage adds to the queue (§14 F2-F4, §15.3 U4).

    C1 and C3 (N0 = 2,000) are planned once. C2, C4 and C3MAX (C3 at N_max) start
    from the band of the finished C1 runs (the union of the C1 windows +- 2 grid
    steps); planning the same stage again after its runs have finished adds the
    next bracket-extension round, judged on that leg's own results, until the
    band is bracketed (dies below, holds above) or the grid ends.
    """
    if _PHASE_C_AWAITING_SIGNOFF and not dev:
        raise SystemExit(
            "Phase C cannot be planned yet: PREREGISTRATION.md is a FINAL DRAFT awaiting "
            "the author's sign-off (CLAUDE.md §15.3)."
        )
    if stage == "C1":
        return build_c1_queue(cfg, dev=dev)
    if stage == "C3":
        return build_c3_queue(cfg, dev=dev)

    grid = final_grid(cfg)
    if _PHASE_C_BANDS_BLOCKED_BY and not dev:  # pragma: no cover - empty since §15.1
        raise SystemExit("waiting on: " + ", ".join(_PHASE_C_BANDS_BLOCKED_BY))
    c1 = leg_results(existing, "C1")  # refuses unless every C1 run is done (F4)
    plan = c2_band(grid, c1)
    builders = {"C2": build_c2_queue, "C4": build_c4_queue, "C3MAX": build_c3max_queue}
    leg = _BANDED_LEGS[stage]
    planned = sorted({s.gain for s in existing
                      if s.leg == leg and s.mode == "excitable" and not s.scaled_gains})
    if plan["diagnostics_only"]:
        if stage == "C2":
            # §14 F2 / §15.3 U5: no window anywhere -- the 5 diagnostic values, once.
            return build_c2_queue(cfg, plan["band"], dev=dev) if not planned else []
        raise SystemExit(
            f"no seed has a C1 window, so criterion 1 fails and the {stage} band is not "
            "defined"
        )
    if not planned:
        return builders[stage](cfg, plan["band"], dev=dev)
    verdict = bracket_extension(grid, planned, leg_results(existing, leg))
    return builders[stage](cfg, verdict["add"], dev=dev)


def save_queue(root: Path, specs: list[RunSpec]) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    path = root / _QUEUE_NAME
    path.write_text(
        json.dumps({"created_utc": provenance.utc_timestamp(),
                    "runs": [asdict(s) for s in specs]}, indent=2),
        encoding="utf-8",
    )
    return path


def load_queue(root: Path) -> list[RunSpec]:
    path = root / _QUEUE_NAME
    if not path.is_file():
        raise FileNotFoundError(
            f"no queue at {path}. Run 'python -m sage.runner plan' first."
        )
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [RunSpec(**item) for item in payload["runs"]]


def read_status(folder: Path) -> dict[str, Any]:
    path = folder / _STATUS_NAME
    if not path.is_file():
        return {"state": "pending", "bins_done": 0}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"state": "unknown", "bins_done": 0}


def _write_status(folder: Path, payload: dict[str, Any]) -> None:
    temporary = folder / (_STATUS_NAME + ".partial")
    temporary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    temporary.replace(folder / _STATUS_NAME)


# --------------------------------------------------------------------------
# Building one run's substrate
# --------------------------------------------------------------------------


def _run_config(cfg: dict[str, Any], spec: RunSpec) -> dict[str, Any]:
    return config_mod.apply_overrides(
        cfg,
        {
            "points.n0": spec.n0,
            "firing.G": spec.gain,
            "firing.mode": spec.mode,
            "input.r_poke": spec.r_poke,
        },
    )


def build_substrate(cfg: dict[str, Any], spec: RunSpec, frozen: dict[str, Any] | None):
    """Geometry, interior and line table for one run, from its seed alone.

    A heterogeneous run (§6 C4) draws its region stiffness from a stream of its
    own, seeded from the run's seed, so its points, threads, chords and contacts
    are exactly those of the homogeneous run with the same seed. The frozen
    clock and delta are reused unchanged (§4.10).
    """
    rng = np.random.default_rng(spec.seed)
    stiffness = None
    if spec.heterogeneous:
        stiffness = geometry.heterogeneous_stiffness(
            cfg, np.random.default_rng(spec.seed + _STIFFNESS_SEED_OFFSET)
        )
    geom = geometry.build_geometry(cfg, rng, stiffness=stiffness)
    inter = interior.build_interior(
        geom, cfg, rng, delta=None if frozen is None else frozen.get("delta")
    )
    # B1 (dev only): calming points, the geometry stream's draw after theta_i.
    mechanisms.draw_calming(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg, frozen=frozen)
    return geom, inter, table


def reference_constants(cfg: dict[str, Any], n0: int) -> dict[str, Any]:
    """The per-N0 frozen clock, from the reference geometry (§4.10).

    Calibration seed, baseline stiffness, computed once and cached on disk so
    every run at this N0 reuses exactly the same dt, bin width, n_ref and delta.
    """
    seed = config_mod.require(cfg, "calibration.reference_seed")
    reference_cfg = config_mod.apply_overrides(cfg, {"points.n0": n0, "firing.G": 1.0})
    rng = np.random.default_rng(seed)
    geom = geometry.build_geometry(reference_cfg, rng)
    inter = interior.build_interior(geom, reference_cfg, rng)
    table = lines.build_lines(geom, inter, reference_cfg)
    return {
        "n0": n0,
        "calibration_seed": int(seed),
        "dt": float(table.dt),
        "bin_steps": int(table.bin_steps),
        "n_ref": int(table.n_ref),
        "delta": float(inter.delta),
        "delta_over_r_p": float(inter.stats["delta_over_r_p"]),
        "timing": table.stats["timing"],
    }


def _constants_path(root: Path, n0: int) -> Path:
    return root / f"reference_N{n0}.json"


def get_reference_constants(root: Path, cfg: dict[str, Any], n0: int) -> dict[str, Any]:
    path = _constants_path(root, n0)
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    constants = reference_constants(cfg, n0)
    root.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(constants, indent=2), encoding="utf-8")
    return constants


def _layout_path(root: Path, spec: RunSpec) -> Path:
    tag = "_het" if spec.heterogeneous else ""
    return root / f"layout_echo_N{spec.n0}_s{spec.seed}{tag}.npz"


def _echo_chunk(args):
    """Worker: own echoes for a chunk of points (a top-level function, for spawn)."""
    cfg, spec_dict, frozen, points = args
    spec = RunSpec(**spec_dict)
    run_cfg = _run_config(cfg, spec)
    geom, _, table = build_substrate(run_cfg, spec, frozen)
    return echo_mod.own_echo(geom, table, run_cfg, points)


def compute_layout(cfg: dict[str, Any], spec: RunSpec, frozen: dict[str, Any],
                   workers: int = 1) -> dict[str, Any]:
    """§15.2 T2, T3: every point's own echo, and the passive fade time, for one layout.

    The layout is fixed by (N0, seed, heterogeneous); G and mode do not enter.
    """
    run_cfg = _run_config(cfg, spec)
    geom, _, table = build_substrate(run_cfg, spec, frozen)
    points = np.arange(geom.n_points)
    if workers > 1:
        import multiprocessing

        chunks = np.array_split(points, workers * _ECHO_CHUNKS_PER_WORKER)
        with multiprocessing.get_context("spawn").Pool(workers) as pool:
            parts = pool.map(_echo_chunk, [(cfg, asdict(spec), frozen, c) for c in chunks])
        echo = np.concatenate(parts)
    else:
        echo = echo_mod.own_echo(geom, table, run_cfg, points)
    rng = np.random.default_rng(config_mod.require(cfg, "layout.fade_sample_seed"))
    sample = np.sort(rng.choice(geom.n_points, size=min(
        geom.n_points, config_mod.require(cfg, "layout.fade_sample_points")), replace=False))
    tail_bins = int(config_mod.require(cfg, "run.undriven_tail_bins"))
    fade = echo_mod.passive_fade_bins(geom, table, run_cfg, sample,
                                      energy_fraction=_ENERGY_PERSIST_FRACTION,
                                      max_bins=tail_bins)
    return {
        "echo": echo,
        "fade_sample": sample,
        "fade_bins": fade,
        "fast_bins": int(np.ceil(np.median(fade))),
        "echo_window_end_steps": echo_mod.echo_window_end(cfg, table.bin_steps),
        "n_ref": int(table.n_ref),
        "bin_steps": int(table.bin_steps),
    }


_ECHO_CHUNKS_PER_WORKER = 4


def get_layout(root: Path, cfg: dict[str, Any], spec: RunSpec,
               frozen: dict[str, Any], workers: int = 1) -> dict[str, Any]:
    """The cached layout tests for this run's layout, computed (and cached) if missing."""
    path = _layout_path(root, spec)
    if path.is_file():
        with np.load(path) as archive:
            return {k: (archive[k] if archive[k].ndim else archive[k].item()) for k in archive}
    layout = compute_layout(cfg, spec, frozen, workers=workers)
    root.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + f".{os.getpid()}.partial")
    with partial.open("wb") as handle:
        np.savez(handle, **layout)
    partial.replace(path)
    return layout


def _reference_fade_substrate(cfg: dict[str, Any], n0: int, frozen: dict[str, Any]):
    seed = config_mod.require(cfg, "calibration.reference_seed")
    spec = RunSpec(run_id="reference", leg="reference", n0=n0, gain=1.0, mode="excitable",
                   seed=int(seed), r_poke=0.0, bins_after_transient=1, tail_bins=0,
                   early_stop=False, dev=True)
    run_cfg = _run_config(cfg, spec)
    geom, _, table = build_substrate(run_cfg, spec, frozen)
    return run_cfg, geom, table, int(seed)


def _fade_chunk(args):
    """Worker: passive fade bins for a chunk of reference-geometry points (for spawn)."""
    cfg, n0, frozen, points = args
    run_cfg, geom, table, _ = _reference_fade_substrate(cfg, n0, frozen)
    return echo_mod.passive_fade_bins(
        geom, table, run_cfg, points, energy_fraction=_ENERGY_PERSIST_FRACTION,
        max_bins=int(config_mod.require(cfg, "run.undriven_tail_bins")))


def reference_passive_fade(cfg: dict[str, Any], n0: int, frozen: dict[str, Any],
                           workers: int = 1) -> dict[str, Any]:
    """§15.3 U2: the "dies quickly" limit, measured on the reference geometry (§4.10).

    One strike, every point passive, until the stored energy is below 1% of its
    value just after the strike (§5.4); the median over a fixed sample of points
    (IC-16), rounded up to whole bins. Frozen per N0 like dt, n_ref and the bin.
    """
    seed = int(config_mod.require(cfg, "calibration.reference_seed"))
    rng = np.random.default_rng(config_mod.require(cfg, "layout.fade_sample_seed"))
    sample = np.sort(rng.choice(n0, size=min(
        n0, config_mod.require(cfg, "layout.fade_sample_points")), replace=False))
    if workers > 1:
        import multiprocessing

        chunks = np.array_split(sample, workers)
        with multiprocessing.get_context("spawn").Pool(workers) as pool:
            fade = np.concatenate(pool.map(_fade_chunk, [(cfg, n0, frozen, c) for c in chunks]))
    else:
        fade = _fade_chunk((cfg, n0, frozen, sample))
    return {"n0": n0, "calibration_seed": int(seed), "fast_bins": int(np.ceil(np.median(fade))),
            "fade_bins_min": int(fade.min()), "fade_bins_max": int(fade.max()),
            "sample_points": int(sample.size),
            "rule": "median single-strike passive fade to 1% energy, reference geometry (§15.3 U2)"}


def get_passive_fade(root: Path, cfg: dict[str, Any], n0: int,
                     workers: int = 1) -> dict[str, Any]:
    """The frozen passive fade time for this N0, cached beside the queue."""
    path = root / f"passive_fade_N{n0}.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    value = reference_passive_fade(cfg, n0, get_reference_constants(root, cfg, n0),
                                   workers=workers)
    root.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name + f".{os.getpid()}.partial")
    partial.write_text(json.dumps(value, indent=2), encoding="utf-8")
    partial.replace(path)
    return value


def prepare_frozen(root: Path, cfg: dict[str, Any], specs: list[RunSpec]) -> None:
    """Freeze every per-N0 constant a pending run needs (the reference clock and delta,
    and the passive fade time) before any worker starts, so no two workers compute
    the same one at once."""
    sizes = sorted({s.n0 for s in specs
                    if read_status(Path(s.folder)).get("state") not in _FINISHED_STATES})
    for n0 in sizes:
        get_reference_constants(root, cfg, n0)
        fade = get_passive_fade(root, cfg, n0, workers=max_parallel(cfg))
        print(f"  frozen for N0={n0}: passive fade time {fade['fast_bins']} bins", flush=True)


def prepare_layouts(root: Path, cfg: dict[str, Any], specs: list[RunSpec], workers: int) -> None:
    """Diagnostic since §15.3 U1 (not used by Phase C): compute the own-echo layout
    tests for every layout a pending run needs."""
    needed = {}
    for spec in specs:
        if read_status(Path(spec.folder)).get("state") in _FINISHED_STATES:
            continue
        needed.setdefault((spec.n0, spec.seed, spec.heterogeneous), spec)
    for (n0, seed, het), spec in sorted(needed.items()):
        if _layout_path(root, spec).is_file():
            continue
        print(f"  layout tests (own echo, passive fade) for N0={n0}, seed {seed}"
              f"{', heterogeneous' if het else ''} ...", flush=True)
        started = time.monotonic()
        get_layout(root, cfg, spec, get_reference_constants(root, cfg, n0), workers=workers)
        print(f"    done in {(time.monotonic() - started) / _SECONDS_PER_MINUTE:.1f} min",
              flush=True)


def write_structure_report(folder: Path, cfg: dict[str, Any], geom, inter, table,
                           cache_root: Path, seed: int) -> Path:
    """§14 E9: the structural report, written into the run folder before stepping.

    The §4.4 report (degree distribution, thread lengths by provenance, widening
    and fallback counts, clustering and mean shortest path against the
    degree-preserving nulls), together with the build statistics the spec asks
    for every run: region populations (§4.2), d_nn (§4.3), the contact and
    core statistics (§4.5) and the per-class rounding-error report (§4.10).

    Reporting only. It reads the finished substrate, draws from its own fixed
    report seed (§4.4), and nothing in it reaches the simulation.

    The clustering and shortest-path comparison takes tens of seconds and depends
    only on the wiring, which is identical for every run of one seed at one N0
    (§6), so it is computed once per (N0, seed) and kept beside the queue.
    """
    cached = cache_root / f"topology_N{geom.n_points}_s{seed}.json"
    if cached.is_file():
        topology = json.loads(cached.read_text(encoding="utf-8"))
    else:
        topology = geometry.topology_report(geom, cfg)
        cache_root.mkdir(parents=True, exist_ok=True)
        partial = cache_root / (cached.name + f".{os.getpid()}.partial")
        partial.write_text(json.dumps(topology, indent=2), encoding="utf-8")
        partial.replace(cached)

    lengths = np.linalg.norm(
        geom.points[geom.threads[:, 0]] - geom.points[geom.threads[:, 1]], axis=1
    )
    by_provenance = {}
    for name, mask in (("local", ~geom.thread_long), ("long", geom.thread_long)):
        chosen = lengths[mask]
        by_provenance[name] = {
            "count": int(chosen.size),
            "quantiles": {
                f"q{int(q * _PERCENT):03d}": float(np.quantile(chosen, q))
                for q in _LENGTH_QUANTILES
            } if chosen.size else {},
            "mean": float(chosen.mean()) if chosen.size else None,
        }
    payload = {
        "written_utc": provenance.utc_timestamp(),
        "topology": topology,
        "thread_length_by_provenance": by_provenance,
        "geometry": geom.stats,
        "interior": inter.stats,
        "lines": table.stats,
    }
    path = folder / _STRUCTURE_NAME
    temporary = folder / (_STRUCTURE_NAME + ".partial")
    temporary.write_text(json.dumps(payload, indent=2, default=_jsonable), encoding="utf-8")
    temporary.replace(path)
    return path


def _jsonable(value):
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    raise TypeError(f"cannot serialise {type(value).__name__}")


_STRUCTURE_NAME = "structure_report.json"
_LENGTH_QUANTILES = (0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0)
_PERCENT = 100


# --------------------------------------------------------------------------
# Executing one run
# --------------------------------------------------------------------------


def execute_run(root: Path, cfg: dict[str, Any], spec: RunSpec, stop_flag: Path) -> dict[str, Any]:
    """Run (or resume) one run to completion, or until the stop flag appears."""
    folder = Path(spec.folder)
    folder.mkdir(parents=True, exist_ok=True)
    run_cfg = _run_config(cfg, spec)
    check_a6_allowed(run_cfg, spec)
    check_mechanisms_allowed(run_cfg, spec)
    frozen = get_reference_constants(root, cfg, spec.n0)

    geom, inter, table = build_substrate(run_cfg, spec, frozen)
    scaled = tuple(spec.scaled_gains)
    if scaled and spec.early_stop:
        raise ValueError("a scaled linear run is never stopped early (§13 D3b, §14 F1)")
    engine = sim.build_sim(geom, table, run_cfg, poke_seed=spec.seed + _POKE_SEED_OFFSET,
                           scaled_gains=scaled)
    columns = _SCALED_EVENT_COLUMNS if scaled else _EVENT_COLUMNS
    if not (folder / _STRUCTURE_NAME).is_file():
        write_structure_report(folder, run_cfg, geom, inter, table, root, spec.seed)
    if not (folder / "geometry_preview.npz").is_file():
        # Presentation only: a subsample for the dashboard picture (13.1).
        dashboard_mod.save_geometry_preview(folder, geom, rng_seed=spec.seed)

    transient_bins = spec.bins_after_transient // _TRANSIENT_DIVISOR
    driven_bins = spec.bins_after_transient + transient_bins
    total_bins = driven_bins + spec.tail_bins

    series = _load_series(folder, total_bins, len(geom.region_names), len(scaled))
    status = read_status(folder)

    # The snapshot is the single source of truth for where a run is. The status
    # file is for people and the dashboard; it may lag the snapshot, never lead it.
    snapshot_path = folder / _SNAPSHOT_NAME
    events_path = folder / _EVENTS_NAME
    driven_limit = driven_bins
    stopped_early = False
    events_rows = 0
    bins_done = 0
    if snapshot_path.is_file():
        header = snapshot.load_snapshot(snapshot_path, engine)
        meta = header["meta"]
        bins_done = int(meta["bins_done"])
        events_rows = int(meta["events_rows"])
        driven_limit = int(meta["driven_limit"])
        total_bins = int(meta["total_bins"])
        stopped_early = bool(meta["stopped_early"])
        if meta.get("early_stop_reason"):
            status["early_stop_reason"] = meta["early_stop_reason"]
    # Drop any events written after the last snapshot: they belong to bins that
    # are about to be re-run, and keeping them would record those bins twice.
    _truncate_events(events_path, events_rows, columns)

    capacity = geom.n_points * _EVENT_CAPACITY_FACTOR * max(1, len(scaled))
    events = (
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int64),
        np.zeros(capacity, dtype=np.int8),
    )
    if scaled:
        events = events + (np.zeros(capacity, dtype=np.int32),)
    interval = config_mod.require(cfg, "run.snapshot_interval_minutes") * _SECONDS_PER_MINUTE
    transient_fraction = config_mod.require(cfg, "measure.transient_fraction")
    direct_blocks = config_mod.require(cfg, "measure.direct_ci_blocks")
    stop_after = config_mod.require(cfg, "run.early_stop_after_bins")
    stop_below = config_mod.require(cfg, "run.early_stop_below")
    saturation_bins = config_mod.require(cfg, "run.early_stop_saturation_bins")
    saturation_level = (
        config_mod.require(cfg, "measure.saturation_fraction_of_ceiling")
        * table.bin_steps / (engine.n_ref + 1)
    )

    started = time.monotonic()
    elapsed_before = float(status.get("elapsed_s", 0.0)) if bins_done else 0.0
    events_file = events_path.open("ab")

    def checkpoint() -> None:
        """Events, then series, then snapshot, then status (§13 D1).

        In that order, a crash at any point leaves the snapshot describing a state
        whose events and series are already on disk; anything written beyond it is
        simply recomputed on resume.
        """
        events_file.flush()
        os.fsync(events_file.fileno())
        _save_series(folder, series, bins_done)
        snapshot.save_snapshot(snapshot_path, engine, {
            "bins_done": bins_done,
            "events_rows": events_rows,
            "driven_limit": driven_limit,
            "total_bins": total_bins,
            "stopped_early": stopped_early,
            "early_stop_reason": status.get("early_stop_reason", ""),
        })
        _write_status(folder, {
            **status,
            "state": "running",
            "bins_done": bins_done,
            "total_bins": total_bins,
            "driven_limit": driven_limit,
            "stopped_early": stopped_early,
            "elapsed_s": elapsed_before + time.monotonic() - started,
            "updated_utc": provenance.utc_timestamp(),
        })

    try:
        while bins_done < total_bins:
            if stop_flag.exists():
                break
            chunk_started = time.monotonic()
            chunk_end = min(total_bins, bins_done + _BINS_PER_CHUNK)
            while bins_done < chunk_end:
                if bins_done >= driven_limit:
                    engine.lam_step = 0.0  # pokes stop; the undriven tail begins (§6)
                n_events, blocked = engine.advance(table.bin_steps, events)
                _record_bin(series, bins_done, geom, engine, events, n_events, blocked)
                if n_events:
                    _append_events(events_file, events, n_events)
                    events_rows += n_events
                bins_done += 1
                # §13 D1: never more than the snapshot interval between snapshots,
                # however slow a bin is at large N0.
                if time.monotonic() - chunk_started >= interval:
                    break

            if (
                spec.early_stop
                and not stopped_early
                and bins_done >= transient_bins + stop_after
                and bins_done < driven_limit
            ):
                verdict = _early_stop_check(
                    series["activity"][:bins_done], series["poked"][:bins_done],
                    transient_fraction, direct_blocks, stop_below,
                    saturation_bins, saturation_level, geom.n_points,
                )
                if verdict is not None:
                    stopped_early = True
                    driven_limit = bins_done
                    total_bins = bins_done + spec.tail_bins
                    status["early_stop_reason"] = verdict

            checkpoint()
    finally:
        events_file.close()

    complete = bins_done >= total_bins
    if complete:
        try:
            finalise_run(root, cfg, spec)
        except Exception as exc:  # noqa: BLE001 - a failed measurement must not lose the run
            _write_status(folder, {**status, "state": "measure_failed", "error": str(exc),
                                   "bins_done": bins_done})
            raise

    final = {
        **status,
        "state": "done" if complete else "stopped",
        "bins_done": bins_done,
        "total_bins": total_bins,
        "driven_limit": driven_limit,
        "stopped_early": stopped_early,
        "elapsed_s": elapsed_before + time.monotonic() - started,
        "updated_utc": provenance.utc_timestamp(),
    }
    _write_status(folder, final)
    return final


_POKE_SEED_OFFSET = 1_000_003  # keeps the poke stream distinct from the geometry stream
_SURROGATE_SEED_OFFSET = 2_000_003  # the §5.3 shuffles: a stream of their own per run
_STIFFNESS_SEED_OFFSET = 3_000_017  # the §6 C4 stiffness draw: a stream of its own per seed
_POWER_SEED_OFFSET = 4_000_037  # the §14 F5 power check's synthetic samples (IC-13)
_QUIET_RUN_BINS = 10  # §5.4: firing has stopped after this many empty bins
_ENERGY_PERSIST_FRACTION = 0.01  # §5.4
_ENERGY_BASELINE_BINS = 1000  # §5.4: mean over the last driven bins
_SLOW_DRIVE_MAX_R_POKE = 1.0  # avalanche statistics are for slow-drive runs only (§5.2)
# §14 E6 (P4): say so wherever energy is reported.
_ENERGY_NOTE = (
    "stored energy is computed on the collapsed stub representation (§13 D2): a tail "
    "and its free end are one line that is charged the whole round-trip loss on the "
    "outward write"
)


def finalise_run(root: Path, cfg: dict[str, Any], spec: RunSpec) -> dict[str, Any]:
    """Measure a finished run, then export it for the viewer (§5, §8).

    Runs after the stepping is done, never during it. Export runs after
    measurement so that viz_data.json can carry the run's m-hat (§8).
    """
    folder = Path(spec.folder)
    with np.load(folder / _SERIES_NAME) as archive:
        activity = archive["activity"]
        energy = archive["energy"]
        poked = archive["poked"]
        per_region = archive["per_region"]

    status = read_status(folder)
    driven = int(status.get("driven_limit", len(activity)))
    stopped_early = bool(status.get("stopped_early", False))

    frozen = get_reference_constants(root, cfg, spec.n0)
    run_cfg = _run_config(cfg, spec)
    # Rebuilt from the seed: the §15.1 P3 pacemaker report needs each point's own
    # threshold, and the viewer export needs the geometry.
    geom, _, table = build_substrate(run_cfg, spec, frozen)
    fast_bins = int(get_passive_fade(root, cfg, spec.n0)["fast_bins"])  # §15.3 U2
    if spec.scaled_gains:
        return _finalise_scaled(folder, cfg, spec, activity, energy, poked, per_region,
                                driven, stopped_early, int(frozen["bin_steps"]),
                                int(frozen["n_ref"]), geom.point_theta, fast_bins)

    result = _measure(cfg, spec, spec.run_id, spec.gain, activity, energy, poked,
                      per_region, driven, stopped_early, _rounding_summary(folder),
                      read_events(folder), int(frozen["bin_steps"]), int(frozen["n_ref"]),
                      geom.point_theta, fast_bins)
    (folder / "measurement.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

    # ---- export, after measurement (§8) ----
    payload = export_mod.build_viz_data(
        geom, table,
        events=read_events(folder),
        bin_steps=table.bin_steps,
        max_points=config_mod.require(cfg, "export.max_points"),
        max_threads=config_mod.require(cfg, "export.max_threads"),
        max_frames=config_mod.require(cfg, "export.max_frames"),
        m_hat=result["branching_ratio"],
        m_direct=result["m_direct"],
        run_label=spec.run_id,
        seed=spec.seed,
    )
    export_mod.write_viz_data(folder, payload)
    return result


def _rounding_summary(folder: Path) -> dict[str, Any] | None:
    """§14.2 (OQ-54) and OQ-59: the rounding shares, for the run's summary.

    The §13 D4 tail-class and internal-class warnings are accepted as warnings,
    not failures, and each class's share is repeated in every
    ``measurement.json`` so it stays visible. Read from the structural report
    written before the run was stepped.
    """
    path = Path(folder) / _STRUCTURE_NAME
    if not path.is_file():
        return None
    rounding = json.loads(path.read_text(encoding="utf-8"))["lines"]["rounding_error"]
    summary: dict[str, Any] = {}
    for cls in (lines.CLASS_TAIL, lines.CLASS_INTERNAL):
        name = lines.PIECE_CLASSES[cls]
        entry = rounding.get(name)
        if entry is None:
            continue
        summary[name] = {
            "share_of_pieces_over_threshold": entry["fraction_over_threshold"],
            "warning_limit": entry["limit"],
            "warning_fires": bool(entry["fraction_over_threshold"] > entry["limit"]),
        }
    summary["note"] = _ROUNDING_NOTE
    return summary


_ROUNDING_NOTE = (
    "share of pieces in each class whose delay rounds by more than the §13 D4 "
    "threshold; a warning, not a failure (§14.2, OQ-54; OQ-59)"
)


def _surrogate_summary(cfg, spec: RunSpec, events: np.ndarray, bin_steps: int, driven: int,
                       slow_drive: bool) -> dict[str, Any] | None:
    """§5.3: 20 circular-shift surrogates of the driven part of one run.

    Each point's event train is shifted circularly by its own random offset
    within the driven bins, which keeps every point's event count and destroys
    the timing between points. m-hat is reported for each surrogate; on
    slow-drive runs the avalanche sizes are refitted and put through the §14 F5
    pass test, which is what criterion 5 counts ("at most 1 of 20").
    """
    n_surrogates = config_mod.require(cfg, "measure.surrogates")
    if n_surrogates == 0 or driven == 0:
        return None
    bins = events[:, 1] // bin_steps
    inside = bins < driven
    seed = spec.seed + _SURROGATE_SEED_OFFSET
    series = measure.circular_shift_surrogates(
        events[inside, 0], bins[inside], driven, spec.n0, n_surrogates, seed
    )
    m_values: list[float | None] = []
    passes: list[bool] = []
    for surrogate in series:
        try:
            ratio = measure.branching_ratio(
                surrogate,
                transient_fraction=config_mod.require(cfg, "measure.transient_fraction"),
                max_lag_bins=config_mod.require(cfg, "measure.mr_max_lag_bins"),
                bootstrap_trials=config_mod.require(cfg, "measure.mr_bootstrap_trials"),
                bootstrap=config_mod.require(cfg, "measure.mr_bootstrap_samples"),
                seed=spec.seed,
            )
            m_values.append(float(ratio.m) if ratio.converged else None)
        except measure.MeasureError:
            m_values.append(None)
        if slow_drive:
            sizes, _ = measure.avalanches(surrogate)
            passes.append(bool(
                measure.fit_avalanche_sizes(sizes).get("passes_criterion_5_test", False)
            ))
    usable = [m for m in m_values if m is not None]
    summary: dict[str, Any] = {
        "n_surrogates": int(n_surrogates),
        "seed": int(seed),
        "method": "each point's event train circularly shifted by its own offset (§5.3)",
        "m_hat": m_values,
        "m_hat_mean": float(np.mean(usable)) if usable else None,
    }
    if slow_drive:
        summary["passing_the_criterion_5_test"] = int(sum(passes))
        summary["at_most_one_passes"] = bool(sum(passes) <= 1)
    return summary


def _measure(cfg, spec: RunSpec, run_id: str, gain: float, activity, energy, poked,
             per_region, driven: int, stopped_early: bool,
             rounding: dict[str, Any] | None, events: np.ndarray,
             bin_steps: int, n_ref: int, point_theta: np.ndarray | None,
             fast_bins: int | None = None) -> dict[str, Any]:
    """Everything §5 (as amended by §15 D2, D3) asks of one run's series and event log.

    Primary: ``m_direct`` (§15 D2). Also: m-hat with its validity check, the
    flag when the two differ by more than ``measure.m_disagreement_flag``,
    ``saturation`` against the real ceiling and whether the firing is
    ``self_sustaining`` in the undriven tail (§15 D3), and on slow-drive runs the
    §14 F5 power check (§15 D6).
    """
    transient_fraction = config_mod.require(cfg, "measure.transient_fraction")
    result: dict[str, Any] = {
        "run_id": run_id,
        "G": float(gain),
        "mode": spec.mode,
        "reportable": bool(spec.reportable and not spec.dev),
        "stopped_early": stopped_early,
        "bins_total": int(len(activity)),
        "bins_driven": driven,
        "events_total": int(activity.sum()),
        "events_poked": int(poked.sum()),
        "mean_firing_fraction": float(
            activity[:driven].mean() / spec.n0 if driven else 0.0
        ),
    }

    try:
        m_hat = measure.branching_ratio(
            activity[:driven],
            transient_fraction=transient_fraction,
            max_lag_bins=config_mod.require(cfg, "measure.mr_max_lag_bins"),
            bootstrap_trials=config_mod.require(cfg, "measure.mr_bootstrap_trials"),
            bootstrap=config_mod.require(cfg, "measure.mr_bootstrap_samples"),
            seed=spec.seed,
            validity_z=config_mod.require(cfg, "measure.mr_validity_z"),
        ).as_dict()
    except measure.MeasureError as exc:
        m_hat = {"error": str(exc)}
    result["branching_ratio"] = m_hat

    direct = measure.direct_branching_ratio(
        activity[:driven], poked[:driven], transient_fraction=transient_fraction,
        blocks=config_mod.require(cfg, "measure.direct_ci_blocks"),
    )
    result["m_direct"] = direct
    result["m_comparison"] = _m_comparison(cfg, direct, m_hat)
    result["saturation"] = measure.saturation(
        result["mean_firing_fraction"], bin_steps, n_ref,
        config_mod.require(cfg, "measure.saturation_fraction_of_ceiling"),
    )

    tail = activity[driven:]
    if tail.size:
        baseline = float(
            energy[max(0, driven - _ENERGY_BASELINE_BINS):driven].mean()
        ) if driven else 0.0
        result["undriven_tail"] = {
            "bins": int(tail.size),
            "firing_persistence_bins": measure.firing_persistence(tail, _QUIET_RUN_BINS),
            "energy_persistence_bins": measure.energy_persistence(
                energy[driven:], baseline, _ENERGY_PERSIST_FRACTION
            ),
            "driven_energy_mean": baseline,
            "energy_note": _ENERGY_NOTE,
        }
        persistence = result["undriven_tail"]["firing_persistence_bins"]
        # Raw: no run of 10 empty bins anywhere in the tail. Reported only since
        # §15.1 P2; firing_persistence returns the tail length exactly then.
        result["undriven_tail"]["raw_firing_never_stops"] = bool(persistence >= tail.size)
        event_bins = events[:, 1] // bin_steps
        in_tail = event_bins >= driven
        quiet = measure.network_quiet(
            events[in_tail, 0], event_bins[in_tail] - driven, int(tail.size), spec.n0,
            window=config_mod.require(cfg, "measure.network_quiet_bins"),
            max_fraction=config_mod.require(cfg, "measure.network_quiet_fraction"),
        )
        result["undriven_tail"]["network_quiet"] = quiet
        # §15.1 P2: criterion 3 and D4 read "self-sustaining" at network level.
        result["undriven_tail"]["self_sustaining"] = quiet["self_sustaining"]
        result["undriven_tail"]["network_quiet_onset_bins"] = quiet["onset_bins"]
        result["undriven_tail"]["self_sustaining_rule"] = quiet["rule"]
        if fast_bins is not None:
            # §15.3 U1, U2: all of the run's activity counts; nothing is removed.
            result["undriven_tail"]["fast_bins"] = int(fast_bins)
            result["undriven_tail"]["class"] = measure.classify_tail(quiet["onset_bins"],
                                                                     int(fast_bins))
            result["undriven_tail"]["class_rule"] = (
                "§15.3 U2: dies = first network-quiet stretch (all points) begins within the "
                "passive fade time; holds = no network-quiet stretch in the whole tail; "
                "slow_fade = in between"
            )
        result["pacemakers"] = _pacemaker_summary(
            cfg, spec, activity, poked, events, event_bins, driven, int(tail.size),
            point_theta, transient_fraction,
        )

    slow_drive = spec.r_poke <= _SLOW_DRIVE_MAX_R_POKE
    if slow_drive:
        sizes, durations = measure.avalanches(activity[:driven])
        result["avalanches"] = measure.fit_avalanche_sizes(sizes)
        result["avalanches"]["n_durations"] = int(durations.size)
        result["avalanche_durations"] = measure.fit_avalanche_durations(durations)
        # §15 D6: the §14 F5 power check, on every slow-drive run (a superset of the
        # window runs and their two neighbours, which criterion 5 needs).
        result["criterion_5_power"] = measure.criterion_5_power(
            sizes,
            n_synthetic=config_mod.require(cfg, "measure.criterion5_power_samples"),
            power_min=config_mod.require(cfg, "measure.criterion5_power_min"),
            seed=spec.seed + _POWER_SEED_OFFSET,
        )

    result["surrogates"] = _surrogate_summary(cfg, spec, events, bin_steps, driven, slow_drive)
    result["per_region_events"] = per_region.sum(axis=0).astype(int).tolist()
    result["rounding"] = rounding
    return result


def _pacemaker_summary(cfg, spec: RunSpec, activity, poked, events, event_bins, driven: int,
                       tail_bins: int, point_theta, transient_fraction: float) -> dict[str, Any]:
    """§15.1 P3: pacemaker points, reported in every run, never hidden.

    A pacemaker fires at least ``measure.pacemaker_min_tail_rate`` (0.1) times per
    tail bin (§15.3 U1; 100 in a 1,000-bin tail before). Descriptive only. Reported: how many, their thresholds, the share of
    driven-phase events they produce (over all driven bins, and over the
    driven bins after the transient that m_direct uses), and m_direct
    recomputed without any of their events. Diagnostic only; never a criterion.
    """
    minimum = int(np.ceil(config_mod.require(cfg, "measure.pacemaker_min_tail_rate") * tail_bins))
    in_tail = event_bins >= driven
    ids = measure.pacemakers(events[in_tail, 0], spec.n0, minimum)
    driven_events = event_bins < driven
    mine = np.isin(events[:, 0], ids) & driven_events
    start = int(round(transient_fraction * driven))
    after = event_bins >= start
    total_driven = int(driven_events.sum())
    total_after = int((driven_events & after).sum())
    their_activity = np.bincount(event_bins[mine], minlength=driven)[:driven]
    their_pokes = np.bincount(event_bins[mine & (events[:, 2] == 1)], minlength=driven)[:driven]
    without = measure.direct_branching_ratio(
        activity[:driven] - their_activity, poked[:driven] - their_pokes,
        transient_fraction=transient_fraction,
        blocks=config_mod.require(cfg, "measure.direct_ci_blocks"),
    )
    return {
        "rule": f"a point firing at least {minimum} times in the {tail_bins}-bin undriven "
                "tail, i.e. at least 0.1 per tail bin (§15.3 U1); descriptive only",
        "count": int(ids.size),
        "points": ids.astype(int).tolist(),
        "thresholds": (None if point_theta is None
                       else [round(float(point_theta[i]), _THETA_DECIMALS) for i in ids]),
        "tail_events_each": np.bincount(events[in_tail, 0], minlength=spec.n0)[ids]
                            .astype(int).tolist(),
        "share_of_driven_events": (int(mine.sum()) / total_driven) if total_driven else None,
        "share_of_driven_events_after_transient": (
            int((mine & after).sum()) / total_after) if total_after else None,
        "m_direct_without_pacemakers": without,
    }


_THETA_DECIMALS = 4


def _layout_tail(cfg, spec: RunSpec, gain: float, events, event_bins, driven: int,
                 tail_bins: int, point_theta, layout, observed: set, driven_events: int):
    """§15.2 T1-T3 (draft): the undriven tail without the layout's lone pacemakers.

    Lone pacemakers at this G come from the layout's own-echo test (T2). Their
    events are left out; the rest of the tail is tested for network-quiet
    stretches (§15.1 P2 numbers) and classified as dies / slow_fade / holds
    against the passive fade time (T3). The lone set is also compared with the
    pacemakers observed in this run's tail (P3): hits, misses, false alarms.
    """
    theta = float(config_mod.require(cfg, "firing.theta"))
    lone = echo_mod.lone_pacemakers(layout["echo"], point_theta, gain, theta)
    lone_set = set(lone.tolist())
    keep = (event_bins >= driven) & ~np.isin(events[:, 0], lone)
    quiet = measure.network_quiet(
        events[keep, 0], event_bins[keep] - driven, tail_bins, spec.n0,
        window=config_mod.require(cfg, "measure.network_quiet_bins"),
        max_fraction=config_mod.require(cfg, "measure.network_quiet_fraction"),
    )
    fast = int(layout["fast_bins"])
    in_driven = (event_bins < driven) & np.isin(events[:, 0], lone)
    return {
        "lone_pacemakers": int(lone.size),
        "lone_pacemaker_points": lone.astype(int).tolist(),
        "lone_share_of_driven_events": (int(in_driven.sum()) / driven_events
                                        if driven_events else None),
        "vs_observed_pacemakers": {
            "observed": len(observed),
            "hits": len(lone_set & observed),
            "misses": len(observed - lone_set),
            "false_alarms": len(lone_set - observed),
        },
        "network_quiet": quiet,
        "quiet_onset_bins": quiet["onset_bins"],
        "fast_bins": fast,
        "class": measure.classify_tail(quiet["onset_bins"], fast),
        "rule": "draft §15.2 T3: non-lone-pacemaker activity; dies = network-quiet by the "
                "passive fade time; holds = never network-quiet in the tail; slow_fade = "
                "quiet only later",
    }


def _m_comparison(cfg, direct: dict[str, Any], m_hat: dict[str, Any]) -> dict[str, Any]:
    """§15 D2: flag a run where m_direct and m-hat differ by more than the limit."""
    limit = float(config_mod.require(cfg, "measure.m_disagreement_flag"))
    out: dict[str, Any] = {"limit": limit}
    if direct.get("m") is None or "m" not in m_hat or not m_hat.get("converged", False):
        out.update({"difference": None, "flagged": None,
                    "note": "one of the two estimates is not available"})
        return out
    difference = float(direct["m"]) - float(m_hat["m"])
    out.update({
        "difference": difference,
        "flagged": bool(abs(difference) > limit),
        "m_hat_valid": m_hat.get("diagnostics", {}).get("validity", {}).get("valid"),
        "rule": "|m_direct - m-hat| > limit is flagged in every report (§15 D2)",
    })
    return out


def scaled_folder(folder: Path, gain: float) -> Path:
    """Where a scaled run keeps the outputs for one G (§14 F1b)."""
    return Path(folder) / _SCALED_DIR / f"G{gain:g}"


def _finalise_scaled(folder: Path, cfg, spec: RunSpec, activity, energy, poked, per_region,
                     driven: int, stopped_early: bool, bin_steps: int,
                     n_ref: int, point_theta: np.ndarray | None,
                     fast_bins: int | None = None) -> dict[str, Any]:
    """§14 F1(b): one folder per G, in the format of a direct linear run at that G.

    Each holds ``series.npz`` (activity, poked, blocked, energy, per_region),
    ``events.i64`` (point, step, poked) and ``measurement.json``. Stored energy
    is G^2 times the G = 1 value. No viewer export is made per G.
    """
    raw = _read_event_rows(folder / _EVENTS_NAME, _SCALED_EVENT_COLUMNS)
    rounding = _rounding_summary(folder)
    index: dict[str, Any] = {
        "run_id": spec.run_id,
        "scaled_from": "one linear run at G = 1 (CLAUDE.md §14 F1)",
        "gains": [float(g) for g in spec.scaled_gains],
        "folders": {},
    }
    for g_index, gain in enumerate(spec.scaled_gains):
        target = scaled_folder(folder, gain)
        target.mkdir(parents=True, exist_ok=True)
        own_activity = activity[:, g_index]
        own_energy = energy * (gain * gain)
        own_regions = per_region[:, g_index, :]
        with (target / _SERIES_NAME).open("wb") as handle:
            np.savez(handle, activity=own_activity, poked=poked,
                     blocked=np.zeros_like(poked), energy=own_energy,
                     per_region=own_regions)
        own_events = raw[raw[:, _EVENT_COLUMNS] == g_index][:, :_EVENT_COLUMNS]
        (target / _EVENTS_NAME).write_bytes(np.ascontiguousarray(own_events).tobytes())

        run_id = f"{spec.run_id}_G{gain:g}"
        result = _measure(cfg, spec, run_id, gain, own_activity, own_energy, poked,
                          own_regions, driven, stopped_early, rounding, own_events,
                          bin_steps, n_ref, point_theta, fast_bins)
        result["scaled_from"] = spec.run_id
        (target / "measurement.json").write_text(json.dumps(result, indent=2),
                                                 encoding="utf-8")
        index["folders"][f"{gain:g}"] = str(target.relative_to(folder))

    (folder / "measurement.json").write_text(json.dumps(index, indent=2), encoding="utf-8")
    return index


_SCALED_DIR = "scaled"


def _record_bin(series, index, geom, engine, events, n_events, blocked):
    poked_flags = events[2][:n_events]
    series["blocked"][index] = blocked
    series["energy"][index] = engine.energy()
    if len(events) == _SCALED_EVENT_COLUMNS:
        # §14 F1 scaled run: one column per G. A poke is one event for every G,
        # so pokes are counted once, from the first G.
        n_gains = series["activity"].shape[1]
        gain_index = events[_EVENT_COLUMNS][:n_events]
        series["activity"][index] = np.bincount(gain_index, minlength=n_gains)
        series["poked"][index] = int(np.sum((poked_flags == 1) & (gain_index == 0)))
        if n_events:
            n_regions = series["per_region"].shape[2]
            regions = geom.region_id[events[0][:n_events]]
            flat = np.bincount(gain_index * n_regions + regions,
                               minlength=n_gains * n_regions)
            series["per_region"][index] = flat.reshape(n_gains, n_regions)
        return
    series["activity"][index] = n_events
    series["poked"][index] = int(np.sum(poked_flags == 1)) if n_events else 0
    if n_events:
        regions = geom.region_id[events[0][:n_events]]
        counts = np.bincount(regions, minlength=series["per_region"].shape[1])
        series["per_region"][index] = counts


def _new_series(total_bins: int, n_regions: int, n_gains: int = 0) -> dict[str, np.ndarray]:
    """Empty recording arrays. A scaled run (``n_gains`` > 0) has a G axis."""
    by_gain = (n_gains,) if n_gains else ()
    return {
        "activity": np.zeros((total_bins,) + by_gain, dtype=np.int64),
        "poked": np.zeros(total_bins, dtype=np.int64),
        "blocked": np.zeros(total_bins, dtype=np.int64),
        "energy": np.zeros(total_bins, dtype=np.float64),
        "per_region": np.zeros((total_bins,) + by_gain + (n_regions,), dtype=np.int64),
    }


def _load_series(folder: Path, total_bins: int, n_regions: int,
                 n_gains: int = 0) -> dict[str, np.ndarray]:
    path = folder / _SERIES_NAME
    fresh = _new_series(total_bins, n_regions, n_gains)
    if not path.is_file():
        return fresh
    with np.load(path) as archive:
        for name, array in fresh.items():
            if name in archive:
                saved = archive[name]
                take = min(saved.shape[0], array.shape[0])
                array[:take] = saved[:take]
    return fresh


def _save_series(folder: Path, series: dict[str, np.ndarray], bins_done: int) -> None:
    # np.savez appends .npz unless it is handed an open file, which would defeat
    # the write-then-move that makes an interrupted save safe.
    temporary = folder / (_SERIES_NAME + ".partial")
    with temporary.open("wb") as handle:
        np.savez(handle, **{k: v[:bins_done] for k, v in series.items()})
    temporary.replace(folder / _SERIES_NAME)


def _truncate_events(path: Path, rows: int, columns: int = _EVENT_COLUMNS) -> None:
    """Cut the event log back to exactly ``rows`` events."""
    size = rows * columns * np.dtype(np.int64).itemsize
    if not path.is_file():
        path.touch()
        return
    if path.stat().st_size != size:
        with path.open("r+b") as handle:
            handle.truncate(size)


def _append_events(handle, events, n_events: int) -> None:
    block = np.empty((n_events, len(events)), dtype=np.int64)
    for column, values in enumerate(events):
        block[:, column] = values[:n_events]
    handle.write(block.tobytes())


def _read_event_rows(path: Path, columns: int) -> np.ndarray:
    if not path.is_file() or path.stat().st_size == 0:
        return np.zeros((0, columns), dtype=np.int64)
    return np.fromfile(path, dtype=np.int64).reshape(-1, columns)


def read_events(folder: Path) -> np.ndarray:
    """The event log of a direct run, or of one G of a scaled run: (point, step, poked)."""
    return _read_event_rows(Path(folder) / _EVENTS_NAME, _EVENT_COLUMNS)


def _early_stop_check(activity, poked, transient_fraction, blocks, below,
                      saturation_bins, saturation_level, n_points):
    """§13 D3b as restated by §15.2 T6 (C1 and C4 only).

    Stop driving only if the mean firing fraction over the last
    ``saturation_bins`` (2,000) bins exceeds ``saturation_level`` (0.8 x the
    ceiling, as §15.1 N4), or if the m_direct interval lies entirely below
    ``below`` (0.5 since T6). The caller checks only after the transient plus
    2,000 bins. A stopped run still runs its undriven tail.
    """
    activity = np.asarray(activity)
    recent = activity[-saturation_bins:]
    if recent.size and recent.mean() / n_points > saturation_level:
        return (f"mean firing fraction over the last {recent.size} bins above "
                f"0.8 x the ceiling at bin {activity.size}")
    result = measure.direct_branching_ratio(
        activity, poked, transient_fraction=transient_fraction, blocks=blocks)
    if result.get("ci_high") is not None and result["ci_high"] < below:
        return f"m_direct interval entirely below {below} at bin {activity.size}"
    return None


# --------------------------------------------------------------------------
# Supervisor
# --------------------------------------------------------------------------


def max_parallel(cfg: dict[str, Any]) -> int:
    """§13 D1: min(cap, physical cores - 1)."""
    cap = config_mod.require(cfg, "run.max_parallel_cap")
    physical = _physical_cores()
    return max(1, min(cap, physical - 1))


def _physical_cores() -> int:
    try:
        import psutil  # type: ignore

        return int(psutil.cpu_count(logical=False) or 1)
    except ImportError:
        pass
    logical = os.cpu_count() or 1
    return max(1, logical // _HYPERTHREAD_ASSUMPTION)


_HYPERTHREAD_ASSUMPTION = 2


def _check_reportable_code_version(root: Path, specs: list[RunSpec]) -> None:
    """§1 rule 6: reportable runs refuse to start without a clean commit.

    Checked at ``plan`` time by :func:`runfolder.create`, and checked again here,
    because the tree can change between planning and starting. A reportable run
    must also start from the *same* commit its folder recorded, or the git hash in
    that folder would describe code that did not produce the numbers.
    """
    reportable = [s for s in specs if not s.dev and read_status(Path(s.folder)).get("state")
                  not in ("done", "failed")]
    if not reportable:
        return
    git = provenance.git_info(Path(__file__).resolve().parent.parent)
    if not git["complete"]:
        raise SystemExit(
            "refusing to start reportable runs: " + "; ".join(git["notes"])
            + ". Commit (or discard) the changes first (CLAUDE.md §1 rule 6)."
        )
    for spec in reportable:
        recorded = runfolder.read_provenance(spec.folder)["git"]["commit"]
        if recorded != git["commit"]:
            raise SystemExit(
                f"refusing to start {spec.run_id}: its folder was planned at commit "
                f"{recorded[:_SHORT_HASH]} but the code is now at {git['commit'][:_SHORT_HASH]}. Re-plan "
                f"the queue so every run records the code that actually produced it."
            )


def supervise(root: Path, cfg: dict[str, Any], specs: list[RunSpec], config_path: Path) -> int:
    """Start or resume the queue.

    Stopping: Ctrl+C in this window, or create a file called ``STOP`` in the runs
    folder from anywhere else. Either way no new run is launched, every running
    worker snapshots at its next chunk boundary and exits, and nothing finished is
    lost. Workers ignore Ctrl+C themselves -- on Windows it reaches every process in
    the console -- so the only way they stop is cleanly, via the flag.
    """
    _check_reportable_code_version(root, specs)
    prepare_frozen(root, cfg, specs)

    stop_flag = root / _STOP_NAME
    if stop_flag.exists():
        stop_flag.unlink()

    workers: dict[str, subprocess.Popen] = {}
    limit = max_parallel(cfg)
    print(f"Sage run queue: {len(specs)} runs, up to {limit} at a time.", flush=True)
    print("Press Ctrl+C at any time; runs snapshot and stop cleanly.\n", flush=True)

    last_dashboard = 0.0
    dashboard_every = config_mod.require(cfg, "dashboard.regenerate_seconds")
    stopping = False
    folder_of = {s.run_id: Path(s.folder) for s in specs}

    def begin_stop(reason: str) -> None:
        nonlocal stopping
        if stopping:
            return
        stopping = True
        print(f"\nStopping ({reason}). Waiting for each run to snapshot and exit...",
              flush=True)
        stop_flag.write_text(provenance.utc_timestamp(), encoding="utf-8")

    try:
        while True:
            try:
                if not stopping and stop_flag.exists():
                    begin_stop("STOP file found")

                if not stopping:
                    pending = [
                        s for s in specs
                        if read_status(folder_of[s.run_id]).get("state")
                        not in _FINISHED_STATES
                        and s.run_id not in workers
                    ]
                    if not workers and not pending:
                        break
                    while pending and len(workers) < limit:
                        spec = pending.pop(0)
                        # Worker output goes to its own log, so this window shows only
                        # the queue's own lines.
                        log = (folder_of[spec.run_id] / _WORKER_LOG).open("ab")
                        workers[spec.run_id] = subprocess.Popen(
                            [sys.executable, "-m", "sage.runner", "run",
                             "--root", str(root), "--config", str(config_path),
                             "--id", spec.run_id],
                            cwd=str(Path(__file__).resolve().parent.parent),
                            stdout=log, stderr=subprocess.STDOUT,
                        )
                        log.close()
                        print(f"  started {spec.run_id}", flush=True)
                elif not workers:
                    break

                time.sleep(_POLL_SECONDS)
                for run_id, process in list(workers.items()):
                    code = process.poll()
                    if code is None:
                        continue
                    workers.pop(run_id)
                    status = read_status(folder_of[run_id])
                    if code != 0 and status.get("state") != "done":
                        # A crashed worker is recorded and left alone, not relaunched
                        # in a loop. Its snapshot is intact; fixing the cause and
                        # clearing the state lets it resume.
                        _write_status(folder_of[run_id], {
                            **status, "state": "failed", "exit_code": code,
                            "updated_utc": provenance.utc_timestamp(),
                        })
                        status = read_status(folder_of[run_id])
                    print(f"  {run_id}: {status.get('state')}", flush=True)

                now = time.monotonic()
                if now - last_dashboard >= dashboard_every:
                    dashboard_mod.write_dashboard(root, cfg, specs)
                    last_dashboard = now
            except KeyboardInterrupt:
                begin_stop("Ctrl+C")
                # keep looping: wait for the workers to snapshot and exit
        if stopping:
            for process in workers.values():
                try:
                    process.wait(timeout=_STOP_TIMEOUT_SECONDS)
                except subprocess.TimeoutExpired:
                    process.terminate()
            print("Stopped. Nothing finished was lost; run 'start' again to resume.",
                  flush=True)
    finally:
        if stop_flag.exists():
            stop_flag.unlink()
        dashboard_mod.write_dashboard(root, cfg, specs)

    print_status(root, cfg, specs)
    return 0


_FINISHED_STATES = ("done", "failed")
_SHORT_HASH = 12  # characters of a commit hash shown in messages
_STOP_TIMEOUT_SECONDS = 600


def queue_progress(specs: list[RunSpec]) -> dict[str, Any]:
    """Runs done, runs left, and hours remaining from the measured rate so far."""
    done = stopped = running = failed = 0
    bins_done = bins_total = 0
    elapsed = 0.0
    early = 0
    current = None
    for spec in specs:
        status = read_status(Path(spec.folder))
        state = status.get("state", "pending")
        bins = int(status.get("bins_done", 0))
        total = int(status.get("total_bins", spec.total_bins))
        bins_done += bins
        bins_total += total
        elapsed += float(status.get("elapsed_s", 0.0))
        if status.get("stopped_early"):
            early += 1
        if state == "done":
            done += 1
        elif state == "running":
            running += 1
            current = {
                "run_id": spec.run_id,
                "bins_done": bins,
                "total_bins": total,
                "fraction": bins / total if total else 0.0,
                "folder": spec.folder,
            }
        elif state == "stopped":
            stopped += 1
        elif state == "failed":
            failed += 1

    rate = bins_done / elapsed if elapsed > 0 else 0.0
    remaining = max(0, bins_total - bins_done)
    return {
        "runs_total": len(specs),
        "runs_done": done,
        "runs_running": running,
        "runs_stopped": stopped,
        "runs_failed": failed,
        "runs_left": len(specs) - done,
        "runs_stopped_early": early,
        "bins_done": bins_done,
        "bins_total": bins_total,
        "elapsed_hours": elapsed / _SECONDS_PER_HOUR,
        "bins_per_second": rate,
        "hours_remaining": (remaining / rate / _SECONDS_PER_HOUR) if rate > 0 else None,
        "current": current,
    }


def print_status(root: Path, cfg: dict[str, Any], specs: list[RunSpec]) -> None:
    p = queue_progress(specs)
    print()
    print(f"  runs done       : {p['runs_done']} of {p['runs_total']}")
    print(f"  runs left       : {p['runs_left']}")
    if p["runs_failed"]:
        print(f"  FAILED          : {p['runs_failed']} (see status.json in the run folder)")
    if p["runs_stopped_early"]:
        print(f"  stopped early   : {p['runs_stopped_early']} (§13 D3b)")
    print(f"  bins done       : {p['bins_done']:,} of {p['bins_total']:,}")
    print(f"  time spent      : {p['elapsed_hours']:.2f} hours")
    if p["hours_remaining"] is None:
        print("  time remaining  : not known yet (no run has finished a chunk)")
    else:
        print(f"  time remaining  : about {p['hours_remaining']:.2f} hours")
    if p["current"]:
        c = p["current"]
        print(f"  running now     : {c['run_id']} ({c['fraction']:.0%})")
    print(f"\n  dashboard       : {root / dashboard_mod.DASHBOARD_NAME}")


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def _run_seeds(spec: RunSpec) -> dict[str, int]:
    """Every seed a run draws from, for its ``seeds.json`` (§1 rule 6)."""
    seeds = {
        "geometry": spec.seed,
        "pokes": spec.seed + _POKE_SEED_OFFSET,
        "surrogates": spec.seed + _SURROGATE_SEED_OFFSET,
    }
    if spec.heterogeneous:
        seeds["stiffness"] = spec.seed + _STIFFNESS_SEED_OFFSET
    if spec.r_poke <= _SLOW_DRIVE_MAX_R_POKE:
        seeds["criterion_5_power"] = spec.seed + _POWER_SEED_OFFSET
    return seeds


def _prepare_folders(root: Path, cfg: dict[str, Any], specs: list[RunSpec],
                     config_path: Path) -> None:
    for spec in specs:
        if spec.folder and Path(spec.folder).is_dir():
            continue
        run_cfg = _run_config(cfg, spec)
        folder = runfolder.create(
            root, spec.run_id, run_cfg,
            _run_seeds(spec),
            source_config_path=config_path,
            overrides={"points.n0": spec.n0, "firing.G": spec.gain,
                       "firing.mode": spec.mode, "input.r_poke": spec.r_poke},
            dev=spec.dev,
        )
        spec.folder = str(folder)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sage run queue (§13 D1)")
    parser.add_argument("command", choices=["start", "status", "plan", "run"])
    parser.add_argument("--root", default="runs")
    parser.add_argument("--config", default="configs/baseline.toml")
    parser.add_argument("--phase", default="A", help="which queue to build (plan only)")
    parser.add_argument("--dev", action="store_true",
                        help="development run: not reportable, no clean-commit check")
    parser.add_argument("--id", default=None, help="internal: the run a worker owns")
    args = parser.parse_args(argv)

    root = Path(args.root)
    config_path = Path(args.config)
    cfg = config_mod.load(config_path)
    config_mod.validate(cfg)

    if args.command == "plan":
        phase = args.phase.upper()
        if phase == "SMOKE":
            specs = build_smoke_queue(cfg)
        elif phase == "A":
            if _PILOT_BLOCKED_BY and not args.dev:
                raise SystemExit(
                    "the Phase A pilot cannot be planned yet. CLAUDE.md §14 changes the "
                    "substrate (E1, E2) and the linear-mode rule (F1a) for the pilot too, and "
                    "neither can be implemented until these questions are answered: "
                    + ", ".join(_PILOT_BLOCKED_BY)
                    + " (OPEN_QUESTIONS.md §8a). A pilot run now would be on rules that "
                    "have been replaced."
                )
            specs = build_pilot_queue(cfg, dev=args.dev)
        elif phase in ("A2A", "A2B", "A2C"):
            existing = load_queue(root) if (root / _QUEUE_NAME).is_file() else []
            specs = plan_pilot_a2(phase, root, cfg, existing, dev=args.dev)
        elif phase in PHASE_C_STAGES:
            existing = load_queue(root) if (root / _QUEUE_NAME).is_file() else []
            specs = plan_phase_c(phase, root, cfg, existing, dev=args.dev)
        else:
            final_grid(cfg)  # refuses, naming the final grid, if Phase B has not fixed it
            raise SystemExit(
                "Phase C is planned in stages: " + ", ".join(PHASE_C_STAGES)
                + ". C1 first; C2 and C4 only once every C1 run has finished (§14 F4)."
            )
        # Planning only ever adds. A run already in the queue keeps its folder and
        # everything in it, so planning a phase twice cannot start it over.
        existing = load_queue(root) if (root / _QUEUE_NAME).is_file() else []
        known = {spec.run_id for spec in existing}
        new = [spec for spec in specs if spec.run_id not in known]
        _prepare_folders(root, cfg, new, config_path)
        save_queue(root, existing + new)
        print(f"planned {len(new)} new runs into {root / _QUEUE_NAME} "
              f"({len(existing)} were already there)")
        return 0

    specs = load_queue(root)

    if args.command == "status":
        print_status(root, cfg, specs)
        return 0

    if args.command == "run":
        # A worker never reacts to Ctrl+C itself: on Windows the console delivers it
        # to every process, and a worker killed mid-write is exactly what the stop
        # flag exists to prevent. The supervisor turns Ctrl+C into the flag.
        signal.signal(signal.SIGINT, signal.SIG_IGN)
        # Package warnings are diagnostics for developers, not output (§1 rule 3).
        warnings.filterwarnings("ignore")
        spec = next(s for s in specs if s.run_id == args.id)
        execute_run(root, cfg, spec, root / _STOP_NAME)
        return 0

    return supervise(root, cfg, specs, config_path)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
