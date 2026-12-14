"""The run queue: stop, resume, measure, export (CLAUDE.md §13 D1, §13.1).

§13 D1 says a run "can be stopped at any time, and resumes bitwise-identically".
:mod:`tests.test_snapshot_and_measure` proves that for the kernel. This file
proves it for the machinery around it: that stopping the queue part-way and
resuming produces exactly the same recorded series as never stopping at all.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, dashboard, export, runner  # noqa: E402
from sage_testkit import BASELINE_CONFIG  # noqa: E402

SMALL_CHUNK = 40  # force several stop points inside one short run


def _spec(folder: Path) -> runner.RunSpec:
    return runner.RunSpec(
        run_id="t", leg="test", n0=300, gain=2.5, mode="excitable", seed=3,
        r_poke=20.0, bins_after_transient=180, tail_bins=40,
        early_stop=False, dev=True, folder=str(folder), reportable=False,
    )


def _series(folder: Path) -> dict[str, np.ndarray]:
    with np.load(folder / "series.npz") as archive:
        return {name: archive[name].copy() for name in archive.files}


def _run(root: Path, cfg, spec, stop_after_chunks: int | None = None):
    """Execute a run, optionally planting the stop flag after N chunks."""
    stop_flag = root / "STOP"
    if stop_after_chunks is None:
        return runner.execute_run(root, cfg, spec, stop_flag)

    original = runner._BINS_PER_CHUNK
    calls = {"n": 0}
    real_exists = Path.exists

    def counting_exists(self):
        if self == stop_flag:
            calls["n"] += 1
            return calls["n"] > stop_after_chunks
        return real_exists(self)

    Path.exists = counting_exists  # type: ignore[assignment]
    try:
        return runner.execute_run(root, cfg, spec, stop_flag)
    finally:
        Path.exists = real_exists  # type: ignore[assignment]
        runner._BINS_PER_CHUNK = original


def test_stopping_and_resuming_gives_exactly_the_same_run():
    """§13 D1: stopping loses no finished work and changes no number."""
    cfg = config.load(BASELINE_CONFIG)
    original_chunk = runner._BINS_PER_CHUNK
    runner._BINS_PER_CHUNK = SMALL_CHUNK
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            straight = root / "straight"
            spec_a = _spec(straight)
            final_a = _run(root, cfg, spec_a)
            assert final_a["state"] == "done"
            series_a = _series(straight)
            assert int(series_a["activity"].sum()) > 0, "nothing fired; nothing compared"

            interrupted = root / "interrupted"
            spec_b = _spec(interrupted)
            partial = _run(root, cfg, spec_b, stop_after_chunks=2)
            assert partial["state"] == "stopped"
            assert 0 < partial["bins_done"] < partial["total_bins"]

            # The stop left a snapshot exactly where it stopped, so the resume
            # continues from there rather than redoing finished bins.
            from sage import snapshot as snapshot_mod

            meta = snapshot_mod.read_meta(interrupted / "snapshot.npz")["meta"]
            assert meta["bins_done"] == partial["bins_done"], (
                "a stopped run must snapshot where it stopped, or finished work is redone"
            )

            resumed = _run(root, cfg, spec_b)
            assert resumed["state"] == "done"
            series_b = _series(interrupted)

            for name in series_a:
                assert np.array_equal(series_a[name], series_b[name]), (
                    f"{name} differs between the uninterrupted run and the resumed one"
                )

            # The event log too: nothing recorded twice, nothing missing.
            events_a = runner.read_events(straight)
            events_b = runner.read_events(interrupted)
            assert events_a.shape == events_b.shape, (
                f"event log has {events_b.shape[0]} rows after resume, "
                f"{events_a.shape[0]} without stopping"
            )
            assert np.array_equal(events_a, events_b)
    finally:
        runner._BINS_PER_CHUNK = original_chunk


def test_a_finished_run_is_measured_and_exported():
    """§5 then §8: export runs after measurement and carries the run's m̂."""
    cfg = config.load(BASELINE_CONFIG)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "run"
        spec = _spec(folder)
        runner.execute_run(root, cfg, spec, root / "STOP")

        for name in ("series.npz", "events.i64", "snapshot.npz",
                     "measurement.json", "structure_report.json", export.VIZ_NAME):
            assert (folder / name).is_file(), f"missing {name}"

        import json

        # §14 E9: the §4.4 structural report is in every run folder.
        structure = json.loads((folder / "structure_report.json").read_text(encoding="utf-8"))
        topology = structure["topology"]
        assert min(int(k) for k in topology["degree_histogram"]) >= 3
        for key in ("clustering_coefficient", "clustering_coefficient_null_mean",
                    "mean_shortest_path", "mean_shortest_path_null_mean"):
            assert topology[key] > 0
        assert topology["null_realisations"] == 5
        lengths = structure["thread_length_by_provenance"]
        assert lengths["local"]["count"] + lengths["long"]["count"] == 3 * spec.n0
        assert "points_needing_widening" in structure["geometry"]
        assert "region_populations" in structure["geometry"]
        assert "rounding_error" in structure["lines"]
        assert "unconnected_chord_fraction" in structure["interior"]

        measured = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))
        assert measured["reportable"] is False, "a dev run must never be reportable"
        assert "branching_ratio" in measured
        assert "undriven_tail" in measured
        assert "collapsed stub" in measured["undriven_tail"]["energy_note"], (
            "§14 E6: say how stored energy is computed wherever it is reported"
        )
        # §14.2 (OQ-55): every report of the interval states its measured coverage.
        assert measured["branching_ratio"]["ci_note"] == (
            "nominal 95% interval; measured coverage about 93% (E7 re-run)"
        )
        # §14.2 (OQ-54) and OQ-59: the tail- and internal-class rounding shares are in
        # every run's summary, as warnings, never as failures.
        for name in ("tail", "internal"):
            entry = measured["rounding"][name]
            assert entry["share_of_pieces_over_threshold"] == (
                structure["lines"]["rounding_error"][name]["fraction_over_threshold"]
            )
            assert entry["warning_fires"] == (
                entry["share_of_pieces_over_threshold"] > entry["warning_limit"]
            )

        # §5.3: 20 circular-shift surrogates per run, each with its m-hat.
        surrogates = measured["surrogates"]
        assert surrogates["n_surrogates"] == 20 and len(surrogates["m_hat"]) == 20
        assert surrogates["seed"] == spec.seed + runner._SURROGATE_SEED_OFFSET
        assert "passing_the_criterion_5_test" not in surrogates, (
            "avalanche statistics are for slow-drive runs only (§5.2)"
        )
        assert measured["bins_driven"] < measured["bins_total"]

        viz = json.loads((folder / export.VIZ_NAME).read_text(encoding="utf-8"))
        assert viz["format"] == "sage-viz-1"
        assert len(viz["points"]) == spec.n0
        assert viz["m_hat"] is not None
        assert len(viz["point_type"]) == spec.n0, "§13.1: the type hook is exported"
        assert viz["subsampled"]["points"] is False


