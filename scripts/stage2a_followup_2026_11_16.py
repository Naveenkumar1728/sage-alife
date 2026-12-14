"""Stage 2a P3c follow-up (STAGE2A_FOLLOWUP_RULEBOOK.md, LOCKED 16 Nov 2026).

**Designed after the 2a FAIL; 2a stays FAIL.** Every number here is the rule book's.

Layouts 20, 21, 22 at 2,000 points; locked A6 + B2; r_poke 20; 5 tau_theta (419,876 bins);
settled half from bin 209,938, with 43 hold stops in it. Per layout, 5 runs:

  G 1.00, G 1.45, G 2.00   poke seed = layout seed + 1,000,003   (the start runs)
  G 1.45 twin 2            poke seed = layout seed + 2 x 1,000,003
  G 1.45 twin 3            poke seed = layout seed + 3 x 1,000,003

P3c at hold stops 9, 17, 26, 34, 43 with the 2a per-point formula. The layout's twin pairs are
the 3 pairs among its 3 runs at G 1.45; L = their largest count. A start pair passes if its
count <= 1.25 x L. A layout fails if any of its 3 start pairs fails. Verdict: FAIL if all 3
layouts fail; PASS if all 9 start pairs pass; otherwise INCONCLUSIVE.

  python scripts/stage2a_followup_2026_11_16.py run       # the counted run: start or resume
  python scripts/stage2a_followup_2026_11_16.py status    # progress, read-only
  python scripts/stage2a_followup_2026_11_16.py verdict   # rebuild the verdict from saved runs
  python scripts/stage2a_followup_2026_11_16.py trial     # seed 0, 3,000-bin runs; never counts

Each run checkpoints every 10,000 bins; Ctrl+C stops safely and the same command resumes
bitwise. The counted run refuses a dirty tree and refuses to resume under a different commit
than the one it started with. Output: runs/stage2a_followup/ (trial: runs/stage2a_followup_trial/).
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage2a_calib_luck_2026_11_15 as luck  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
import stage2a_main_2026_11_07 as mr  # noqa: E402
from sage import config, provenance, runner, sim, stage2a_lock  # noqa: E402

# ---------------------------------------------------------------- the rule book's numbers

SEEDS = (20, 21, 22)
TRIAL_SEED = 0
N0 = 2000
RUN_TAU = 5.0
R_POKE = 20.0
P = runner._POKE_SEED_OFFSET  # 1,000,003
# run label -> (G, poke seed offset multiple)
RUNS = {"G1.00": (1.00, 1), "G1.45": (1.45, 1), "G2.00": (2.00, 1), "G1.45_t2": (1.45, 2), "G1.45_t3": (1.45, 3)}
START_PAIRS = (("G1.00", "G1.45"), ("G1.00", "G2.00"), ("G1.45", "G2.00"))
TWIN_PAIRS = (("G1.45", "G1.45_t2"), ("G1.45", "G1.45_t3"), ("G1.45_t2", "G1.45_t3"))
MARGIN = 1.25
CHECK_EVERY = 10_000
WORKERS = 3
TRIAL_BINS = 3000
LABEL = "designed after the 2a FAIL; 2a stays FAIL"

_TRIAL_ENV = "SAGE_STAGE2A_FOLLOWUP_TRIAL"


def trial() -> bool:
    return os.environ.get(_TRIAL_ENV) == "1"


def _use(is_trial: bool) -> None:
    os.environ[_TRIAL_ENV] = "1" if is_trial else "0"  # workers read the env


def out_dir() -> Path:
    return REPO / "runs" / ("stage2a_followup_trial" if trial() else "stage2a_followup")


def seeds() -> tuple:
    return (TRIAL_SEED,) if trial() else SEEDS


def run_folder(seed: int, label: str) -> Path:
    return out_dir() / f"seed{seed}" / label


def poke_seed(seed: int, label: str) -> int:
    return seed + RUNS[label][1] * P


# ---------------------------------------------------------------- one run

def make_engine(seed: int, label: str):
    gain = RUNS[label][0]
    dev = trial()
    cfg = config.load(REPO / "configs" / "baseline.toml")
    spec = runner.RunSpec(run_id=f"stage2a_followup_s{seed}_{label}", leg="stage2a_followup", n0=N0, gain=gain,
                          mode="excitable", seed=seed, r_poke=R_POKE, bins_after_transient=1,
                          tail_bins=mr.TAIL_BINS, early_stop=False, dev=dev, reportable=not dev)
    run_cfg = config.apply_overrides(runner._run_config(cfg, spec), stage2a_lock.LOCKED_OVERRIDES)
    config.validate(run_cfg, for_run=True)
    runner.check_a6_allowed(run_cfg, spec)
    runner.check_mechanisms_allowed(run_cfg, spec)
    frozen = json.loads((REPO / "runs" / "phaseC" / f"reference_N{N0}.json").read_text())
    geom, _, table = runner.build_substrate(run_cfg, spec, frozen)
    return sim.build_sim(geom, table, run_cfg, poke_seed=poke_seed(seed, label)), run_cfg


def total_bins(engine) -> int:
    if trial():
        return TRIAL_BINS
    return int(round(RUN_TAU * stage2a_lock.A6["homeostasis.tau_theta"] / mr._bin_tu(engine)))


def run_job(seed: int, label: str) -> None:
    folder = run_folder(seed, label)
    if (folder / "run.npz").is_file():
        return
    engine, run_cfg = make_engine(seed, label)
    lay = mr.layout(total_bins(engine))
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / "config.json").is_file():
        mr._write(folder / "config.json", {"label": LABEL, "resolved_config": run_cfg, "seed": seed,
                                           "poke_seed": poke_seed(seed, label), "n0": N0, "G": RUNS[label][0],
                                           "run": label, "trial": trial(), "layout": lay,
                                           "provenance": provenance.collect(REPO)})
    t0 = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, lay["total"], stops=[lay["half"]] + lay["hold_stops"],
                                      state_marks=[], folder=folder, chunk=mr.CHUNK, smooth=mr.SMOOTH,
                                      fraction=mr.RHYTHM_FRACTION, record_every=mr.RECORD_EVERY,
                                      check_every=min(CHECK_EVERY, lay["total"]))
    fz._write_atomic(folder / "run.npz", activity=act, poked=pk, record=rec, theta_end=engine.theta_now,
                     half=lay["half"], total=lay["total"], hold_stops=np.array(lay["hold_stops"]),
                     bin_tu=mr._bin_tu(engine), gain=RUNS[label][0], seed=seed,
                     poke_seed=poke_seed(seed, label), seconds_last_session=time.perf_counter() - t0)
    fz.clear_progress(folder)


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


def plan() -> list[fz.Job]:
    """Layout by layout; within a layout the 3 start runs, then the 2 twins."""
    jobs = []
    for i, seed in enumerate(seeds()):
        for j, label in enumerate(RUNS):
            out = run_folder(seed, label) / "run.npz"
            if not out.is_file():
                jobs.append(fz.Job(key=f"s{seed}_{label}", tier=0, order=10 * i + j, fn="run_job",
                                   args=(seed, label), out=out, long=True))
    return jobs


# ---------------------------------------------------------------- the verdict

def thetas(seed: int, label: str, stops) -> np.ndarray | None:
    """(len(stops), points) of theta_i / G at the given hold stops (1-based)."""
    rows = [mr.snapshot_array(run_folder(seed, label) / f"stop{k + 1}.npz", "theta_now") for k in stops]
    return None if any(r is None for r in rows) else np.array(rows) / RUNS[label][0]


def p3c_count(a: np.ndarray, b: np.ndarray) -> int:
    return int(mr.p3c_flags(a, b)["flagged"])


def flagged_points(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ma, mb = a.mean(0), b.mean(0)
    sa, sb = a.std(0, ddof=1), b.std(0, ddof=1)
    return np.flatnonzero(np.abs(ma - mb) > luck.T8 * np.sqrt((sa ** 2 + sb ** 2) / 5))


def layout_result(twin_counts: dict, start_counts: dict) -> dict:
    """The rule book §8-§10 for one layout, from its pair counts."""
    big = max(twin_counts.values())
    limit = MARGIN * big
    pairs = {k: {"count": c, "pass": bool(c <= limit)} for k, c in start_counts.items()}
    return {"twin_counts": twin_counts, "largest_twin": big, "limit": limit, "start_pairs": pairs,
            "fail": not all(p["pass"] for p in pairs.values())}


def verdict_from(layouts: dict) -> tuple[str, list[str]]:
    """§10. ``layouts``: {seed: layout_result}. FAIL if every layout fails; PASS if every
    start pair passes; otherwise INCONCLUSIVE."""
    fails = [s for s, r in layouts.items() if r["fail"]]
    if layouts and len(fails) == len(layouts):
        return "FAIL", [f"P3c fails on every layout ({', '.join(map(str, fails))})"]
    if layouts and not fails:
        return "PASS", ["every start pair is within 1.25 x its layout's largest twin-pair count"]
    return "INCONCLUSIVE", [f"P3c fails on layout(s) {', '.join(map(str, fails))} only"]


def reported(seed: int) -> dict:
    """§11: reported only, never pass/fail."""
    burst = list(mr.BURST_STOP_INDEX)
    allk = list(range(1, mr.HOLD_STOPS + 1))
    th5 = {lb: thetas(seed, lb, burst) for lb in RUNS}
    th43 = {lb: thetas(seed, lb, allk) for lb in RUNS}
    with np.load(run_folder(seed, "G1.45") / "run.npz") as z:
        times = np.asarray(z["hold_stops"], float) * float(z["bin_tu"]) / stage2a_lock.A6["homeostasis.tau_theta"]
    out = {"pairs": {}, "runs": {}}
    for a, b in START_PAIRS + TWIN_PAIRS:
        signed = float((np.log(th5[a]) - np.log(th5[b])).mean())
        if RUNS[a][0] > RUNS[b][0]:
            signed = -signed  # lower start minus higher start
        d = np.abs(np.log(th43[a]) - np.log(th43[b])).mean(axis=1)
        sliding = []
        for s0 in range(0, mr.HOLD_STOPS - 16, 6):
            w = [s0 + 4 * i for i in range(5)]
            sliding.append({"window_end_tau_theta": round(float(times[w[-1]]), 3),
                            "flagged": p3c_count(th43[a][w], th43[b][w])})
        out["pairs"][f"{a} vs {b}"] = {"signed_gap": signed, "gap_by_stop": [round(float(x), 5) for x in d],
                                       "gap_fit": _gap_fit(times, d), "sliding_p3c": sliding,
                                       "flagged_points": flagged_points(th5[a], th5[b]).tolist()}
    tw = [out["pairs"][f"{a} vs {b}"]["signed_gap"] for a, b in TWIN_PAIRS]
    out["twin_signed_gap_range"] = [min(tw), max(tw)]
    sets = [set(out["pairs"][f"{a} vs {b}"]["flagged_points"]) for a, b in START_PAIRS]
    out["flagged_in_all_3_start_pairs"] = len(sets[0] & sets[1] & sets[2])
    for lb in RUNS:
        with np.load(run_folder(seed, lb) / "run.npz") as z:
            half, total = int(z["half"]), int(z["total"])
            act, pk, rec = z["activity"], z["poked"], z["record"]
            s = mr.settles(act, rec, half, total, N0, float(z["bin_tu"]),
                           stage2a_lock.A6["homeostasis.tau_theta"], stage2a_lock.A6["homeostasis.target_rate"])
            fired = float(act[half:].sum())
            out["runs"][lb] = {"mean_theta_over_G_end": float(np.mean(z["theta_end"]) / RUNS[lb][0]),
                               "m_direct": 1 - float(pk[half:].sum()) / fired if fired else None,
                               "theta_drift_per_tau_theta": s["theta_log_drift_per_tau_theta"],
                               "hours_last_session": float(z["seconds_last_session"]) / 3600}
    out["luck_fail_from_these_twins"] = luck_from_twins(np.array([th5[lb] for lb in ("G1.45", "G1.45_t2", "G1.45_t3")]))
    return out


def _gap_fit(times, d) -> dict:
    import warnings
    from scipy.optimize import curve_fit
    f = lambda x, a, b, T: a + b * np.exp(-(x - times[0]) / T)  # noqa: E731
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            p, _ = curve_fit(f, times, d, p0=(float(d[-1]), float(d[0] - d[-1]), 1.0), maxfev=20000)
        return {"floor": float(p[0]), "amplitude": float(p[1]), "decay_tau_theta": float(p[2])}
    except Exception as e:  # noqa: BLE001
        return {"failed": str(e)}


def luck_from_twins(x: np.ndarray, reps: int = 2000, seed: int = 20261116) -> dict:
    """§8 (reported only): the 15 Nov luck-fail model refitted to this layout's 3 twins,
    one layout's chance of failing by luck under the null, at the locked margin."""
    rng = np.random.default_rng(seed)
    observed = [int(luck.flags(x[i], x[j])) for i, j in [(0, 1), (0, 2), (1, 2)]]
    common, w = luck.fit(x)
    kappa = luck.calibrate_kappa(common, w, float(np.mean(observed)), rng)
    sims = luck.simulate(common, w, kappa, 5, reps, rng)
    sp = luck.pair_counts(sims, [(3, 0), (3, 4), (0, 4)])
    tmax = luck.pair_counts(sims, [(0, 1), (0, 2), (1, 2)]).max(-1, keepdims=True)
    fail = sp > MARGIN * tmax
    lay = float(fail.any(-1).mean())
    return {"observed_twin_counts": observed, "kappa": kappa, "pair": float(fail.mean()), "layout": lay,
            "reps": reps}


