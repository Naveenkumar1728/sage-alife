"""The Stage 1 criteria evaluator (PREREGISTRATION.md §3, §4; CLAUDE.md §15.4 S3).

    python -m sage.criteria --root runs/phaseC

Reads the finished Phase C runs of one queue and applies criteria 1-6 exactly
as the pre-registration states them, **per criterion and per seed**, then
combines them into PASS / FAIL / INCONCLUSIVE / INVALID. It writes
``verdict.json`` and a plain-English ``VERDICT.md`` beside the queue.

It applies the rules; it never changes them. Every number it uses comes from the
runs' own measurements (the tail class, the saturation flag, the avalanche pass
test, the power check, the surrogates), which the run queue computed under the
frozen pre-registration.

Per seed, each criterion is one of: **holds**, **fails**, **not_evaluable**
(with the reason) or, for criteria 5 and 6, **underpowered**. Across the three
seeds (§3): all hold -> holds; all fail -> fails; some hold and some fail ->
**seeds disagree**; otherwise underpowered or not evaluable.

The overall verdict (§4) when several rows of the decision table apply at once is
set by ``VERDICT_PRECEDENCE``: INVALID before FAIL before INCONCLUSIVE before PASS.
This order was confirmed by the author on 20 Oct 2026 (OQ-72, CLAUDE.md §15.5) and is
written into PREREGISTRATION.md §4.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

__all__ = [
    "HOLDS", "FAILS", "NOT_EVALUABLE", "UNDERPOWERED", "SEEDS_DISAGREE",
    "Status", "window", "window_on_band", "criterion_1", "criterion_2", "criterion_3",
    "criterion_4", "criterion_5", "criterion_6", "combine_seeds", "overall", "evaluate",
    "load_results", "write_verdict", "main",
]

HOLDS = "holds"
FAILS = "fails"
NOT_EVALUABLE = "not_evaluable"
UNDERPOWERED = "underpowered"
SEEDS_DISAGREE = "seeds_disagree"

PASS, FAIL, INCONCLUSIVE, INVALID = "PASS", "FAIL", "INCONCLUSIVE", "INVALID"
# OQ-72 (confirmed 20 Oct 2026, §15.5; PREREGISTRATION.md §4): where several rows of
# the decision table apply, a broken control (INVALID) outranks everything; then a
# criterion that fails for all seeds (FAIL) outranks anything inconclusive.
VERDICT_PRECEDENCE = (INVALID, FAIL, INCONCLUSIVE, PASS)

N0_SMALL = 2000  # C3 (§2.4)
N0_MAIN = 5000  # C1, C2, C4 (§13 D3c)
N0_MAX = 10000  # C3 at N_max (§15.3 U4); main() checks it against run.n_max
MAX_SURROGATES_PASSING = 1  # criterion 5: at most 1 of 20 surrogates per window run


@dataclass
class Status:
    status: str
    reason: str = ""
    detail: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {"status": self.status, "reason": self.reason, "detail": self.detail}


# --------------------------------------------------------------------------
# One run's classes
# --------------------------------------------------------------------------

def _slow(r):
    return r["tail_class"] == "slow_fade" and not r["saturated"]


def _dies(r):
    return r["tail_class"] == "dies" and not r["saturated"]


def _holds_or_saturated(r):
    return r["tail_class"] == "holds" or bool(r["saturated"])


# --------------------------------------------------------------------------
# The window (criterion 1's definition)
# --------------------------------------------------------------------------

def window(grid: list[float], by_gain: dict[float, dict]) -> tuple[Status, list[float]]:
    """§2.5, criterion 1: the slow-fade, unsaturated grid G, one contiguous range."""
    missing = [g for g in grid if g not in by_gain]
    if missing:
        return Status(NOT_EVALUABLE, f"runs missing at G = {missing}"), []
    inside = [i for i, g in enumerate(grid) if _slow(by_gain[g])]
    if not inside:
        return Status(FAILS, "no grid G whose tail fades slowly"), []
    if inside != list(range(inside[0], inside[-1] + 1)):
        return Status(FAILS, "the slow-fade grid G are not one contiguous range: "
                      f"{[grid[i] for i in inside]}"), []
    values = [grid[i] for i in inside]
    early = [g for g in values if by_gain[g].get("early_stopped")]
    if early:
        return Status(NOT_EVALUABLE, f"early-stopped run(s) inside the window at G = {early}; "
                      "repeat without early stopping (§4)"), values
    return Status(HOLDS, f"window {values}", {"window": values}), values


def window_on_band(grid: list[float], by_gain: dict[float, dict]) -> tuple[Status, list[float]]:
    """The window at N_max, where only a band of the grid is run (§2.4; OQ-72 (d), §15.5).

    The band must be contiguous on the grid and bracketed (its lowest G dies, its
    highest holds or is saturated); the window is then criterion 1's definition
    applied to the band's G values.
    """
    present = sorted(g for g in by_gain if g in grid)
    if not present:
        return Status(NOT_EVALUABLE, "no N_max runs"), []
    idx = [grid.index(g) for g in present]
    if idx != list(range(idx[0], idx[-1] + 1)):
        return Status(NOT_EVALUABLE, f"the N_max band has gaps: {present}"), []
    if not (_dies(by_gain[present[0]]) and _holds_or_saturated(by_gain[present[-1]])):
        return Status(NOT_EVALUABLE, "the N_max band is not bracketed (lowest must die, "
                      "highest must hold or be saturated)"), []
    return window(present, by_gain)


# --------------------------------------------------------------------------
# Criteria, per seed
# --------------------------------------------------------------------------

def criterion_1(grid, c1):
    return window(grid, c1)


def criterion_2(grid, c1, win_status, win):
    """Every grid G below the window dies, and the lowest grid G dies."""
    if win_status.status != HOLDS:
        return Status(NOT_EVALUABLE, "no window (criterion 1)")
    below = [g for g in grid if g < win[0]]
    if not below:
        return Status(FAILS, f"the window starts at the lowest grid G ({grid[0]}), which "
                      "must die")
    bad = [g for g in below if not _dies(c1[g])]
    if bad:
        return Status(FAILS, f"below the window, G = {bad} do not die",
                      {g: c1[g]["tail_class"] for g in bad})
    return Status(HOLDS, f"all {len(below)} grid G below the window die, the lowest included")


def criterion_3(grid, c1, win_status, win):
    """Every grid G above the window holds or is saturated."""
    if win_status.status != HOLDS:
        return Status(NOT_EVALUABLE, "no window (criterion 1)")
    above = [g for g in grid if g > win[-1]]
    bad = [g for g in above if not _holds_or_saturated(c1[g])]
    if bad:
        return Status(FAILS, f"above the window, G = {bad} neither hold nor are saturated",
                      {g: c1[g]["tail_class"] for g in bad})
    return Status(HOLDS, f"all {len(above)} grid G above the window hold or are saturated")


def _centre(values):
    return (values[0] + values[-1]) / 2


def criterion_4(grid, c3_small, c1, c3_max):
    """§15.2 T4: windows at 2,000, 5,000 and N_max; the centre's shift per doubling shrinks."""
    sizes = {}
    for name, (status, values) in (
        (N0_SMALL, window(grid, c3_small) if c3_small is not None else
         (Status(NOT_EVALUABLE, "no N0 = 2,000 runs"), [])),
        (N0_MAIN, window(grid, c1)),
        (N0_MAX, window_on_band(grid, c3_max) if c3_max else
         (Status(NOT_EVALUABLE, "no N_max runs"), [])),
    ):
        sizes[name] = (status, values)
    failed = [n for n, (s, _) in sizes.items() if s.status == FAILS]
    if failed:
        return Status(FAILS, f"no window at N0 = {failed}",
                      {str(n): s.reason for n, (s, _) in sizes.items()})
    unknown = [n for n, (s, _) in sizes.items() if s.status != HOLDS]
    if unknown:
        return Status(NOT_EVALUABLE, f"window not evaluable at N0 = {unknown}",
                      {str(n): s.reason for n, (s, _) in sizes.items()})
    c = {n: _centre(v) for n, (_, v) in sizes.items()}
    early = abs(c[N0_MAIN] - c[N0_SMALL]) / math.log2(N0_MAIN / N0_SMALL)
    late = abs(c[N0_MAX] - c[N0_MAIN]) / math.log2(N0_MAX / N0_MAIN)
    detail = {"centres": {str(n): v for n, v in c.items()},
              "shift_per_doubling_2000_5000": early, "shift_per_doubling_5000_nmax": late}
    if late < early:
        return Status(HOLDS, f"shift per doubling {late:.4f} (5,000→N_max) < {early:.4f} "
                      "(2,000→5,000)", detail)
    return Status(FAILS, f"shift per doubling {late:.4f} (5,000→N_max) is not smaller than "
                  f"{early:.4f} (2,000→5,000)", detail)


