"""Stage 2a: the twin-run perturbation test and background measures (STAGE2_SPEC.md §11).

DEV ONLY; nothing here counts and no number is locked.

* :func:`burst_points`: the extra pokes of a burst, drawn from their own generator
  (never from a Sage random stream), uniformly among the input points. The sizes are
  nested: a smaller burst is the first points of a larger one.
* :func:`run_counts`: advance an engine, keeping each point's firings per bin. A burst
  is given by setting the engine's poke flags before the first step. The kernel adds
  its own scheduled pokes on top and clears every flag after each step, so the poke
  stream and every random draw are exactly those of the twin without the burst.
* :func:`difference`: how two twins' firing differs over time. It uses the Stage 1
  tail rule applied to the difference: a 10-bin stretch is "difference-quiet" if at
  most 1% of N0 distinct points fire differently in it.
* :func:`background`: the level of activity and how evenly it is spread over points
  and regions.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

import stage2a_frozen as fz
from sage import measure, snapshot

CLASS_NAMES = {"dies": "dies", "slow_fade": "slow_fade", "holds": "runaway"}


def burst_points(input_points: np.ndarray, size: int, seed) -> np.ndarray:
    """``size`` distinct input points for an extra burst; nested in ``size`` for one seed."""
    if size > input_points.size:
        raise ValueError(f"a burst of {size} is larger than the input region ({input_points.size})")
    rng = np.random.default_rng(seed)
    return rng.permutation(np.asarray(input_points))[:size]


def run_counts(engine, n_bins: int, chunk: int, burst=None):
    """Advance ``n_bins`` bins. Returns (firings per bin, poked firings per bin,
    firings per bin and point as an (n_bins, points) int16 array).

    ``burst``: points poked at the first step, on top of the scheduled pokes. A point
    resting at that step cannot fire, so its extra poke is blocked (excitable mode),
    as for any poke."""
    n = engine.geom.n_points
    if burst is not None and len(burst):
        if engine.poked.any():
            raise RuntimeError("poke flags are set between steps; the burst would mix with them")
        engine.poked[np.asarray(burst)] = 1
    bs = engine.lines.bin_steps
    ev = fz.events(n, chunk)
    act, pk = np.zeros(n_bins, np.int64), np.zeros(n_bins, np.int64)
    counts = np.zeros((n_bins, n), np.int16)
    done = 0
    while done < n_bins:
        c = min(chunk, n_bins - done)
        step0 = engine.step
        k, _ = engine.advance(c * bs, ev)
        b = (ev[1][:k] - step0) // bs
        act[done:done + c] = np.bincount(b, minlength=c)
        pk[done:done + c] = np.bincount(b[ev[2][:k] == 1], minlength=c)
        np.add.at(counts, (b + done, ev[0][:k]), 1)
        done += c
    return act, pk, counts


def quiet_starts(mask: np.ndarray, window: int, limit: float) -> np.ndarray:
    """For a (bins, points) boolean array: per stretch start k (0 .. bins - window),
    whether at most ``limit`` distinct points are True inside [k, k + window)."""
    n_bins = mask.shape[0]
    if n_bins < window:
        return np.zeros(0, bool)
    cs = np.zeros((n_bins + 1, mask.shape[1]), np.int32)
    np.cumsum(mask, axis=0, out=cs[1:])
    distinct = ((cs[window:] - cs[:-window]) > 0).sum(axis=1)
    return distinct <= limit


def difference(control: np.ndarray, twin: np.ndarray, region_id: np.ndarray,
               region_names, *, window: int, max_fraction: float, fast_bins: int,
               marks=(10, 40, 200, 1000, 2000)) -> dict:
    """Compare two twins' (bins, points) firing counts.

    A point "fires differently" in a bin if its count there differs between the
    twins. A 10-bin stretch is **difference-quiet** if at most ``max_fraction`` x N0
    distinct points fire differently in it (the Stage 1 tail rule, applied to the
    difference). The difference is **gone** from the first stretch after which every
    later stretch is quiet too: quiet from that bin to the end (OQ-94, 2 Nov 2026;
    the first quiet stretch alone is not enough, because a small difference starts
    quiet before it grows). Classes as in Stage 1, on that bin: **dies** = gone within
    ``fast_bins``; **slow_fade** = gone later, inside the window; **runaway** = never
    gone. ``first_quiet_bin`` (the first quiet stretch) is kept for information.

    ``decorrelated_reference``: the points per bin firing differently between the
    control's first and second halves (bins b and b + half). It is the level that two
    unrelated moments of the same background would give.
    """
    n_bins, n = control.shape
    d = twin.astype(np.int32) - control.astype(np.int32)
    mask = d != 0
    n_diff = mask.sum(axis=1)
    signed = d.sum(axis=1)
    q = quiet_starts(mask, window, max_fraction * n)
    onset = int(np.argmax(q)) if q.any() else None
    if q.size and q[-1]:
        not_quiet = np.flatnonzero(~q)
        fully = 0 if not_quiet.size == 0 else int(not_quiet[-1] + 1)
    else:
        fully = None
    cls = CLASS_NAMES[measure.classify_tail(fully, fast_bins)]
    reached = mask.any(axis=0)
    first = np.where(reached, np.argmax(mask, axis=0), -1)
    cum_reached = np.zeros(n_bins, np.int64)
    if reached.any():
        cum_reached = np.cumsum(np.bincount(first[reached], minlength=n_bins))
    half = n_bins // 2
    ref = (control[:half] != control[half:2 * half]).sum(axis=1) if half else np.zeros(0)
    regions = {}
    for r, name in enumerate(region_names):
        sel = region_id == r
        if sel.any():
            f = first[sel & reached]
            regions[name] = {"points": int(sel.sum()), "share_reached": float(reached[sel].mean()),
                             "median_first_bin": None if f.size == 0 else float(np.median(f))}
    late = n_diff[-min(500, n_bins):]
    return {
        "class": cls, "gone_at_bin": fully, "first_quiet_bin": onset, "fully_gone_from_bin": fully,
        "quiet_stretch_share": float(q.mean()) if q.size else None,
        "share_of_points_reached": float(reached.mean()),
        "share_reached_by_bin": {str(m): float(cum_reached[min(m, n_bins) - 1] / n)
                                 for m in marks if m <= n_bins},
        "bin_half_the_points_reached": (int(np.argmax(cum_reached >= n / 2))
                                        if cum_reached[-1] >= n / 2 else None),
        "peak_points_firing_differently": int(n_diff.max()),
        "peak_bin": int(np.argmax(n_diff)),
        "points_firing_differently_last_500_mean": float(late.mean()),
        "decorrelated_reference_mean": float(ref.mean()) if ref.size else None,
        "late_over_decorrelated": (float(late.mean() / ref.mean()) if ref.size and ref.mean() else None),
        "extra_firings_by_bin": {str(m): int(signed[:min(m, n_bins)].sum()) for m in marks if m <= n_bins},
        "regions": regions,
        "series": {"n_diff": n_diff, "signed": signed, "cum_reached": cum_reached},
    }


def gini(x: np.ndarray) -> float:
    x = np.sort(np.asarray(x, dtype=float))
    if x.sum() == 0:
        return 0.0
    i = np.arange(1, x.size + 1)
    return float((2 * (i * x).sum()) / (x.size * x.sum()) - (x.size + 1) / x.size)


def background(act: np.ndarray, counts: np.ndarray, region_id: np.ndarray, region_names,
               bin_steps: int, n_ref: int) -> dict:
    """Level and spread of driven activity over ``counts`` (bins, points)."""
    n_bins, n = counts.shape
    per_point = counts.sum(axis=0).astype(float)
    mean_count = per_point.mean()
    ceiling = bin_steps / (n_ref + 1)
    top = np.sort(per_point)[::-1][:max(1, n // 10)]
    rates = {}
    for r, name in enumerate(region_names):
        sel = region_id == r
        if sel.any():
            rates[name] = float(per_point[sel].sum() / (sel.sum() * n_bins))
    rv = np.array(list(rates.values()))
    return {
        "bins": int(n_bins),
        "mean_firings_per_bin": float(act.mean()),
        "firing_fraction_per_bin": float(act.mean() / n),
        "fraction_of_ceiling": float(act.mean() / n / ceiling),
        "ceiling_firings_per_point_per_bin": float(ceiling),
        "per_point_count_mean": float(mean_count),
        "per_point_cv": float(per_point.std() / mean_count) if mean_count else None,
        "per_point_cv_if_random": float(1 / np.sqrt(mean_count)) if mean_count else None,
        "per_point_gini": gini(per_point),
        "share_from_busiest_10pct": float(top.sum() / per_point.sum()) if per_point.sum() else None,
        "share_of_points_silent": float((per_point == 0).mean()),
        "region_rate_per_point_per_bin": rates,
        "region_rate_max_over_min": float(rv.max() / rv.min()) if rv.size and rv.min() > 0 else None,
        "region_rate_cv": float(rv.std() / rv.mean()) if rv.size and rv.mean() else None,
    }


# ---------------------------------------------------------------- many bursts (OQ-94, 2 Nov 2026)

def burst_train(make_engine, start_path, *, moments, length: int, bursts, chunk: int, tmp,
                check_first: bool = True, region_id=None) -> dict:
    """A control run from ``start_path`` carries on, pokes and A6 on, to the last moment
    + ``length`` bins. At each moment (bins from the start) a copy of the control's state
    is taken, and for each burst size a branch runs ``length`` bins from it with the
    burst's extra pokes at its first step. ``bursts[k]`` maps size -> points for moment k.

    Every branch is compared with the control over the same bins. Checks (an error if
    either fails): at the end of each branch its random stream equals the control's at
    that bin; with ``check_first``, a branch with no burst at the first moment equals the
    control bitwise. At most about length / spacing + 1 state copies are on disk at once.

    Returns the control's firings (and poked firings) per bin and, per size, (moments,
    length) arrays of the extra firings per bin (``signed``) and the points firing
    differently per bin (``n_diff``), and per burst: the extra poked firings in bin 0,
    the share of points reached, and the bin by which half the points were reached
    (-1 if never). ``decorrelated_reference_mean``: the points per bin firing differently
    between control bins t and t + length // 2, averaged over the moments.

    ``region_id`` (one region index per point; OQ-99, 4 Nov 2026): also return the
    control's firings per bin in each region (``control_region``, (bins, regions)) and,
    per size, the extra firings per bin in each region (``region_signed``,
    (moments, length, regions)). Recording them changes nothing else.
    """
    tmp = Path(tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    moments = [int(m) for m in moments]
    if moments != sorted(set(moments)) or moments[0] < 0:
        raise ValueError("moments must be distinct, sorted and >= 0")
    ctrl = make_engine()
    snapshot.load_snapshot(start_path, ctrl)
    branch = make_engine()
    n = ctrl.geom.n_points
    total = moments[-1] + length
    counts = np.zeros((total, n), np.int16)
    act = np.zeros(total, np.int64)
    pk = np.zeros(total, np.int64)
    sizes = sorted({s for b in bursts for s in b})
    mc = len(moments)
    per = {s: {"signed": np.zeros((mc, length), np.int32), "n_diff": np.zeros((mc, length), np.int32),
               "extra_poked_bin0": np.zeros(mc, np.int64), "reached": np.zeros(mc),
               "half_bin": np.full(mc, -1, np.int64)} for s in sizes}
    if region_id is not None:
        region_id = np.asarray(region_id, np.int64)
        if region_id.shape != (n,) or region_id.min() < 0:
            raise ValueError("region_id needs one region index >= 0 per point")
        n_reg = int(region_id.max()) + 1
        onehot = np.zeros((n, n_reg), np.int32)
        onehot[np.arange(n), region_id] = 1
        for s in sizes:
            per[s]["region_signed"] = np.zeros((mc, length, n_reg), np.int32)
    starts = {m: k for k, m in enumerate(moments)}
    ends: dict[int, list[int]] = {}
    for k, m in enumerate(moments):
        ends.setdefault(m + length, []).append(k)
    zero_ok = None

    def branch_run(k, pts):
        snapshot.load_snapshot(tmp / f"m{k}.npz", branch)
        return run_counts(branch, length, chunk, burst=pts)

    b = 0
    for m in sorted(set(starts) | set(ends)):
        if m > b:
            a, p, c = run_counts(ctrl, m - b, chunk)
            act[b:m], pk[b:m], counts[b:m] = a, p, c
            b = m
        for k in ends.get(m, []):
            t0 = moments[k]
            seg = counts[t0:m]
            if check_first and k == 0:
                _, _, c0 = branch_run(k, None)
                zero_ok = bool(np.array_equal(c0, seg) and np.array_equal(branch.rng_state, ctrl.rng_state))
                if not zero_ok:
                    raise RuntimeError("CHECK FAILED: a branch with no burst differs from the control")
            for s in sizes:
                _, p1, c1 = branch_run(k, bursts[k][s])
                if not np.array_equal(branch.rng_state, ctrl.rng_state):
                    raise RuntimeError("CHECK FAILED: a burst shifted a random stream")
                d = c1.astype(np.int32) - seg.astype(np.int32)
                mask = d != 0
                r = per[s]
                r["signed"][k] = d.sum(axis=1)
                if region_id is not None:
                    r["region_signed"][k] = d @ onehot
                r["n_diff"][k] = mask.sum(axis=1)
                r["extra_poked_bin0"][k] = int(p1[0] - pk[t0])
                first = np.where(mask.any(axis=0), np.argmax(mask, axis=0), length)
                r["reached"][k] = float((first < length).mean())
                cum = np.cumsum(np.bincount(first[first < length], minlength=length))
                r["half_bin"][k] = int(np.argmax(cum >= n / 2)) if cum[-1] >= n / 2 else -1
            (tmp / f"m{k}.npz").unlink()
        if m in starts:
            snapshot.save_snapshot(tmp / f"m{starts[m]}.npz", ctrl)
    half = length // 2
    ref = [float((counts[t:t + half] != counts[t + half:t + 2 * half]).sum(axis=1).mean()) for t in moments]
    out = {"control_activity": act, "control_poked": pk, "moments": np.array(moments),
           "sizes": per, "zero_branch_matches_control": zero_ok,
           "decorrelated_reference_mean": float(np.mean(ref)) if half else None}
    if region_id is not None:
        out["control_region"] = counts.astype(np.int64) @ onehot.astype(np.int64)
    return out


def window_sums(series: np.ndarray, width: int) -> np.ndarray:
    """(bursts, bins) -> (bursts, bins // width): sums over consecutive windows."""
    w = series.shape[1] // width
    return series[:, :w * width].reshape(series.shape[0], w, width).sum(axis=2)


def gone_for_good(inside: np.ndarray) -> int | None:
    """Index of the first window from which every later window is inside (None if the
    last window is not)."""
    inside = np.asarray(inside, bool)
    if inside.size == 0 or not inside[-1]:
        return None
    out = np.flatnonzero(~inside)
    return 0 if out.size == 0 else int(out[-1] + 1)


def burst_interval(windows: np.ndarray, conf: float = 0.95):
    """Per window: mean over bursts and a t interval from the burst-to-burst spread."""
    from scipy.stats import t as student_t
    k = windows.shape[0]
    mean = windows.mean(axis=0)
    se = windows.std(axis=0, ddof=1) / np.sqrt(k)
    h = student_t.ppf(0.5 + conf / 2, k - 1) * se
    return mean, mean - h, mean + h


def background_band(segments: np.ndarray, width: int, n_pairs: int, seed, conf: float = 0.95):
    """What averaging k differences gives with no burst at all, where k is the number of
    segments: ``segments`` are the control's firings per bin after each moment (bursts,
    bins). The spread of one background-only difference comes from ``n_pairs`` random
    pairs of different segments, window by window. The band for an average of k
    independent such differences is +/- t(conf, k - 1) x that spread / sqrt(k).

    This treats each difference as between two unrelated moments, which a twin pair
    becomes only once the twins have drifted apart; earlier the band is wider than the
    twins' own spread. (Fixed 4 Nov 2026: the first version averaged differences against
    partners resampled from the same k segments, which cancels part of the spread and
    gave a band about sqrt(2) too narrow.)"""
    from scipy.stats import t as student_t
    rng = np.random.default_rng(seed)
    w = window_sums(segments.astype(np.int64), width)
    k = w.shape[0]
    if k < 2:
        raise ValueError("needs at least 2 segments")
    i = rng.integers(0, k, n_pairs)
    j = rng.integers(0, k - 1, n_pairs)
    j = j + (j >= i)  # never the segment itself
    sd = (w[i] - w[j]).std(axis=0, ddof=1)
    h = student_t.ppf(0.5 + conf / 2, k - 1) * sd / np.sqrt(k)
    return -h, h
