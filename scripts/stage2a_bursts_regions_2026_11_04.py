"""Stage 2a, OQ-99 (answered 4 Nov 2026): the 2 Nov bursts re-made with each region's
firings recorded. DEV ONLY; report-only (OQ-97 option 3); nothing counts.

The 2 Nov burst runs (``stage2a_night_2026_11_02.py``, OQ-94) saved only network-wide
counts. Every branch is deterministic, so this re-makes them exactly: the same 2,000-point
run (29 Oct B2 run, target 0.40), the same 5 stops, the same 40 moments per stop and the
same 1- and 5-poke bursts at the same input points, now also recording each region's
firings per bin. Checks, any failure stops everything: the control and every branch's
network-wide results (extra firings per bin, points firing differently per bin) must
equal the saved 2 Nov files bit for bit, and the control must carry on the saved run.

One command, ``python scripts/stage2a_bursts_regions_2026_11_04.py run``, does all 5 stops
on 3 worker processes (about 30 worker-minutes, about 10-15 minutes). Each stop writes its
own file and is skipped once it exists; Ctrl+C stops safely and the same command resumes
(an unfinished stop starts again from its beginning). Then it writes ``summary.json``.

Output: runs/stage2a_2026-11-02/bursts_by_region/ (git-ignored).

Usage:
  python scripts/stage2a_bursts_regions_2026_11_04.py run       # all of it (resumable)
  python scripts/stage2a_bursts_regions_2026_11_04.py summary   # rebuild summary.json
"""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import shutil
import sys
import time
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))
warnings.filterwarnings("ignore")

SMOKE = os.environ.get("SAGE_BR_SMOKE") == "1"
if SMOKE:  # a test of this script only: uses the 2 Nov script's own smoke outputs
    os.environ["SAGE_N2_SMOKE"] = "1"

import stage2a_frozen as fz  # noqa: E402
import stage2a_night_2026_11_02 as n2  # noqa: E402
import stage2a_twins as tw  # noqa: E402
from sage import provenance  # noqa: E402

OUT = n2.OUT / "bursts_by_region"
SAVED = n2.OUT / "bursts"
WORKERS = 3
CONF = 0.98  # OQ-101 (answered 4 Nov 2026): 98% intervals per half for the split-half guard
EARLY = 20  # bins: the 2 Nov response (peak, then dip) is net zero by bin 20


def _write(path: Path, data) -> None:
    n2._write(path, data)


def region_job(stop: int, out) -> None:
    """One stop: the 2 Nov burst job again, with each region's firings recorded."""
    out = Path(out)
    t = time.perf_counter()
    probe = n2._engine_2000()
    region = probe.geom.region_id
    bursts = []
    for k in range(len(n2.MOMENTS)):
        five = tw.burst_points(probe.input_points, max(n2.SIZES), (n2.BURST_SEED, stop, k))
        bursts.append({s: five[:s] for s in n2.SIZES})
    tmp = OUT / "tmp" / f"stop{stop}"
    if tmp.is_dir():
        shutil.rmtree(tmp)
    res = tw.burst_train(n2._engine_2000, n2.SRC / f"stop{stop}.npz", moments=n2.MOMENTS,
                         length=n2.LENGTH, bursts=bursts, chunk=n2.bb.CHUNK, tmp=tmp,
                         region_id=region)
    shutil.rmtree(tmp, ignore_errors=True)
    saved = np.load(SAVED / f"stop{stop}.npz")
    checks = {"control_activity": bool(np.array_equal(res["control_activity"], saved["control_activity"]))}
    for s in n2.SIZES:
        for key in ("signed", "n_diff"):
            checks[f"b{s}_{key}"] = bool(np.array_equal(res["sizes"][s][key], saved[f"b{s}_{key}"]))
        checks[f"b{s}_points"] = bool(np.array_equal(np.array([b[s] for b in bursts]), saved[f"b{s}_points"]))
    if not all(checks.values()):
        _write(out.with_name(out.stem + "_MISMATCH.json"), checks)
        raise RuntimeError(f"CHECK FAILED: the re-made bursts at stop {stop} differ from 2 Nov; "
                           "everything stopped.")
    arrays = {"control_region": res["control_region"]}
    for s in n2.SIZES:
        arrays[f"b{s}_region_signed"] = res["sizes"][s]["region_signed"]
    fz._write_atomic(out.with_suffix(".npz"), **arrays)
    _write(out, {"stop": stop, "moments": list(n2.MOMENTS), "length": n2.LENGTH, "sizes": list(n2.SIZES),
                 "region_names": list(probe.geom.region_names),
                 "region_points": np.bincount(region, minlength=len(probe.geom.region_names)).tolist(),
                 "matches_2nov_bit_for_bit": checks, "seconds": time.perf_counter() - t})


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