def criterion_5(grid, win_status, win, c2):
    """§14 F5: pass test at every window G, not at the two neighbours; <= 1 of 20 surrogates;
    any needed run underpowered -> UNDERPOWERED."""
    if win_status.status != HOLDS:
        return Status(NOT_EVALUABLE, "no window (criterion 1)")
    lo, hi = grid.index(win[0]), grid.index(win[-1])
    if lo == 0 or hi == len(grid) - 1:
        return Status(NOT_EVALUABLE, "the window touches the end of the grid; a neighbour is "
                      "missing")
    below, above = grid[lo - 1], grid[hi + 1]
    needed = win + [below, above]
    missing = [g for g in needed if g not in c2]
    if missing:
        return Status(NOT_EVALUABLE, f"C2 runs missing at G = {missing}")
    c5 = {g: c2[g].get("c5") or {} for g in needed}
    unfitted = [g for g in needed if not c5[g].get("fitted")]
    if unfitted:
        return Status(NOT_EVALUABLE, f"avalanche fit not possible at G = {unfitted}")
    unknown_power = [g for g in needed if c5[g].get("underpowered") is None]
    if unknown_power:
        return Status(NOT_EVALUABLE, f"power check not computed at G = {unknown_power}")
    weak = [g for g in needed if c5[g]["underpowered"]]
    if weak:
        return Status(UNDERPOWERED, f"UNDERPOWERED at G = {weak} (power < 0.80)")
    failing = [g for g in win if not c5[g].get("passes")]
    if failing:
        return Status(FAILS, f"the pass test does not hold inside the window at G = {failing}")
    neighbours = [g for g in (below, above) if c5[g].get("passes")]
    if neighbours:
        return Status(FAILS, f"the pass test also holds at the neighbour(s) G = {neighbours}")
    surrogates = {g: c5[g].get("surrogates_passing") for g in win}
    if any(v is None for v in surrogates.values()):
        return Status(NOT_EVALUABLE, "surrogate results missing")
    too_many = [g for g, v in surrogates.items() if v > MAX_SURROGATES_PASSING]
    if too_many:
        return Status(FAILS, f"more than 1 of 20 surrogates pass at G = {too_many}",
                      {"surrogates_passing": surrogates})
    return Status(HOLDS, "pass test inside the window only; surrogates at most 1 of 20",
                  {"surrogates_passing": surrogates})


