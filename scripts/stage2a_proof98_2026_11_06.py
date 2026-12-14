"""Stage 2a, 6 Nov 2026 (OQ-109 option 1): prove 98% for target 0.45 at 2,000 points from
10 new snapshots. DEV ONLY; nothing counts; no number is locked.

B2 base, A6 target 0.45, G = 2.0, seed 0, 2,000 points: exactly the 200-tail screen and the
night of 6 Nov.

**Checks first; any failure stops everything:**
- the screen's target-0.45 tail at snapshot 10, +2,900 is re-run from its saved snapshot.
  Its class, onset and firing count must equal the saved tail;
- the continuation must start exactly at snapshot 10 (bin 251,925, the end of the screen's
  continuation).

**New:**
- **10 new snapshots (11-20):** the target-0.45 run is continued from snapshot 10 with pokes
  and A6 on, saving a snapshot at the run's own spacing (16,795 bins), so 167,950 bins.
- **300 new tails:** at each new snapshot, 30 tails starting 0, 100, ..., 2,900 bins after
  it, then 2,000 bins with pokes off and A6 on.

**The verdict, declared here before the run** (the same rule as the night of 6 Nov, applied
exactly; nothing is adjusted afterwards):
- all 740 target-0.45 tails: the screen's 200, the night's 240 and these 300, from 20
  snapshots;
- effective states from each tail's trough (the fewest distinct points firing in any 10-bin
  stretch): ICC(1) by one-way ANOVA with the 20 snapshots as groups, design effect
  1 + (size-weighted tails per snapshot - 1) x max(ICC, 0), effective tails = tails / design
  effect, never below 20;
- the exponential lifetime's exact 95% interval with deaths and exposure both divided by the
  design effect;
- **98% per tail is proven if and only if that interval's lower end is at least
  2,000 / -ln 0.98 = 98,997 bins.**
- Also reported: the same with tails treated as independent, the share that held, the ICC
  of the new 300 alone, saturation and the anti-cheat guard.

One command runs it on 3 worker processes. Each job writes its own file and is skipped once
that file exists; the continuation checkpoints every 10,000 bins. Ctrl+C stops safely; the
same command resumes. About 2.5-3 hours: the continuation about 1 hour (one worker), then the
300 tails about 1.5 hours.

  python scripts/stage2a_proof98_2026_11_06.py run       # everything (resumable)
  python scripts/stage2a_proof98_2026_11_06.py summary   # rebuild the summary

Output: runs/stage2a_proof98_2026-11-06/ (git-ignored); summary.json there.
"""

from __future__ import annotations

import multiprocessing as mp
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "scripts"))

import stage2a_holdrate_2026_11_05 as hr  # noqa: E402
import stage2a_holdscreen_2026_11_05 as hs  # noqa: E402
import stage2a_night_2026_11_06 as nt  # noqa: E402
import stage2a_b1b2_2026_10_29 as bb  # noqa: E402
import stage2a_frozen as fz  # noqa: E402
from sage import provenance, snapshot  # noqa: E402

NAME = "t0.45"
OUT = REPO / "runs" / "stage2a_proof98_2026-11-06"
FIRST_NEW = 11
NEW_STOPS = 10  # snapshots 11-20
OFFSETS = tuple(range(0, 3000, 100))  # 30 per new snapshot
WORKERS = 3
GATE = OUT / "checks" / "t0.45_stop10_off2900.json"
SAVED = hs.new_tail_path(NAME, 10, 2900)
EXT = OUT / "ext_t0.45"


def stop_file(stop: int) -> Path:
    """Snapshots 1-10: the screen's (``hs.stop_file``); 11-20: this run's continuation."""
    return hs.stop_file(NAME, stop) if stop < FIRST_NEW else EXT / f"stop{stop - FIRST_NEW + 1}.npz"


def tail_path(stop: int, off: int) -> Path:
    return OUT / NAME / "tails" / f"stop{stop}_off{off}.json"


# ---------------------------------------------------------------- jobs (run in workers)

def ext_job(out_folder) -> None:
    """Continue the target-0.45 run from snapshot 10 with pokes and A6 on, saving 10 more
    snapshots at the run's own spacing. Resumable."""
    out_folder = Path(out_folder)
    if (out_folder / "ext.npz").is_file():
        return
    with np.load(hs.ext_folder(NAME) / "ext.npz") as e:
        gap, end, first = int(e["gap"]), int(e["stops_absolute"][-1]), int(e["start_bin"])
    engine = bb._engine(hr.G, hr.over(NAME))
    meta = snapshot.load_snapshot(stop_file(FIRST_NEW - 1), engine)
    # the screen's continuation counts its bins from its own start (bin 167,950)
    if int(meta["meta"]["bin"]) + first != end:
        raise RuntimeError(f"CHECK FAILED: snapshot 10 is at bin {int(meta['meta']['bin']) + first}, "
                           f"not the screen's end {end}; everything stopped.")
    start = end
    stops = [gap * k for k in range(1, NEW_STOPS + 1)]
    t = time.perf_counter()
    act, pk, rec = fz.drive_resumable(engine, NEW_STOPS * gap, stops=stops, state_marks=[], folder=out_folder,
                                      chunk=bb.CHUNK, smooth=bb.SMOOTH, fraction=bb.RHYTHM_FRACTION,
                                      record_every=bb.RECORD_EVERY, check_every=bb.CHECK_EVERY)
    fz._write_atomic(out_folder / "ext.npz", activity=act, poked=pk, record=rec, theta=engine.theta_now,
                     start_bin=start, stops_absolute=np.array([start + s for s in stops]), gap=gap,
                     setting=NAME, seconds_last_session=time.perf_counter() - t)
    fz.clear_progress(out_folder)