def plan() -> list[fz.Job]:
    jobs: list[fz.Job] = []
    for i in range(1, 6):
        out = OUT / f"stop{i}.json"
        if not out.is_file():
            jobs.append(fz.Job(f"OQ-99 bursts by region, stop {i}", 0, i, "region_job", (i, out), out,
                               (SAVED / f"stop{i}.npz",), False))
    return jobs


# ---------------------------------------------------------------- summary

def split_half_regions(series: np.ndarray, width: int, conf: float) -> dict:
    """series: (bursts, bins) extra firings in one region. Per window: the mean, and whether
    both halves (alternate bursts) put their ``conf`` burst-to-burst interval on the same
    side of 0 (a replicated excursion, OQ-98 with the OQ-101 level)."""
    w = tw.window_sums(series, width)
    mean, lo, hi = tw.burst_interval(w, conf)
    la, ha = tw.burst_interval(w[0::2], conf)[1:]
    lb, hb = tw.burst_interval(w[1::2], conf)[1:]
    rep = ((la > 0) & (lb > 0)) | ((ha < 0) & (hb < 0))
    return {"window_mean": [round(float(x), 3) for x in mean],
            "interval_low": [round(float(x), 3) for x in lo], "interval_high": [round(float(x), 3) for x in hi],
            "replicated_excursion": rep.astype(int).tolist(),
            "returned_for_good_from_bin": (None if tw.gone_for_good(~rep) is None
                                           else int(tw.gone_for_good(~rep) * width))}


def summary() -> dict | None:
    files = [OUT / f"stop{i}.json" for i in range(1, 6)]
    if not all(f.is_file() for f in files):
        return None
    meta = json.loads(files[0].read_text())
    names = meta["region_names"]
    data = [np.load(f.with_suffix(".npz")) for f in files]
    ctrl = np.concatenate([d["control_region"] for d in data])  # (bins, regions)
    pts = np.array(meta["region_points"], float)
    bin_tu = float(np.load(n2.SRC / "run.npz")["bin_tu"])
    out = {"what": "OQ-99: each region's extra firings after 1 and 5 extra pokes, 200 bursts, "
                   "2,000 points, target 0.40 (2 Nov bursts re-made; DEV ONLY; report-only)",
           "commit": provenance.git_info(REPO).get("commit"), "conf_per_half": CONF,
           "window_bins": n2.WIDTH, "region_names": names, "region_points": meta["region_points"],
           "all_match_2nov": all(all(json.loads(f.read_text())["matches_2nov_bit_for_bit"].values())
                                 for f in files),
           "background_rate_per_point_per_time_unit": {
               r: round(float(ctrl[:, i].mean() / pts[i] / bin_tu), 4) for i, r in enumerate(names)},
           "sizes": {}}
    for s in n2.SIZES:
        rs = np.concatenate([d[f"b{s}_region_signed"] for d in data])  # (200, length, regions)
        total = rs.sum(axis=2)
        early = rs[:, :EARLY].sum(axis=1).mean(axis=0)
        late = rs[:, EARLY:].sum(axis=1).mean(axis=0)
        net_all = rs.sum(axis=1).mean(axis=0)
        out["sizes"][str(s)] = {
            "bursts": int(rs.shape[0]),
            "mean_extra_bins_0_19": {r: round(float(early[i]), 3) for i, r in enumerate(names)},
            "mean_extra_bins_20_end": {r: round(float(late[i]), 3) for i, r in enumerate(names)},
            "mean_net_extra_whole_follow_up": {r: round(float(net_all[i]), 3) for i, r in enumerate(names)},
            "network_net_extra_whole_follow_up": round(float(total.sum(axis=1).mean()), 3),
            "regions": {r: split_half_regions(rs[:, :, i].astype(float), n2.WIDTH, CONF)
                        for i, r in enumerate(names)}}
    _write(OUT / "summary.json", out)
    return out


def run() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    left = plan()
    print(f"OQ-99: {len(left)} of 5 stops left. Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    out = summary()
    if out is not None:
        print("All 5 stops match the 2 Nov results bit for bit:", out["all_match_2nov"], flush=True)
        for s, v in out["sizes"].items():
            back = {r: x["returned_for_good_from_bin"] for r, x in v["regions"].items()}
            print(f"{s} extra poke(s), each region back for good from bin: {back}", flush=True)
    print("Finished in", round((time.perf_counter() - t) / 60, 1), "minutes; results in",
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
