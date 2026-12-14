"""Stage 2a, 6 Nov 2026 (OQ-109 option 1): 10 new snapshots at 2,000 points, target 0.45.

* ``plan``: the check first (tier 0, compared with the screen's saved tail); one continuation
  waiting for it; 300 tails (30 per snapshot 11-20) waiting for both.
* ``stop_file``: snapshots 1-10 are the screen's, 11-20 this run's.
* ``rows_spec``: 740 tails from 20 snapshots, with no start used twice.
* the continuation refuses to start anywhere but the screen's end.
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

import stage2a_holdscreen_2026_11_05 as hs  # noqa: E402
import stage2a_proof98_2026_11_06 as pf  # noqa: E402


def _plan(monkeypatch, tmp_path):
    monkeypatch.setattr(pf, "OUT", tmp_path / "out")
    monkeypatch.setattr(pf, "GATE", tmp_path / "out" / "checks" / "g.json")
    monkeypatch.setattr(pf, "EXT", tmp_path / "out" / "ext")
    return pf.plan()


def test_plan_is_check_then_continuation_then_300_tails(monkeypatch, tmp_path):
    jobs = _plan(monkeypatch, tmp_path)
    check = [j for j in jobs if j.tier == 0]
    assert len(check) == 1 and check[0].args == (10, 2900, pf.GATE, pf.SAVED)
    assert pf.SAVED == hs.new_tail_path("t0.45", 10, 2900)
    ext = [j for j in jobs if j.fn == "ext_job"]
    assert len(ext) == 1 and ext[0].deps == (pf.GATE,)
    tails = [j for j in jobs if j.tier == 2]
    assert len(tails) == 300
    assert {j.args[0] for j in tails} == set(range(11, 21))
    assert all(sum(j.args[0] == s for j in tails) == 30 for s in range(11, 21))
    assert all(j.deps == (pf.GATE, pf.EXT / "ext.npz") for j in tails)


def test_stop_files(monkeypatch, tmp_path):
    monkeypatch.setattr(pf, "EXT", tmp_path / "ext")
    assert pf.stop_file(10) == hs.stop_file("t0.45", 10)
    assert pf.stop_file(3) == hs.stop_file("t0.45", 3)
    assert pf.stop_file(11) == tmp_path / "ext" / "stop1.npz"
    assert pf.stop_file(20) == tmp_path / "ext" / "stop10.npz"


def test_740_tails_from_20_snapshots_no_start_twice():
    spec = pf.rows_spec()
    assert len(spec) == 740
    assert len({s for s, _, _ in spec}) == 20
    assert len({(s, o) for s, o, _ in spec}) == 740


def test_continuation_refuses_a_wrong_start(monkeypatch, tmp_path):
    folder = tmp_path / "screen_ext"
    folder.mkdir()
    np.savez(folder / "ext.npz", gap=np.int64(10), stops_absolute=np.array([5, 999_999]), start_bin=np.int64(167_950))
    monkeypatch.setattr(hs, "ext_folder", lambda name: folder)
    monkeypatch.setattr(pf.bb, "_engine", lambda g, over: "engine")
    monkeypatch.setattr(pf.snapshot, "load_snapshot", lambda path, engine: {"meta": {"bin": 251_925}})
    with pytest.raises(RuntimeError, match="CHECK FAILED"):
        pf.ext_job(tmp_path / "ext")
    # the real layout: snapshot 10 at 83,975 bins after the screen continuation's start
    np.savez(folder / "ext.npz", gap=np.int64(10), stops_absolute=np.array([5, 251_925]), start_bin=np.int64(167_950))
    monkeypatch.setattr(pf.snapshot, "load_snapshot", lambda path, engine: {"meta": {"bin": 83_975}})
    monkeypatch.setattr(pf.fz, "drive_resumable", lambda *a, **k: (_ for _ in ()).throw(StopIteration("driven")))
    with pytest.raises(StopIteration, match="driven"):
        pf.ext_job(tmp_path / "ext2")