def criterion_6(grid, c1_linear, c2_linear):
    """§14 F6: linear must not satisfy 1, 2, 3 and 5 together. Here **fails** means the
    control passed them all (INVALID); underpowered means the control's criterion 5 is
    UNDERPOWERED while it satisfies 1-3 (INCONCLUSIVE)."""
    w_status, w = criterion_1(grid, c1_linear)
    if w_status.status == FAILS:
        return Status(HOLDS, f"linear has no window ({w_status.reason})")
    if w_status.status != HOLDS:
        return Status(NOT_EVALUABLE, f"linear criterion 1: {w_status.reason}")
    for name, status in (("2", criterion_2(grid, c1_linear, w_status, w)),
                         ("3", criterion_3(grid, c1_linear, w_status, w))):
        if status.status == FAILS:
            return Status(HOLDS, f"linear fails criterion {name} ({status.reason})")
        if status.status != HOLDS:
            return Status(NOT_EVALUABLE, f"linear criterion {name}: {status.reason}")
    c5 = criterion_5(grid, w_status, w, c2_linear)
    if c5.status == FAILS:
        return Status(HOLDS, f"linear fails criterion 5 ({c5.reason})")
    if c5.status == UNDERPOWERED:
        return Status(UNDERPOWERED, "linear satisfies 1-3 and its criterion 5 is UNDERPOWERED")
    if c5.status != HOLDS:
        return Status(NOT_EVALUABLE, f"linear criterion 5: {c5.reason}")
    return Status(FAILS, "linear satisfies criteria 1, 2, 3 and 5 together: the measurement "
                  "is broken")


# --------------------------------------------------------------------------
# Combining
# --------------------------------------------------------------------------

