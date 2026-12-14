# Stage 2a — background and response to a poke, targets 0.25–0.40 (30 Oct 2026, second night)

**DEV ONLY. Non-reportable; nothing here counts. No number is locked.**

- **Decisions:** `STAGE2_SPEC.md` §11 (OQ-92 work; the design direction is recorded but is not yet a rule).
- **Script:** `scripts/stage2a_response_2026_10_30.py night`, commit `f9dd6c7`. The extra-firings analysis, from saved data with no new runs, is `scripts/stage2a_response_2026_10_30_extra.py`.
- **Data:**
  - `reports/stage2a_response_2026-10-30_summary.json` (a copy of the night summary);
  - `reports/stage2a_response_2026-10-30_extra.json`;
  - the full data is git-ignored.
- **Setup:** N0 = 2,000, seed 0, G = 2.0, B2 alone at its base numbers, B1 off, A6 at real speed with its proposed numbers except the target.
  - Targets 0.25, 0.30 and 0.35 had new runs.
  - Target 0.40 is the 29 Oct B2 run.

## Plain-words summary

- **A background that never goes out on its own needs a target of about 0.35–0.40 at 2,000 points.** Of 25 background tails per target (5 stops × 5 start times), the share that holds without pokes:

  | target | 0.25 | 0.30 | 0.35 | 0.40 |
  |---|---|---|---|---|
  | tails that hold | 0 of 25 | 3 of 25 | 18 of 25 | 24 of 25 |

- **The background is low and very evenly spread at every target.**
  - It runs at 14–24% of the ceiling.
  - Points fire *more* evenly than random firing would: per-point CV is 0.05–0.09, against 0.10–0.13 for random firing.
  - No point is silent, and the regions' rates differ by at most 6%.
- **The twin test splits into two answers, and neither is "spread, linger, slowly fade":**
  - **The extra firings fade within about 3 bins, as far as can be seen.** A burst of about 20 extra pokes adds the pokes' own firings plus a few more (about 30–50 in all) over the first 3 bins, then sinks back to zero by bins 3–5. This holds at every target. Beyond about 10 bins nothing can be told either way (see the limits).
  - **The exact pattern of firing never comes back.** In every one of the 55 twin pairs where the burst fired at least one extra poke, the difference reached all 2,000 points, half of them within 16–113 bins (median 48). From then on the twins were as different as two unrelated moments of the same background. The twins never became the same again, at any target and any burst size, even a single poke.

  This is sensitivity to small changes (chaos): a network that keeps itself going amplifies any tiny difference in which points fire. Its overall activity is unaffected.
- **The "dies at bin 0" labels in the summary file are a flaw in my rule, not a fade.** The rule I built for "gone" took the *first* quiet 10-bin stretch, as the Stage 1 tail rule does. A small burst's difference starts below the 20-point limit, so it counted as gone at bin 0 before it had grown. Read "gone for good" (`fully_gone_from_bin`) instead: it never happened for any burst that had an effect. The other 5 pairs had no effect at all: a single poke landed on a resting point, so the twins stayed identical.
- **Checks:** the 29 Oct stop 1 tail and the control twin both reproduced the saved run exactly. In every pair, the burst left every random stream unchanged.
- **Limits:**
  - one seed, 2,000 points;
  - only 5 bursts per cell. Once the twins have drifted apart (after about 50 bins), their activity differs by about ±60 firings per bin just from the background's own ups and downs. Averaged over 5 bursts that is still about ±30 per bin, far larger than any lingering response could be. So whether extra activity lingers beyond about 10 bins is **not measured** tonight.

## Terms

- **A6:** each point slowly moves its own threshold toward a target firing rate.
- **B2:** tired threads. Each firing uses up some of a thread's strength, which recovers over about 3 rest periods.
- **Background tail:** pokes off for 2,000 bins, A6 on. The Stage 1 classes:
  - **dies:** network-quiet within 40 bins;
  - **slow fade (F):** quiet later;
  - **holds (H):** never quiet.

  Network-quiet means at most 1% of points (20) fire in a 10-bin stretch.
