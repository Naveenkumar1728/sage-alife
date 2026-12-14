"""Stage 2a, 5 Nov 2026 (OQ-107, option 1): 200 tails each of A6 target 0.45 against the
base (target 0.40). DEV ONLY; nothing counts; no number is locked.

N0 = 2,000, layout seed 0, G = 2.0, B2 base, A6 real speed, exactly as the hold-rate run
(``stage2a_holdrate_2026_11_05.py``). Each setting already has 50 tails: 5 stops x 10
starts (0, 100, ..., 900 bins after the stop). New here, per setting:

- **5 new snapshots:** the setting's A6 run is continued from its last stop (stop 5, the
  run's end) with pokes and A6 on, saving a snapshot at the run's own stop spacing
  (16,795 bins at 2,000 points), so stops 6-10.
- **150 new tails:** at each new snapshot, 30 tails starting 0, 100, ..., 2,900 bins after
  it (pokes and A6 on in between), then 2,000 bins with pokes off and A6 on.
  So 200 tails from 10 snapshots per setting.

Checks first; any failure stops everything: one saved tail of each setting (stop 5,
+900, 5 Nov) is re-run and must match exactly.

Reported per setting (declared here, before the run):
- tails that hold, lifetime and hold share with exact intervals, treating every tail as
  independent (as on 5 Nov; too narrow if tails from one snapshot are alike);
- **effective number of independent states:** from how alike tails from the same
  snapshot are. The measure is each tail's trough: the fewest distinct points firing in
  any 10-bin stretch of the tail (the number the network-quiet rule judges; 0 if it went
  out). The intraclass correlation (one-way ANOVA, snapshots as groups) gives a design
  effect DEFF = 1 + (m - 1) x ICC (m = size-weighted tails per snapshot, ICC below 0 taken
  as 0), and n_eff = tails / DEFF. The snapshots themselves (10) are the floor;
- the same intervals with the counts scaled to n_eff;
- the comparison of the two settings: Fisher's exact test on tails (treats tails as
  independent), and an exact permutation test with snapshots as the units (all 184,756
  ways to split the 20 snapshots 10/10; the most cautious reading);
- report-only: each setting's troughs (how close its tails came to going quiet), compared
  by a Mann-Whitney test on tails and an exact permutation test on the snapshots' medians;
- saturation (0.8 x ceiling) and the anti-cheat guard on every held tail, as on 5 Nov.

One command runs it on 3 worker processes. Each job writes its own file and is skipped
once that file exists; the run continuations checkpoint every 10,000 bins. Ctrl+C stops
safely; the same command resumes. About 2.5-3 hours.

  python scripts/stage2a_holdscreen_2026_11_05.py run       # everything (resumable)
  python scripts/stage2a_holdscreen_2026_11_05.py summary   # rebuild the summary

Output: runs/stage2a_holdscreen_2026-11-05/ (git-ignored); summary.json there.
"""

from __future__ import annotations

import itertools
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage2a_holdrate_2026_11_05 as hr  # noqa: E402  (sets the smoke switches too)
import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
from sage import measure, provenance, snapshot  # noqa: E402

SMOKE = hr.SMOKE
NAMES = ("t0.45", "t0.40")
OUT = REPO / "runs" / ("stage2a_holdscreen_smoke" if SMOKE else "stage2a_holdscreen_2026-11-05")
NEW_STOPS = 5  # stops 6-10
NEW_OFFSETS = tuple(range(0, 3000, 100)) if not SMOKE else (0, 5, 10)  # 30 per new stop
WORKERS = hr.WORKERS


def ext_folder(name: str) -> Path:
    return OUT / f"ext_{name}"


def stop_file(name: str, stop: int) -> Path:
    """Stops 1-5: the setting's A6 run; stops 6-10: its continuation."""
    return hr.run_folder(name) / f"stop{stop}.npz" if stop <= 5 else ext_folder(name) / f"stop{stop - 5}.npz"


def new_tail_path(name: str, stop: int, off: int) -> Path:
    return OUT / name / "tails" / f"stop{stop}_off{off}.json"


def old_tail_path(name: str, stop: int, off: int) -> Path:
    """The 50 tails from the 5 Nov hold-rate run (the base's offsets 0-400 are 30 Oct's)."""
    if name == "t0.40" and off in hr.OLD_BASE_OFFSETS:
        return hr.old_base_tail(stop, off)
    return hr.tail_path(name, stop, off)


