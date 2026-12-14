"""Stage 2a: the numbers locked on 7 Nov 2026 (STAGE2A_RULEBOOK.md §2).

A reportable run with A6 or B2 on must use exactly these values; B1 (calming) is
not on the whitelist and stays dev-only. ``sage.runner`` enforces both.
"""

from __future__ import annotations

from typing import Any

from sage import config as config_mod

A6 = {
    "homeostasis.target_rate": 0.45,
    "homeostasis.tau_theta": 10_000.0,
    "homeostasis.tau_rate": 25.0,
    "homeostasis.floor": 0.25,
    "homeostasis.ceiling": 4.0,
}

B2 = {
    "tiring.use_fraction": 0.5,
    "tiring.recovery_rest_periods": 3.0,
}

# Overrides that switch on exactly the locked Stage 2a physics.
LOCKED_OVERRIDES = {"homeostasis.enabled": True, **A6, "tiring.enabled": True, **B2}


def mismatches(run_cfg: dict[str, Any], locked: dict[str, float]) -> list[str]:
    """Keys of ``locked`` whose value in ``run_cfg`` is missing or differs."""
    out = []
    for key, value in locked.items():
        if not config_mod.has(run_cfg, key) or float(config_mod.require(run_cfg, key)) != value:
            out.append(key)
    return out
