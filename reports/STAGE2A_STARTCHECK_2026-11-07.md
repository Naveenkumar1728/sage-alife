# Stage 2a — the start check (7 Nov 2026)

**DEV ONLY. Nothing here counts; no number is locked or changed.** 2,000 points, seed 0, B2 + A6 at target 0.45, runs of 2 τ_θ.
- Script: `scripts/stage2a_startcheck_2026_11_07.py`, at commit `67f98a7`.
- Raw summary: `reports/stage2a_startcheck_2026-11-07_summary.json`.
- Decision: `STAGE2_SPEC.md` §21.

## In plain words

- **Every tail held:** 25 of 25 at G 1.00 and 25 of 25 at G 1.45. None is saturated (26–27% of the ceiling). The guard passes: at least 99.85% of points fire at every tail's end.
- **But neither lower start settles within 2 τ_θ**, so the planned settling rule (P1a) fails for both:

  | Start | Settled-half rate (rule: within ±5% of target) | Threshold drift (rule: under 5% per τ_θ) | Settles? |
  |---|---|---|---|
  | G 1.00 | 0.85 | 17% per τ_θ | no |
  | G 1.45 | 0.94 | 6.8% per τ_θ | no |
  | G 2.00 (the 5 Nov run) | 0.975 | 2.9% per τ_θ | yes |

- **Why: the low starts begin late.**
  - At G 1.00 the network barely fires for about half a τ_θ. Only 2–5% of the target rate comes from the pokes, until A6 has lowered the thresholds enough.
  - G 1.45 lights up after about 0.2 τ_θ; G 2.0 at once.
- **They head to the same place.** All three approach the same thresholds (mean θ/G 0.348, 0.347 and 0.346), at the same speed (about 0.38 τ_θ). The lower starts are simply about 0.7 τ_θ (G 1.00) and 0.3 τ_θ (G 1.45) behind.
- **The "same state" preview (P3c, limit 126 points of 2,000) is over the limit for every pair:**
  - G 1.00 vs 1.45: 138 points flagged (same snapshot times);
  - G 1.00 vs 2.00: 1,606;
  - G 1.45 vs 2.00: 192.

  The flagged differences follow the delay, not a second state. At 2 τ_θ the late starts are still on their way in.
- **P4 fails at G 1.00:** 81 points (4%) touched the floor during the long quiet start; the planned bound is under 1%. At G 1.45 no point did.
- **At 5,000 points, G 2.0 settles comfortably in 2 τ_θ** (6 Nov night run: rate 0.995, drift 0.7% per τ_θ).
- **Fitted on this one layout,** the settling rule should pass by about **3 τ_θ for G 1.00** and **2.25 τ_θ for G 1.45**. That is an extrapolation, not a measurement.
- **So the planned main run (2 τ_θ, starts 1.00 / 1.45 / 2.00) would very probably FAIL on P1a, P3c and P4,** because of the late starts, while the hum itself holds. **OQ-111** asks what to do.

## The numbers

| | G 1.00 | G 1.45 | G 2.00 (5 Nov) |
|---|---|---|---|
| first bin with 1% of points firing | 45,903 | 14,778 | 3 |
| rate reaches 50% of target at | 0.95 τ_θ | 0.54 τ_θ | 0.24 τ_θ |
| first 5,000-bin block within ±5% | bin 150,000 | bin 120,000 | bin 90,000 |
| settled half, 2 τ_θ: rate / drift | 0.847 / 17.3% | 0.942 / 6.8% | 0.975 / 2.9% |
| the same run cut at 1.5 τ_θ | 0.648 / 39% | 0.869 / 15.2% | 0.947 / 6.4% |
| mean θ/G at the end / fitted limit | 0.353 / 0.348 | 0.348 / 0.347 | — / 0.346 |
| points ever at the floor / ceiling | 81 / 0 | 0 / 0 | not recorded |
| tails held | 25 / 25 | 25 / 25 | (98% proven, 6 Nov) |
| busiest held tail, share of the ceiling | 26% | 27% | 27% |
| fitted run length for the settling rule to pass | about 3 τ_θ | about 2.25 τ_θ | 2 τ_θ (measured) |

The exact-match check matched: class, onset and firing count.

## What I need: OQ-111

See `OPEN_QUESTIONS.md` OQ-111.
