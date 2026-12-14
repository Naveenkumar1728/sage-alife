> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 inhibition probe: a1 and a2 (25 Nov 2026)

**Dev only, never counts.** The calming points (B1) are a dev switch, not on the whitelist. The
local reach in a2 is a dev value decided on 25 Nov. Nothing is locked.

## In plain words

- **Calming does sharpen the lean at the input.** The input lean rises from 0.07 to 0.11–0.12 at
  smell 1×, and from 0.20 to 0.29–0.34 at smell 5×.
- **Most of it is still lost in the first hop.** Only 5–17% survives one hop in, as before.
- **a2 (local calming) keeps a small lean alive further in.** At 3 hops in, the lean is clearly
  above zero at both smell levels and on all 3 layouts (z ≈ 4–5). Without calming it is about
  zero at 3 hops. The surviving lean is still tiny: 2–4% of the input lean.
- **The outputs still do not lean clearly.** a2 at 5× gives +0.0034 ± 0.0036 (95%), which is not
  distinguishable from zero.
- **Moves do not follow the food.** a2 moves toward food in 53% of windows at 5× (chance 50%,
  about ±7% at 95%). a1 does about the same as no calming.
- **Item 2:** a2 passes the "alive past two hops" condition, but I **did not run** the
  hand-placed-threads probe. A new geometry needs its own settled start state (1,000 windows,
  about 2 h per layout) and its own reach measurement. That brings it to about 3–3.5 h, or about
  5 h with the ×1.5 margin. This is over the 2 h ask line, so it needs the author's go-ahead
  (options at the end).

## Setup

- **Probe:** the 24 Nov ceiling probe at normal strengths: clamped world, energy held, layouts
  101–103, 76 windows (10 baseline + 6 food episodes), the same start states and world seeds.
  "none" is the ceiling probe's own normal run. Its transplanted copy was checked to equal that run.
- **Calming (B1, `STAGE2_SPEC.md` §7.3 numbers):** 20% of points (418), raise 0.5, one rest
  period, no strike. Calming state starts at rest.
  - **a1:** reach measured by a lone passive strike. Each calming point reaches 12.8 points; the
    longest delay is 602 steps.
  - **a2:** the same reach, kept only where the target is a direct thread neighbour. Each calming
    point reaches 5.3 points, and 7.2% of pairs cross the mirror plane.
- **Run:** 12 runs from a pinned copy (commit 739127e), about 1.3 h on the laptop.

## Lean by hop layer

Bias-free lean, pooled over 3 layouts, with z = lean / SE.

| layer | none ×1 | a1 ×1 | a2 ×1 | none ×5 | a1 ×5 | a2 ×5 |
|---|---|---|---|---|---|---|
| input | +0.070 | +0.122 | +0.109 | +0.196 | +0.344 | +0.293 |
| 1 hop | +0.0106 (z 8) | +0.0155 (9) | +0.0181 (12) | +0.0183 (19) | +0.0165 (8) | +0.0213 (14) |
| 2 hops | +0.0024 (2.3) | +0.0041 (2.9) | +0.0059 (5.5) | +0.0051 (5.2) | +0.0095 (7.8) | +0.0084 (7.3) |
| 3 hops | +0.0009 (0.9) | +0.0013 (1.1) | **+0.0043 (4.1)** | +0.0022 (2.0) | +0.0052 (4.5) | **+0.0052 (4.8)** |
| 4 hops | −0.0006 | +0.0008 | +0.0030 (2.6) | +0.0005 | +0.0045 (3.5) | +0.0035 (2.7) |
| 5+ hops | −0.0021 | +0.0005 | +0.0031 (2.1) | +0.0003 | +0.0051 (2.5) | +0.0043 (2.5) |
| **output** | −0.0020 ± 0.0030 | −0.0002 ± 0.0040 | +0.0016 ± 0.0035 | +0.0009 ± 0.0033 | +0.0015 ± 0.0038 | **+0.0034 ± 0.0036** |
| moves toward food | 0.45 | 0.46 | 0.51 | 0.52 | 0.51 | 0.53 |
| firings per window | 22,600 | 12,900 | 16,300 | 22,900 | 13,200 | 16,700 |
| output decisiveness | 0.015 | 0.026 | 0.023 | 0.016 | 0.026 | 0.025 |

Output figures are ± the 95% interval. Moves toward food have a 95% interval of about ±0.07
(180 food windows). Per-layout values are in `summary.json`. At 3 hops, a2 is positive on every
layout at both smell levels: 0.0064 / 0.0033 / 0.0033 at 1×, and 0.0037 / 0.0036 / 0.0083 at 5×.

## Where the lean is lost

- **Still in the first hop.** At 1 hop, the share of the input lean that is kept is 15% / 13% /
  17% at 1× (none / a1 / a2), and 9% / 5% / 7% at 5×.
- **What calming changes is the tail.** With a2, the drop from layer to layer after 2 hops is
  slower. The lean shrinks by about ×0.7 per hop, instead of falling to zero by 3 hops.
- **The output lean grows with smell under a2,** from +0.0016 to +0.0034. This matches the 25 Nov
  pass sign in direction, but it is not "clearly above ±0.003": the 95% interval still includes
  zero.
- **a1 helps only at 5×.** a1 also halves the firing and flattens the hum (decisiveness 0.015 to
  0.026), but at 1× its 3-hop lean is about zero.

**The pass sign is not met** for either variant (25 Nov design options: an output lean that grows
from 1× to 5×, clearly above ±0.003, and still visible at 2 or more hops).

## Item 2 decision

- **Condition:** "If a2 keeps the lean alive past two hops." My reading is that the lean at
  3 hops is clearly above zero at both smell levels and on all three layouts. That reading was
  written after seeing the data. Under it, a2 passes. Without calming, it does not (z 0.9 and 2.0;
  at 1× layouts 101/102 are at 0.0004/0.0005).
- **Why not run:** the hand-placed-threads probe adds threads, so the geometry changes. The
  probe's start states (settled lives from 19 Nov) cannot be reused, and a fresh settle is
  1,000 windows. Estimated cost:

  | step | time |
  |---|---|
  | build K = 100 and 300 on 3 layouts | small |
  | 6 settles | about 2 h, 3 at a time |
  | 6 reach measurements | about 0.5 h |
  | 12 probe runs | about 0.7 h |
  | **total** | **about 3–3.5 h (about 5 h with margin)** |

- **Options for the author:**
  1. Run as is, about 5 h with margin, in daytime blocks.
  2. Use K = 300 only: about 2 h, 3 h with margin.
  3. Settle for 400 windows (1 τθ) instead of 1,000, a number chosen after seeing data:
     about 1.5 h.

## Caveats

- Clamped world, energy held, only 76 windows per run. Calming state starts at rest.
- These are dev values, and B1's numbers are from 2a and were never tuned for this.
- The decision reading for item 2 was made after seeing the data.
- The lean measure is bias-free, but the calming runs have their own fixed left/right bias. The
  bias-free lean removes it.