def tail_rows_spec(name: str) -> list[tuple[int, int, Path]]:
    old = [(i, o, old_tail_path(name, i, o)) for i in range(1, 6) for o in hr.OFFSETS]
    new = [(i, o, new_tail_path(name, i, o)) for i in range(6, 6 + NEW_STOPS) for o in NEW_OFFSETS]
    return old + new


# ---------------------------------------------------------------- statistics

def trough(points: np.ndarray, bins: np.ndarray, n_bins: int, n_points: int, window: int = 10) -> int:
    """The fewest distinct points firing in any ``window``-bin stretch of a tail."""
    fired = np.zeros((n_points, n_bins), bool)
    fired[np.asarray(points, np.int64), np.asarray(bins, np.int64)] = True
    c = np.concatenate([np.zeros((n_points, 1), np.int32), np.cumsum(fired, axis=1, dtype=np.int32)], axis=1)
    return int(((c[:, window:] - c[:, :-window]) > 0).sum(axis=0).min())


def icc_oneway(values: list[float], groups: list, sizes_for_deff=None) -> dict:
    """ICC(1) from a one-way ANOVA with unequal group sizes; design effect and n_eff.
    ``sizes_for_deff`` (optional): the tails per snapshot of the whole setting, when the
    ICC comes from a subset (the base's 30 Oct tails saved no firings)."""
    v = np.asarray(values, float)
    g = np.asarray(groups)
    labels = sorted(set(g.tolist()))
    sizes = np.array([(g == lab).sum() for lab in labels], float)
    means = np.array([v[g == lab].mean() for lab in labels])
    n, k = v.size, len(labels)
    grand = v.mean()
    ssb = float((sizes * (means - grand) ** 2).sum())
    ssw = float(sum(((v[g == lab] - m) ** 2).sum() for lab, m in zip(labels, means)))
    msb, msw = ssb / (k - 1), ssw / (n - k) if n > k else np.nan
    n0 = (n - (sizes ** 2).sum() / n) / (k - 1)
    icc = (msb - msw) / (msb + (n0 - 1) * msw) if msb + (n0 - 1) * msw > 0 else 0.0
    full = np.asarray(sizes_for_deff if sizes_for_deff is not None else sizes, float)
    n_all, k_all = float(full.sum()), int(full.size)
    m_w = float((full ** 2).sum() / n_all)
    deff = 1 + (m_w - 1) * max(icc, 0.0)
    n, k = n_all, k_all
    return {"icc": float(icc), "groups": k, "tails": int(n), "size_weighted_tails_per_group": m_w,
            "design_effect": float(deff), "n_eff": float(max(n / deff, k)),
            "n_eff_floor_is_groups": bool(n / deff < k),
            "rule": "ICC(1), one-way ANOVA (snapshots as groups); DEFF = 1 + (m_w - 1) max(ICC, 0); "
                    "n_eff = tails / DEFF, not below the number of snapshots"}


def effective_hold_share(holds: int, n: int, n_eff: float, conf: float = 0.95) -> dict:
    """Clopper-Pearson with the counts scaled to n_eff (Kish's effective sample size)."""
    a = 1 - conf
    h = holds * n_eff / n
    lo = stats.beta.ppf(a / 2, h, n_eff - h + 1) if holds > 0 else 0.0
    hi = stats.beta.ppf(1 - a / 2, h + 1, n_eff - h) if holds < n else 1.0
    return {"effective_holds": h, "effective_tails": n_eff, "interval": [float(lo), float(hi)], "conf": conf}


def effective_lifetime(deaths: int, exposure: float, deff: float, tail_bins: int, conf: float = 0.95) -> dict:
    """The exponential lifetime interval with deaths and exposure both divided by DEFF."""
    a = 1 - conf
    d, e = deaths / deff, exposure / deff
    hi_rate = 0.5 * stats.chi2.ppf(1 - a / 2, 2 * d + 2) / e
    lo_rate = 0.5 * stats.chi2.ppf(a / 2, 2 * d) / e if deaths else 0.0
    per = lambda r: float(np.exp(-tail_bins * r))  # noqa: E731
    return {"interval_bins": [1 / hi_rate, (1 / lo_rate) if lo_rate > 0 else None],
            "per_tail_hold_interval": [per(hi_rate), per(lo_rate)], "conf": conf}


