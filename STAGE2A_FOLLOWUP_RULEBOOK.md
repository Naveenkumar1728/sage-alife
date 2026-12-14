# Stage 2a P3c follow-up rule book — LOCKED

> **Designed after the 2a FAIL; 2a stays FAIL.**
> **LOCKED by the author, 16 November 2026.**
> - Locked by the commit that turns `STAGE2A_FOLLOWUP_LOCK_DRAFT.md` into this file (`git log --follow STAGE2A_FOLLOWUP_RULEBOOK.md`). The draft's history is kept there.
> - The lock commit's hash is recorded in `HANDOFF.md`.
> - From now on nothing here changes. It is reported beside Stage 2a, never instead of it.

**Approvals:**
- **Setup**, approved by the author 15 Nov 2026: fresh layouts 20–22, starts G 1.00 / 1.45 / 2.00, 5 τ_θ, 2 extra twins per layout at G 1.45. P3c compares each start pair with that layout's twin pairs; the signed gap is reported only.
- **Margin**, fixed by the author 16 Nov 2026: 1.25 × the layout's largest twin-pair count (§8).

**Run by** `scripts/stage2a_followup_2026_11_16.py` (tests: `tests/test_stage2a_followup.py`), from its own pinned copy of the repo at the lock commit.

**What a PASS would show:** only that, at 2,000 points under the locked A6 + B2 physics, runs from different starts end no further apart point by point than same-start twins, within the stated margin. Like Stage 1 and 2a, it would show nothing about meaning, cognition or consciousness.

**Background:**
- `reports/STAGE2A_MAIN_RUN_2026-11-08.md` §3, §4, §4a;
- `reports/STAGE2A_P3C_CALIBRATION_2026-11-14.md`, including §7, the luck-fail rate.

## 1. Question and label

**The question:** at 2,000 points, under the locked physics, do runs from different starts reach the same per-point threshold state, beyond the amount by which same-start twins differ?

**The label, on every file and report:** "designed after the 2a FAIL; 2a stays FAIL".

## 2. Layouts and poke seeds

- **Layouts:** seeds 20, 21, 22. They were never run before this follow-up.
  - A layout that fails to build is a bug to fix, never a seed to swap.
  - **Build check, done 16 Nov before the lock (no simulation):** all three built with zero aborts.

    | Layout | Threads | Long threads | Lowest threads per point | Points that needed widening | Fallbacks to local |
    |---|---|---|---|---|---|
    | 20 | 6,000 | 301 | 3 | 12 | 0 |
    | 21 | 6,000 | 293 | 3 | 9 | 0 |
    | 22 | 6,000 | 292 | 3 | 3 | 0 |
- **Poke seeds:** the poke seed controls only when and where the pokes land.

  | Run | Poke seed |
  |---|---|
  | Each start run (G 1.00, 1.45, 2.00) | layout seed + 1,000,003 |
  | Twin 2 at G 1.45 | layout seed + 2 × 1,000,003 |
  | Twin 3 at G 1.45 | layout seed + 3 × 1,000,003 |

  All three start runs share the same poke seed, as in Stage 2a, so within a layout the starts differ only in G.

## 3. Starts

- G 1.00, 1.45 and 2.00, as in 2a.
- That gives 3 start pairs per layout: 1.00 vs 1.45, 1.00 vs 2.00, and 1.45 vs 2.00.

## 4. Physics

- Exactly the locked A6 + B2 numbers (`sage/stage2a_lock.py`). Nothing else changes.
- r_poke is 20, as in 2a.

## 5. Size

- 2,000 points only.
- The frozen reference values come from `runs/phaseC/reference_N2000.json`, used unchanged.

## 6. Run length and the settled stretch

- **Run length:** 5 τ_θ = **419,876 bins** (τ_θ = 83,975 bins at 2,000 points).
- **Settled stretch:** the second half, from bin 209,938.
- **Snapshots:**
  - at the start of the settled half;
  - at 43 evenly spaced hold stops in it, the last at the run's end, laid out as in 2a. They are used for the reported gap curves.

## 7. Moments sampled

- P3c uses the 5 burst stops at hold stops 9, 17, 26, 34 and 43 (the 2a rule: round(k × 43 / 5)).
- The same stops are used for every run, start runs and twins alike.

## 8. The P3c rule

**Per-point flag (unchanged from 2a):**
- Take each point's θ_i/G at the 5 stops in each of the two runs being compared.
- The point is flagged if |mean_a − mean_b| > t(0.975, 8) × √((s_a² + s_b²) / 5).
- The pair's **count** is the number of flagged points.

