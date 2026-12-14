> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 dev checks, 18–19 Nov 2026

**Dev only, never counts.** These runs used dev layouts 101, 102 and 103. Each layout is mirrored and has 2,000 points, with the locked A6 and B2 rules and G = 1.45. Learning was off and there were no background pokes. The runs came from a pinned copy at commit 602cece and took about 3.1 hours on 3 workers. Any number set from these results is "decided after seeing data". Figures are in `reports/stage3_dev_2026-11-18/` (PNG and PDF); the numbers are in `summary.json` there.

## Plain words first

1. **Settling works.** Sage starts nearly silent. Its thresholds fall on their own (A6), from 1.0 to about 0.50. Activity ignites at about 0.5 τ_θ and reaches the target rate by about 1.5 τ_θ. At 2.5 τ_θ all three layouts pass the settling check P1a. So 2.5 τ_θ is enough, at about 1.8 h per layout.
2. **The move rule fires more often by chance than its formula says.** With k = 3, the formula expects 0.27% of no-food windows to move. The runs measured 1.0%, 0.5% and 4.5%. The left and right outputs vary more than independent counts would. A decision is needed (§3.28 item 1).
3. **Smell clearly reaches the input side, but not the outputs.** The food-side input fires more, in proportion to the smell: about 100, 170 and 240 extra firings per window at 3, 2 and 1 steps. The left-minus-right output shows no difference at any smell level (all within about 1 standard error). Without learning, the random wiring does not turn smell into a steer. This was expected, and it means any food-finding in counted lives would have to come from learning.
4. **A Sage that never eats does not drift toward silence.** Its firing stays at the A6 target throughout, even after hunger reaches its cap. Energy falls steadily and goes below the floor with no rule to stop it (§3.28 item 3).
5. **The never-silent signal stops saying "bad" during steady starvation.** It compares each window's energy change with its own recent average, so a steady loss soon reads about 0. It reports changes, not how hungry Sage is (§3.28 item 4).
6. **A learning-off Sage almost never reaches food.** In the chance runs it reached 0 of 20 foods on each layout; during settling it reached 3–5 of about 50. The 19–34% luck rate assumes a walker that moves every window, which does not fit (§3.28 item 2).

## 1. Settling (figure 1)

Each layout ran 2.5 τ_θ (1,000 move windows) from the build, with the world on (food, smell, moves) and energy held at the set-point. The result was saved as `settled.npz` before any life.

| layout | rate / target, last half | mean-θ drift per τ_θ, last half | P1a | ignition (τ_θ) | mean θ at end | meals / foods |
|---|---|---|---|---|---|---|
| 101 | 0.980 | 2.5% | pass | 0.49 | 0.499 | 5 / 51 |
| 102 | 0.977 | 2.8% | pass | 0.53 | 0.499 | 3 / 50 |
| 103 | 0.977 | 2.7% | pass | 0.52 | 0.498 | 4 / 51 |

P1a means: rate within 0.05 of the target, and drift below 5% per τ_θ. The thresholds level off near 0.50, well above the 0.25 floor. Because there are no background pokes, the network sits almost silent until the thresholds have fallen far enough. It ignites in short bursts first (0.2–0.45 τ_θ).

## 2. The move rule's chance rate (figure 2)

These runs used 1 τ_θ (400 windows) from a fresh copy of the settled state, as in a life, but without learning. Only the 200 windows with no food on the track are counted. The rule is |L − R| > k √(L + R).

| layout | k = 2 (formula 4.6%) | k = 3 (formula 0.27%) | k = 4 (formula 0.006%) | Fano of L − R |
|---|---|---|---|---|
| 101 | 6.0% (12) | 1.0% (2) | 0% (0) | 1.29 |
| 102 | 14.5% (29) | 0.5% (1) | 0% (0) | 1.64 |
| 103 | 19.0% (38) | 4.5% (9) | 0.5% (1) | 2.14 |

The numbers in brackets are counts of windows out of 200, so they are small. The Fano factor is the variance of L − R divided by L + R: 1 for independent counts, higher when firing is bursty. The formula therefore underestimates the chance rate by about 2–17 times at k = 3. Output firing is about 3,350–4,190 per window.

## 3. Smell levels (figure 3)

These runs used 0.5 τ_θ (200 windows) from the settled state. Food was held at 3, 2 and 1 steps in turn, sides alternating, and Sage could not move.

- **Input halves:** the food side fires more on every layout and at every level, roughly in proportion to the smell (about 100, 170 and 240 per window). Each step is far outside 2 standard errors.
- **Outputs, toward food minus away:** the largest |z| was 1.03. Nothing registers. The typical |L − R| with no smell is 56–69 per window, against a move threshold of about 3√4,000 ≈ 190.

## 4. A Sage that never eats (figure 4)

These runs used 0.5 τ_θ (200 windows) from the settled state, with no food ever and energy counted from the set-point. The firing cost was a dev value, about 4.49 × 10⁻⁷ per firing, chosen so that the settled rate empties the reserve in 0.25 τ_θ (100 windows).

| layout | energy floor reached (window) | energy at window 200 | rate / target, first 50 → last 50 | lowest rate / target | silent windows |
|---|---|---|---|---|---|
| 101 | 96 | −1.10 | 0.996 → 1.002 | 0.94 | 0 |
| 102 | 91 | −1.18 | 0.996 → 1.005 | 0.90 | 0 |
| 103 | 83 | −1.24 | 0.999 → 1.001 | 0.95 | 0 |

- **No drift toward silence.** About 500 hunger pokes per window go into the body region once hunger is capped. The total firing rate does not change, because A6 keeps it at its target.
- **The signal (recorded only, used by nothing).** It starts at about −0.01, the steady per-window loss, because its average starts at 0. It then rises toward 0 as the average catches up. After a 60-window warm-up, its mean is −0.0002 to −0.0004, and it is negative in only 6–34% of windows. The sharp dips of −0.02 are moves, which cost 0.02 each.

## 5. Re-anchoring watch baseline (figure 5, REPORTED ONLY)

The inner share is inner firing divided by inner plus output firing. Over the last 10 blocks of settling it was 0.76, 0.73 and 0.70; per point it was about 0.50 on every layout. It is flat from about 0.5 τ_θ and does not change when the settled copy starts the chance run. This is the baseline for the "food rarer" comparison. It never changes Sage or a verdict.

## 6. Dev values used (from §3.24; none is decided)

- Set-point 1, floor 0, food +1 all at once, move cost 0.02.
- Hunger up to 20 pokes per time unit, linear from the set-point.
- Signal: ΔE minus its 30-window average.
- Gap of 10 windows between foods; sides in blocks of 10.
- Firing cost as above, for the never-eat run only (elsewhere energy was held).
- Move window 25 time units (213 bins).

## 7. What needs a decision (copied into `STAGE3_SPEC_DRAFT.md` §3.28)

1. The move rule's chance rate (keep k = 3 and report the measured rate / k = 4 / scale by the measured spread).
2. Which luck baseline the pass test uses (a walker at the life's own move rate / learning-off twins / the 19–34% table).
3. What happens when energy reaches the floor.
4. Whether the signal should fade during steady starvation.
5. Where the signal's average starts.

A pass in any later stage shows nothing about meaning, cognition or consciousness.
