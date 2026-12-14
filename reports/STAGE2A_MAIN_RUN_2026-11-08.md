# Stage 2a main run — the counted result (8 Nov 2026)

**Official verdict: FAIL.** It was produced by `scripts/stage2a_main_2026_11_07.py run` under the locked `STAGE2A_RULEBOOK.md` (LOCKED 7 Nov 2026), at commit `4780886` with a clean tree. The output is in `runs/stage2a_main/` (git-ignored), with `VERDICT.md` and `verdict.json`. This report changes no rule and no verdict.

A PASS would have shown only that this substrate, with self-steadying (A6) and tired threads (B2), keeps a stable background and answers a poke without running away. It would have shown nothing about meaning, cognition or consciousness. The FAIL means the substrate did not meet the declared conditions at 2,000 points.

## In plain words

- **The test failed on one condition, P3c ("the same state from every start").**
  - P3c asks whether the three starting strengths (G 1.00, 1.45 and 2.00) end in the same state: the same threshold, point by point.
  - The rule allows at most 126 of 2,000 points to differ between two starts.
  - On every layout at least one pair differed by more than that, so P3 fails on all 3 layouts. Under rule book §6 that is a FAIL.
- **Every other condition passed in all 9 runs (3 layouts × 3 starts):**
  - the firing rate settled at 98–100% of target;
  - all 387 hold tails held;
  - no runaway after a poke;
  - no swing, and no two stable states;
  - fewer than 1% of points hit a threshold limit.
- **The 5,000-point leg was skipped,** as rule book §6 says, because the verdict was already FAIL at 2,000 points.
- **Decided after seeing dev data (rule book §11):**
  - target 0.45 rather than 0.40;
  - the 2,000-point run length 3.5 τ_θ rather than 2;
  - P4 counted over the settled half only.
- **A reading, not a result:** the G 1.00 starts may simply not have finished settling. The evidence and its limits are in §4. The verdict does not depend on this reading, and the reading does not change it.

## 1. How the run went

- **Time:** started 8 Nov 01:13 (local) and finished 20:03. Paused once, about 10:17–10:39, and resumed under the same commit (two sessions in `manifest.json`, both `4780886`, both clean). About 18.5 hours of running on 3 workers.
- **Checks:**
  - Both exact-match checks matched before the first counted job, at 2,000 and 5,000 points, on class, onset and tail firing count.
  - In all 45 burst jobs, the twin with no extra poke equalled the control bitwise.
  - The control carried on the saved run exactly at the 36 burst stops where a saved run exists. Burst stop 5 is the run's last bin, so there is nothing saved to compare with there, by design.
- **Jobs:**
  - 9 settling runs of 293,913 bins (3.5 τ_θ);
  - 387 hold tails, one batch each;
  - 45 burst jobs (100 bursts per size per condition);
  - 36 frozen-test results.
- **Speed:** each round of 3 settling runs took about 3.4 h, about 42 ms per bin per worker under a 3-worker load. That is faster than the 50 ms planning speed.

## 2. The verdict, by layout and by condition

| Size | Layout | P1 | P2 | P3 | P4 |
|---|---|---|---|---|---|
| 2,000 | 1 | pass | pass | **FAIL** | pass |
| 2,000 | 2 | pass | pass | **FAIL** | pass |
| 2,000 | 3 | pass | pass | **FAIL** | pass |

| Condition | Rate ÷ target | θ drift per τ_θ | Hold tails out | Swing (largest) | Frozen split | P2 windows outside (1 / 5 pokes) | Points at floor / ceiling |
|---|---|---|---|---|---|---|---|
| seed 1, G 1.00 | 0.984 | 1.9% | 0 of 43 | 4.3% | no / no | 0 / 0 | 4 / 0 |
| seed 1, G 1.45 | 0.992 | 0.9% | 0 of 43 | 2.7% | no / no | 0 / 0 | 0 / 0 |
| seed 1, G 2.00 | 0.996 | 0.5% | 0 of 43 | 2.8% | no / no | 0 / 0 | 0 / 0 |
| seed 2, G 1.00 | 0.984 | 1.9% | 0 of 43 | 5.3% | no / no | 0 / 0 | 7 / 0 |
| seed 2, G 1.45 | 0.993 | 0.8% | 0 of 43 | 2.9% | no / no | 0 / 0 | 0 / 0 |
| seed 2, G 2.00 | 0.997 | 0.4% | 0 of 43 | 2.6% | no / no | 0 / 0 | 0 / 0 |
| seed 3, G 1.00 | 0.984 | 1.8% | 0 of 43 | 5.4% | no / no | 0 / 0 | 13 / 0 |
| seed 3, G 1.45 | 0.993 | 0.8% | 0 of 43 | 4.7% | no / no | 0 / 0 | 1 / 0 |
| seed 3, G 2.00 | 0.997 | 0.4% | 0 of 43 | 3.5% | no / no | 0 / 0 | 1 / 0 |

