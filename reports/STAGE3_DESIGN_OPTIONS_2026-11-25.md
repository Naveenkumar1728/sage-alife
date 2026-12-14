> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 design options: inhibition and growth (25 Nov 2026)

**Options only. Nothing is built, run or locked.** Dev only; nothing here counts.

## What the probes show (24–25 Nov)

The food-side lean is clear at the input, but only about 10–30% of it is left one hop in, a few
percent two hops in, and none at the outputs. This holds:

- with smell 1×, 2× and 5× (at 5×, smell is 58% of input firing);
- at the rule's ceiling (same-side paths 2, crossed 0.5);
- at wide limits (same-side paths 5, crossed 0).

Raising strengths only made the network busier and added a fixed one-sided lean.

**Reading:** every point *adds up* what reaches it from both sides plus the network's own
activity. Strengths only rescale that sum. To keep a small difference alive, something has to
*subtract*: let one side hold the other back. Inhibition does that. Growth on its own adds more
summing threads, unless the new threads stay on one side.

**Authorship:** every option below adds an authored element. The calming points (B1) are a
dev-only switch and are not on the whitelist (B1 was dropped for 2a on 5 Nov). Growth is one of
Stage 2's open items, now part of Stage 3. Anything beyond a dev probe needs the author's whitelist
approval.

**Costs:**
- A *probe* is the clamped ceiling probe again: about 12 runs on layouts 101–103, about 45
  minutes, at most 1.2 h.
- A *dev check* is 24 twin lives: about 3.4 h, at most 5 h.
- Build effort is in sessions, not laptop hours.

## a) Inhibition (calming points that hold nearby points back)

**a1. Calming points as built (B1).**
- *Changes:* 20% of points become calming. When one fires, it sends no strike. Instead, every
  point its strike would reach is made harder to fire for about one rest period (threshold up by
  50%, decaying back).
- *Authored:* B1 and its 4 numbers (`STAGE2_SPEC.md` §7.3).
- *Cost:* the code exists and the Stage 3 build already calls it, so a probe is a switch plus
  about 45 min. The reach measurement runs first.
- *Risk:* its reach is network-wide, so it calms both sides alike rather than setting them
  against each other. In 2a it only lowered activity.
- *Probe:* the clamped probe with B1 on, normal strengths, smell 1× and 5×.

**a2. Local calming (surround), recommended.**
- *Changes:* as B1, but a calming point reaches only nearby points, for example within one
  point spacing or one thread. The input halves touch at the mirror plane, so left input points
  hold right input points back and the reverse. The two sides compete where the lean is still
  large, and again at each later layer.
- *Authored:* B1 plus one reach limit, taken from a stated principle such as the
  nearest-neighbour distance.
- *Cost:* a small change to the reach measurement (about half a session), then a 45-min probe.
- *Risk:*
  - The two outputs sit far apart, so local calming may not set them against each other at the
    end.
  - Mixing after one hop may still erase what competition at the input sharpened.
- *Probe:* as a1, plus a2 with wide strengths.

**a3. Brakes (the author's idea, 5 Nov).**
- *Changes:* tired or busy points trigger nearby calming points. The busier side then holds the
  quieter one back (winner-take-all), and quiet spells release it.
- *Authored:* a new trigger rule, with a "busy" measure and a threshold.
- *Cost:* about 1 build session (kernel, tests, bit for bit when off), then a 45-min probe.
- *Risk:*
  - It amplifies any lean, including the background's random one, so moves could become
    decisive but random, or stuck on one side.
  - It could swing back and forth.
- *Probe:* as a1. It must show an output lean that *grows with smell*, not just a bigger lean.

**Pass sign for every inhibition probe:** an output lean that grows from smell 1× to 5× and is
clearly above ±0.003, with the lean still visible at 2 or more hops.

## b) Growth (new threads along paths that carry signal)

All growth needs mid-life rewiring: new chords, contacts, split pieces and their delay lines.

- **Proposal:** grow only at set moments, linked to "growth fed by food and rest" (§3.9). Rebuild
  only the affected points, and set the waves on rebuilt lines to zero, with the energy removed
  recorded.
- **Build cost:** about 3–5 sessions with tests. Each dev check is then about 5–8 h, since more
  threads make runs slower.

**b1. Co-firing sprouting.**
- *Changes:* two nearby points (among the 8 nearest, as in the A2 wiring rule) that fire together
  more often than their own averages predict get a new thread.
- *Against the background activity:* count only firing above each point's own 30-window average,
  as the learning rule does, and set a budget, for example at most 1 new thread per point per
  100 windows, with a total cap.
- *Authored:* the sprouting rule, its threshold and the budget.
- *Risk:* background bursts also fire together nearby, and each new thread is one more mixer. It
  may make the loss worse.

**b2. Meal-gated sprouting along credited paths.**
- *Changes:* only right after a meal, a thread with high action credit sprouts a new thread from
  its host to a nearby point that is closer to the output it fed (by layout reach, already used
  for credit).
- *Against the background activity:* it needs a meal *and* action credit, and the background
  earns neither.
- *Authored:* the rule, the "closer to the output" choice and the budget.
- *Risk:*
  - With about 6 meals per life, growth is slow.
  - Part of the credit comes from the layout itself (the off twins show it), so growth may
    reinforce the layout rather than behaviour.

**b3. Living threads: prune and regrow.**
- *Changes:* a thread that stays at the strength floor for long is removed, and a new random
  local thread sprouts in its place. The thread count stays fixed.
- *Against the background activity:* selection is by action credit, not by activity, and no
  extra threads are added.
- *Authored:* the pruning rule, its time limit and the sprouting rule.
- *Risk:* the wide probe already set crossed paths to 0, which is in effect pruned, and that did
  not help. Pruning alone is not enough, and selection is slow.

**Cheap probe before any growth build: "hand-wired routes".**
- Build layouts 101–103 with K extra hand-placed same-side threads (input_L to output_L, input_R
  to output_R; K = 100 and 300), from their own random stream. Then run the clamped probe at
  smell 1× and 5×.
- This shows how many dedicated routes the outputs need before they lean.
- Note: direct input-to-output threads already exist, and the lean is still lost.
- *Cost:* about 1 small build session and 45 min.
- If even 300 routes give no lean, growth alone will not fix this.

## c) Combinations and a better order

- **c1 (recommended): local calming first, then routes.**
  - Probe a1 and a2: about 1.5 h on the laptop plus half a session.
  - Only if a2 keeps a lean alive 2 or more hops in, run the hand-wired-routes probe with a2 on:
    about 1 session plus 45 min.
  - Only then design growth: b2 with a3-style competition at the outputs.
  - Reason: the probes point to a missing *subtraction*, and only inhibition subtracts.
- **c2: a quieter network** (so smell is a bigger share). Not recommended. Smell at 58% of input
  firing still failed, so the background's share is not the main problem. The quiet level is
  also set by the locked 2a rules.
- **c3: larger learning steps.** No longer worth testing. No strength pattern up to 0–5 carries
  the smell.
