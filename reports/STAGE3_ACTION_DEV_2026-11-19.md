> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 action-credit dev check (decisions of 19 Nov, second message)

**Development check only. It never counts, and nothing is locked.** Run 23–24 Nov 2026 from the
pinned copy `sage-s3dev4` at commit `94eb513`, on dev layouts 101–103 only.

## 1. Result in plain words

- **Sage with learning lived about 1.3 times longer than its twin without learning, but this is
  not yet established.** The mean life was 229 windows with learning and 174 without. Learning
  won 9 of 12 twin pairs. An exact test gives p = 0.068, so a gap this large could plausibly be
  luck.
- **Sage did not aim at the food any better.** With learning on, 46.3% of moves went toward the
  food. With learning off, 46.1% did. So the extra meals (54 against 30) are not explained by
  better aiming.
- **The same-side credit pattern is not evidence of learning.** Twins with learning off show the
  same pattern, so it comes from how credit is computed.
- **The learned changes are very small.** Thread strengths started at 1 and had a spread of
  about 0.005 at death. No thread came near the limits of 0.5 and 2.

## 2. What ran

24 lives: 3 layouts, 4 twin pairs each, learning on and off, life cap 400 windows. Twins share
layout, start state and world seed. All 24 finished, and 23 died. One learning-on life reached
the cap and is counted as 400, so its gain is a minimum.

Settings as decided on 19 Nov: trace fade 5 windows, change size 0.1, limits 0.5–2, own average
over 30 windows, above-average only, learning changes strike strength, tank cap 3. Built options:
credit by layout reach (halving per hop), damage linear in depth, scaled to 10%.

## 3. Results

| Measure | Learning on | Learning off |
|---|---:|---:|
| Mean life (windows) | 228.9 | 174.1 |
| Lives that died | 11 of 12 | 12 of 12 |
| Meals, total | 54 | 30 |
| Meals per 100 windows | 1.97 | 1.44 |
| Foods found | 38.3% | 28.8% |
| Windows with a move | 99.5% | 99.5% |
| Moves toward food, whole life | 46.3% | 46.1% |
| Moves toward food, first half of life | 50.8% | 49.1% |
| Moves toward food, second half of life | 39.1% | 42.5% |
| Points dead at end, median (range), of 2,000 | 248 (1–358) | 213 (174–362) |
| Food lost to the tank cap | 5.5 | 3.6 |

**How strong the lifetime gain is.**

- On/off ratio 1.31; bootstrap 95% interval 1.02–1.67; mean paired gain 55 windows (3–105).
- Exact two-sided sign-flip test over the 12 pairs: **p = 0.068**. Sign test: p = 0.146.
- The bootstrap interval just clears 1, but percentile bootstraps run narrow with 12 pairs. The
  exact test is the safer reading.
- Mean gain per layout: 109 (layout 101), 32 (102), 24 (103). Learning won 3 of 4 pairs in each.
- Most of the size comes from layout 101. Without it, p = 0.352.
- Without the one pair that reached the cap, the mean gain is 51 windows and p = 0.114.

**Timing.** Twins differ from their first few moves (window 4–18), often before the first meal,
because hunger also changes strengths and the network amplifies tiny differences. So an on/off
pair is not a clean "same life plus learning" comparison. Meals in the first 100 windows were
close (22 on, 19 off).

**Where the credit lands (reported only).** Mean meal credit per thread, divided by the mean
absolute credit:

| Layout | On: same | On: crossed | Off: same | Off: crossed |
|---|---:|---:|---:|---:|
| 101 | 3.65 | −2.09 | 3.63 | −1.86 |
| 102 | 3.24 | −1.93 | 3.77 | −1.63 |
| 103 | 4.22 | −1.13 | 3.98 | −1.56 |

Same-side paths get positive credit and crossed paths get negative credit in **both** conditions.
The rule now separates the two paths, which the first build did not do. Since the off twins show
it too, it does not show that learning changed behaviour.

**Gradient of control (reported only; bits above the shuffle baseline).** C > 0 shows that Sage's
actions affect things, not that Sage knows it.

- Move → next smell: about 0.92–1.00 bits in every layout and condition (p = 0.001). This is the
  world's own rule, so learning is not needed for it.
- Move → next food side: about zero. One of the six cells is nominally above zero (layout 103,
  on, 0.008 bits, p = 0.01), uncorrected for the number of tests.
- Move → inner activity: about zero in all six cells.

**Damage.** Lives that died had lost 9–18% of their points. That is often above the 10% design
scale, because the scale assumes one steady fall at the resting drain. Learning-on lives spend
longer alive and lost slightly more.

## 4. What this check cannot say

- Twelve pairs on three dev layouts is small. The run was sized to reliably show a gain of about
  1.35×, and the observed 1.31× sits just below that.
- The cause of the extra meals is unknown. Moves toward food did not improve. I did not test why,
  and the drop below 50% in the second half of life may be a selection effect (food that is
  missed stays out longer), which I also did not test.
- The sign-flip test was added after seeing the data, because the bootstrap looked too generous.
  It makes the claim weaker, not stronger.
- Dev check shortcuts: start states reused from the 19 Nov learning check, one size (2,000
  points), dev layouts only.
- A pass or a gain here shows nothing about meaning, cognition or consciousness.

## 5. Open choices for the author

Options are set out in `STAGE3_SPEC_DRAFT.md` §3.34, recommended first.

1. **"Fed the winning side":** layout reach (built), activity backtrace, or last hop only.
2. **Reading to confirm:** push *multiplies* the above-average activity (built), rather than
   being added to it.
3. **Damage shape:** linear (built), quadratic or square root. **Scale:** 10% (built), 25% or 50%.

## 6. Files

Figures are in `reports/stage3_action_dev_2026-11-19/`, each as 300 dpi PNG and PDF:
`fig1_lifetimes`, `fig2_toward_food`, `fig3_credit_paths`, `fig4_strength_spread`. All numbers are
in `summary.json` there. Rebuild with:

```
python scripts/stage3_action_dev_report_2026_11_19.py ..\sage-s3dev4\runs\stage3_action_dev
```
