"""Measure and cache the §15.3 U2 passive fade time of one N0's reference geometry.

    python scripts/freeze_passive_fade.py --n0 10000 --root runs/frozen_2026-10-19

Writes reference_N{n0}.json (the frozen clock and delta, §4.10) and
passive_fade_N{n0}.json into --root, with exactly the code the Phase C supervisor
uses (runner.get_reference_constants, runner.get_passive_fade). Copying both files
into a queue's root lets that queue reuse them instead of measuring again.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config, runner  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--n0", type=int, required=True)
    parser.add_argument("--root", required=True)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()
    cfg = config.load(args.config)
    config.validate(cfg)
    root = Path(args.root)
    started = time.monotonic()
    frozen = runner.get_reference_constants(root, cfg, args.n0)
    mid = time.monotonic()
    fade = runner.get_passive_fade(root, cfg, args.n0, workers=args.workers)
    done = time.monotonic()
    print(json.dumps({"reference": {k: frozen[k] for k in ("n0", "dt", "bin_steps", "n_ref",
                                                          "delta_over_r_p")},
                      "passive_fade": fade,
                      "minutes_reference": round((mid - started) / 60, 1),
                      "minutes_fade": round((done - mid) / 60, 1)}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