def test_the_undriven_tail_really_stops_the_pokes():
    """§6: pokes stop at the end of the driven bins, and the tail runs on."""
    cfg = config.load(BASELINE_CONFIG)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "run"
        spec = _spec(folder)
        runner.execute_run(root, cfg, spec, root / "STOP")

        series = _series(folder)
        status = runner.read_status(folder)
        driven = status["driven_limit"]
        assert int(series["poked"][driven:].sum()) == 0, "a poke landed in the undriven tail"
        assert int(series["poked"][:driven].sum()) > 0, "no pokes at all during the drive"


def test_the_dashboard_is_written_and_says_nothing_it_should_not():
    """§13.1: presentation only, self-contained, refreshes itself."""
    cfg = config.load(BASELINE_CONFIG)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "run"
        spec = _spec(folder)
        runner.execute_run(root, cfg, spec, root / "STOP")

        path = dashboard.write_dashboard(root, cfg, [spec])
        assert path.is_file()
        page = path.read_text(encoding="utf-8")
        assert "http-equiv=\"refresh\"" in page
        assert "runs done" in page.lower()
        assert "<svg" in page, "the activity chart and network picture should be inline"
        assert "http://" not in page and "https://" not in page, (
            "the dashboard must work with no network"
        )


def test_max_parallel_follows_d1():
    """§13 D1: min(cap, physical cores - 1), and never less than one."""
    cfg = config.load(BASELINE_CONFIG)
    cap = config.require(cfg, "run.max_parallel_cap")
    limit = runner.max_parallel(cfg)
    assert 1 <= limit <= cap


