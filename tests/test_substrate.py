"""Geometry, chord interiors and the piece table.

CLAUDE.md v2 §4.2–§4.6, §9, as amended by §13 D2, D4, D6, D7 and §14 E1, E2, E3.

The §9 checks covered here: every point has the core of three; every point has
at least 3 connected threads; every chord lies inside its ball; every piece
length > 0; the δ calibration hits its target within 2%; the rounding-error
report is produced.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import config, geometry, interior, lines  # noqa: E402
from sage_testkit import BASELINE_CONFIG, assert_raises  # noqa: E402

N_SMALL = 400
SEED = 999

_CACHE: dict[tuple, tuple] = {}


def _substrate(n0: int = N_SMALL, seed: int = SEED, **overrides):
    key = (n0, seed, tuple(sorted(overrides.items())))
    if key not in _CACHE:
        base = {"points.n0": n0, "firing.G": 1.0}
        base.update(overrides)
        cfg = config.apply_overrides(config.load(BASELINE_CONFIG), base)
        rng = np.random.default_rng(seed)
        geom = geometry.build_geometry(cfg, rng)
        inter = interior.build_interior(geom, cfg, rng)
        table = lines.build_lines(geom, inter, cfg)
        _CACHE[key] = (cfg, geom, inter, table)
    return _CACHE[key]


# --------------------------------------------------------------------------
# Geometry (§4.2–§4.4)
# --------------------------------------------------------------------------


def test_points_lie_inside_the_arena():
    _, geom, _, _ = _substrate()
    assert np.linalg.norm(geom.points, axis=1).max() <= 1.0 + 1e-12


def test_every_point_has_at_least_min_degree_threads():
    cfg, geom, _, _ = _substrate()
    assert geom.degrees().min() >= config.require(cfg, "topology.min_degree")


def test_no_self_loops_and_no_duplicate_threads():
    _, geom, _, _ = _substrate()
    assert np.all(geom.threads[:, 0] != geom.threads[:, 1])
    assert len({(int(a), int(b)) for a, b in geom.threads}) == geom.n_threads


def test_thread_count_is_k_local_times_points():
    cfg, geom, _, _ = _substrate()
    assert geom.n_threads == config.require(cfg, "topology.k_local") * geom.n_points


def test_measured_d_nn_is_close_to_the_closed_form():
    """§4.3: 10% relative tolerance, a warning rather than a failure."""
    _, geom, _, _ = _substrate()
    assert geom.stats["d_nn_relative_error"] < 0.10
    assert geom.stats["d_nn_within_tolerance"] is True


def test_geometry_is_reproducible_from_its_seed():
    cfg = config.apply_overrides(config.load(BASELINE_CONFIG), {"points.n0": 200})
    a = geometry.build_geometry(cfg, np.random.default_rng(5))
    b = geometry.build_geometry(cfg, np.random.default_rng(5))
    assert np.array_equal(a.points, b.points)
    assert np.array_equal(a.threads, b.threads)
    assert np.array_equal(a.point_type, b.point_type)


def test_region_centres_are_independent_of_the_run_seed():
    cfg = config.load(BASELINE_CONFIG)
    names_a, centres_a = geometry.region_centres(cfg)
    names_b, centres_b = geometry.region_centres(cfg)
    assert names_a == names_b
    assert np.array_equal(centres_a, centres_b)
    assert len(names_a) == 3 + config.require(cfg, "regions.n_interior")


def test_every_point_belongs_to_its_nearest_centre():
    _, geom, _, _ = _substrate()
    d = np.linalg.norm(geom.points[:, None, :] - geom.region_centres[None, :, :], axis=2)
    assert np.array_equal(np.argmin(d, axis=1), geom.region_id)


def test_long_threads_are_a_provenance_flag_not_a_length():
    _, geom, _, _ = _substrate()
    assert 0 < geom.stats["fraction_long"] < 0.2
    assert geom.stats["thread_length_mean_long"] > geom.stats["thread_length_mean_local"]


# --------------------------------------------------------------------------
# Chord interior (§4.5, §13 D6, §14 E1, E2, E3)
# --------------------------------------------------------------------------


def test_every_chord_lies_inside_its_ball():
    """§9. Both endpoints of every chord sit on its point's sphere of radius r_p."""
    _, geom, inter, _ = _substrate()
    centres = geom.points[inter.chord_point]
    for sign in (-1.0, 1.0):
        end = inter.chord_origin + sign * inter.chord_half[:, None] * inter.chord_dir
        radius = np.linalg.norm(end - centres, axis=1)
        assert np.allclose(radius, inter.r_p, atol=1e-9)


