> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# How much do 1-hop points react to extra input? (10 Dec 2026)

**Dev only, never counts. Saved data only; nothing was run.** Report:
`~/sage-stage3\reports\STAGE3_SLOPE_2026-12-10.md`.

- Figure (paper-ready): `reports/stage3_slope_2026-12-10/fig1_response_slope.png` / `.pdf`.
- Numbers: `reports/stage3_slope_2026-12-10/summary.json`.
- Script: `scripts/stage3_slope_2026_12_10.py`. Its method was declared in the script header
  before computing.

> **Correction, 12 Dec 2026:** in the rows with a2, strikes were also counted from calming points, which send
> none. Those rows are off; the rows without a2 are unaffected and support the same conclusions. See
> `STAGE3_SNIFF_DESIGN_2026-12-12.md`.

## In plain words

- **At a healthy hum, 1-hop points barely react to the smell's extra input.**
  - They add about 0.01–0.02 firings per extra strike from the nose at smell 1×. That is one extra
    firing per 50–100 extra strikes.
  - At 5× they fire slightly *less* when the food is on their side (−0.004 to −0.04 per strike).
  - The built rule and the plain sum are alike.
- **The rest period is not the limit.** 1-hop points fire about 11 times per window, 27% of the
  most a rest period allows (42). No point-window came near that ceiling.
- **Self-steadying (A6) catching up during a food episode does not explain it either.** The
  response is just as small in the first food window as in later ones.
- **What the saved data cannot say is whether thresholds sit far from the input.** Activation
  was not saved. The dim probe records it, so it will answer this.
- **In the near-silent 27 Nov run the response was only about 2× larger**, at 0.04 per strike at
  1×, and about 0 at 5×. What made its lean look large was mostly how the lean was computed:
  - The declared lean averages a left/right ratio window by window. In that run, 11–32% of food
    windows had fewer than 10 firings in a whole hop group, so the ratio swung widely.
  - **Counted by firings, the 1× lean was +0.15 at 1 hop, +0.07 at 2 hops, +0.02 at 3 and +0.01
    at 4.** The index said +0.42, +0.34, +0.17, +0.12.
  - At 5×, counted by firings, it was +0.01 at 1 hop, against +0.20 by the index.
  - So **the 27 Nov "4 hops" was mostly an artefact of low counts.** A small real lean did pass
    on at 1×: positive on all 3 layouts to 3 hops, fading fast. This is a reading made after
    seeing the data.
- **What this means for the dim:**
  - A dim quiets the crowd, so windows will have few firings. The declared lean index will then
    look large partly for the same reason, so a pass on the index alone could be that artefact.
  - Raising thresholds also tends to make 1-hop points *less* responsive, not more.
  - The probe runs as declared (no change to grid, pass rule or readout). **One extra column was
    added before the run:** the lean counted by firings, plus the share of low-count windows. It
    is not part of the pass rule; it is there so a pass can be read honestly.

## Terms (one line each)

- **1-hop point:** a point that shares a thread with a nose point (muscle points excluded).
- **Strike:** what a firing sends down each of its threads. A neighbour's firings in a window are
  its strikes to the point.
- **Extra nose input:** a 1-hop point's strikes from the nose with the food on its side, minus
  with the food on the other side.
- **Response slope (transfer):** the point's extra firings (food near minus far) divided by its
  extra nose input. It is the firing the smell actually buys. The food side is set by the world,
  so this has no feedback loop in it.
- **Window-to-window slope:** within a point, how its firing rises with its total input from one
  window to the next. Confounded, because the point's own firing also drives its neighbours.
- **Ceiling:** the most a point can fire, once per rest period (146 steps) plus one step: 42
  firings in a 213-bin window.
- **Healthy hum:** firing at the 0.45 target. **Near-silent:** the 27 Nov plain sum with a2
  switched on unsettled, at about 0.08 (0.18× target).
- **Lean index (declared):** the window-by-window average of (food side − other side) / both
  sides, as in every probe so far.
- **Lean counted by firings (extra):** the same ratio, computed from all of a condition's
  firings added together, so near-empty windows cannot swing it.

## Results (3 layouts; transfer slope per layout; firing per window of 1-hop points)

