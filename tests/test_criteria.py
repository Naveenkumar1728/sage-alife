"""The Stage 1 criteria evaluator (CLAUDE.md §15.4 S3; PREREGISTRATION.md §3, §4).

Synthetic cases cover every outcome -- PASS, FAIL through each of criteria 1-5,
INCONCLUSIVE (seeds disagree, a run missing, UNDERPOWERED, an early stop inside
the window, the control UNDERPOWERED) and INVALID -- and the pilot data (seed 0)
must reproduce the pre-registration's own classification: no window at either size.
"""

from __future__ import annotations

import copy
import json
import sys
import tempfile
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for _p in (str(_HERE), str(_HERE.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sage import criteria, measure  # noqa: E402
from sage_testkit import REPO_ROOT  # noqa: E402

GRID = [1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9]
SEEDS = (1, 2, 3)


def _rec(cls, saturated=False, early=False, c5=None):
    return {"tail_class": cls, "saturated": saturated, "early_stopped": early,
            "c5": c5 or {"fitted": True, "passes": False, "underpowered": False,
                         "surrogates_passing": 0}}


def _classes(slow_from, slow_to, grid=GRID, saturated_from=1.8):
    out = {}
    for g in grid:
        cls = "dies" if g < slow_from else ("slow_fade" if g <= slow_to else "holds")
        out[g] = _rec(cls, saturated=g >= saturated_from)
    return out


def _passing():
    """A world in which every criterion holds for every seed."""
    c1 = _classes(1.4, 1.5)                    # window 1.4-1.5, centre 1.45
    c3s = _classes(1.6, 1.7)                   # window 1.6-1.7, centre 1.65
    c3max = {g: r for g, r in _classes(1.4, 1.4).items() if 1.2 <= g <= 1.6}  # centre 1.40
    c2 = {}
    for g in (1.2, 1.3, 1.4, 1.5, 1.6, 1.7):
        inside = g in (1.4, 1.5)
        c2[g] = _rec("dies", c5={"fitted": True, "passes": inside, "underpowered": False,
                                 "surrogates_passing": 0})
    lin = {g: _rec("dies") for g in GRID}      # the control has no window
    legs = {"C1": c1, "C3_2000": c3s, "C3max": c3max, "C2": c2, "C1_linear": lin,
            "C2_linear": copy.deepcopy(lin)}
    return {leg: {s: copy.deepcopy(v) for s in SEEDS} for leg, v in legs.items()}


def _run(results):
    return criteria.evaluate(GRID, results, SEEDS)


def test_pass():
    out = _run(_passing())
    assert out["verdict"] == "PASS", out
    assert all(v == "holds" for v in out["summary"].values())
    shift = out["per_seed"]["1"]["4"]["detail"]
    assert abs(shift["shift_per_doubling_5000_nmax"] - 0.05) < 1e-9


def test_fail_criterion_1_no_window_anywhere():
    r = _passing()
    for s in SEEDS:
        r["C1"][s] = _classes(1.45, 1.45)  # no slow-fade grid value: dies -> holds
    out = _run(r)
    assert out["verdict"] == "FAIL" and out["summary"]["1"] == "fails"
    assert out["summary"]["2"] == out["summary"]["3"] == out["summary"]["5"] == "not_evaluable"


def test_fail_criterion_1_window_not_contiguous():
    r = _passing()
    for s in SEEDS:
        r["C1"][s][1.2] = _rec("slow_fade")
    out = _run(r)
    assert out["summary"]["1"] == "fails" and "contiguous" in out["per_seed"]["1"]["1"]["reason"]


def test_criterion_1_per_seed_split_none_and_window():
    """PREREGISTRATION.md §3 criterion 1, per seed: split slow-fade values -> fails, with
    the reason; no slow-fade value -> fails; one contiguous range -> holds. The seeds
    disagree, so criterion 1 is INCONCLUSIVE overall (§3)."""
    r = _passing()
    r["C1"][1] = _classes(1.45, 1.45)            # no slow-fade value: dies -> holds
    r["C1"][3][1.5] = _rec("dies")               # slow fade 1.4 only ...
    r["C1"][3][1.6] = _rec("slow_fade")          # ... and 1.6: split by 1.5
    out = _run(r)
    c1 = {s: out["per_seed"][str(s)]["1"] for s in SEEDS}
    assert c1[1]["status"] == "fails" and "no grid G" in c1[1]["reason"]
    assert c1[2]["status"] == "holds" and c1[2]["detail"]["window"] == [1.4, 1.5]
    assert c1[3]["status"] == "fails"
    assert "not one contiguous range" in c1[3]["reason"] and "[1.4, 1.6]" in c1[3]["reason"]
    assert out["summary"]["1"] == "seeds_disagree"


def test_fail_criterion_2():
    r = _passing()
    for s in SEEDS:
        r["C1"][s][1.1] = _rec("holds")  # holds below the window
    out = _run(r)
    assert out["verdict"] == "FAIL" and out["summary"]["2"] == "fails"


def test_window_at_the_lowest_grid_g_fails_criterion_2():
    r = _passing()
    for s in SEEDS:
        r["C1"][s] = _classes(1.0, 1.1)
    out = _run(r)
    assert out["summary"]["2"] == "fails" and "lowest grid G" in out["per_seed"]["2"]["2"]["reason"]


def test_fail_criterion_3():
    r = _passing()
    for s in SEEDS:
        r["C1"][s][1.7] = _rec("dies")  # dies above the window
    out = _run(r)
    assert out["verdict"] == "FAIL" and out["summary"]["3"] == "fails"


def test_fail_criterion_4_the_drift_does_not_shrink():
    r = _passing()
    for s in SEEDS:  # N_max window at 1.2: centre moves 0.25 per doubling, more than 0.151
        r["C3max"][s] = {g: rr for g, rr in _classes(1.2, 1.2).items() if 1.1 <= g <= 1.4}
    out = _run(r)
    assert out["verdict"] == "FAIL" and out["summary"]["4"] == "fails"


def test_fail_criterion_4_no_window_at_one_size():
    r = _passing()
    for s in SEEDS:
        r["C3_2000"][s] = _classes(1.65, 1.65)
    out = _run(r)
    assert out["summary"]["4"] == "fails" and "2000" in out["per_seed"]["1"]["4"]["reason"]


def test_fail_criterion_5():
    r = _passing()
    for s in SEEDS:
        r["C2"][s][1.6]["c5"]["passes"] = True  # the test also passes at the neighbour above
    out = _run(r)
    assert out["verdict"] == "FAIL" and out["summary"]["5"] == "fails"


def test_fail_criterion_5_surrogates():
    r = _passing()
    for s in SEEDS:
        r["C2"][s][1.4]["c5"]["surrogates_passing"] = 2
    out = _run(r)
    assert out["summary"]["5"] == "fails" and "surrogates" in out["per_seed"]["1"]["5"]["reason"]


def test_inconclusive_seeds_disagree():
    r = _passing()
    r["C1"][3] = _classes(1.45, 1.45)  # seed 3 has no window
    out = _run(r)
    assert out["verdict"] == "INCONCLUSIVE"
    assert out["summary"]["1"] == "seeds_disagree"


def test_inconclusive_a_run_is_missing():
    r = _passing()
    for s in SEEDS:
        del r["C2"][s][1.6]
    out = _run(r)
    assert out["verdict"] == "INCONCLUSIVE" and out["summary"]["5"] == "not_evaluable"


def test_inconclusive_underpowered():
    r = _passing()
    r["C2"][2][1.5]["c5"]["underpowered"] = True
    out = _run(r)
    assert out["verdict"] == "INCONCLUSIVE" and out["summary"]["5"] == "underpowered"


def test_inconclusive_early_stop_inside_the_window():
    r = _passing()
    r["C1"][1][1.4]["early_stopped"] = True
    out = _run(r)
    assert out["verdict"] == "INCONCLUSIVE" and out["summary"]["1"] == "not_evaluable"
    assert "repeat" in out["per_seed"]["1"]["1"]["reason"]


def test_invalid_the_control_passes():
    r = _passing()
    for s in SEEDS:
        r["C1_linear"][s] = copy.deepcopy(r["C1"][s])
        r["C2_linear"][s] = copy.deepcopy(r["C2"][s])
    out = _run(r)
    assert out["verdict"] == "INVALID" and out["summary"]["6"] == "fails"


def test_inconclusive_the_control_is_underpowered():
    r = _passing()
    for s in SEEDS:
        r["C1_linear"][s] = copy.deepcopy(r["C1"][s])
        r["C2_linear"][s] = copy.deepcopy(r["C2"][s])
        r["C2_linear"][s][1.4]["c5"]["underpowered"] = True
    out = _run(r)
    assert out["verdict"] == "INCONCLUSIVE" and out["summary"]["6"] == "underpowered"


def test_n_max_band_not_bracketed_cannot_be_evaluated():
    r = _passing()
    for s in SEEDS:
        r["C3max"][s] = {g: rr for g, rr in r["C3max"][s].items() if g >= 1.4}  # no dying G
    out = _run(r)
    assert out["summary"]["4"] == "not_evaluable"
    assert "bracketed" in out["per_seed"]["1"]["4"]["detail"]["10000"]


def test_precedence_a_definite_fail_outranks_an_inconclusive_criterion():
    """OQ-72 (a), confirmed §15.5: criterion 2 fails for every seed, criterion 5 is
    UNDERPOWERED -> FAIL."""
    r = _passing()
    for s in SEEDS:
        r["C1"][s][1.1] = _rec("holds")
    r["C2"][1][1.5]["c5"]["underpowered"] = True
    out = _run(r)
    assert out["summary"]["2"] == "fails" and out["summary"]["5"] == "underpowered"
    assert out["verdict"] == "FAIL"
    assert criteria.VERDICT_PRECEDENCE == ("INVALID", "FAIL", "INCONCLUSIVE", "PASS")


def test_precedence_b_a_broken_control_outranks_a_fail():
    """OQ-72 (b), confirmed §15.5: the control passes 1, 2, 3 and 5 for every seed while
    criterion 2 fails for every seed -> INVALID."""
    r = _passing()
    for s in SEEDS:
        r["C1_linear"][s] = copy.deepcopy(r["C1"][s])
        r["C2_linear"][s] = copy.deepcopy(r["C2"][s])
        r["C1"][s][1.1] = _rec("holds")
    out = _run(r)
    assert out["summary"]["2"] == "fails" and out["summary"]["6"] == "fails"
    assert out["verdict"] == "INVALID"


def test_precedence_c_the_control_passing_for_some_seeds_is_inconclusive():
    """OQ-72 (c), confirmed §15.5: the control passes 1, 2, 3 and 5 for one or two seeds
    only -> the seeds disagree on criterion 6 -> INCONCLUSIVE; INVALID only if all three."""
    for n_passing in (1, 2, 3):
        r = _passing()
        for s in SEEDS[:n_passing]:
            r["C1_linear"][s] = copy.deepcopy(r["C1"][s])
            r["C2_linear"][s] = copy.deepcopy(r["C2"][s])
        out = _run(r)
        if n_passing < len(SEEDS):
            assert out["summary"]["6"] == "seeds_disagree"
            assert out["verdict"] == "INCONCLUSIVE"
        else:
            assert out["summary"]["6"] == "fails" and out["verdict"] == "INVALID"


def test_the_verdict_files_from_a_queue():
    """load_results reads a queue's run folders; write_verdict writes JSON and plain English."""
    from sage import runner

    r = _passing()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        specs = []
        for leg, mode, key in (("C1", "excitable", "C1"), ("C2", "excitable", "C2"),
                               ("C3", "excitable", "C3_2000"), ("C3max", "excitable", "C3max")):
            for s in SEEDS:
                for g, rec in r[key][s].items():
                    spec = runner.RunSpec(run_id=f"{leg}_{g:g}_s{s}", leg=leg, n0=1, gain=g,
                                          mode=mode, seed=s, r_poke=1.0, bins_after_transient=1,
                                          tail_bins=1, early_stop=False, dev=True)
                    folder = root / spec.run_id
                    folder.mkdir()
                    spec.folder = str(folder)
                    (folder / "status.json").write_text('{"state": "done"}', encoding="utf-8")
                    measured = {"undriven_tail": {"class": rec["tail_class"]},
                                "saturation": {"saturated": rec["saturated"]},
                                "stopped_early": rec["early_stopped"]}
                    if leg == "C2":
                        measured["avalanches"] = {"fitted": True,
                                                  "passes_criterion_5_test": rec["c5"]["passes"]}
                        measured["criterion_5_power"] = {"computed": True, "underpowered": False}
                        measured["surrogates"] = {"passing_the_criterion_5_test": 0}
                    (folder / "measurement.json").write_text(json.dumps(measured), encoding="utf-8")
                    specs.append(spec)
        for leg in ("C1", "C2"):  # the scaled linear runs: one folder per G
            for s in SEEDS:
                spec = runner.RunSpec(run_id=f"{leg}_lin_s{s}", leg=leg, n0=1, gain=1.0,
                                      mode="linear", seed=s, r_poke=1.0, bins_after_transient=1,
                                      tail_bins=1, early_stop=False, dev=True,
                                      scaled_gains=list(GRID))
                folder = root / spec.run_id
                folder.mkdir()
                spec.folder = str(folder)
                (folder / "status.json").write_text('{"state": "done"}', encoding="utf-8")
                for g in GRID:
                    target = runner.scaled_folder(folder, g)
                    target.mkdir(parents=True)
                    (target / "measurement.json").write_text(json.dumps(
                        {"undriven_tail": {"class": "dies"}, "saturation": {"saturated": False},
                         "avalanches": {"fitted": True, "passes_criterion_5_test": False},
                         "criterion_5_power": {"computed": True, "underpowered": False},
                         "surrogates": {"passing_the_criterion_5_test": 0}}), encoding="utf-8")
                specs.append(spec)
        runner.save_queue(root, specs)
        results, unfinished = criteria.load_results(root)
        assert not unfinished
        out = criteria.evaluate(GRID, results, SEEDS)
        assert out["verdict"] == "PASS", out["reasons"]
        json_path, md_path = criteria.write_verdict(root, out, unfinished)
        text = md_path.read_text(encoding="utf-8")
        assert "## **PASS**" in text and "cannot tell a power law from a lognormal" in text
        assert json.loads(json_path.read_text(encoding="utf-8"))["verdict"] == "PASS"


def test_the_pilot_data_show_no_window_at_either_size():
    """S3: on the pilots (seed 0) the evaluator must reproduce the pre-registration's own
    classification (PREREGISTRATION.md §7): no window at N0 = 2,000 or 5,000."""
    rows = json.loads((REPO_ROOT / "reports" / "finescan_2026-10-16_summary.json")
                      .read_text(encoding="utf-8"))["rows"]
    fade = {2000: 40, 5000: 53}  # §15.3 U2
    by_size = {2000: {}, 5000: {}}
    for r in rows:  # the fine-scan copy of a duplicated run comes first
        by_size[r["n0"]].setdefault(r["G"], _rec(
            measure.classify_tail(r["network_quiet_onset_bins"], fade[r["n0"]]),
            saturated=r["saturated"]))
    for n0, records in by_size.items():
        grid = sorted(records)
        status, values = criteria.window(grid, records)
        assert status.status == "fails", (n0, status.reason)
        slow = [g for g in grid if records[g]["tail_class"] == "slow_fade"]
        if n0 == 2000:
            assert slow == [1.475, 1.525, 1.55, 1.575] and records[1.5]["tail_class"] == "holds"
            assert "contiguous" in status.reason
        else:
            assert slow == [] and records[1.4]["tail_class"] == "dies"
            assert records[1.45]["tail_class"] == "holds"
            assert "no grid G" in status.reason


def test_a_needed_run_that_cannot_be_fitted_makes_criterion_5_not_evaluable():
    """OQ-73 option (A), §15.7, PREREGISTRATION.md §4 ("fit impossible"): the neighbour
    above the window has no fit -> criterion 5 cannot be evaluated, not "fails"."""
    r = _passing()
    for s in SEEDS:
        r["C2"][s][1.6]["c5"] = {"fitted": False, "passes": None, "underpowered": None,
                                 "surrogates_passing": None}
    out = _run(r)
    assert out["summary"]["5"] == "not_evaluable"
    assert "fit not possible at G = [1.6]" in out["per_seed"]["1"]["5"]["reason"]
    assert out["verdict"] == "INCONCLUSIVE"