def test_chord_offset_respects_rho_max():
    cfg, geom, inter, _ = _substrate()
    rho_max = config.require(cfg, "point_interior.rho_max")
    offset = inter.chord_origin - geom.points[inter.chord_point]
    assert np.linalg.norm(offset, axis=1).max() <= rho_max * inter.r_p + 1e-12
    assert np.abs(np.einsum("ij,ij->i", offset, inter.chord_dir)).max() < 1e-9


def test_every_point_has_the_core_of_three():
    """§1a A4, §9. Three chords per point, mutually touching."""
    cfg, geom, inter, _ = _substrate()
    core_size = config.require(cfg, "point_interior.core_size")
    expected_pairs = core_size * (core_size - 1) // 2

    core = inter.contact_chords[inter.contact_core]
    per_point = np.bincount(inter.chord_point[core[:, 0]], minlength=geom.n_points)
    assert np.all(per_point == expected_pairs)

    assert inter.core_chords.shape == (geom.n_points, core_size)
    for pt in range(min(geom.n_points, 50)):
        chosen = set(int(c) for c in inter.core_chords[pt])
        assert len(chosen) == core_size
        assert set(inter.chord_point[inter.core_chords[pt]].tolist()) == {pt}
        mine = core[inter.chord_point[core[:, 0]] == pt]
        assert {(int(min(a, b)), int(max(a, b))) for a, b in mine} == {
            (min(x, y), max(x, y))
            for i, x in enumerate(sorted(chosen))
            for y in sorted(chosen)[i + 1 :]
        }


TOLERANCE = 1e-12  # float tolerance for the §14 E3 distance checks


def _check_e3_invariants(inter, table):
    """§14 E3, on one built substrate. Returns nothing; asserts."""
    # Every contact point is at least s_min from its chord's ends.
    for side in (0, 1):
        chord = inter.contact_chords[:, side]
        s_pos = inter.contact_s[:, side]
        length = 2.0 * inter.chord_half[chord]
        assert s_pos.min() >= inter.s_min - TOLERANCE, (
            f"a contact sits {s_pos.min():.3e} from a chord's exit, below s_min={inter.s_min:.3e}"
        )
        assert (length - s_pos).min() >= inter.s_min - TOLERANCE

    # Every pair of contacts on one chord is at least s_min apart: core and extra alike.
    chord_all = inter.contact_chords.reshape(-1)
    s_all = inter.contact_s.reshape(-1)
    order = np.lexsort((s_all, chord_all))
    same_chord = chord_all[order][1:] == chord_all[order][:-1]
    spacing = np.diff(s_all[order])[same_chord]
    assert spacing.min() >= inter.s_min - TOLERANCE, (
        f"two contacts on one chord are {spacing.min():.3e} apart, below s_min"
    )

    # Every internal and tail piece is at least s_min long.
    for cls in (lines.CLASS_INTERNAL, lines.CLASS_TAIL):
        lengths = table.piece_length[table.piece_class == cls]
        assert lengths.min() >= inter.s_min - TOLERANCE, (
            f"a {lines.PIECE_CLASSES[cls]} piece is {lengths.min():.3e} long, below s_min"
        )


def test_e3_spacing_invariants_hold():
    """§14 E3: contacts keep s_min from chord ends and from each other; pieces >= s_min."""
    _, _, inter, table = _substrate()
    _check_e3_invariants(inter, table)


