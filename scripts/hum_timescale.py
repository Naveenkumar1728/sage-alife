"""§15 D2: does m-hat track the hum's fading time?

    python scripts/hum_timescale.py --out reports/hum_timescale.json \\
        --roots runs runs/explore_2026-10-10 [runs/pilotA2_2026-10-14]

Reads finished run folders only; nothing is simulated.

The hypothesis: where nothing propagates, m-hat is not measuring branching at all
but the time over which a poke's wave keeps ringing in the substrate (the "hum").
For each run this reports, side by side:

* **m-hat's implied timescale**, tau_mhat = -1 / ln(m-hat) bins (the MR fit's own
  tau, since the fit is in bins);
* **the hum's measured fading time**: the energy persistence of the undriven tail
  (bins until stored energy falls below 1% of its driven mean, §5.4), and the
  e-folding times it implies -- tau_energy = persistence / ln(100) for the
  energy, and 2 x that for the wave amplitude (energy goes as amplitude squared);
* m_direct, recomputed from the run's recorded series (§15 D2), and m-hat's
  validity (§15 D2), computed the same way as in every new measurement.

Stored energy is computed on the collapsed stub representation (§13 D2).
Pilot and fine-scan runs predate §15 D1: they ran with one threshold for every
point. Each row says which physics it ran under.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from sage import config, measure  # noqa: E402

ENERGY_FRACTION = 0.01  # §5.4


def rows_for(root: Path, settings: dict) -> list[dict]:
    queue = json.loads((root / "queue.json").read_text(encoding="utf-8"))["runs"]
    out = []
    for spec in queue:
        folder = Path(spec["folder"])
        folders = []
        if spec.get("scaled_gains"):
            for gain in spec["scaled_gains"]:
                folders.append((folder / "scaled" / f"G{gain:g}", gain))
        else:
            folders.append((folder, spec["gain"]))
        for path, gain in folders:
            if not (path / "measurement.json").is_file():
                continue
            measured = json.loads((path / "measurement.json").read_text(encoding="utf-8"))
            status = json.loads((folder / "status.json").read_text(encoding="utf-8"))
            driven = int(status["driven_limit"])
            with np.load(path / "series.npz") as archive:
                activity, poked = archive["activity"][:driven], archive["poked"][:driven]
            direct = measure.direct_branching_ratio(
                activity, poked, transient_fraction=settings["transient_fraction"],
                blocks=settings["blocks"])
            ratio = measured.get("branching_ratio", {})
            m_hat = ratio.get("m")
            tail = measured.get("undriven_tail", {})
            persistence = tail.get("energy_persistence_bins")
            tau_mhat = (-1.0 / math.log(m_hat)) if m_hat and 0 < m_hat < 1 else None
            tau_energy = persistence / math.log(1 / ENERGY_FRACTION) if persistence else None
            out.append({
                "root": str(root), "run_id": measured.get("run_id"), "mode": spec["mode"],
                "G": float(gain), "n0": spec["n0"],
                "physics": ("per-point thresholds (§15 D1)" if "m_direct" in measured
                            else "one threshold for every point (before §15 D1)"),
                "m_hat": m_hat, "m_hat_tau_fit_bins": ratio.get("tau_bins"),
                "tau_mhat_bins": tau_mhat,
                "m_hat_valid": ratio.get("diagnostics", {}).get("validity", {}).get("valid"),
                "m_direct": direct["m"],
                "energy_persistence_bins": persistence,
                "firing_persistence_bins": tail.get("firing_persistence_bins"),
                "tau_energy_bins": tau_energy,
                "tau_amplitude_bins": 2 * tau_energy if tau_energy else None,
                "tail_bins": tail.get("bins"),
                "ratio_tau_mhat_to_tau_amplitude": (
                    tau_mhat / (2 * tau_energy) if tau_mhat and tau_energy else None),
                "mean_firing_fraction": measured.get("mean_firing_fraction"),
            })
    return out


def summarise(rows: list[dict]) -> dict:
    """Spearman correlation of tau_mhat with tau_amplitude, by physics and mode,
    over runs whose energy actually faded within the tail (persistence < tail)."""
    from scipy.stats import spearmanr

    groups: dict[str, list[dict]] = {}
    for r in rows:
        groups.setdefault(f"{r['physics']} | {r['mode']}", []).append(r)
    out = {}
    for name, members in groups.items():
        usable = [r for r in members
                  if r["tau_mhat_bins"] and r["tau_amplitude_bins"]
                  and r["energy_persistence_bins"] < r["tail_bins"]]
        entry = {"runs": len(members), "usable": len(usable)}
        if len(usable) >= 3:
            a = [r["tau_mhat_bins"] for r in usable]
            b = [r["tau_amplitude_bins"] for r in usable]
            rho, p = spearmanr(a, b)
            ratios = [r["ratio_tau_mhat_to_tau_amplitude"] for r in usable]
            entry.update({"spearman_rho": float(rho), "spearman_p": float(p),
                          "median_ratio_tau_mhat_to_tau_amplitude": float(np.median(ratios)),
                          "range_ratio": [float(min(ratios)), float(max(ratios))]})
        out[name] = entry
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True)
    parser.add_argument("--roots", nargs="+", default=["runs", "runs/explore_2026-10-10"])
    parser.add_argument("--config", default=str(REPO / "configs" / "baseline.toml"))
    args = parser.parse_args()
    cfg = config.load(args.config)
    settings = {"transient_fraction": config.require(cfg, "measure.transient_fraction"),
                "blocks": config.require(cfg, "measure.direct_ci_blocks")}
    rows, seen = [], set()
    for root in args.roots:
        if (Path(root) / "queue.json").is_file():
            for row in rows_for(Path(root), settings):
                # The F1(d) scaled run reproduces the pilot's linear runs exactly;
                # count each identical run once.
                key = (row["mode"], row["G"], row["n0"], row["physics"], row["m_hat"],
                       row["m_direct"], row["energy_persistence_bins"])
                if key in seen:
                    continue
                seen.add(key)
                rows.append(row)
    payload = {
        "what": "m-hat's implied timescale against the hum's measured fading time (§15 D2)",
        "energy_note": "stored energy is computed on the collapsed stub representation (§13 D2)",
        "summary": summarise(rows),
        "rows": sorted(rows, key=lambda r: (r["root"], r["mode"], r["G"])),
    }
    Path(args.out).write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(json.dumps(payload["summary"], indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
