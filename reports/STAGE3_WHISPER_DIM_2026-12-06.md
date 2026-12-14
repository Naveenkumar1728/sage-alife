> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Whisper vs crowd, "warmer feels better", and "the room goes quiet" (6 Dec 2026)

**Dev only, never counts. Nothing is locked, and no rule of Sage is changed.** The plain sum,
a2 local calming, the ports and the new dim switch are dev switches for probes; none is on the
whitelist. Report: `~/sage-stage3\reports\STAGE3_WHISPER_DIM_2026-12-06.md`.

> **Correction, 12 Dec 2026:** in the rows with a2, strikes were also counted from calming points, which send
> none. Those rows are off; the rows without a2 are unaffected and support the same conclusions. See
> `STAGE3_SNIFF_DESIGN_2026-12-12.md`.

## In plain words

- **Task A: the whisper is 5 times quieter than the crowd at smell 1×, and about 2.5 times at
  5×.** Points 1 hop from the nose get 0.19–0.21 × their usual hum input as extra input from
  the nose's lean at smell 1×. At 5× they get 0.37–0.39 ×. The built rule and the plain sum
  agree.
- **Where the lean did travel, the whisper was about as loud as the crowd.** In the near-silent
  run of 27 Nov the ratio was 0.82 at 1× and 1.21 at 5×, and the lean reached 4 hops. Across all
  18 saved conditions, a ratio near 1 goes with reach more often than not, but it is not a clean
  dividing line.
- **Task A options:** (1) a brief, even dim (Task C); (2) a lower hum target; (3) random
  inhibitory points. All three would be new rules or changed numbers that need the author's OK. None
  of them points the nose at a muscle.
- **Task B:** a felt bonus for moves that make the smell stronger is safe from back-and-forth
  exploits if it equals the change in smell (potential-based shaping). The author's example would
  not come out that way under the current straight-line smell. It also adds an authored "smell up
  = good" value. It would speed up learning, but it cannot carry the lean further. Advice: wait.
- **Task C: the dim is built, as a threshold raise for every point.** It is tested and off by
  default. A smoke run found that a strong dim kills the hum for good: thresholds +25% for 20 bins
  or more. The grid was moved to dims the hum survives. **The probe itself has not run.** It needs
  about 2.5–3 h, and up to 4 h with margin. That is over the 20-minute line, and it is evening:
  it waits for the author's OK and daytime.

## Terms (one line each)

- **Nose / muscle:** the 8 input points on each side that the smell pokes, and the 8 output
  points on each side whose firing decides the move.
- **Hop:** one thread from the nose. A 1-hop point shares a thread with a nose point.
- **Lean:** how much more a group fires on the food's side than the other side. 0 = no
  preference; +1 = only the food side fires.
- **Reach:** the furthest hop where the pooled lean is above 0, at least 3 standard errors, and
  positive on all 3 layouts.
- **Hum:** the network's own background firing. Its target is 0.45 firings per point per time
  unit.
- **Silent window:** a 213-bin window firing below 0.1 × the target.
- **Strike:** what a firing sends down each of its threads.
- **Whisper:** a 1-hop point's extra input from the nose when the food is on its side, compared
  with the other side.
- **Crowd:** that point's usual input from all its neighbours.
- **Plain sum / built (max) rule:** a point's activation is the sum of its contact pressures, or
  only the largest one (as built).
- **a2:** local calming. Calming points raise the threshold of their direct thread neighbours
  for a while when they fire.
- **A6:** self-steadying. Each point nudges its own threshold to keep its rate near the target.
- **Clamped world:** the food stays at 3, 2, then 1 steps, and Sage cannot move. "Moves toward
  food" is what the muscles would have chosen.
- **Luck-fail:** the chance that a real effect fails the rule by bad luck. **Luck-pass** is the
  chance that no effect passes by luck.
- **Potential-based shaping:** a bonus equal to the change of some score between before and
  after a move. Over any loop it adds up to zero.

## Task A1: whisper vs crowd (from saved data only, no new runs)

Script: `scripts/stage3_whisper_2026_12_06.py`. Numbers:
`reports/stage3_whisper_2026-12-06/summary.json`. The method was declared before computing:

- **Input counted in strikes.** A neighbour's firings in a window are its strikes to the point.
  Thread loss is under 4% and is ignored.
- **Waves from further away are left out.** They would make the crowd bigger, so these ratios
  are if anything too high.
- **Whisper** = mean nose input with the food on the point's side, minus the mean with it on the
  other side.
- **Crowd** = mean input from all neighbours.
- **Ratio** = the sum of whispers / the sum of crowds over the 1-hop points.

