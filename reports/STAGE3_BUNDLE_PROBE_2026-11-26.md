> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 convergent-bundle probe (26 Nov 2026)

**Dev only, never counts.** The hand-wired bundles, the ports, a2 local calming and the settle
rule are dev switches, not on the whitelist. Nothing is locked. The data is in
`reports/stage3_bundle_probe_2026-11-26/` (summary.json, figure). The runs are in
`sage-s3dev10/runs/stage3_bundle_probe`, made from a pinned copy at commit 1f1e28e: 12 settles,
12 reach-record jobs and 48 probe runs, about 6.5 h in all.

## In plain words

- **Convergence does not carry the lean forward (a reading).** Without calming, no bundle layer
  and no muscle point leans toward the food. The first bundle layer leans slightly *away*.
- **With a2, the bundles do carry a signal, but the sign is flipped.** The nose's own calming
  points now reach the bundle's first targets and hold them back.
  - **B0** (nose wired straight to the muscle): the food-side muscle fires *less*. The muscle
    lean is −0.27 at smell 1× and −0.48 at 5×, on all 3 layouts. **Sage moves away from the food
    in 91–98% of food windows.** The output regions lean away too (−0.015 to −0.019, z ≈ −8).
  - **B3** (three layers between them): the lean alternates in sign. Layer 1 is −0.42 / −0.64,
    layer 2 is +0.12 / +0.17, layer 3 is about −0.01 / −0.03, and the muscle is about 0. Moves
    are at chance.
- **The random-target controls show none of this.** With the same number of extra threads from
  the same sources, every layer, the muscle and the outputs stay at zero, and moves are at
  chance. So the effect comes from where the threads go, not from having more threads.
- **Why it flips (checked):** about 20% of points are calming points. In B0, 1–3 of each nose's
  8 points are calming points, and their calming now reaches the same-side muscle points directly
  (14–36 such pairs per layout). The more such pairs, the stronger the flip: layout 101 has 36
  pairs and a muscle lean of −0.75 at 5×; layout 102 has 14 and −0.20. The controls have 0 such
  pairs.
- **So in this substrate, convergence alone does not pass on a lean.** What did reach the
  muscle came through calming, and as inhibition.

## Setup

- **The quiet probe at the locked target, with extra threads:** A6 target 0.45, ports at the
  half-region centroids (the noses apart), clamped world, energy held, layouts 101–103, 76
  windows (10 baseline, then 6 food episodes), the same world seeds. a2 on and off, smell 1× and
  5×.
- **Wirings (each side separately; the nose and muscle are 8 points each):**

  | wiring | what is added | threads added (101 / 102 / 103) | points touched |
  |---|---|---|---|
  | B0 | every nose point to every same-side muscle point | 128 / 128 / 128 | 32 |
  | B3 | 3 layers of 8 between them, each point to every point of the next layer | 493 / 505 / 505 | 80 |
  | B0c, B3c (controls) | each added thread keeps its source, with a random target | same counts | 136–500 |

  - A layer k is the 8 points nearest the point k/4 of the way from the nose centre to the
    muscle centre, on the same side, not already in a port or an earlier layer.
  - In B3, 7–19 bundle pairs per layout already had a thread; they were skipped and counted
    (none in B0).
  - New threads get chords and contacts by the normal geometry rules. 7–9% of new chords had
    no contact (passing through) in B0, 3% in B3, and 10–13% in the controls.
  - **Points that gained no threads keep their interiors exactly** (checked on every build).
  - **Waves are carried over:** every line that exists unchanged in the wired layout keeps the
    start state's waves; only new or changed lines start empty. With no extra threads, this
    reproduces the unwired network bit for bit.
  - a2's reach was re-measured on each wired layout (direct thread neighbours only, as before).
- **Settle (rule accepted 26 Nov):** life world, energy held, 50-window chunks. Settled when the
  whole network and the rewired points as a group each have a rate within ±5% of 0.45 and a mean
  threshold moving < 0.5%. At least 100 windows, at most 400.

  | settle | 101 | 102 | 103 |
  |---|---|---|---|
  | B0 | 100 windows | 100 | 100 |
  | B0c | 100 | 200 | 100 |
  | B3 | 300 | **not settled**, 400 | 400 |
  | B3c | 100 | 100 | 100 |

  - The B3 bundle points started at about 1.15–1.2× the target rate and came down slowly as
    their thresholds rose. 102 B3 ended at 1.04× with thresholds still moving 0.5% per chunk, so
    it is labelled "not settled". Its probes ran from its last state.

## Results (pooled over 3 layouts; ± is 95%)

Lean by bundle layer (bias-free food-side lean, as before):