def test_the_pilot_queue_matches_phase_a():
    """§6 Phase A: 23 G values from 0.5 to 6.0 in steps of 0.25, both modes, seed 0."""
    cfg = config.load(BASELINE_CONFIG)
    specs = runner.build_pilot_queue(cfg, dev=True)
    assert len(specs) == 46
    gains = sorted({s.gain for s in specs})
    assert len(gains) == 23
    assert gains[0] == 0.5 and gains[-1] == 6.0
    assert {s.mode for s in specs} == {"excitable", "linear"}
    assert all(s.n0 == 2000 for s in specs)
    assert all(s.seed == 0 for s in specs)
    assert all(not s.reportable for s in specs), "the pilot never counts toward §7"
    assert all(not s.early_stop for s in specs), "§13 D3b does not apply to the pilot"
    assert all(s.tail_bins == 1000 for s in specs), (
        "§14 E8: every pilot run ends with a 1,000-bin undriven tail"
    )
    assert all(s.bins_after_transient == 5000 for s in specs)


def test_the_structure_report_does_not_change_the_run():
    """§14 E9 is reporting only: the same run with and without it is identical."""
    cfg = config.load(BASELINE_CONFIG)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        with_report = root / "with"
        runner.execute_run(root, cfg, _spec(with_report), root / "STOP")

        original = runner.write_structure_report
        runner.write_structure_report = lambda *a, **k: None  # type: ignore[assignment]
        try:
            without = root / "without"
            runner.execute_run(root, cfg, _spec(without), root / "STOP")
        finally:
            runner.write_structure_report = original

        assert not (without / "structure_report.json").exists()
        series_a, series_b = _series(with_report), _series(without)
        for name in series_a:
            assert np.array_equal(series_a[name], series_b[name]), name
        assert np.array_equal(runner.read_events(with_report), runner.read_events(without))


def test_the_pilot_guard_is_released():
    """§14.1: the guard on `plan --phase A` goes once OQ-49 and OQ-50 are built in."""
    assert runner._PILOT_BLOCKED_BY == ()


SCALED_GAINS = [2.0, 3.5, 6.0]


def _linear_spec(folder: Path, gain: float, scaled=None) -> runner.RunSpec:
    return runner.RunSpec(
        run_id=f"lin{gain:g}", leg="test", n0=300, gain=gain, mode="linear", seed=3,
        r_poke=20.0, bins_after_transient=180, tail_bins=40,
        early_stop=False, dev=True, folder=str(folder), reportable=False,
        scaled_gains=list(scaled or []),
    )


def test_a_scaled_linear_run_gives_the_same_outputs_as_direct_runs():
    """§14 F1(b), (c): per-G outputs in the format of a direct run, and equal to it."""
    import json

    cfg = config.load(BASELINE_CONFIG)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        scaled = root / "scaled_run"
        final = runner.execute_run(root, cfg, _linear_spec(scaled, 1.0, SCALED_GAINS),
                                   root / "STOP")
        assert final["state"] == "done"
        index = json.loads((scaled / "measurement.json").read_text(encoding="utf-8"))
        assert index["gains"] == SCALED_GAINS

        threshold_events = 0
        for gain in SCALED_GAINS:
            direct = root / f"direct_{gain:g}"
            runner.execute_run(root, cfg, _linear_spec(direct, gain), root / "STOP")
            mine = runner.scaled_folder(scaled, gain)

            events_direct = runner.read_events(direct)
            events_scaled = runner.read_events(mine)
            assert np.array_equal(events_scaled, events_direct), f"G={gain}: events differ"
            threshold_events += int(np.sum(events_direct[:, 2] == 0))

            a, b = _series(direct), _series(mine)
            assert set(a) == set(b), "same arrays as a direct run"
            for name in ("activity", "poked", "blocked", "per_region"):
                assert np.array_equal(a[name], b[name]), f"G={gain}: {name} differs"
            assert int(a["blocked"].sum()) == 0, "linear pokes are never blocked (F1a)"
            assert np.allclose(b["energy"], a["energy"], rtol=1e-9, atol=0.0), (
                f"G={gain}: stored energy is not G^2 times the G = 1 value"
            )

            m_direct = json.loads((direct / "measurement.json").read_text(encoding="utf-8"))
            m_scaled = json.loads((mine / "measurement.json").read_text(encoding="utf-8"))
            for key in ("G", "mode", "bins_total", "bins_driven", "events_total",
                        "events_poked", "mean_firing_fraction", "per_region_events",
                        "rounding", "surrogates"):
                assert m_scaled[key] == m_direct[key], (gain, key)
            assert m_scaled["branching_ratio"] == m_direct["branching_ratio"]
            tail_d, tail_s = m_direct["undriven_tail"], m_scaled["undriven_tail"]
            assert tail_s["firing_persistence_bins"] == tail_d["firing_persistence_bins"]
            assert tail_s["energy_persistence_bins"] == tail_d["energy_persistence_bins"]
        assert threshold_events > 0, "no threshold events at any G; nothing was compared"


