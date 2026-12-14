# Stage 2a main run — the trial (7 Nov 2026)

**TRIAL ONLY. Nothing here counts or says anything about Sage.** Seed 0, every length shortened (runs of 4,000 bins instead of 293,913 / 227,908; tails of 100 bins; 2 burst moments per stop; frozen tests of 300 bins). Script `scripts/stage2a_main_2026_11_07.py trial` at commit `3fe3222`; output `runs/stage2a_main_trial/` (git-ignored), with its `VERDICT.md` and `verdict.json`.

## In plain words

- **The machinery works end to end.** Every job type ran through the counted run's own code: both exact-match checks, the rhythm states, 4 runs, the batched hold tails, 20 burst jobs, 16 frozen tests, and the verdict. There were no errors. It took 45 minutes on 3 workers.
- **The checks passed:**
  - both exact-match checks matched (2,000 and 5,000 points);
  - in every burst job, the twin with no burst equalled the control bitwise, and every random stream was unchanged;
  - at burst stops 1–4, the burst control carried on the saved run exactly. Burst stop 5 sits at the run's end, so there is no saved run to compare with there, by design.
- **The batched hold test behaved as declared:**
  - G 1.00 and G 1.45 stopped once 9 tails were out. At G 1.00, 10 tails show as out, because one more was already running when the ninth arrived.
  - G 2.00 at 2,000 points failed at 9 out of 42.
  - At 5,000 points it passed early: 0 out after batch 1.
- **The 5,000-point leg** was planned only after the 2,000-point leg was complete. The verdict file states that the counted run would have skipped it after this FAIL; the trial runs it anyway, as designed.
- **The verdict is FAIL, as expected for runs this short:** nothing can settle in 4,000 bins (rates 0.02–0.39 of target). This only shows the verdict logic produces a reasoned result. It says nothing about Sage.

## One thing to sort out before the counted run: disk space

The C: drive has **12 GB free (95% full)**.
- **What the counted run would write:** about 4.2 GB of snapshots (44 per run: 5.5 MB each at 2,000 points, 15 MB at 5,000), plus up to about 1.8 GB of saved tail firings at the worst case of 150 tails everywhere. That is **about 4–6 GB in all**, before anything [another project] writes.
- **What happens if the disk fills mid-run:** the jobs fail, and the run resumes once space is free. Losing work is unlikely, but it is better avoided.
- **The largest existing items:** `runs/phaseC/` (14 GB, Stage 1's campaign) and this trial (1.4 GB).

Nothing has been deleted.
