"""Pilot A2 (CLAUDE.md §15 D5): plan and run its three stages, one after another.

    python scripts/run_pilot_a2.py --root runs/pilotA2_2026-10-14

Exploratory: no run here counts toward §7.

(a) N0 = 2,000, seed 0, excitable, G 0.5 to 4.0 step 0.25, pilot length plus
    the undriven tail; linear mode by one §14 F1 scaled run.
(b) Then the fine scan, chosen from (a)'s results: multiples of 0.025 strictly
    between the highest G with m_direct < 0.9 and the lowest saturated or
    self-sustaining G (at most 12 runs; else a coarser multiple of 0.025).
(c) Then N0 = 5,000, seed 0, excitable, 5 G values in steps of 0.025 centred on
    the N0 = 2,000 crossing.

Each stage is planned with ``python -m sage.runner plan --phase A2A|A2B|A2C``
and run with ``python -m sage.runner start``, exactly as the author would type
them, so Ctrl+C is as safe as ever: the stage stops cleanly, and running this
script again picks up where it left off (planning only ever adds runs).

The frozen per-N0 constants are computed once, before any worker starts, so that
no two workers ever write them at the same moment.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config, runner  # noqa: E402

STAGES = ("A2A", "A2B", "A2C")


def _runner(*args: str) -> int:
    return subprocess.call([sys.executable, "-m", "sage.runner", *args], cwd=str(REPO))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", required=True)
    parser.add_argument("--config", default="configs/baseline.toml")
    args = parser.parse_args()
    root = Path(args.root)
    cfg = config.load(REPO / args.config)
    config.validate(cfg)

    for n0 in (runner._A2_N0, runner._A2_N0_LARGE):
        constants = runner.get_reference_constants(root, cfg, n0)
        print(f"frozen constants N0={n0}: dt={constants['dt']:.6g}, bin={constants['bin_steps']}"
              f" steps, n_ref={constants['n_ref']}, delta/r_p={constants['delta_over_r_p']:.6g}",
              flush=True)

    for stage in STAGES:
        print(f"\n=== Pilot A2, stage {stage[-1].lower()} ===", flush=True)
        if _runner("plan", "--phase", stage, "--root", str(root), "--config", args.config):
            print(f"planning stage {stage} failed; stopping", flush=True)
            return 1
        _runner("start", "--root", str(root), "--config", args.config)
        unfinished = [s.run_id for s in runner.load_queue(root)
                      if runner.read_status(Path(s.folder)).get("state") != "done"]
        if unfinished:
            print(f"{len(unfinished)} run(s) not finished (first: {unfinished[0]}); stopping. "
                  "Run this script again to resume.", flush=True)
            return 1
    print("\nPilot A2 finished.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