def snapshot_permutation(deaths_a: list[int], tails_a: list[int], deaths_b: list[int], tails_b: list[int]) -> dict:
    """Exact two-sided permutation test with snapshots as units: every split of all the
    snapshots into two sets of the original sizes; statistic = difference in the share of
    tails that went out."""
    d = np.array(deaths_a + deaths_b, float)
    t = np.array(tails_a + tails_b, float)
    ka, k = len(deaths_a), len(deaths_a) + len(deaths_b)
    obs = d[:ka].sum() / t[:ka].sum() - d[ka:].sum() / t[ka:].sum()
    combos = np.array(list(itertools.combinations(range(k), ka)))
    mask = np.zeros((combos.shape[0], k), bool)
    mask[np.arange(combos.shape[0])[:, None], combos] = True
    da, ta = mask @ d, mask @ t
    diff = da / ta - (d.sum() - da) / (t.sum() - ta)
    p = float((np.abs(diff) >= abs(obs) - 1e-12).mean())
    return {"difference_in_share_out": float(obs), "p_two_sided": p, "splits": int(combos.shape[0])}


def snapshot_median_permutation(a: list[float], b: list[float]) -> dict:
    """Exact two-sided permutation test on the snapshots' median troughs (snapshots as
    units): difference in the mean of the snapshot medians."""
    v = np.array(a + b, float)
    ka = len(a)
    obs = v[:ka].mean() - v[ka:].mean()
    combos = np.array(list(itertools.combinations(range(v.size), ka)))
    sa = v[combos].sum(axis=1)
    diff = sa / ka - (v.sum() - sa) / (v.size - ka)
    return {"difference": float(obs), "p_two_sided": float((np.abs(diff) >= abs(obs) - 1e-9).mean()),
            "splits": int(combos.shape[0])}


# ---------------------------------------------------------------- jobs (run in workers)

