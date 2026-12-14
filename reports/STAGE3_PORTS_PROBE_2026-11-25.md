> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 cheap probes 1 and 2: ports, and growth replay (25–26 Nov 2026)

**Dev only, never counts.** Ports, a2 local calming and the replay rule are all dev switches, not
on the whitelist. Nothing is built into Sage's growth and nothing is locked. The data is in
`reports/stage3_ports_probe_2026-11-25/` (summary.json, figure). The runs are in
`sage-s3dev8/runs/stage3_ports_probe`, made from a pinned copy at commit 2f19c1c.

## In plain words

- **Probe 1 (ports): concentrating the smell makes the nose lean strongly, but none of it gets
  further in.**
  - The 8 nose points per side lean hard toward the food: 0.33 at smell 1× and 0.55 at 5×, or
    0.47 and 0.71 with a2. That is 3–5 times the whole input region's lean in the earlier probe.
  - **One hop in, the lean is gone.** It is smaller than with region-wide smell, and with a2 at
    5× it is clearly *negative* (−0.052, z ≈ −16): the points next to the nose lean away from the
    food.
  - **Muscle points and outputs: no lean** in any condition. All are within ±0.007 of zero.
  - **Moves toward food: 45–48%**, at or below chance (50%, about ±7% at 95%).
- **Probe 2 (growth replay): the A8 rule as recommended sprouts nothing; a looser test sprouts
  threads that never reach a muscle point.**
  - With the recommended "new signal" (a quiet spell of one move window), each nose point has
    only 3 onsets in a run, under the 5 needed. **Zero sprouts.**
  - With every poke counted as an onset and the recommended 3× chance test: **almost no sprouts**
    (0 in 3 of 4 conditions, 3–7 in a2 at 5×). Candidates fire right after the nose only about
    1.1–1.7 times as often as chance (per-layout means).
  - With the looser z > 2 test and Δ = one bin, real onsets give about 4–15 times as many
    first-step sprouts as random times (45–53 against 3–12). So there is a real signal at the
    first step.
  - **Chains are short and reach no muscle point** in any condition.
  - **Direction: sprouts from smell left stay on the left, and sprouts from smell right stay on
    the right** (for example 20 of 21 and 45 of 55). This is the layout, not the signal. Candidates
    are a point's nearest neighbours, and the chance control leans the same way.
  - With Δ = one rest period, real and chance sprout about the same numbers: background.
- **What it means for the design:** growth from the ports, as drafted, would lay a few short
  local roads near the nose. It would not lay a road toward a muscle point. It also would not
  pick the food-side muscle.

## Probe 1: ports only

**Setup.**
- This is the 25 Nov inhibition probe with ports, and nothing else changed: clamped world,
  energy held, layouts 101–103, 76 windows (10 baseline, then 6 food episodes), the same start
  states and world seeds.
- **Nose:** the smell pokes go only to the 8 points of input_L (and of input_R) nearest the input
  centre, at the same total smell rate.
- **Muscle:** the move is read from the 8 points of output_L / output_R nearest each centre.
- **Hop layers:** thread hops from the nose points. The muscle points sit 3–6 hops from the
  nose.

| | none ×1 | a2 ×1 | none ×5 | a2 ×5 |
|---|---|---|---|---|
| nose | +0.329 | +0.474 | +0.554 | +0.711 |
| 1 hop | +0.0049 ± 0.0030 | −0.0096 ± 0.0063 | −0.0041 ± 0.0031 | **−0.0517 ± 0.0062** |
| 2 hops | +0.0024 | −0.0019 | +0.0007 | −0.0058 |
| 3 hops | +0.0005 ± 0.0022 | −0.0007 ± 0.0030 | +0.0006 ± 0.0020 | −0.0039 ± 0.0031 |
| 4 hops | +0.0005 | +0.0002 | +0.0003 | −0.0026 |
| 5+ hops | +0.0006 | +0.0014 | +0.0004 | −0.0006 |
| **muscle (16 points)** | −0.0016 ± 0.0057 | −0.0039 ± 0.0070 | −0.0008 ± 0.0056 | −0.0037 ± 0.0069 |
| output regions | +0.0003 ± 0.0030 | +0.0012 ± 0.0036 | +0.0002 ± 0.0033 | −0.0023 ± 0.0037 |
| moves toward food (ties) | 0.45 (0.04) | 0.48 (0.03) | 0.47 (0.06) | 0.46 (0.05) |
| smell pokes per nose firing | 1.26 | 1.44 | 4.72 | 5.20 |
| firings per window | 22,500 | 16,100 | 22,500 | 16,100 |

- **How to read the table.**
  - Each value is the bias-free lean pooled over 3 layouts, ± the 95% interval.
  - Moves toward food are counted over 180 food windows.
  - Per-layout values are in `summary.json`. At a2 ×5, the 1-hop lean is negative on all three
    layouts: −0.032, −0.042 and −0.082.
- **Blocking.** At 1×, smell pokes already come 1.3–1.4 times as often as nose firings. At 5×,
  they come about 5 times as often. Most 5× pokes land on a resting nose point and do nothing, so
  the nose firing rate barely rises (16.6 to 22.1 firings per point per window).
