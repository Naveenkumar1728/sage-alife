"""Tests for config loading and validation (CLAUDE.md §4.1, §0).

Beyond the obvious round-trip checks, these pin down two behaviours that exist
to protect the standing rules:

* there is no defaulting accessor, so a missing parameter is an error rather
  than an invented value (§4.1, "no magic numbers in code");
* a config file cannot set a parameter that belongs to an unanswered design
  question (§0, the author owns design decisions).
"""

from __future__ import annotations

import copy
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config  # noqa: E402
from sage_testkit import BASELINE_CONFIG, assert_raises  # noqa: E402


def _baseline():
    return config.load(BASELINE_CONFIG)


def _runnable():
    """The baseline plus the one key every sweep supplies."""
    return config.apply_overrides(_baseline(), {"firing.G": 1.0})


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------


def test_baseline_loads_and_validates():
    cfg = _baseline()
    config.validate(cfg)
    assert config.require(cfg, "points.n0") == 5000
    assert config.require(cfg, "topology.k_local") == 3
    assert config.require(cfg, "topology.m_near") == 8
    assert config.require(cfg, "topology.p_long") == 0.05
    assert config.require(cfg, "signal.alpha") == 0.5
    assert config.require(cfg, "firing.theta") == 1.0
    assert config.require(cfg, "regions.input") == [0.0, 0.0, 0.7]
    assert config.require(cfg, "regions.centre_seed") == 20260921
    assert config.require(cfg, "point_interior.model") == "chord"
    assert config.require(cfg, "point_interior.r_p_factor") == 0.4
    assert config.require(cfg, "point_interior.rho_max") == 0.8
    assert config.require(cfg, "signal.dtype") == "float64"
    assert config.require(cfg, "signal.collapse_tails") is True
    assert config.require(cfg, "points.default_type") == "excitatory"
    assert config.require(cfg, "run.max_parallel_cap") == 3


def test_missing_file_raises():
    assert_raises(config.ConfigError, config.load, BASELINE_CONFIG.parent / "nope.toml")


def test_malformed_file_raises():
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp) / "bad.toml"
        bad.write_text("[section\nkey = ", encoding="utf-8")
        assert_raises(config.ConfigError, config.load, bad)


# --------------------------------------------------------------------------
# No silent defaults (CLAUDE.md §4.1)
# --------------------------------------------------------------------------


def test_require_raises_on_a_missing_key():
    cfg = _baseline()
    exc = assert_raises(config.ConfigError, config.require, cfg, "points.does_not_exist")
    assert "missing" in str(exc)


def test_there_is_no_defaulting_accessor():
    """A ``get(key, default)`` would reintroduce magic numbers in code."""
    assert not hasattr(config, "get")


def test_baseline_omits_G_and_a_run_requires_it():
    cfg = _baseline()
    assert not config.has(cfg, "firing.G")
    config.validate(cfg, for_run=False)
    exc = assert_raises(config.ConfigError, config.validate, cfg, for_run=True)
    assert "firing.G" in str(exc)
    config.validate(_runnable(), for_run=True)


# --------------------------------------------------------------------------
# Pending design decisions (CLAUDE.md §0)
# --------------------------------------------------------------------------


def test_pending_lock_still_refuses_a_key_it_is_given():
    """PENDING_KEYS is empty since 21 Sep 2026; the mechanism must still work."""
    original = dict(config.PENDING_KEYS)
    config.PENDING_KEYS["signal.made_up"] = "OQ-999"
    try:
        cfg = _baseline()
        cfg["signal"]["made_up"] = 1.0
        exc = assert_raises(config.PendingDesignDecision, config.validate, cfg)
        assert "OQ-999" in str(exc)

        exc = assert_raises(
            config.PendingDesignDecision,
            config.apply_overrides,
            _baseline(),
            {"signal.made_up": 1.0},
        )
        assert "OQ-999" in str(exc)

        exc = assert_raises(
            config.PendingDesignDecision, config.require, _baseline(), "signal.made_up"
        )
        assert "OQ-999" in str(exc)
    finally:
        config.PENDING_KEYS.clear()
        config.PENDING_KEYS.update(original)


def test_every_pending_key_is_absent_from_the_baseline():
    flat = config.flatten(_baseline())
    for key in config.PENDING_KEYS:
        assert key not in flat, f"baseline.toml sets pending key '{key}'"


def test_pending_keys_and_schema_do_not_overlap():
    """A key is either decided (schema) or open (pending), never both."""
    schema_keys = {spec.key for spec in config._SCHEMA}
    assert not (schema_keys & set(config.PENDING_KEYS))


def test_provisional_keys_are_set_and_reported():
    """Nothing is provisional after §14.2: the m-hat interval settings were accepted
    as they are (OQ-55), as the spanning-tail stiffness was before them (OQ-44).
    The mechanism stays: any key listed must be set, and is recorded in run folders."""
    cfg = _baseline()
    prov = config.provisional_settings(cfg)
    assert prov == {}
    assert config.PROVISIONAL_KEYS == {}
    assert config.require(cfg, "run.bins_after_transient") == 20000, (
        "§14.2: the Phase C run length is fixed at 20,000 bins after the transient"
    )
    for key in config.PROVISIONAL_KEYS:
        assert config.has(cfg, key), f"provisional key '{key}' must actually be set"


# --------------------------------------------------------------------------
# Unknown keys and types
# --------------------------------------------------------------------------