def ext_job(name: str, out_folder) -> None:
    """Continue the setting's A6 run from its last stop with pokes and A6 on, saving 5 more
    stops at the run's own spacing. Resumable."""
    out_folder = Path(out_folder)
    if (out_folder / "ext.npz").is_file():
        return
    src = np.load(hr.run_folder(name) / "run.npz")
    stops_old = [int(s) for s in src["stops"]]
    gap = stops_old[1] - stops_old[0]
    engine = bb._engine(hr.G, hr.over(name))
    meta = snapshot.load_snapshot(stop_file(name, 5), engine)
    start = int(meta["meta"]["bin"])
    if start != stops_old[-1]:
        raise RuntimeError(f"{name}: stop 5 is at bin {start}, not the run's end {stops_old[-1]}")
    total = NEW_STOPS * gap
    stops = [gap * k for k in range(1, NEW_STOPS + 1)]
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, total, stops=stops, state_marks=[], folder=out_folder,
                                      chunk=bb.CHUNK, smooth=bb.SMOOTH, fraction=bb.RHYTHM_FRACTION,
                                      record_every=bb.RECORD_EVERY, check_every=bb.CHECK_EVERY)
    fz._write_atomic(out_folder / "ext.npz", activity=act, poked=pk, record=rec, theta=engine.theta_now,
                     start_bin=start, stops_absolute=np.array([start + s for s in stops]), gap=gap,
                     setting=name, seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(out_folder)


def tail_job(name: str, stop: int, offset: int, out, compare_with=None) -> None:
    hr.tail_job(name, stop, offset, out, compare_with, stop_file(name, stop))


def _run(fn: str, args: tuple):
    if fn.startswith("hr:"):  # a hold-rate job (smoke stand-ins only)
        return hr._run(fn[3:], args)
    return globals()[fn](*args)


GATES = {nm: OUT / "checks" / f"{nm}_stop5_off900.json" for nm in NAMES}
if SMOKE:
    GATES = {nm: OUT / "checks" / f"{nm}_stop5_off{hr.OFFSETS[-1]}.json" for nm in NAMES}


def plan(names=NAMES) -> list[fz.Job]:
    jobs: list[fz.Job] = []

    def add(key, tier, order, fn, args, out, deps=(), long=False):
        if not Path(out).is_file():
            jobs.append(fz.Job(key, tier, order, fn, args, Path(out), tuple(deps), long))

    if SMOKE:  # the hold-rate smoke stand-ins (sources and their tails) come first
        for j in hr.plan(names):
            jobs.append(fz.Job("hr " + j.key, j.tier - 10, j.order, "hr:" + j.fn, j.args, j.out, j.deps, j.long))
    last = hr.OFFSETS[-1]
    gates = tuple(GATES[nm] for nm in names)
    for nm in names:
        saved = old_tail_path(nm, 5, last)
        add(f"check: {nm} stop 5 +{last}", 0, 0, "tail_job", (nm, 5, last, GATES[nm], saved), GATES[nm],
            deps=(hr.run_folder(nm) / "run.npz", saved))
    for nm in names:
        add(f"continue {nm}", 1, 0, "ext_job", (nm, ext_folder(nm)), ext_folder(nm) / "ext.npz",
            deps=gates, long=True)
        for i in range(6, 6 + NEW_STOPS):
            for off in NEW_OFFSETS:
                out = new_tail_path(nm, i, off)
                add(f"{nm} tail stop {i} +{off}", 2, 1 + off, "tail_job", (nm, i, off, out), out,
                    deps=gates + (ext_folder(nm) / "ext.npz",))
    return jobs


# ---------------------------------------------------------------- summary

def _npz_trough(path: Path, n_points: int) -> int | None:
    z = Path(path).with_suffix(".npz")
    if not z.is_file():
        return None
    d = np.load(z)
    return trough(d["points"], d["bins"], int(d["activity"].size), n_points)


def setting_summary(name: str, spec=None) -> dict:
    """``spec`` (optional): the (stop, offset, path) tails to summarise; by default the
    screen's 200 (``tail_rows_spec``). The 6 Nov night passes its 440."""
    rows = []
    for stop, off, path in (tail_rows_spec(name) if spec is None else spec):
        r = hr._load(path)
        if r is not None:
            rows.append({"stop": stop, "offset": off, "path": path, **r})
    if not rows:
        return {"tails": 0}
    tb = bb.TAIL_BINS
    onsets = [r["onset"] for r in rows]
    held = [r for r in rows if r["class"] == "holds"]
    lt = hr.lifetime(onsets, tb)
    out = {"tails": len(rows), "snapshots": len({r["stop"] for r in rows}),
           "tail_class_counts": {c: [r["class"] for r in rows].count(c) for c in measure.TAIL_CLASSES},
           "went_out": [{"stop": r["stop"], "offset": r["offset"], "onset": r["onset"], "class": r["class"]}
                        for r in rows if r["onset"] is not None],
           "lifetime_tails_independent": lt,
           "hold_share_tails_independent": hr.hold_share(len(held), len(rows))}
    per_stop = {}
    for r in rows:
        s = per_stop.setdefault(r["stop"], {"tails": 0, "went_out": 0})
        s["tails"] += 1
        s["went_out"] += r["onset"] is not None
    out["per_snapshot"] = per_stop
    n = hr.N0
    tr = [(r["stop"], _npz_trough(r["path"], n)) for r in rows]
    tr = [(s, v) for s, v in tr if v is not None]
    if len({s for s, _ in tr}) >= 2:
        sizes = [per_stop[s]["tails"] for s in sorted(per_stop)]
        ic = icc_oneway([v for _, v in tr], [s for s, _ in tr], sizes_for_deff=sizes)
        ic["tails_with_saved_firings"] = len(tr)
        ic["trough_median"] = float(np.median([v for _, v in tr]))
        ic["trough_below_50"] = int(sum(v < 50 for _, v in tr))
        out["troughs"] = [int(v) for _, v in tr]
        out["trough_snapshot_medians"] = {int(st): float(np.median([v for s2, v in tr if s2 == st]))
                                          for st in sorted({s2 for s2, _ in tr})}
        out["effective_states"] = ic
        n_eff, deff = ic["n_eff"], len(rows) / ic["n_eff"]
        out["hold_share_effective"] = effective_hold_share(len(held), len(rows), n_eff)
        out["lifetime_effective"] = effective_lifetime(lt["went_out"], lt["exposure_bins"], deff, tb)
    bs = next((r["bin_steps"] for r in rows if "bin_steps" in r), None)
    nr = next((r["n_ref"] for r in rows if "n_ref" in r), None)
    if bs is not None and held:
        out["held_tail_saturation_busiest"] = measure.saturation(max(r["mean_per_bin"] for r in held) / n,
                                                                 bs, nr, 0.8)
    guarded = [r for r in held if "guard" in r]
    if guarded:
        shares = [r["guard"]["share_of_points_firing"] for r in guarded]
        out["guard_held_tails"] = {
            "tails_checked": len(guarded), "share_of_points_firing_last_500_min": float(min(shares)),
            "tails_below_half": int(sum(s < hr.GUARD_HALF for s in shares)),
            "tails_with_a_silent_region": int(sum(bool(r["guard"]["silent_regions"]) for r in guarded)),
            "driven_silent_region_tails": int(sum(bool(r.get("driven_silent_regions")) for r in rows))}
    ext = ext_folder(name) / "ext.npz"
    if ext.is_file():
        e = np.load(ext)
        a = e["activity"].astype(float)
        out["continuation"] = {"bins": int(a.size), "mean_firings_per_bin": float(a.mean()),
                               "saturation": measure.saturation(float(a.mean()) / n, bs, nr, 0.8) if bs else None,
                               "mean_theta_over_G_end": float(e["theta"].mean() / hr.G)}
    return out


def compare(sa: dict, sb: dict) -> dict | None:
    if not sa.get("tails") or not sb.get("tails"):
        return None
    ha, hb = sa["hold_share_tails_independent"], sb["hold_share_tails_independent"]
    fisher = stats.fisher_exact([[ha["tails"] - ha["holds"], ha["holds"]], [hb["tails"] - hb["holds"], hb["holds"]]])
    stops_a, stops_b = sorted(sa["per_snapshot"]), sorted(sb["per_snapshot"])
    perm = snapshot_permutation([sa["per_snapshot"][s]["went_out"] for s in stops_a],
                                [sa["per_snapshot"][s]["tails"] for s in stops_a],
                                [sb["per_snapshot"][s]["went_out"] for s in stops_b],
                                [sb["per_snapshot"][s]["tails"] for s in stops_b])
    res = {"fisher_exact_tails_independent_p": float(fisher.pvalue), "snapshot_permutation": perm}
    if sa.get("troughs") and sb.get("troughs"):  # report-only: how close tails came to going quiet
        mw = stats.mannwhitneyu(sa["troughs"], sb["troughs"], alternative="two-sided")
        ma, mb = sa["trough_snapshot_medians"], sb["trough_snapshot_medians"]
        res["troughs"] = {"median": [float(np.median(sa["troughs"])), float(np.median(sb["troughs"]))],
                          "mann_whitney_tails_independent_p": float(mw.pvalue),
                          "snapshot_medians_permutation": snapshot_median_permutation(list(ma.values()),
                                                                                      list(mb.values()))}
    return res


def summary(names=NAMES) -> dict:
    s = {nm: setting_summary(nm) for nm in names}
    out = {"what": "Stage 2a, 5 Nov: 200 tails each, A6 target 0.45 vs 0.40 (OQ-107), 2,000 points, seed 0, "
                   "G = 2.0, B2 base (DEV ONLY; nothing counts; no number locked)",
           "commit": provenance.git_info(REPO).get("commit"), "tail_bins": bb.TAIL_BINS,
           "new_offsets": list(NEW_OFFSETS),
           "checks": {nm: (hr._load(GATES[nm]) or {}).get("matches") for nm in names},
           "good_rate_needs_lifetime_bins": float(-bb.TAIL_BINS / np.log(0.98)),
           "settings": s,
           "t0.45_vs_t0.40": compare(s.get("t0.45", {}), s.get("t0.40", {})) if len(names) == 2 else None}
    hr._write(OUT / "summary.json", out)
    return out


def run(names=NAMES) -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"5 Nov 200-tail screen ({', '.join(names)}): {len(plan(names))} jobs left now. "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, lambda: plan(names), _run, WORKERS, poll=2.0)
    s = summary(names)
    for nm, v in s["settings"].items():
        print(f"{nm}: {v.get('tail_class_counts')}", flush=True)
    print("Finished in", round((time.perf_counter() - t) / 3600, 2), "hours; results in",
          OUT / "summary.json", flush=True)


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "run":
        run()
    elif cmd == "summary":
        summary()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
