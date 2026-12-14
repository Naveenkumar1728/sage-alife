"""Exploratory queue of 10 October 2026: the fine scan and the F1(d) validation run.

    python scripts/explore_fine_scan.py --root runs/explore_2026-10-10
    python -m sage.runner start --root runs/explore_2026-10-10

Exploratory: none of these runs counts toward §7.

* **Fine scan** (design session, 10 Oct 2026): N0 = 2,000, the pilot's geometry
  (seed 0, on the frozen reference clock), ``excitable`` only, G from 1.775 to
  1.975 in steps of 0.025, the pilot's length plus the undriven tail.
* **F1(d)** (CLAUDE.md §14): one ``linear`` run at G = 1 on the same seed, carrying
  the pilot's 23 G values by exact scaling, to be compared with the pilot's 23
  direct ``linear`` runs.

It keeps its own root so that the pilot's queue and folders are never touched.
The frozen per-N0 constants are copied from the pilot's root, so both use exactly
the same clock and delta.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config, runner  # noqa: E402

FINE_START, FINE_STOP, FINE_STEP = 1.775, 1.975, 0.025
PILOT_ROOT = REPO / "runs"
N0 = 2000
SEED = 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", required=True)
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()

    root = Path(args.root)
    if (root / "queue.json").is_file():
        raise SystemExit(f"{root} already holds a queue; this script will not overwrite it")
    cfg = config.load(args.config)
    config.validate(cfg)

    bins = config.require(cfg, "run.pilot_bins_after_transient")
    tail = config.require(cfg, "run.undriven_tail_bins")
    r_poke = float(config.require(cfg, "input.r_poke"))
    pilot = runner.build_pilot_queue(cfg, dev=False)
    pilot_gains = sorted({s.gain for s in pilot})

    fine = np.round(np.arange(FINE_START, FINE_STOP + FINE_STEP / 2, FINE_STEP), 4)
    specs = [
        runner.RunSpec(
            run_id=f"fine_excitable_G{gain:g}_s{SEED}", leg="explore", n0=N0,
            gain=float(gain), mode="excitable", seed=SEED, r_poke=r_poke,
            bins_after_transient=int(bins), tail_bins=int(tail),
            early_stop=False, dev=False, reportable=False,
        )
        for gain in fine
    ]
    specs.append(
        runner.RunSpec(
            run_id=f"f1d_linear_scaled_s{SEED}", leg="explore", n0=N0, gain=1.0,
            mode="linear", seed=SEED, r_poke=r_poke,
            bins_after_transient=int(bins), tail_bins=int(tail),
            early_stop=False, dev=False, reportable=False,
            scaled_gains=[float(g) for g in pilot_gains],
        )
    )

    root.mkdir(parents=True, exist_ok=True)
    reference = PILOT_ROOT / f"reference_N{N0}.json"
    if not reference.is_file():
        raise SystemExit(f"{reference} not found; the pilot's frozen constants are needed")
    shutil.copyfile(reference, root / reference.name)
    topology = PILOT_ROOT / f"topology_N{N0}_s{SEED}.json"  # a cache of the §4.4 report
    if topology.is_file():
        shutil.copyfile(topology, root / topology.name)

    runner._prepare_folders(root, cfg, specs, Path(args.config))
    runner.save_queue(root, specs)
    print(f"planned {len(specs)} runs into {root / 'queue.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
