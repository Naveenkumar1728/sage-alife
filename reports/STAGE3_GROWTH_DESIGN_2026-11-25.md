> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 growth design: ports, signal-driven growth, decay (the author, 25 Nov 2026)

**Design only. Nothing is built, run or locked.** Every new rule and number below is authored,
so each needs the author's whitelist approval. Recommended options come first.

## 1. The design, as I read it

1. **Ports.** A small fixed set of "nose" points receives each sense: smell left, smell right,
   hunger, ear. A small fixed set of "muscle" points is read for each action: move left, move
   right, voice. Every other point has no assigned role; roles emerge.
2. **Signal-driven growth.** When a new signal first enters at a nose point, new threads sprout
   from that point to the points that fire right after it. Then the same happens from those
   points, so the path is built step by step. The new thread's strength follows the signal's
   strength. This is separate from sprouting at busy points.
3. **Decay.** A new thread that is not used withers and is removed. A thread that keeps carrying
   signals stays and gets stronger. Growth and decay must balance.

**Readings to confirm (each changes what gets built):**

- **R1, "a new signal first enters".** I read this as the first poked firing at a nose point after
  a quiet spell (options in §3), not every poke.
- **R2, "points that fire right after it".** I read this as within one thread delay, and more
  often than chance. Without the chance test the growth follows the background (§4).
- **R3, "onward from those".** Each newly reached point sprouts again, up to a set number of
  steps. Growth is not aimed at a muscle point; aiming it would be authoring the answer.
- **R4, "unused new threads wither".** Only grown threads can wither. The original A2 threads
  stay, as now.
- **R5, "carrying a signal".** A thread carries a signal when its far host fires soon after its
  near host struck. This is the same timing test as R2, in the direction of the strike.

## 2. Compared with b1 and b2 (25 Nov options)

| | b1 co-firing sprouting | b2 meal-gated sprouting | **The author's design** |
|---|---|---|---|
| What triggers growth | two nearby points firing together above their averages | a meal, on threads with action credit | a new signal arriving at a nose point |
| Where paths start | anywhere | anywhere credited | **only at nose ports** |
| Direction | none (pairs) | toward the output the thread fed (layout reach) | **follows firing order**, step by step |
| Against the background | own-average baseline | needs a meal and credit | anchored to signal onsets, plus a chance test (R2) |
| Picks the *right* muscle | no | yes, through credit | **no**: growth reaches wherever firing flows; decay and learning must select |

**Main point:** this design is better aimed than b1, because paths start only where a signal
enters, and it needs no meals, unlike b2. But nothing in it makes the path from smell left end
at move left. That must come from decay plus the action-credit learning already built: grown
threads that push the winning side after a meal strengthen and are kept. Ports + growth + decay
+ credit is the full loop. Growth alone only lays roads.

## 3. Whitelist wording (draft) and numbers (2–3 options each, recommended first)

**A7, ports (draft).** "For each sense (smell left, smell right, hunger, ear) a fixed set of k nose
points receives that sense's pokes. For each action (move left, move right, voice) a fixed set of
k muscle points is read for it. Each set is the k points nearest that region's centre, taken from
the layout once. All other points have no assigned role."

| Number | Options |
|---|---|
| k, points per port | **8**, the A2 neighbourhood size (m_near) / 16 / 32. Today the regions hold 101–252 points. |
| Which points | **nearest the region centre** / chosen at random within the region from the geometry stream |

**A8, signal-driven sprouting (draft).** "When a nose point fires from its signal after a quiet
spell of at least q, every point that fires within Δ after it, more often than its own rate
predicts, and has no thread to it, may get a new thread from it. The new thread's strength is the
signal's rate divided by its largest rate. The same applies onward from each newly joined point,
up to H steps. At most B new threads per window."

| Number | Options |
|---|---|
| q, quiet spell (what counts as *new*) | **one move window** / one rest period / none (every poke) |
| Δ, "right after" | **one median thread delay** (the bin) / two bins / one rest period |
| Chance test | **co-firing at least 3 times more often than chance, over at least 5 onsets** / z > 2 / none |
| Candidates | **the 8 nearest points (A2's local rule)** / any point within reach / local plus the A2 long-shot share 0.05 |
| H, onward steps | **3**, the depth at which the lean is lost (24–25 Nov probes) / 5 / until a muscle point is reached |
| Strength | **rate / largest rate** (smell: 1/3, 2/3, 1) / a fixed strength of 1, with a chance to sprout that follows the rate / poke count per window, scaled |
| B, budget | **1% of threads per window** (60) / 10 / no cap (decay alone balances) |

**A9, withering of grown threads (draft).** "A grown thread that carries no signal (R5) loses
strength with time constant τ_w, and is removed below a floor. Each time it carries one, it gains
strength up to a cap. The number of grown threads is held near a set share of all threads."

| Number | Options |
|---|---|
| τ_w, withering time | **30 windows** (the own-average span already used) / 100 / 10 |
| Floor, cap | **0.5 and 2** (the learning limits) / 0.1 and 5 / 0 and 2 |
| Balance | **a cap on grown threads, 10% of all threads**, where the oldest unused go first / growth rate matched to the removal rate (an A6-style controller) / per-point degree cap of 2 × k_local |

## 4. Risks

- **Growth follows the background.** Each point fires about 11 times per 213-bin window, so
  within one bin about 5% of all points (about 100) fire "right after" any firing by chance.
  Without the chance test, every onset sprouts about 100 random threads. Even with it, a busy
  network gives false paths.
- **New threads are more mixers.** The probes show the lean is lost because each point adds up
  many inputs. Every grown thread is one more input. Growth may make the loss worse unless grown
  paths are strong compared with the background, and the ports' signal share is high.
- **No side choice.** Paths grow wherever firing flows. Smell left can reach move right as easily
  as move left. Only decay plus credit can select, and credit needs meals (about 6 per life).
- **Runaway activity.** More threads raise activity. A6 then raises thresholds and quiets
  everything, the smell included.
- **Engineering.** Mid-life rewiring means new chords, contacts, split pieces and delay lines.
  Rebuilding only at set moments ("growth fed by food and rest", §3.9) is the safer form.
  Waves on rebuilt lines reset to zero, and that energy loss is recorded.

## 5. Cost

- **Build:** about 5–7 sessions, with full tests (bit for bit when off, resume, energy records).
  - Ports: about 1 session.
  - Sprouting and withering with mid-life rewiring: about 3–5 sessions.
  - Dev probes: about 1 session.
- **Laptop:** each dev probe about 45 min to 1.2 h. Each dev check of lives about 5–8 h, since
  grown threads slow the runs.

## 6. Cheap probes before any build (recommended order)

1. **Ports only, no growth** (about half a session plus 45 min).
   - Smell pokes go only to k = 8 nose points per side; the move is read from 8 muscle points per
     side. Same clamped probe.
   - It tests whether concentrating the signal keeps a lean further in. The smell's share at the
     nose points jumps from about 13% to most of their firing.
2. **Growth replay, no rewiring** (about half a session plus 45 min).
   - Log exact firing times in the clamped probe. Offline, list the threads the A8 rule *would*
     sprout: how many pass the chance test, whether they form chains, and whether chains from
     smell left head toward the left or right muscle points.
   - This measures the background risk before any rewiring is built.
3. **Hand-wired paths from nose to muscle** (the "hand-placed same-side threads" probe, done with
   ports). It shows whether grown paths could carry the lean at all.

If probe 2 shows the chance-tested sprouts are mostly random, A8 needs a stricter test, or the
inhibition result decides first.