def test_a_scaled_run_stops_and_resumes_exactly():
    """§13 D1 holds for the scaled run too: its per-G rest counters are in the snapshot."""
    cfg = config.load(BASELINE_CONFIG)
    original_chunk = runner._BINS_PER_CHUNK
    runner._BINS_PER_CHUNK = SMALL_CHUNK
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            straight = root / "straight"
            _run(root, cfg, _linear_spec(straight, 1.0, SCALED_GAINS))

            interrupted = root / "interrupted"
            spec = _linear_spec(interrupted, 1.0, SCALED_GAINS)
            partial = _run(root, cfg, spec, stop_after_chunks=2)
            assert partial["state"] == "stopped"
            resumed = _run(root, cfg, spec)
            assert resumed["state"] == "done"

            a, b = _series(straight), _series(interrupted)
            for name in a:
                assert np.array_equal(a[name], b[name]), name
            for gain in SCALED_GAINS:
                assert np.array_equal(
                    runner.read_events(runner.scaled_folder(straight, gain)),
                    runner.read_events(runner.scaled_folder(interrupted, gain)),
                ), gain
    finally:
        runner._BINS_PER_CHUNK = original_chunk


def test_a_slow_drive_run_reports_surrogates_and_duration_fits():
    """§5.2, §5.3: avalanche sizes, durations (reported only) and 20 surrogates."""
    import json

    cfg = config.load(BASELINE_CONFIG)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "slow"
        spec = runner.RunSpec(
            run_id="slow", leg="test", n0=300, gain=2.2, mode="excitable", seed=3,
            r_poke=config.require(cfg, "run.slow_drive_r_poke"), bins_after_transient=900,
            tail_bins=40, early_stop=False, dev=True, folder=str(folder), reportable=False,
        )
        runner.execute_run(root, cfg, spec, root / "STOP")
        measured = json.loads((folder / "measurement.json").read_text(encoding="utf-8"))

        assert "avalanches" in measured
        durations = measured["avalanche_durations"]
        assert "reported_only" in durations
        assert "passes_criterion_5_test" not in durations, "durations feed no criterion"
        surrogates = measured["surrogates"]
        assert len(surrogates["m_hat"]) == 20
        assert 0 <= surrogates["passing_the_criterion_5_test"] <= 20
        assert surrogates["at_most_one_passes"] == (
            surrogates["passing_the_criterion_5_test"] <= 1
        )

        # Reproducible: the surrogate stream is seeded from the run's seed.
        events = runner.read_events(folder)
        status = runner.read_status(folder)
        frozen = runner.get_reference_constants(root, cfg, spec.n0)
        again = runner._surrogate_summary(
            cfg, spec, events, frozen["bin_steps"], status["driven_limit"], True
        )
        assert again == surrogates


def test_surrogates_keep_every_points_event_count_in_the_driven_window():
    """§5.3 through the runner's own wiring: counts kept, timing destroyed."""
    from sage import measure

    rng = np.random.default_rng(5)
    n_points, driven, bin_steps = 30, 200, 7
    points = rng.integers(0, n_points, size=4000)
    steps = rng.integers(0, (driven + 50) * bin_steps, size=4000)  # some fall in the tail
    events = np.stack([points, steps, np.zeros(4000, dtype=np.int64)], axis=1)
    bins = events[:, 1] // bin_steps
    inside = bins < driven
    series = measure.circular_shift_surrogates(
        events[inside, 0], bins[inside], driven, n_points, 4, seed=1
    )
    for surrogate in series:
        assert surrogate.shape == (driven,)
        assert int(surrogate.sum()) == int(inside.sum()), "tail events must not be shuffled in"


# --------------------------------------------------------------------------
# Phase C: the stiffness draw and the staged queue (§6; §14 E5, F1-F4)
# --------------------------------------------------------------------------

GRID = [1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.3]


def _phase_c_config():
    return config.apply_overrides(config.load(BASELINE_CONFIG), {"run.final_grid": GRID})