def test_no_seed_aborts_and_every_seed_keeps_the_invariants():
    """§14 E3: no aborts. The seeds that aborted under §13 D5 are among these.

    The full matrix (seeds 0-19 at 2,000 and 5,000; 0-3 and 999 at 20,000 and
    40,000) is run by scripts/e3_build_matrix.py, which makes the same checks.
    """
    _, _, reference, _ = _substrate()
    for seed in range(12):
        cfg = config.apply_overrides(
            config.load(BASELINE_CONFIG), {"points.n0": N_SMALL, "firing.G": 1.0}
        )
        rng = np.random.default_rng(seed)
        geom = geometry.build_geometry(cfg, rng)
        inter = interior.build_interior(geom, cfg, rng, delta=reference.delta)
        table = lines.build_lines(geom, inter, cfg)
        _check_e3_invariants(inter, table)


def test_the_core_placement_is_reported():
    """§14 E1: core-gap distribution, share on a trim line, adjustments; §14.1: coins."""
    _, geom, inter, _ = _substrate()
    quantiles = inter.stats["core_gap_over_r_p"]
    assert quantiles["q000"] <= quantiles["q050"] <= quantiles["q100"]
    assert inter.stats["core_contacts"] == 3 * geom.n_points
    assert inter.stats["core_chords"] == 3 * geom.n_points
    for key in ("core_contact_ends_on_trim_line", "core_contact_ends_on_trim_line_as_placed",
                "core_contacts_touching_a_trim_line"):
        assert 0.0 < inter.stats[key] < 1.0
    assert 0 < inter.stats["core_coin_flips"] <= inter.stats["core_spacing_adjustments"]
    assert "core_redraw_attempts" not in inter.stats, "§14 E1: no redraws"
    assert "extras_rejected_at_chord_end" not in inter.stats, "§14 E2 replaces that rule"


def test_chord_offsets_are_drawn_once():
    """§14 E1: no redraws. The chords are exactly what one draw from the seed gives."""
    cfg, geom, inter, _ = _substrate()
    rng = np.random.default_rng(SEED)
    geometry.build_geometry(cfg, rng)  # advance the stream past the geometry
    r_p = inter.r_p
    rho_max = config.require(cfg, "point_interior.rho_max")
    _, _, origin, direction, half, _ = interior.build_chords(geom, r_p, rho_max, rng)
    assert np.array_equal(origin, inter.chord_origin)
    assert np.array_equal(half, inter.chord_half)
    assert np.array_equal(direction, inter.chord_dir)


def _spacing_case(first, second, half_trim=1.0, s_min=0.1, seed=0):
    """Two core contacts on chord 0 at ``first`` and ``second``; chords 1, 2 hold the partners."""
    pair_chords = np.array([[0, 1], [0, 2], [1, 2]])
    pair_t = np.array([[first, -0.5], [second, 0.5], [0.5, -0.5]])
    gap = np.array([0.01, 0.02, 0.03])
    core_mask = np.array([True, True, True])
    info = interior._space_core_contacts(
        pair_chords, pair_t, gap, core_mask, np.full(3, half_trim), s_min, 1.0,
        np.random.default_rng(seed),
    )
    return pair_t, info


def test_core_spacing_follows_e1():
    """§14 E1: closer than s_min -> moved apart symmetrically to exactly s_min, order kept."""
    # Far enough apart: untouched.
    pair_t, info = _spacing_case(0.2, 0.5)
    assert pair_t[0, 0] == 0.2 and pair_t[1, 0] == 0.5
    assert info["core_spacing_adjustments"] == 0 and info["core_coin_flips"] == 0

    # Too close: symmetric about the midpoint 0.31, order kept, partners untouched.
    pair_t, info = _spacing_case(0.30, 0.32)
    assert abs(pair_t[0, 0] - 0.26) < 1e-15 and abs(pair_t[1, 0] - 0.36) < 1e-15
    assert pair_t[0, 1] == -0.5 and pair_t[1, 1] == 0.5, "each chord is handled on its own"
    assert info["core_spacing_adjustments"] == 1 and info["core_coin_flips"] == 0

    # The same two, the other way round: the order along the chord is still kept.
    pair_t, _ = _spacing_case(0.32, 0.30)
    assert abs(pair_t[0, 0] - 0.36) < 1e-15 and abs(pair_t[1, 0] - 0.26) < 1e-15

    # Near the trim line: both are shifted back inside together.
    pair_t, _ = _spacing_case(0.97, 1.0)
    assert abs(pair_t[1, 0] - 1.0) < 1e-15 and abs(pair_t[0, 0] - 0.9) < 1e-15
    pair_t, _ = _spacing_case(-1.0, -0.99)
    assert abs(pair_t[0, 0] + 1.0) < 1e-15 and abs(pair_t[1, 0] + 0.9) < 1e-15


