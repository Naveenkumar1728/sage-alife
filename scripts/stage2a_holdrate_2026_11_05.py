"""Stage 2a, 5 Nov 2026: raising the hold rate (OQ-102). DEV ONLY; nothing counts; no
number is locked; any setting picked here is declared before a counted run (seeds 1-3).

N0 = 2,000, layout seed 0, G = 2.0, B2 (tired threads) at its base numbers, A6 at real
speed (2 tau_theta) with its proposed numbers except as listed. Each setting gets 50
background tails: at each of its run's 5 stops, tails starting 0, 100, ..., 900 bins after
the stop (pokes and A6 on in between), then 2,000 bins with pokes off and A6 on.

Settings (``name``: what differs from the 30 Oct base, B2 + A6 target 0.40):
- ``t0.45``, ``t0.50``: A6 target 0.45 / 0.50 (new A6 runs).
- ``B1``: B1 calming points on at their declared base numbers (fraction 0.2, reach 0.1,
  raise 0.5, 1 rest period); the 29 Oct B1 + B2 run (target 0.40) is reused, new tails only.
- ``B1_dur2``: B1 with the calming lasting 2 rest periods (its declared "double").
- ``B1_raise1``: B1 with raise 1.0 (its declared "double").
- ``t0.40``: the base itself; its 25 saved tails (offsets 0-400) get the other 25
  (offsets 500-900), so every setting is compared on 50.

Every tail saves every firing (point, bin) and each point's firings in the driven bins
before it, so the dense-spot question (OQ-104) can later be tested on many more troughs.

Checks first; any failure stops everything:
- the 30 Oct base run's stop 1 tail (offset 0) re-run: class, onset and firing count
  equal 30 Oct's;
- the 29 Oct B1 + B2 run's stop 1 tail re-run: equal 29 Oct's.

One command runs it all on 3 worker processes, most useful first (targets and B1 at its
base numbers, about 3 hours; then the two other B1 settings and the base's extra tails,
about 3 more). Each job writes its own file and is skipped once that file exists; the A6
runs checkpoint every 10,000 bins. Ctrl+C stops safely; the same command resumes.

  python scripts/stage2a_holdrate_2026_11_05.py run             # everything (resumable)
  python scripts/stage2a_holdrate_2026_11_05.py run t0.45 B1    # only these settings
  python scripts/stage2a_holdrate_2026_11_05.py summary         # rebuild the summary

Output: runs/stage2a_holdrate_2026-11-05/ (git-ignored); summary.json there.
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import sys
import time
import warnings
from pathlib import Path

import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
warnings.filterwarnings("ignore")

SMOKE = os.environ.get("SAGE_HR_SMOKE") == "1"
if SMOKE:  # a test of this script only: tiny lengths, its own folders; never a result
    os.environ["SAGE_B1B2_SMOKE"] = "1"

import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
from sage import measure, provenance, snapshot  # noqa: E402

G, N0 = bb.PART3_G, bb.N0
OUT = REPO / "runs" / "stage2a_holdrate_2026-11-05"
RESP = REPO / "runs" / "stage2a_response_2026-10-30"
OFFSETS = tuple(range(0, 1000, 100))  # 10 per stop, 50 per setting
OLD_BASE_OFFSETS = (0, 100, 200, 300, 400)  # the 30 Oct base tails already saved
GUARD_LAST = 500  # the anti-cheat guard looks at a held tail's last 500 bins
GUARD_HALF = 0.5  # "at least half of points take part" (an authored number, OQ-103)
WORKERS = 3
B2 = dict(bb.SETTINGS["B2"])
B1B2 = dict(bb.SETTINGS["B1B2"])  # in smoke mode its fraction is the smoke one
SRC_B2 = bb.OUT / f"a6_B2_G{G}"  # the 29/30 Oct base run, target 0.40
SRC_B1B2 = bb.OUT / f"a6_B1B2_G{G}"  # the 29 Oct B1 + B2 run, target 0.40
if SMOKE:
    OUT = REPO / "runs" / "stage2a_holdrate_smoke"
    RESP = OUT / "resp_stand_in"
    OFFSETS, OLD_BASE_OFFSETS, GUARD_LAST = (0, 5, 10, 15), (0, 5), 20
    SRC_B2, SRC_B1B2 = OUT / "src_B2", OUT / "src_B1B2"


def over(name: str) -> dict:
    """The full set of overrides for one setting."""
    a6 = bb._a6_over()
    table = {
        "t0.40": {**B2, **a6},
        "t0.45": {**B2, **a6, "homeostasis.target_rate": 0.45},
        "t0.50": {**B2, **a6, "homeostasis.target_rate": 0.50},
        "B1": {**B1B2, **a6},
        "B1_dur2": {**B1B2, **a6, "calming.duration_rest_periods": 2.0 * B1B2["calming.duration_rest_periods"]},
        "B1_raise1": {**B1B2, **a6, "calming.raise": 2.0 * B1B2["calming.raise"]},
    }
    return table[name]


NAMES = ("t0.45", "t0.50", "B1", "B1_dur2", "B1_raise1", "t0.40")
GROUP_TIER = {"t0.45": 1, "t0.50": 1, "B1": 1, "B1_dur2": 3, "B1_raise1": 3, "t0.40": 3}
REUSED = {"t0.40": SRC_B2, "B1": SRC_B1B2}


def run_folder(name: str) -> Path:
    return REUSED.get(name, OUT / f"a6_{name}_G{G}")


def tail_path(name: str, stop: int, off: int) -> Path:
    return OUT / name / "tails" / f"stop{stop}_off{off}.json"


def old_base_tail(stop: int, off: int) -> Path:
    return RESP / "target0.40" / "tails" / f"stop{stop}_off{off}.json"


def offsets_for(name: str) -> tuple[int, ...]:
    return tuple(o for o in OFFSETS if o not in OLD_BASE_OFFSETS) if name == "t0.40" else OFFSETS


def _write(path: Path, data) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".partial")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)


# ---------------------------------------------------------------- statistics

def lifetime(onsets: list, tail_bins: int, conf: float = 0.95) -> dict:
    """Mean lifetime of the undriven hum from tails that each end at ``tail_bins`` or at
    their first network-quiet bin (``onset``, None if the tail holds), assuming a constant
    risk of going out (exponential). Exact interval from the chi-square relation for
    censored exponential lifetimes; with 0 deaths only a lower bound exists."""
    deaths = sum(o is not None for o in onsets)
    exposure = float(sum(tail_bins if o is None else o for o in onsets))
    a = 1 - conf
    hi_rate = 0.5 * stats.chi2.ppf(1 - a / 2, 2 * deaths + 2) / exposure
    lo_rate = 0.5 * stats.chi2.ppf(a / 2, 2 * deaths) / exposure if deaths else 0.0
    mean = exposure / deaths if deaths else None
    per_tail = (lambda rate: float(np.exp(-tail_bins * rate)))
    return {"tails": len(onsets), "went_out": deaths, "exposure_bins": exposure,
            "mean_lifetime_bins": mean,
            "interval_bins": [1 / hi_rate, (1 / lo_rate) if lo_rate > 0 else None],
            "per_tail_hold_from_lifetime": None if not deaths else per_tail(deaths / exposure),
            "per_tail_hold_interval": [per_tail(hi_rate), per_tail(lo_rate)],
            "conf": conf,
            "rule": "constant-risk (exponential) lifetime; exposure = sum of min(onset, tail length); "
                    "exact chi-square interval; None = no upper bound (no deaths)"}


def hold_share(holds: int, n: int, conf: float = 0.95) -> dict:
    """Observed share of tails that hold, with its exact (Clopper-Pearson) interval."""
    a = 1 - conf
    lo = stats.beta.ppf(a / 2, holds, n - holds + 1) if holds > 0 else 0.0
    hi = stats.beta.ppf(1 - a / 2, holds + 1, n - holds) if holds < n else 1.0
    return {"holds": holds, "tails": n, "share": holds / n if n else None,
            "interval": [float(lo), float(hi)], "conf": conf}


def guard(points: np.ndarray, bins: np.ndarray, tail_bins: int, region_id: np.ndarray,
          region_names, last: int = GUARD_LAST) -> dict:
    """The anti-cheat guard on one tail (OQ-103): in its last ``last`` bins, the share of
    points that fire at least once and the regions with no firing at all."""
    n = region_id.size
    keep = bins >= tail_bins - last
    fired = np.zeros(n, bool)
    fired[points[keep]] = True
    per_region = np.bincount(region_id[points[keep]], minlength=len(region_names))
    return {"share_of_points_firing": float(fired.mean()),
            "silent_regions": [region_names[i] for i in range(len(region_names)) if per_region[i] == 0],
            "last_bins": last}


# ---------------------------------------------------------------- jobs (run in workers)

def a6_run_job(name: str, out_folder) -> None:
    """One A6-on real-speed run to 2 tau_theta, resumable (as 29-30 Oct)."""
    out_folder = Path(out_folder)
    if (out_folder / "run.npz").is_file():
        return
    engine = bb._engine(G, over(name))
    total, half, stops, states, bin_tu = bb._part3_plan(engine)
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, total, stops=stops, state_marks=states,
                                      folder=out_folder, chunk=bb.CHUNK, smooth=bb.SMOOTH,
                                      fraction=bb.RHYTHM_FRACTION, record_every=bb.RECORD_EVERY,
                                      check_every=bb.CHECK_EVERY)
    fz._write_atomic(out_folder / "run.npz", activity=act, poked=pk, record=rec,
                     theta=engine.theta_now, stops=np.array(stops), half=half, total=total,
                     bin_tu=bin_tu, setting=name, seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(out_folder)


def tail_job(name: str, stop: int, offset: int, out, compare_with=None, stop_file=None,
             gain: float | None = None) -> None:
    """``offset`` bins on from a saved stop (pokes and A6 on), then a 2,000-bin tail
    with pokes off and A6 on. Saves every tail firing and each point's driven firings.
    ``stop_file`` (optional) is another saved stop to start from (the 5 Nov 200-tail
    screen's new snapshots); by default the setting's run's ``stop{stop}.npz``.
    ``gain`` (optional, 7 Nov start check): the run's G; by default G = 2.0."""
    out = Path(out)
    engine = bb._engine(G if gain is None else gain, over(name))
    stop_path = Path(stop_file) if stop_file is not None else run_folder(name) / f"stop{stop}.npz"
    meta = snapshot.load_snapshot(stop_path, engine)
    n = engine.geom.n_points
    driven = np.zeros(n, np.int64)
    if offset:
        fz.advance_bins(engine, offset, fz.events(n, bb.CHUNK), np.zeros(offset, np.int64), None, 0,
                        bb.CHUNK, counts=driven)
    engine.lam_step = 0.0
    tb = bb.TAIL_BINS
    tact = np.zeros(tb, np.int64)
    pts, bins = [], []
    t = time.perf_counter()
    bb._advance(engine, tb, bb._events(n), tact, None, 0, pts, bins)
    p, b = np.concatenate(pts), np.concatenate(bins)
    quiet = measure.network_quiet(p, b, tb, n, window=bb.QUIET_WINDOW, max_fraction=bb.QUIET_FRACTION)
    geom = engine.geom
    res = {"setting": name, "stop_file": str(stop_path), "stop_bin": int(meta["meta"]["bin"]),
           "offset": offset, "fast_bins": bb.FAST_BINS,
           "class": measure.classify_tail(quiet["onset_bins"], bb.FAST_BINS),
           "onset": quiet["onset_bins"], "tail_events": int(tact.sum()),
           "mean_per_bin": float(tact.mean()),
           "mean_per_bin_by_quarter": [float(x.mean()) for x in np.array_split(tact, 4)],
           "guard": guard(p, b, tb, geom.region_id, list(geom.region_names)),
           "driven_bins_before": offset,
           "driven_silent_regions": None if not offset else
           [geom.region_names[i] for i, c in enumerate(np.bincount(geom.region_id, weights=driven,
                                                                    minlength=len(geom.region_names)))
            if c == 0],
           "bin_steps": int(engine.lines.bin_steps), "n_ref": int(engine.n_ref),
           "seconds": time.perf_counter() - t}
    if compare_with is not None:
        old = json.loads(Path(compare_with).read_text())
        res["matches"] = {k: res[k] == old[k] for k in ("class", "onset", "tail_events")}
        if not all(res["matches"].values()):
            _write(out.with_name(out.stem + "_MISMATCH.json"), {"new": res, "old": old})
            raise RuntimeError(f"CHECK FAILED: the re-run tail {out} does not match {compare_with}; "
                               "everything stopped.")
    fz._write_atomic(out.with_suffix(".npz"), points=p.astype(np.int16), bins=b.astype(np.int16),
                     activity=tact, driven_counts=driven.astype(np.int32))
    _write(out, res)


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


# ---------------------------------------------------------------- the plan

GATE_BASE = OUT / "checks" / "t0.40_stop1_off0.json"
GATE_B1 = OUT / "checks" / "B1_stop1_off0.json"
GATES = (GATE_BASE, GATE_B1)


def plan(names=NAMES) -> list[fz.Job]:
    jobs: list[fz.Job] = []

    def add(key, tier, order, fn, args, out, deps=(), long=False):
        if not Path(out).is_file():
            jobs.append(fz.Job(key, tier, order, fn, args, Path(out), tuple(deps), long))

    if SMOKE:  # tiny stand-ins for the reused runs and their saved first tails
        if not (bb.OUT / "reach_records.npz").is_file():
            bb.build_records(workers=1)
        for nm in ("t0.40", "B1"):
            add(f"smoke source {nm}", -2, 0, "a6_run_job", (nm, REUSED[nm]), REUSED[nm] / "run.npz")
        add("smoke saved base tail", -1, 0, "tail_job", ("t0.40", 1, 0, old_base_tail(1, 0)),
            old_base_tail(1, 0), deps=(SRC_B2 / "run.npz",))
        add("smoke saved B1 tail", -1, 1, "tail_job", ("B1", 1, 0, SRC_B1B2 / "tail1.json"),
            SRC_B1B2 / "tail1.json", deps=(SRC_B1B2 / "run.npz",))

    add("check: base stop 1 tail", 0, 0, "tail_job",
        ("t0.40", 1, 0, GATE_BASE, old_base_tail(1, 0)), GATE_BASE,
        deps=(SRC_B2 / "run.npz", old_base_tail(1, 0)))
    add("check: B1 stop 1 tail", 0, 1, "tail_job",
        ("B1", 1, 0, GATE_B1, SRC_B1B2 / "tail1.json"), GATE_B1,
        deps=(SRC_B1B2 / "run.npz", SRC_B1B2 / "tail1.json"))
    for name in names:
        tier = GROUP_TIER[name]
        f = run_folder(name)
        if name not in REUSED:
            add(f"run {name}", tier, 0, "a6_run_job", (name, f), f / "run.npz", deps=GATES, long=True)
        for i in range(1, 6):
            for off in offsets_for(name):
                out = tail_path(name, i, off)
                add(f"{name} tail stop {i} +{off}", tier + (0 if name in REUSED else 1), 1 + off, "tail_job",
                    (name, i, off, out), out, deps=GATES + (f / "run.npz",))
    return jobs


# ---------------------------------------------------------------- summary

def _load(path: Path):
    return json.loads(Path(path).read_text()) if Path(path).is_file() else None


def run_stats(name: str, bin_steps: int | None, n_ref: int | None) -> dict | None:
    f = run_folder(name)
    if not (f / "run.npz").is_file():
        return None
    d = np.load(f / "run.npz")
    act, pk, total, half = d["activity"], d["poked"], int(d["total"]), int(d["half"])
    target = over(name)["homeostasis.target_rate"]
    bin_tu = float(d["bin_tu"])
    a = act[half:total].astype(float)
    m100 = a[:a.size // 100 * 100].reshape(-1, 100).mean(axis=1)
    rh = bb._rhythm_flags(act, N0)
    theta = d["theta"]
    out = {"run_folder": str(f), "bins": total, "target": target,
           "mean_firings_per_bin_settled": float(a.mean()),
           "rate_over_target_settled": float(a.sum() / (N0 * (total - half) * bin_tu) / target),
           "m_direct_settled": float(1 - pk[half:total].sum() / max(a.sum(), 1)),
           "cv_of_100_bin_means": float(m100.std() / m100.mean()) if m100.size else None,
           "share_of_bins_in_rhythm_settled": float(rh[half:total].mean()),
           "mean_theta_over_G_end": float(theta.mean() / G),
           "points_at_floor_end": int((theta <= over(name)["homeostasis.floor"] * (1 + 1e-12)).sum())}
    if bin_steps is not None:
        out["saturation_settled"] = measure.saturation(float(a.mean()) / N0, bin_steps, n_ref, 0.8)
    return out


def setting_summary(name: str) -> dict:
    rows = []
    for i in range(1, 6):
        for off in OFFSETS:
            if name == "t0.40" and off in OLD_BASE_OFFSETS:
                r = _load(old_base_tail(i, off))
                if r is not None:
                    r = {**r, "saved_on": "30 Oct (no firings saved)"}
            else:
                r = _load(tail_path(name, i, off))
            if r is not None:
                rows.append({"stop": i, "offset": off, **r})
    bs = next((r["bin_steps"] for r in rows if "bin_steps" in r), None)
    nr = next((r["n_ref"] for r in rows if "n_ref" in r), None)
    onsets = [r["onset"] for r in rows]
    cls = [r["class"] for r in rows]
    held = [r for r in rows if r["class"] == "holds"]
    guarded = [r for r in held if "guard" in r]
    out = {"numbers": {k: v for k, v in over(name).items() if not k.endswith("enabled")},
           "run": run_stats(name, bs, nr),
           "tail_class_counts": {c: cls.count(c) for c in measure.TAIL_CLASSES},
           "onsets_of_tails_that_went_out": sorted(o for o in onsets if o is not None),
           "lifetime": lifetime(onsets, bb.TAIL_BINS) if rows else None,
           "hold_share": hold_share(len(held), len(rows)) if rows else None,
           "held_tails_mean_per_bin": [float(min(r["mean_per_bin"] for r in held)),
                                       float(max(r["mean_per_bin"] for r in held))] if held else None}
    if bs is not None and held:
        top = max(r["mean_per_bin"] for r in held)
        out["held_tail_saturation_busiest"] = measure.saturation(top / N0, bs, nr, 0.8)
    if guarded:
        shares = [r["guard"]["share_of_points_firing"] for r in guarded]
        out["guard_held_tails"] = {
            "tails_checked": len(guarded),
            "share_of_points_firing_last_500_min": float(min(shares)),
            "share_of_points_firing_last_500_median": float(np.median(shares)),
            "tails_below_half": int(sum(s < GUARD_HALF for s in shares)),
            "tails_with_a_silent_region": int(sum(bool(r["guard"]["silent_regions"]) for r in guarded)),
            "driven_silent_region_tails": int(sum(bool(r.get("driven_silent_regions")) for r in rows))}
    return out


def summary(names=NAMES) -> dict:
    out = {"what": "Stage 2a, 5 Nov: raising the hold rate (OQ-102), 2,000 points, seed 0, G = 2.0, "
                   "B2 base, A6 real speed (DEV ONLY; nothing counts; no number locked)",
           "commit": provenance.git_info(REPO).get("commit"),
           "tail_bins": bb.TAIL_BINS, "offsets": list(OFFSETS),
           "checks": {"base_stop1_tail_vs_30oct": (_load(GATE_BASE) or {}).get("matches"),
                      "B1_stop1_tail_vs_29oct": (_load(GATE_B1) or {}).get("matches")},
           "good_rate_needs_lifetime_bins": float(-bb.TAIL_BINS / np.log(0.98)),
           "settings": {nm: setting_summary(nm) for nm in names}}
    _write(OUT / "summary.json", out)
    return out


def run(names=NAMES) -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"5 Nov hold-rate runs ({', '.join(names)}): {len(plan(names))} jobs left now. "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, lambda: plan(names), _run, WORKERS, poll=2.0)
    s = summary(names)
    for nm, v in s["settings"].items():
        lt = v["lifetime"]
        print(f"{nm}: tails {v['tail_class_counts']}; "
              f"lifetime {lt and lt['mean_lifetime_bins']} (95% {lt and lt['interval_bins']})", flush=True)
    print("Finished in", round((time.perf_counter() - t) / 3600, 2), "hours; results in",
          OUT / "summary.json", flush=True)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    names = tuple(sys.argv[2:]) or NAMES
    bad = [n for n in names if n not in NAMES]
    if bad:
        raise SystemExit(f"unknown setting(s) {bad}; choose from {NAMES}")
    if cmd == "run":
        run(names)
    elif cmd == "summary":
        summary(names)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