def combine_seeds(statuses: list[Status]) -> str:
    kinds = [s.status for s in statuses]
    if kinds and all(k == HOLDS for k in kinds):
        return HOLDS
    if kinds and all(k == FAILS for k in kinds):
        return FAILS
    if HOLDS in kinds and FAILS in kinds:
        return SEEDS_DISAGREE
    if UNDERPOWERED in kinds:
        return UNDERPOWERED
    return NOT_EVALUABLE


def overall(summary: dict[str, str]) -> tuple[str, list[str]]:
    """§4 decision table, with ``VERDICT_PRECEDENCE`` where several rows apply (OQ-72, §15.5)."""
    reasons = []
    if summary["6"] == FAILS:
        return INVALID, ["linear mode satisfies criteria 1, 2, 3 and 5 for every seed"]
    failed = [k for k in ("1", "2", "3", "4", "5") if summary[k] == FAILS]
    if failed:
        return FAIL, [f"criterion {k} fails for every seed" for k in failed]
    if all(summary[k] == HOLDS for k in ("1", "2", "3", "4", "5", "6")):
        return PASS, ["criteria 1-6 hold for every seed"]
    for k in ("1", "2", "3", "4", "5", "6"):
        if summary[k] == SEEDS_DISAGREE:
            reasons.append(f"criterion {k}: the seeds disagree")
        elif summary[k] == UNDERPOWERED:
            reasons.append(f"criterion {k}: UNDERPOWERED")
        elif summary[k] == NOT_EVALUABLE:
            reasons.append(f"criterion {k}: cannot be evaluated")
    return INCONCLUSIVE, reasons


def evaluate(grid: list[float], results: dict[str, dict[int, dict[float, dict]]],
             seeds: tuple[int, ...]) -> dict[str, Any]:
    """Apply criteria 1-6 to ``results[leg][seed][G]`` (legs C1, C1_linear, C2, C2_linear,
    C3_2000, C3max) for each seed, then combine."""
    per_seed: dict[int, dict[str, Status]] = {}
    for seed in seeds:
        def leg(name):
            return results.get(name, {}).get(seed)

        c1 = leg("C1") or {}
        w_status, w = criterion_1(grid, c1)
        crit = {"1": w_status}
        crit["2"] = criterion_2(grid, c1, w_status, w)
        crit["3"] = criterion_3(grid, c1, w_status, w)
        crit["4"] = criterion_4(grid, leg("C3_2000"), c1, leg("C3max"))
        crit["5"] = criterion_5(grid, w_status, w, leg("C2") or {})
        crit["6"] = criterion_6(grid, leg("C1_linear") or {}, leg("C2_linear") or {})
        per_seed[seed] = crit
    summary = {k: combine_seeds([per_seed[s][k] for s in seeds]) for k in "123456"}
    verdict, reasons = overall(summary)
    return {
        "verdict": verdict,
        "reasons": reasons,
        "summary": summary,
        "per_seed": {str(s): {k: v.as_dict() for k, v in c.items()} for s, c in per_seed.items()},
        "grid": grid,
        "seeds": list(seeds),
        "precedence": list(VERDICT_PRECEDENCE),
        "note": "the avalanche test cannot tell a power law from a lognormal (§14 F5)",
    }


# --------------------------------------------------------------------------
# Reading a queue
# --------------------------------------------------------------------------

def _record(measured: dict) -> dict:
    tail = measured.get("undriven_tail", {})
    aval = measured.get("avalanches") or {}
    power = measured.get("criterion_5_power") or {}
    sur = measured.get("surrogates") or {}
    return {
        "tail_class": tail.get("class"),
        "saturated": bool(measured.get("saturation", {}).get("saturated", False)),
        "early_stopped": bool(measured.get("stopped_early", False)),
        "c5": {
            "fitted": bool(aval.get("fitted", False)),
            "passes": aval.get("passes_criterion_5_test"),
            "underpowered": power.get("underpowered") if power.get("computed") else None,
            "surrogates_passing": sur.get("passing_the_criterion_5_test"),
        },
    }


_LEGS = {("C1", "excitable"): "C1", ("C1", "linear"): "C1_linear",
         ("C2", "excitable"): "C2", ("C2", "linear"): "C2_linear",
         ("C3", "excitable"): "C3_2000", ("C3max", "excitable"): "C3max",
         ("C4", "excitable"): "C4"}