def test_coinciding_core_contacts_are_settled_by_a_fair_coin():
    """§14.1 (OQ-49): the coin decides who takes the outer place; the other goes s_min in."""
    outer_first = 0
    trials = 400
    for seed in range(trials):
        pair_t, info = _spacing_case(1.0, 1.0, seed=seed)
        assert info["core_coin_flips"] == 1 and info["core_spacing_adjustments"] == 1
        places = sorted([pair_t[0, 0], pair_t[1, 0]])
        assert abs(places[1] - 1.0) < 1e-15, "the outer place is the trim line itself"
        assert abs(places[0] - 0.9) < 1e-15, "the other goes s_min inward"
        outer_first += int(pair_t[0, 0] > pair_t[1, 0])
    assert 0.4 * trials < outer_first < 0.6 * trials, f"not a fair coin: {outer_first}/{trials}"

    # At the other trim line the outer place is the lower one.
    pair_t, _ = _spacing_case(-1.0, -1.0, seed=1)
    places = sorted([pair_t[0, 0], pair_t[1, 0]])
    assert abs(places[0] + 1.0) < 1e-15 and abs(places[1] + 0.9) < 1e-15

    # The same seed gives the same build.
    a, _ = _spacing_case(1.0, 1.0, seed=7)
    b, _ = _spacing_case(1.0, 1.0, seed=7)
    assert np.array_equal(a, b)


def test_the_coin_count_matches_the_coinciding_pairs_in_a_real_build():
    _, _, inter, _ = _substrate()
    assert inter.stats["core_coin_flips_fraction_of_core_chords"] < 0.10
    assert inter.stats["core_spacing_adjustments_fraction_of_core_chords"] < 0.30


def test_every_point_has_at_least_three_connected_threads():
    cfg, _, inter, _ = _substrate()
    core_size = config.require(cfg, "point_interior.core_size")
    assert inter.stats["connected_threads_per_point_min"] >= core_size


def test_delta_calibration_hits_its_target():
    """§4.5, §9: mean contacts per point equals mean threads per point within 2%."""
    cfg, geom, inter, _ = _substrate()
    tolerance = config.require(cfg, "point_interior.delta_tolerance")
    assert inter.stats["converged"] is True
    target = 2.0 * geom.n_threads / geom.n_points
    assert abs(inter.stats["mean_contacts_per_point"] - target) <= tolerance * target


def test_a_frozen_delta_is_reused_rather_than_recalibrated():
    cfg, geom, inter, _ = _substrate()
    again = interior.build_interior(geom, cfg, np.random.default_rng(SEED), delta=inter.delta)
    assert again.delta == inter.delta
    assert again.stats["reused_frozen_delta"] is True


def test_extra_contacts_respect_the_spacing_floor():
    """§13 D6, §14 E2: no extra lands within s_min of a contact already on that chord."""
    _, _, inter, _ = _substrate()
    on_chord: dict[int, list[tuple[float, bool]]] = {}
    for k in range(inter.n_contacts):
        for side in (0, 1):
            chord = int(inter.contact_chords[k, side])
            on_chord.setdefault(chord, []).append(
                (float(inter.contact_s[k, side]), bool(inter.contact_core[k]))
            )
    for entries in on_chord.values():
        extras = [s for s, is_core in entries if not is_core]
        for i, s_i in enumerate(extras):
            for s_j in extras[i + 1 :]:
                assert abs(s_i - s_j) >= inter.s_min - 1e-12


