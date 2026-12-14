"""Fine scan of 16 October 2026 (CLAUDE.md §15.1 P5). Exploratory; never counts toward §7.

    python scripts/run_finescan_2026_10_16.py --root runs/finescan_2026-10-16

(a) N0 = 2,000, seed 0, excitable: G 1.50 to 2.00 in steps of 0.025 (21 runs).
(b) N0 = 5,000, seed 0, excitable: G 1.30 to 1.90 in steps of 0.05 (13 runs).
Every run: the pilot's length (5,000 bins after the transient) plus the
1,000-bin undriven tail, r_poke = 20.

The first call plans the queue in its own root (so the pilot's and Pilot A2's
folders are never touched), copying the frozen per-N0 constants and the
structural-report caches from Pilot A2, so every run uses exactly the same clock
and delta. Then it starts the queue (``python -m sage.runner start``). Ctrl+C
stops safely; running the same command again resumes. The N0 = 5,000 runs are
queued first because they take longest.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config, runner  # noqa: E402

A2_ROOT = REPO / "runs" / "pilotA2_2026-10-14"
SEED = 0
SCANS = (  # (N0, first G, last G, step) -- §15.1 P5
    (5000, 1.30, 1.90, 0.05),
    (2000, 1.50, 2.00, 0.025),
)


def planned_specs(cfg) -> list[runner.RunSpec]:
    bins = int(config.require(cfg, "run.pilot_bins_after_transient"))
    tail = runner._PILOT_TAIL_BINS  # as the scan ran (1,000 bins); Phase C uses 2,000
    r_poke = float(config.require(cfg, "input.r_poke"))
    specs = []
    for n0, first, last, step in SCANS:
        for gain in np.round(np.arange(first, last + step / 2, step), 4):
            specs.append(runner.RunSpec(
                run_id=f"fine1016_excitable_N{n0}_G{gain:g}_s{SEED}", leg=f"P5_N{n0}",
                n0=n0, gain=float(gain), mode="excitable", seed=SEED, r_poke=r_poke,
                bins_after_transient=bins, tail_bins=tail, early_stop=False, dev=False,
                reportable=False,  # exploratory, never counts (§15.1 P5)
            ))
    return specs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", required=True)
    parser.add_argument("--config", default="configs/baseline.toml")
    args = parser.parse_args()
    root = Path(args.root)
    cfg = config.load(REPO / args.config)
    config.validate(cfg)

    if not (root / "queue.json").is_file():
        root.mkdir(parents=True, exist_ok=True)
        for n0 in (2000, 5000):
            for name in (f"reference_N{n0}.json", f"topology_N{n0}_s{SEED}.json"):
                source = A2_ROOT / name
                if not source.is_file():
                    raise SystemExit(f"{source} not found; Pilot A2's frozen constants are needed")
                shutil.copyfile(source, root / name)
        specs = planned_specs(cfg)
        runner._prepare_folders(root, cfg, specs, Path(args.config))
        runner.save_queue(root, specs)
        print(f"planned {len(specs)} runs into {root / 'queue.json'}", flush=True)
    return subprocess.call([sys.executable, "-m", "sage.runner", "start", "--root", str(root),
                            "--config", args.config], cwd=str(REPO))


if __name__ == "__main__":
    raise SystemExit(main())