- **Twin test:** two exact copies of the network at a stop, both run 2,000 bins with pokes and A6 on. One copy gets an extra burst of 1, 5 or 25 pokes in its first step.
- **Fires differently:** a point's firing count in a bin differs between the twins.
- **Decorrelated level:** how many points fire differently between two unrelated moments of the same background (the control's first and second halves).
- **Ceiling:** the most a point can fire per bin, set by its rest period: 0.197 firings per point per bin.

## 1. Settled background, per target (settled half of each A6 run)

| | 0.25 | 0.30 | 0.35 | 0.40 |
|---|---|---|---|---|
| firings per bin | 59 | 71 | 83 | 94 |
| fraction of ceiling | 14–16% | 17–19% | 20–21% | 23–24% |
| rate ÷ target | 0.99 | 0.99 | 0.99 | 0.99 |
| m_direct | 0.966 | 0.973 | 0.977 | 0.981 |
| 100-bin means, lowest – highest | 43 – 72 | 58 – 82 | 65 – 90 | 83 – 102 |
| 1,000-bin means, spread (CV) | 4.6% | 3.9% | 2.3% | 1.5% |
| mean θ/G at the end | 0.416 | 0.397 | 0.380 | 0.363 |
| first 5,000-bin block ≥ 90% in rhythm | never | 40,000 | 30,000 | 25,000 |
| points within 10% of target | 59% | 80% | 81% | 83% |
| points at the floor (ever) | 0 | 0 | 0 | 0 |

Notes:
- The thresholds had settled in every run, moving under 0.2% in the last 10,000 bins.
- At 0.25 the level (59 per bin) sits near the 40-per-bin "rhythm" line, so the rhythm row means little there.

**Spread**, from the control twin's 2,000 driven bins at each stop (range over the 5 stops):

| | 0.25 | 0.30 | 0.35 | 0.40 |
|---|---|---|---|---|
| per-point CV | 0.045–0.076 | 0.049–0.085 | 0.049–0.078 | 0.047–0.087 |
| per-point CV if firing were random | 0.13 | 0.12 | 0.11 | 0.10 |
| Gini over points | 0.02–0.04 | 0.02–0.05 | 0.03–0.04 | 0.03–0.05 |
| share from the busiest 10% | 11% | 11–12% | 11–12% | 11–12% |
| silent points | 0 | 0 | 0 | 0 |
| region rates, max ÷ min | 1.04–1.06 | 1.03–1.05 | 1.02–1.03 | 1.02–1.05 |

The background is spread almost perfectly evenly. Each point's own A6 holds it near the same rate, so even the random scatter is smaller than chance would give.

## 2. Background tails (5 stops × 5 start times)

Each cell gives the class, the bin where the network first went quiet, and the mean firings per bin over the tail:

| target | stop | +0 | +100 | +200 | +300 | +400 |
|---|---|---|---|---|---|---|
| 0.25 | 1 | F 787 (24) | D 19 | D 24 | F 135 | F 237 |
| | 2 | D 10 | D 1 | D 11 | F 168 | F 139 |
| | 3 | F 940 (29) | F 170 | F 1,371 (44) | F 131 | D 38 |
| | 4 | D 4 | D 22 | F 444 | D 1 | D 11 |
| | 5 | F 138 | F 308 | F 209 | F 138 | F 580 |
| 0.30 | 1 | F 120 | **H** (73) | **H** (71) | F 1,576 | F 60 |
| | 2 | F 410 | F 1,684 | F 370 | F 1,969 | F 61 |
| | 3 | D 4 | D 1 | D 2 | F 722 | D 32 |
| | 4 | F 66 | F 614 | F 668 | F 109 | **H** (74) |
| | 5 | F 1,698 | F 836 | F 678 | F 178 | D 20 |
| 0.35 | 1 | H | H | H | H | H |
| | 2 | H | D 35 | F 1,525 | D 2 | F 646 |
| | 3 | H | H | D 34 | H | H |
| | 4 | H | H | H | H | H |
| | 5 | H | H | D 21 | H | F 63 |
| 0.40 | 1–3, 5 | all H | | | | |
| | 4 | H | H | H | H | F 1,393 |

| | 0.25 | 0.30 | 0.35 | 0.40 |
|---|---|---|---|---|
| dies | 10 | 5 | 4 | 0 |
| slow fade | 15 | 17 | 3 | 1 |
| holds | 0 | 3 | 18 | 24 |

**Starting 100 bins apart changes the outcome.** At 0.30 and 0.35, the same stop can give "holds" and "dies" for starts only 100 bins apart. Whether the network carries on alone depends on the moment, not only on the thresholds.

**A held tail stays at about the driven level.** At 0.40 it runs at about 91–94 per bin; it does not sink to a lower hum.

## 3. The twin test (60 pairs: 4 targets × 5 stops × 3 burst sizes)

### 3.1 Which points fire: the difference spreads everywhere and never goes away

| | all 55 pairs where the burst fired |
|---|---|
| share of points reached | 99.95–100% |
| bin by which half the points were reached | 16–113 (median 48) |
| late difference ÷ decorrelated level (last 500 bins) | 0.88–1.06 |
| pairs where the difference was ever gone for good | **0** |
| pairs with identical state at the end | 0 |

- The 5 pairs without an effect are all single pokes on a resting point. They were blocked, as any poke would be, and those twins stayed bitwise identical.
- **Larger bursts spread somewhat faster.** With 25 pokes, half the points were reached in 16–94 bins; with 1 poke, in 36–113. All end at the decorrelated level.
- **The difference reaches every region** (99.7–100% of each region's points).

### 3.2 How many extra firings: gone within about 3 bins

Mean extra firings per bin (perturbed minus control), over the stops where the burst fired:

| target | burst | extra pokes fired | bin 0 | bin 1 | bin 2 | bin 3 | bin 4 | total, bins 0–2 |
|---|---|---|---|---|---|---|---|---|
| 0.25 | 25 | 20.8 | 26.6 | 9.4 | 7.2 | 1.0 | 0.4 | 43 |
| 0.30 | 25 | 23.0 | 31.0 | 11.2 | 8.4 | 4.8 | 4.2 | 51 |
| 0.35 | 25 | 18.6 | 22.6 | 7.4 | 2.6 | −1.0 | −1.4 | 33 |
| 0.40 | 25 | 17.6 | 22.4 | 5.2 | 2.2 | 1.0 | 0.0 | 30 |
| 0.25 / 0.30 / 0.35 / 0.40 | 5 | 3–5 | 4–6 | 1–4 | 0–4 | 0–2 | | 5–14 |

- **The response lasts about 3 bins.** Each extra poke fires and causes about 0.7–1.2 more firings in the next 2–3 bins (0.6–2.8 for the 5-poke bursts, which rest on fewer firings). After that, the mean extra activity is back near zero.
- **Lingering cannot be judged.** Up to about bin 10 the twins are still nearly alike, so these small numbers can be trusted. Later, the twins have drifted apart, and the mean of 5 bursts swings by about ±30 per bin. A lingering response of a few firings per bin would be invisible.
- **The response lasts longest at 0.30** (about 4 extra per bin at bins 3–4), but that rests on 5 bursts.
- **For comparison,** T_fade (the Stage 1 "dies" limit) is 40 bins. The fast part of the response is gone well before that, at every target. Whether a small, slow part follows is unknown.

## 4. What this does and does not say

- **Does say** (one seed, 2,000 points, dev only):
  - a background that does not go out on its own needs a target of about 0.35–0.40 here;
  - that background is low (a quarter of the ceiling or less) and evenly spread;
  - the network is chaotic: any effective poke changes which points fire everywhere, for good;
  - the *amount* of extra activity from a burst is back near zero within about 3–5 bins.
- **Does not say:**
  - whether a small, lingering response exists: 5 bursts per cell cannot show one after the twins drift apart;
  - anything at other sizes or seeds;
  - which of the two layers, the pattern or the amount, the rule book should use. That is a design decision (OQ-94).

## 5. Open questions raised

`OPEN_QUESTIONS.md` §8b:
- **OQ-94:** which layer defines the response edge, and fixing "gone";
- **OQ-95:** which target gives the background asked for;
- **OQ-96:** the target across sizes.
