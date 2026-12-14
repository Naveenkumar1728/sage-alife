> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 quiet-background probe (26 Nov 2026)

**Dev only, never counts.** The ports, a2 local calming and the lowered A6 targets are dev
switches, not on the whitelist. Nothing is locked. The data is in
`reports/stage3_quiet_probe_2026-11-26/` (summary.json, figure). The runs are in
`sage-s3dev9/runs/stage3_quiet_probe`, made from a pinned copy at commit 8e6d2e8. Stage 1 of 2
is done: 6 settles and 36 probe runs. **The 1,000-window undriven tails are not run yet**, as
agreed ("Stage it").

## In plain words

- **The hypothesis is not supported (a reading).** A quieter background makes the nose lean
  much harder, but the lean still does not pass inward. No target gives a lean at the muscle
  points or the outputs, and moves toward food stay at chance.
- **The background was not near its maximum rate to begin with.**
  - At the locked target 0.45, a point rests about 0.6 time units after each firing, so the most
    it can fire is about 1.7 times per time unit (about 42 per window).
  - The hum runs at 0.45, about a quarter of that. On average, 27% of points are resting at any
    moment. The nose points themselves fire 16–22 times per window, about half their maximum.
- **A lower target does not give a quieter steady hum; it gives bursts with silences between.**
  - At targets 0.25 and 0.15, 4–18% of bins have no firing at all; at 0.45, none do.
  - Within a run, the share of points resting swings from 0 to about 60%.
  - In the settle runs, the rate swung from 0.3 to 1.8 times the target between 50-window
    chunks. 2 of the 6 settles did not settle within 400 windows (both at 0.15).
- **Nose lean rises as the background drops:** at smell 1×, 0.33 → 0.49 → 0.71; at 5×,
  0.53 → 0.76 → 0.95.
- **1 hop in:** without calming, about +0.005 to +0.013 at every target. With a2, it is still
  negative at every target: −0.11 at 0.45 ×5, easing to about −0.015 at 0.15.
- **Muscle points: no lean** at any target. All pooled values are within ±0.007, and none is
  beyond 2 SE.
- **Moves toward food:** at chance among the windows where a move happened. At low targets the
  muscles are often silent, so ties rise to 34–65% of food windows.
- **The noses are now apart:** no thread joins a left nose point to a right one (there were 14
  in the 25 Nov probe).

## Setup

- This is the 25 Nov ports probe, with these changes:
  - **The noses and muscles are placed apart.** Each nose is the 8 points nearest the centroid
    of its own half-region (input_L, input_R). Each muscle is the 8 points nearest the centroid
    of output_L or output_R.
  - **There are three A6 targets:** 0.45 (locked), 0.25 and 0.15.
- **World:** clamped, energy held, layouts 101–103, 76 windows (10 baseline windows, then 6
  food episodes), the same world seeds as before. Smell 1× and 5×, a2 on and off. That makes 3
  layouts × 3 targets × 2 variants × 2 smells = 36 runs.
- **Settle (rule accepted 26 Nov):**
  - Start from the dev start (the top-up snapshot) in the 18 Nov life world, energy held, with
    a new world seed (layout × 1000 + 700). Run in 50-window chunks.
  - It counts as settled when the last chunk's rate is within ±5% of the target and the mean
    threshold moved less than 0.5%. At least 100 windows, at most 400.
  - Target 0.45 uses the dev start itself (it was settled at 0.45).

| settle | 101 | 102 | 103 |
|---|---|---|---|
| target 0.25 | settled, 350 windows | settled, 100 | settled, 150 |
| target 0.15 | **not settled**, 400 | **not settled**, 400 | settled, 250 |

- The two that did not settle swing between 0.27× and 1.65× the target from chunk to chunk.
  Layout 101 ended at 0.27×, in a lull. The probes ran from their last state, labelled "not
  settled".
- **Speed:** 5.6 s per window per worker, with 3 workers. The whole stage took about 2 h 35 min.

## Results (pooled over 3 layouts; ± is 95%)

| | 0.45 none ×1 | 0.45 none ×5 | 0.45 a2 ×1 | 0.45 a2 ×5 |
|---|---|---|---|---|
| firings per window | 22,490 | 22,560 | 16,170 | 16,130 |
| rate per point per time unit | 0.450 | 0.451 | 0.323 | 0.323 |
| fraction of points resting | 0.27 | 0.27 | 0.19 | 0.19 |
| nose | +0.334 | +0.534 | +0.481 | +0.663 |
| 1 hop | +0.011 ± 0.004 | −0.012 ± 0.003 | −0.023 ± 0.007 | **−0.110 ± 0.006** |
| 3 hops | −0.000 ± 0.002 | +0.000 | +0.003 ± 0.002 | −0.000 |
| muscle (16 points) | +0.003 ± 0.005 | +0.000 | −0.001 | +0.001 |
| output regions | +0.001 ± 0.003 | −0.001 | −0.000 | −0.001 |
| moves toward / away / tie | .51 / .43 / .06 | .49 / .47 / .03 | .48 / .47 / .06 | .47 / .46 / .07 |