| condition | rate / target | slope x1 (101, 102, 103) | slope x5 | firings / window (share of ceiling) |
|---|---|---|---|---|
| built rule, healthy hum | 1.00 | 0.018, 0.012, 0.021 | −0.005, −0.015, −0.006 | 11.2 (27%) |
| plain sum, healthy hum | 1.00 | 0.008, 0.007, 0.028 | −0.002, −0.011, −0.000 | 11.2 (27%) |
| plain sum + a2, healthy hum (settled) | 1.04 | −0.020, 0.020, 0.006 | −0.050, −0.022, −0.039 | 11.4 (27%) |
| built rule + a2, target 0.45 (unsettled) | 0.72 | −0.031, 0.002, −0.021 | −0.057, −0.029, −0.044 | 7.9 (19%) |
| built rule, quiet (target 0.15) | 0.38 | 0.001, 0.003, 0.004 | −0.002, 0.004, −0.000 | 4.5 (11%) |
| plain sum + a2, near-silent (27 Nov) | 0.18 | 0.039, 0.046, 0.025 | 0.002, −0.000, −0.006 | 3.1 (7%) |

The other quiet-probe conditions (built rule at target 0.25, and a2 at targets 0.25 and 0.15)
are in `summary.json`. All slopes lie between −0.032 and +0.007. With a2 on, smell 5× gives
negative slopes in every condition except the near-silent run (means −0.007 to −0.043; near-silent
−0.002). Calming points in the nose hold their neighbours back, as seen on 6 Dec.

**Does A6 catch up during a food episode?** Transfer slope by window within the episode
(first / 2nd–3rd / 4th–10th food window):

| condition | first window | 2nd–3rd | 4th–10th |
|---|---|---|---|
| built rule, healthy, x1 | 0.018 | 0.011 | 0.019 |
| plain sum + a2, healthy, x1 | 0.026 | −0.011 | 0.002 |
| plain sum + a2, near-silent, x1 | 0.055 | 0.028 | 0.036 |

There is no steady fall, so self-steadying is not cancelling the extra input within the episode.
The first-window values are themselves small.

**The near-silent lean, recounted** (pooled over 3 layouts; added after seeing the slope table):

| hop | x1: index (declared) | x1: counted by firings | x5: index | x5: counted | share of food windows with < 10 firings in the hop group (x1 / x5) |
|---|---|---|---|---|---|
| 1 | +0.42 | +0.15 | +0.20 | +0.01 | 11% / 28% |
| 2 | +0.34 | +0.07 | +0.21 | +0.04 | 11% / 27% |
| 3 | +0.17 | +0.02 | +0.15 | +0.02 | 18% / 32% |
| 4 | +0.12 | +0.01 | +0.14 | +0.01 | 16% / 29% |

At the healthy hum the two measures agree: no window there has fewer than 10 firings in a hop
group.

## Readings (written after seeing the data)

- **The input is not reaching firing.** A healthy 1-hop point gets about 77–85 strikes per
  window and fires about 11 times. That averages roughly 7 strikes per firing, but one *extra*
  firing costs 50–100 extra strikes. Its firing is set mainly by something other than how many
  strikes arrive.
- **Candidates the saved data cannot separate:**
  - timing (strikes must arrive together to cross a threshold, and the extra ones are spread
    out);
  - thresholds held where most arrivals do nothing.
  - The rest period is ruled out (27% of ceiling), and so is A6 catching up during the episode.
  - The dim probe's control runs record each point's activation every bin, and the thresholds are
    in the start state. That shows how far input sits below threshold.
- **For the dim:**
  - **Against:** raising every threshold should make arrivals matter *less*, not more.
  - **For:** fewer crowd firings could leave more room for coincidences from the nose.
  - The near-silent run is only weak support: its real (counted) lean was small and faded within
    3 hops.
  - Expect, at most, a small counted lean during the dim, with a larger index lean partly from low
    counts.
- **Nothing here changes Stage 3's rules.** Options 2 and 3 wait for the dim result, as decided.

## Caveats

- Saved runs only; 76 windows per run; 3 dev layouts; clamped world, energy held.
- Strikes are counted from direct neighbours only. Thread loss (< 4%) and waves from further
  away are ignored.
- The episode table, the recount and every reading were made after seeing the data.
- Nothing here shows anything about meaning, cognition or consciousness.
