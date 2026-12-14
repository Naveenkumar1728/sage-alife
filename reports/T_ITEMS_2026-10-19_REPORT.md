# §15.2 T1–T9 report — 19 October 2026

Built, tested and analysed with existing data; **no simulation runs**. The only new computations are the layout tests of seed 0 at N0 = 2,000 and 5,000 (the author approved the 5,000 one) and short diagnostic simulations on those layouts. Nothing here counts toward §7. `PREREGISTRATION.md` stays DRAFT.

Data and scripts:
- `reports/layout_validation_N2000_2026-10-18.json`, `reports/layout_validation_N5000_2026-10-18.json` (`scripts/layout_validation_2026_10_18.py`): T2 validation and the T3 draft classification;
- `reports/forced_start_2026-10-19.jsonl` (`scripts/forced_start_diagnostic_2026_10_19.py`): pacemaker start-up diagnostic.

---

## 1. In plain words

- **T2 as written does not work well.** The layout's own-echo test (one strike, every other point passive) is built and exact: it matches the real dynamics point by point (tested). But it predicts only a few of the pacemakers seen in the runs.
  - At N0 = 2,000 it finds 1–4 per G near the edge, against 6–94 observed (hits 1–2).
  - At N0 = 5,000 it finds 1–13 per G and raises false alarms there (1–10 predicted points that never become pacemakers).
- **Why it misses: pacemakers are mostly not lone points, and whether they start depends on how firing begins.**
  - Made the only excitable points and struck once, the observed pacemakers mostly keep one another going: 20 of 22 at N0 = 2,000, G = 1.5. They are neighbours on the thread graph, typically 20–60 points including those they trigger.
  - With a forced rhythmic start, the outcome changes: 0 of 6 instead of 5 of 6 at N0 = 2,000, G = 1.3.
  - Single points rarely sustain alone even after a forced start (0–2 per G). The test's false alarms often do sustain when forced, yet they never appear in the runs.

  So pacemaking is a property of small groups and of how their firing got started, not something a single-point test made before the run can fix. **This is OQ-71: it needs a design decision.**
- **The draft criteria (T3) are written with every number from a stated principle.**
  - The "dies quickly" limit is the passive substrate's own fade time, measured from the layout: **40 bins at N0 = 2,000 and 53 at N0 = 5,000**, each within ±2 bins across 64 sampled points.
  - Classified with T2's lone pacemakers removed, as T3 asks:
    - **N0 = 2,000:** dies up to G = 1.475 and at 1.525; slow fade at 1.5, 1.55, 1.575; holds from 1.6. The slow-fade values are not contiguous, so criterion 1 fails on this data.
    - **N0 = 5,000:** dies up to 1.40, holds from 1.45. No slow-fade value exists on the 0.05 scan, so there is no window.

  I did not adjust any number. The cause is OQ-71: the pacemaker groups stay in the count and keep more than 1% of N0 points active.
- **For comparison only:** removing the pacemakers actually observed in each run (the §15.1 P3 rule) instead of the layout's lone ones gives clean, contiguous bands.
  - **N0 = 2,000:** dies to 1.55, slow fade 1.575–1.625, holds from 1.65.
  - **N0 = 5,000:** dies to 1.45, slow fade at 1.50 (quiet only after 633 bins), holds from 1.55.

  The band moves down by about 0.1 in G from 2,000 to 5,000.
