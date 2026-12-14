"""Seed points, regions and small-world topology (CLAUDE.md v2 §4.2–§4.4).

Whitelist items A1 (arena and regions) and A2 (initial wiring rule). Nothing
here decides what the system *does*; it decides only where points sit and which
points are joined, by the rules v2 §4.2 and §4.4 state.

Everything is driven by explicit RNG streams passed in by the caller, so a
geometry is reproducible from its seed alone (§1 rule 6).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

from . import config as config_mod

__all__ = [
    "GeometryError",
    "Geometry",
    "POINT_TYPES",
    "POINT_TYPE_EXCITATORY",
    "sample_ball",
    "region_centres",
    "heterogeneous_stiffness",
    "assign_regions",
    "mean_nn_distance",
    "expected_nn_distance",
    "build_topology",
    "build_geometry",
    "draw_thresholds",
    "topology_report",
]

_DIM = 3
_NAMED_REGIONS = ("input", "output_L", "output_R")
_D_NN_COEFFICIENT = 0.554  # §4.3 sanity check: d_nn ~ 0.554 * (V/N0)^(1/3)
_D_NN_TOLERANCE = 0.10  # §4.3, OQ-38: warn, do not fail, beyond 10%
_KD_WORKERS = -1  # use all cores for the KD-tree queries
_BALL_VOLUME_FACTOR = 4.0 * np.pi / 3.0  # volume = factor * r^3

# §13.1 hook. Every point carries a type. In Stage 1 every point is
# excitatory and the value is never read by any rule -- it exists so that
# inhibitory points can be added later without restructuring the arrays, the
# snapshots or the exports. tests/test_point_type.py confirms it has no effect.
POINT_TYPE_EXCITATORY = 0
POINT_TYPES = {"excitatory": POINT_TYPE_EXCITATORY}
# Stage 2a, B1 (dev-only candidate, STAGE2_SPEC.md §7): calming points are marked
# in the same hook by sage/mechanisms.py. Not a default type: never set by a config.
POINT_TYPE_CALMING = 1
POINT_TYPE_DTYPE = np.int8


class GeometryError(Exception):
    """A geometry could not be built, or violates a hard rule of §4.4."""


@dataclass
class Geometry:
    """A built substrate geometry, before the interior is added."""

    points: np.ndarray  # (N, 3)
    point_type: np.ndarray  # (N,) int8, §13.1 hook; all excitatory, unused in Stage 1
    region_id: np.ndarray  # (N,) index into region_names
    region_names: tuple[str, ...]
    region_centres: np.ndarray  # (R, 3)
    region_stiffness: np.ndarray  # (R,)
    d_nn: float
    threads: np.ndarray  # (E, 2) point indices, a < b
    thread_long: np.ndarray  # (E,) bool, provenance flag (§4.4)
    thread_stiffness: np.ndarray  # (E,) mean of endpoint region stiffness
    stats: dict[str, Any] = field(default_factory=dict)
    # §15 D1: each point's own firing threshold theta_i. Part of the layout, drawn
    # once from the geometry stream by draw_thresholds() -- which build_interior()
    # calls as the stream's last draw -- and fixed for the whole run.
    point_theta: np.ndarray | None = None  # (N,) float64

    @property
    def n_points(self) -> int:
        return int(self.points.shape[0])

    @property
    def n_threads(self) -> int:
        return int(self.threads.shape[0])

    def degrees(self) -> np.ndarray:
        deg = np.zeros(self.n_points, dtype=np.int64)
        np.add.at(deg, self.threads[:, 0], 1)
        np.add.at(deg, self.threads[:, 1], 1)
        return deg

    def thread_lengths(self) -> np.ndarray:
        return np.linalg.norm(
            self.points[self.threads[:, 0]] - self.points[self.threads[:, 1]], axis=1
        )

    def adjacency(self) -> list[list[int]]:
        adj: list[list[int]] = [[] for _ in range(self.n_points)]
        for a, b in self.threads:
            adj[a].append(int(b))
            adj[b].append(int(a))
        return adj


def sample_ball(rng: np.random.Generator, n: int, radius: float) -> np.ndarray:
    """``n`` points uniform in a ball of the given radius, centred on the origin."""
    direction = rng.normal(size=(n, _DIM))
    direction /= np.linalg.norm(direction, axis=1, keepdims=True)
    scale = radius * rng.random(n) ** (1.0 / _DIM)
    return direction * scale[:, None]


def expected_nn_distance(n0: int, radius: float) -> float:
    """The §4.3 sanity value 0.554 × (V/N0)^(1/3), V the ball volume."""
    volume = _BALL_VOLUME_FACTOR * radius**_DIM
    return _D_NN_COEFFICIENT * (volume / n0) ** (1.0 / _DIM)


def region_centres(cfg: dict[str, Any]) -> tuple[tuple[str, ...], np.ndarray]:
    """Named centres from config plus interior centres from the fixed region seed.

    §4.2: the interior centres use region seed 20260921, independent of run
    seeds, so every run at every N0 has identical centres.
    """
    names = list(_NAMED_REGIONS)
    centres = [np.asarray(config_mod.require(cfg, f"regions.{n}"), dtype=np.float64) for n in names]

    n_interior = config_mod.require(cfg, "regions.n_interior")
    max_radius = config_mod.require(cfg, "regions.interior_max_radius")
    seed = config_mod.require(cfg, "regions.centre_seed")

    interior = sample_ball(np.random.default_rng(seed), n_interior, max_radius)
    for i in range(n_interior):
        names.append(f"interior_{i}")
        centres.append(interior[i])

    return tuple(names), np.asarray(centres, dtype=np.float64)


def heterogeneous_stiffness(cfg: dict[str, Any], rng: np.random.Generator) -> np.ndarray:
    """§6 C4: one stiffness per region, the interior ones drawn at random.

    Interior-region stiffness is uniform in ``[heterogeneity_low,
    heterogeneity_high]``; ``input``, ``output_L`` and ``output_R`` stay at the
    default. ``rng`` must be a stream of its own, so the draw changes nothing in
    the geometry built from the same seed.
    """
    names, _ = region_centres(cfg)
    low = config_mod.require(cfg, "regions.heterogeneity_low")
    high = config_mod.require(cfg, "regions.heterogeneity_high")
    if not high > low:
        raise GeometryError("regions.heterogeneity_high must exceed heterogeneity_low (§6 C4)")
    stiffness = np.full(len(names), float(config_mod.require(cfg, "regions.default_stiffness")))
    interior = [index for index, name in enumerate(names) if name not in _NAMED_REGIONS]
    stiffness[interior] = rng.uniform(low, high, size=len(interior))
    return stiffness


def assign_regions(points: np.ndarray, centres: np.ndarray) -> np.ndarray:
    """Each point belongs to its nearest region centre (§4.2)."""
    _, nearest = cKDTree(centres).query(points, k=1, workers=_KD_WORKERS)
    return np.asarray(nearest, dtype=np.int64)


def mean_nn_distance(points: np.ndarray) -> float:
    """Measured mean nearest-neighbour distance (§4.3)."""
    distances, _ = cKDTree(points).query(points, k=2, workers=_KD_WORKERS)
    return float(np.mean(distances[:, 1]))


def build_topology(
    points: np.ndarray, cfg: dict[str, Any], rng: np.random.Generator
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Small-world wiring (§4.4). Returns (threads, long_flag, stats).

    Points initiate in a random order from the geometry stream. "Connected" is
    undirected and includes inbound threads. Each point initiates ``k_local``
    threads to distinct, not-yet-connected points among its ``m_near`` nearest
    neighbours, widening to the next nearest one at a time if fewer than
    ``k_local`` candidates remain. Each initiated thread is instead aimed at a
    uniformly chosen seed point with probability ``p_long``; if that target is
    itself or already connected, it is redrawn up to ``long_redraw_max`` times
    and then falls back to the local rule.
    """
    n = int(points.shape[0])
    k_local = config_mod.require(cfg, "topology.k_local")
    m_near = config_mod.require(cfg, "topology.m_near")
    p_long = config_mod.require(cfg, "topology.p_long")
    min_degree = config_mod.require(cfg, "topology.min_degree")
    redraw_max = config_mod.require(cfg, "topology.long_redraw_max")

    if n <= k_local:
        raise GeometryError(f"need more than k_local={k_local} points, got {n}")

    tree = cKDTree(points)
    # k+1 because the query returns the point itself first.
    neighbour_k = min(n, m_near + 1)
    _, neighbours = tree.query(points, k=neighbour_k, workers=_KD_WORKERS)

    connected: list[set[int]] = [set() for _ in range(n)]
    threads: list[tuple[int, int]] = []
    long_flags: list[bool] = []

    widened_points = 0
    widened_extra_total = 0
    long_fallbacks = 0
    long_requested = 0

    def candidate_pool(i: int) -> list[int]:
        """Not-yet-connected neighbours of ``i``, widened until k_local are found."""
        nonlocal widened_points, widened_extra_total
        k = neighbour_k
        widened = False
        while True:
            row = neighbours[i] if k == neighbour_k else tree.query(points[i], k=k)[1]
            pool = [int(j) for j in np.atleast_1d(row) if j != i and j not in connected[i]]
            if len(pool) >= k_local or k >= n:
                if widened:
                    widened_points += 1
                return pool
            # Widen to the next nearest neighbours, one at a time (§4.4).
            widened = True
            k += 1
            widened_extra_total += 1

    order = rng.permutation(n)
    for i in order:
        i = int(i)
        pool = candidate_pool(i)
        if len(pool) < k_local:
            raise GeometryError(
                f"point {i} has only {len(pool)} available targets among {n} points; "
                f"cannot initiate k_local={k_local} threads (§4.4)"
            )

        for _ in range(k_local):
            target = -1
            if rng.random() < p_long:
                long_requested += 1
                for _attempt in range(redraw_max):
                    candidate = int(rng.integers(n))
                    if candidate != i and candidate not in connected[i]:
                        target = candidate
                        break
                if target < 0:
                    long_fallbacks += 1

            is_long = target >= 0
            if not is_long:
                pool = [j for j in pool if j not in connected[i]]
                if not pool:
                    pool = candidate_pool(i)
                if not pool:
                    raise GeometryError(f"point {i} ran out of local targets (§4.4)")
                target = int(pool[int(rng.integers(len(pool)))])

            connected[i].add(target)
            connected[target].add(i)
            threads.append((min(i, target), max(i, target)))
            long_flags.append(is_long)

    thread_array = np.asarray(threads, dtype=np.int64)
    long_array = np.asarray(long_flags, dtype=bool)

    degrees = np.zeros(n, dtype=np.int64)
    np.add.at(degrees, thread_array[:, 0], 1)
    np.add.at(degrees, thread_array[:, 1], 1)
    worst = int(degrees.min())
    if worst < min_degree:
        raise GeometryError(
            f"minimum threads per point is {worst}, below the required {min_degree}. "
            f"§4.4 says abort. This should not happen given the widening rule; "
            f"{int(np.sum(degrees < min_degree))} points are affected."
        )

    stats = {
        "n_threads": int(thread_array.shape[0]),
        "n_long": int(np.sum(long_array)),
        "fraction_long": float(np.mean(long_array)),
        "points_needing_widening": widened_points,
        "extra_neighbours_examined": widened_extra_total,
        "long_requested": long_requested,
        "long_fallbacks_to_local": long_fallbacks,
        "degree_min": worst,
        "degree_max": int(degrees.max()),
        "degree_mean": float(degrees.mean()),
        "degree_var": float(degrees.var()),
    }
    return thread_array, long_array, stats


