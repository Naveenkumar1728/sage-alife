# Stage 2a — B2 alone: threshold ladder, target 0.2, the group question, half / double (30 Oct 2026 night)

**DEV ONLY. Non-reportable; nothing here counts. No number is locked.**

- **Decisions:** `STAGE2_SPEC.md` §10 (OQ-88 option 1, OQ-89 options 1 + 3 plus the group question, OQ-90 leave).
- **Script:** `scripts/stage2a_b2_2026_10_30.py night`, commit `aad933a`. The extra group analysis, from saved data with no new runs, is `scripts/stage2a_b2_2026_10_30_groups.py`.
- **Data:**
  - `reports/stage2a_b2_2026-10-30_summary.json` (a copy of `runs/stage2a_b2_2026-10-30/night_summary.json`);
  - `reports/stage2a_b2_2026-10-30_groups.json`;
  - the full data is git-ignored.
- **Setup:** N0 = 2,000, seed 0, G = 2.0.
  - A6 at its proposed numbers: target 0.4 unless stated, τ_θ 10,000, τ_rate 25, floor 0.25, ceiling 4.
  - B2 at use fraction 0.5 and recovery 3 rest periods unless stated. B1 off.
- **Running time:** about 7 h, ending 11:41.

## Plain-words summary

- **The self-sustained hum sits just above the edge.** Take the 29 Oct B2 run's settled thresholds, raise every one of them a little, and stop the pokes.
  - **×1.05:** the hum still holds at 2 of 5 stops. At the other 3 it keeps going for 300–800 bins, then collapses.
  - **×1.1:** it collapses at all 5 stops, after 380–1,700 bins.
  - **×1.2:** it dies within 10 bins at 4 of 5 stops. At the 5th it collapses after 376 bins.
  - **×1.4:** it dies at once at every stop.

  So A6's settled state is only about 5–10% of threshold above the point where the network stops keeping itself going.
- **Halving the target moves the settled state to the other side of the edge.** With A6 target 0.2 instead of 0.4:
  - the network settles at about 48 firings per bin, exactly on target (rate ÷ target 1.00);
  - m_direct is 0.956;
  - **none of its 5 tails holds:** 3 fade slowly (quiet after 159–405 bins) and 2 die within 22 bins.

  The target picks where the settled state sits relative to the edge.
- **Still no two stable states, anywhere:**
  - **Target-0.2 run:** in the frozen test at its own thresholds, both starts reach the same activity at all 5 stops.
  - **Four B2 variants:** the same at all of their stops.
  - **The 28 Oct thresholds with B2 alone:** every rhythm start died within 1–2 bins, the same as with B1 + B2.
  - **The half / double sweeps:** none found two states at any G.
- **The hum is not one small group repeating; it is the whole network, almost evenly.**
  - The share you asked for is 100% everywhere, but that tells nothing: every point fires at least once in any 100-bin window.
  - A closer look: the 25% of points that fired most before the stop produce only 25–26% of the tail's firing, about what no preference at all would give.
- **Half / double of B2's two numbers (OQ-88):**
  - **Weaker tiring** (use 0.25, or recovery 1.5): settles faster and steadier, and every tail holds strongly.
  - **Stronger tiring** (use 1.0, or recovery 6): settles slowly (65,000–90,000 bins against about 25,000), the rate falls below target (0.95 and 0.88), and some tails fade slowly instead of holding.
  - None of the four brought back the 28 Oct swing.
- **Checks:** the 28 Oct control and all 5 of the 29 Oct tails reproduced exactly. The replays of the 29 Oct run were bitwise at stops 2–5.
- **Limits:**
  - one seed, 2,000 points, G = 2.0;
  - one run per setting;
  - the collapse time at a given ladder step is erratic. It is not always later for a smaller raise (see §2), so "5–10%" is a rough figure, not a measured edge.

## Terms

- **A6:** each point slowly moves its own threshold so that its firing rate approaches a target.
- **B2, tired threads:**
  - each thread carries a resource that a firing uses up, and a strike is scaled by it;
  - **use fraction** is how much one firing uses;
  - **recovery** is how many rest periods it takes to come back.