def evaluate() -> dict:
    burst = list(mr.BURST_STOP_INDEX)
    layouts, missing = {}, []
    for seed in seeds():
        th = {lb: thetas(seed, lb, burst) for lb in RUNS}
        if any(v is None for v in th.values()):
            missing.append(seed)
            continue
        twins = {f"{a} vs {b}": p3c_count(th[a], th[b]) for a, b in TWIN_PAIRS}
        starts = {f"{a} vs {b}": p3c_count(th[a], th[b]) for a, b in START_PAIRS}
        layouts[seed] = layout_result(twins, starts)
    if missing:
        return {"verdict": None, "reasons": [f"layouts not complete: {missing}"], "layouts": layouts}
    v, reasons = verdict_from(layouts)
    rep = {seed: reported(seed) for seed in layouts}
    lays = [rep[s]["luck_fail_from_these_twins"]["layout"] for s in rep]
    any9 = 1 - float(np.prod([1 - p for p in lays]))
    return {"label": LABEL, "trial": trial(), "verdict": v, "reasons": reasons, "layouts": layouts,
            "reported": rep, "luck_fail_any_of_9_from_these_twins": any9,
            "commit": provenance.git_info(REPO)["commit"]}


def write_verdict() -> dict:
    res = evaluate()
    mr._write(out_dir() / "verdict.json", res)
    t = " (TRIAL, never counts)" if trial() else ""
    lines = [f"# Stage 2a P3c follow-up — verdict{t}", "", f"**{LABEL}.**", "",
             f"**Verdict: {res['verdict']}**", ""] + [f"- {r}" for r in res["reasons"]] + [""]
    for seed, r in res["layouts"].items():
        lines += [f"## Layout {seed}", "",
                  f"Twin-pair counts: {r['twin_counts']}; largest {r['largest_twin']}; limit 1.25 x = {r['limit']:.2f}", ""]
        lines += [f"- {k}: {p['count']} ({'pass' if p['pass'] else 'FAIL'})" for k, p in r["start_pairs"].items()]
        lines += [f"- Layout: {'FAIL' if r['fail'] else 'pass'}", ""]
    if res.get("reported"):
        lines += ["## Reported only", "",
                  f"Luck-fail rate re-estimated from these twins (≥ 1 of 9 start pairs failing by chance): "
                  f"{100 * res['luck_fail_any_of_9_from_these_twins']:.1f}% (15 Nov one-layout model: 2.8%). "
                  "The verdict is unchanged by it.", ""]
        for seed, r in res["reported"].items():
            lines += [f"- Layout {seed}: signed gaps (lower start minus higher) " + ", ".join(
                f"{a} vs {b} {100 * r['pairs'][f'{a} vs {b}']['signed_gap']:+.2f}%" for a, b in START_PAIRS)
                + f"; twin range {100 * r['twin_signed_gap_range'][0]:+.2f}% to "
                f"{100 * r['twin_signed_gap_range'][1]:+.2f}%; flagged in all 3 start pairs: "
                f"{r['flagged_in_all_3_start_pairs']}"]
        lines += ["", "Full detail: verdict.json. A PASS shows nothing about meaning, cognition or consciousness."]
    (out_dir() / "VERDICT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return res


# ---------------------------------------------------------------- commands

def guard() -> None:
    git = provenance.git_info(REPO)
    out_dir().mkdir(parents=True, exist_ok=True)
    mf = out_dir() / "manifest.json"
    man = mr._load(mf) or {"sessions": []}
    if not trial():
        if not git["complete"]:
            raise SystemExit("The counted follow-up refuses to start: the working tree is dirty or has no commit ("
                             + "; ".join(git["notes"]) + "). Commit first.")
        if man["sessions"] and man["sessions"][0]["commit"] != git["commit"]:
            raise SystemExit(f"The counted follow-up started under commit {man['sessions'][0]['commit']}; the code is "
                             f"now at {git['commit']}. It refuses to resume under different code.")
    man["sessions"].append({"commit": git["commit"], "dirty": git["dirty"], "started_utc": provenance.utc_timestamp(),
                            "trial": trial()})
    man.setdefault("label", LABEL)
    man.setdefault("rule_book", "STAGE2A_FOLLOWUP_RULEBOOK.md (LOCKED 16 Nov 2026)")
    man.setdefault("locked_physics", stage2a_lock.LOCKED_OVERRIDES)
    mr._write(mf, man)


def run(is_trial: bool) -> None:
    _use(is_trial)
    guard()
    t0 = time.perf_counter()
    what = "TRIAL (seed 0, 3,000-bin runs; never counts)" if is_trial else "the counted run"
    print(f"Stage 2a P3c follow-up, {what}: {len(plan())} runs left of {5 * len(seeds())}. "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    if plan():
        with mp.Pool(WORKERS) as pool:
            fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    res = write_verdict()
    print(f"Verdict{' (TRIAL, never counts)' if is_trial else ''}: {res['verdict']}", flush=True)
    for r in res["reasons"]:
        print("  -", r, flush=True)
    print("Finished this session in", round((time.perf_counter() - t0) / 3600, 2), "hours; see",
          out_dir() / "VERDICT.md", flush=True)


def status() -> dict:
    out = {}
    for seed in seeds():
        for lb in RUNS:
            f = run_folder(seed, lb)
            cfg = mr._load(f / "config.json")
            if (f / "run.npz").is_file():
                out[f"layout {seed} {lb}"] = "done"
            elif cfg is None:
                out[f"layout {seed} {lb}"] = "not started"
            else:
                prog = f / "progress_series.npz"
                b = int(np.load(prog)["b"]) if prog.is_file() else 0
                tot = cfg["layout"]["total"]
                out[f"layout {seed} {lb}"] = f"bin {b:,} of {tot:,} ({100 * b / tot:.0f}%) at last checkpoint"
    return out


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd in ("run", "trial"):
        run(cmd == "trial")
    elif cmd in ("status", "trial-status"):
        _use(cmd == "trial-status")
        print(json.dumps(status(), indent=1))
    elif cmd in ("verdict", "trial-verdict"):
        _use(cmd == "trial-verdict")
        print(write_verdict()["verdict"])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