- **T4 is written into the draft.** With the comparison classification the centre shift is about −0.08 in G per doubling of N0 from 2,000 to 5,000. N_max will tell whether it shrinks.
- **T5, tail length:** I recommend **2,000 bins** (Phase C +2.5 h). The slowest fade seen took 633 of the 1,000 tail bins, so a G nearer the edge could be misread as "holds". If the tail changes, the P3 pacemaker rule and the echo window must be restated as rates (§5).
- **T6 (early stopping) and T7 (D4, F2, F3, N2, N3 in tail classes) are built and tested.**
- **T8, N_max:** the options are 10,000, 14,000 and 20,000, with costs in §6. **I recommend 10,000 if the layout test stays (OQ-71), or 20,000 if it is replaced by a rule that needs no layout computation.** The layout test alone would cost about 24 hours per seed at 20,000 points.
- **T9, C1 grid at N0 = 5,000:** two 23- and 22-value proposals in §7. I recommend **Grid B**, which uses fine 0.0125 steps across N0 = 5,000's change because its band is narrower than 0.05. Phase C comes to about **75–83 hours** with N_max = 10,000, depending on the tail length; finalisation (surrogates, power checks) is not included.
- **Tests:** 218 passing (9 new and 4 rewritten for §15.2). Committed; tree clean.

---

## 2. What was built (T1, T2, T6, T7)

| Item | Where | Tests |
|---|---|---|
| Own-echo test and passive fade time, on the real step kernel | `sage/echo.py` | `tests/test_echo.py` (7): window formula; **the echo rule equals the real dynamics point by point** (only the struck point excitable, at two G); no other point fires; independence of order; fade-time behaviour; tail classes |
| Layout cache per (N0, seed, stiffness), computed by the supervisor before workers start (IC-17) | `runner.compute_layout`, `get_layout`, `prepare_layouts` | via the end-to-end runner tests |
| Tail classification in every `measurement.json` (`undriven_tail.layout_tail`: lone pacemakers, hits / misses / false alarms against the observed ones, network-quiet onset, `fast_bins`, class) | `runner._layout_tail`, `measure.classify_tail` | `tests/test_section15_measure.py` |
| Window, centre, centre shift per doubling (T4), band rules in tail classes (T7: F2 fallback = 5 G nearest the seed-mean die-to-hold midpoint; F3/N2: lowest band G dies, highest holds or saturated) | `runner.in_window`, `window_centre`, `centre_shift_per_doubling`, `transition_midpoint`, `c2_band`, `c4_extension` | `tests/test_runner.py` |
| Early stopping: saturated, or m_direct interval entirely below 0.5 (T6) | `runner._early_stop_check`; config `run.early_stop_below = 0.5` | `tests/test_section15_measure.py` |
| Pilot A2's planner keeps the window rule it ran under (D5), so the finished pilot stays reproducible | `runner._d5_in_window` | `tests/test_pilot_a2.py` |

My reading in T7, for confirmation: F2's fallback, used when no seed has a window, is restated as "the 5 grid G nearest the seed-mean midpoint between the highest G that dies and the lowest G that holds or is saturated". It only matters if criterion 1 already fails.

---

## 3. T2 validation: the own-echo test against the observed pacemakers

The own-echo window runs from the end of the rest period to tail bins × bin steps / 100 steps: 280 at N0 = 2,000 and 290 at N0 = 5,000. That is the P3 interval. Point i is a lone pacemaker at G if G·θ·echo_i > θ_i. Echo per unit strike, 5th–95th percentile: 0.12–0.27 at N0 = 2,000 and 0.14–0.29 at N0 = 5,000.

| N0, G | observed (P3) | predicted lone | hits | misses | false alarms | group test: observed pacemakers alone, struck once (still firing) |
|---|---|---|---|---|---|---|
| 2,000, 1.25–1.275 | 0 | 1 | 0 | 0 | 1 | — |
| 2,000, 1.3 | 6 | 1 | 1 | 5 | 0 | 5 of 6 |
| 2,000, 1.4 | 7 | 1 | 1 | 6 | 0 | 7 of 7 |
| 2,000, 1.5 | 22 | 2 | 2 | 20 | 0 | 20 of 22 |
| 2,000, 1.575 | 21 | 4 | 2 | 19 | 2 | 20 of 21 |
| 2,000, 1.6 | 54 | 4 | 2 | 52 | 2 | 39 of 54 |
| 2,000, 1.65 | 167 | 4 | 2 | 165 | 2 | 105 of 167 |
| 5,000, 1.25 | 1 | 1 | 0 | 1 | 1 | 0 of 1 |
| 5,000, 1.35 | 6 | 5 | 1 | 5 | 4 | 1 of 6 |
| 5,000, 1.4 | 22 | 5 | 1 | 21 | 4 | 0 of 22 |
| 5,000, 1.45 | 73 | 8 | 2 | 71 | 6 | 5 of 73 |
| 5,000, 1.5 | 175 | 11 | 3 | 172 | 8 | 104 of 175 |
| 2,000 / 5,000, from 1.75 up | most of the network | 7–463 / 23–35 | nearly all hits | — | 0–1 | — |

