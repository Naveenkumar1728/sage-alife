"""Configuration loading and validation (CLAUDE.md v2 §4.1, §0, §1 rule 1).

"Every parameter lives in a TOML config; no magic numbers in code."

Four rules this module enforces mechanically rather than by convention:

1. **No silent defaults.** :func:`require` raises if a key is absent. There is
   deliberately no ``get(key, default)`` accessor, because a default in code is
   a magic number by another name.

2. **Nothing unrecognised.** A key in neither the schema nor the pending list
   fails validation, so a typo cannot silently do nothing, and a parameter
   cannot be smuggled in. This is the §1 rule 1 check at the config layer: an
   authored element that is not on the whitelist has nowhere to live.

3. **No design decisions in config files.** Keys in :data:`PENDING_KEYS` belong
   to questions still open in ``OPEN_QUESTIONS.md``; setting one fails with the
   OQ number. The dict is empty at the moment — every question that had a config
   key was answered on 21 September 2026 — but the mechanism stays, because the
   next open question will need it.

4. **Provisional choices are visible.** Keys in :data:`PROVISIONAL_KEYS` *are*
   set, but only as a reading of a spec passage that is still being confirmed.
   Every run folder records which provisional choices it ran under, so a result
   can never quietly depend on one.
"""

from __future__ import annotations

import copy
import tomllib
from pathlib import Path
from typing import Any, NamedTuple

__all__ = [
    "ConfigError",
    "PendingDesignDecision",
    "PENDING_KEYS",
    "PROVISIONAL_KEYS",
    "REQUIRED_AT_RUN",
    "REQUIRED_FOR_PHASE_C",
    "REQUIRED_WHEN_A6_ON",
    "load",
    "validate",
    "require",
    "has",
    "apply_overrides",
    "flatten",
    "provisional_settings",
]


class ConfigError(Exception):
    """A configuration file is missing, malformed, or out of range."""


class PendingDesignDecision(ConfigError):
    """A config set a parameter whose value is still an open question."""


# Keys belonging to unanswered questions. Setting one is refused.
# Empty since 21 September 2026: OQ-1..OQ-39 are all answered (ANSWERS_OQ_2026-09-21.md).
PENDING_KEYS: dict[str, str] = {}

# Keys that ARE set, but as a provisional reading of a spec passage still being
# confirmed. Recorded in every run folder so no result depends on one silently.
PROVISIONAL_KEYS: dict[str, str] = {
    # OQ-41 was confirmed by §13 D6 on 22 Sep 2026 and is no longer provisional.
    # OQ-44 (spanning-tail stiffness, P1) was accepted as written by §14 E6 on
    # 2 Oct 2026 and is no longer provisional.
    # The m-hat interval settings (P2, P6; OQ-46, OQ-51, OQ-55) were accepted as they
    # are by §14.2 on 9 Oct 2026 and are no longer provisional.
}

# Set explicitly by every declared run (CLAUDE.md v2 §6), so no config file
# carries a value. Required only when a run folder is created.
REQUIRED_AT_RUN: tuple[str, ...] = ("firing.G",)

# Absent until Phase B: the final G grid is proposed from the pilot, approved by
# The author and frozen in PREREGISTRATION.md §2.4 (CLAUDE.md §6). No baseline file
# carries it, and Phase C cannot be planned without it.
REQUIRED_FOR_PHASE_C: tuple[str, ...] = ("run.final_grid",)


class _Spec(NamedTuple):
    key: str
    kind: str  # "number", "int", "str", "vec3"
    check: str  # name of a predicate in _CHECKS, or "" for none
    spec_ref: str


def _positive(v: Any) -> bool:
    return v > 0


def _non_negative(v: Any) -> bool:
    return v >= 0


def _unit_interval(v: Any) -> bool:
    return 0.0 <= v <= 1.0


_CHECKS = {
    "positive": (_positive, "must be > 0"),
    "non_negative": (_non_negative, "must be >= 0"),
    "unit_interval": (_unit_interval, "must lie in [0, 1]"),
}