def build_geometry(
    cfg: dict[str, Any],
    rng: np.random.Generator,
    *,
    stiffness: np.ndarray | None = None,
    layout: Any = None,
) -> Geometry:
    """Points, regions and threads (§4.2–§4.4).

    Parameters
    ----------
    layout : ``None`` for the Stage 1 points and regions; Stage 3 passes the
        mirrored layout of ``sage.stage3.mirrored_layout``.
    stiffness : per-region stiffness. ``None`` uses ``regions.default_stiffness``
        everywhere; the C4 heterogeneity leg passes an explicit array.
    """
    n0 = config_mod.require(cfg, "points.n0")
    radius = config_mod.require(cfg, "arena.radius")

    if layout is None:
        points = sample_ball(rng, n0, radius)
        names, centres = region_centres(cfg)
        region_id = assign_regions(points, centres)
    else:
        # Stage 3 (STAGE3_SPEC_DRAFT.md §3.2): a callable that draws the points from
        # ``rng`` and returns (points, region names, centres, region ids). The rest of
        # the build (wiring included) is unchanged.
        points, names, centres, region_id = layout(rng, n0, radius)

    type_name = config_mod.require(cfg, "points.default_type")
    if type_name not in POINT_TYPES:  # pragma: no cover - config validation restricts this
        raise GeometryError(f"unknown points.default_type {type_name!r}")
    point_type = np.full(n0, POINT_TYPES[type_name], dtype=POINT_TYPE_DTYPE)

    if stiffness is None:
        stiffness = np.full(len(names), config_mod.require(cfg, "regions.default_stiffness"))
    stiffness = np.asarray(stiffness, dtype=np.float64)
    if stiffness.shape != (len(names),):
        raise GeometryError(f"stiffness must have shape ({len(names)},), got {stiffness.shape}")
    if np.any(stiffness <= 0):
        raise GeometryError("region stiffness must be strictly positive (§4.2)")

    d_nn = mean_nn_distance(points)
    d_nn_expected = expected_nn_distance(n0, radius)
    d_nn_error = abs(d_nn - d_nn_expected) / d_nn_expected

    threads, long_flag, topo_stats = build_topology(points, cfg, rng)

    # §4.4: a thread's stiffness is the mean of its two endpoint regions'.
    thread_stiffness = (
        stiffness[region_id[threads[:, 0]]] + stiffness[region_id[threads[:, 1]]]
    ) / 2.0

    populations = np.bincount(region_id, minlength=len(names))
    lengths = np.linalg.norm(points[threads[:, 0]] - points[threads[:, 1]], axis=1)

    stats: dict[str, Any] = dict(topo_stats)
    stats.update(
        {
            "n_points": n0,
            "d_nn_measured": d_nn,
            "d_nn_expected": d_nn_expected,
            "d_nn_relative_error": d_nn_error,
            "d_nn_within_tolerance": bool(d_nn_error <= _D_NN_TOLERANCE),
            "region_populations": {names[i]: int(populations[i]) for i in range(len(names))},
            "region_stiffness": {names[i]: float(stiffness[i]) for i in range(len(names))},
            "point_type": type_name,
            "point_type_counts": {
                name: int(np.sum(point_type == value)) for name, value in POINT_TYPES.items()
            },
            "thread_length_mean": float(lengths.mean()),
            "thread_length_median": float(np.median(lengths)),
            "thread_length_mean_local": float(lengths[~long_flag].mean()),
            "thread_length_median_local": float(np.median(lengths[~long_flag])),
        }
    )
    if long_flag.any():
        stats["thread_length_mean_long"] = float(lengths[long_flag].mean())
        stats["thread_length_median_long"] = float(np.median(lengths[long_flag]))

    if not stats["d_nn_within_tolerance"]:
        stats["warnings"] = stats.get("warnings", []) + [
            f"measured d_nn {d_nn:.6g} differs from the §4.3 expectation "
            f"{d_nn_expected:.6g} by {d_nn_error:.1%}, above the {_D_NN_TOLERANCE:.0%} tolerance"
        ]

    return Geometry(
        points=points,
        point_type=point_type,
        region_id=region_id,
        region_names=names,
        region_centres=centres,
        region_stiffness=stiffness,
        d_nn=d_nn,
        threads=threads,
        thread_long=long_flag,
        thread_stiffness=thread_stiffness,
        stats=stats,
    )