**Reference:**
- The layout's **twin pairs** are the 3 pairs among its 3 runs at G 1.45: the start run, twin 2 and twin 3.
- **L** = the largest of their 3 counts.

**Pass rule for one start pair:** its count must be **≤ 1.25 × L**.

**Stated openly:**
- **Where 1.25 comes from:** it was chosen from the luck-fail principle alone. If the starts truly end in the same state, the follow-up should fail to PASS by chance at most about 5% of the time. 1.25 is the smallest margin tried that meets this, with 2.8% for "≥ 1 of the 9 start pairs fails by luck" and FAIL by luck practically never; 1.20 gave 7.0%. It was **not** chosen from how the 2a pairs would classify.
- **What it cannot see:** the test cannot detect start pairs that differ from twins by less than about 25% in flag count. A smaller lasting memory of the start would pass.
- **Where the luck rates come from:** a model fitted to one layout (layout 0), one start (G 1.45) and 3 runs at 3.5 τ_θ (`reports/STAGE2A_P3C_CALIBRATION_2026-11-14.md` §7). The follow-up runs other layouts at 5 τ_θ, so the true rates may differ. After the run, they are re-estimated from the follow-up's own twins (§11). That is reported only and never changes the verdict.

**Reported only (option 3), never pass/fail:**
- the signed gap per start pair: the mean of log(θ/G) of the lower start minus that of the higher start, over the 5 stops;
- next to it, the range of the same quantity among the layout's twin pairs.

## 9. The twins and how they are used

- Each layout gets 2 extra twins at G 1.45 (poke seeds as in §2).
- Together with the G 1.45 start run, they give 3 twin pairs per layout.
- The twins set that layout's own reference L (§8).
- Twins are compared only within their own layout.

## 10. How the results combine

- **A layout fails P3c** if any of its 3 start pairs fails.
- **Verdict:**
  - **FAIL** if all 3 layouts fail;
  - **PASS** if all 9 start pairs pass;
  - otherwise **INCONCLUSIVE**.

  This is the Stage 2a §6 reading, applied to P3c only.
- **Luck rates under the null with m = 0.25:**

  | Event | Rate |
  |---|---|
  | One pair fails | 0.3% |
  | One layout fails | 0.9% |
  | Not PASS (≥ 1 of the 9 pairs fails) | 2.8% |
  | FAIL | under 0.03% |

- **Scope:** P1, P2 and P4 are not re-tested. This is a P3c-only follow-up. A PASS shows nothing about meaning, cognition or consciousness.

## 11. Reported only, never pass/fail

- the gap curves: mean point-by-point |Δ log θ/G| at all 43 hold stops, for every start pair and twin pair, with floor + exponential fits;
- the signed gaps (§8);
- P3c counts over sliding windows of closer-spaced stops;
- network-wide mean θ/G and m_direct, per run;
- the threshold drift at the end of the run, per run;
- for flagged points: whether the same points are flagged in different pairs, and where they sit (region, threshold);
- a comparison with the 2a numbers and with the 14 Nov calibration;
- the luck-fail rate re-estimated from this follow-up's own twins: the §7 model of the calibration report, refitted to each layout's 3 runs at G 1.45, at margin 1.25. It is given per layout and for "≥ 1 of 9". Reported only; the verdict is unchanged by it.

## 12. Commit and resuming

- **Where it runs:** from its own pinned worktree at the locked commit, as the calibration did.
- **Guard:** it refuses a dirty tree, and refuses to resume under a different commit.
- **Resuming:** each run checkpoints every 10,000 bins. Ctrl+C is safe, and the same command resumes bitwise.
- **Order of runs:** 3 workers; layout by layout. Within each layout, the 3 start runs, then the 2 twins.
- **Before it counts:** a trial with seed 0, shortened, that never counts, had to run end to end first.
  - Done 16 Nov, before the lock: 5 runs of 3,000 bins, every step ran, the verdict files were written, 3.4 minutes.
  - Its FAIL means nothing: 3,000-bin runs barely leave their starts.
- **Who starts it:** the author starts the counted run.

## 13. Cost

- **Runs:** 15 (3 layouts × (3 starts + 2 twins)), in 5 rounds of 3.
- **Time:**
  - The measured speed (14 Nov) is 3.6 h per round at 3.5 τ_θ, so about 5.1 h per round at 5 τ_θ.
  - **Total: about 26 h of laptop time, or 39 h with the ×1.5 margin**, in daytime blocks over 4–5 days.
  - Not alongside [another project].
- **The margin m:** it adds no runs.
- **Disk:** about 0.35 GB per run, about 5 GB in all. C: has 17 GB free.
- **The extras:** the build check and the trial add under 1 h.