# Every parameter Stage 1 recognises, with the section of CLAUDE.md v2 it comes
# from. Adding a row here is how a parameter becomes legal.
_SCHEMA: tuple[_Spec, ...] = (
    _Spec("meta.name", "str", "", "run label"),
    _Spec("arena.radius", "number", "positive", "§4.1"),
    _Spec("arena.wave_speed", "number", "positive", "§4.1"),
    _Spec("regions.input", "vec3", "", "§4.2"),
    _Spec("regions.output_L", "vec3", "", "§4.2"),
    _Spec("regions.output_R", "vec3", "", "§4.2"),
    _Spec("regions.n_interior", "int", "positive", "§4.2"),
    _Spec("regions.interior_max_radius", "number", "positive", "§4.2"),
    _Spec("regions.centre_seed", "int", "non_negative", "§4.2"),
    _Spec("regions.default_stiffness", "number", "positive", "§4.2"),
    _Spec("regions.heterogeneity_low", "number", "positive", "§6 C4"),
    _Spec("regions.heterogeneity_high", "number", "positive", "§6 C4"),
    _Spec("points.n0", "int", "positive", "§4.3"),
    _Spec("points.default_type", "str", "", "§13.1 hook"),
    _Spec("topology.k_local", "int", "positive", "§4.4"),
    _Spec("topology.m_near", "int", "positive", "§4.4"),
    _Spec("topology.p_long", "number", "unit_interval", "§4.4"),
    _Spec("topology.min_degree", "int", "positive", "§4.4"),
    _Spec("topology.long_redraw_max", "int", "positive", "§4.4"),
    _Spec("point_interior.model", "str", "", "§4.5"),
    _Spec("point_interior.r_p_factor", "number", "positive", "§4.5"),
    _Spec("point_interior.rho_max", "number", "unit_interval", "§4.5"),
    _Spec("point_interior.core_size", "int", "positive", "§1a A4, §4.5"),
    _Spec("point_interior.s_min_factor", "number", "non_negative", "§4.5"),
    _Spec("point_interior.delta_tolerance", "number", "positive", "§4.5"),
    _Spec("point_interior.delta_target", "str", "", "§4.5"),
    _Spec("point_interior.extra_contact_order", "str", "", "§4.5, OQ-41"),
    _Spec("signal.alpha", "number", "non_negative", "§4.9"),
    _Spec("signal.dtype", "str", "", "§6"),
    _Spec("signal.internal_delay_percentile", "number", "unit_interval", "§4.10"),
    _Spec("signal.internal_delay_dt_multiple", "number", "positive", "§4.10"),
    _Spec("signal.rounding_warn_rel_error", "number", "positive", "§4.10, §13 D4"),
    _Spec("signal.rounding_warn_fraction_thread", "number", "unit_interval", "§13 D4"),
    _Spec("signal.rounding_warn_fraction_other", "number", "unit_interval", "§13 D4"),
    _Spec("signal.dt_thread_ok_fraction", "number", "unit_interval", "§13 D4"),
    _Spec("signal.dt_internal_ok_fraction", "number", "unit_interval", "§13 D4"),
    _Spec("signal.dt_rule_min_saving", "number", "positive", "§13 D4"),
    _Spec("signal.collapse_tails", "bool", "", "§13 D2"),
    _Spec("signal.spanning_tail_stiffness", "str", "", "§4.6, §13 D7, §14 E6"),
    _Spec("firing.mode", "str", "", "§4.8"),
    _Spec("firing.theta", "number", "positive", "§4.8"),
    _Spec("firing.theta_spread_low", "number", "positive", "§15 D1"),
    _Spec("firing.theta_spread_high", "number", "positive", "§15 D1"),
    _Spec("firing.G", "number", "non_negative", "§4.8, §6"),
    _Spec("firing.tau_ref_multiple", "number", "non_negative", "§4.8"),
    _Spec("input.r_poke", "number", "non_negative", "§4.11"),
    _Spec("input.region", "str", "", "§4.11"),
    _Spec("calibration.reference_seed", "int", "non_negative", "§4.10"),
    _Spec("recording.bin_width_rule", "str", "", "§4.12"),
    _Spec("measure.transient_fraction", "number", "unit_interval", "§5.1"),
    _Spec("measure.surrogates", "int", "non_negative", "§5.3"),
    _Spec("measure.mr_max_lag_bins", "int", "positive", "§5.1 fit range"),
    _Spec("measure.mr_bootstrap_trials", "int", "positive", "§5.1, §14.1, §14.2"),
    _Spec("measure.mr_bootstrap_samples", "int", "positive", "§5.1, §14.1, §14.2"),
    _Spec("measure.ci_half_width_target", "number", "positive", "§13 D3a, retired by §14.2"),
    _Spec("measure.crossing_window", "number", "positive", "§13 D3a, retired by §14.2"),
    _Spec("measure.candidate_run_lengths", "int_list", "", "§13 D3a, retired by §14.2"),
    _Spec("measure.criterion5_power_samples", "int", "positive", "§14 F5"),
    _Spec("measure.criterion5_power_min", "number", "unit_interval", "§14 F5"),
    _Spec("measure.direct_ci_blocks", "int", "positive", "§15 D2"),
    _Spec("measure.mr_validity_z", "number", "positive", "§15 D2"),
    _Spec("measure.m_disagreement_flag", "number", "positive", "§15 D2"),
    _Spec("measure.saturation_fraction_of_ceiling", "number", "unit_interval", "§15 D3"),
    _Spec("measure.network_quiet_bins", "int", "positive", "§15.1 P2"),
    _Spec("measure.network_quiet_fraction", "number", "unit_interval", "§15.1 P2"),
    _Spec("measure.pacemaker_min_tail_rate", "number", "positive", "§15.1 P3, §15.3 U1"),
    _Spec("layout.fade_sample_points", "int", "positive", "§15.2 T3, IC-16"),
    _Spec("layout.fade_sample_seed", "int", "non_negative", "§15.2 T3, IC-16"),
    _Spec("report.shortest_path_sources", "int", "positive", "§4.4"),
    _Spec("report.shortest_path_seed", "int", "non_negative", "§4.4"),
    _Spec("report.null_realisations", "int", "non_negative", "§4.4"),
    _Spec("report.null_swaps_per_thread", "int", "non_negative", "§4.4"),
    _Spec("run.bins_after_transient", "int", "positive", "§6, §14.2"),
    _Spec("run.undriven_tail_bins", "int", "non_negative", "§6"),
    _Spec("run.pilot_bins_after_transient", "int", "positive", "§6 Phase A"),
    _Spec("run.slow_drive_r_poke", "number", "positive", "§6 C2"),
    _Spec("run.final_grid", "number_list", "", "§6 Phase B, PREREGISTRATION.md §2.4, §15.3 U6"),
    _Spec("run.n_max", "int", "positive", "§13 D3c, §15.3 U4 (OQ-48)"),
    _Spec("run.snapshot_interval_minutes", "number", "positive", "§13 D1"),
    _Spec("run.max_parallel_cap", "int", "positive", "§13 D1"),
    _Spec("run.early_stop_after_bins", "int", "positive", "§13 D3b"),
    _Spec("run.early_stop_below", "number", "positive", "§13 D3b"),
    _Spec("run.early_stop_above", "number", "positive", "§13 D3b, retired by §15 N4"),
    # run.early_stop_below: 0.85 under §15.1 N4; 0.5 since §15.2 T6
    _Spec("run.early_stop_saturation_bins", "int", "positive", "§15 N4"),
    _Spec("export.max_points", "int", "positive", "§8"),
    _Spec("export.max_threads", "int", "positive", "§8"),
    _Spec("export.max_frames", "int", "positive", "§8"),
    _Spec("dashboard.refresh_seconds", "number", "positive", "§13.1"),
    _Spec("dashboard.regenerate_seconds", "number", "positive", "§13.1"),
    # Stage 2a, whitelist item A6 as proposed (STAGE2_SPEC.md §2). Only the switch is
    # required; the five numbers are required only when it is on, and none of them
    # is approved yet, so no checked-in config carries them.
    _Spec("homeostasis.enabled", "bool", "", "STAGE2_SPEC.md §2 (A6 switch)"),
    _Spec("homeostasis.target_rate", "number", "positive", "STAGE2_SPEC.md §2 (A6, proposed)"),
    _Spec("homeostasis.tau_theta", "number", "positive", "STAGE2_SPEC.md §2 (A6, proposed)"),
    _Spec("homeostasis.tau_rate", "number", "positive", "STAGE2_SPEC.md §2 (A6, proposed)"),
    _Spec("homeostasis.floor", "number", "positive", "STAGE2_SPEC.md §2 (A6, proposed)"),
    _Spec("homeostasis.ceiling", "number", "positive", "STAGE2_SPEC.md §2 (A6, proposed)"),
    # Stage 2a candidate mechanisms B1 and B2: DEV-ONLY switches (STAGE2_SPEC.md §7),
    # off by default. Their numbers are proposals; no checked-in config carries them.
    _Spec("calming.enabled", "bool", "", "STAGE2_SPEC.md §7 (B1 switch, dev only)"),
    _Spec("calming.fraction", "number", "positive", "STAGE2_SPEC.md §7 (B1, proposed)"),
    _Spec("calming.reach_amplitude", "number", "positive", "STAGE2_SPEC.md §7 (B1, proposed)"),
    _Spec("calming.raise", "number", "positive", "STAGE2_SPEC.md §7 (B1, proposed)"),
    _Spec("calming.duration_rest_periods", "number", "positive", "STAGE2_SPEC.md §7 (B1, proposed)"),
    _Spec("calming.strike_excites", "bool", "", "STAGE2_SPEC.md §7.1, OQ-80 (false: no strike)"),
    _Spec("tiring.enabled", "bool", "", "STAGE2_SPEC.md §7 (B2 switch, dev only)"),
    _Spec("tiring.use_fraction", "number", "positive", "STAGE2_SPEC.md §7 (B2, proposed)"),
    _Spec("tiring.recovery_rest_periods", "number", "positive", "STAGE2_SPEC.md §7 (B2, proposed)"),
)