def test_the_c4_stiffness_draw_changes_stiffness_and_nothing_else():
    """§6 C4: interior regions uniform in [0.5, 2.0], once per seed; the rest stay 1.0."""
    cfg = config.apply_overrides(config.load(BASELINE_CONFIG), {"points.n0": 300})
    frozen = runner.reference_constants(cfg, 300)

    def substrate(seed, heterogeneous):
        spec = runner.RunSpec(
            run_id="x", leg="test", n0=300, gain=2.0, mode="excitable", seed=seed,
            r_poke=20.0, bins_after_transient=10, tail_bins=0, early_stop=False, dev=True,
            heterogeneous=heterogeneous,
        )
        return runner.build_substrate(runner._run_config(cfg, spec), spec, frozen)

    plain, plain_inter, plain_table = substrate(1, False)
    mixed, mixed_inter, mixed_table = substrate(1, True)
    again, _, _ = substrate(1, True)
    other, _, _ = substrate(2, True)

    names = list(mixed.region_names)
    for index, name in enumerate(names):
        if name in ("input", "output_L", "output_R"):
            assert mixed.region_stiffness[index] == 1.0, name
        else:
            assert 0.5 <= mixed.region_stiffness[index] <= 2.0, name
    interior = [i for i, n in enumerate(names) if n.startswith("interior")]
    assert len(set(mixed.region_stiffness[interior].tolist())) == len(interior)
    assert np.array_equal(mixed.region_stiffness, again.region_stiffness), "once per seed"
    assert not np.array_equal(mixed.region_stiffness, other.region_stiffness)

    # Same seed, same substrate: only the stiffness, and what follows from it, moves.
    assert np.array_equal(plain.points, mixed.points)
    assert np.array_equal(plain.threads, mixed.threads)
    assert np.array_equal(plain_inter.chord_origin, mixed_inter.chord_origin)
    assert np.array_equal(plain_inter.contact_chords, mixed_inter.contact_chords)
    assert np.array_equal(plain_inter.contact_s, mixed_inter.contact_s)
    assert np.array_equal(plain_table.piece_length, mixed_table.piece_length)
    assert not np.array_equal(plain_table.piece_stiffness, mixed_table.piece_stiffness)
    assert (mixed_table.dt, mixed_table.bin_steps, mixed_table.n_ref) == (
        plain_table.dt, plain_table.bin_steps, plain_table.n_ref
    ), "the frozen clock is reused for the heterogeneity leg (§4.10)"
    assert mixed.stats["region_stiffness"]["input"] == 1.0


def test_c1_and_c3_queues_follow_the_plan():
    """§14 E5, F1, §13 D3b, D3c; §14.2: seeds 1-3, 20,000 bins, linear by scaling."""
    cfg = _phase_c_config()
    c1 = runner.build_c1_queue(cfg, dev=False)
    excitable = [s for s in c1 if s.mode == "excitable"]
    linear = [s for s in c1 if s.mode == "linear"]
    assert len(excitable) == 3 * len(GRID) and len(linear) == 3
    assert {s.seed for s in c1} == {1, 2, 3}
    assert all(s.n0 == 5000 and s.r_poke == 20.0 for s in c1)
    assert all(s.bins_after_transient == 20000 and s.tail_bins == 2000 for s in c1), "§15.3 U3"
    assert all(s.early_stop for s in excitable), "§13 D3b applies to C1"
    assert all(s.scaled_gains == GRID and s.gain == 1.0 and not s.early_stop for s in linear)
    assert all(s.reportable and not s.dev and not s.heterogeneous for s in c1)
    assert len({s.run_id for s in c1}) == len(c1)

    c3 = runner.build_c3_queue(cfg, dev=False)
    assert len(c3) == 3 * len(GRID)
    assert all(s.n0 == 2000 and s.mode == "excitable" and not s.early_stop for s in c3)


def _record(tail_class, saturated=False):
    return {"tail_class": tail_class, "saturated": saturated, "m_direct": None,
            "m_hat": None, "firing_fraction": 0.01, "self_sustaining": False}


D, S, H = "dies", "slow_fade", "holds"


def test_the_window_is_the_slow_fade_band():
    """§15.2 T1, T3 draft criterion 1: tail fades slowly, not saturated."""
    classes = {1.6: D, 1.7: D, 1.8: S, 1.9: S, 2.0: H, 2.1: H, 2.2: H, 2.3: H}
    table = {g: _record(c, saturated=g >= 2.2) for g, c in classes.items()}
    assert runner.window_indices(GRID, table) == [2, 3]
    assert runner.window_centre(GRID, table) == (1.8 + 1.9) / 2
    assert runner.band_indices(len(GRID), {2, 3}) == [0, 1, 2, 3, 4, 5], "clipped at the grid"
    assert runner.window_indices(GRID, {g: _record(D) for g in GRID}) == []
    assert runner.window_centre(GRID, {g: _record(D) for g in GRID}) is None
    assert not runner.in_window(_record(S, saturated=True)), "a saturated run is never inside"
    assert runner.dies(_record(D)) and not runner.dies(_record(D, saturated=True))
    assert runner.holds_or_saturated(_record(H)) and runner.holds_or_saturated(_record(D, True))

    split = dict(table)
    split[2.1] = _record(S)
    assert runner.window_indices(GRID, split) == [], "not one contiguous range: no window"
    assert runner.window_centre(GRID, split) is None


