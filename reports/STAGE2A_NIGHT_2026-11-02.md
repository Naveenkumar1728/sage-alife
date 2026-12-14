# Stage 2a — the averaged response to a poke, and the 5,000-point check (2 Nov 2026 night)

**DEV ONLY. Non-reportable; nothing here counts. No number is locked.**

- **Decisions:** `STAGE2_SPEC.md` §12 (OQ-94, OQ-95, OQ-96).
- **Script:** `scripts/stage2a_night_2026_11_02.py night`, commit `1a149cd`. The summary was rebuilt on 4 Nov after a fix to the background band (§2.3), from saved data with no new runs.
- **Data:**
  - `reports/stage2a_2026-11-02_summary.json`;
  - the full data is git-ignored.
- **Setup:** B2 alone at its base numbers, B1 off, A6 at its proposed numbers with target 0.40 per point, G = 2.0, seed 0.

## Plain-words summary

- **A poke's extra activity is a quick peak followed by an equal dip; nothing lingers that can be seen.**
  - Each poke that fires gives itself plus about 1.3 more firings within 3 bins.
  - Over the next 16 bins the network fires about that much *less* than without the burst.
  - By bin 20 the net extra is about zero, for 1 poke and for 5.
  - After that, nothing appears in both halves of the bursts. With 200 bursts, any lingering part would have to be smaller than about 4–5 firings per bin to go unseen.
- **Return time,** as asked: when the averaged extra activity is back for good inside the background's spread.

  | | 1 poke | 5 pokes |
  |---|---|---|
  | literal background band | bin 0 | bin 190 |
  | burst-to-burst 95% interval | bin 60 | bin 200 |
  | counting only excursions both halves of the bursts show | never out | bin 10 |

  **The later times come from single chance windows.** Of 30 windows, a few fall outside any 95% band by chance, and the 20-bin ripple makes neighbours move together. None of those late windows appears in both halves.

  **The literal band is wider than the whole response:** about ±5 firings per bin. So a 1- or 5-poke burst is inside it almost from the start.
- **The pattern still diverges (chaos, reported only):**
  - with 5 pokes, all 199 bursts that fired changed which points fire across 99.9–100% of the network, half of it within 26–78 bins (median 44);
  - with 1 poke, 158 bursts fired, and the same happened in 145 of them.

  By the end, the twins were as different as two unrelated moments (0.96–0.97 of that level).
- **The 5,000-point check matches 2,000 points** with the same per-point target 0.40:
  - 24 of 25 tails hold;
  - rate on target;
  - evenly spread, with no silent points and regions within 4%;
  - no points at the floor;
  - settled by about 25,000 bins.
- **Checks:**
  - a branch with no burst equalled the control bitwise at all 5 stops;
  - every burst left every random stream unchanged;
  - the control reproduced the saved run at stops 1–4.
- **A bug, found and fixed while reading the results.** The background band as built was about √2 too narrow, because it compared control stretches against partners resampled from the same set. It is fixed and tested, and the summary was rebuilt from saved data.
- **Limits:**
  - one seed;
  - 200 bursts from 5 moments of one run;
  - the response measured at 2,000 points only.

## Terms

- **Burst:** 1 or 5 extra pokes in one step, at input points drawn from their own generator.
- **Control and branch:** the run carries on from a saved moment (the control). At 40 moments per stop, 100 bins apart, an exact copy branches off with the burst. Both run 300 bins.
- **Extra activity:** the branch's firings minus the control's, per bin, averaged over the 200 bursts.
- **Window:** 10 bins, as in the Stage 1 quiet rule.
- **Background band:** the spread of an average of 200 differences between unrelated moments of the background. This is the literal "background's natural spread".
- **Burst-to-burst interval:** the 95% interval of the mean, from how much the 200 bursts differ from each other.
- **Back for good:** inside the band in every window from then to bin 300.
- **Split halves:** the bursts at even and at odd moments, each with their own controls. Something real should show in both.

## 1. Checks

| | stop 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| a branch with no burst equals the control | yes | yes | yes | yes | yes |
| the control equals the saved run | yes | yes | yes | yes | — (end of run) |

Every burst left every random stream unchanged (checked at the end of each branch).

## 2. The averaged response (OQ-94; 2,000 points, target 0.40)

### 2.1 What a burst does

| | 1 poke | 5 pokes |
|---|---|---|
| bursts blocked (every burst point resting) | 42 of 200 | 1 of 200 |
| extra pokes that fired, mean | 0.79 | 3.81 |
| extra firings, bin 0 | +1.03 (0.93 to 1.14) | +5.09 (4.79 to 5.39) |
| extra firings, bins 1–3 | +0.75 (0.28 to 1.22) | +3.75 (2.73 to 4.76) |
| extra firings, bins 4–19 | −1.71 (−4.11 to +0.70) | **−10.62 (−14.77 to −6.48)** |
| net, bins 0–19 | +0.08 (−2.28 to +2.44) | −1.79 (−5.69 to +2.11) |
| bins 20–39 | +3.5 (−4.2 to +11.2) | +10.6 (−0.5 to +21.7) |