_A6_SWITCH = "homeostasis.enabled"
# Every Stage 2 switch, with the numbers it requires when on. A config without the
# section was written before the switch existed: it is off.
REQUIRED_WHEN_CALMING_ON: tuple[str, ...] = (
    "calming.fraction", "calming.reach_amplitude", "calming.raise",
    "calming.duration_rest_periods", "calming.strike_excites",
)
REQUIRED_WHEN_TIRING_ON: tuple[str, ...] = ("tiring.use_fraction", "tiring.recovery_rest_periods")

# A6 (Stage 2a): set only when the switch is on (STAGE2_SPEC.md §2).
REQUIRED_WHEN_A6_ON: tuple[str, ...] = (
    "homeostasis.target_rate",
    "homeostasis.tau_theta",
    "homeostasis.tau_rate",
    "homeostasis.floor",
    "homeostasis.ceiling",
)

_BY_KEY = {s.key: s for s in _SCHEMA}

# Closed vocabularies. Each lists exactly what CLAUDE.md v2 allows.
_ENUMS: dict[str, tuple[str, ...]] = {
    "firing.mode": ("excitable", "linear"),  # §4.8
    "point_interior.model": ("chord",),  # §4.5
    "point_interior.delta_target": ("mean_threads_per_point",),  # §4.5
    "point_interior.extra_contact_order": ("gap_ascending",),  # §4.5, provisional, OQ-41
    "signal.dtype": ("float64",),  # §6, "float64 throughout"
    "recording.bin_width_rule": ("median_thread_piece_delay",),  # §4.12
    "input.region": ("input", "output_L", "output_R"),  # §4.2 named regions
    "points.default_type": ("excitatory",),  # §13.1 hook; inhibitory comes later
    "signal.spanning_tail_stiffness": ("thread",),  # §14 E6 (was OQ-44)
}