Limits: rate within ±5% and drift under 5% per τ_θ (P1a); swing within ±25% (P3a); return within 210 bins (P2); fewer than 20 points (1%) at a limit (P4). Every run was well below saturation, at 0.27 of the ceiling against a limit of 0.8.

## 3. P3c in detail (the failed condition)

**The rule (rule book §5, P3c):**
- For each layout and each pair of starts, take each point's θ_i/G at the 5 burst stops (hold stops 9, 17, 26, 34 and 43, spread over the settled half).
- A point is flagged if |mean_a − mean_b| > t(0.975, 8) × √((s_a² + s_b²) / 5).
- The pair passes if at most 126 of 2,000 points are flagged.

| Layout | 1.00 vs 1.45 | 1.00 vs 2.00 | 1.45 vs 2.00 | P3c |
|---|---|---|---|---|
| 1 | 131 (FAIL) | 386 (FAIL) | 149 (FAIL) | FAIL |
| 2 | 126 (pass, exactly at the limit) | 359 (FAIL) | 157 (FAIL) | FAIL |
| 3 | 146 (FAIL) | 392 (FAIL) | 174 (FAIL) | FAIL |

- **Pairs:** 8 of 9 failed.
- **The pairs furthest apart:** G 1.00 against G 2.00 flagged about three times the limit on every layout.
- **The pairs closer together:** these were just over the limit.
- **The network-wide averages agree closely across starts:** the mean θ/G at the end is 0.3462–0.3469 on layout 1, and m_direct is 0.9833–0.9837 in every run. What differs is the point-by-point pattern.

## 4. A reading, not a result: had G 1.00 finished settling?

Everything in this section was looked at **after** the verdict. It is exploratory, never pass/fail, and changes nothing. It uses only the saved threshold snapshots at the 43 hold stops of each run, which span 1.79 to 3.5 τ_θ.

**What supports the reading:**
- **The low start was still moving at the end.** Threshold drift at the end of the settled half was 1.8–1.9% per τ_θ at G 1.00, against 0.4–0.5% at G 2.00. All are within the P1a limit of 5%.
- **The gap between starts was still shrinking.** This is the mean point-by-point gap in log θ/G between two starts, at the first and last hold stop:

  | Pair | Layout 1 | Layout 2 | Layout 3 |
  |---|---|---|---|
  | 1.00 vs 1.45 | 2.7% → 0.7% | 2.7% → 0.7% | 2.7% → 0.7% |
  | 1.00 vs 2.00 | 4.2% → 1.0% | 4.2% → 1.0% | 4.1% → 1.1% |
  | 1.45 vs 2.00 | 1.5% → 0.5% | 1.5% → 0.5% | 1.5% → 0.5% |

- **The one-sided part of the gap had almost gone.** This is the part where the lower start sits systematically low: for 1.00 vs 2.00 on layout 3 it fell from 2.2% to 0.1%. What is left is mostly a point-by-point pattern.

**What argues against it, or limits it:**
- **The shrinking is levelling off.** Fitted as floor + exp(−t/T), the decay time is about 0.6–0.7 τ_θ and the floor about 0.4–0.8% per point, depending on the pair. The floors are larger for pairs further apart: about 0.8% for 1.00 vs 2.00 and 0.45% for 1.45 vs 2.00. From these data alone it cannot be told whether this floor is a lasting memory of the start, ordinary run-to-run noise, or just a slower decay that the fit misreads.
- **P3c gets stricter as a run settles.** Its tolerance comes from how much each point's threshold varies across the 5 stops, and in this run part of that variation was the remaining drift. Applied over 5 closer-spaced stops (span about 0.65 τ_θ), where thresholds move less, the same formula flags 600–1,700 points per pair, not 131–392. In the 1.00 vs 1.45 and 1.45 vs 2.00 pairs that count rises towards the end of the run. So a longer, more settled run would not necessarily pass P3c. It might flag more.
- **The 126 limit assumes that when two starts truly reach the same state, each point is flagged 5% of the time by chance.** That holds only if the 5 stops behave like independent samples. Thresholds change slowly (τ_θ = 10,000 time units), so neighbouring stops are correlated, and the true chance-flag rate is not known. No pair of runs from the **same** start with different pokes exists to measure it.