| | nose | layer 1 | layer 2 | layer 3 | muscle | outputs | toward / tie |
|---|---|---|---|---|---|---|---|
| B0 none ×1 | +0.331 | | | | −0.005 ± 0.006 | −0.000 | .44 / .03 |
| B0 none ×5 | +0.540 | | | | −0.009 ± 0.006 | +0.000 | .39 / .06 |
| B0 a2 ×1 | +0.506 | | | | **−0.267 ± 0.021** | −0.015 | **.09** / .00 |
| B0 a2 ×5 | +0.695 | | | | **−0.481 ± 0.011** | −0.019 | **.02** / .00 |
| B0c none ×1 | +0.318 | | | | +0.003 | +0.001 | .50 / .07 |
| B0c none ×5 | +0.525 | | | | +0.001 | −0.000 | .47 / .05 |
| B0c a2 ×1 | +0.487 | | | | +0.010 | +0.003 | .49 / .05 |
| B0c a2 ×5 | +0.678 | | | | +0.011 | +0.004 | .44 / .08 |
| B3 none ×1 | +0.329 | −0.011 | +0.002 | +0.002 | +0.007 | +0.002 | .53 / .04 |
| B3 none ×5 | +0.532 | −0.030 | −0.002 | −0.001 | −0.002 | −0.000 | .46 / .04 |
| B3 a2 ×1 | +0.566 | **−0.417** | **+0.119** | −0.008 | +0.001 | +0.001 | .47 / .04 |
| B3 a2 ×5 | +0.760 | **−0.636** | **+0.172** | −0.028 | +0.010 | +0.000 | .53 / .02 |
| B3c none ×1 | +0.321 | −0.002 | −0.001 | −0.002 | −0.002 | −0.001 | .44 / .08 |
| B3c none ×5 | +0.531 | −0.004 | −0.002 | +0.001 | −0.002 | −0.003 | .44 / .06 |
| B3c a2 ×1 | +0.503 | −0.004 | +0.008 | −0.005 | +0.003 | −0.001 | .45 / .03 |
| B3c a2 ×5 | +0.692 | −0.004 | +0.012 | −0.004 | +0.004 | −0.004 | .48 / .05 |

**How to read the table.**
- "toward / tie" is the share of 180 food windows in which the move went toward the food, and
  the share that were ties. Chance is 50%, about ±7% at 95%.
- In the controls, the layer points are the same points as in B3, but they gain few or no
  threads, so they are just a nearby comparison group.
- Per-layout values are in `summary.json`. The signs agree on all 3 layouts for every value in
  bold:
  - B0 a2 muscle at 5×: −0.75, −0.20, −0.49. Moves toward: 0%, 0%, 5%.
  - B3 a2 layer 1 at 5×: −0.92, −0.44, −0.54. Layer 2: +0.18, +0.23, +0.10.

**Firing.**
- Bundle and muscle points fire about 11–12 times per window without calming, the same as the
  controls: convergence did not make them fire more.
- With a2, the B0 muscle points fire 5.8–6.4 times per window, against 8.3 in the control.
  B3's layer 1 and 2 points fire about 5.2–5.8 times, against 7.6–7.9.
- Network rate and resting fraction are as in the quiet probe at 0.45 (about 0.45 per point per
  time unit and 0.27 resting without calming; about 0.32 and 0.19 with a2).

**1 hop on the original threads** is as in the quiet probe in every wiring: about +0.01 without
calming at 1×, and about −0.11 with a2 at 5×.

**Without calming, a small lean away at the first bundle layer.** B3's layer 1 is −0.030 at 5×
(z ≈ −12, negative on all 3 layouts), and B0's muscle is −0.009 at 5× (z ≈ −3). A reading,
untested: a target fires soon after a nose firing and is then resting when the next one comes.
It is small either way.

## Does the hypothesis hold? (a reading, written after seeing the data)

- **No, not as stated.** Giving every target 8 sources from the previous layer did not make
  the targets follow the nose. Without calming, the lean is gone or slightly negative at the
  first bundle layer, as it was one hop out without bundles.
- **The one strong signal that crossed the bundle was inhibitory.** With a2, the nose's calming
  points hold back whatever they are wired to. With a direct bundle that is the muscle, so the
  move goes *away* from the food, and does so reliably. With three layers the sign alternates
  (held back, released, held back), and it is gone by the muscle.
- **The activation rule limits convergence.** A point's activation is the largest wave at any one
  of its contacts, not a sum. So 8 converging threads give 8 separate chances to fire, and their
  waves add only if they meet at the same contact in the same step. This may be why excitation
  does not build up along the bundle. It is not tested.
- **B0 a2 shows that a steady link from the nose to the muscle can drive moves** in this world:
  91–98% of moves followed the nose's lean, with the sign set by calming. It is the first probe
  in which moves are clearly not at chance. This is a reading, not a design proposal.

## Caveats

- Clamped world, energy held, 76 windows per run, 3 dev layouts.
- The bundles are hand-wired for this probe; Sage could not grow them under any current rule.
- 1 of 12 settles (102 B3) did not settle; 103 B3 settled only at the 400-window limit.
- Which nose points are calming points is a 20% random draw per layout, so the flip in B0
  depends on that draw. The count of calming pairs from nose to muscle was checked after the
  runs, against the results.
- The layer placement, the bundle sizes, the settle rule and a2 are dev values. The readings
  above are written after seeing the data.
- Nothing here shows anything about meaning, cognition or consciousness.
