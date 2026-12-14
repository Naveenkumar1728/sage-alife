# §15.4 report — speed at N0 = 10,000, the criteria evaluator, and why the sign-off waits

19 October 2026. **The sign-off (S4) was not recorded.** Building the evaluator showed that the decision table does not settle some combinations of outcomes (OQ-72, §3 below). As S4 instructs, I stopped before marking `PREREGISTRATION.md` approved. Everything else is done and committed. Phase C has not started.

## 1. In plain words

- **Speed at N0 = 10,000 (S2):** about **325 ms per bin** with 3 runs at once on a quiet machine. I measured 620 ms per bin while the [another project] project ([another project], about 18 GB) was running. Under the same load, N0 = 5,000 ran at 263 ms per bin, against 138 on a quiet machine. Scaling by that ratio gives 325, lower than the 429 I had interpolated.
- **Updated Phase C estimate: about 58–69 hours on a quiet machine** (budget 150). With another heavy job running alongside, as now, expect roughly twice that.
- **The criteria evaluator is built (S3):** `sage/criteria.py`, run as `python -m sage.criteria --root runs\phaseC`. It turns finished runs into a verdict per criterion and per seed and writes `verdict.json` plus a plain-English `VERDICT.md`. 20 tests cover every outcome: PASS; FAIL through each of criteria 1–5; INCONCLUSIVE from disagreeing seeds, a missing run, an UNDERPOWERED avalanche test, an early stop inside the window, or an UNDERPOWERED control; and INVALID. **On the pilot data (seed 0) it reproduces the pre-registration's own classification: no window at N0 = 2,000 (the slow-fade values 1.475, 1.525–1.575 are broken by 1.5, which holds) or at 5,000 (dying at 1.40, holding from 1.45).**
- **What stopped the sign-off (OQ-72):** the decision table lists the outcomes but not which wins when two apply at once. The questions are in §3, each with the reading the evaluator uses now. Answering them takes a sentence each, and none changes a criterion.

## 2. Speed and estimate (S2)

Measured with `scripts/e11_queue_speed.py`: 3 worker processes, 40 bins each, the queue's per-bin work. Both sizes were measured back to back under the same background load.

| N0 | under load (3 workers) | quiet machine | source |
|---|---|---|---|
| 5,000 | 263 ms per bin (blocks 226–303) | 138 | queue status of the 16 Oct fine scan |
| 10,000 | 620 ms per bin (blocks 596–645) | **about 325** | 620 × 138 / 263 |

| Leg | Runs | Hours (quiet) |
|---|---|---|
| C1 (5,000) | 69 + 3 scaled linear | 22.5 |
| C3 at 2,000 | 69 | 5.1 |
| C3 at N_max = 10,000 | 21 (initial band; one run 2.2 h) | 15.3 |
| C2 | 21 + 3 scaled linear | 7.6 |
| C4 | 21 | 6.5 |
| **Runs** | | **57.0** |
| Widening rounds, if needed (C2 1.9, C4 1.9, N_max 4.4) | | 0–8.2 |
| Finalisation (surrogates, power checks) | | 1–3 |
| Frozen constants (N0 = 10,000 already measured: copy two files, §5) | | under 0.5 |
| **Total** | | **about 58–69 h** |

Each run is 24,222 bins (22,222 driven plus a 2,000-bin tail), and a window of 3 grid values is assumed. **Running Phase C while another heavy job runs on the laptop roughly doubles these times** (about 110–130 h), which would still fit the 150 h budget but with little margin.

## 3. OQ-72 — what the decision table does not settle

`PREREGISTRATION.md` §4 lists outcome rows that can apply at the same time, without saying which wins:
- "Any criterion definitively violated, the same way for all 3 seeds → FAIL"
- "Seeds disagree on any criterion → INCONCLUSIVE"
- "A criterion cannot be evaluated → INCONCLUSIVE"
- "UNDERPOWERED → at best INCONCLUSIVE"
- "`linear` satisfies 1, 2, 3 and 5 together → INVALID"

