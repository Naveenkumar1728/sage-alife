"""Pilot A2 planning (CLAUDE.md §15 D5; OQ-61, OQ-62, OQ-63 as answered 14 Oct 2026)."""

from __future__ import annotations

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, runner  # noqa: E402
from sage_testkit import BASELINE_CONFIG  # noqa: E402


def _rec(m, saturated=False, self_sustaining=False):
    return {"m_direct": m, "m_hat": None, "firing_fraction": 0.0,
            "saturated": saturated, "self_sustaining": self_sustaining}


def test_stage_a_is_the_declared_coarse_scan_plus_one_scaled_linear_run():
    cfg = config.load(BASELINE_CONFIG)
    specs = runner.build_pilot_a2a_queue(cfg, dev=False)
    excitable = [s for s in specs if s.mode == "excitable"]
    linear = [s for s in specs if s.mode == "linear"]
    gains = [0.5 + 0.25 * k for k in range(15)]
    assert [s.gain for s in excitable] == gains
    assert len(linear) == 1 and linear[0].gain == 1.0 and linear[0].scaled_gains == gains
    assert all(s.n0 == 2000 and s.seed == 0 and s.r_poke == 20.0 for s in specs)
    assert all(s.bins_after_transient == 5000 and s.tail_bins == 1000 for s in specs)
    assert all(not s.reportable and not s.early_stop for s in specs), "exploratory (§15 D5)"
    assert len({s.run_id for s in specs}) == len(specs)


def test_the_fine_scan_spans_from_below_0_9_to_the_first_hot_g():
    coarse = {1.5: _rec(0.0), 1.75: _rec(0.5), 2.0: _rec(0.97), 2.25: _rec(0.999, True),
              2.5: _rec(0.999, True)}
    plan = runner.a2_fine_gains(coarse)
    # lo is the highest G below the first hot one with m_direct < 0.9: 1.75, not 2.0
    assert plan["lo"] == 1.75 and plan["hi"] == 2.25
    # 19 values at 0.025 exceed 12, so the step is the next multiple that fits
    assert plan["step"] == 0.05
    assert plan["gains"] == [1.8, 1.85, 1.9, 1.95, 2.0, 2.05, 2.1, 2.15, 2.2]


def test_the_fine_scan_uses_0_025_when_it_fits_and_a_coarser_multiple_when_not():
    narrow = {1.75: _rec(0.3), 2.0: _rec(0.999, self_sustaining=True)}
    plan = runner.a2_fine_gains(narrow)
    assert plan["step"] == 0.025
    assert plan["gains"] == [1.775, 1.8, 1.825, 1.85, 1.875, 1.9, 1.925, 1.95, 1.975]

    wide = {1.5: _rec(0.5), 1.75: _rec(0.92), 2.0: _rec(0.999, saturated=True)}
    plan = runner.a2_fine_gains(wide)
    assert plan["lo"] == 1.5 and plan["step"] == 0.05  # 19 at 0.025; 9 at 0.05
    assert plan["gains"] == [1.55, 1.6, 1.65, 1.7, 1.75, 1.8, 1.85, 1.9, 1.95]

    wider = {1.25: _rec(0.5), 1.5: _rec(0.92), 1.75: _rec(0.93), 2.0: _rec(1.0, True)}
    plan = runner.a2_fine_gains(wider)
    assert plan["step"] == 0.075  # 29 at 0.025, 14 at 0.05, 9 at 0.075
    assert plan["gains"] == [1.325, 1.4, 1.475, 1.55, 1.625, 1.7, 1.775, 1.85, 1.925]


def test_the_fine_scan_refuses_when_there_is_no_interval():
    def refused(coarse):
        try:
            runner.a2_fine_gains(coarse)
        except SystemExit as exc:
            return str(exc)
        raise AssertionError("expected a refusal")

    assert "saturated or self-sustaining" in refused({1.0: _rec(0.1), 2.0: _rec(0.5)})
    assert "m_direct < 0.9" in refused({1.0: _rec(0.95), 2.0: _rec(0.99, True)})


def test_the_crossing_is_the_first_window_g_else_the_first_hot_g():
    fine = {1.8: _rec(0.5), 1.85: _rec(0.96), 1.9: _rec(0.99), 1.95: _rec(0.999, True)}
    assert runner.a2_crossing(fine, 2.0)["crossing"] == 1.85
    cliff = {1.8: _rec(0.5), 1.85: _rec(0.7), 1.9: _rec(0.999, True)}
    got = runner.a2_crossing(cliff, 2.0)
    assert got["crossing"] == 1.9 and "saturated" in got["by"]
    cold = {1.8: _rec(0.5), 1.85: _rec(0.7)}
    assert runner.a2_crossing(cold, 2.0)["crossing"] == 2.0
    # saturated values inside [0.95, 1.00) do not count as the window
    assert runner.a2_crossing({1.8: _rec(0.97, saturated=True)}, 2.0)["crossing"] == 1.8


def test_stage_c_is_five_values_at_n0_5000_centred_on_the_crossing():
    cfg = config.load(BASELINE_CONFIG)
    specs = runner.build_pilot_a2c_queue(cfg, 1.875, dev=False)
    assert [s.gain for s in specs] == [1.825, 1.85, 1.875, 1.9, 1.925]
    assert all(s.n0 == 5000 and s.seed == 0 and s.mode == "excitable" for s in specs)
    assert all(not s.reportable for s in specs)


def test_later_stages_wait_for_earlier_ones():
    cfg = config.load(BASELINE_CONFIG)
    try:
        runner.plan_pilot_a2("A2B", Path("."), cfg, [], dev=True)
    except SystemExit as exc:
        assert "A2a" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("stage b must wait for stage a")
    a = runner.build_pilot_a2a_queue(cfg, dev=True)
    for spec in a:
        spec.folder = "does-not-exist"
    try:
        runner.plan_pilot_a2("A2B", Path("."), cfg, a, dev=True)
    except SystemExit as exc:
        assert "not finished" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("stage b must wait until every stage-a run is done")


def test_stage_a_plans_through_the_command_line():
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "a2"
        runner.main(["plan", "--phase", "A2A", "--root", str(root), "--dev"])
        queue = runner.load_queue(root)
        assert len(queue) == 16 and all(Path(s.folder).is_dir() for s in queue)
        runner.main(["plan", "--phase", "A2A", "--root", str(root), "--dev"])
        assert len(runner.load_queue(root)) == 16, "planning only adds"


def test_the_16_october_fine_scan_is_as_declared():
    """§15.1 P5: N0 = 2,000 G 1.50-2.00 step 0.025; N0 = 5,000 G 1.30-1.90 step 0.05."""
    import importlib.util

    path = Path(__file__).resolve().parent.parent / "scripts" / "run_finescan_2026_10_16.py"
    module_spec = importlib.util.spec_from_file_location("finescan1016", path)
    module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    specs = module.planned_specs(config.load(BASELINE_CONFIG))
    small = [s.gain for s in specs if s.n0 == 2000]
    large = [s.gain for s in specs if s.n0 == 5000]
    assert small == [round(1.5 + 0.025 * k, 4) for k in range(21)]
    assert large == [round(1.3 + 0.05 * k, 4) for k in range(13)]
    assert all(s.seed == 0 and s.mode == "excitable" and not s.reportable for s in specs)
    assert all(s.bins_after_transient == 5000 and s.tail_bins == 1000 for s in specs)
    assert specs[0].n0 == 5000, "the long runs are queued first"
    assert len({s.run_id for s in specs}) == len(specs) == 34
