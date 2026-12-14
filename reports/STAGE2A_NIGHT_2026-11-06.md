# Stage 2a — target 0.45 before the lock (OQ-108, options 2 and 3), night of 6 Nov 2026

**DEV ONLY. Nothing counts; no number locked.** B2 base, A6 target 0.45, G = 2.0, seed 0.
- **Script:** `scripts/stage2a_night_2026_11_06.py` (commit `e5e2a16`). The option-2 verdict was declared in the script before the run.
- **Data:** `reports/stage2a_night_2026-11-06_summary.json`, a copy of `runs/stage2a_night_2026-11-06/summary.json`. Every tail saved its firings.

## In plain words

- **Both exact-match checks passed:** at 2,000 points (5 Nov tail) and at 5,000 points (2 Nov tail).
- **Option 2 (2,000 points): every one of the 240 new tails held.** Target 0.45 has now held 439 of 440 tails. The only loss is still the screen's slow fade (snapshot 7, start +800, bin 1,120).
- **But the declared verdict is "98% not proven".**
  - Treating every tail as independent, the 95% range for the hold rate is 98.7–99.99% per tail, which would clear 98%.
  - The declared rule also allows for tails from the same snapshot being alike. Across all 440 tails, the low points do differ a little from snapshot to snapshot (p = 0.009). That makes the 440 tails worth about 178 independent ones, and the range becomes 97.5–100%. The lifetime's lower bound is 79,200 bins, against the 98,997 needed.
  - So the shortfall comes entirely from that snapshot-to-snapshot effect, not from tails going out.
- **Option 3 (5,000 points): 49 of 50 tails held.** The run settled at the target and is not saturated.
  - The one loss was a slow fade at bin 285 (stop 5, start +300).
  - Per tail: 98% (95% range 89–99.9%). The 2 Nov target-0.40 run at 5,000 points held 24 of 25 (96%).
  - Target 0.45 holds as well at 5,000 points as at 2,000, as far as 50 tails can show. They cannot tell 0.45 from 0.40 at this size.
- **Nothing is saturated, and the anti-cheat guard passes** at both sizes.
- **Proving 98% under the declared rule needs new snapshots, not more tails from the old ones.** With 10 new snapshots and 30 tails each, it would be proven if at most 2 more tails go out. That would take about 3–3.5 hours. OQ-109.

## Option 2: 2,000 points, 440 tails

| | Screen (200) | New (240) | All (440) |
|---|---|---|---|
| Tails held | 199 | 240 | **439** |
| Low points: how alike within a snapshot (ICC) | −0.017 (test p = 0.73) | 0.046 (p = 0.025) | **0.032 (p = 0.009)** |
| Median low point (points firing in the quietest 10-bin stretch) | 386.5 | | 380 |
| Low points below 50 | 1 | 0 | 1 |

"Low point" here is the trough measure: the fewest distinct points firing in any 10-bin stretch of a tail.

- **Treating tails as independent:**
  - lifetime 879,000 bins (95% range 157,800 – 34.7 million);
  - per-tail hold 99.8% (98.74–99.99%);
  - share held 439/440 (98.74–99.99%, exact).
- **With effective states (the declared rule):**
  - design effect 2.47 (ICC 0.032 × about 46 tails per snapshot), so 178 effective tails;
  - per-tail hold range 97.5–100%;
  - lifetime lower bound 79,200 bins, against 98,997 needed. **Not proven.**
- **Where the snapshot effect comes from:**
  - The screen's 200 tails showed none; the new 240 do (p = 0.025).
  - The new tails' low points do not depend on how long after the snapshot they started (rank correlation −0.01).
  - Old and new tails from the same snapshot agree only loosely. Snapshot 8's medians are 375 (old) and 321 (new); snapshot 4's are 379 and 338.5. So the effect is small and partly noise.
  - The declared rule counts it as measured. Nothing was adjusted after the run.
- **Why more tails on the same snapshots barely help:** with ICC above zero, the effective number of tails levels off near 10 ÷ ICC, about 300, however many tails each snapshot gets.
  - If no more tails went out and the ICC stayed the same, 100 tails per snapshot (1,000 in all) would give a lower bound of 113,800 bins.
  - 10 new snapshots with 30 tails each (740 in all) would give 143,600 with no more losses, 122,000 with one, 106,800 with two, all above 98,997.
- **Saturation and guard:** at most 27% of the ceiling; every held tail has at least 99.95% of points firing in its last 500 bins, and no region is silent.

## Option 3: 5,000 points, target 0.45

**The run** (2 τ_θ = 227,908 bins, 4.1 hours):

| Settled half | Target 0.45 (this run) | Target 0.40 (2 Nov run, same layout) |
|---|---|---|
| Rate ÷ target | 0.995 (within ±5%: yes) | 0.999 |
| Threshold drift per τ_θ | 0.7% (below 5%: yes) | — |
| Firings per bin | 196.6 | 175.4 |
| Share of ceiling | 20% (not saturated) | 18% |
| Bins in rhythm | 98% | — |
| Mean θ/G at the end | 0.405 | 0.419 |
| Points at the threshold floor | 0 | 0 |

**The tails:**

| | Target 0.45 | Target 0.40 (2 Nov) |
|---|---|---|
| Tails held | **49 / 50** | 24 / 25 |
| Went out | 1 slow fade (bin 285) | 1 slow fade |
| Per-tail hold, 95% range | 0.98 (0.894 – 0.999) | 0.96 (0.796 – 0.999) |
| Lifetime, 95% range (bins) | 98,300 (17,600 – 3.9 million) | 48,800 (8,800 – 1.9 million) |
| Median low point | 652.5 (13% of points) | not saved |
| Low points below 125 (2.5% of points) | 1 of 50 | not saved |
| Guard: lowest share of points firing | 99.94% (49 tails) | not saved |
| Busiest held tail, share of ceiling | 20% | — |

- At 5,000 points, network-quiet means at most 50 points firing in 10 bins. A tail that goes quiet within 53 bins counts as "dies"; later than that, as a slow fade.
- 50 tails cannot show 98%. They show that target 0.45 still holds at 5,000 points and settles at its target there.
- **Under the rule book draft's hold rule** (129 tails, pass if at most 7 go out), the chance of passing one condition: 99.5% at 0.45's estimate of 98%; 3% at the low end of its range, 89%. The size of the 5,000-point margin is still open.

## Caveats

- **One seed, one layout.** Nothing carries over to seeds 1–3 without the locked test.
- **The effective-states rule uses low points as a stand-in** for whether a tail goes out, as declared. Going out is too rare at 0.45 to measure how alike tails are directly.
- **The lifetime model assumes a constant risk per bin.**

## Raised

**OQ-109: 98% not proven by the declared rule; what before the lock.** Suggestions are in `OPEN_QUESTIONS.md` §8b.