def tail_job(stop: int, offset: int, out, compare_with=None) -> None:
    hr.tail_job(NAME, stop, offset, out, compare_with, stop_file(stop))


def _run(fn: str, args: tuple):
    return globals()[fn](*args)


def plan() -> list[fz.Job]:
    jobs: list[fz.Job] = []

    def add(key, tier, order, fn, args, out, deps=(), long=False):
        if not Path(out).is_file():
            jobs.append(fz.Job(key, tier, order, fn, args, Path(out), tuple(deps), long))

    add("check: t0.45 snapshot 10 +2900", 0, 0, "tail_job", (10, 2900, GATE, SAVED), GATE,
        deps=(stop_file(10), SAVED))
    add("continue t0.45 (snapshots 11-20)", 1, 0, "ext_job", (EXT,), EXT / "ext.npz", deps=(GATE,), long=True)
    for stop in range(FIRST_NEW, FIRST_NEW + NEW_STOPS):
        for off in OFFSETS:
            out = tail_path(stop, off)
            add(f"tail snapshot {stop} +{off}", 2, off, "tail_job", (stop, off, out), out,
                deps=(GATE, EXT / "ext.npz"))
    return jobs


# ---------------------------------------------------------------- summary

def rows_spec() -> list[tuple[int, int, Path]]:
    """All 740 tails: the screen's 200, the night's 240, these 300."""
    new = [(s, o, tail_path(s, o)) for s in range(FIRST_NEW, FIRST_NEW + NEW_STOPS) for o in OFFSETS]
    return nt.opt2_rows_spec() + new


def summary() -> dict:
    spec = rows_spec()
    s = hs.setting_summary(NAME, spec=spec)
    new = [(st, o, p) for st, o, p in spec[440:] if Path(p).is_file()]
    s["new_tails"] = len(new)
    if "lifetime_effective" in s:
        s["verdict"] = nt.proof_98(s["lifetime_effective"])
        s["verdict"]["rule"] = s["verdict"]["rule"].replace("fixed size (440 tails)", "fixed size (740 tails)")
    if len(new) >= 2 and len({st for st, _, _ in new}) >= 2:
        tr = [(st, hs._npz_trough(p, hr.N0)) for st, _, p in new]
        tr = [(st, v) for st, v in tr if v is not None]
        s["new_300_effective_states"] = hs.icc_oneway([v for _, v in tr], [st for st, _ in tr])
    s.pop("continuation", None)  # the screen's continuation; this run's is below
    if (EXT / "ext.npz").is_file():
        with np.load(EXT / "ext.npz") as e:
            a = e["activity"].astype(float)
            s["continuation_11_20"] = {"bins": int(a.size), "start_bin": int(e["start_bin"]),
                                       "mean_firings_per_bin": float(a.mean()),
                                       "mean_theta_over_G_end": float(e["theta"].mean() / hr.G)}
    out = {"what": "Stage 2a, 6 Nov (OQ-109 option 1): target 0.45, 2,000 points, 740 tails from 20 snapshots, "
                   "seed 0, G = 2.0, B2 base (DEV ONLY; nothing counts; no number locked)",
           "commit": provenance.git_info(REPO).get("commit"), "tail_bins": bb.TAIL_BINS,
           "checks": {"t0.45_stop10_off2900": (hr._load(GATE) or {}).get("matches"),
                      "continuation_started_at_snapshot_10": (EXT / "ext.npz").is_file()},  # ext_job refuses otherwise
           "good_rate_needs_lifetime_bins": nt.GOOD_RATE_LIFETIME,
           "t0.45": s}
    hr._write(OUT / "summary.json", out)
    return out


def run() -> None:
    t = time.perf_counter()
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"6 Nov proof run (target 0.45, 10 new snapshots): {len(plan())} jobs left now. "
          "Ctrl+C stops safely; the same command resumes.", flush=True)
    with mp.Pool(WORKERS) as pool:
        fz.schedule(pool, plan, _run, WORKERS, poll=2.0)
    s = summary()["t0.45"]
    print(f"tails {s.get('tail_class_counts')}; proven 98%: {(s.get('verdict') or {}).get('proven_98')}", flush=True)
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