_THRESHOLD_QUANTILES = (0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0)
_PERCENT = 100


def draw_thresholds(geom: Geometry, cfg: dict[str, Any], rng: np.random.Generator) -> np.ndarray:
    """§15 D1: every point's own firing threshold, drawn once.

    theta_i = theta * U, with U uniform in [theta_spread_low, theta_spread_high],
    one draw per point in point order, from ``rng`` -- the geometry stream.
    :func:`sage.interior.build_interior` calls this as the stream's **last** draw,
    after every chord and contact, so every layout element that existed before
    §15 D1 (points, threads, chords, contacts) is exactly what it was. The
    thresholds are identical across G and both modes within a seed, and never
    change during a run (Stage 1 is static).

    The strike strength does not use them: A = G * theta (nominal) at every point.
    """
    theta = float(config_mod.require(cfg, "firing.theta"))
    low = float(config_mod.require(cfg, "firing.theta_spread_low"))
    high = float(config_mod.require(cfg, "firing.theta_spread_high"))
    point_theta = theta * rng.uniform(low, high, size=geom.n_points)
    geom.point_theta = point_theta.astype(np.float64)
    geom.stats["point_theta"] = {
        "rule": "theta_i = theta * U[low, high], drawn once per point (§15 D1)",
        "theta_nominal": theta,
        "spread_low": low,
        "spread_high": high,
        "mean": float(point_theta.mean()),
        "quantiles": {
            f"q{int(q * _PERCENT):03d}": float(np.quantile(point_theta, q))
            for q in _THRESHOLD_QUANTILES
        },
    }
    return geom.point_theta