**Forced start** (each point, then the group, forced to fire whenever its rest allows for one passive fade time, then released and watched for 200 bins; sustaining means at least the P3 rate):

| N0, G | sustain alone | sustain together | false alarms that sustain when forced |
|---|---|---|---|
| 2,000, 1.3 | 0 of 6 | 0 of 6 | 0 of 0 |
| 2,000, 1.5 | 0 of 22 | 14 of 22 | 0 of 0 |
| 2,000, 1.575 | 0 of 21 | 20 of 21 | 1 of 2 |
| 5,000, 1.25 | 0 of 1 | 0 of 1 | 1 of 1 |
| 5,000, 1.35 | 2 of 6 | 3 of 6 | 2 of 4 |
| 5,000, 1.4 | 2 of 22 | 16 of 22 | 3 of 4 |

**Reading.**
1. Most pacemakers need one another: groups sustain where single points do not.
2. Whether a point or group sustains depends on how its firing starts. A single strike from silence, a forced rhythm and the driven phase of a real run give different answers for the same points: the lone pacemaker of N0 = 5,000, G = 1.25 sustains in the run but not in either test, while the test's false alarm there sustains when forced but never forms in the run.
3. So "pacemaker" is a property of the dynamics, not of a single point's layout. A layout test made before the run cannot reproduce the observed set. I have changed nothing; this is **OQ-71** (§8).

---

## 4. T3: the draft criteria, and how the existing data would classify

The draft text is in `PREREGISTRATION.md` §2.6 and §3.

| Number | Value | Principle |
|---|---|---|
| Who is removed from the tail test | the layout's lone pacemakers at G (T2) | as instructed by T2 |
| Network-quiet | 10-bin stretch, at most 1% of N0 distinct points | §15.1 P2, already declared |
| "Dies quickly" limit T_fade | passive fade time: one strike, every point passive, until the stored energy is below 1% of its value just after the strike; median of 64 points, whole bins | quiet as soon as the medium has forgotten one firing = the network added no memory of its own; 1% is the §5.4 convention |
| Lone-pacemaker echo window | n_ref + 1 to tail bins × bin steps / 100 steps | the interval P3's "100 firings in 1,000 tail bins" implies |
| Window | slow-fade grid G, one contiguous range, not saturated | T1 |
| Below / above | every G below dies (and the lowest grid G dies) / every G above holds or is saturated | T1, T3 |
| Narrowness | reported, not a criterion: number of window values, width (highest − lowest + one step), bracket (first above − last below), both relative to the centre | T3 |

Measured T_fade on seed 0: **40 bins** at N0 = 2,000 (sample range 38–41) and **53 bins** at N0 = 5,000 (52–55). Neither looks wrong to me; both sit close to the hum's 37-bin energy persistence measured in the pilot.

**Classification of the existing data (seed 0), under the draft exactly as written:**

| N0 | dies | slow fade | holds | window | criteria 1–3 on this data |
|---|---|---|---|---|---|
| 2,000 | G ≤ 1.475, and 1.525 (onset 39) | 1.5 (onset 95), 1.55 (55), 1.575 (102) | ≥ 1.6 | **not contiguous** | criterion 1 fails |
| 5,000 (0.05 scan) | G ≤ 1.40 | none | ≥ 1.45 | **none** | criterion 1 fails |

