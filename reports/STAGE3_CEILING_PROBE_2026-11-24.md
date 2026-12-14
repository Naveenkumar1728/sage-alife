> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 ceiling probe (24 Nov 2026)

**Development check only. It never counts, the probe is never used in a life, and nothing is
locked.** It ran from the pinned copy `sage-s3dev5` (`be61e9c`) on dev layouts 101–103: 18 runs
in about 45 minutes.

To rebuild: `python scripts/stage3_ceiling_probe_2026_11_24.py report ..\sage-s3dev5\runs\stage3_ceiling_probe`.
Numbers are in `reports/stage3_ceiling_probe_2026-11-24/summary.json`; the figure is
`fig1_lean_by_layer`.

## Setup

- **World:** clamped. The food is fixed at 3, 2, then 1 steps, and Sage cannot move.
- **Sage:** energy held, so no hunger pokes, no damage and no learning.
- **Windows:** 10 windows with no food, then 6 food episodes (60 food windows per run).
- **Strengths:** either *normal* (every thread 1) or *ceiling*. Ceiling is the most the current
  rule could ever reach, set by hand: threads only on short same-side paths at 2, threads only on
  short crossed paths at 0.5, and all others 1. That is 285–314 threads up and about 200 down, of
  6,000.
- **Smell:** 1×, 2× or 5× the decided strength. This is a world setting, changed in the probe only.
- **Lean:** for each group of points, (food side − other side) / both, taken as half the
  difference between food-right and food-left windows. Points are grouped by threads (hops) from
  the input. The no-food spread of the output lean per window is ±0.018.

## Result in plain words

**The lean is lost in the first one or two hops after the input, at every smell level, at ceiling
strengths too.** Neither a louder smell nor the most the rule could reach makes the outputs lean
in a way that follows the smell.

Food-side lean by step, averaged over 3 layouts:

| | Input | 1 hop | 2 hops | 3 hops | Output (±95%) | Moves toward food |
|---|---:|---:|---:|---:|---:|---:|
| Normal, smell 1× | 0.070 | 0.011 | 0.002 | 0.001 | −0.002 ± 0.003 | 45% |
| Normal, smell 2× | 0.110 | 0.017 | 0.006 | 0.004 | 0.001 ± 0.003 | 48% |
| Normal, smell 5× | 0.196 | 0.018 | 0.005 | 0.002 | 0.001 ± 0.003 | 52% |
| Ceiling, smell 1× | 0.064 | 0.011 | 0.003 | 0.000 | 0.005 ± 0.003 | 45% |
| Ceiling, smell 2× | 0.108 | 0.017 | 0.004 | 0.001 | 0.004 ± 0.003 | 46% |
| Ceiling, smell 5× | 0.194 | 0.023 | 0.004 | 0.001 | 0.003 ± 0.003 | 48% |

- **Where it is lost:**
  - The inputs lean clearly, more so with a louder smell.
  - About 10–17% of that lean is left one hop in, about 3–5% two hops in, and almost none by
    three hops.
  - Inputs and outputs are only 1 hop apart, because some threads join them directly. So this
    is not a long road; the signal is mixed away almost at once. Every point hears both sides
    and the network's own activity.
- **A louder smell alone:** no.
  - At 5×, smell is 58% of all input firing and the input lean triples. The output lean is
    still 0.001 ± 0.003.
  - The 1-hop lean barely grows (0.011 to 0.018), so a louder smell is lost just as fast.
- **Ceiling strengths:**
  - The output lean is 0.003–0.005, mostly from one layout (103: 0.012; 101 and 102: about 0).
  - It does not grow with smell: 1×, 2× and 5× give the same value.
  - Moves toward food stay at 45–48%.
  - So even the rule's best case gives no usable smell→output link.

## Which option this supports

- **Option 2, larger learning steps: not supported.** Bigger steps only reach the ceiling faster,
  and the ceiling itself does not carry the smell to the outputs.
- **Option 3, growth (sprouting): supported in direction, not proven.** The loss is structural:
  each point mixes both sides within one or two hops. Changing the wiring is the kind of change
  that could keep the two sides apart, and changing strengths within 0.5–2 is not.
  - Cost: it is authored (needs whitelist approval for a sprouting rule, a threshold and a forging
    bias), several design-and-build sessions, then dev checks of about 5–8 h each.
  - Risk: growth that follows "busy" points follows the background, which is most of the
    activity, so it may not grow smell routes.
- **A cheap extra check, if wanted before growth:** the same probe with wider limits (for
  example 0–5 instead of 0.5–2). It would show whether *any* strength pattern can carry the smell,
  or whether only new wiring can. About 45 minutes, at most 1.2 h. Not authored, a probe only.

## What this probe cannot say

- Clamped world and held energy, so there are no hunger pokes. 60 food windows per run, 3 layouts.
- The ceiling uses short paths (≤ 3 hops) chosen by hand. It is the best case for *this* rule,
  not for every possible strength pattern.
- The lean measures firing counts per window. A link carried by timing would not show up.
- The bias-free lean was chosen after seeing the first readout. It removes a fixed left/right
  imbalance that, with unequal food sides, made some numbers look like a lean.
- Nothing here shows meaning, cognition or consciousness.

## Added 25 Nov: wide limits (strengths 0–5)

Same probe with the same threads set much further apart: short same-side paths at **5** and short
crossed paths at **0**, so the crossed paths are switched off entirely. The author approved it on
25 Nov. It ran from the pinned copy `sage-s3dev6` (`c6efebd`): 9 runs in about 25 minutes. The
report reads both run folders: `report ..\sage-s3dev6\runs\stage3_ceiling_probe ..\sage-s3dev5\runs\stage3_ceiling_probe`.

| Wide limits | Input | 1 hop | 2 hops | 3 hops | Output (±95%) | Moves toward food |
|---|---:|---:|---:|---:|---:|---:|
| Smell 1× | 0.029 | 0.009 | 0.001 | 0.000 | −0.000 ± 0.002 | 38% |
| Smell 2× | 0.047 | 0.006 | 0.001 | 0.002 | 0.001 ± 0.003 | 40% |
| Smell 5× | 0.091 | 0.005 | −0.000 | 0.001 | −0.003 ± 0.003 | 41% |

**The lean is still lost within 1–2 hops, and the outputs do not lean toward the food.**

- **The input lean shrank.** It is about half the normal value, because the 5× threads make the
  whole network busier. Smell's share of the input firing fell from 13% to 7% at 1×.
- **Stronger same-side paths add background.** They add more of the network's own activity
  than smell.
- **The strengths do make a fixed lean.** In two layouts they push the outputs toward one fixed
  side (layout 101: +0.14, layout 103: −0.17), whatever side the food is on. That is why moves
  toward food fell to 38–41%. This one-sided lean is a property of where those threads sit, not
  of the smell.
- **So no strength pattern on these paths gives a smell→output link.** Not 0.5–2, and not 0–5.
  The loss is in how each point mixes its inputs, and switching off crossed paths does not stop
  it.