_VEC3_LEN = 3  # region centres are points in the 3-D arena (§4.1)


def load(path: str | Path) -> dict[str, Any]:
    """Read a TOML config file. Does not validate -- call :func:`validate`."""
    path = Path(path)
    if not path.is_file():
        raise ConfigError(f"config file not found: {path}")
    with path.open("rb") as fh:
        try:
            return tomllib.load(fh)
        except tomllib.TOMLDecodeError as exc:
            raise ConfigError(f"{path}: {exc}") from exc


def flatten(cfg: dict[str, Any], _prefix: str = "") -> dict[str, Any]:
    """Flatten a nested config to ``{"section.key": value}``."""
    out: dict[str, Any] = {}
    for key, value in cfg.items():
        dotted = f"{_prefix}{key}"
        if isinstance(value, dict):
            out.update(flatten(value, f"{dotted}."))
        else:
            out[dotted] = value
    return out


def has(cfg: dict[str, Any], dotted: str) -> bool:
    """Whether ``dotted`` is present."""
    node: Any = cfg
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return False
        node = node[part]
    return True


def require(cfg: dict[str, Any], dotted: str) -> Any:
    """Fetch ``dotted`` or raise.

    The only accessor. There is no defaulting variant: a parameter absent from
    the config is an error, not an opportunity to invent a value (§4.1).
    """
    node: Any = cfg
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            if dotted in PENDING_KEYS:
                raise PendingDesignDecision(
                    f"'{dotted}' is not set because it is an open design question "
                    f"({PENDING_KEYS[dotted]} in OPEN_QUESTIONS.md). It needs "
                    f"the author's answer, not a default."
                )
            raise ConfigError(f"required config key '{dotted}' is missing")
        node = node[part]
    return node