| # | Case | Reading built into the evaluator (`VERDICT_PRECEDENCE`) | Why |
|---|---|---|---|
| a | One criterion fails for every seed while another has seeds that disagree, is UNDERPOWERED or cannot be evaluated | **FAIL** | A definite failure of any one criterion already rules out PASS. §15.4 S1(3) treats "no C1 window" as an outright FAIL even though criteria 2–5 then cannot be evaluated, which points the same way |
| b | The control passes criteria 1, 2, 3 and 5 for every seed, while an excitable criterion also fails | **INVALID** | A broken measurement says nothing about the substrate, pass or fail |
| c | The control passes 1, 2, 3 and 5 for **one or two** seeds only | **INCONCLUSIVE** (seeds disagree on criterion 6); **INVALID** only if all three seeds | §3's general rule: each criterion per seed, disagreement → INCONCLUSIVE. One could argue instead that a control passing in any seed already shows the measurement is broken |
| d | The N_max leg runs only a band of the grid | The window at N_max is criterion 1's definition applied to the band's G values, provided the band is contiguous and bracketed (lowest dies, highest holds or saturated). An unbracketed band (grid end reached) → criterion 4 cannot be evaluated | §15.3 U4 builds the band "until bracketed"; G values outside the band are never run |

**What I need:** confirm (a)–(d) as built, or say what to change. With an answer, the sign-off (S4) is one commit: `PREREGISTRATION.md` marked "APPROVED by the author" with date and commit, OQ-72's answer written into §4, and the planning guard released.

## 4. The evaluator in brief (S3)

- **Per seed and criterion:** holds / fails / cannot be evaluated (with the reason) / UNDERPOWERED (criteria 5 and 6).
- **Across seeds:** all hold → holds; all fail → fails; a mix of hold and fail → seeds disagree; otherwise UNDERPOWERED or cannot be evaluated.
- **Overall:** INVALID, then FAIL, then INCONCLUSIVE, then PASS (OQ-72).
- **Inputs:** only the runs' own `measurement.json`: tail class, saturation flag, early-stop flag, the avalanche pass test, the power check, the surrogate count.
- **Guards:** it refuses if `run.n_max` differs from the pre-registered 10,000, and it lists unfinished runs.
- **Output:** `verdict.json`, and `VERDICT.md` with the verdict, a per-seed table, the reasons, the power-law/lognormal caveat and the "what a pass does not mean" sentence.
- **Tests:** `tests/test_criteria.py` (20).

## 5. Commands for Phase C (S5) — usable only after the sign-off

Planning is refused until the sign-off commit releases the guard (IC-18). Once it does, in your own PowerShell window, in daytime blocks:

```powershell
cd ~/sage
New-Item -ItemType Directory -Force runs\phaseC
Copy-Item runs\frozen_2026-10-19\reference_N10000.json, runs\frozen_2026-10-19\passive_fade_N10000.json runs\phaseC\
python -m sage.runner plan --phase C1 --root runs\phaseC
python -m sage.runner plan --phase C3 --root runs\phaseC
python -m sage.runner start --root runs\phaseC
```

- The `Copy-Item` line is optional. It reuses the N0 = 10,000 numbers measured today instead of measuring them again (about 15 minutes).
- **Ctrl+C** pauses safely: every run snapshots and stops, and `python -m sage.runner start --root runs\phaseC` resumes exactly where it stopped.
- **Progress:** `python -m sage.runner status --root runs\phaseC`, or open `runs\phaseC\dashboard.html`.
- When every C1 run is done, the next rounds are in `RUNNING.md`: `plan --phase C2`, `C4` and `C3MAX`, then `start`, repeated until each says "planned 0 new runs".
- **At the end:** `python -m sage.criteria --root runs\phaseC` writes the verdict.
- **Don't change the code while Phase C runs.** A queued run refuses to start if the code has moved since it was planned.

## 6. Private GitHub backup (S6) — due 25 October

The repo is small (99 tracked files; the largest is the vendored three.js at 0.6 MB). The run folders are git-ignored and are not uploaded. There is no remote yet and the branch is `master`. The GitHub command-line tool is not installed, so these steps use the website and `git`.

1. On github.com (signed in as you): **New repository** → name `sage` → choose **Private** → leave "Add a README", ".gitignore" and "license" **unticked** → **Create repository**.
2. In PowerShell, using your GitHub username:
   ```powershell
   cd ~/sage
   git remote add origin https://github.com/YOUR-USERNAME/sage.git
   git push -u origin master
   ```
   The first push opens a browser window to sign in to GitHub (Git Credential Manager). Sign in there yourself.
3. Check the repository page shows **Private** next to the name.
4. Later backups: `git push`, from the same folder. Pushing never changes the code, so it is safe even while the queue runs.

Keep it private: don't change the visibility, add collaborators or enable Pages.