def test_unknown_key_is_rejected():
    cfg = _baseline()
    cfg["topology"]["k_lokal"] = 3
    exc = assert_raises(config.ConfigError, config.validate, cfg)
    assert "unknown config key" in str(exc)


def test_unknown_override_is_rejected():
    assert_raises(
        config.ConfigError, config.apply_overrides, _baseline(), {"firing.Gain": 2.0}
    )


def test_missing_required_key_is_rejected():
    cfg = _baseline()
    del cfg["signal"]["alpha"]
    exc = assert_raises(config.ConfigError, config.validate, cfg)
    assert "signal.alpha" in str(exc)


def test_types_are_checked():
    cases = [
        ("points", "n0", "ten thousand"),
        ("points", "n0", 10000.5),
        ("points", "n0", True),
        ("firing", "mode", 1),
        ("signal", "collapse_tails", "yes"),
        ("measure", "candidate_run_lengths", 5000),
        ("measure", "candidate_run_lengths", [5000, -1]),
        ("run", "final_grid", [1.8, 1.7]),
        ("run", "final_grid", []),
        ("run", "final_grid", 1.8),
        ("regions", "input", [0.0, 0.0]),
        ("regions", "input", "0,0,0.7"),
    ]
    for section, key, value in cases:
        cfg = _baseline()
        cfg[section][key] = value
        assert_raises(config.ConfigError, config.validate, cfg)


def test_ranges_are_checked():
    cases = [
        ("points", "n0", 0),
        ("points", "n0", -1),
        ("topology", "p_long", 1.5),
        ("topology", "p_long", -0.01),
        ("firing", "theta", 0.0),
        ("signal", "alpha", -0.1),
        ("regions", "default_stiffness", 0.0),
        ("measure", "transient_fraction", 1.5),
    ]
    for section, key, value in cases:
        cfg = _baseline()
        cfg[section][key] = value
        assert_raises(config.ConfigError, config.validate, cfg)


def test_enumerations_are_checked():
    cfg = _baseline()
    cfg["firing"]["mode"] = "bursting"
    assert_raises(config.ConfigError, config.validate, cfg)

    cfg = _baseline()
    cfg["point_interior"]["model"] = "triangle"
    assert_raises(config.ConfigError, config.validate, cfg)

    cfg = _baseline()
    cfg["signal"]["dtype"] = "float32"
    assert_raises(config.ConfigError, config.validate, cfg)

    cfg = _baseline()
    cfg["points"]["default_type"] = "inhibitory"
    assert_raises(config.ConfigError, config.validate, cfg)

    cfg = _baseline()
    cfg["input"]["region"] = "interior_3"
    assert_raises(config.ConfigError, config.validate, cfg)


def test_both_declared_firing_modes_are_accepted():
    for mode in ("excitable", "linear"):
        cfg = _baseline()
        cfg["firing"]["mode"] = mode
        config.validate(cfg)


def test_m_near_must_be_at_least_k_local():
    cfg = _baseline()
    cfg["topology"]["m_near"] = 2
    exc = assert_raises(config.ConfigError, config.validate, cfg)
    assert "m_near" in str(exc)


def test_core_size_cannot_exceed_min_degree():
    """The core of three needs three chords in every point (§1a A4)."""
    cfg = _baseline()
    cfg["point_interior"]["core_size"] = 4
    exc = assert_raises(config.ConfigError, config.validate, cfg)
    assert "core_size" in str(exc)


# --------------------------------------------------------------------------
# Overrides and helpers
# --------------------------------------------------------------------------


def test_apply_overrides_does_not_mutate_the_original():
    cfg = _baseline()
    before = copy.deepcopy(cfg)
    resolved = config.apply_overrides(cfg, {"firing.G": 2.5, "points.n0": 2000})
    assert cfg == before
    assert config.require(resolved, "firing.G") == 2.5
    assert config.require(resolved, "points.n0") == 2000
    assert config.require(resolved, "topology.k_local") == 3


def test_pilot_grid_of_G_validates():
    """The Phase A pilot grid: 0.5 to 6.0 in steps of 0.25 (CLAUDE.md v2 §6)."""
    for i in range(23):
        g = 0.5 + 0.25 * i
        cfg = config.apply_overrides(_baseline(), {"firing.G": g})
        config.validate(cfg, for_run=True)
        assert config.require(cfg, "firing.G") == g


def test_flatten_and_has():
    cfg = _baseline()
    flat = config.flatten(cfg)
    assert flat["topology.k_local"] == 3
    assert "regions.input" in flat
    assert config.has(cfg, "topology.k_local")
    assert not config.has(cfg, "topology.nope")
    assert not config.has(cfg, "nope.nope")


def test_the_section_15_3_settings():
    """§15.3 U1, U3, U4, U6: the values the pre-registration declares."""
    cfg = config.load(BASELINE_CONFIG)
    config.validate(cfg)
    assert config.require(cfg, "run.undriven_tail_bins") == 2000
    assert config.require(cfg, "run.n_max") == 10000
    assert config.require(cfg, "measure.pacemaker_min_tail_rate") == 0.1
    assert config.require(cfg, "run.early_stop_below") == 0.5
    grid = config.require(cfg, "run.final_grid")
    assert len(grid) == 23 and grid[0] == 1.00 and grid[-1] == 1.95
    fine = [g for g in grid if 1.375 <= g <= 1.525]
    assert len(fine) == 13 and all(abs(b - a - 0.0125) < 1e-9 for a, b in zip(fine, fine[1:]))