- **Compared with region-wide smell (inhibition probe, same seeds):**

  | | 1 hop | 3 hops | output |
  |---|---|---|---|
  | none ×1 | +0.0106 → **+0.0049** | +0.0009 → +0.0005 | −0.0020 → +0.0003 |
  | a2 ×5 | +0.0213 → **−0.0517** | +0.0052 → −0.0039 | +0.0034 → −0.0023 |

  Ports raise the lean at the nose but lower it everywhere further in.
- **Why one hop flips sign: a reading, untested.**
  - The 16 nose points hug the mirror plane (|x| ≤ 0.125), and 14 threads join a left nose point
    to a right one. So the 1-hop layer is shared by both sides.
  - A food-side nose that fires constantly may put its neighbours into rest, or, under a2, calm
    them. Its neighbours then fire less while the food is on that side.
  - I did not test this.

**Nose placement caveat.** "The k points nearest the region centre" (draft A7) puts the left and
right noses next to each other on the mirror plane, because input_L and input_R share one centre.
This choice probably shapes the 1-hop result. The draft's other option, "chosen at random within
the region", or a centre per half-region, would separate them. Neither is tested.

## Probe 2: growth replay, no rewiring

**Method.** The exact firing times of every point were logged in the probe 1 runs. Offline, the
draft A8 rule was applied without changing any thread:
- **Onsets:** a nose point's poked firing after a quiet spell q.
- **Candidates:** the 8 nearest points without a thread to the source.
- **"Right after":** a candidate fires within Δ of the onset.
- **Sprout:** if the candidate does so more than chance, by the 3× test (at least 5 onsets) or the
  z > 2 test.
- **Onward:** the same from each newly joined point, up to H = 3 steps, using that point's own
  firings as onsets.
- **Chance control:** the same rule on the same number of uniformly random times.

All numbers are summed over the 3 layouts, with 16 nose points each.

| q (what is "new") | Δ | test | none ×1 | a2 ×1 | none ×5 | a2 ×5 |
|---|---|---|---|---|---|---|
| one move window | any | any | 0 (3 onsets per nose point) | 0 | 0 | 0 |
| none (every poke) | one bin | 3× | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 0 |
| none | two bins | 3× | 0 / 0 | 5 / 0 | 0 / 0 | 3 / 0 |
| none | one rest period | 3× | 0 / 0 | 0 / 0 | 0 / 0 | 7 / 0 |
| none | one bin | z > 2 | **76 / 13** | **70 / 9** | **71 / 30** | **76 / 28** |
| none | two bins | z > 2 | 158 / 46 | 157 / 41 | 113 / 110 | 105 / 116 |
| none | one rest period | z > 2 | 417 / 391 | 336 / 238 | 424 / 528 | 263 / 347 |

The table shows total sprouts over steps 1–3 as real / chance control.

- **Steps (z > 2, Δ = one bin).**
  - Step 1 (from the nose): 45–53 real against 3–12 chance.
  - Steps 2 and 3: 16–19, then 5–13 real, against 3–11 chance at each step.
- **The 3× test.** Candidates fire right after a nose onset about 1.1–1.7 times as often as
  chance (per-layout means; random times give 1.0–1.2). Points already joined to the nose by a
  thread do so 1.2–1.9 times as often. On average, not even a thread neighbour comes close to 3×.
- **Chains.**
  - Sprouts that reach step 3: 5–12 per condition from smell right, and 0–1 from smell left
    (z > 2, Δ = one bin).
  - **Muscle points reached: 0 in every condition and every setting**, the chance control
    included. With H = 3 local steps from a nose that is 3–6 thread hops from the muscle points,
    this is expected.
- **Direction (z > 2, Δ = one bin).**

  | | none ×1 | a2 ×1 | none ×5 | a2 ×5 |
  |---|---|---|---|---|
  | sprouts from nose_L: targets on the left half | 20 of 21 | 24 of 24 | 23 of 23 | 24 of 26 |
  | sprouts from nose_R: targets on the right half | 45 of 55 | 43 of 46 | 47 of 48 | 45 of 50 |

  - The same targets are also nearer the same-side muscle points. But they are local
    neighbours, and the chance control leans the same way (Δ = rest period: chance from nose_L
    is 114 left to 51 right).
  - So the side comes from where the nose sits, not from where the food is.
  - The replay pools all food positions. It cannot show a food-dependent direction, and none is
    claimed.

## Issues with the draft rule (for the design session)

1. **q = one move window gives too few onsets.** It gives about 3 per nose point in 76 windows,
   under the minimum of 5. In a life with a moving world the count would differ, but this is not
   measured.
2. **q = one rest period is the same as "every poke".** A point never fires twice within one rest
   period, so every firing is "after a quiet spell" of that length.
3. **The 3× test is stricter than any single thread's effect.** Even existing thread neighbours
   only reach about 1.2–1.9× on average.
4. **z > 2 is real only at the first step and short Δ.** At longer Δ, or at onward steps, it
   sprouts about as much as chance does.
5. **H = 3 local steps cannot reach a muscle point** from the nose in this layout.
6. **Ports as drafted put the left and right noses side by side** on the mirror plane.

## Caveats

- Clamped world, energy held, 76 windows per run, 3 dev layouts. Short dev runs.
- The replay builds no threads. A real grown thread would change the firing it is tested on.
- Every rule reading and number here (the port picks, Δ and the tests) is a draft or dev value.
  The readings of results (the sign flip, the side from the layout) are written after seeing the
  data.
- Nothing here shows anything about meaning, cognition or consciousness.