def test_segment_closest_points_matches_a_brute_force_search():
    rng = np.random.default_rng(11)
    n = 60
    p_a, p_b = rng.normal(size=(n, 3)), rng.normal(size=(n, 3))
    u_a = rng.normal(size=(n, 3))
    u_a /= np.linalg.norm(u_a, axis=1, keepdims=True)
    u_b = rng.normal(size=(n, 3))
    u_b /= np.linalg.norm(u_b, axis=1, keepdims=True)
    h_a, h_b = rng.uniform(0.1, 1.0, n), rng.uniform(0.1, 1.0, n)

    t_a, t_b, gap = interior.segment_closest_points(p_a, u_a, h_a, p_b, u_b, h_b)
    assert np.all(np.abs(t_a) <= h_a + 1e-12)
    assert np.all(np.abs(t_b) <= h_b + 1e-12)

    grid = 200
    for k in range(n):
        s = np.linspace(-h_a[k], h_a[k], grid)
        t = np.linspace(-h_b[k], h_b[k], grid)
        pts_a = p_a[k] + s[:, None] * u_a[k]
        pts_b = p_b[k] + t[:, None] * u_b[k]
        brute = np.linalg.norm(pts_a[:, None, :] - pts_b[None, :, :], axis=2).min()
        assert gap[k] <= brute + 1e-9


def test_parallel_segments_do_not_divide_by_zero():
    p_a, p_b = np.array([[0.0, 0.0, 0.0]]), np.array([[0.0, 1.0, 0.0]])
    u, h = np.array([[1.0, 0.0, 0.0]]), np.array([1.0])
    _, _, gap = interior.segment_closest_points(p_a, u, h, p_b, u, h)
    assert np.isfinite(gap[0]) and abs(gap[0] - 1.0) < 1e-12


def test_parallel_chords_use_the_midpoint_of_the_overlap():
    """§14 E1: exactly parallel -> midpoint of the overlapping parameter range."""
    u = np.array([[1.0, 0.0, 0.0]])
    p_a = np.array([[0.0, 0.0, 0.0]])

    # b covers x in [0.5, 2.5]; a covers [-1, 1]; they overlap on [0.5, 1].
    p_b = np.array([[1.5, 1.0, 0.0]])
    t_a, t_b, gap = interior.segment_closest_points(
        p_a, u, np.array([1.0]), p_b, u, np.array([1.0])
    )
    assert abs(t_a[0] - 0.75) < 1e-15 and abs(t_b[0] + 0.75) < 1e-15
    assert abs(gap[0] - 1.0) < 1e-15

    # Anti-parallel directions: same place in space, b's parameter flips sign.
    t_a, t_b, gap = interior.segment_closest_points(
        p_a, u, np.array([1.0]), p_b, -u, np.array([1.0])
    )
    assert abs(t_a[0] - 0.75) < 1e-15 and abs(t_b[0] - 0.75) < 1e-15
    assert abs(gap[0] - 1.0) < 1e-15

    # Side by side for their whole length: the midpoint is the middle of both.
    t_a, t_b, _ = interior.segment_closest_points(
        p_a, u, np.array([1.0]), np.array([[0.0, 1.0, 0.0]]), u, np.array([1.0])
    )
    assert t_a[0] == 0.0 and t_b[0] == 0.0

    # No overlap: the closest points are the two facing ends, and are unique.
    t_a, t_b, gap = interior.segment_closest_points(
        p_a, u, np.array([1.0]), np.array([[5.0, 1.0, 0.0]]), u, np.array([1.0])
    )
    assert t_a[0] == 1.0 and t_b[0] == -1.0
    assert abs(gap[0] - np.hypot(3.0, 1.0)) < 1e-15


def test_a_point_with_too_few_chords_for_the_core_is_rejected():
    cfg, geom, _, _ = _substrate()
    impossible = config.apply_overrides(cfg, {"point_interior.core_size": 99})
    exc = assert_raises(
        interior.InteriorError, interior.build_interior, geom, impossible,
        np.random.default_rng(SEED),
    )
    assert "core" in str(exc)


# --------------------------------------------------------------------------
# Pieces and lines (§4.6, §13 D2, D4, D7)
# --------------------------------------------------------------------------


def test_piece_and_line_counts_are_consistent():
    """P = threads + 2*contacts; a normal piece is 2 lines, a collapsed stub 1."""
    _, geom, inter, table = _substrate()
    assert table.n_pieces == geom.n_threads + 2 * inter.n_contacts
    collapsed = int(table.piece_collapsed.sum())
    assert table.n_lines == 2 * table.n_pieces - collapsed
    assert table.n_slots == table.n_lines