| | 0.25 none ×1 | 0.25 none ×5 | 0.25 a2 ×1 | 0.25 a2 ×5 |
|---|---|---|---|---|
| firings per window | 14,360 | 13,300 | 10,690 | 8,450 |
| rate per point per time unit | 0.287 | 0.266 | 0.214 | 0.169 |
| fraction of points resting | 0.17 | 0.16 | 0.13 | 0.10 |
| nose | +0.490 | +0.761 | +0.600 | +0.847 |
| 1 hop | +0.005 ± 0.005 | +0.012 ± 0.026 | −0.042 ± 0.010 | −0.077 ± 0.023 |
| 3 hops | +0.001 ± 0.003 | +0.006 ± 0.010 | +0.004 ± 0.003 | +0.020 ± 0.015 |
| muscle (16 points) | +0.003 ± 0.007 | −0.001 ± 0.005 | +0.001 ± 0.008 | −0.001 ± 0.009 |
| output regions | +0.001 ± 0.003 | −0.000 ± 0.004 | −0.002 ± 0.005 | −0.004 ± 0.009 |
| moves toward / away / tie | .48 / .38 / .14 | .39 / .39 / .22 | .44 / .46 / .11 | .33 / .41 / .26 |

| | 0.15 none ×1 | 0.15 none ×5 | 0.15 a2 ×1 | 0.15 a2 ×5 |
|---|---|---|---|---|
| firings per window | 8,610 | 6,860 | 6,230 | 3,490 |
| rate per point per time unit | 0.172 | 0.137 | 0.125 | 0.070 |
| fraction of points resting | 0.10 | 0.08 | 0.07 | 0.04 |
| nose | +0.706 | +0.953 | +0.796 | +0.968 |
| 1 hop | +0.013 ± 0.016 | +0.013 ± 0.017 | −0.017 ± 0.028 | −0.015 ± 0.029 |
| 3 hops | +0.006 ± 0.008 | +0.021 ± 0.013 | +0.018 ± 0.013 | +0.016 ± 0.014 |
| 4 hops | +0.006 ± 0.007 | +0.032 ± 0.011 | +0.012 ± 0.011 | +0.007 ± 0.008 |
| 5+ hops | −0.003 ± 0.011 | −0.025 ± 0.011 | −0.000 ± 0.013 | +0.002 ± 0.028 |
| muscle (16 points) | +0.001 ± 0.007 | +0.000 ± 0.006 | +0.003 ± 0.009 | −0.006 ± 0.007 |
| output regions | +0.001 ± 0.005 | −0.001 ± 0.003 | +0.005 ± 0.012 | −0.002 ± 0.005 |
| moves toward / away / tie | .32 / .34 / .34 | .24 / .22 / .54 | .42 / .40 / .18 | .13 / .22 / .65 |

**How to read the tables.**
- The lean is the bias-free food-side lean (as on 25 Nov). Per-layout values are in
  `summary.json`.
- Moves are counted over 180 food windows. With many ties, chance is about ±10% among the
  decided moves.
- The probe rates are not the targets. The probe world (clamped world, ports, a2) is not the
  settle world. At 0.25 and 0.15 the probe ran a little above target without calming, and below
  it with a2.

**Mid-hop leans at 0.15 ×5 (no calming).** The pooled 3–4 hop leans of +0.02 to +0.03 come
almost entirely from layout 103 (+0.06 and +0.07). The same layout's 5+ hop lean is −0.06. The
other two layouts are near 0. A reading, untested: in a bursty network, a burst that starts on
the food side may shift where the whole network fires, rather than carry a lean along a path.
It reaches neither the muscles nor the outputs.

**Blocking.** Smell pokes per nose firing rise slightly as the background drops: 1.27 → 1.49 →
1.75 at 1×, and 4.7 → 5.3 → 5.9 at 5×. The nose fires less often at low targets (16.4 → 11.9
per point per window at 1×), but a larger share of its firing follows the food side.

## Does the hypothesis hold? (a reading, written after seeing the data)

- **The premise fails.** At the locked target the background is not near the maximum rate: a
  point fires about a quarter as often as it could, and 73% of points are free to fire at any
  moment. Only the nose at 5× is near saturation, as on 25 Nov.
- **Lowering the background does what the hypothesis predicts at the nose.** The nose lean
  roughly doubles.
- **It does not make the lean pass on.** At every target the lean has gone by 1 hop (without
  calming) or turns negative there (with a2), and the muscles never lean.
- **So the barrier seems to be between the nose and its neighbours, not in how busy the
  background is.** One nose firing is one input among many to each neighbour. This is a
  reading, not a test.

## Staged: the undriven tails (not run)

- The hum test is a 1,000-window tail with all pokes off.
- Smell does not matter without pokes, so one tail per layout × target × calming variant is
  enough: 18 tails.
- **Cost at the measured speed:**
  - 18 tails: 1,000 × 5.6 s × 18 / 3 workers = about 9.3 h, or **14 h with the ×1.5 margin**.
  - Without a2 only (9 tails): about 4.7 h, or **7 h with margin**.
  - Stopping a tail as soon as the network is network-quiet (at most 1% of points firing in a
    10-bin stretch) would cut the cost of tails that die. Tails that hold still cost the full
    1,000 windows.
- Both options are over 2 h, so this is the author's call.

## Caveats

- Clamped world, energy held, 76 windows per run, 3 dev layouts.
- 2 of the 6 settles (both at 0.15) did not settle. At low targets the network is bursty, so
  "settled" on a 50-window chunk is fragile.
- The probe rates differ from the targets, because the probe world is not the settle world.
- The resting fraction is sampled at bin ends.
- The "maximum rate" is worked out from the resting fraction and the rate (about 0.6 time units
  of rest per firing). It was not measured directly.
- The port picks (centroids), the targets, the settle rule and a2 are dev values. The readings
  above are written after seeing the data.
- Nothing here shows anything about meaning, cognition or consciousness.