def test_a_seed_whose_slow_fade_values_are_split_has_no_window():
    """PREREGISTRATION.md §2.5, §3 criterion 1: the slow-fade G must form one contiguous
    range. A seed whose slow-fade values are split has no C1 window, like a seed with
    no slow-fade value, and adds nothing to the union of C1 windows that C2, C4 and
    C3MAX start from (§2.4). The round-1 pattern of 22 Oct 2026 on the test grid."""
    split = {1.6: S, 1.7: D, 1.8: S, 1.9: H, 2.0: H, 2.1: H, 2.2: H, 2.3: H}
    no_slow = {1.6: D, 1.7: D, 1.8: D, 1.9: D, 2.0: H, 2.1: H, 2.2: H, 2.3: H}
    window = {1.6: D, 1.7: D, 1.8: D, 1.9: S, 2.0: H, 2.1: H, 2.2: H, 2.3: H}
    by_seed = {1: no_slow, 2: window, 3: split}
    tables = {seed: {g: _record(c) for g, c in classes.items()}
              for seed, classes in by_seed.items()}
    assert runner.window_indices(GRID, tables[3]) == []
    assert runner.window_indices(GRID, tables[1]) == []
    assert runner.window_indices(GRID, tables[2]) == [3]

    plan = runner.c2_band(GRID, tables)
    assert plan["windows"] == {1: [], 2: [1.9], 3: []}
    # seed 2's window +- 2 grid steps; seed 3's split values (1.6, 1.8) add nothing
    assert plan["band"] == [1.7, 1.8, 1.9, 2.0, 2.1]
    assert plan["diagnostics_only"] is False

    cfg = _phase_c_config()
    classes = {(seed, g): c for seed, cl in by_seed.items() for g, c in cl.items()}
    with tempfile.TemporaryDirectory() as tmp:
        c1 = _finished(runner.build_c1_queue(cfg, dev=True), classes, tmp)
        n_max = config.require(cfg, "run.n_max")
        n0 = config.require(cfg, "points.n0")
        for stage, size in (("C2", n0), ("C4", n0), ("C3MAX", n_max)):
            specs = [s for s in runner.plan_phase_c(stage, Path(tmp), cfg, c1, dev=True)
                     if not s.scaled_gains]
            assert sorted({s.gain for s in specs}) == [1.7, 1.8, 1.9, 2.0, 2.1], stage
            assert {s.seed for s in specs} == {1, 2, 3} and {s.n0 for s in specs} == {size}
            assert len(specs) == 3 * 5, stage


def test_criterion_4_centre_shift_per_doubling():
    """§15.2 T4: the window centre's shift per doubling of N0."""
    assert abs(runner.centre_shift_per_doubling(1.6, 2000, 1.4, 5000)
               - (-0.2 / np.log2(2.5))) < 1e-12
    assert abs(runner.centre_shift_per_doubling(1.4, 5000, 1.3, 20000) - (-0.05)) < 1e-12


def test_f2_band_and_the_t7_fallback():
    def seed(classes, saturated_from=99.0):
        return {g: _record(c, saturated=g >= saturated_from) for g, c in classes.items()}

    one = {1.6: D, 1.7: D, 1.8: S, 1.9: S, 2.0: H, 2.1: H, 2.2: H, 2.3: H}
    two = {1.6: D, 1.7: D, 1.8: D, 1.9: S, 2.0: S, 2.1: H, 2.2: H, 2.3: H}
    plan = runner.c2_band(GRID, {1: seed(one), 2: seed(two)})
    assert plan["windows"] == {1: [1.8, 1.9], 2: [1.9, 2.0]}
    assert plan["band"] == [1.6, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2]
    assert plan["diagnostics_only"] is False

    # No window anywhere (dies straight to holds): the 5 unsaturated G nearest the
    # seed-mean die-to-hold midpoint (§15.2 T7).
    cliff_a = {1.6: D, 1.7: D, 1.8: D, 1.9: H, 2.0: H, 2.1: H, 2.2: H, 2.3: H}  # mid 1.85
    cliff_b = {1.6: D, 1.7: D, 1.8: D, 1.9: D, 2.0: H, 2.1: H, 2.2: H, 2.3: H}  # mid 1.95
    plan = runner.c2_band(GRID, {1: seed(cliff_a), 2: seed(cliff_b)})
    assert plan["diagnostics_only"] is True
    assert runner.transition_midpoint(GRID, seed(cliff_a)) == (1.8 + 1.9) / 2
    assert plan["band"] == [1.7, 1.8, 1.9, 2.0, 2.1]  # nearest to 1.9
    # a G at which any seed is saturated is left out (§15.1 P4)
    plan = runner.c2_band(GRID, {1: seed(cliff_a, saturated_from=2.0), 2: seed(cliff_b)})
    assert plan["band"] == [1.6, 1.7, 1.8, 1.9]

    try:
        runner.c2_band(GRID, {1: seed({g: H for g in GRID})})
    except SystemExit as exc:
        assert "die-to-hold" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("no die-to-hold change: the fallback cannot be placed")


