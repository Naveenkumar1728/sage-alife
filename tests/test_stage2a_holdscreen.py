"""Stage 2a, 5 Nov 2026 (OQ-107): the 200-tail screen, target 0.45 against 0.40.

* ``trough``: the fewest distinct points in any 10-bin stretch.
* ``icc_oneway``: matches the balanced-design formula; all-alike groups give n_eff = groups;
  the design effect uses the whole setting's tails per snapshot when given.
* the effective intervals equal the 5 Nov ones when n_eff = tails.
* ``snapshot_permutation`` and ``snapshot_median_permutation``: exact, checked by brute force.
* ``plan``: 150 new tails per setting from 5 new snapshots, each waiting for both checks and
  the continuation; ``tail_rows_spec``: 200 tails from 10 snapshots.
"""

from __future__ import annotations

import itertools
import sys
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parent / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage2a_holdrate_2026_11_05 as hr  # noqa: E402
import stage2a_holdscreen_2026_11_05 as hs  # noqa: E402


def test_trough_counts_distinct_points_in_the_quietest_stretch():
    # 4 points, 30 bins; bins 10-19 only point 0 fires (twice)
    pts = [0, 1, 2, 3, 0, 0, 1, 2, 3]
    bins = [0, 3, 5, 9, 12, 15, 25, 26, 29]
    assert hs.trough(np.array(pts), np.array(bins), 30, 4, window=10) == 1
    assert hs.trough(np.array(pts), np.array(bins), 30, 4, window=30) == 4


def test_icc_matches_the_balanced_formula():
    rng = np.random.default_rng(1)
    k, m = 6, 8
    v = (rng.normal(0, 1, k)[:, None] + rng.normal(0, 1, (k, m))).ravel()
    g = np.repeat(np.arange(k), m)
    r = hs.icc_oneway(v.tolist(), g.tolist())
    x = v.reshape(k, m)
    msb = m * ((x.mean(1) - x.mean()) ** 2).sum() / (k - 1)
    msw = ((x - x.mean(1, keepdims=True)) ** 2).sum() / (k * (m - 1))
    assert np.isclose(r["icc"], (msb - msw) / (msb + (m - 1) * msw))
    assert np.isclose(r["design_effect"], 1 + (m - 1) * max(r["icc"], 0))
    assert np.isclose(r["n_eff"], max(k * m / r["design_effect"], k))


def test_icc_alike_groups_give_one_state_per_snapshot_and_full_sizes_are_used():
    v = [1.0] * 10 + [5.0] * 10 + [9.0] * 10
    g = [1] * 10 + [2] * 10 + [3] * 10
    r = hs.icc_oneway(v, g)
    assert np.isclose(r["icc"], 1.0) and np.isclose(r["n_eff"], 3.0)
    r = hs.icc_oneway([1.0, 1.1, 5.0, 5.1], [1, 1, 2, 2], sizes_for_deff=[10, 30])
    assert r["tails"] == 40 and r["groups"] == 2
    assert np.isclose(r["size_weighted_tails_per_group"], (100 + 900) / 40)


def test_effective_intervals_equal_the_5_nov_ones_when_nothing_is_alike():
    a = hs.effective_hold_share(48, 50, 50.0)
    assert np.allclose(a["interval"], hr.hold_share(48, 50)["interval"])
    assert hs.effective_hold_share(50, 50, 50.0)["interval"][1] == 1.0
    lt = hr.lifetime([None] * 48 + [474, 1319], 2000)
    e = hs.effective_lifetime(2, lt["exposure_bins"], 1.0, 2000)
    assert np.allclose(e["interval_bins"], lt["interval_bins"])
    wider = hs.effective_lifetime(2, lt["exposure_bins"], 2.0, 2000)
    assert wider["interval_bins"][0] < e["interval_bins"][0]


def test_snapshot_permutation_is_exact():
    da, ta, db, tb = [0, 0, 1], [10, 10, 30], [2, 0, 1], [10, 30, 10]
    r = hs.snapshot_permutation(da, ta, db, tb)
    d, t = np.array(da + db, float), np.array(ta + tb, float)
    obs = d[:3].sum() / t[:3].sum() - d[3:].sum() / t[3:].sum()
    hits = 0
    for c in itertools.combinations(range(6), 3):
        m = np.isin(np.arange(6), c)
        hits += abs(d[m].sum() / t[m].sum() - d[~m].sum() / t[~m].sum()) >= abs(obs) - 1e-12
    assert r["splits"] == 20 and np.isclose(r["p_two_sided"], hits / 20)
    assert hs.snapshot_permutation([0, 0], [10, 10], [0, 0], [10, 10])["p_two_sided"] == 1.0
    m = hs.snapshot_median_permutation([1.0, 2.0, 3.0], [10.0, 11.0, 12.0])
    assert m["splits"] == 20 and np.isclose(m["p_two_sided"], 2 / 20)


def test_plan_has_150_new_tails_per_setting_from_5_new_snapshots(monkeypatch, tmp_path):
    monkeypatch.setattr(hs, "SMOKE", False)
    monkeypatch.setattr(hs, "NEW_OFFSETS", tuple(range(0, 3000, 100)))
    monkeypatch.setattr(hs, "OUT", tmp_path / "out")
    monkeypatch.setattr(hs, "GATES", {nm: tmp_path / "out" / "checks" / f"{nm}.json" for nm in hs.NAMES})
    jobs = hs.plan()
    ext = [j for j in jobs if j.fn == "ext_job"]
    assert {j.args[0] for j in ext} == {"t0.45", "t0.40"} and all(j.long for j in ext)
    tails = [j for j in jobs if j.fn == "tail_job" and not j.key.startswith("check")]
    for nm in hs.NAMES:
        mine = [j for j in tails if j.args[0] == nm]
        assert len(mine) == 150
        assert {j.args[1] for j in mine} == {6, 7, 8, 9, 10}
        assert {j.args[2] for j in mine} == set(range(0, 3000, 100))
        assert all(set(hs.GATES.values()) <= set(j.deps) and hs.ext_folder(nm) / "ext.npz" in j.deps
                   for j in mine)
    checks = [j for j in jobs if j.key.startswith("check")]
    assert len(checks) == 2 and all(j.tier == 0 and len(j.args) == 5 for j in checks)
    assert hs.stop_file("t0.45", 3) == hr.run_folder("t0.45") / "stop3.npz"
    assert hs.stop_file("t0.45", 7) == hs.ext_folder("t0.45") / "stop2.npz"
    spec = hs.tail_rows_spec("t0.40")
    assert len(spec) == 200 and len({s for s, _, _ in spec}) == 10
    assert sum(p == hr.old_base_tail(s, o) for s, o, p in spec) == 25
