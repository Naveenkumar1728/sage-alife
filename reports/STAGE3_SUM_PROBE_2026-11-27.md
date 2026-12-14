> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 plain-sum smell probe (27 Nov 2026)

**Dev only, never counts.** The plain-sum activation rule (act_mode 1), the ports and a2 local
calming are dev switches, not on the whitelist. Nothing is locked. Data:
`reports/stage3_sum_probe_2026-11-27/` (summary.json, figure). Runs:
`sage-s3dev12/runs/stage3_sum_probe`, from a pinned copy at commit 01099a4. It was stopped once
for a power cut and resumed under the same code; finished jobs were kept and the unfinished
round re-ran from its start.

## In plain words

- **Without calming, the plain sum behaves just like the built rule.** The lean is strong at the
  nose, tiny at 1 hop (+0.011), and gone after that. Moves toward food are at chance.
- **With a2 calming, the lean now reaches 4 hops out** (built rule: it did not pass the nose).
  At smell 1× the lean is +0.42 at 1 hop, +0.34 at 2, +0.17 at 3 and +0.12 at 4. It is positive
  on all 3 layouts at every hop up to 4. **But it does not reach the muscle** (about 0), and the
  moves do not go toward food.
- **The catch: with a2, the summed network goes almost silent.**
  - Calming shuts the hum down at once: all 10 baseline windows are silent on every layout.
  - The firing rate is about 0.08 per point per time unit, against the target of 0.45.
  - 38–44 of 76 windows are silent.
  - So the far-reaching lean is the smell's own wave spreading out from the nose into a quiet
    network. It is not a lean riding on a busy hum.