def test_c4_extension_follows_the_t7_band_rule():
    """§15.2 T7: lowest band G dies; highest band G holds or is saturated."""
    def table(low=D, high=H, high_sat=False):
        out = {g: _record(S) for g in GRID}
        out[1.7] = _record(low)
        out[2.0] = _record(high, saturated=high_sat)
        return out

    band = [1.7, 1.8, 1.9, 2.0]
    good = runner.c4_extension(GRID, band, {1: table(), 2: table(high=S, high_sat=True)})
    assert good["complete"] and good["add"] == []
    wider = runner.c4_extension(GRID, band, {1: table(), 2: table(low=S, high=S)})
    assert not wider["low_side_holds"] and not wider["high_side_holds"]
    assert wider["add"] == [1.6, 2.1, 2.2], "2 steps each side, clipped at the grid's low end"


def test_planning_adds_and_never_starts_a_phase_over():
    """Planning twice leaves every existing run and its folder alone."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "runs"
        runner.main(["plan", "--phase", "SMOKE", "--root", str(root)])
        first = runner.load_queue(root)
        runner.main(["plan", "--phase", "SMOKE", "--root", str(root)])
        second = runner.load_queue(root)
        assert [s.run_id for s in second] == [s.run_id for s in first]
        assert [s.folder for s in second] == [s.folder for s in first]


def test_phase_c_is_open_after_the_signoff_and_c2_c4_c3max_wait_for_c1():
    """§15.5, IC-18: the sign-off released reportable Phase C planning; C2, C4, C3MAX
    still wait for C1 (§14 F4)."""
    assert not runner._PHASE_C_BANDS_BLOCKED_BY
    assert not runner._PHASE_C_AWAITING_SIGNOFF, "released by the sign-off commit (§15.5)"
    cfg = _phase_c_config()
    for stage in ("C1", "C3"):
        specs = runner.plan_phase_c(stage, Path("."), cfg, [], dev=False)
        assert specs and all(s.reportable and not s.dev for s in specs)
    for dev in (False, True):
        for stage in ("C2", "C4", "C3MAX"):
            try:
                runner.plan_phase_c(stage, Path("."), cfg, [], dev=dev)
            except SystemExit as exc:
                assert "no C1 runs" in str(exc)
            else:  # pragma: no cover
                raise AssertionError(f"{stage} should have been refused without C1")
    c1 = runner.build_c1_queue(cfg, dev=True)
    for spec in c1:
        spec.folder = "does-not-exist"
    try:
        runner.plan_phase_c("C2", Path("."), cfg, c1, dev=True)
    except SystemExit as exc:
        assert "F4" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("C2 must wait until every C1 run has finished")


def _finished(specs, classes, root, saturated_from=99.0):
    """Give each spec a finished folder whose measurement holds the given tail class."""
    import json

    for spec in specs:
        folder = Path(root) / spec.run_id
        folder.mkdir(parents=True, exist_ok=True)
        spec.folder = str(folder)
        (folder / "status.json").write_text(json.dumps({"state": "done"}), encoding="utf-8")
        tail_class = (classes.get((spec.seed, spec.gain), classes.get(spec.gain, "dies"))
                      if not spec.scaled_gains else "dies")
        (folder / "measurement.json").write_text(json.dumps({
            "undriven_tail": {"class": tail_class},
            "saturation": {"saturated": spec.gain >= saturated_from},
            "m_direct": {"m": None}, "branching_ratio": {}, "mean_firing_fraction": 0.01,
        }), encoding="utf-8")
    return specs


def test_banded_legs_start_from_the_c1_window_and_extend_until_bracketed():
    """§15.3 U4: C2 and the N_max leg (and C4) -- window +- 2 steps, then 2-step rounds."""
    cfg = _phase_c_config()
    classes = {1.6: D, 1.7: D, 1.8: D, 1.9: S, 2.0: H, 2.1: H, 2.2: H, 2.3: H}
    with tempfile.TemporaryDirectory() as tmp:
        c1 = _finished(runner.build_c1_queue(cfg, dev=True), classes, tmp)
        n_max = config.require(cfg, "run.n_max")
        assert n_max == 10000, "§15.3 U4"
        first = runner.plan_phase_c("C3MAX", Path(tmp), cfg, c1, dev=True)
        assert {s.n0 for s in first} == {n_max} and {s.leg for s in first} == {"C3max"}
        assert sorted({s.gain for s in first}) == [1.7, 1.8, 1.9, 2.0, 2.1]
        c2 = runner.plan_phase_c("C2", Path(tmp), cfg, c1, dev=True)
        assert sorted({s.gain for s in c2 if not s.scaled_gains}) == [1.7, 1.8, 1.9, 2.0, 2.1]
        assert sum(1 for s in c2 if s.scaled_gains) == 3, "C2 linear by scaling, every grid G"

        # The N_max runs find the change lower: 1.7 does not die there, so the band
        # extends 2 grid steps downward (and only downward: 2.1 holds).
        lower = {1.7: S, 1.8: S, 1.9: H, 2.0: H, 2.1: H}
        done_first = _finished(first, lower, tmp)
        second = runner.plan_phase_c("C3MAX", Path(tmp), cfg, c1 + done_first, dev=True)
        assert sorted({s.gain for s in second}) == [1.6], "clipped at the grid's low end"
        # Bracketed: nothing more to add.
        done_second = _finished(second, {1.6: D}, tmp)
        third = runner.plan_phase_c("C3MAX", Path(tmp), cfg, c1 + done_first + done_second,
                                    dev=True)
        assert third == []


def test_no_c1_window_means_no_n_max_or_c4_band():
    cfg = _phase_c_config()
    cliff = {1.6: D, 1.7: D, 1.8: D, 1.9: H, 2.0: H, 2.1: H, 2.2: H, 2.3: H}
    cliff[(3, 1.9)] = D  # seed 3 changes one step later: mean midpoint (1.85+1.85+1.95)/3
    with tempfile.TemporaryDirectory() as tmp:
        c1 = _finished(runner.build_c1_queue(cfg, dev=True), cliff, tmp)
        for stage in ("C3MAX", "C4"):
            try:
                runner.plan_phase_c(stage, Path(tmp), cfg, c1, dev=True)
            except SystemExit as exc:
                assert "criterion 1 fails" in str(exc)
            else:  # pragma: no cover
                raise AssertionError(f"{stage} has no band without a C1 window")
        c2 = runner.plan_phase_c("C2", Path(tmp), cfg, c1, dev=True)
        # §15.3 U5: the 5 grid G nearest the seed-mean die-to-hold midpoint (1.8833)
        assert sorted({s.gain for s in c2 if not s.scaled_gains}) == [1.7, 1.8, 1.9, 2.0, 2.1]


def test_phase_c_c1_and_c3_plan_the_preregistered_runs():
    """PREREGISTRATION.md §8: on the baseline config (the frozen 23-value grid), C1 is
    69 excitable runs + 3 scaled linear runs, and C3 at N0 = 2,000 is 69 runs. Planned
    here as development runs; the stage names are required (§14 F4)."""
    with tempfile.TemporaryDirectory() as tmp:
        runner.main(["plan", "--phase", "C1", "--root", tmp, "--dev"])
        runner.main(["plan", "--phase", "C3", "--root", tmp, "--dev"])
        queue = runner.load_queue(Path(tmp))
    grid = runner.final_grid(config.load(BASELINE_CONFIG))
    assert len(grid) == 23, "Grid B (§15.3 U6)"
    c1 = [s for s in queue if s.leg == "C1"]
    c3 = [s for s in queue if s.leg == "C3"]
    assert sum(1 for s in c1 if s.mode == "excitable") == 69
    assert sum(1 for s in c1 if s.scaled_gains) == 3
    assert {s.n0 for s in c1} == {5000}, "§13 D3c"
    assert len(c3) == 69 and {s.n0 for s in c3} == {2000}
    assert {s.seed for s in queue} == {1, 2, 3}, "§14 E5"
    try:
        runner.main(["plan", "--phase", "C", "--root", tempfile.mkdtemp()])
    except SystemExit as exc:
        assert "C3MAX" in str(exc), "the stages are named"
    else:  # pragma: no cover
        raise AssertionError("an unknown phase should have been refused")