**For comparison only (not the draft): the observed P3 pacemakers removed instead of the layout's lone ones:**

| N0 | dies | slow fade | holds | window | centre |
|---|---|---|---|---|---|
| 2,000 | G ≤ 1.55 | **1.575 (onset 72), 1.6 (286), 1.625 (432)** | ≥ 1.65 | 1.575–1.625, contiguous | 1.60 |
| 5,000 | G ≤ 1.45 | **1.5 (onset 633)** | ≥ 1.55 | 1.5 (one value on the 0.05 scan) | 1.50 |

With the observed pacemakers removed, the saturated runs (G ≥ 2.25 at N0 = 2,000) would read "dies", because nearly every point is a P3 pacemaker there. They are "above" anyway, as saturated runs (criterion 3).

**What the draft gets wrong, and why.** The issue is not a number. The draft keeps the pacemaker groups in the count, and they hold more than 1% of N0 points active. That turns some fading G into "slow fade" or "holds" and breaks contiguity. Which way to fix it is OQ-71.

---

## 5. T5: tail length

A slow fade whose quiet stretch would start after the tail ends is classified "holds". The slowest fades seen, with the comparison classification, became quiet after 432 bins (N0 = 2,000, G = 1.625) and 633 bins (N0 = 5,000, G = 1.5) of a 1,000-bin tail. Near the true edge the time to quiet grows without limit, so any finite tail moves the measured edge slightly downward; a longer tail moves it less.

| tail | extra per N0 = 5,000 run | Phase C total (N_max 10,000, grid 23) | margin over the slowest fade seen (633 bins) |
|---|---|---|---|
| 1,000 (now) | — | about 75 h | 1.6× |
| **2,000 (recommended)** | +0.04 h | about 78 h | 3.2× |
| 4,000 | +0.12 h | about 83 h | 6.3× |

**If the tail changes, two definitions must not change with it:**
1. P3's "at least 100 firings in the 1,000-bin tail" becomes a rate: at least 1 firing per 10 tail bins, judged over the whole tail.
2. The own-echo window, derived from P3, stays at 1,000 × bin steps / 100 steps.

Otherwise the code, which derives both from `run.undriven_tail_bins`, would double the echo window. That needs a decision before the config changes.

---

## 6. T8: N_max (OQ-48)

T4 needs N_max clearly above 5,000. Costs below use measured speeds of 33 / 138 ms per bin at N0 = 2,000 / 5,000 (3 workers) and 1,333 ms at 20,000 (3 October benchmark); 10,000 and 14,000 are interpolated. Layout tests use the measured 37.5 min at N0 = 5,000 (3 workers, idle machine), scaled up. C3 at N_max is at most 9 values × 3 seeds.

| N_max | doublings above 5,000 | one 20,000-bin run | N_max leg (27 runs, 3 at a time) | layout tests (3 seeds) | Phase C total, 1,000-bin tail | resolution of the shift per doubling (centre ± half a 0.025 step) |
|---|---|---|---|---|---|---|
| **10,000** | 1.0 | 2.8 h | 19 h | 12 h | **about 75 h** | ± 0.018 |
| 14,000 | 1.5 | 4.8 h | 34 h | 28 h | about 106 h | ± 0.012 |
| 20,000 | 2.0 | 8.6 h | 60 h | 72 h | about 177 h (over the 150 h cap) | ± 0.009 |

The 2,000 → 5,000 shift seen (comparison classification) is about −0.08 per doubling, against a resolution of about ±0.013 at a 0.025 step.

**Recommendation:**
- **10,000** if the layout test stays as it is: affordable, and one clean doubling.
- **20,000** if OQ-71 replaces the layout test with a rule that needs no layout computation: the runs alone would fit, about 100 h total.

The 24-hour single-run rule of §13 D3c is met by all three.