- **The hum check (no input at all, 50 windows):** the hum died on layouts 101 and 102 (28 and
  15 silent windows; 101's longest silent stretch is 2,775 bins), and stayed alive on 103
  (0.92–1.01× the target throughout).
- **By the rule declared before the run, the lean "reaches further"** than with the built rule,
  so B0 and B3 come next. That part is estimated at over 4 h, so I am asking first (below).

## What was run (declared before running)

- **Start:** each layout's plain-sum edge-run end state. The edge run was replayed exactly: the
  per-window record matched the saved one bit for bit on all 3 layouts.
- **Settle check** (the quiet probe's rule; at least 50 windows here, at most 400): every layout
  settled, but layout 103 swung on its way there.

  | layout | settled after | chunks (rate / target, threshold change, silent windows) |
  |---|---|---|
  | 101 | 50 windows | 0.99, +0.2%, 0 |
  | 102 | 150 | 0.90, −0.7%, 4 → 1.04, +0.5%, 0 → 1.00, +0.3%, 0 |
  | 103 | 350 | 0.65, −4.0%, 17 → 1.20, +2.8% → 1.07 → 0.91, −0.7%, 5 → 1.05 → 1.03 → 0.96, −0.4%, 4 |

- **Hum check:** 50 windows from the settled state, with no world pokes at all (no-food world,
  energy held).
- **Probes:** the quiet probe's clamped world (76 windows: 10 baseline, then 6 food episodes),
  ports apart, a2 on and off, smell 1× and 5×, each run from the settled state. a2's reach
  records are the quiet probe's (they depend on the layout only).
- **"Reaches further":** a condition's reach is the furthest hop (from 1 hop out to the muscle)
  whose pooled lean is > 0 with z ≥ 3 and positive on all 3 layouts. The sum reaches further if
  that hop lies beyond the built rule's in any of the 4 conditions (built rule = quiet probe at
  0.45).

## Results (pooled over 3 layouts; z in brackets; built rule from the quiet probe at 0.45)

| | nose | 1 hop | 2 hops | 3 hops | 4 hops | 5+ hops | muscle | toward / tie | reach (sum / built) |
|---|---|---|---|---|---|---|---|---|---|
| none ×1, sum | +0.377 | +0.011 (3.2) | +0.000 | −0.002 | −0.002 | −0.002 | −0.001 | .50 / .03 | 1 hop / 1 hop |
| none ×1, built | +0.334 | +0.011 | +0.003 | −0.000 | +0.000 | −0.001 | +0.003 | .51 | |
| none ×5, sum | +0.576 | −0.015 | −0.003 | +0.003 | −0.002 | +0.017 | −0.001 | .50 / .06 | none / none |
| none ×5, built | +0.534 | −0.012 | −0.001 | +0.000 | −0.000 | −0.001 | +0.000 | .49 | |
| **a2 ×1, sum** | +0.842 | **+0.422 (14)** | **+0.337 (12)** | **+0.166 (7)** | **+0.117 (5)** | +0.065 (2.2) | −0.003 | .29 / .36 | **4 hops** / none |
| a2 ×1, built | +0.481 | −0.023 | +0.003 | +0.003 | +0.001 | −0.000 | −0.001 | .48 | |
| **a2 ×5, sum** | +0.937 | **+0.197 (7.5)** | **+0.210 (9.4)** | **+0.151 (8.1)** | **+0.140 (5.2)** | −0.004 | −0.025 | .24 / .49 | **4 hops** / none |
| a2 ×5, built | +0.663 | −0.110 | −0.007 | −0.000 | +0.000 | −0.000 | +0.001 | .47 | |

- **Per layout, a2 ×1:** 1 hop +0.63 / +0.40 / +0.23; 4 hops +0.08 / +0.18 / +0.09; muscle
  −0.03 / −0.00 / +0.02.
- **Per layout, a2 ×5:** 3 hops +0.21 / +0.01 / +0.23; 4 hops +0.20 / +0.02 / +0.20 (layout 102
  is weak).
- **Moves with a2:**
  - Many windows are ties, because the muscles are mostly silent: 36% ties at 1× and 49% at 5×.
  - Of the moves that are not ties, about 45–47% go toward the food. That is chance.

**Firing:**

| | rate per point per time unit | resting | silent windows (of 76) | empty bins | muscle firings per point per window |
|---|---|---|---|---|---|
| none, sum | 0.449 | 0.27 | 0 (1× ), 1 (5×) | 0.1–0.4% | 11.4 |
| a2 ×1, sum | 0.088 | 0.05 | 38 | 29% | 2.5 |
| a2 ×5, sum | 0.075 | 0.04 | 44 | 29% | 2.1 |
| a2, built (26 Nov) | 0.323 | 0.19 | – | – | – |

**When it is silent, with a2 (layouts 101 / 102 / 103):**
- All 10 baseline windows are silent on every layout.
- In food windows the network fires at only 0.15–0.27× the target, and many food windows are
  silent too (×1: 35 / 24 / 16).
- Between episodes it is at 0.03–0.09×.
- The rate comes back part of the way (0.4–0.6×) from about window 48. A reading: A6 is lowering
  the thresholds.

## Readings (written after seeing the data)

- **Summing lets a lean spread when the background is quiet.**
  - In a quiet network, a point is no longer busy or resting most of the time.
  - Several waves arriving at once from the food side can then add up and cross a threshold.
  - So the smell's own wave goes on spreading, hop after hop.
  - With a busy hum (no calming), the same rule passes nothing beyond 1 hop, as before.
  - This matches the 26 Nov hypothesis (the hum is too busy). It is not a test of it.
- **It stops before the muscle.** The lean fades with each hop: 1 hop 0.42 → 4 hops 0.12 →
  5+ hops about 0.07 → muscle 0. The muscle points are 2–7 hops from the nose (by thread
  count), so some are as close as points that do lean. A reading, untested: the muscle points sit
  on the far side of the output regions, and the waves that reach them carry no side. Distance
  alone does not explain it.
- **a2 plus the sum may be too strong a brake.** The built rule with a2 kept firing at 0.32. The
  sum with a2 falls to about 0.08, and is silent in half the windows. This regime is close to the
  "dies" side of the edge map, so its leans are leans of a nearly dead network.
- **The hum is not self-sustaining on 2 of 3 layouts** once all input stops. This is the edge
  map's steep edge again.

## Caveats

- Clamped world, energy held, 76 windows per run, 3 dev layouts.
- a2 runs start from the calming-off settled state, as in the quiet probe. With a2, the network
  was not re-settled.
- Layout 103's settle swung for 350 windows before it settled.
- The run was stopped once (power cut) and resumed. Finished runs are unaffected; the 3 a2 ×5
  runs re-ran from their start.
- The reach rule, the 0.1× silent mark and the settle rule are dev values, declared before
  running. The readings were written after seeing the data.
- **Parked:** the leaky and signed leaky sums. Signed activation will matter later for
  inhibition: in this substrate, calming is the only signal that crossed a bundle so far.
- Nothing here shows anything about meaning, cognition or consciousness.

## Next: B0 and B3 with their controls (needs your OK: over 4 h)

The rule says to go on. Estimate:
- 12 wired settles at about 6.5 s per window. Each takes 50–400 windows, so about 1–2.9 h in
  rounds of 3.
- 48 probes of about 9 min each, so about 2.4 h.
- a2 reach records reused from the 26 Nov bundle probe.

That is about 3.5–5.3 h, or **about 5–8 h with the ×1.5 margin**. That is over 4 h, so I am
asking.