# --------------------------------------------------------------------------
# Small-world report (§4.4). Computed once per geometry, not per run.
# --------------------------------------------------------------------------


def _clustering_coefficient(adj: list[list[int]]) -> float:
    """Mean local clustering coefficient over points with degree >= 2."""
    neighbour_sets = [set(a) for a in adj]
    total = 0.0
    counted = 0
    for i, neighbours in enumerate(adj):
        k = len(neighbours)
        if k < 2:
            continue
        links = 0
        for idx, u in enumerate(neighbours):
            su = neighbour_sets[u]
            for v in neighbours[idx + 1 :]:
                if v in su:
                    links += 1
        total += 2.0 * links / (k * (k - 1))
        counted += 1
    return total / counted if counted else 0.0


def _mean_shortest_path(threads: np.ndarray, n: int, sources: np.ndarray) -> float:
    """Mean unweighted shortest-path length from the given sources (§4.4)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import shortest_path

    data = np.ones(threads.shape[0])
    graph = coo_matrix(
        (data, (threads[:, 0], threads[:, 1])), shape=(n, n)
    ).tocsr()
    distances = shortest_path(graph, method="D", unweighted=True, directed=False, indices=sources)
    finite = distances[np.isfinite(distances) & (distances > 0)]
    return float(finite.mean()) if finite.size else float("inf")


def _double_edge_swap(threads: np.ndarray, n_swaps: int, rng: np.random.Generator) -> np.ndarray:
    """Degree-preserving randomisation (§4.4).

    Repeatedly picks two threads (a,b) and (c,d) and rewires them to (a,d) and
    (c,b), rejecting any swap that would make a self-loop or a duplicate.
    """
    edges = threads.copy()
    m = edges.shape[0]
    present = {(int(a), int(b)) for a, b in edges}

    for _ in range(n_swaps):
        i, j = int(rng.integers(m)), int(rng.integers(m))
        if i == j:
            continue
        a, b = int(edges[i, 0]), int(edges[i, 1])
        c, d = int(edges[j, 0]), int(edges[j, 1])
        if rng.integers(2) == 0:
            c, d = d, c
        if a == d or c == b:
            continue
        new_i = (min(a, d), max(a, d))
        new_j = (min(c, b), max(c, b))
        if new_i in present or new_j in present or new_i == new_j:
            continue
        present.discard((a, b))
        present.discard((c, d))
        present.add(new_i)
        present.add(new_j)
        edges[i] = new_i
        edges[j] = new_j

    return edges


def topology_report(geom: Geometry, cfg: dict[str, Any]) -> dict[str, Any]:
    """Clustering and mean shortest path against a degree-matched null (§4.4).

    Expensive; run once per geometry, not once per run.
    """
    n = geom.n_points
    n_sources = min(config_mod.require(cfg, "report.shortest_path_sources"), n)
    path_seed = config_mod.require(cfg, "report.shortest_path_seed")
    realisations = config_mod.require(cfg, "report.null_realisations")
    swaps_per_thread = config_mod.require(cfg, "report.null_swaps_per_thread")

    source_rng = np.random.default_rng(path_seed)
    sources = source_rng.choice(n, size=n_sources, replace=False)

    actual_clustering = _clustering_coefficient(geom.adjacency())
    actual_path = _mean_shortest_path(geom.threads, n, sources)

    null_clustering: list[float] = []
    null_path: list[float] = []
    swap_rng = np.random.default_rng(path_seed + 1)
    n_swaps = swaps_per_thread * geom.n_threads
    for _ in range(realisations):
        randomised = _double_edge_swap(geom.threads, n_swaps, swap_rng)
        adj: list[list[int]] = [[] for _ in range(n)]
        for a, b in randomised:
            adj[a].append(int(b))
            adj[b].append(int(a))
        null_clustering.append(_clustering_coefficient(adj))
        null_path.append(_mean_shortest_path(randomised, n, sources))

    degrees = geom.degrees()
    hist = np.bincount(degrees)
    return {
        "degree_histogram": {int(k): int(v) for k, v in enumerate(hist) if v},
        "clustering_coefficient": actual_clustering,
        "clustering_coefficient_null_mean": float(np.mean(null_clustering)),
        "clustering_coefficient_null_std": float(np.std(null_clustering)),
        "mean_shortest_path": actual_path,
        "mean_shortest_path_null_mean": float(np.mean(null_path)),
        "mean_shortest_path_null_std": float(np.std(null_path)),
        "shortest_path_sources": int(n_sources),
        "null_realisations": int(realisations),
        "null_swaps_each": int(n_swaps),
    }