Ranges are 95% intervals over the 200 bursts.

- **Per poke that fired, both sizes agree:** about 2.3 firings in bins 0–3 (the poke plus about 1.3 caused), then about −2.2 to −2.8 in bins 4–19. The network gives back what the burst added.
- **For 1 poke, the dip is not separable from zero** with 200 bursts.
- **The dip is what the substrate's rules lead one to expect.** Points that fired extra are resting, and the threads they used are tired (B2). This is a reading, not a measurement.

### 2.2 When it is back

| | 1 poke | 5 pokes |
|---|---|---|
| back for good inside the background band, from bin | 0 | 190 |
| windows outside the background band | none | 180 |
| back for good inside the burst-to-burst interval, from bin | 60 | 200 |
| windows outside the burst-to-burst interval | 40, 50 | 0, 10, 60, 120, 130, 180, 190 |
| windows outside in **both** halves, same side | none | 0 (up) |
| correlation of the two halves' window means, from bin 40 | 0.12 | 0.09 |
| smallest detectable extra per bin after bin 40 (95% half-width) | about 4.1 | about 4.6 |

In plain words:
- the first window after a 5-poke burst is outside by every measure, and the second (the dip) is outside the burst-to-burst interval;
- everything later fails to repeat between the halves (correlation about 0.1), so it is noise from the background's own ripple.

### 2.3 The background band, and its fix

**As built,** each control stretch was compared with a partner resampled from the same 200 stretches. That cancels part of the spread, and the band came out about √2 too narrow (about ±3.5 instead of about ±5 per bin).

It showed up because the 5-poke average swung outside the band late in the follow-up, in step with the control's own leftover ripple: correlation 0.72 with the negated control profile.

**Fixed (4 Nov):** the spread of one background-only difference comes from 20,000 random pairs of different stretches, and the band for an average of 200 is that spread × t ÷ √200. A new test checks it against simulated averages of truly independent differences. The summary was rebuilt. The burst-to-burst interval was never affected.

**What the fixed band means:**
- it assumes each twin pair is already as different as two unrelated moments, which is true only after about 50 bins, so it is wide early on;
- that is why a 1- or 5-poke response is inside it almost at once.

### 2.4 Pattern divergence (chaos; reported, not judged)

| | 1 poke (158 that fired) | 5 pokes (199 that fired) |
|---|---|---|
| share of points reached, mean | 99.4% | 100% |
| bursts reaching every point | 145 | 187 |
| bin by which half the points were reached, median (range) | 54 (27–134) | 44 (26–78) |
| last 50 bins, points firing differently ÷ decorrelated level | 0.96 | 0.97 |

## 3. The 5,000-point check (OQ-96; seed 0, same per-point target 0.40)

| | 5,000 points | 2,000 points (29 / 30 Oct) |
|---|---|---|
| bins (2 τ_θ) | 227,908 | 167,950 |
| run time | 4.0 h | about 1.9 h |
| firings per bin, settled | 175 | 94 |
| firings per point per time unit ÷ target | 1.00 | 0.99 |
| m_direct | 0.992 | 0.981 |
| first 5,000-bin block ≥ 90% in rhythm | bin 25,000 | bin 25,000 |
| mean θ/G at the end | 0.419 | 0.363 |
| thresholds over the last 10,000 bins | flat | flat |
| points at the floor (ever) | 0 | 0 |
| points within 10% of target | 81% | 83% |
| tails that hold (of 25) | **24** (1 slow fade, at stop 4 +100) | **24** (1 slow fade) |
| fraction of ceiling | 17–18% | 23–24% |
| per-point CV (random-firing CV) | 0.05–0.08 (0.12) | 0.05–0.09 (0.10) |
| share from the busiest 10% | 11% | 11–12% |
| silent points | 0 | 0 |
| region rates, max ÷ min | 1.02–1.04 | 1.02–1.05 |

Notes:
- **The per-point target carries over.** Each point fires at the target; the background holds and is evenly spread.
- **m_direct rises with size** (0.981 → 0.992): with more points at the same per-point rate and the same pokes, pokes are a smaller share of all firing.
- **The fraction of ceiling is lower at 5,000 only because the bins are shorter** (0.088 against 0.119 time units). Per time unit the rate is the same.

## 4. What this does and does not say

- **Does say** (one seed, dev only):
  - at 2,000 points a poke's extra activity is a 3-bin peak and a 16-bin dip, net zero by bin 20;
  - no lingering response larger than about 4–5 firings per bin exists after bin 40;
  - the per-point target gives the same kind of background at 5,000 points as at 2,000;
  - the network stays chaotic.
- **Does not say:**
  - that the response lingers at all, as the design direction asks;
  - anything about 10,000 points or other seeds;
  - which band and which return time the rule book should use (OQ-97, OQ-98).

## 5. Open questions raised

`OPEN_QUESTIONS.md` §8b:
- **OQ-97:** the measured response does not linger;
- **OQ-98:** which band, and how to guard against chance windows.

The rule book draft (`STAGE2A_RULEBOOK_DRAFT.md`) has been updated with these results and with the measured 5,000-point cost.