def provisional_settings(cfg: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The provisional choices this config is running under.

    Written into every run folder so that a recorded number can always be traced
    back to the open question it provisionally depends on.
    """
    flat = flatten(cfg)
    return {
        key: {"value": flat[key], "question": oq}
        for key, oq in PROVISIONAL_KEYS.items()
        if key in flat
    }


def apply_overrides(cfg: dict[str, Any], overrides: dict[str, Any]) -> dict[str, Any]:
    """Return a deep copy of ``cfg`` with ``{"section.key": value}`` applied.

    Runs vary one parameter at a time (§6), so this is how a swept run differs
    from its baseline. The result is the *resolved* config written to the run
    folder. Overriding an unrecognised key is an error, so a mistyped sweep
    parameter fails instead of silently doing nothing.
    """
    resolved = copy.deepcopy(cfg)
    for dotted, value in overrides.items():
        if dotted in PENDING_KEYS:
            raise PendingDesignDecision(
                f"cannot override '{dotted}': it is an open design question "
                f"({PENDING_KEYS[dotted]} in OPEN_QUESTIONS.md)"
            )
        if dotted not in _BY_KEY:
            raise ConfigError(f"unknown config key in overrides: '{dotted}'")
        parts = dotted.split(".")
        node = resolved
        for part in parts[:-1]:
            node = node.setdefault(part, {})
            if not isinstance(node, dict):
                raise ConfigError(f"cannot override '{dotted}': '{part}' is not a section")
        node[parts[-1]] = value
    return resolved


def _check_type(key: str, kind: str, value: Any) -> None:
    if kind == "str":
        if not isinstance(value, str):
            raise ConfigError(f"'{key}' must be a string, got {type(value).__name__}")
    elif kind == "int":
        if isinstance(value, bool) or not isinstance(value, int):
            raise ConfigError(f"'{key}' must be an integer, got {type(value).__name__}")
    elif kind == "number":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ConfigError(f"'{key}' must be a number, got {type(value).__name__}")
    elif kind == "bool":
        if not isinstance(value, bool):
            raise ConfigError(f"'{key}' must be true or false, got {type(value).__name__}")
    elif kind == "int_list":
        ok = (
            isinstance(value, list)
            and value
            and all(not isinstance(v, bool) and isinstance(v, int) and v > 0 for v in value)
        )
        if not ok:
            raise ConfigError(f"'{key}' must be a non-empty list of positive integers, got {value!r}")
    elif kind == "number_list":
        ok = (
            isinstance(value, list)
            and value
            and all(not isinstance(v, bool) and isinstance(v, (int, float)) and v > 0
                    for v in value)
            and all(b > a for a, b in zip(value, value[1:]))
        )
        if not ok:
            raise ConfigError(
                f"'{key}' must be a non-empty, strictly increasing list of positive "
                f"numbers, got {value!r}"
            )
    elif kind == "vec3":
        ok = (
            isinstance(value, list)
            and len(value) == _VEC3_LEN
            and all(not isinstance(c, bool) and isinstance(c, (int, float)) for c in value)
        )
        if not ok:
            raise ConfigError(f"'{key}' must be a list of {_VEC3_LEN} numbers, got {value!r}")
    else:  # pragma: no cover - guards a typo in _SCHEMA itself
        raise ConfigError(f"unknown schema kind '{kind}' for '{key}'")


def validate(cfg: dict[str, Any], *, for_run: bool = False) -> None:
    """Validate a config. Raises :class:`ConfigError` on the first problem.

    Parameters
    ----------
    for_run : if True, also require :data:`REQUIRED_AT_RUN`, which a baseline
        file deliberately omits because every declared run sets it.
    """
    flat = flatten(cfg)

    for dotted in flat:
        if dotted in PENDING_KEYS:
            raise PendingDesignDecision(
                f"config sets '{dotted}', which is an open design question "
                f"({PENDING_KEYS[dotted]} in OPEN_QUESTIONS.md). The author owns "
                f"that decision (CLAUDE.md §0); it must not be settled in a config file."
            )
        if dotted not in _BY_KEY:
            raise ConfigError(
                f"unknown config key '{dotted}'. Add it to _SCHEMA in sage/config.py "
                f"with the CLAUDE.md section it comes from, or remove it. Nothing is "
                f"authored by default (§1 rule 1)."
            )

    a6_on = flat.get("homeostasis.enabled") is True
    switch_needs = {
        "calming.enabled": REQUIRED_WHEN_CALMING_ON,
        "tiring.enabled": REQUIRED_WHEN_TIRING_ON,
    }
    needed_by = {key: switch for switch, keys in switch_needs.items() for key in keys}
    # A config with no [homeostasis] section at all is a Stage 1 config, written
    # before A6 existed (every Stage 1 run folder holds one): A6 is off. A config
    # that has the section must state the switch.
    stage1_config = "homeostasis" not in cfg
    for spec in _SCHEMA:
        if spec.key not in flat:
            if spec.key == _A6_SWITCH and stage1_config:
                continue
            if spec.key in switch_needs and spec.key.split(".")[0] not in cfg:
                continue
            if spec.key in needed_by:
                if flat.get(needed_by[spec.key]) is True:
                    raise ConfigError(
                        f"'{spec.key}' ({spec.spec_ref}) must be set when "
                        f"{needed_by[spec.key]} is true"
                    )
                continue
            if spec.key in REQUIRED_WHEN_A6_ON:
                if a6_on:
                    raise ConfigError(
                        f"'{spec.key}' ({spec.spec_ref}) must be set when "
                        f"homeostasis.enabled is true"
                    )
                continue
            if spec.key in REQUIRED_AT_RUN and not for_run:
                continue
            if spec.key in REQUIRED_FOR_PHASE_C:
                continue
            if spec.key in REQUIRED_AT_RUN:
                raise ConfigError(
                    f"'{spec.key}' ({spec.spec_ref}) must be supplied for a run; "
                    f"every declared run sets it explicitly"
                )
            raise ConfigError(f"required config key '{spec.key}' ({spec.spec_ref}) is missing")

        value = flat[spec.key]
        _check_type(spec.key, spec.kind, value)

        if spec.check:
            predicate, description = _CHECKS[spec.check]
            if not predicate(value):
                raise ConfigError(f"'{spec.key}' ({spec.spec_ref}) {description}, got {value!r}")

    for key, allowed in _ENUMS.items():
        if key in flat and flat[key] not in allowed:
            raise ConfigError(f"'{key}' must be one of {allowed}, got {flat[key]!r}")

    if flat["topology.m_near"] < flat["topology.k_local"]:
        raise ConfigError(
            f"'topology.m_near' ({flat['topology.m_near']}) must be at least "
            f"'topology.k_local' ({flat['topology.k_local']}): a point cannot initiate "
            f"more threads than it has near-neighbour candidates (§4.4)"
        )

    if not flat["firing.theta_spread_low"] < flat["firing.theta_spread_high"]:
        raise ConfigError(
            f"'firing.theta_spread_low' ({flat['firing.theta_spread_low']}) must be below "
            f"'firing.theta_spread_high' ({flat['firing.theta_spread_high']}) (§15 D1)"
        )

    if a6_on:
        floor, ceiling = flat["homeostasis.floor"], flat["homeostasis.ceiling"]
        low, high = flat["firing.theta_spread_low"], flat["firing.theta_spread_high"]
        if not floor <= low < high <= ceiling:
            raise ConfigError(
                f"A6 floor and ceiling ({floor}, {ceiling}) must enclose the Stage 1 "
                f"starting thresholds [{low}, {high}] x theta: thresholds start at their "
                f"Stage 1 values (STAGE2_SPEC.md §2)"
            )
        if flat["firing.mode"] != "excitable":
            raise ConfigError(
                "A6 is built for excitable mode only; a linear-mode control with A6 is "
                "an open question (OQ-75)"
            )

    for switch in switch_needs:
        if flat.get(switch) is True and flat["firing.mode"] != "excitable":
            raise ConfigError(f"{switch}: B1 and B2 are built for excitable mode only "
                              f"(STAGE2_SPEC.md §7)")
    if flat.get("calming.enabled") is True and not flat["calming.fraction"] < 1:
        raise ConfigError("'calming.fraction' must be below 1 (STAGE2_SPEC.md §7)")
    if flat.get("tiring.enabled") is True and not flat["tiring.use_fraction"] <= 1:
        raise ConfigError("'tiring.use_fraction' must be at most 1 (STAGE2_SPEC.md §7)")

    if flat["point_interior.core_size"] > flat["topology.min_degree"]:
        raise ConfigError(
            f"'point_interior.core_size' ({flat['point_interior.core_size']}) cannot exceed "
            f"'topology.min_degree' ({flat['topology.min_degree']}): the core of three needs "
            f"that many chords in every point (§1a A4, §4.5)"
        )
