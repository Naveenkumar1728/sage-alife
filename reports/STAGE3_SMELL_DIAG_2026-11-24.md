> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 smell diagnostics (24 Nov 2026)

**Development check only. It never counts, and nothing is locked.** These are analyses only,
with no new runs. They use the 24 lives of the 19 Nov action-credit dev check: layouts
101–103, 4 twin pairs each, learning on and off, pinned copy `sage-s3dev4` at `94eb513`.

To rebuild: `python scripts/stage3_smell_diag_2026_11_24.py ..\sage-s3dev4\runs\stage3_action_dev`.
Numbers are in `reports/stage3_smell_diag_2026-11-24/summary.json`; the figure is `fig1_smell_lean`.

## Decided today (kept as built)

- Credit by layout reach.
- The push multiplies above-average activity.
- Damage is linear in depth, at the 10% scale.

## 1. Does the smell reach the outputs? No.

The measure is the **lean** of a left/right region pair: (food side − other side) / both. It
is +1 when only the food side fires and 0 when both fire equally. For the outputs, a lean above 0
means the move goes toward the food.

| Lean toward food | Learning on | Learning off | Spread with no food |
|---|---:|---:|---:|
| Input regions, food 3 steps away | 0.040 | 0.038 | ±0.018 |
| Input regions, food 1 step away | 0.091 | 0.085 | |
| **Output regions**, all windows | **−0.003** | **−0.003** | ±0.021 |
| Output regions, food 1 step away | 0.004 | 0.005 | |

- **Inputs:** the smell arrives clearly and grows as the food gets closer. It is above zero in
  every one of the 24 lives.
- **Outputs:** it is gone. The output lean is about zero at every distance, with or without
  learning (on − off = −0.0001, p = 0.97).
- Smell is only about 6% of the firing in the input regions. The rest is the network's own
  activity.
- Moves toward the food were 44.5% with learning on and 45.5% with it off; by layout, 42–47%.
  A walker that flips a fair coin would score 50% on this same measure, so this is **not** a
  side effect of how food episodes end. It is a small, real lean *away* from the food. I did
  not test its cause.

**Answer: yes, the smell→output link is near zero.** Learning, at its current size, did not
change it.

## 2. Why did learning-on lives eat more without aiming better? Luck, then a longer life.

I tested this over food episodes, each running from food appearing to it being eaten or
vanishing:

| | Learning on | Learning off | Fair-coin walker |
|---|---:|---:|---:|
| Food episodes | 141 | 104 | |
| Share of foods found | 38.3% | 28.8% | 34.4% |
| First move toward the food | 44.7% | 51.9% | 50% |
| Move repeats the previous one | 51.5% | 48.8% | 50% |

- **Neither rate differs from a coin flip.** Learning on: p = 0.38. Learning off: p = 0.26.
  The on − off gap per twin pair is not significant either (p = 0.29).
- **Aiming does not explain it.** Learning-on lives made *fewer* first moves toward the food.
- **Streakiness does not explain it.** Learning-on lives repeated moves slightly more often
  (p = 0.16). Across twin pairs, more repeating did not go with more finding (correlation −0.28).
  A walker using each condition's own measured rates predicts **25%** found for learning on and
  **38%** for learning off, the opposite way round.
- **What does explain it:** the learning-on lives were somewhat luckier per food. Early meals
  keep a Sage alive, a longer life brings more foods to try (141 against 104), and so more meals.
  Twins also stop moving alike within 4–18 windows, because tiny strength changes are amplified.
  So each twin pair is in effect two separate coin-flip sequences.

This agrees with the 24 Nov report: the 1.31× longer life is not established (p = 0.068).

## 3. Options for a weak smell→output link (recommended first; nothing built)

**1. Ceiling probe first (recommended).** This is a measurement, not a fix.
- *What it does:* hand-set the strengths to the most the current rule could ever reach (food-side
  paths at 2, crossed paths at 0.5). Then measure the output lean in the clamped probe, where the
  food is fixed and Sage cannot move. Repeat with smell at ×1, ×2 and ×5, and record the lean
  layer by layer (input → interior → output) to see where it is lost. It is used only in the
  probe, never in a life.
- *What it tells us:* whether *any* strength change in 0.5–2 can carry the smell to the outputs,
  and so whether option 2 can work at all.
- *Authored?* No. It is a dev probe like the earlier clamped probe, and it changes nothing in Sage.
- *Cost:* about 0.5 h, at most 1 h with the ×1.5 margin.
- *Risk:* hand-set strengths are the best case for this rule, not what learning would find. A
  negative result rules option 2 out. A positive result only shows it is possible.

**2. Larger learning steps.**
- *What it changes:* change size 0.1 → 1.0 (×10). The limits stay 0.5–2. This is a change to a
  setting you decided on 19 Nov.
- *Authored?* No new element, but it needs your decision.
- *Cost:* the same 24-life dev check, about 3.4 h, at most 5 h. That is over 2 h, so I would ask
  you first.
- *Risk:* the credit already points the right way (food-side paths up, crossed paths down), but
  only about 6 meals per life feed it. Bigger steps may mostly amplify noise or push threads to
  the limits. If option 1 shows that even the ceiling does not move the outputs, this cannot help.

**3. Growth: sprouting along busy paths (Stage 2b folded into Stage 3).**
- *What it changes:* new threads appear between points that are active together. That could
  create short routes from input to output.
- *Authored?* **Yes.** It needs whitelist approval for a sprouting rule, a threshold and a forging
  bias. These are Stage 2's open questions.
- *Cost:* design plus several build-and-test sessions, then dev checks of about 5–8 h each, since
  more threads make runs slower.
- *Risk:* the highest of the three. "Busy" activity is mostly the network's own background, with
  smell only about 6% of the input firing, so growth may follow the background rather than the
  smell. It also reopens Stage 2 territory after the 2a FAIL.

## What this check cannot say

- It reuses one run's 24 lives, so there was no separate check.
- The lean measures firing counts per window. A link carried by timing rather than counts would
  not show up.
- The small lean away from food is measured but not explained.
- Nothing here shows meaning, cognition or consciousness.