| condition | rate (/0.45) | ratio, x1 (layouts 101, 102, 103) | ratio, x5 | reach x1 / x5 |
|---|---|---|---|---|
| built rule, no calming, target 0.45 | 1.00 | 0.194, 0.195, 0.185 | 0.367, 0.374, 0.363 | 1 hop / none |
| plain sum, no calming (27 Nov) | 1.00 | 0.213, 0.218, 0.206 | 0.393, 0.392, 0.373 | 1 hop / none |
| plain sum, a2 settled (6 Dec) | 1.04 | 0.214, 0.219, 0.187 | 0.402, 0.391, 0.361 | none / none |
| built, a2, not settled, target 0.45 | 0.72 | 0.322, 0.340, 0.266 | 0.563, 0.567, 0.485 | none / none |
| plain sum, a2, not settled (27 Nov) | 0.18 | 0.955, 0.850, 0.662 | 1.286, 1.259, 1.076 | **4 hops / 4 hops** |

**Added after seeing the table above:** the built rule at the quiet probe's lower targets, to see
whether the ratio tracks the reach.

| built rule | rate (/0.45) x1, x5 | mean ratio x1 / x5 | reach x1 / x5 |
|---|---|---|---|
| target 0.25, no calming | 0.64, 0.59 | 0.33 / 0.64 | none / none |
| target 0.25, a2 | 0.48, 0.38 | 0.44 / 0.86 | **3 hops** / none |
| target 0.15, no calming | 0.38, 0.30 | 0.58 / 1.06 | none / **4 hops** |
| target 0.15, a2 | 0.28, 0.16 | 0.74 / 1.37 | none / none |

- **At a healthy hum, the whisper is about 1/5 of the crowd at 1× and about 2/5 at 5×.** That
  holds on every layout and for both rules. The rule a point uses to read its input does not
  change how much input arrives.
- **The whisper is not lost in the noise.** It is 1.3–1.8 × the window-to-window spread of the
  crowd. The lean still fails to pass on. So the point does not fail to hear it; a modest extra
  input just does not turn into a clear firing difference at a 1-hop point.
- **Reading (after seeing the data):** a quieter crowd raises the ratio, and every run that
  reached 3+ hops had a lower rate. But the ratio is not a clean dividing line. Two built-rule runs
  at 0.86 and 1.37 did not reach, and one at 0.44 did. The plain sum carried the lean better at
  the same ratio.

## Task A2: options for carrying the lean onward with the hum at target

In none of these options is the nose wired to the muscles, and none favours one side.

**Option 1: a brief, even dim ("the room goes quiet", Task C).**

- **What it changes:** for a few bins, every point's threshold is a little higher, so the crowd
  quiets while the smell's pokes still fire the nose. Then everything returns to normal.
