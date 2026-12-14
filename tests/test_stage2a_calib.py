"""Stage 2a P3c calibration (same-start twins; dev check, never counts).

* twin a's engine is exactly the main-run engine for layout 0 at G 1.45 (same first bins);
* the twins differ only in poke seed: same layout, thresholds and wave state at the start;
  different poke streams;
* a twin stopped part-way (as Ctrl+C would) and resumed ends bitwise identical to one run
  straight through;
* the pair measures on synthetic data: identical twins flag 0 points; the floor fit recovers
  a known floor; P3c is the main run's formula at the 5 burst stops;
* the calibration refuses a dirty tree and resuming under a different commit.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent), str(_HERE.parent / "scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import stage2a_calib_2026_11_14 as cb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import stage2a_main_2026_11_07 as mr  # noqa: E402


def _bins(engine, n_bins):
    act = np.zeros(n_bins, np.int64)
    fz.advance_bins(engine, n_bins, fz.events(engine.geom.n_points, mr.CHUNK), act, None, 0, mr.CHUNK)
    return act


def test_the_declared_setup():
    assert (cb.SEED, cb.N0, cb.GAIN) == (0, 2000, 1.45) and cb.GAIN in mr.STARTS[2000]
    assert cb.POKE_SEEDS == {"a": 1_000_003, "b": 2_000_006, "c": 3_000_009}
    assert len(set(cb.POKE_SEEDS.values())) == 3
    # no twin shares a poke stream with a counted 2a layout (seeds 1-3: 1,000,004-1,000,006)
    assert not set(cb.POKE_SEEDS.values()) & {s + 1_000_003 for s in mr.SEEDS}


def test_twin_a_is_the_main_run_engine():
    a, cfg_a = cb.make_engine(cb.POKE_SEEDS["a"])
    m, cfg_m = mr.make_engine(0, 2000, 1.45, dev=True)
    cfg_a.pop("run", None), cfg_m.pop("run", None)
    assert cfg_a == cfg_m  # same physics; only the run's own labels differ
    assert int(a.rng_state[0]) == int(m.rng_state[0])
    assert np.array_equal(_bins(a, 300), _bins(m, 300))
    assert np.array_equal(a.theta_now, m.theta_now)


def test_twins_differ_only_in_poke_seed():
    a, _ = cb.make_engine(cb.POKE_SEEDS["a"])
    b, _ = cb.make_engine(cb.POKE_SEEDS["b"])
    assert np.array_equal(a.geom.points, b.geom.points) and np.array_equal(a.geom.threads, b.geom.threads)
    assert np.array_equal(a.point_theta, b.point_theta) and np.array_equal(a.theta_now, b.theta_now)
    assert np.array_equal(a.lines.buf, b.lines.buf) and np.array_equal(a.input_points, b.input_points)
    assert int(a.rng_state[0]) != int(b.rng_state[0])
    assert not np.array_equal(_bins(a, 300), _bins(b, 300))


def test_a_stopped_twin_resumes_bitwise(tmp_path):
    def drive(folder, interrupt):
        e, _ = cb.make_engine(cb.POKE_SEEDS["b"])
        lay = mr.layout(600)
        return fz.drive_resumable(e, lay["total"], stops=[lay["half"]] + lay["hold_stops"], state_marks=[],
                                  folder=folder, chunk=mr.CHUNK, smooth=mr.SMOOTH, fraction=mr.RHYTHM_FRACTION,
                                  record_every=100, check_every=100, interrupt_at=interrupt), e

    (act1, pk1, _), e1 = drive(tmp_path / "straight", None)
    with pytest.raises(KeyboardInterrupt):
        drive(tmp_path / "stopped", 250)
    (act2, pk2, _), e2 = drive(tmp_path / "stopped", None)
    assert np.array_equal(act1, act2) and np.array_equal(pk1, pk2)
    assert np.array_equal(e1.theta_now, e2.theta_now) and np.array_equal(e1.lines.buf, e2.lines.buf)
    s1 = np.load(tmp_path / "straight" / "stop44.npz")["theta_now"]
    s2 = np.load(tmp_path / "stopped" / "stop44.npz")["theta_now"]
    assert np.array_equal(s1, s2)


def test_pair_measures_on_synthetic_data():
    rng = np.random.default_rng(1)
    times = np.linspace(1.75, 3.5, 43)
    ta = 0.35 * np.exp(rng.normal(0, 0.01, (43, 2000)))
    same = cb.pair_numbers(ta, ta.copy(), times)
    assert same["p3c"]["flagged"] == 0 and same["gap_last"] == 0.0
    tb = ta * np.exp(rng.normal(0, 0.01, (43, 2000)))
    res = cb.pair_numbers(ta, tb, times)
    idx = [k - 1 for k in mr.BURST_STOP_INDEX]
    assert res["p3c"] == mr.p3c_flags(ta[idx], tb[idx])
    assert len(res["gap_by_stop"]) == 43 and len(res["sliding_p3c"]) == 5
    gap = 0.006 + 0.02 * np.exp(-(times - times[0]) / 0.6)
    fit = cb.gap_fit(times, gap)
    assert abs(fit["floor"] - 0.006) < 1e-6 and abs(fit["decay_tau_theta"] - 0.6) < 1e-4


def test_the_guard(monkeypatch, tmp_path):
    monkeypatch.setattr(cb, "out_dir", lambda: tmp_path)
    monkeypatch.setattr(cb.provenance, "git_info",
                        lambda repo: {"complete": False, "commit": "x", "dirty": True, "notes": ["dirty"]})
    with pytest.raises(SystemExit, match="dirty"):
        cb.guard()
    monkeypatch.setattr(cb.provenance, "git_info",
                        lambda repo: {"complete": True, "commit": "c1", "dirty": False, "notes": []})
    cb.guard()
    cb.guard()  # same commit resumes
    monkeypatch.setattr(cb.provenance, "git_info",
                        lambda repo: {"complete": True, "commit": "c2", "dirty": False, "notes": []})
    with pytest.raises(SystemExit, match="different code"):
        cb.guard()