def test_every_contact_joins_exactly_four_lines():
    """§4.7, §13 D2: after the collapse every contact junction has four line-ends."""
    _, _, inter, table = _substrate()
    widths = np.diff(table.junction_indptr)
    assert table.n_contact_junctions == inter.n_contacts
    assert np.all(widths[: table.n_contact_junctions] == 4)
    assert np.all(widths[table.n_contact_junctions :] == 1), (
        "the only junctions left after the collapse are free ends of contact-free threads"
    )


def test_piece_classes_follow_d7():
    """§13 D7: internal = same point, thread = different points, tail = touches a free end."""
    _, geom, inter, table = _substrate()
    chord_of_contact = inter.contact_chords[:, 0]
    point_of_contact = inter.chord_point[chord_of_contact]
    n_contacts = inter.n_contacts

    for p in range(table.n_pieces):
        tap0, tap1 = int(table.piece_taps[p, 0]), int(table.piece_taps[p, 1])
        cls = int(table.piece_class[p])
        if table.piece_collapsed[p]:
            assert cls == lines.CLASS_TAIL
            continue
        free0, free1 = tap0 >= n_contacts, tap1 >= n_contacts
        if free0 or free1:
            assert cls == lines.CLASS_TAIL
        elif point_of_contact[tap0] == point_of_contact[tap1]:
            assert cls == lines.CLASS_INTERNAL
        else:
            assert cls == lines.CLASS_THREAD


def test_every_piece_has_positive_length():
    """§9. Under §14 E1-E2 no contact sits at a chord end, so nothing is degenerate."""
    _, _, _, table = _substrate()
    assert table.piece_length.min() > 0.0
    assert table.stats["zero_length_pieces"] == 0


def test_delays_are_at_least_one_step_and_buffers_line_up():
    _, _, _, table = _substrate()
    assert table.line_delay.min() >= 1
    assert table.buf.shape[0] == int(table.line_delay.sum())
    assert np.array_equal(table.line_stop, table.line_start + table.line_delay)
    assert np.array_equal(table.line_pos, table.line_start)


def test_dt_follows_the_d4_rule():
    """§13 D4: the chosen dt meets both rounding-error quotas."""
    cfg, _, _, table = _substrate()
    max_rel = config.require(cfg, "signal.rounding_warn_rel_error")
    thread_quota = config.require(cfg, "signal.dt_thread_ok_fraction")
    internal_quota = config.require(cfg, "signal.dt_internal_ok_fraction")

    timing = table.stats["timing"]
    if timing["rule_used"] != "d4_quantile":
        return  # the old rule was kept because the saving was too small

    tau = table.piece_length / np.sqrt(table.piece_stiffness)
    for cls, quota in (
        (lines.CLASS_THREAD, thread_quota),
        (lines.CLASS_INTERNAL, internal_quota),
    ):
        sub = tau[table.piece_class == cls]
        steps = np.maximum(1, np.round(sub / table.dt))
        ok = np.mean(np.abs(steps * table.dt - sub) / sub <= max_rel)
        assert ok >= quota - 1e-12, f"class {cls}: {ok:.3f} within tolerance, quota {quota}"


def test_the_d4_rule_is_only_kept_when_it_saves_enough():
    cfg, _, _, table = _substrate()
    timing = table.stats["timing"]
    minimum = config.require(cfg, "signal.dt_rule_min_saving")
    if timing["rule_used"] == "d4_quantile":
        assert timing["saving_vs_v2_rule"] >= minimum
        assert table.dt == timing["dt_d4"]
    else:
        assert timing["saving_vs_v2_rule"] < minimum
        assert table.dt == timing["dt_v2"]


def test_bin_width_is_the_median_thread_class_delay():
    """§4.12, §13 D7."""
    _, _, _, table = _substrate()
    tau = table.piece_length / np.sqrt(table.piece_stiffness)
    median = float(np.median(tau[table.piece_class == lines.CLASS_THREAD]))
    assert table.bin_steps == max(1, round(median / table.dt))


