> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 — learning rule, dev check (19 Nov 2026)

**DEV CHECK. NEVER COUNTS.** Dev layouts 101–103 only, run from the pinned copy `sage-s3dev3`
(commit 1ab366a; top-up at eeb30fe). No counted layout touched. Nothing locked. No rule or
verdict changed. Items marked REPORTED ONLY never change Sage or a verdict. A pass on any of
this would show nothing about meaning, cognition or consciousness.

Figures and numbers: `reports/stage3_learning_dev_2026-11-19/` (fig1–fig3, `summary.json`).
Built from `scripts/stage3_learning_dev_report_2026_11_19.py`.

## Plain words first

* **The rule works mechanically.** Every meal nudges the active threads up by about 2% on
  average. Hunger between meals nudges them back down. The spread between threads grows
  slowly, to about ±6% by the end of a long life. No thread got near a bound (0.5 or 2).
* **It made no visible difference to survival.** With learning on, 3 of 6 lives died; with it
  off, 4 of 6. Mean life was 213 vs 207 windows and there were 25 vs 22 meals. Two pairs per
  layout cannot tell these apart, and the twins swing both ways (fig1).
* **Credit is relative and not spread evenly, but it is not side-specific yet.** Threads on
  short paths from the inputs to the outputs get about 1.5–2× their fair share of meal credit.
  Threads elsewhere get about 0.8×. But paths from the food-side input to the *other* output
  get just as much as paths to the same-side output. The learning-off twins (credit counted,
  never applied) show the same pattern. So for now, credit marks "busy around meals", not
  "the path that turned toward food".
* **Why, most likely:** Sage moves in about 99.5% of windows and splits left/right roughly
  half and half. Nearly every window has a move, so there is little contrast for credit to
  pick out. Too few meals per life (1–8) also keep the changes small.
* **Gradient of control (REPORTED ONLY):** a move strongly decides what Sage smells next
  (about 0.9–1.0 bits above the shuffle null, in every life). That is world physics; it shows
  that actions affect things, not that Sage knows it. The honesty check (next food side, which
  moves cannot affect) is about 0, as it should be. The inner-activity check is mostly at null
  (one off-arm life is above it).

## Setup (as built, §3.30 of `STAGE3_SPEC_DRAFT.md`)

| item | value |
|---|---|
| layouts, pairs | 101, 102, 103; 2 twin pairs each (twins share world seed and start state) |
| life cap | 270 windows (lowered from 300 to keep the run under 2 h) |
| tank | starts and refills to 3 food units; no cap above (open question) |
| resting drain | 0.0299–0.0300 per window (firing 0.0100 + moves 0.0199), measured in a 200-window top-up |
| trace | relative: excess = max(0, strikes − own 30-window average), fades with time constant 5 windows |
| change | strength += 0.1 × signal × trace, clipped to [0.5, 2]; multiplies the strike on top of B2 |
| learning off | same lives, strength fixed at 1; credit still counted for comparison |

Run time: top-up 21 min, then twin lives about 1.5 h (3 workers).

## Results

### Lifetimes and meals (fig1)

| layout | pair | on: life / meals | off: life / meals |
|---|---|---|---|
| 101 | 0 | 166 died / 2 | 270 cap / 6 |
| 101 | 1 | 270 cap / 8 | 201 died / 3 |
| 102 | 0 | 270 cap / 6 | 270 cap / 7 |
| 102 | 1 | 167 died / 2 | 233 died / 4 |
| 103 | 0 | 134 died / 1 | 133 died / 1 |
| 103 | 1 | 270 cap / 6 | 134 died / 1 |
| **all** | | **3 of 6 died; mean 213; 25 meals** | **4 of 6 died; mean 207; 22 meals** |

Moves in 99.4–99.8% of windows in both arms. Left share of moves 0.45–0.52. Food found
before it moved: 0.35–0.43 (on), 0.17–0.41 (off).

### Strength (fig2, learning on)

Each meal gives a jump of about +0.015 to +0.035 in mean strength. The mean then decays
toward 1 as hunger pushes the trace-weighted threads back down. End-of-life spread (sd over
6,000 threads) is 0.01–0.06. At a bound: 0 threads in every life.

### Where meal credit lands (fig3)

Enrichment = credit per thread on a path set ÷ mean credit per thread (1 = even). "Path" =
threads within 3 hops of a shortest input→output path (the 3 was declared before any life
was seen).

| | same-side path | crossed path | elsewhere | top-10% share |
|---|---|---|---|---|
| learning on (6 meal-side sets) | 1.53–2.04 | 1.55–2.15 | 0.71–1.03 | 0.23–0.27 |
| learning off (6 sets) | 1.55–1.81 | 1.46–1.89 | 0.71–0.85 | 0.23–0.26 |

Threads short for one side only (about 128–212 per side) tell the same story: same-only and
crossed-only are within about 0.2 of each other. Credit falls off with hop distance from the
input→output paths (profile in `summary.json`).

### Gradient of control (REPORTED ONLY)

C minus the shuffle mean, in bits, 95% block bootstrap over food episodes:

| check | on (3 layouts) | off (3 layouts) |
|---|---|---|
| (a) smell after a move | 0.93–0.98, p ≤ 0.001 | 0.88–0.97, p ≤ 0.001 |
| (b) next food side (honesty) | −0.003 to 0.000 | −0.007 to 0.000 |
| (c) inner-activity band | −0.016 to 0.003 | −0.016 to 0.033 (101 off: p = 0.002) |

## Shortcuts and caveats

* 2 pairs per layout: far too few for any lifetime claim. Bars and pair counts are for the
  counted run.
* The cap of 270 cuts 7 of 12 lives short, so mean lifetimes are floors.
* The 3-hop path radius and the window counts were set before seeing lives. The cap (300 →
  270) was set for run time only.
* Credit is counted against threads near input→output paths, which also run hotter overall.
  The comparison that matters is same-side vs crossed, and it shows no gap.
* No damage rule is built yet (death is at zero reserve).

## Open choices for the author (none decided here)

1. §3.30 options: trace fade (5 / 3 / 10 windows), rate (0.1 / 0.03 / 0.3), bounds, how
   weakening relates to B2, and whether the strike (not loss α or stiffness) is the property
   that changes.
2. "Its own average": the 30-window running average (as built) / a fixed settled average / the
   A6 rate. Also: rectified trace (only above average, as built) or signed.
3. Is 3 food units also a cap?
4. Damage rate in the bottom 20%, and which points it affects (not built).
5. Side-specific credit looks blocked by Sage moving almost every window. Changing that would
   be a design question, not a tuning step.

Parked for Stage 4, unchanged: the mini-cluster idea (§3.32). Emergent-cluster method:
proposal only (§3.31), not run.