---

## 7. T9: the C1 grid at N0 = 5,000 (shared by C3 at 2,000 and N_max)

The D4 rule as restated (T7) sets the span:
- **Lower end:** 0.25 below the highest G that dies, which is 1.15–1.20 at N0 = 5,000 and 1.275–1.30 at 2,000. The grid starts at 1.00 for margin at N_max, where the edge is expected lower.
- **Upper end:** 0.25 above the lowest G that holds or is saturated, which is 1.70–1.80 at N0 = 5,000 and 1.85–1.90 at 2,000.

The die → hold change sits at 1.40–1.55 at N0 = 5,000 and 1.475–1.65 at 2,000 (both readings).

| | Grid A: uniform fine region | **Grid B: finest where C1 needs it (recommended)** |
|---|---|---|
| values | 1.00, 1.10, 1.20; **1.30–1.70 step 0.025** (17); 1.80, 1.95 | 1.00, 1.15, 1.30, 1.35; **1.375–1.525 step 0.0125** (13); 1.55, 1.60, 1.65, 1.70, 1.80, 1.95 |
| count | 22 | 23 |
| N0 = 5,000 band (draft: inside 1.40–1.45; comparison: inside 1.45–1.55) | 1 / 3 values | 3 / 6 values |
| N0 = 2,000 band (draft 1.5–1.575; comparison 1.575–1.625) | 4 / 3 values | 4 / 1 value |

D4 asks for at least 2 values expected in the slow-fade band. At N0 = 5,000 the band may be under 0.05 wide (the draft found none on the 0.05 scan), so only Grid B's 0.0125 steps can meet that within 25 values, at the price of coarser steps across N0 = 2,000's band. C1 at N0 = 5,000 is the primary leg, so I recommend **Grid B**. Both depend on OQ-71, because the change moves by about 0.05–0.1 depending on how pacemaker groups are counted.

**Updated Phase C estimate** (Grid B, 3 seeds, band = window of 3 values ± 2 steps, no early stopping credited, finalisation not included):

| tail | N_max | C1 | C3 at 2,000 | C3 at N_max | C2 | C4 | layout tests | total |
|---|---|---|---|---|---|---|---|---|
| 1,000 | 10,000 | 21.5 h | 4.9 h | 19.4 h | 7.3 h | 6.2 h | 15.8 h | **75 h** |
| 2,000 | 10,000 | 22.5 h | 5.1 h | 20.2 h | 7.6 h | 6.5 h | 15.8 h | **78 h** |
| 4,000 | 10,000 | 24.3 h | 5.5 h | 21.9 h | 8.2 h | 7.0 h | 15.8 h | **83 h** |
| 2,000 | 14,000 | | | 35.0 h | | | 32.5 h | 109 h |
| 2,000 | 20,000 | | | 62.8 h | | | 76.6 h | 181 h |

---

## 8. Open questions

- **OQ-71 (new):** pacemakers near the edge are mostly small self-sustaining groups whose existence depends on how their firing started; the layout's own-echo test finds only a few lone ones. Options, for the design session:
  - **(i)** Keep T2 as written: the groups count as network activity, and on this data criterion 1 fails at both sizes.
  - **(ii)** Remove the pacemakers observed in each run's own tail by the declared P3 rule. This gives the clean bands of §4, but it is decided from the run, not before it, and at saturation it removes nearly every point (harmless, because saturated runs are "above" anyway).
  - **(iii)** Extend the layout test to groups. It would need a declared start-up protocol, and §3 shows the result depends on the start.
  - **(iv)** Separate local from spreading activity by size. This needs an island bound: P2's 1% of N0 does not work at N0 = 2,000, where groups are connected clusters of 20–60 points, and any other bound is a new number.
- **OQ-48 (N_max):** options in §6.
- **To confirm:** my T7 reading of the F2 fallback (§2); the tail-length decision together with restating P3 as a rate (§5); the grid (§7).