- **Stop:** one of 5 saved moments in the second half of a long run (bins 100,770, 117,565, 134,360, 151,155, 167,950).
- **Tail:** after the pokes stop, 2,000 bins. The Stage 1 classes:
  - **dies:** network-quiet within 40 bins;
  - **slow fade:** network-quiet later, within 2,000 bins;
  - **holds:** never network-quiet.

  Network-quiet means at most 1% of points fire in a 10-bin stretch.
- **Ladder:** a tail with A6 frozen (thresholds fixed) after every threshold is multiplied by a factor.
- **Frozen test:** fix the thresholds, keep the pokes on, start once from silence and once from rhythm, and run 5,000 bins. Two stable states would mean each start stays where it began.
- **m_direct:** firings caused per firing: 1 − poked firings ÷ all firings.
- **θ/G:** threshold ÷ strike strength.
- **Rank correlation (r):** +1 means the same points are the busiest in both windows; 0 means no relation.

## 1. Checks

- **28 Oct control** (G = 1.25, stop 4, rhythm start, B1 / B2 off): matched 28 Oct in every field.
- **The 5 tails of the 29 Oct B2 run, re-run:** class, onset and firing count matched exactly. All hold, at 89–95 firings per bin.
- **Replays of the 29 Oct B2 run** (from stop k to stop k+1): bitwise at stops 2–5. They supply the firing record before stops 2–5. Stop 1 has none.

## 2. How far above the edge? The threshold ladder (OQ-89 option 1)

29 Oct B2 run, A6 frozen, pokes off, 2,000-bin tails from each stop. Each cell gives the class, the bin where the network first went quiet, and the mean firings per bin over the tail.

| factor | stop 1 | stop 2 | stop 3 | stop 4 | stop 5 |
|---|---|---|---|---|---|
| ×1.0 | holds, 91 | holds, 92 | holds, 92 | holds, 92 | holds, 94 |
| ×1.05 | holds, 81 | fade at 791, 32 | holds, 82 | fade at 318, 12 | fade at 758, 31 |
| ×1.1 | fade at 837, 29 | fade at 1,677, 60 | fade at 378, 13 | fade at 902, 32 | fade at 1,217, 44 |
| ×1.2 | dies at 4 | dies at 9 | dies at 3 | dies at 5 | fade at 376, 11 |
| ×1.4 | dies at 1 | dies at 2 | dies at 0 | dies at 1 | dies at 2 |

- **The first factor that stops holding** is ×1.05 at stops 2, 4 and 5, and ×1.1 at stops 1 and 3. No stop needed the ×2.0 or ×2.8 extension.
- **The "slow fades" are delayed collapses, not gradual declines.** The activity stays near its level (70–80 per bin) for hundreds of bins, then drops to zero within a short stretch. Stop 2 at ×1.1, by tail quarter: 72, 71, 71, 25.
- **Erratic timing.** At stops 2, 4 and 5, ×1.1 lasted longer than ×1.05. So the collapse time depends on the exact state, not only on the size of the raise. One tail per cell does not measure a sharp edge.
- **A cross-check with the target-0.2 run.** Mean θ/G was 0.363 at the end of the 29 Oct B2 run. At ×1.2 that becomes 0.436, close to where the target-0.2 run settled (0.440). There the ×1.2 ladder mostly dies, and the target-0.2 run's tails do not hold. The two results agree.

## 3. Target 0.2 (OQ-89 option 3)

A6 at real speed, 167,950 bins. Settled half, with the 29 Oct B2 run (target 0.4) for comparison:

| | target 0.4 (29 Oct) | target 0.2 |
|---|---|---|
| firings per bin, mean | 94 | 48 |
| network rate ÷ target | 0.99 | 1.00 |
| m_direct | 0.981 | 0.956 |
| 100-bin means: spread (CV) | — | 11% |
| 100-bin means, lowest – highest | 83 – 102 | 32 – 59 |
| 1,000-bin means: spread (CV) | 1.5% | 4.6% |
| mean θ/G at the end | 0.363 | 0.440 |
| points at the floor (ever) | 0 | 0 |
| per-point rate ÷ target, 5% / median / 95% | 0.89 / 1.00 / 1.14 | 0.88 / 1.09 / 1.27 |
| points within 10% of target | 83% | 47% |

Notes:
- At about 48 per bin, the activity sits on the 40-per-bin "rhythm" line. So the "in rhythm" share (about 50%) only flickers and means little here, as expected. Rhythm labels are not used below.
- The thresholds had settled by the end: θ/G moved by under 0.3% in the last 10,000 bins.

**Tails, with A6 on:**

| stop | class | quiet at bin | mean per bin, first quarter |
|---|---|---|---|
| 1 | slow fade | 159 | 20 |
| 2 | dies | 22 | 4 |
| 3 | slow fade | 214 | 20 |
| 4 | slow fade | 405 | 44 |
| 5 | dies | 5 | 0.5 |

**Frozen test at its own 5 stops:**
- silent and rhythm starts both end at 47–50 firings per bin;
- a silent start reaches that level within 9–10 bins;
- no two stable states.

## 4. The group question (OQ-89, added)

**As asked:** the share of tail firing from points that also fired in the last 100 driven bins.
- It is 100% at every stop of every run (99.7–100% for target 0.2).
- **This does not answer the question.** Every point fires at least once in any 100-bin driven window: about 5 times at target 0.4, and about 2 at 0.2. "Recent" points are therefore all points. The driven reference, two back-to-back driven windows, is also 100%.

**A closer look**, from the same saved counts (`stage2a_b2_2026_10_30_groups.py`). The question becomes: do the points that fired *more* before the stop also fire more in the tail?

| | 29 Oct B2, tails with A6 on (stops 2–5) | ladder ×1.0 (stops 2–5) | 4 variants and target 0.2 (5 stops each) |
|---|---|---|---|
| tail share from the 25% busiest before the stop | 25–26% | 25–26% | 22–28% (one dying tail with 551 firings: 85%) |
| r, driven 100 bins vs the next 100 driven bins | −0.08 to 0.04 | same | −0.45 to 0.16 |
| r, the 200 driven bins vs the tail's first 500 | 0.01–0.35 | 0.09–0.27 | −0.22 to 0.57 |
| r, the tail's first 500 bins vs its last 500 | 0.40–0.60 | 0.47–0.52 | 0.07–0.78 |

In plain words:
- **No small group carries the hum.** The points busiest just before the stop carry only their even share of the tail.
- **Every point fires at nearly the same rate.** A6 pulls each point toward the same target. In any 100-bin window each point fires only a handful of times, and which ones fire a little more is mostly chance.
- **Over longer stretches, some points are reliably a bit busier.** Within a tail, the early and late 500 bins agree moderately (r about 0.5). This is a mild ordering, not a separate group.
- **Strongest with the strongest tiring.** The agreement between driven and tail is clearest with recovery 6 (r 0.29–0.57).

## 5. Half / double of B2's numbers (OQ-88)

### 5.1 A6 at real speed, target 0.4

Settled half:

| | base (29 Oct) | use 0.25 | use 1.0 | recovery 1.5 | recovery 6 |
|---|---|---|---|---|---|
| firings per bin, mean | 94 | 95 | 91 | 95 | 84 |
| 1,000-bin means: spread (CV) | 1.5% | 0.6% | 3.3% | 0.9% | 5.7% |
| 100-bin means, lowest – highest | 83 – 102 | 87 – 101 | 76 – 101 | 85 – 103 | 66 – 97 |
| network rate ÷ target | 0.99 | 1.00 | 0.95 | 1.00 | 0.88 |
| m_direct | 0.981 | 0.981 | 0.980 | 0.981 | 0.978 |
| first 5,000-bin block ≥ 90% in rhythm | bin 25,000 | 10,000 | 65,000 | 0 | 90,000 |
| mean θ/G at the end | 0.363 | 0.422 | 0.318 | 0.454 | 0.259 |
| points at the floor (ever) | 0 | 0 | 0 | 0 | 0 |
| per-point rate ÷ target, 5% / median / 95% | 0.89 / 1.00 / 1.14 | 0.84 / 0.97 / 1.15 | 0.88 / 0.92 / 1.07 | 0.87 / 0.99 / 1.14 | 0.87 / 0.97 / 1.14 |
| points within 10% of target | 83% | 68% | 69% | 79% | 77% |
| tails (5 stops) | 5 hold | 5 hold | 2 hold, 3 fade (quiet at 615, 1,506, 1,590) | 5 hold | 4 hold, 1 fade (quiet at 1,467) |
| frozen test, two stable states | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |

Notes:
- **Stronger tiring holds the network back more, so A6 lowers thresholds further** (θ/G 0.26–0.32) and settles more slowly. It still ends below target, and the level wanders more.
- **Weaker tiring settles fastest** and keeps every tail holding.
- **A dip that recovered.** The one fading tail with recovery 6 went quiet for a moment at bin 1,467, then came back: its last quarter averaged 84 per bin. By the rule, any quiet stretch means "not holds".
- **The frozen tests show no hysteresis.** At every stop of every variant, the silent and rhythm starts ended at the same activity, within about 3 firings per bin.

### 5.2 The 28 Oct thresholds with B2 alone (30 frozen tests)

| | 28 Oct (A6 shaped, no B1 / B2) | B1 + B2 (29 Oct) | B2 alone (tonight) |
|---|---|---|---|
| rhythm start stays in rhythm | 14 of 15 | 0 of 15 | **0 of 15** (each gone within 1–2 bins) |
| silent start stays silent | 12 of 15 | 15 of 15 | **15 of 15** |
| both states held | 11 of 15 | 0 of 15 | **0 of 15** |
| mean firings per bin | about 3 silent, 290–345 in rhythm | 2.3–2.9 | 2.4–3.7 |

B2 alone removes the 28 Oct two-state behaviour as completely as B1 + B2 did.

### 5.3 Part 1 style sweeps (A6 off, coarse G grid plus one refinement)

| | two stable states at any G | G where the tail first holds (both starts) | slow-fade G | m_direct at the first G that holds |
|---|---|---|---|---|
| base B2 (29 Oct Part 1) | none | 2.375 | 1.875–2.25 | 0.968 |
| use 0.25 | none | 2.125 | 1.875 | 0.966 |
| use 1.0 | none | 2.625 | 2.0–2.5 | 0.968 |
| recovery 1.5 | none | 2.0 | 1.875 | 0.964 |
| recovery 6 | none | 3.25 | 2.375–3.0 | 0.972 |

Notes:
- Stronger tiring moves the edge to higher G and widens the slow-fade range, from one value (weaker tiring) to five or six (stronger).
- The two starts often disagree at one or two G values near the edge: one holds while the other fades or dies. This was also seen in Part 1. It is a tail-class difference near the edge, not two stable states (both starts end at the same driven activity).

## 6. What this does and does not say

- **Does say** (one seed, 2,000 points, G = 2.0, dev only):
  - with B2 alone, A6 settles without the swing, at all four half / double settings;
  - no two stable states were found anywhere;
  - at target 0.4 the settled state keeps itself going, but only about 5–10% of threshold above the edge;
  - at target 0.2 it settles below the edge (slow fade or dies);
  - the hum is spread over the whole network.
- **Does not say:**
  - whether "settles just above the edge" or "settles just below it" is what Stage 2 wants. That is the rule-book question (OQ-79), now sharper.
  - Nothing here is reportable, and no number is locked.

## 7. Open questions raised

`OPEN_QUESTIONS.md` §8b:
- **OQ-91:** which B2 numbers go forward;
- **OQ-92:** the target sets which side of the edge A6 settles on;
- **OQ-93:** the group question answered, and whether to go further.