- **Whitelist:** a new item (a body-wide, even state change). When it is triggered (e.g. after a
  move's energy drop) is a separate decision for the author.
- **Authoring risk:** low as long as the trigger is a body event, not the smell. It is the same
  for every point and carries no side.
- **Main risk: silencing Sage.** The smoke run showed a strong dim kills the hum for good.
- **Dev check:** Task C below.

**Option 2: a lower hum target (a changed number, not a new item).**

- **What it changes:** A6's target rate drops from 0.45 to, say, 0.25 or 0.15, permanently. The
  saved runs show the ratio rising as the rate falls.
- **Whitelist:** none new. A6's target is an existing number, and changing it is the author's call.
- **Authoring risk:** none.
- **Main risk: the hum dies when input stops.** It did on 2 of 3 layouts without a2 (27 Nov).
  The built rule at low targets reached 3+ hops in only 2 of 8 runs.
- **Dev check:**
  - Plain sum + a2, settled at targets 0.25 and 0.15, then the 50-window hum check and the
    probes at 1× and 5×.
  - About 2.5 h, 3.5 h with margin.
  - Pass: the hum holds on all 3 layouts (no silent window) AND the reach is 3+ hops at either
    smell.
  - Luck-pass: at most about 2% over the 4 conditions.
  - Luck-fail: under 5% for a true 3-hop lean of 4.65 pooled SE, about 0.007 at these run lengths.

**Option 3: random inhibitory points (a new item; the hook already exists).**

- **What it changes:** a random share of points (e.g. 20%) send a negative strike, and points
  use the signed sum.
- **Why it might help:** this is the "balanced excitation and inhibition" regime of network
  theory. There, a network at a steady rate tracks small input differences quickly, because
  excitation and inhibition largely cancel in the crowd's input.
- **Whitelist:** a new item. Inhibitory points are planned for later; the per-point type field
  exists.
- **Authoring risk:** low if the inhibitory points are drawn at random. It would be authoring if
  they were placed between the two sides, because that builds a left-right comparator. Never do
  that.
- **Dev check:**
  - Needs a kernel change: the strike sign by point type.
  - Settle with A6 at 0.45, then hum check and probes. About 3 h, 4.5 h with margin.
  - Same pass rule and luck figures as option 2.

**Already ruled out by earlier probes:** stronger thread strengths alone. Hand-set same-side
paths at up to 5 × (24–25 Nov) did not carry the lean: they made the crowd louder as well. The
whisper vs crowd ratio explains why.

## Task B: "warmer feels better" (design review only; nothing built)

**How it would enter.**

- Today the good/bad signal after each move window is (energy change) − (its own running
  average).
- The action credit for each thread is signal × trace. The trace is the thread's recent excess
  activity, signed by whether its strikes fed the winning or the losing muscle side.
- A felt gain would add k × (smell after the move − smell before) to the energy change, in the
  signal only. The tank is untouched.
- It arrives in the same window as the move, so the credit goes to the threads that drove that
  move. That is much denser than meals, which come about once per 10–20 windows.

**Is it potential-based?**

- **Only if the gain is exactly the change in smell, counted both ways.** Then a move that
  weakens the smell costs extra too.
- In that form, any back-and-forth loop adds up to zero felt gain. The move costs remain, so
  loops always lose energy. In the RL literature, this form does not change which behaviour is
  best (Ng, Harada & Russell 1999; to verify).
- **The author's example (−4 away, −3 toward, −2 next toward) does not fit that form:**
  - "Away" is −4, so a weaker smell is not charged extra. That is one-sided.
  - "−3 then −2" means the second step toward is cheaper than the first. But the current smell is
    a straight line in distance (20, 13.3, 6.7 pokes per time unit at 1, 2, 3 steps), so every
    step toward raises it by the same amount. The pattern would need a gain based on the smell
    level, or on its relative change.
- **The one-sided form is still hard to exploit** if the move cost never goes below 0. Each loop
  then costs at least one cost-reduced move. But it is no longer guaranteed to leave the best
  behaviour unchanged.
- **A gain based on the smell level is exploitable.** It pays for hovering near food without
  eating.

**Two traps:**

- **Count the change from the move alone.** Use the same food, the new position against the old
  one. Otherwise food appearing or vanishing would count as felt gain or loss.
- **Set the potential to 0 once the food is gone (eaten or vanished).** Otherwise every meal
  carries a felt penalty: the smell disappears when the food is eaten.

**Felt-only vs real energy.**

- **Felt-only:**
  - For: the tank (the L1 drive) keeps its meaning, so lifetimes and hunger are unchanged and
    comparable with past runs. It can be switched off for a clean comparison.
  - Against: it is an authored value ("smell getting stronger is good"), so it is a new whitelist
    item. Sage's feeling and its body would differ.
- **Real energy:**
  - For: one currency. It acts like a world rule (uphill to food is cheaper), not a hand-made
    feeling.
  - Against: it changes the world and Sage's survival, which muddies lifetime comparisons. It is
    tiny (a move costs 0.02 of a food). Because the signal is energy change, it would reach the
    signal anyway.

**Is it worth anything before the lean reaches the muscles? A little, not much.**

- Even with moves at chance, the expected credit is positive on nose threads that feed their own
  side's muscle and negative on crossed ones.
  - A toward move is rewarded and pushed by the food side's busy nose threads.
  - An away move is punished and pushed the other way.
  - So shaping would strengthen same-side paths from the nose, about 10 × faster than meals.
- **But it only moves the strengths.** The ceiling probes already showed that the best same-side
  strengths do not carry the lean at a healthy hum, because they make the crowd louder too.
- **Reading:** shaping speeds up learning toward a setup known not to work yet. It cannot make
  the whisper louder than the crowd.

**Suggestions.**

1. **Wait.** First make the lean travel (Task C, or option 2 or 3), then decide on shaping.
2. **If adopted:**
   - Felt-only.
   - Symmetric change in smell from the move alone, with the potential at 0 once the food is
     gone.
   - Scale k so that one step's gain is at most about half a move's cost.
   - The author adds it as an explicit whitelist item.
   - Every counted learning test runs a matched "shaping off" condition, so a pass can be traced
     to learning rather than to the built-in value.
3. **Cheap dev check, once the lean reaches the muscles:**
   - Paired dev lives with shaping on and off, learning on, layouts 101–103.
   - Pass: shaping-on lives eat more often than shaping-off on all 3 layouts.
   - Report the luck rates from the off-lives' spread before running.

## Task C: "the room goes quiet"

### C1. Three ways to make a brief, even dim

1. **All thresholds briefly raised** (every point's threshold + D × its own, for L bins).
   - **Fits the existing physics best.** A6 already works by moving thresholds, and calming (a2)
     works by raising them for a while.
   - The dim is "calming everywhere at once, evenly".
   - The smell's pokes still fire the nose: a poke ignores the threshold. So the crowd quiets but
     the source of the whisper does not.
   - Built as the dev switch `dim_raise` in the kernel.
2. **All strikes briefly weaker** (A × (1 − D)).
   - Easy (no kernel change), but it also weakens the nose's strikes.
   - Whisper and crowd shrink together at the first hop, so the ratio does not improve there.
   - It is the Stage 1 gain G turned down.
3. **All lines briefly lossier** (extra loss on every line).
   - It drains the waves that keep the hum going, but it also weakens the nose's strikes as they
     travel.
   - It changes A3's loss physics.

### C1b. The dim switch (built, tested, off by default)

- **The switch:** `sage/sim.py` gets `dim_raise`, 0 by default; at 0 the extra code is skipped.
  Tests are in `tests/test_dim_switch.py`:
  - off by default;
  - 0 gives a bit-identical run;
  - a dim cuts unpoked firing but not pokes;
  - a dim d equals thresholds × (1 + d) when A6 and calming are off.
- **Not linked to energy.** The probe sets it by the clock: the first L bins of every window,
  right after the window's move decision.

### C2. The probe: declared, smoke-tested, not yet run

Script: `scripts/stage3_dim_probe_2026_12_06.py`. Everything below is in its header, written
before any real run.

- **Start:** each layout's plain-sum + a2 settled state. Clamped world, 76 windows, smell 1× and
  5×.
- **Dims:** thresholds +10% or +25%, for 5 or 10 bins at the start of every window (a window is
  213 bins).
- **Controls, no dim:** plain sum + a2, and the built rule.
  - Each must reproduce its saved run's firing exactly. In the smoke run all 6 did, which checks
    that the new switch and the extra recording change nothing.
  - They also give Task A1 directly, in activation units: the mean activation of 1-hop points
    with the food near vs far.
- **Readout:** lean by hop "during" (bins 0 to L) and "right after" (L to 2L), the muscle lean,
  and moves toward food over the whole window.
- **Hum fails** if any window is silent, or if any window's rate after the dim and its aftermath
  stays below 0.75 × target (not fully recovered).
- **Pass (per setting and smell):** the hum holds AND the reach "during" or "right after" is
  3 hops or further. "Reaches the muscles" is reported separately.
- **Luck-pass:** at most about 0.5% per setting and phase, and at most about 9% over all
  16 (an upper bound).
- **Luck-fail:** under 5% for a true 3-hop lean of 4.65 pooled SE. The phases are short, so this
  size will be large; it is reported from the run's own spread.

**Changed after the smoke run (labelled):**

- The first draft had dims of +25% and +50% for 20 and 50 bins.
- In the 3-window smoke run, +50% for 50 bins silenced the network for good.
- A 4-window pre-check on layout 101 (no smell; scratch) then showed that +25% for 20 or 50 bins
  also kills it for good. +10% at any length tried, and +25% for 5 or 10 bins, quiet it to about
  0.1–0.5 × and it comes back to about 1.0 × within the window.
- The grid was moved into that range. It was chosen from hum survival only; no lean was looked at.
- This is already a finding: **with no input, a dim that stops all firing is permanent.** The hum
  is kept going only by itself.

**Cost:** 36 runs (12 controls, 24 dims), measured in the smoke run at about 11.5–14.5 minutes
each, 3 at a time. That is about 2.5–3 h, up to 4 h with margin. Without the 6 built-rule
controls it is 30 runs, about 2.2 h (3.3 h with margin), but then Task A1 has no direct
activation measure for the built rule.

### C3. Figure

`reports/stage3_dim_probe_2026-12-06/fig1_lean_by_hop_dim.png/.pdf` is made by the report step
after the run. It shows lean by hop with no dim (the same bins) against the two 10-bin dims, at
1× and 5×, during and right after the dim.

## Caveats

- Clamped world, energy held, 76 windows per run, 3 dev layouts.
- The whisper ratio counts strikes from direct neighbours only.
- The second table and every reading were added after seeing the data.
- Nothing here shows anything about meaning, cognition or consciousness.