def test_rounding_error_report_is_produced_per_class_with_d4_limits():
    """§4.10, §13 D4."""
    cfg, _, _, table = _substrate()
    report = table.stats["rounding_error"]
    thread_limit = config.require(cfg, "signal.rounding_warn_fraction_thread")
    other_limit = config.require(cfg, "signal.rounding_warn_fraction_other")
    for name in lines.PIECE_CLASSES:
        assert name in report
        for field_name in ("count", "median", "p90", "max", "fraction_over_threshold", "limit"):
            assert field_name in report[name]
    assert report["thread"]["limit"] == thread_limit
    assert report["internal"]["limit"] == other_limit
    assert report["tail"]["limit"] == other_limit


def test_frozen_timing_is_reused_unchanged():
    cfg, geom, inter, table = _substrate()
    frozen = {"dt": table.dt, "bin_steps": table.bin_steps, "n_ref": table.n_ref}
    again = lines.build_lines(geom, inter, cfg, frozen=frozen)
    assert (again.dt, again.bin_steps, again.n_ref) == (table.dt, table.bin_steps, table.n_ref)
    assert again.stats["frozen_timing_reused"] is True


def test_attenuation_matches_the_loss_rule():
    """§4.9: exp(-alpha * L) per one-way piece, applied twice on a stub."""
    cfg, _, _, table = _substrate()
    alpha = config.require(cfg, "signal.alpha")
    one_way = np.exp(-alpha * table.piece_length)
    for p in range(0, table.n_pieces, 7):
        expected = one_way[p] * one_way[p] if table.piece_collapsed[p] else one_way[p]
        assert np.any(np.isclose(table.line_atten, expected, rtol=1e-12))


def test_collapsed_stubs_carry_exactly_twice_the_one_way_path():
    """§13 D2: the collapse must not shift the timing by so much as half a step."""
    cfg, _, _, table = _substrate()
    alpha = config.require(cfg, "signal.alpha")
    collapsed = np.flatnonzero(table.piece_collapsed)
    assert collapsed.size > 0
    tau = table.piece_length / np.sqrt(table.piece_stiffness)
    for p in collapsed[:50]:
        assert np.isclose(table.piece_path_tau[p], 2.0 * tau[p])
        one_way_delay = max(1, round(tau[p] / table.dt))
        one_way_atten = np.exp(-alpha * table.piece_length[p])
        match = np.flatnonzero(
            np.isclose(table.line_atten, one_way_atten * one_way_atten, rtol=1e-12)
            & (table.line_delay == 2 * one_way_delay)
        )
        assert match.size >= 1, (
            f"piece {p}: no stub line with delay {2 * one_way_delay} and the one-way "
            f"attenuation applied twice"
        )


def test_the_spare_predicted_float_exists_and_is_unused():
    """§4.14."""
    _, _, _, table = _substrate()
    assert table.predicted.shape == (table.n_lines,)
    assert np.all(table.predicted == 0.0)


def test_injection_targets_one_line_per_connected_chord():
    """§4.8: one injection line per connected chord, none for unconnected ones."""
    _, _, inter, table = _substrate()
    connected = int(np.sum(inter.contacts_per_chord() > 0))
    assert table.point_inject_slot.shape[0] == connected
    assert table.point_inject_indptr[-1] == connected
    assert len(set(table.point_inject_slot.tolist())) == connected


def test_index_arrays_are_int32():
    """§13 D2 class (A): halved index traffic."""
    _, _, _, table = _substrate()
    for name in (
        "line_delay", "line_start", "line_pos", "line_stop",
        "junction_indptr", "slot_arrive_line", "slot_depart_line",
        "point_contact_indptr", "point_contact_junction",
        "point_inject_indptr", "point_inject_slot",
    ):
        assert getattr(table, name).dtype == np.int32, name


def test_junction_weight_sums_are_precomputed_correctly():
    """§13 D2 class (A): summed once at build time, in index order."""
    _, _, _, table = _substrate()
    expected = np.add.reduceat(table.slot_weight, table.junction_indptr[:-1].astype(np.int64))
    assert np.array_equal(table.junction_weight_sum, expected)
