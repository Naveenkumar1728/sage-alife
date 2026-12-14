"""Record a small Stage 1 reference run, for the Stage 2a "A6 off" identity test.

Run once on the Stage 1 code (master at d1b4465, the commit of the official
verdict). It writes ``tests/data/stage1_reference.npz``: the full event trains,
the stored energy at every bin end, and the final kernel state (the ring
buffers as a SHA-256 digest) of a few short
runs on a small dev geometry. ``tests/test_homeostasis.py`` rebuilds the same
runs on the current code with A6 switched off and requires every array to be
bitwise identical (STAGE2_SPEC.md §3, item 1).

Usage: python scripts/make_stage1_reference_fixture.py
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from sage import config, geometry, interior, lines, sim  # noqa: E402

OUT = REPO / "tests" / "data" / "stage1_reference.npz"
N_SMALL = 300
SEED = 999
POKE_SEED = 12345
BINS = 400
# name -> (mode, G, scaled gains)
CASES = {
    "excitable_G1.0": ("excitable", 1.0, ()),
    "excitable_G2.0": ("excitable", 2.0, ()),
    "excitable_G3.0": ("excitable", 3.0, ()),
    "linear_G1.5": ("linear", 1.5, ()),
    "linear_scaled": ("linear", 1.0, (1.2, 1.5, 2.0)),
}


def build(mode, gain, scaled):
    cfg = config.apply_overrides(
        config.load(REPO / "configs" / "baseline.toml"),
        {"points.n0": N_SMALL, "firing.G": gain, "firing.mode": mode},
    )
    rng = np.random.default_rng(SEED)
    geom = geometry.build_geometry(cfg, rng)
    inter = interior.build_interior(geom, cfg, rng)
    table = lines.build_lines(geom, inter, cfg)
    return sim.build_sim(geom, table, cfg, poke_seed=POKE_SEED, scaled_gains=scaled)


def record(engine):
    n_arrays = 4 if engine.scaled_gains else 3
    capacity = engine.geom.n_points * 4 * max(1, len(engine.scaled_gains))
    arrays = [np.zeros(capacity, dtype=np.int64), np.zeros(capacity, dtype=np.int64),
              np.zeros(capacity, dtype=np.int8)]
    if n_arrays == 4:
        arrays.append(np.zeros(capacity, dtype=np.int32))
    arrays = tuple(arrays)
    rows, energy, blocked = [], [], []
    for _ in range(BINS):
        n, b = engine.advance(engine.lines.bin_steps, arrays)
        rows.append(np.stack([a[:n].astype(np.int64) for a in arrays], axis=1))
        energy.append(engine.energy())
        blocked.append(b)
    return {
        "events": np.concatenate(rows),
        "energy": np.array(energy, dtype=np.float64),
        "blocked": np.array(blocked, dtype=np.int64),
        "buf_sha256": np.array(hashlib.sha256(engine.lines.buf.tobytes()).hexdigest()),
        "rest": engine.rest.copy(),
        "u_prev": engine.u_prev.copy(),
        "rng_state": engine.rng_state.copy(),
    }


def main() -> None:
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True,
                            text=True, check=True).stdout.strip()
    payload = {"commit": np.array(commit), "bins": np.array(BINS)}
    for name, (mode, gain, scaled) in CASES.items():
        result = record(build(mode, gain, scaled))
        for key, value in result.items():
            payload[f"{name}/{key}"] = value
        print(name, "events", result["events"].shape[0])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT, **payload)
    print("wrote", OUT, "at commit", commit)


if __name__ == "__main__":
    main()