**So:** "G 1.00 hadn't finished settling" fits the drift and the shrinking gap, but it is not shown. Whether P3c could pass at any run length is also not known. That question would need a same-start comparison.

## 4a. An honest note on P3c (added 11 Nov 2026)

This note changes no rule and no verdict. **Stage 2a stays FAIL.**

- **What we expected:** that the three starts (G 1.00, 1.45, 2.00) would end in the same state, point by point, so P3c would flag only the few points that differ by chance.
- **What we missed:** the 126-point limit was never checked against **same-start twins**, that is, two runs from the same start that differ only in their pokes.
  - The limit assumes that when two runs truly reach the same state, each point is flagged 5% of the time by chance.
  - Sage is chaotic: in the dev runs, every effective poke changed which points fire, everywhere and for good. So two twins may also differ point by point, by more than that chance rate.
  - If they do, P3c's limit is too tight for this substrate, and the test cannot tell "different starts lead to different states" from "any two runs differ".
  - This should have been checked before the lock. It was not.
- **What is a hypothesis, not a result:** that chaos causes the failed P3c. Two other explanations remain possible: a lasting memory of the start, or settling that was not finished (§4). Neither is ruled out. The hypothesis stays unproven until a calibration measures what same-start twins give.
- **What changes:**
  - First, a calibration: same-start twins on the dev layout (seed 0, never counts), to measure how many points P3c flags when the starts are identical.
  - Then a new, separately locked follow-up, labelled **"designed after the 2a FAIL"**. Its rules, including how P3c is judged against the twins, are fixed before it runs.
  - Whatever it shows, the 2a verdict stays FAIL. The follow-up is reported beside it, never instead of it.
- **Update, 15 Nov 2026: the twin calibration weakens "chaos alone".** Details: `reports/STAGE2A_P3C_CALIBRATION_2026-11-14.md`, dev check, never counts.
  - Three same-start twins (layout 0, G 1.45) flag 105–112 of 2,000 points between them, about 110. That is close to the 5% the 126 limit assumed.
  - The gap between twins is flat at about 0.37% per point. That is chaos's floor.
  - Different starts in 2a ended 1.4–3× above that floor, and flagged more points than twins do.
  - The remaining readings are unfinished settling, or a lasting memory of the start. Neither is shown.
  - Limits: one layout, one start, 3 twins.
  - Stage 2a stays FAIL.

## 5. Reported, never pass/fail (rule book §7)

- **The firing record:** m_direct over the settled half is 0.983–0.984 in every run, and rate ÷ target 0.984–0.997. Mean θ/G at the end is 0.345–0.348.
- **The response to a poke (P2):** no 50-bin window was outside the background band, at either burst size, in any condition. So the measured return time is 0 bins. P2 therefore shows that there is no runaway, not that a return was seen: at the 98.1% level, the extra activity from one burst was not told apart from the background.
- **The A6-off comparison:** Stage 1 physics on the same layouts, from the Phase C runs, read from the backup at `<backup>\phaseC`. G 2.00 was not on Stage 1's grid.

  | Size | Layout | G 1.00: m_direct, tail | G 1.45: m_direct, tail |
  |---|---|---|---|
  | 2,000 | 1 | 0.018, quiet at once | 0.695, quiet at once |
  | 2,000 | 2 | 0.015, quiet at once | 0.732, quiet after 1 bin |
  | 2,000 | 3 | 0.011, quiet at once | 0.729, quiet after 5 bins |
  | 5,000 | 1 | 0.088, quiet at once | 0.859, quiet after 3 bins |
  | 5,000 | 2 | 0.010, quiet at once | 0.923, quiet after 1,802 bins |
  | 5,000 | 3 | 0.010, quiet at once | 0.924, holds |

  With A6 and B2 on, every start settles at m_direct of about 0.983 and every tail holds. With them off, the same layouts sit far below that and their tails go quiet, except near G 1.45 at 5,000 points.
- **Not summarised in this report:** the chaos measures after a burst, per-point background spread and region spread, per-region responses, and observed pacemakers. They are saved in the run folder (`bursts/*.npz`, `tails/*.npz`) and can be summarised on request. They do not affect the verdict.

## 6. What was not done

- The 5,000-point leg did not run (rule book §6).
- The 10,000-point follow-up (rule book §9) has not run.
- No rule, number or verdict was changed.
- The exploratory analysis in §4 used saved files only. Scripts: `p3c_trend.py` and `p3c_fit.py`, in the session scratchpad, not committed.