def load_results(root: Path) -> tuple[dict, list[str]]:
    """``results[leg][seed][G]`` from a queue's finished runs; and the unfinished run ids."""
    from . import runner

    results: dict[str, dict[int, dict[float, dict]]] = {}
    unfinished = []
    for spec in runner.load_queue(root):
        folder = Path(spec.folder)
        if runner.read_status(folder).get("state") != "done":
            unfinished.append(spec.run_id)
            continue
        leg = _LEGS.get((spec.leg, spec.mode))
        if leg is None:
            continue
        if spec.scaled_gains:
            for gain in spec.scaled_gains:
                measured = json.loads((runner.scaled_folder(folder, gain) / "measurement.json")
                                      .read_text(encoding="utf-8"))
                results.setdefault(leg, {}).setdefault(spec.seed, {})[float(gain)] = \
                    _record(measured)
        else:
            measured = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))
            results.setdefault(leg, {}).setdefault(spec.seed, {})[float(spec.gain)] = \
                _record(measured)
    return results, unfinished


_WORDS = {HOLDS: "holds", FAILS: "fails", NOT_EVALUABLE: "cannot be evaluated",
          UNDERPOWERED: "UNDERPOWERED", SEEDS_DISAGREE: "seeds disagree"}
_NAMES = {"1": "Window", "2": "Below the window: dies", "3": "Above the window: holds",
          "4": "Size (2,000 / 5,000 / 10,000)", "5": "Avalanches (slow drive)",
          "6": "Control (linear mode must fail)"}


def write_verdict(root: Path, result: dict[str, Any], unfinished: list[str]) -> tuple[Path, Path]:
    root = Path(root)
    (root / "verdict.json").write_text(json.dumps({**result, "unfinished_runs": unfinished},
                                                  indent=2), encoding="utf-8")
    lines = [
        "# Stage 1 verdict",
        "",
        f"## **{result['verdict']}**",
        "",
        *[f"- {r}" for r in result["reasons"]],
        "",
        "Applied exactly as `PREREGISTRATION.md` §3 and §4 state, per seed, from the finished "
        "Phase C runs. Criterion 6 \"fails\" means the linear control satisfied criteria 1, 2, 3 "
        "and 5 — that makes the result INVALID.",
        "",
        "| Criterion | " + " | ".join(f"seed {s}" for s in result["seeds"]) + " | all seeds |",
        "|---|" + "---|" * (len(result["seeds"]) + 1),
    ]
    for k in "123456":
        cells = [_WORDS[result["per_seed"][str(s)][k]["status"]] for s in result["seeds"]]
        lines.append(f"| {k}. {_NAMES[k]} | " + " | ".join(cells)
                     + f" | **{_WORDS[result['summary'][k]]}** |")
    lines += ["", "## Reasons, per seed", ""]
    for s in result["seeds"]:
        lines.append(f"**Seed {s}**")
        for k in "123456":
            st = result["per_seed"][str(s)][k]
            lines.append(f"- {k}. {_WORDS[st['status']]} — {st['reason']}")
        lines.append("")
    if unfinished:
        lines += [f"**{len(unfinished)} run(s) were not finished** (first: {unfinished[0]}); "
                  "criteria that need them cannot be evaluated.", ""]
    lines += [
        "The avalanche test cannot tell a power law from a lognormal (§14 F5).",
        "",
        "A PASS shows only that this substrate has a narrow edge between activity dying out and "
        "sustaining itself. It shows nothing about meaning, cognition or consciousness.",
    ]
    md = root / "VERDICT.md"
    md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return root / "verdict.json", md


def main(argv: list[str] | None = None) -> int:
    from . import config as config_mod

    parser = argparse.ArgumentParser(description="Evaluate the Stage 1 criteria for a queue")
    parser.add_argument("--root", required=True)
    parser.add_argument("--config", default="configs/baseline.toml")
    args = parser.parse_args(argv)
    cfg = config_mod.load(args.config)
    grid = [float(g) for g in config_mod.require(cfg, "run.final_grid")]
    from .runner import _PHASE_C_SEEDS

    if config_mod.require(cfg, "run.n_max") != N0_MAX:
        raise SystemExit("run.n_max differs from the pre-registered N_max (10,000)")
    results, unfinished = load_results(Path(args.root))
    result = evaluate(grid, results, tuple(_PHASE_C_SEEDS))
    paths = write_verdict(Path(args.root), result, unfinished)
    print(f"{result['verdict']}: written {paths[0]} and {paths[1]}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
