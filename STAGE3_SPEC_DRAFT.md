> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# STAGE3_SPEC_DRAFT.md — Project Sage, Stage 3

**DRAFT — NOT APPROVED. No code.** Started 4 Nov 2026 (the damage ladder, the four-phase test and the mirroring defined the same day; mirroring made exact on 5 Nov; food-side balancing, the recovery phase and energy added the evening of 5 Nov; options on energy, moving, the A6 clash, damage and the block size added late on 5 Nov, §3.15; five of them decided on 6 Nov, with the energy reserve's options and two ideas for later added, §3.16–§3.18; eight decisions of 11 Nov, with options for their numbers, §3.19; the track world, energy written down, digestion, and the live window and video proposals, 18 Nov, §3.20–§3.23) on branch `stage3`, in its own worktree (`~/sage-stage3`), branched from `stage2` at `aaf45dc`.
- Nothing here changes Stage 1 (`CLAUDE.md`, frozen `PREREGISTRATION.md`) or Stage 2a (`STAGE2_SPEC.md`, `STAGE2A_RULEBOOK_DRAFT.md`).
- Stage 2a is closed (18 Nov 2026): official verdict FAIL, and the P3c follow-up also FAIL (`reports/STAGE2A_FOLLOWUP_RUN_2026-11-17.md` on `stage2`). Its physics (A6 and B2) was locked on 7 Nov and is what Stage 3 builds on. `stage2` was merged into `stage3` on 18 Nov so that this branch carries the locked numbers.

Roles and standing rules are those of `CLAUDE.md` §0–§1:
- The author owns the design;
- nothing is authored beyond the approved whitelist;
- no LLM anywhere;
- no natural-language interface built in;
- stop and ask at any ambiguity;
- every decision comes with 2–3 suggestions.

Like Stages 1 and 2, any pass here would show only what the substrate does in this world. It would show nothing about meaning, cognition or consciousness.

## 1. Decided so far (verbatim)

- **28 Oct 2026** (`STAGE2_SPEC.md` §1): "For Stage 3 only: inner regions mirrored left/right so the two outputs are equal."
- **4 Nov 2026** (`STAGE2_SPEC.md` §13):

  > 2b is folded into Stage 3; Stage 3 is built in a separate git worktree/branch while the 2a test runs; a live interaction window is part of Stage 3 (the author designs it; teacher only, never a dictionary; ~2,000 points live).
  >
  > You may start a STAGE3_SPEC draft only (world, hunger, damage ladder, living threads; growth only if needed; mirrored inner regions). No code. 2-3 suggestions per decision.

- **4 Nov 2026, second message** (design session, the author approved; `STAGE2_SPEC.md` §14 on `stage2`):

  > Stage 3 definitions (from the design session, add to STAGE3_SPEC_DRAFT):
  > - Damage ladder: healthy -> distress (low energy) -> damage (a point dies permanently) -> death (Sage can no longer respond; never reloaded). Damage is switched on in Stage 3.
  > - Four-phase test: Sage (1) lives clearly longer (~2x) than the same Sage with learning off, (2) beats a random mover, (3) improves with experience, (4) recovers when conditions get harder.
  > - Mirror the inner regions so the two outputs are equal (trial layout had output_R 117 points vs output_L 219).
  > - Note for later: growth and thread good/bad marks may reshape dense/sparse areas over time (the author's idea).

  From the addendum, a standing rule for every stage: "any evenness or uniformity requirement is an authored choice and must go through the author. Unevenness may be where interesting behaviour comes from." Also: "Death is final."

- **5 Nov 2026** (design session, the author approved; `STAGE2_SPEC.md` §15 on `stage2`):

  > Stage 3: outputs exactly equal (mirrored) on every layout.

- **5 Nov 2026, later** (the author, in chat; `STAGE2_SPEC.md` §16 on `stage2`):

  > Don't mirror the wiring; balance which side food appears on instead.

- **5 Nov 2026, evening** (design session, the author approved; `STAGE2_SPEC.md` §17 on `stage2`):

  > Stage 3 draft (stage3 branch only):
  > - Food sides: option 1 (equal left/right counts per block, random order within each block).
  > - Recovery phase: make food rarer at a declared time; side-switching not used.
  > - The author's equilibrium idea (body and brain keep each other alive; fatigue is the balance shifting): in the draft, firing and moving cost energy, food restores it. Do NOT build a sleep or rest mechanism; report whether a resting state emerges on its own. Give 2-3 suggestions for how energy cost scales with activity, each with what could go wrong.

- **6 Nov 2026** (design session, the author approved; `STAGE2_SPEC.md` §18 on `stage2`):

  > Stage 3 draft decisions (approved):
  > 1. Energy with a lower limit on set-point drift.
  > 2. Fixed energy cost per declared action.
  > 3. A6 option (a): keep A6, report quiet spells; don't build rest in.
  > 4. Firing cost scaled by (all points / living points), so damage never saves energy.
  > 5. Food sides in blocks of 10, measured windows hold whole blocks.
  >
  > NEW, approved in principle — give 2-3 options for each:
  > - Energy RESERVE (the author's idea, like the body's stored fat): active energy + a reserve; hunger = drawing on the reserve. This clashes with decision 1 / L1's single variable: show how to combine them and what whitelist change it needs. The author confirms after.
  >
  > Ideas to RECORD (not decided, for later in Stage 3):
  > - Tiredness shadow: working hard builds a slow fatigue debt that raises energy costs; food does not clear it, only low activity (rest) does, so Sage can learn rest as a second, different fix. Note the clash with A6 (it pushes activity back up). Give 2-3 options for how it could fit.
  > - Growth fed by food and rest (like protein building cells, repair during sleep): link to the growth step.

- **11 Nov 2026** (approved by the author):

  > - input split into mirrored left/right halves; food pokes its side;
  > - move = the output side firing clearly more per window; no clear difference = stay still (no cost);
  > - hunger enters through a midline "body" region, rate capped;
  > - good/bad signal = energy change vs Sage's own recent average;
  > - "ear" and "voice" regions built now, unused until a final Stage 3 sound test (voice feeds back into the ear; sound costs energy);
  > - Stage 4 starts from a Stage 3 survivor;
  > - locked: learning-off lives measured first; every test uses many lives with rules locked beforehand;
  > - a live 3D view of Sage's exact real structure (points, threads, firing, food side, energy tank); watch-only, never influences.

  Options for every number these need, and the gaps they leave: §3.19.

- **18 Nov 2026** (approved by the author; answers to §3.19's open questions):

  > 1. World = a short 1D track. Food appears a few steps away on one side. Each move = one step. Smell (poke rate on that side) grows stronger as Sage gets closer. Reaching the food = eating (energy rises). Food vanishes after a time limit if not reached.
  > 2. The good/bad signal feeds only the thread changes (path valence), never an input.
  > 3. Ear and voice points cost energy like any point, from the start.
  > 4. Any number set from learning-off lives is stated openly as "decided after seeing data".
  > 5. The body region is its own region, separate from the input.
  >
  > Keep your earlier caution: check the "clearly more firing" rule's chance rate on learning-off lives before locking it.
  > Also note from Stage 2a: gentle starts settle slowly, so a life may need a settling period before anything is measured.

- **18 Nov 2026, addendum** (the author):

  > 1. Write down explicitly in the draft: energy is one number outside the network; only eating adds energy; firing, moving and sound cost it; pokes and smell add none. Sage senses energy only through hunger pokes into the body region (more empty → more pokes); after eating, the tank rises, hunger pokes fall, the good/bad signal fires. Flag any part of the draft that contradicts this.
  > 2. New gap: on eating, does energy arrive all at once or gradually (digestion)?
  > 3. Live visual window (already approved): make it professional. Real 3D sphere from the actual structure, firing lighting up, the track with Sage's position and food, the energy tank, hunger level. Watch-only, never influences the run. Propose the design first.
  > 4. Video proof: the viewer can record short clips (e.g. 20–60 s) from real run data, labelled with run id, commit, and whether the run counts. No editing, no cherry-picking: state how each clip's window was chosen. Propose how; build nothing yet.

  Numbers, gaps and proposals: §3.20–§3.23.

- **18 Nov 2026, later** (approved by the author):

  > Decisions:
  > - Track: no ends; food 3 steps; smell linear up to 20/time unit at 1 step; time limit 10 move windows. Report the luck rate (19–34%).
  > - Settled start: 2.5 τ_θ once per layout, saved BEFORE any life; every life starts as a fresh copy of it. Not reloading: no life is ever resumed after death. Lives on one layout are twins, so use several layouts and judge per layout.
  > - Reserve = lower zone of the one tank; "empty" measured from the drifting set-point.
  > - Good/bad signal: energy-based, your recommended never-silent form. Record "stability-based signal" as a later candidate (no formula). Dev check: does a Sage that never eats drift toward silence?
  > - Food energy arrives all at once. Starting G 1.45. No background random pokes: smell and hunger only.
  > - Window + video: as proposed (§3.23); clip windows by the declared rule; clip log; nothing deleted.
  > - Damage "pain" signal: parked, not built.
  > - Fix stale text (A6 target 0.45; Stage 2a closed, FAIL).
  >
  > New, REPORTED ONLY:
  > - Gradient of control: C = I(action ; outcome | context) for (a) smell after a move, (b) food side (must be ~0, honesty check), (c) activity of inner regions. Propose the estimator, the data it needs, and how it's checked on fake data. State plainly: C > 0 shows Sage's actions affect things, not that Sage knows it.
  > - Re-anchoring watch: share of activity in inner vs output regions over time, especially around the "food rarer" switch.
  > - So: save firing per side and per region from the start.
  >
  > Give 2–3 options each, recommended first: trace fade time (≥3 windows); when the next food appears (and what "rarer" means later).
  >
  > Then run the ~3.5 h dev checks (settling, move-rule chance rate, smell levels registering, never-silent drift). Dev only, never counts; own pinned copy.

  Items marked REPORTED ONLY never change Sage or a verdict. Recorded in §3.24–§3.27.

- **19 Nov 2026** (approved by the author; answers to §3.28):

  > 1. Move rule: no threshold. Each move window, the output side that fires more moves Sage one step; an exact tie = stay still (free). Babbling comes from Sage's own fluctuations; no added randomness. Note for later: staying still is now rare (revisit for the tiredness shadow).
  > 2. Baselines: Sage's own learning-off twin (main); plus a random mover matched to Sage's measured move rate.
  > 3. Energy: Sage uses all of it. Points start dying permanently only in the final stretch of the reserve; death at zero (never revived). Give 2–3 options for where that final stretch starts.
  > 4. Good/bad signal stays change-based (quiet during steady starvation; hunger carries the level).
  > 5. The signal's average starts at the resting drain measured during settling.
  >
  > Then: short dev check (never counts, own pinned copy): with the new move rule and learning off, on layouts 101–103: move rate, how often food is found by chance, how long lives last. Build the live watch window + clip recording (§3.23 design): watch-only, real structure, clips from saved frames, labelled, logged, nothing deleted. Show it working on the dev check. Give the author exact, simple steps to open and watch the window. Then STOP and propose the Stage 3 rule book (pre-registration): layouts, number of lives, settling, the four-phase test, pass/fail conditions, luck-fail rates, what's reported only. 2–3 options per open number. Lock nothing.

  Applied in §3.29; the rule-book proposal is `STAGE3_RULEBOOK_PROPOSAL.md`.

- **19 Nov 2026, later** (approved by the author):

  > Decisions:
  > - Tank: start and refill to 3 food units (random mover must still always die; principle stated).
  > - Pass bars: 1.5× lifetime, 1.2× improvement (below the hoped-for effect, chosen from luck-fail, stated openly; replaces "~2×").
  > - Damage starts in the bottom 20% of the reserve; death at zero.
  > - Resting drain = measured average drain during settling, moves included.
  > - ~40 pairs per layout, 3 layouts; recompute on counted learning-off lives before lock.
  >
  > Next: build the learning rule (path valence, approved §16): fading activity trace per thread; the broadcast good/bad signal strengthens or weakens threads in proportion to their trace; bounds so no thread grows without limit or vanishes. Give 2–3 options each (recommended first): trace fade time (≥3 windows), size of change, bounds, and how weakening relates to B2 tired threads.
  > - Develop and test ONLY on dev layouts 101–103; never touch counted layouts. Check it works mechanically (traces, changes, bounds), not tuned to pass the test. Record every number chosen after seeing dev data as "decided after seeing data".
  > - Then a short dev check, learning on vs off (never counts), with the bigger tank. Report lifetimes, meals, move rates, gradient-of-control (reported only). Ask me before anything over 2 h.
  > STOP after that; lock nothing. Commit, push, clean tree.

- **19 Nov 2026, add-on** (the author):

  > 1. Learning trace must be RELATIVE: a thread's trace counts only its activity above its own recent average, so the background hum does not give every thread credit. Give 2–3 options for how "its own average" is measured (recommended first), and test on dev layouts that credit lands on paths from the food-side input to the moving output, not spread evenly.
  > 2. Reported only: check whether groups of points form that fire together consistently around meals or around moves (emergent clusters). Propose a simple method; never build clusters in.
  > 3. Record as parked for Stage 4 (not built): The author's mini-cluster idea (fun = a prediction came close; curiosity; staying active), linked to echo match.

  Applied in §3.30–§3.33.

- **19 Nov 2026, second message** (approved by the author; stage3 worktree, dev only):

  > 1. Learning fix: tie credit to the action. Each move window, a thread's trace grows in proportion to how much it fed the output side that won the move (minus what it fed the losing side), on top of the relative-to-own-average rule. Keep no move threshold. Give 2–3 ways to compute "fed the winning side", recommended first.
  > 2. Settings (decided): trace fade 5 windows; change size 0.1; limits 0.5–2; own average = 30-window running mean; above-average only; learning changes strike strength; tank cap = 3 food units.
  > 3. Damage (bottom 20% of reserve): points die permanently, chosen at random, faster the deeper into that zone; death at zero. Give 2–3 rate options. Build it.
  > 4. Dev check (never counts, own pinned copy), layouts 101–103, enough twin pairs to see a real difference (propose the number and time; ask me if over 3 h). Report: lifetimes on vs off, meals, same-side vs crossed credit (learning-off twins as the control), move rates, gradient of control. Paper-ready figures.
  > Lock nothing. Commit, push, clean tree.

  Applied in §3.34.

- **24 Nov 2026** (approved by the author; stage3 worktree, dev only, never counts):

  > Routine answers (design session): keep "layout reach"; keep the multiplicative push; damage linear at 10% scale.
  > Diagnostic, before any new fix:
  > 1. Measure how much the food-side smell signal reaches each output region (e.g. output firing difference L−R vs smell side, and how it changes with learning on), on layouts 101–103. Is the smell→output link near zero?
  > 2. Explain in plain words why learning-on lives ate more without better-aimed moves (test it; don't guess).
  > 3. Give 2–3 options to fix a weak smell→output link, each with what it changes, whether it's authored (needs whitelist approval), cost in laptop hours, and risk. Include: larger learning steps; growth (sprouting along busy paths, Stage 2b folded into Stage 3); any option you think is better.
  > Ask me before anything over 2 h. Lock nothing. Commit, push, clean tree.

  Applied in §3.35.

- **24 Nov 2026, second message** (approved by the author; dev only, never counts):

  > Approved by the author (24 Nov): run option 1, the ceiling probe. Dev only, never counts, probe never used in a life. Nothing authored beyond the whitelist.
  > Report, in plain words: at each smell level (1×, 2×, 5×) and at ceiling strengths, how much of the food-side lean survives at each step from input to output (where it's lost). Also: would a louder smell alone (a world setting, not Sage) make the outputs lean? Then say which of options 2/3 the result supports, with cost.
  > Lock nothing. Commit, push, clean tree.

  Applied in §3.36.

- **25 Nov 2026** (approved by the author; stage3 worktree, dev only, never counts):

  > 1. Run the wider-limits ceiling probe (strengths 0–5), same setup. Report where the lean is lost, as before.
  > 2. Design options only, build nothing. For each of these, give what it changes, what is authored (needs whitelist), cost in laptop hours, risk, and how a dev probe could test it cheaply first:
  >    a) Inhibition (§17, hook exists): inhibitory points that hold nearby points back, so left and right can suppress each other and amplify a small lean. 2–3 variants.
  >    b) Growth: new threads along paths that carry signal. 2–3 variants, including how to stop it just following the hum.
  >    c) Any combination or better idea you see.
  > Lock nothing. Commit, push, clean tree.

  Applied in §3.37.

- **25 Nov 2026, the author (second message), verbatim:**
  > Approved by the author (25 Nov), stage3 worktree. Dev only, never counts. Nothing authored beyond the whitelist except dev probes named here.
  > 1. Run the inhibition probes a1 (calming points as built) and a2 (local calming: reach limited to nearby points, so left and right hold each other back). ~1.5 h. Report where the lean is lost, as before, and whether moves follow the food.
  > 2. If a2 keeps the lean alive past two hops: run the hand-placed same-side threads probe with a2 on (one small build + ~45 min). If not, stop and report.
  > 3. Design doc only (build nothing), the author's growth design (25 Nov):
  > - Ports: a small fixed set of "nose" points (smell, hunger, ear) and "muscle" points (move L/R, voice); everything else unassigned, roles emerge.
  > - Signal-driven growth: when a new signal first enters at a nose point, new threads sprout from there toward points that fire right after it, then onward from those, building the path step by step. Sprout strength follows signal strength. Separate from busy-point (threshold) sprouting.
  > - Decay: unused new threads wither and are removed; threads that keep carrying signals stay and strengthen. Growth and decay must balance.
  > Compare with your b1/b2, give whitelist wording, 2–3 options per number, cost and risks.
  > Commit, push, clean tree. Write the report into reports/ as usual. Report back short, in plain language.

  Applied in §3.38.

- **25 Nov 2026, the author (third message), verbatim:**
  > Approved by the author (25 Nov), stage3 worktree, dev only, never counts. Nothing authored beyond the whitelist except the dev switches named here.
  > A. Readings R1–R5 in STAGE3_GROWTH_DESIGN are confirmed. Build nothing of growth yet.
  > B. Run cheap probes 1 and 2 from §6, each with and without a2 local calming:
  >    1. Ports only (k = 8 nose points per sense, 8 muscle points per action; your recommended picks). Report lean by hop, output lean, moves toward food.
  >    2. Growth replay, no rewiring: how many sprouts pass the chance test, whether they form chains, and whether chains from smell left head to the left or the right muscle points.
  >    Ask me if the total is over 2 h.
  > C. Paper figures for Sage v1 (saved data only, no new runs). White background, PNG + PDF, consistent colours. No cherry-picking: any example run chosen by a rule stated in the caption; captions say what each figure cannot show; dev data labelled "development run, not counted".
  >    1. A 3D render of one layout + a sketch of one point's interior.
  >    2. Stage 1: tail outcome (dies / slow fade / holds) vs G per size and layout.
  >    3. Stage 1: direct branching ratio vs G per size.
  >    4. Stage 2a: one counted run's firing through settling and tail.
  >    5. Stage 2a P3c: per-point gap between start pairs over time, twin floor (0.37%) marked; main run + follow-up.
  >    6. Stage 3 dev: food-side lean vs hop at smell 1×/5×, with and without local calming.
  >    Save to reports/paper_figures_v1/ with captions.md.
  > Commit, push, clean tree. Write reports into reports/ as usual.
  > Report back short, in plain language.

  Applied in §3.39.

- **26 Nov 2026, the author, verbatim:**
  > Approved by the author (26 Nov), stage3 worktree, dev only, never counts. Nothing authored beyond the whitelist except dev switches.
  > Hypothesis to test (design session): the background hum is too busy (points near their max rate), so extra input can't change their rate and the lean can't pass on. A louder smell only saturates the nose; a quieter background is a different test.
  > Probe: the ports probe, with the left and right noses placed apart (separate centres per half-region, same for muscles), at A6 targets 0.45 / 0.25 / 0.15 (settle each from the dev start; propose the shortest honest settle). Smell 1× and 5×, a2 on and off. Report per target: firing per window, fraction of time points are resting, lean by hop, muscle lean, moves toward food, and whether the hum survives a 1,000-window undriven tail. Ask me if over 2 h.
  > Commit, push, clean tree. Report into reports/ as usual.
  > Report back short, in plain language.

  Applied in §3.40.

- **26 Nov 2026 (second), the author, verbatim:**
  > PROJECT SAGE → Claude Code
  >
  > Approved by the author (26 Nov), stage3 worktree, dev only, never
  > counts. Skip the quiet-probe undriven tails.
  >
  > Hypothesis (design session): the lean dies at the first hop because
  > one nose firing is one input among many to each neighbour.
  > Convergence should fix it: many sources onto the same targets.
  >
  > Probe: hand-wired convergent bundle, locked A6 target 0.45, ports
  > apart (as in the quiet probe), a2 on and off, smell 1× and 5×.
  > From each nose (8 points) build a layered bundle down to its
  > same-side muscle (8 points): each layer of ~8 points receives
  > threads from every point of the previous layer. Propose 2–3 bundle
  > variants (layers, thread count) and the shortest honest settle.
  > Report lean by layer, muscle lean, moves toward food. Also a control:
  > the same number of extra threads wired randomly (not convergent).
  > Ask me if over 3 h. Commit, push, clean tree.
  >
  > Report back short, in plain language.

  The author's answers to the proposals (26 Nov):
  - Scope: "B0 + B3, each with its own control". B0 = all 8 nose points to all 8 same-side muscle
    points; B3 = 3 middle layers of 8 points at 1/4, 1/2 and 3/4 of the way from the nose centre to
    the muscle centre. Estimated 5–8 h with margin.
  - Control: "Same nose sources, random targets", and for B3, "Each thread keeps its source"
    (every bundle thread keeps its source point and gets a random target).
  - Settle: accepted as proposed. Life world, energy held, 50-window chunks; settled when the
    whole network and the points that gained threads each have a rate within ±5% of 0.45 and a
    mean threshold moving < 0.5%; 100–400 windows; not settled by 400 → the probe runs anyway,
    labelled "not settled".
  Applied in §3.41.

- **26 Nov 2026 (third), the author, verbatim:**
  > PROJECT SAGE → Claude Code
  >
  > Approved by the author (26 Nov), stage3 worktree, dev only, never
  > counts. Dev switches only; nothing added to the whitelist yet.
  >
  > Hypothesis (from your bundle report): points can't pass a lean
  > because activation is the max wave at one contact, not a sum, and
  > it ignores sign.
  >
  > Probe: replace the activation rule with summation, 2–3 variants
  > (recommended first), e.g.:
  >  (a) sum of incoming waves over all the point's contacts this step;
  >  (b) a leaky sum over recent steps (like a neuron's membrane);
  >  (c) as (a) or (b) but signed (negative waves reduce activation).
  > Thresholds re-settle via A6 (target 0.45). Run with no bundle, B0
  > and B3 (balanced or one-sided as before), a2 on/off, smell 1×/5×,
  > layouts 101–103, with the random-target controls. Report lean by
  > layer, muscle lean, moves toward food, firing, and whether the hum
  > stays alive. Ask me if over 4 h. Commit, push, clean tree.
  > Also apply the fig1 legend fix.
  >
  > Report back short, in plain language.

  The author's answers to the proposals (26–27 Nov):
  - Scope: "Stage it". Stage 1 = all 3 variants on the plain layouts (settle, a 50-window hum
    check with pokes off, no-bundle probes); bundles and controls later, only on variants worth it.
  - Variants: "τ = 1 bin, (c) signed (b)". (a) u = sum of |p_J| over the point's contacts, strike
    sign = sign of the signed sum; (b) unit-gain leaky sum of |p_J|, τ = one bin, reset to 0 on
    firing, same strike sign; (c) the same leaky sum of signed p_J, firing only on a positive u,
    strike +A.
  - Setup: "Warm start + reuse reach" (thresholds scaled by one shared factor picked from 5-window
    tries at ×2, ×3, ×4; a2 reach records from the built rule).
  - Legend: "I meant the paper figure, not the bundle probe's figure." (fig1 of
    `reports/paper_figures_v1/`.)
  - After the scan showed every summed rule flips between saturated and silent and ×2–4 gives a
    silent network for every rule (27 Nov): "Map the edge first". Per rule and layout, a fine
    factor scan, then 200 windows with A6 from the largest factor that stays alive; report before
    any probes.
  Applied in §3.42.

- **27 Nov 2026 (after the edge map), the author, verbatim:**
  > PROJECT SAGE → Claude Code
  >
  > Approved by the author (27 Nov). Dev only, never counts.
  >
  > 1. Yes: Stage 1 probes on the PLAIN SUM only. Start from each layout's
  >    edge-run end state; settle check, 50-window hum check, then the
  >    no-bundle smell probes (ports apart, a2 on/off, smell 1×/5×).
  >    Report lean by hop, muscle lean, moves toward food, firing, and any
  >    silent stretches.
  > 2. If the lean reaches further than with the built rule, continue
  >    straight to B0 and B3 with their random-target controls (ask me
  >    if that part is over 4 h).
  > 3. Leaky and signed leaky: parked. Note in the report that signed
  >    activation will matter later for inhibition.
  > Commit, push, clean tree.
  >
  > Report back short, in plain language.
  Applied in §3.43.

- **6 Dec 2026, the author, verbatim:**
  > PROJECT SAGE → Claude Code
  >
  > Approved by the author (6 Dec). Three jobs, in this order. Nothing
  > authored beyond the whitelist; dev switches for probes only.
  >
  > JOB 1 — Balanced-settle probe (dev only, never counts). Hold B0/B3.
  >  1. Settle the plain sum WITH a2 on (A6 target 0.45, settle rule as
  >     before, max 400 windows), layouts 101–103, from the plain-sum
  >     settled states.
  >  2. Hum check: 50 windows, no input.
  >  3. No-bundle smell probe, a2 on, smell 1× and 5×: lean by hop,
  >     muscle lean, moves toward food, firing rate, silent windows.
  >  4. If the hum holds on all 3 layouts AND the lean reaches 3+ hops
  >     at a rate within ±25% of target → stop and ask me about bundles.
  >     Otherwise stop and report. Ask me if over 3 h.
  >
  > JOB 2 — Honest demo from REAL saved runs (start while Job 1 runs).
  >  Build a short, professional visual demo (target ~2 min video plus
  >  an offline HTML version) for admission committees:
  >   - Stage 1: the network and a run's firing (counted run).
  >   - Stage 2a: the hum settling and holding after pokes stop
  >     (counted run).
  >   - Stage 3: Sage on its track with food, energy and hunger
  >     (development lives, labelled "development, not counted").
  >  Rules: real unedited runs only; every clip window chosen by a rule
  >  stated on screen; on-screen labels: run id, commit, counted or dev;
  >  a plain caption of what each part shows and does NOT show (no
  >  claims about meaning or consciousness; Stage 1 and 2a are FAILs and
  >  say so). Style like the viewer: dark, warm amber firing. Propose
  >  the storyboard first (short), then build. Save to launch/demo/.
  >
  > JOB 3 — Public launch prep (prepare only; publish nothing).
  >  1. Create a clean public copy in a NEW local folder (fresh git
  >     history, nothing from the private repo's history). Include code,
  >     tests, configs, viewer, docs, reports needed to reproduce; no run
  >     data. Strip personal info (emails, machine details,
  >     personal paths). Never make the private repo public.
  >  2. README from launch/README_DRAFT.md: fill the TODOs (install
  >     command, requirements with tested versions, real repo layout).
  >     MIT LICENSE, author Naveen Kumar Palani.
  >  3. Commits under his official GitHub name with his GitHub no-reply
  >     email (ask him for both; don't guess).
  >  4. Run the full test suite in the public copy.
  >  5. Give him exact steps to create the new public GitHub repo and
  >     push. Don't push yourself.
  >  Also: the PAPER figure fix — reports/paper_figures_v1/
  >  fig1_layout_and_point, panel (a): the legend hides "1 in 6 shown";
  >  move it outside or give it a white background; re-save PNG + PDF.
  >
  > Commit, push (private stage3), clean tree. Reports into reports/.
  >
  > Report back short, in plain language.
  Applied in §3.44.

- **6 Dec 2026 (second message, after the balanced-settle report), verbatim:**

  > PROJECT SAGE → Claude Code
  >
  > Context: the balanced-settle probe (~/sage-stage3\reports\STAGE3_SUM_A2_SETTLE_2026-12-06.md) is accepted. Plain sum settled with a2 holds the hum on all 3 layouts, but the food lean dies 1 hop from the nose at a healthy rate. On 27 Nov, in a near-silent network, the lean travelled 4 hops. Bundles stay on hold.
  >
  > Task A (dev only, never counted, nothing locked, change nothing in Sage's rules):
  > 1. Measure, from existing saved data if possible (otherwise a short re-run on a pinned copy): for points 1 hop from the nose, how big is the extra input from the nose's lean compared with the normal background input those points get from the hum? Give this "whisper vs crowd" ratio per layout, for smell 1× and 5×, with the built (max) rule and the plain sum.
  > 2. Based on that number, propose 2–3 options (at least 1) for how a lean could travel onward while the hum stays at target. For each option: what it changes, whether it would be a new whitelist item, the risk of authoring behaviour (Sage must never become a nose→muscle reflex), and a cheap dev check with its pass rule declared up front, including the luck-fail rate.
  >
  > Task B (design review only, build nothing): The author's idea "warmer feels better". Moving costs energy; a move that makes the smell stronger costs less, in proportion to how much stronger it gets (e.g. −4 away, −3 toward, −2 the next step toward). The design chat suggests putting this only into the good/bad signal (a felt gain), not into the energy tank. Assess: how it would enter the good/bad signal and action credit; whether it can be exploited (e.g. back-and-forth moves) and whether it is potential-based shaping (gain = change in smell); felt-only vs real energy, pros and cons; whether it is worth anything before the lean reaches the muscles (reasoning only, no runs). Give 2–3 suggestions.
  >
  > Task C (dev probe, never counted): The author's idea "the room goes quiet". A brief, whole-body dim, e.g. after the energy drop of a move, during which the background quiets so the smell's lean can travel, then the hum returns to normal. It must hit all points evenly (both muscle sides alike) and must never silence Sage.
  > 1. Propose 2–3 ways to make a brief, even dim (e.g. all thresholds briefly raised, all strikes briefly weaker), and say which fits the existing physics best.
  > 2. Run a cheap probe on the settled plain-sum + a2 state, clamped world, smell 1× and 5×: a few dim depths and lengths, declared before running. Report the lean by hop during and right after the dim, whether it reaches the muscles, moves toward food, and whether the hum recovers fully every time (any silent window = that setting fails). Pass rule and luck-fail rate declared up front.
  > 3. Add one paper-ready figure (lean by hop: no dim vs dim).
  > Do not link the dim to energy in code yet; that is a later decision for the author.
  >
  > Rules: by default there is no authored or hardcoded behaviour, only items the author has explicitly approved. Dev switches are for probes only. Ask before any job over 20 minutes; daytime only. Write the report to ~/sage-stage3\reports\ with a full path. Explain every term in one line.
  >
  > Report back short, in plain language.
  Applied in §3.45.

- **10 Dec 2026, verbatim:**

  > PROJECT SAGE → Claude Code
  >
  > Approved (the author): run the Task C dim probe exactly as declared in ~/sage-stage3\reports\STAGE3_WHISPER_DIM_2026-12-06.md (all 36 runs, built-rule controls included, daytime, Ctrl+C safe). No change to the declared grid, pass rule or readout. "Warmer feels better" (Task B) is parked until the lean reaches the muscles; options 2 and 3 wait for this result.
  >
  > Add, from saved data only (no new long runs): for 1-hop points, how much a point's firing rises per unit of extra input (its response slope). Compare the healthy-hum runs with the near-silent 27 Nov run, plain sum and built rule. Say plainly whether 1-hop points barely react to extra input at a healthy hum (e.g. firing limited by the rest period, or thresholds far from their input), and what that would mean for the dim.
  >
  > Rules: by default there is no authored or hardcoded behaviour, only items the author has explicitly approved. Dev switches are for probes only. Write the report to ~/sage-stage3\reports\ with a full path, with the paper-ready figure. Explain every term in one line.
  >
  > Report back short, in plain language.
  Applied in §3.46.

- **10 Dec 2026 (evening), verbatim:**

  > PROJECT SAGE → Claude Code
  >
  > Approved (the author): run the Task C dim probe now, exactly as declared in ~/sage-stage3\reports\STAGE3_WHISPER_DIM_2026-12-06.md (all 36 runs, built-rule controls included), with the extra column you added before the run (lean counted by firings, share of low-count windows). No change to the grid, pass rule or readout.
  >
  > Start it as a separate background process, so it keeps running if this session closes. Make sure Ctrl+C or a power cut loses no finished run and it can resume. Tell me in one line how to check progress and how to resume it.
  >
  > When it finishes, write the report to ~/sage-stage3\reports\ with a full path and the paper-ready figure. Include what the recorded activation shows: how far 1-hop points' input sits below threshold, and whether firing depends on several strikes arriving together (timing) rather than on how many arrive. Explain every term in one line.
  >
  > Rules: by default there is no authored or hardcoded behaviour, only items the author has explicitly approved. Dev switches are for probes only.
  >
  > Report back short, in plain language.
  Applied in §3.47.

- **12 Dec 2026, verbatim:**

  > PROJECT SAGE → Claude Code
  >
  > Accepted (the author): the dim probe fails as declared (~/sage-stage3\reports\STAGE3_DIM_PROBE_2026-12-10.md). Recorded finding: points have no memory between steps; firing needs several waves landing in the same step (coincidence), so the smell's scattered extra strikes barely change firing.
  >
  > Task (design only, run nothing yet):
  > 1. The author's "sniffing" idea: smell pokes arrive in bunched pulses (rhythmic sniffs) instead of scattered at random, with the same total number of pokes per window. Estimate from the layouts' thread delays how much a bunch spreads out by 1, 2 and 3 hops (does coincidence survive the trip?). Propose a cheap dev probe: sniff rhythm and bunch width options, controls, readout (counted lean by hop, muscles, moves, hum), pass rule and luck rates declared up front, and cost.
  > 2. Compare it briefly with: (B) a short fading memory in each point (leaky activation; why the 27 Nov leaky sum swung and whether a2 + A6 settling would change that), (2) a lower A6 target, (3) random inhibitory points. For each: what it changes, whether it is a new whitelist item, authoring risk, cost.
  > 3. Give 2–3 suggestions on the order to try them.
  >
  > Rules: by default there is no authored or hardcoded behaviour, only items the author has explicitly approved. Sniffing must be even on both sides and set by the world/body, never by the food's direction. Dev switches are for probes only. Write the report to ~/sage-stage3\reports\ with a full path. Explain every term in one line.
  >
  > Report back short, in plain language.
  Applied in §3.48.

- **13 Dec 2026, verbatim:**

  > PROJECT SAGE → Claude Code
  >
  > Approved (the author): run Step 0 exactly as declared in ~/sage-stage3\reports\STAGE3_SNIFF_DESIGN_2026-12-12.md §1c (3 replays, about 16 minutes, no rule changes, each must match its saved run exactly), with the declared reading unchanged. Sniff probe, leaky memory, lower target and inhibitory points all wait for this result.
  >
  > Report which of the three causes it supports (rest/calmed, too small, replacement), and the next step that follows from your declared reading, with 2–3 suggestions. Write the report to ~/sage-stage3\reports\ with a full path.
  >
  > Rules: by default there is no authored or hardcoded behaviour, only items the author has explicitly approved. Dev switches are for probes only.
  >
  > Report back short, in plain language.
  Applied in §3.49.

- **Approved in principle since 21 Sep 2026** (`CLAUDE.md` §1a):
  - **L1:** one internal variable with a set-point that drifts over time (drive);
  - **L2:** a minimal world loop connecting output to input.
- **Open for Stage 3 since 21 Sep** (`CLAUDE.md` §11):
  - the minimal world;
  - the drive set-point;
  - how drive relief changes structure;
  - the four-phase contingency test.
- **Open from the old Stage 2, now part of Stage 3** (`CLAUDE.md` §11):
  - ε for point birth;
  - the sprouting threshold;
  - the forging bias (distance × similarity, with a rare long-shot floor);
  - the pruning rule.

## 2. What Stage 3 would add (my summary, to confirm)

| Part | What it is | Whitelist status |
|---|---|---|
| World | something outside Sage that Sage's outputs change and that reaches Sage's input | L2, in principle |
| Hunger / energy | Sage's one internal variable with a drifting set-point (my reading: L1 is hunger). Since 5 Nov: firing and moving cost energy, and food restores it (§3.14) | L1, in principle |
| Damage ladder | healthy → distress (low energy) → damage (a point dies for good) → death (Sage can no longer respond; never reloaded); switched on in Stage 3 (§3.7) | decided to be on; its rules and numbers need approval |
| Living threads | threads that change with use (from the old 2b) | not yet |
| Growth | new threads or points, only if needed (from the old 2b) | not yet |
| Mirrored inner regions | left/right mirror image of the centres and points, so the two outputs are exactly equal on every layout (decided 4 Nov; "exactly" 5 Nov); wiring not mirrored, food side balanced instead (5 Nov) | covered by A1 (region placement by the designer), but it changes the layout; an evenness choice, made by the author |
| Live window | The author teaches Sage live, at about 2,000 points; teacher only, never a dictionary | presentation and teaching; it must act only through the world |
| Base substrate | Stage 1 + Stage 2a's A6 and B2 | A6 and B2 not approved yet |

## 3. Decisions (suggestions; recommended first)

### 3.1 The substrate Stage 3 builds on

**Settled (18 Nov):** Stage 2a locked A6 and B2 on 7 Nov (A6: target 0.45, τ_θ 10,000, τ_rate 25, floor 0.25, ceiling 4; B2: use 0.5, recovery 3 rest periods; `sage/stage2a_lock.py`) and is closed with verdict FAIL. Stage 3 builds on those locked numbers, at a starting G of 1.45 (decided 18 Nov). The options below are history; they were written while 2a was open.

1. **Build on the 2a dev substrate as it stands** (then A6 target 0.40, B2 base numbers) behind the same switches, and re-check everything once 2a locks. *Recommended:* work can start now, and nothing is counted until 2a is decided.
2. **Wait for the 2a lock.** Reason: no rework. But the 2a test may take several nights.
3. **Stage 1 physics only.** Reason: frozen and approved. But it has no self-steadying, and Stage 2a exists because Stage 1 found no stable edge.

### 3.2 Mirrored inner regions — decided: exactly equal outputs on every layout (5 Nov)

**Decided 4 Nov:** mirror the inner regions so the two outputs are equal. On the seed-0 trial layout at 2,000 points, output_R has 117 points and output_L 219.

The output centres are already mirror images (x = ±0.35). The difference has two causes:
- **The interior centres:** the 6 are drawn at random (fixed region seed 20260921), and every point joins its nearest centre, so a random interior centre near one output takes points from it.
- **The points themselves** are scattered at random. On that layout output_R is also the sparser of the two: about 3.9 points within 2 d_nn, against 6.1 (`reports/STAGE2A_COLLAPSE_2026-11-04.md` on `stage2`).

So mirrored centres alone make the outputs equal **on average** over layouts. Exactly equal outputs on every layout need mirrored points as well.

**Decided 5 Nov** (design session, the author approved; `STAGE2_SPEC.md` §15 on `stage2`): "Stage 3: outputs exactly equal (mirrored) on every layout."
- **So option 2 is out.** Option 1 is the smallest construction that gives exactly equal outputs; option 3 also does.
- **My reading:** option 1, mirrored centres and points with random wiring.
- **Decided 5 Nov, later (the author): the wiring is not mirrored** (option 3 is out). Each layout's random wiring may favour one side, so instead the world balances which side food appears on (§3.3). A wiring-born preference then neither helps nor hurts on average.
- **What follows:**
  - N0 must be even.
  - The points stay uniform in the ball as a whole.
  - The fixed region seed draws only the 3 interior centres on one side.

The options were:
1. **Mirror the centres and the points:** draw 3 interior centres and half the points on one side, then reflect them across x = 0. The wiring stays random. *Recommended:* the two outputs and their regions are exactly equal in size and shape, and no handedness is built into the counts. The wiring needs no new rule.
2. **Mirror the centres only.** Reason: the smallest change. But populations are equal only on average.
3. **Mirror everything, wiring included.** Reason: an exact left/right twin, so any preference must come from the world or the pokes. But the wiring rule's random order and offsets would need a mirrored construction, which is more authored structure.

Any of these changes the layout, so every per-size constant must be re-derived on a new reference geometry: dt, n_ref, bin width, δ and T_fade.

### 3.3 The world (L2)

**Decided 18 Nov: a short 1-D track (close to option 2 below).** Its numbers are in §3.20. The options below are kept as history.

It should be as small as the four-phase contingency test (§3.9) allows.
1. **A two-sided world:** each bin, Sage's left and right outputs are compared. The world answers with input pokes: for example, food appears on one side, and "reaching it" is a declared output pattern. *Recommended:* it matches the two mirrored outputs. (Side-switching between phases is not used: the food side stays balanced, 5 Nov.)
2. **A 1-D line or ring:** the difference between the outputs moves Sage's position; distance to food sets an input poke rate. Reason: a continuous world, closer to a body. But more numbers to declare.
3. **A small 2-D arena.** Reason: richer. But it is larger than "minimal" and costlier to test.

**Food side: balanced (decided 5 Nov, the author).** Food appears on the left and on the right equally often.

**How: decided 5 Nov, evening (option 1).** Equal left and right counts in every block of food events, in a random order within each block, from the world's own random stream.
- **Block size: decided 6 Nov, 10.** The four-phase test's measured windows (§3.11) are declared to hold whole blocks, so every measured stretch is exactly balanced (§3.15 item 5, option 1).
- The random mover and learning-off comparisons (§3.11) get the same food schedule.

The options were:
1. **Equal counts in every declared block of food events,** in an order shuffled by the world's own random stream. The balance is exact in every stretch of a life, and the order still cannot be predicted.
2. **A fair coin for each food event.** The simplest, but it balances only on average.
3. **Strict alternation,** left then right. Sage could learn the pattern instead of where the food is.

### 3.4 How the world reaches Sage, and how Sage acts

**Decided 11 Nov (§3.19):**
- **In:** the input is split into mirrored left/right halves, and food pokes its own side. Hunger comes in through a separate midline body region.
- **Out:** a move is the output side firing clearly more per window. No clear difference means staying still.

The options below are kept as history.

**In:**
1. **World events are extra pokes at input points,** exactly like A5 pokes but with times or rates set by the world. *Recommended:* no new physics. The 2 Nov burst test already measures how Sage answers pokes.
2. **Split the input region into senses** (for example food and hunger), each with its own points. Reason: separate channels. But it is a new region rule.
3. **A positional code across input points.** Reason: richer. But it is a hand-built mapping, close to what the rules forbid.

**Out:**
1. **Firing in output_L minus output_R over a declared window.** *Recommended:* it uses what is already recorded per region.
2. **First side to reach a declared count.**
3. **The ratio of the two sides.**

### 3.5 Hunger (L1)

**Decided 11 Nov (§3.19):** hunger reaches Sage as pokes into a midline "body" region, at a capped rate. This is close to option 1 below, but with its own region instead of a part of the input. The set-point's drift is still open.

My reading: hunger is L1's one internal variable. It rises over time, food lowers it, and its set-point drifts.
- **How it reaches Sage:**
  1. **Only as input:** the further hunger is above its set-point, the higher the poke rate into a declared part of the input. *Recommended:* Sage feels hunger like any other sense, and no physics changes.
  2. **It shifts A6's target** (hungry → more active). Reason: a direct drive. But it is a global, authored modulation that needs its own whitelist entry.
  3. **It gates how fast living threads change** (§3.8). Reason: this is "how drive relief changes structure" in `CLAUDE.md` §11. It can be combined with option 1.
- **How the set-point drifts:**
  1. **A slow, seeded random walk, declared in advance.** *Recommended:* nothing about when it rises is authored.
  2. **A fixed day-like cycle.** Reason: predictable for testing.
  3. **No drift at first,** added once the world works. Reason: one thing at a time.

### 3.6 Drive relief and structure

Eating, which relieves hunger, may change Sage's structure. This item is open in `CLAUDE.md` §11.
1. **Relief consolidates recent use:** living-thread changes from use are provisional and become lasting only if relief follows within a declared time. *Recommended:* it is the one place the drive touches structure, and it is local in time.
2. **Relief changes nothing directly;** only use does. Reason: the fewest rules. But then the world can shape Sage only through what Sage does anyway.
3. **Hunger slows all change.** Reason: simple. But it does not tie change to what worked.

### 3.7 The damage ladder — defined 4 Nov; its rules are open

**Defined:** healthy → distress (low energy) → damage (a point dies permanently) → death (Sage can no longer respond; never reloaded). Damage is switched on in Stage 3.

My earlier three readings (a harm sense, a lesion test, harm to threads) are withdrawn. The definition leaves five decisions.

**1. What "energy" is.** It is not the stored wave energy of Stage 1 (§4.12), which only measures the network's activity. **Decided 6 Nov:** one energy variable, L1's, with a lower limit on its set-point's drift (§3.15 item 1, option 1): distress is energy below a fixed, declared floor. The energy reserve (§3.16) may add a zone or a store to it, not yet decided.
1. **The hunger variable itself (L1):** distress is hunger past a declared level. *Recommended:* one internal variable, as L1 allows, and no second store.
2. **A separate reserve that food fills and firing uses.** Reason: links cost to activity. But it is a second internal variable, beyond L1's "one".
3. **Each point's own reserve.** Reason: local. But it adds many new variables.

**2. When a point dies.**
1. **While Sage is in distress, one point dies every declared interval** (for example every τ_rate), chosen at random from the geometry stream. *Recommended:* the rate of loss depends only on how long distress lasts, and the choice of point is not authored.
2. **The point with the weakest own state dies,** for example the least used, or the one with the most tired threads. Reason: damage where it is weakest. But it is a chosen rule about which part matters.
3. **Each point's chance of dying rises with the depth of distress.** Reason: graded. But it adds a curve to declare.

**3. What a dead point does.**
1. **It never fires again, and its junctions keep scattering,** as a resting point's do now. *Recommended:* the threads through it stay continuous and lossless (`CLAUDE.md` §4.7), so a death removes an amplifier, not a wire.
2. **Its contacts become free ends,** so signals reflect there. Reason: closer to removal. But it changes the line table during a run.
3. **Its threads are cut.**

**4. When Sage is dead** ("can no longer respond"). Death is final, and the run ends there.
1. **A declared test burst gives no response:** for example, 25 extra pokes produce no extra firing beyond T_fade, at every check over a declared span. *Recommended:* it uses the Stage 2a response measure, so "respond" means the same in both stages.
2. **Network-quiet for a declared stretch with pokes on.** Reason: simple. But the poked points still fire, so this needs care.
3. **Fewer than a declared share of points alive.**

**5. What "never reloaded" means.** Every run is one life. *Recommended:* the queue refuses to resume a run from any state saved after its death step. A run resumed after a pause must still equal the uninterrupted run bit for bit, as now, so a pause is not a reload.

Damage needs whitelist approval for its rules and numbers.

### 3.8 Living threads (from the old 2b)

Threads whose properties change slowly with use. Decisions:
- **Which property changes.** It must keep junction scattering lossless (`CLAUDE.md` §4.7):
  1. **The thread's loss α:** used threads lose less, unused ones more, down to a floor. Disuse removes a thread once its loss passes a limit (this is the pruning rule). *Recommended:* it changes only how far a signal carries, leaves the scattering rule and the clock untouched, and gives pruning without a separate rule.
  2. **The thread's stiffness s:** this changes speed and junction weights. Reason: closer to "strength". But it moves delays, so the frozen clock and rounding checks move with it.
  3. **B2's tiredness with a slow, lasting part.** Reason: it reuses a built mechanism. But B2 is short-term by design.
- **What counts as use:**
  1. **Firings that leave through the thread** (the strikes B2 already counts). *Recommended:* local and already measured.
  2. **Energy carried.**
  3. **Firings at both ends close together in time.** Reason: closer to learning rules elsewhere. But it is a pairing rule, which is more authored.
- **Time scale:**
  1. **Slower than A6 (several τ_θ).** *Recommended:* the substrate stays steady while it changes.
  2. **The same as A6.**
  3. **Set from the world's rhythm.**

### 3.9 Growth: only if needed

Growth means sprouting new threads and ε-touch point birth.
1. **Declare "needed" before any run:** growth is added only if the Stage 3 test fails with living threads alone, and the failure is shown to come from missing paths (for example, no path from input to an output under a declared loss). *Recommended:* it matches "only if needed" and cannot be tuned after the fact.
2. **No growth in Stage 3; defer it to a later stage.** Reason: one mechanism at a time.
3. **Include growth from the start** with the `CLAUDE.md` §11 open items. Reason: the old 2b plan. But it adds four open numbers at once.

**Idea for later (6 Nov):** growth fed by food and rest. See §3.18; not decided.

### 3.10 The live interaction window

The author designs it. The constraints already set are:
- teacher only, never a dictionary;
- about 2,000 points live;
- by `CLAUDE.md` §1 rule 3, no natural-language interface and no hand-built mapping.

Speed for reference: at 2,000 points with A6 + B2, a bin takes about 41 ms under load. That is about 24 or more bins, or about 3 time units, per second, so one τ_θ is about an hour live.

Suggestions for the engineering around the author's design:
1. **The teacher acts only through the world,** for example placing food or a harm, or pressing a poke. Every action is logged with its step, so any session replays bit for bit. *Recommended:* the window then cannot become a side channel into Sage, and sessions can be checked.
2. **Live sessions are dev-only and never counted.** Every counted test uses scripted teachers, declared in advance. Reason: a live teacher cannot be pre-registered.
3. **Build it on the existing offline viewer** (vendored three.js) plus a small local loop. Reason: no server, no new dependencies, the same look as the dashboard.

### 3.11 The Stage 3 test: the four-phase test — defined 4 Nov; its measures are open

**Decided 11 Nov (§3.19):** learning-off lives are measured first; every test uses many lives, with its rules locked beforehand.

**Defined:** Sage
1. lives clearly longer (about 2×) than the same Sage with learning off;
2. beats a random mover;
3. improves with experience;
4. recovers when conditions get harder.

My earlier reading (baseline, contingency, reversal, extinction) is withdrawn. Death is final, so each run is one life. The definition leaves six decisions.

**1. Lifetime.** The step of death (§3.7), capped at a declared maximum run length. A life that reaches the cap counts as censored, not as dead.
1. **Compare lifetimes with a survival test that handles censored lives** (log-rank), and a declared ratio of 2 for the medians. *Recommended:* standard for lifetimes, and it handles lives that do not end.
2. **Compare mean lifetimes, capped.** Reason: simple. But the cap biases it.
3. **The share alive at a declared time.**

**2. Learning off.**
1. **The same layout, seed and world, with living threads (§3.8) and drive relief (§3.6) off, and A6, B2 and damage on.** *Recommended:* only learning differs.
2. **Every Stage 3 mechanism off except damage.**
3. **Living threads frozen at their state after a declared time.**

**3. A random mover.** The same Sage, but each action is replaced by a random one, at the same overall rate, from its own random stream. The measure (food found per time, or lifetime) is declared beforehand.
1. **The actions shuffled in time,** with the same count of left and right. *Recommended:* the strictest match.
2. **Actions drawn at random** at the measured left and right rates.
3. **A mover with no Sage at all.** Reason: the simplest baseline. But it says nothing about Sage's own activity.

**4. Improves with experience.** Within one life, the food found per time rises.
1. **The last third of the life against the first third,** with a declared minimum ratio and a significance test. *Recommended.*
2. **A trend over the life** (rank correlation).

A comparison between two lives is not possible: death is final and nothing carries over.

**5. Recovers when conditions get harder. Decided 5 Nov, evening:** at a declared time, food becomes rarer. Side-switching is not used, so the food side stays balanced (§3.3). The measure is whether the food rate returns to a declared share of its earlier level within a declared time.
- **Still to declare:** the time, how much rarer, the share and the recovery time.
- **My reading, to confirm:** "at a declared time" is one step change (the earlier option 1), not a staircase.

**6. Luck-fail.** *Recommended:* every part runs on seeds 1–3, with more lives where a part is a rate. Choose the number of lives so that a good Sage rarely fails by luck, counted across all parts. This is the same lesson as the 2a hold rule (`reports/STAGE2A_RULEBOOK_REVIEW_2026-11-04.md` on `stage2`).

### 3.12 Whitelist items Stage 3 would need

- L1 (hunger) and L2 (world): approved in principle; their numbers would need approval.
- New, not yet approved:
  - living threads (§3.8);
  - drive relief → structure (§3.6), if chosen;
  - the damage ladder (§3.7): decided to be on; its rules and numbers need approval;
  - growth (§3.9), only if needed;
  - energy costs (§3.14, §3.15): a cost per firing scaled to the living share, and a cost per action, decided 6 Nov; their numbers need approval;
  - the energy reserve (§3.16): approved in principle; options 2 and 3 would need L1 amended;
  - the tiredness shadow (§3.17), if taken up;
  - from 11 Nov (§3.19): the input halves and food pokes, the move rule, the body region and its hunger link, the good/bad signal, and the ear and voice regions with their feedback and sound cost. New regions fall under A1 (region placement by the designer), but each rule and number needs approval.
- From Stage 2a: A6 and B2, once approved.
- The live window and the viewer must never influence the simulation except through logged world actions. The live 3D view (§3.19 item 8) is watch-only. It needs no whitelist item, only the test that it changes nothing.

### 3.13 Note for later (the author's idea, 4 Nov): uneven density over time

"Growth and thread good/bad marks may reshape dense/sparse areas over time." This is recorded here, not designed.
- **A starting point:** the 4 Nov density check on `stage2` (`reports/STAGE2A_COLLAPSE_2026-11-04.md`) maps how uneven today's layout already is, and how much A6 evens it out. Any reshaping would be measured from there.
- **Whitelist:** "good/bad marks" on threads would be a new mechanism and need approval. They may fit with living threads (§3.8), as marks that change a thread's loss, and with drive relief (§3.6).
- **Evenness:** by the 4 Nov standing rule, Stage 3 judges no evenness unless the author chooses to.

### 3.14 Energy and equilibrium (the author's idea, 5 Nov)

**Idea (verbatim):** "body and brain keep each other alive; fatigue is the balance shifting."

**Decided for the draft:**
- Firing and moving cost energy, and food restores it.
- **No sleep or rest mechanism is built.** Whether a resting state appears on its own is reported, never built in.

**Open, to confirm:**
- **Is energy L1's one variable?** My reading is yes: hunger is energy below its drifting set-point. Then §3.5's "hunger rises over time" becomes "energy falls with firing and moving", and §3.7 item 1 becomes option 1 drained by activity. The alternative, a second store beside hunger, goes beyond L1's "one variable".
- **What "moving" is in a two-sided world (§3.3 option 1):** my reading is the output act (§3.4 "Out"). In a 1-D world (option 2) it would be the change of position.
- **Options for both, for the A6 clash and for the damage saving:** §3.15.
- **Decided 6 Nov** (§3.15): energy is L1's one variable, with a lower limit on the set-point's drift; a fixed energy cost per declared action (so "moving" is Sage's output action, as suggested); A6 kept as it is, with quiet spells reported and no rest built in; the cost per firing scaled by all points ÷ living points.
- **My reading, to confirm:** with decisions 2 and 4, the cost scaling below is option 1 (a fixed cost per firing, scaled to the living share, plus a fixed cost per action).

**How the energy cost scales with activity.** Every number is declared before any counted run.
1. **A fixed cost per firing, anywhere in Sage, plus a fixed cost per action.** *Recommended:* the simplest; two numbers, and cost is exactly proportional to activity.
   - **Could go wrong:**
     - A6 holds every point's rate near its target, so most of the cost is a steady drain Sage cannot lower, close to "hunger rises with time". A rest state is then hard to reach (see below).
     - Firings caused by the world's own pokes cost energy too, so sensing food costs.
     - Damage makes Sage cheaper: dead points stop firing, so a damaged Sage uses less. It could settle into a damaged-but-cheap state rather than die.
2. **Only firing above a declared background costs** (for example above A6's target rate), plus the cost per action. Reason: the background is like a resting metabolism, and only extra activity costs.
   - **Could go wrong:**
     - The background level is a new authored number, tied to A6's target.
     - Firing just under it is free, so a Sage that never rises above the background pays only for its actions.
     - The rule judges activity network-wide, which no point can sense locally.
3. **Cost grows faster than activity** (for example the square of firings per bin, over a declared window), plus the cost per action. Reason: large in-step waves, the ones that lead to a collapse in Stage 2a (`reports/STAGE2A_COLLAPSE_2026-11-04.md` on `stage2`), cost the most.
   - **Could go wrong:**
     - The curve's shape is authored.
     - One big burst could drain Sage, so a single response to food might be fatal.
     - Pressure against waves could quiet the hum until it goes out, which is death in Stage 2a terms.

**Could go wrong for every option:**
- Too low a cost gives no pressure. Too high a cost kills Sage before it can learn, so the four-phase lives (§3.11) may be too short.
- **A6 works against an emerging rest state.** A6 raises a quiet point's excitability until its rate is back at the target, so a resting state can last only on time scales shorter than A6's. If one is wanted, this is a clash for the author to decide, not something I would change.

**Reporting whether a resting state emerges (report-only; the measure is declared later).** Suggestions:
1. **Stretches of low firing with pokes on** (for example below a declared share of A6's target), with when they happen: after food, at low energy, or at random. *Recommended:* it uses what is already recorded.
2. **Whether energy itself steadies** between meals instead of only falling. Reason: it shows a balance, not just quiet.

### 3.15 Options asked for, 5 Nov 2026, late — decided 6 Nov: item 1 option 1, item 2 option 1, item 3 (a), item 4 option 1, item 5 option 1

**Request (design session, verbatim):**

> Design session — options needed, nothing decided yet. Do not change code or the Stage 3 draft's decisions; add options only.
>
> For each question below, check the design session's suggestion and give your own 2-3 options (at least 1), each with what could go wrong and its cost. The author decides after.
>
> 1. Energy and hunger: one single internal variable, or two? (Design session suggests: one, simpler.)
> 2. "Moving" = Sage's output action? (Design session suggests: yes.)
> 3. The A6 clash: A6 keeps every point at its target rate, so energy pressure can't quiet Sage and no rest state can emerge; firing cost becomes a fixed drain. Design session's options:
>    (a) keep A6 as is and report honestly that rest can't emerge;
>    (b) let low energy lower A6's target, so a hungry Sage quiets itself and spends less (matches the author's equilibrium idea: the body rests first so the brain spends less). Catches: a new authored link that partly builds rest in rather than letting it emerge; lower targets shorten hum life (0.30 held 3/25), so a hungry Sage could fade to death.
>    Give your own options too.
> 4. The "damage saves energy" flaw: dead points don't fire, so damage makes Sage cheaper to run. Give 2-3 options to fix or handle it, keeping death final.
>
> Also, for later: the food-side block size is still open; include 2-3 suggestions.

Nothing decided above is changed here. "Cost" below means new authored numbers, whitelist items, and build or test time.

**Two checks first.**
- **Nothing in this draft links energy to firing.**
  - Energy can reach Sage only through the hunger sense (§3.5), damage (§3.7) and learning (§3.6, §3.8).
  - The recommended hunger sense (§3.5 option 1) pushes the wrong way: a hungry Sage gets more pokes, fires more and spends faster.
  - So, whatever A6 does, a resting state cannot come from energy unless one of these links points toward quiet.
- **A6 fixes the average, not each moment.** A6 holds each point's rate near the target on average over about τ_θ: 10,000 time units, which is about 84,000 bins at 2,000 points, or about an hour live.
  - With a cost per firing, the average spend is fixed, a drain Sage cannot lower. The design session is right here.
  - But quiet spells much shorter than τ_θ are not undone, as long as busier spells make up for them. A resting state of that kind is still possible and can be reported.

**1. Energy and hunger: one variable or two.**
- **The design session's suggestion:** one. I agree, since L1 approves exactly "one internal variable".
- **A catch it does not mention:** hunger is measured from a drifting set-point, but distress and damage (§3.7) need a fixed energy level.

1. **One variable, energy.** *Recommended.* **Decided 6 Nov.**
   - **How it works:** hunger is how far energy is below its drifting set-point; distress is energy below a fixed, declared floor.
   - **Could go wrong:**
     - The set-point can drift down to the floor or below it. Sage is then damaged while it does not feel hungry, so the drift needs a declared lower bound above the floor.
     - What Sage feels and what it spends are one number, so they cannot be tested apart.
   - **Cost:**
     - Stays within L1.
     - About 4–5 numbers: starting energy, the floor, the food value, the drift and its bound.
     - A small build.
2. **One variable, with distress also measured from the set-point** (energy a declared margin below it).
   - **Could go wrong:**
     - The death line drifts. An upward drift can push an unchanged Sage into distress.
     - The drift then becomes a hidden difficulty schedule, tangled with the recovery phase (§3.11 point 5).
   - **Cost:** as option 1, without the bound.
3. **Two variables:** energy (spent by firing and moving, filled by food) and hunger (felt; it rises with time and food lowers it).
   - **Could go wrong:**
     - It goes beyond L1's "one variable".
     - The two can disagree (hungry but full).
     - What Sage feels no longer tracks what it spends, which weakens the author's balance idea.
   - **Cost:** a new whitelist item, about twice the numbers, and more tests.

**2. "Moving" = Sage's output action.**
- **The design session's suggestion:** yes. I agree for the two-sided world (§3.3 option 1, not yet decided). In a 1-D world, moving would be the change of position.
- **Not decided yet:** the output act itself (§3.4 "Out").
- Output firing already costs as firing, so the question is what "moving" costs on top of that.

1. **A fixed cost per declared action,** for example each window where the left-right difference passes a declared margin. *Recommended.* **Decided 6 Nov.**
   - **Could go wrong:**
     - Not acting is free, so Sage might learn to sit still. That could look like rest, but it would come from the action rule's margin, which is authored.
     - If Sage acts in every window anyway, the action cost is just one more fixed drain.
   - **Cost:** one number. §3.4 "Out" must be decided first.
2. **No extra cost:** moving is output firing, already paid for as firing.
   - **Could go wrong:** moving has no cost of its own, so "moving costs energy" holds only in name.
   - **Cost:** nothing new.
3. **A cost that grows with the size of the output difference** (a harder turn costs more).
   - **Could go wrong:**
     - The shape is authored.
     - Equal firing on both sides is free, so not moving is cheap whatever the activity.
   - **Cost:** one number plus the shape.

**3. The A6 clash.**
- **The design session's numbers check out:** at target 0.30, 3 of 25 tails held; at 0.35, 18 of 25; at 0.40, 24 of 25 (`reports/STAGE2A_RESPONSE_2026-10-30.md` on `stage2`).
- **Two corrections,** from the checks above: A6 blocks a lower average, not short quiet spells; and the hunger sense pushes against quiet even without A6.

- **(a) Keep A6 as it is, and report honestly.** *Recommended to start.* **Decided 6 Nov:** keep A6, report quiet spells, build no rest in.
  - **What can still be reported:** quiet spells shorter than τ_θ, and whether they come after meals, at low energy or at random (§3.14 reporting, option 1).
  - **Could go wrong:**
    - Over the long run the answer is "no rest" by construction, and the firing cost is a timer.
    - The author's balance idea is tested only on short time scales.
  - **Cost:** nothing new.
- **(b) Low energy lowers A6's target** (the design session's option). Its two catches hold, and there are two more:
  - **Too slow:** A6 moves thresholds over τ_θ, so a lower target takes effect over about an hour live. It helps only if hunger lasts that long; a faster A6 is untested.
  - **New numbers:** the curve (how far the target falls) and its floor. A floor chosen from the 2a hold results would be fitted to them.
  - **Cost:** a new whitelist link (energy → A6), 2 numbers, and new hold tests at the lower targets (about 3 hours per setting, as for the hold screen).
- **(c) Low energy slows B2's recovery** (mine). Tired threads recover more slowly when energy is low, so a hungry Sage tires sooner and fires less in the short term. It is "fatigue is the balance shifting", using the fatigue mechanism already built.
  - **Could go wrong:**
    - It is still an authored link that builds in part of the quieting, as in (b).
    - Slower recovery deepens the troughs between waves, and deep troughs are how the hum dies (the quick-death finding, `reports/STAGE2A_HOLDRATE_2026-11-05.md` on `stage2`). A hungry Sage could fall silent.
    - A6 still restores the long-run average.
  - **Cost:** a new whitelist link (energy → B2), 1–2 numbers, and hold tests at the slower recovery.
- **(d) A6 stops pushing up while energy is low** (mine). Below a declared energy level, A6 may still calm points but no longer raises their excitability.
  - **Could go wrong:**
    - It does not quiet Sage; it only stops undoing quiet. Given the first check, nothing else may make Sage quiet, so it could change nothing.
    - A6 is so slow that it matters only for long hunger.
  - **Cost:** a new whitelist link, 1 number, and a small build.

**4. Damage saves energy.** A6 keeps the surviving points at their target. So total firing, and with it the firing cost, falls with the share of points that have died.
- **The deeper problem:** the damage ladder can act as a thermostat. Distress kills points, Sage becomes cheaper, and the distress ends. Sage could settle damaged but alive, instead of going down the ladder to death.
- **It also muddies the four-phase test:** a learning-off Sage that loses points early becomes cheaper and may live longer (§3.11 point 1).

Options, all keeping death final:
1. **Scale the firing cost to the living share:** the cost per firing is multiplied by N0 / points alive. **Decided 6 Nov.** *Recommended:* if the survivors keep their rates, which A6 makes them do, a damaged Sage spends the same as a healthy one. It removes the saving exactly, with no new number.
   - **Could go wrong:**
     - A badly damaged Sage's few firings become expensive, which speeds the end. That is probably acceptable, since death is meant to follow damage.
     - It needs the count of living points, a whole-network number. Energy is a whole-network variable already.
     - Just after a death, before A6 catches up, survivors may fire below target, so a short saving remains.
   - **Cost:** no new number, a small build, and a test that spend per bin does not drop after a death.
2. **A fixed upkeep for the whole body,** counted on all N0 points whether dead or alive, beside the firing cost.
   - **Could go wrong:**
     - It only dilutes the saving: the firing share still falls.
     - If the upkeep is large, most of the cost is a timer, which weakens "firing costs".
   - **Cost:** one number.
3. **Leave the physics as it is; handle the flaw in the test and the report.** Report the spend per bin before and after each death, and report the number of points lost alongside lifetime in the four-phase test.
   - **Could go wrong:**
     - The flaw stays: a damaged but cheap Sage can still pass "lives longer".
     - Guarding against that needs a new test rule, a new judgement to declare.
   - **Cost:** no build; a test rule.

**5. Food-side block size (for later; §3.3).** Each size is even, as equal left and right counts need.
1. **10** (the example), with the four-phase test's measured windows (§3.11) declared to hold whole blocks, so every measured stretch is exactly balanced. *Recommended.* **Decided 6 Nov.**
   - **Could go wrong:**
     - Up to 10 meals in a row can fall on one side across a block boundary: 5 at the end of one block, then 5 at the start of the next.
     - A life with fewer than 10 meals is balanced only roughly.
   - **Cost:** nothing to build.
2. **2:** every pair of meals has one left and one right.
   - **Could go wrong:** once the first meal of a pair is known, the second is certain. A Sage that tracked this could learn the pattern instead of the food. (Runs on one side are at most 2 long.)
   - **Cost:** nothing to build.
3. **One block per measured window:** the whole window is balanced, in random order.
   - **Could go wrong:**
     - Within a window it behaves almost like a coin, so long one-sided runs can happen.
     - The number of meals per window must be known in advance, which fails if food timing depends on what Sage does.
   - **Cost:** nothing to build, but the block size is tied to the test's numbers.

### 3.16 The energy reserve (the author's idea, 6 Nov; approved in principle, options for the author to confirm)

**Idea (verbatim):** "Energy RESERVE (the author's idea, like the body's stored fat): active energy + a reserve; hunger = drawing on the reserve."

**The clash:**
- Decision 1 and L1 allow one internal variable: energy, with a drifting set-point, a lower limit on the drift, and distress below a fixed floor.
- A reserve beside active energy looks like a second variable.
- Option 1 below combines them without one; options 2 and 3 need L1 amended.
- Any version needs a cap (the most energy Sage can hold), or eating could store energy without limit. That is one new number.

1. **The reserve is the lower zone of the one energy variable.** *Recommended.*
   - **How it works:**
     - Energy stays one number. Above the set-point it is active energy; between the floor and the set-point it is the reserve; below the floor, Sage is in distress.
     - Hunger is energy below the set-point, which is exactly "drawing on the reserve". That is decision 1 as it stands.
     - The lower limit on the set-point's drift becomes the smallest the reserve can ever be.
   - **Whitelist:** no change; it is L1 as approved in principle. Its numbers need approval.
   - **Could go wrong:**
     - It is mostly a new name. Reserve energy behaves exactly like active energy: it costs the same and is used at once. Nothing in it is "stored" in a slower way.
     - Food fills the reserve first, then the active zone, because energy is one number.
     - An upward drift of the set-point turns active energy into reserve, so Sage becomes hungry without spending anything (as with any drifting set-point).
   - **Cost:** 1 new number (the cap) and nothing to build beyond decision 1.
2. **Two stores, used in order.**
   - **How it works:**
     - Active energy is spent first, and food goes into it up to its cap. Food beyond the cap overflows into the reserve, up to the reserve's cap.
     - Spending takes from active energy until it falls to the set-point, then from the reserve. Hunger is drawing on the reserve.
     - Distress is the reserve empty. The drift's lower limit keeps the set-point above zero.
   - **Whitelist:** L1 amended, for example: "one internal variable with a set-point that drifts over time (drive), plus one passive energy store that the drive draws on. The store has no set-point of its own and reaches Sage only through the drive."
   - **Could go wrong:**
     - Hunger switches on and off at a step rather than gradually.
     - The first bite refills active energy, so hunger stops at once even when the reserve is nearly empty. Sage could eat little and often and never rebuild the reserve.
     - A large reserve hides danger: distress comes suddenly after a long hunger.
   - **Cost:** the L1 amendment, 4–5 numbers (two caps, the set-point and its drift), and a small build.
3. **Two stores with a slow transfer between them** (closest to body fat).
   - **How it works:**
     - Food fills active energy. Energy above a declared level moves into the reserve at a declared rate.
     - When active energy is below the set-point, the reserve releases energy back at a declared rate. Hunger is that release, the drawing on the reserve.
     - Distress is both stores low.
   - **Whitelist:** the same L1 amendment as option 2.
   - **Could go wrong:**
     - Two rates and two levels are authored, and they shape when Sage feels hungry.
     - The release rate limits how fast the reserve can help. A hungry Sage with a full reserve can still fall into distress if it spends faster than the release, which is an authored limit.
     - The slow flows may swing against the meal rhythm.
     - Most numbers to approve and test.
   - **Cost:** the L1 amendment, about 6–7 numbers, a larger build and more tests.

**What I need from the author:** which of 1–3. Options 2 and 3 need the L1 wording confirmed.

### 3.17 Idea for later (6 Nov): the tiredness shadow (recorded, not decided)

**Idea (verbatim):** "Tiredness shadow: working hard builds a slow fatigue debt that raises energy costs; food does not clear it, only low activity (rest) does, so Sage can learn rest as a second, different fix."

**The clash with A6:**
- A6 holds each point's average rate at its target over about τ_θ (about an hour live at 2,000 points), and decision 3 keeps it that way. So Sage cannot lower its average activity.
- Rest can only be quiet spells much shorter than τ_θ, made up by busier spells.
- So the debt could be lowered only by changing when Sage fires (smoother activity, or short rests), not how much. The shadow's time scale must be shorter than τ_θ, or A6 undoes any rest before it pays.

**A second gap: learning a fix needs a signal.**
- In this draft, drive relief (§3.6) comes only from food.
- A lower debt would show only as energy falling more slowly, and so as hunger coming later. With no other signal, Sage may not learn rest at all.
- Any version of the idea needs a decision on this.

How it could fit:
1. **A new slow debt variable.** *Recommended if the idea is taken up.*
   - **How it works:**
     - The debt rises while Sage's firing is above a declared level (for example A6's target rate) and falls only while it is below.
     - Its time scale is declared, shorter than τ_θ.
     - The cost per firing is multiplied by (1 + k × debt). Food does not touch it.
   - **Could go wrong:**
     - It is another internal variable, beyond L1, so it needs a whitelist amendment.
     - The level is authored and tied to A6's target.
     - With the average fixed, the debt mostly measures how bursty Sage is.
     - A large k makes every strong response, including the response to food, expensive.
   - **Cost:** a whitelist amendment, about 3 numbers (level, time scale, k), and a small build.
2. **Reuse B2's tired threads as the shadow.**
   - **How it works:**
     - The cost per firing rises with the threads' mean tiredness. B2 already builds with use, food does not touch it, and it recovers only when threads are quiet.
     - No new internal variable: one link and one number.
   - **Could go wrong:**
     - B2 recovers within about 3 rest periods, so it is a fast shadow, not a slow one.
     - Slowing B2 down would change the physics that every Stage 2a hold rate was measured with.
     - The link reads a whole-network mean.
   - **Cost:** a whitelist link (tiredness → cost), 1 number, and a small build. A slower B2 would need new hold tests.
3. **A debt per point:** each point carries its own slow debt from its own firing, and that point's firings cost more as its debt grows.
   - **Could go wrong:**
     - It adds many new variables (one per point) to every snapshot.
     - A6 holds each point at the target, so per-point debts differ only by how bursty each point is.
     - The whitelist change is the largest of the three.
   - **Cost:** a whitelist amendment, 2–3 numbers, and a larger build.

### 3.18 Idea for later (6 Nov): growth fed by food and rest (recorded, not decided)

**Idea (verbatim):** "Growth fed by food and rest (like protein building cells, repair during sleep): link to the growth step."

**Link:** growth is §3.9: new threads sprouting, and ε-touch point birth, "only if needed". Its options there are not decided.

If the idea is taken up:
- **Fed by food:** growing would cost energy, drawn from the reserve (§3.16). Growth then competes with staying alive, so a hungry Sage grows less.
- **Done during rest:** growth would happen in the quiet spells (§3.15 item 3 (a)). Under A6 these are short (§3.17), so "repair during sleep" could only run in short spells.

**For the author to decide, when it comes up:**
- whether new growth may replace points that died (repair) or only add new ones elsewhere;
- whether "rest" means a measured quiet spell, so that growth waits for one;
- how growth's energy cost is counted, with the living-share scaling (decision 4).

"Death is final" stays: a dead point is never revived, and Sage's death ends the run. Repair would soften damage, so the damage ladder and the four-phase test's lifetime comparison would need checking if growth may replace points.

### 3.19 Decisions of 11 Nov 2026, and options for their numbers (nothing decided here)

The eight decisions are quoted in §1. For each, below are the numbers it needs, with 2–3 options each, recommended first, and what could go wrong. **Nothing here is decided.** Where a decision leaves a gap that is not a number, it is listed at the end as an open question.

Two notes apply throughout:
- **Every number is declared and locked before any counted life.**
- **Any region change moves the layout,** so every per-size constant is re-derived on a new reference geometry (§3.2): dt, n_ref, bin width, δ and T_fade. The new regions also take points from the existing ones.

**1. Input in mirrored halves; food pokes its side.**
- **(a) How the input is split** (a construction choice rather than a number):
  1. **By the mirror plane: x < 0 is the left half, x > 0 the right.** *Recommended:* with mirrored points (§3.2) the halves are exactly equal, and no new region centre is needed. *Could go wrong:* points near the plane sit close to the other half, so a poke can spill across quickly.
  2. **Two region centres, input_L and input_R,** for example at (±0.2, 0, 0.7). *Could go wrong:* it moves every region boundary near the input pole, and adds 2 positions to declare.
- **(b) How strongly food pokes:**
  1. **While food is present, Poisson pokes into its half at r_poke = 20 per time unit,** the Stage 1 and 2a poke rate. *Recommended:* a known level, at which 2a measured the response. *Could go wrong:* if A5's background pokes also stay on at that rate, food is only a doubling on one side.
  2. **The same, at 2 × r_poke.** *Could go wrong:* a stronger signal, but more firing, so more energy spent on sensing.
  3. **A fixed burst of 5 pokes when food appears** (the 2a large-burst size). *Could go wrong:* a single moment Sage must catch. 2a's P2 could not tell such a burst from the background at the 98.1% level.
- **(c) A5's random background pokes in Stage 3:**
  1. **Kept at r_poke, spread evenly over both halves.** *Recommended:* the 2a substrate was measured with them. *Could go wrong:* they cost energy and blur the food signal.
  2. **Off; the world is the only input.** *Could go wrong:* an untested regime. 2a's hold tails ran without pokes, but its settled state was reached with them.
  3. **Kept at half rate.** *Could go wrong:* a new number, also untested.

**2. Move: the output side firing clearly more per window.**
- **(a) Window length:**
  1. **τ_rate in bins (210 at 2,000 points),** the 2a return time. *Recommended:* a poke's effect is over within it (2a, P2). *Could go wrong:* slow, about 25 time units per decision.
  2. **50 bins,** the 2a response-window width. *Could go wrong:* noisier, so more chance moves.
  3. **Tied to the food timing,** for example a tenth of the time food stays. *Could go wrong:* it waits on the food numbers.
- **(b) "Clearly more":**
  1. **The difference exceeds k × √(L + R)** (counting noise), with k = 3. *Recommended:* it scales with activity, and a chance move is rare, about 0.3% per window if counts were independent. *Could go wrong:* firing is not independent (2a showed waves), so the real chance rate is higher, the same lesson as P3c. It needs a learning-off check.
  2. **The same with k = 2.** *Could go wrong:* about 5% chance moves per window even with no signal.
  3. **A ratio: the larger side at least 1.5 × the smaller.** *Could go wrong:* at low counts it fires on noise; at high counts it may never fire.
- **(c) The cost of one move** (6 Nov decision 2: a fixed cost per action), stated against the food value, which is not yet set:
  1. **2% of one food's value.** *Recommended:* small enough that 50 moves cost about one meal. *Could go wrong:* too little pressure to stay still.
  2. **10%.** *Could go wrong:* staying still may become the best plan.
  3. **Equal to the cost of the output side's firing over one window at A6's target.** *Could go wrong:* it ties two numbers together and doubles the cost of output firing.

**3. Hunger through a midline "body" region, rate capped.**
- **(a) Where the body region sits** (its centre is on x = 0, so mirroring keeps it whole):
  1. **(0, +0.6, 0):** on the midline, away from input and outputs. *Recommended:* hunger reaches the outputs only through the network, not by sitting next to them. *Could go wrong:* it takes points from the interior regions, and that count must be reported.
  2. **(0, 0, 0), the centre of the ball.** *Could go wrong:* the centre is the best-connected place, so hunger may dominate the whole network.
  3. **(0, 0, +0.35),** between input and centre. *Could go wrong:* hunger and food mix near the input.
- **(b) How the poke rate depends on hunger:**
  1. **Linear:** 0 at the set-point, rising to the cap at the distress floor. *Recommended:* one shape, and no number beyond the cap. *Could go wrong:* the §3.15 check applies: more hunger means more firing and faster spending, a spiral.
  2. **A step:** the cap whenever energy is below the set-point, otherwise 0. *Could go wrong:* Sage has no sense of how hungry it is.
  3. **Linear, but starting only a declared margin below the set-point.** *Could go wrong:* one more number.
- **(c) The cap:**
  1. **r_poke = 20 per time unit,** the known level. *Recommended.* *Could go wrong:* as strong as food, so Sage may tell them apart only by place, not by strength.
  2. **10.** *Could go wrong:* weaker, so Sage may not feel it over the background.
  3. **40.** *Could go wrong:* a strong drain on energy when hungry.

**4. Good/bad signal: energy change against Sage's own recent average.**
- **(a) The window over which "energy change" is measured:**
  1. **The move window (item 2a).** *Recommended:* the signal and the action share one clock. *Could go wrong:* a meal that arrives late in a window is split between two windows.
  2. **Each bin.** *Could go wrong:* very noisy, since every firing moves it.
- **(b) The time scale of the "recent average"** (an exponential average of the energy change):
  1. **A few meal intervals, for example 3,** declared once the food rate is set. *Recommended:* "better than usual" then means "better than the last few meals". *Could go wrong:* it waits on the food numbers.
  2. **τ_θ (10,000 time units),** A6's time scale. *Could go wrong:* very slow, about an hour live, so early in a life there is no settled average.
  3. **τ_rate (25 time units).** *Could go wrong:* almost no memory, so the signal is nearly the raw change.
- **(c) The form of the signal:**
  1. **The difference: the change minus the average.** *Recommended:* graded, with no new number. *Could go wrong:* its size depends on the food value.
  2. **Its sign only, with a dead zone** (good, bad, or nothing). *Could go wrong:* the dead zone is a new number.
  3. **A ratio.** *Could go wrong:* unstable when the average is near zero.

**5. "Ear" and "voice" regions, unused until a final sound test.**
- **(a) Where they sit** (they must keep the mirror):
  1. **Both on the midline,** for example ear at (0, −0.6, +0.3) and voice at (0, −0.6, −0.3). *Recommended:* opposite the body region, and each stays whole under mirroring. *Could go wrong:* they take points from the interior regions.
  2. **Mirrored pairs** (ear_L / ear_R, voice_L / voice_R). *Could go wrong:* 4 new regions, and "which side" becomes part of sound.
  3. **At the y poles:** ear (0, +0.7, 0), voice (0, −0.7, 0). *Could go wrong:* it clashes with option 3(a)1 for the body.
- **(b) What counts as a sound:**
  1. **The voice region firing above a declared margin over a window,** by the same rule as a move (item 2). *Recommended:* one rule for every act.
  2. **Every voice firing.** *Could go wrong:* the voice is never silent, so sound is constant.
- **(c) How the voice feeds back into the ear:**
  1. **Each sound becomes a burst of 5 pokes into the ear, one move window later.** *Recommended.* *Could go wrong:* two numbers to declare (the delay and the size).
  2. **The voice's firing count in one window becomes the ear's poke rate in the next.** *Could go wrong:* graded, but a loud voice can drive itself through the ear.
  3. **A delay of the median thread delay, and 1 poke per voice firing.** *Could go wrong:* fast enough to set up a voice–ear loop that never stops.
- **(d) The cost of one sound:**
  1. **The same as one move** (item 2c). *Recommended:* all acts cost alike.
  2. **Half a move.** *Could go wrong:* sound becomes the cheap act.
  3. **A cost per voice firing.** *Could go wrong:* it is tied to the voice's rate, which A6 holds steady.
- **(e) Until the sound test:** the world reads no voice and writes no ear. The two regions still fire as part of the network, and that firing costs energy like any other. See open question 3.

**6. Stage 4 starts from a Stage 3 survivor.**
- **(a) Which survivor** (declared before Stage 3's counted lives):
  1. **The first counted life, in a declared order, that reaches the life cap alive.** *Recommended:* nothing is chosen after seeing results. *Could go wrong:* it may not be the best learner.
  2. **The longest-lived; among lives at the cap, the one that found the most food.** *Could go wrong:* picking the best is a choice made on results, so it must be stated openly.
  3. **One survivor per layout,** each chosen by option 1. *Could go wrong:* three starting points for Stage 4, at three times the cost.
- **(b) Which moment:** its saved state at the cap, the only moment every survivor shares. A declared earlier time would be the alternative, and would need that time fixed.

**7. Learning-off lives first; many lives; rules locked first.**
- **(a) How many learning-off lives to measure first:**
  1. **20 per layout, on 3 layouts.** *Recommended:* enough to see the spread of lifetimes, which sets the numbers below. *Could go wrong:* the cost is unknown until the length of a life is known.
  2. **10 per layout.** *Could go wrong:* only a rough spread.
  3. **30 per layout.**
- **(b) The life cap** (the longest any life runs; a life at the cap is censored, §3.11):
  1. **4 × the learning-off median lifetime.** *Recommended:* a Sage that lives 2× longer (the four-phase test) is not cut off. *Could go wrong:* it is set after seeing learning-off data, so it must be stated openly (open question 4).
  2. **3 ×.** *Could go wrong:* tight for the 2× test.
  3. **A fixed length in τ_θ, declared now,** for example 10 τ_θ. *Could go wrong:* it may be far too short or far too long.
- **(c) How many lives per tested condition:**
  1. **From a luck-fail calculation on the learning-off spread,** so that a Sage that truly lives 2× longer fails by luck less than 5% of the time over all parts, as for the 2a hold rule. *Recommended.*
  2. **A fixed 30 per layout.** *Could go wrong:* it may be too few, or wasteful.
- **(d) Layouts:**
  1. **Fresh seeds that have never been run,** for example 20–22. *Recommended:* the mirrored layout is new anyway.
  2. **Seeds 1–3, mirrored.** *Could go wrong:* the same seed builds a different layout once mirrored, so nothing is reused.

**8. A live 3D view of the exact structure; watch-only.**
- **(a) How the view reads Sage:**
  1. **The simulation writes a small frame every declared number of bins (which points fired, energy, food side), and the view only reads those frames.** *Recommended:* one-way by construction. Test: a life with the view on equals the same life with it off, bit for bit.
  2. **The view reads a read-only copy of memory.** *Could go wrong:* harder to prove one-way on Windows.
- **(b) How often it updates:**
  1. **Every 10 bins,** about 2–3 frames per second at 2,000 points (about 41 ms per bin). *Recommended.*
  2. **Every bin.** *Could go wrong:* the writes may slow the run.
  3. **A fixed 10 frames per second, with firing summed between frames.**
- **(c) How much is drawn:**
  1. **Everything: every point, every thread and every region (ear, voice and body included), with no subsampling,** at 2,000 points. *Recommended:* this is "exact real structure". About 3,000 threads, well inside the Stage 1 viewer's caps.
  2. **The same, plus chords and contacts on demand,** off by default as in the Stage 1 viewer. *Could go wrong:* more to draw.
- **(d) The energy tank:** it shows energy, the set-point, the distress floor, the cap (if a reserve is chosen, §3.16) and the food side. These values are already defined, so no new number is needed.

**Open questions these decisions leave (not numbers; for the author).** *All five were answered on 18 Nov (§1): 1 by the track world, 2 "thread changes only", 3 "they cost from the start", 4 "stated openly", 5 "its own region". Item 1(b) above (a fixed poke rate while food is present) is replaced by smell that grows with closeness (§3.20).*
1. **What a move does in the world.** Does moving toward the side where food is mean eating it? Does food wait until Sage moves, or vanish after a declared time? Until this is decided, "food found" in the four-phase test has no meaning.
2. **Where the good/bad signal goes.** It must reach something: the living-thread changes (§3.6, §3.8), an input, or both. As written, it is computed but not used.
3. **Ear and voice before the sound test.** They fire and cost energy in every earlier life. Is that intended, or should their firing be free until the sound test? Free firing would be a special case, which needs approval.
4. **Numbers set from learning-off lives** (the cap, the number of lives): do they count as "decided after seeing data", stated openly as in the 2a rule book §11?
5. **The body region and §3.5.** Confirm that the body is its own region, outside the input, as written. §3.5 option 1 had hunger poke "a declared part of the input".

### 3.20 The track world (decided 18 Nov): options for its numbers (nothing decided here)

**What is decided** (§1, 18 Nov):
- The world is a short 1-D track. Each move is one step.
- Food appears a few steps away, on one side.
- Smell is the poke rate into the input half on the food's side, and it grows as Sage gets closer.
- Reaching the food is eating, and energy rises. Food left unreached vanishes after a time limit.
- **Still in force:** food sides come in blocks of 10, equal left and right, in random order (§3.3, 6 Nov). A move is the output side firing clearly more over a window (§3.19 item 2). Not moving is free; each step costs (6 Nov decision 2).

**Speed, for every cost below.** These are measured from the 2a follow-up, three runs at a time at 2,000 points: about 28 ms per bin, so **1 τ_θ (about 84,000 bins) takes about 0.66 h**. Costs are wall-clock on this laptop with three runs in parallel, **×1.5 margin included**. The mirrored layout with its new regions will change the bin width slightly, so these are estimates.

**How often a mover with no skill reaches food by luck.** This was calculated, not run: a walk that steps left or right at random, starting d steps from the food, within T move windows. It is the floor that "beats a random mover" (§3.11) must clear.

| Food distance d | T = 6 windows | T = 10 | T = 20 |
|---|---|---|---|
| 2 | 45% (always moves) / 27% (moves half the time) | 55% / 38% | 66% / 53% |
| 3 | 22% / 9% | 34% / 19% | 50% / 35% |
| 4 | 13% / 2% | 23% / 8% | 38% / 21% |

**1. Track length.** Food is always placed relative to where Sage is, so the track's length matters only at its ends.
1. **No ends: only the distance from Sage to the food is kept** (an open line). *Recommended:* no wall rule, no wrap rule, and the food side can always be the one the block schedule says. *Could go wrong:* it is not literally "short". Sage can drift far between meals, though nothing depends on where it is. **My reading of "short track", to confirm.**
2. **A line of 21 positions with walls;** a move into a wall does nothing and still costs. *Could go wrong:* near a wall, food on the scheduled side may not fit, so a rule is needed (move the food, or flip its side). Either breaks the exact balance of blocks of 10, or adds an authored rule.
3. **A ring of 16 positions.** *Could go wrong:* the food can also be reached the long way round, and smell needs a "shorter way" rule.
- **Check run before locking:** none.

**2. Food distance** (steps from Sage when food appears):
1. **3 steps, fixed.** *Recommended:* every meal is equally hard; a skill-less mover reaches it 19–34% of the time within 10 windows (table), leaving room to beat it. *Could go wrong:* Sage could learn "step 3 times" instead of following the smell. The smell gradient would then be unused, which the report can show.
2. **2–4 steps, drawn uniformly from the world's random stream.** *Could go wrong:* one more random stream; the meals differ in difficulty, so more lives are needed for the same precision.
3. **2 steps, fixed.** *Could go wrong:* luck reaches food 38–55% of the time within 10 windows, so beating a random mover is a weak test.
- **Check run before locking:** none.

**3. Smell growth** (poke rate into the food's half at distance d; zero at distance 0, because that is eating):
1. **Linear:** rate = r_max × (d_start + 1 − d) / d_start, with r_max = r_poke = 20 per time unit. So at distance 3, 2 and 1 the rate is 6.7, 13.3 and 20. It is 0 if Sage moves further away than the starting distance. *Recommended:* one shape, no new number beyond the known poke level, and every step closer changes the rate by the same amount.
   - *Could go wrong:* at the start distance, the smell (6.7) is weaker than A5's background at r_poke (§3.19 1(c)), so it may not stand out at first.
2. **Inverse:** rate = r_max / d (20, 10 and 6.7 at distances 1, 2 and 3). *Could go wrong:* most of the change comes in the last step, so the far steps carry little information.
3. **Linear, with r_max = 2 × r_poke.** *Could go wrong:* a stronger signal, but sensing costs more energy (every firing costs).
- **Check run before locking (recommended):** check that each smell level changes the output L−R difference at all, on a settled mirrored layout with learning off. About 1 h, and it can share a run with the chance-rate check below.

**4. Time limit** (food vanishes if not reached), in move windows (one window is τ_rate, 210 bins, about 25 time units: §3.19 2(a)):
1. **10 windows** (about 250 time units, about 2,100 bins). *Recommended:* a perfect mover at distance 3 has 7 windows to spare; a skill-less one succeeds 19–34% of the time. *Could go wrong:* if the move rule rarely fires (it is strict), even a good Sage may run out of time.
2. **20 windows.** *Could go wrong:* luck succeeds 35–50% of the time, so skill shows less.
3. **6 windows.** *Could go wrong:* almost no room for one wrong step; it may set too hard a test before anything is learned.
- **Check run before locking:** none for the number. Whether it is fair depends on how often the move rule fires, which the chance-rate check measures.

**5. Settling period** (from Stage 2a: gentle starts settle slowly; at G 1.00, thresholds still drifted 2–4× faster than at G 1.45 after 5 τ_θ). During it, the world runs as in a life (food, smell, hunger pokes, moves). Energy is not counted, damage is off and learning is off, so A6 settles to the same inputs a life will see. Nothing is measured.
1. **2.5 τ_θ, once per layout; every life on that layout starts from the saved settled state,** with its own world and poke seeds. *Recommended:* 2.5 τ_θ is where 2a's settled half began, and one settling serves all lives. **Cost: about 1.7 h for 3 layouts, ×1.5 → 2.5 h.**
   - *Could go wrong:* lives on one layout share their start, so they are less independent. **To confirm:** starting new lives from a pre-life saved state is not "reloading" (§3.7 item 5), since no life has died in it.
2. **5 τ_θ, once per layout** (the full 2a length). **Cost: about 3.3 h, ×1.5 → 5 h.** *Could go wrong:* twice the cost, for a start that was still drifting at G 1.00 in 2a anyway.
3. **2.5 τ_θ for every life.** **Cost: about 1.65 h of compute per life,** so 60 learning-off lives (§3.19 7(a)) take about 33 h with three in parallel, ×1.5 → about 50 h. *Could go wrong:* the most independent lives, but the cost dominates the whole stage.
- **For every option:** report the threshold drift at the end of settling (the 2a P1a measure, limit 5% per τ_θ) and refuse to start lives if it fails. **The starting G is still open** (new gap 1 below).

**The "clearly more firing" chance-rate check (the author's caution kept).**
- **Why:** k = 3 gives about 0.3% chance moves per window only if firing counts were independent. 2a showed waves, so the real rate is higher (the P3c lesson).
- **How:** after settling, run learning-off with the world on, count windows where the rule fires, and compare with the rule's nominal rate. Lock k only after this.
- **Cost:** 1 τ_θ per layout (about 400 windows each), about 0.66 h, ×1.5 → **about 1 h**. It can run right after option 1's settling, with the smell check above.
- **No free preview from saved data:** the 2a runs saved total firing per bin, not firing per side.
- **The numbers chosen from it are "decided after seeing data"** (18 Nov item 4) and are labelled so.

**New gaps and contradictions (for the author):**
1. **The starting G for every life** is not chosen. Stage 2a locked A6 and B2 but measured three starts (1.00, 1.45, 2.00). *My suggestion:* G 1.45, the middle start, which settled to the twin floor. G 1.00 is the slowest to settle.
2. **When the next food appears** (after a meal or after food vanishes) is not set. It sets the meal rate, and so the energy budget. It is also what "food becomes rarer" in the recovery phase (§3.11 point 5) would change. *Options:* a fixed gap of 10 windows (recommended, one number); a random gap from the world stream; at once.
3. **"Food becomes rarer"** can now mean longer gaps (recommended, as above), or a shorter time limit, or a greater distance. Only the first changes how often food appears, which is what the 5 Nov wording says.
4. **Out of date in this draft:** §3.1 still says A6's target is 0.40. Stage 2a locked 0.45 and is closed (18 Nov). The note in the header that "the Stage 2a test continues on `stage2`" is also out of date. *Fixed 18 Nov (the author): both corrected.*
5. **Moving away from food:** on the open line, does food stay where it is when Sage steps away? My reading is yes, it stays until it is eaten or vanishes, and smell falls to 0 beyond the starting distance (option 3.1).
6. **A5's background pokes** (§3.19 1(c)) are still open. They decide whether the weakest smell can be told apart from the background at all.

### 3.21 Energy, written down (the author, 18 Nov addendum)

**The rule, as stated:**
- **Energy is one number, outside the network.**
- **Only eating adds energy.** Firing, moving and sound cost it. Pokes and smell add none.
- **Sage senses energy only through hunger pokes into the body region:** the emptier the tank, the more pokes.
- After eating, the tank rises, hunger pokes fall, and the good/bad signal fires. The good/bad signal goes only to thread changes, never to an input (18 Nov item 2).

**Parts of the draft that contradict it, or need a reading:**
1. **§3.16 options 2 and 3** (two stores) contradict "one number". Only §3.16 option 1 (the reserve as the lower zone of the one number) fits. *Suggest:* close §3.16 on option 1. The author confirms.
2. **§3.7 item 1 options 2 and 3** (a separate store, or one per point) are already out since 6 Nov; they also contradict this rule.
3. **"More empty → more pokes": empty measured from what?** The 6 Nov decision measures hunger from a drifting set-point (hunger = energy below it), and §3.19 3(b) option 1 ramps from 0 at the set-point to the cap at the distress floor. "Emptier" could instead mean measured from the cap (full tank → 0 pokes). *My reading:* from the set-point, as decided on 6 Nov; above the set-point there are no hunger pokes. To confirm.
4. **"The good/bad signal fires" after eating** suggests an event. The recommended form of the signal (§3.19 4(c) option 1: change minus recent average) is never silent: between meals energy falls steadily, so it reads as slightly "bad" all the time, and a meal is a large "good". Both fit "energy change vs recent average"; the event reading needs the sign-and-dead-zone form (option 2) or a rule that it is read only at meals. To confirm.
5. **Firing caused by smell and hunger pokes costs energy** (§3.14). So sensing food and feeling hunger both cost, although the pokes themselves add nothing. This is consistent with the rule, but it means hunger costs energy (the §3.19 3(b) spiral).
6. **The ear and voice cost from the start** (18 Nov item 3). Their firing costs like any other, and a sound costs as an act (§3.19 5(d)) only from the sound test on, when sounds are read.
- Nothing else in the draft adds energy except eating. The damage ladder reads energy but does not change it.

### 3.22 Digestion: does energy arrive all at once or gradually? (new gap, 18 Nov; options only)

**Why it matters for learning:**
- The good/bad signal must reach the thread changes made by the moves that led to food.
- Those changes are only recent marks that fade (§3.6 option 1, "provisional changes become lasting only if relief follows within a declared time").
- The approach to food at distance 3 takes at least 3 move windows, about 75 time units.
- So the question is whether the "good" arrives while the marks of the approach have not faded, and before the marks of whatever Sage does after eating build up.

1. **All at once:** energy rises by the food value at the eating step. *Recommended.*
   - **Effect on learning:** the "good" falls in the window of the meal, right after the last step. The last step's marks are freshest; the first step's are about 3 windows older, so they get the least credit, unless the fade time covers the whole approach (gap below). The signal arrives before any after-meal behaviour has left marks.
   - **Could go wrong:** hunger pokes stop all at once, which is a sudden change in the body region's input. That is a large, sharp event the network may answer with a wave (2a showed bursts can trigger waves).
   - **Cost:** no new number.
2. **Gradually, over one move window** (about 25 time units, at a constant rate). The body-like option.
   - **Effect on learning:** half or more of the "good" arrives after the meal, when Sage may already be doing something else (often staying still). Part of the credit goes to the after-meal behaviour instead of the approach. Hunger pokes fall smoothly.
   - **Could go wrong:** one new number (the digestion time). A meal split across two windows splits the signal too (§3.19 4(a)).
3. **Gradually, over several windows** (for example 3, slow digestion).
   - **Effect on learning:** most of the "good" comes long after the approach. Unless the marks last longer than the digestion, Sage is mostly rewarded for what it does after eating, so it may learn "stay still after eating" instead of "go to food".
   - **Could go wrong:** energy can fall into distress while a meal is still digesting, which is an authored delay between eating and relief.

**A gap this exposes:** the fade time of the thread marks (§3.6, §3.8) is not set, and is not yet a whitelisted mechanism. It must at least cover the approach (≥ d_start move windows) for any option to credit the whole approach. It is a new number for the living-threads decision.

### 3.23 The live visual window and video proof (proposals only; nothing built)

**The live window (approved 11 Nov; design proposed here for the author).** Same look as the Stage 1 viewer and dashboard: dark background, warm amber glow, firing flaring brighter.

- **Main view, left, about 70% of the screen: the 3D sphere.**
  - Every point at its real position, coloured by region (input halves, body, ear, voice, outputs, interior), from the layout file the run itself uses. No subsampling at 2,000 points.
  - Threads drawn as their real paths, faint by default and toggleable; chords and contacts off by default.
  - A firing point flares amber and fades over about half a second; dead points (damage) are shown grey, never removed.
  - Rotate, zoom and pan with mouse and touch, as now.
- **Side panel, right:**
  - **The track:** a horizontal strip with Sage's position, the food (its side and distance), a ring around the food that shrinks as its time limit runs out, and a smell bar on each side showing the current poke rate.
  - **The energy tank:** a vertical gauge with the energy level, the set-point line, the distress floor and the cap.
  - **Hunger:** the body region's current poke rate, from 0 to the cap.
  - **The good/bad signal:** a small trace over the last few windows.
  - **The last move:** left, right or still, with the L and R firing counts of that window and the "clearly more" margin.
- **Bottom strip:** firing per bin and energy over the last few thousand bins.
- **Header:** run id, commit, "counts" or "does not count", bin, time, points alive.
- **How it stays watch-only:** the simulation writes small frames (who fired, energy, hunger, position, food, move) to a file every 10 bins, and never reads anything back. The viewer reads only those frames.
  - *Suggest:* a tiny read-only local server from Python's standard library (localhost only) that serves the frame files; a browser page opened by double-click cannot reliably re-read a growing file on its own.
  - *Test:* a life with the window open equals the same life with it closed, bit for bit.
- **Speed:** at 2,000 points a move window (210 bins) takes about 6–9 s, so an approach to food at distance 3 takes about 20–30 s to watch at live speed.

**Video proof (proposed; nothing built).**
- **Made from saved run data, not from the screen:** every counted life keeps its frame file (about every 10 bins), and the viewer replays from it. A clip is one continuous render of a stretch of frames, recorded in the browser (its built-in recorder, WebM), at a declared speed. No cutting, no joining, no editing.
- **A label burned into every frame:** run id, commit, "counts" or "does not count", layout seed, bin range, the speed (for example "1× live"), and the rule that chose the window.
- **A sidecar file for every clip:** the same label, the frame range, and a checksum of the frame file it came from, so anyone can re-render the clip and get the same picture.
- **How windows are chosen, without cherry-picking.** One of these, declared before the lives run:
  1. **Fixed by rule:** for every counted life, the first meal after settling, the meal nearest the middle of the life, and the last 60 s before death (or before the cap). *Recommended:* the same moments for every life, good or bad.
  2. **At random:** a declared number of windows per life, picked from a declared seed.
  3. **Every one of a kind:** for example every meal in a chosen life. Complete, but long.
- **A clip log:** every clip ever rendered is listed in one log with its rule, and none is deleted. A clip made outside a declared rule is labelled "chosen by hand", never presented as typical.
- **Cost:** frame files for a life of 10 τ_θ at 2,000 points are roughly 100–200 MB before compression. To check once the frame format is set.

### 3.24 The decisions of 18 Nov (later), applied; and the dev values used so far

**Now decided** (§1, 18 Nov, later):
- **Track:** no ends; food 3 steps away; smell linear, up to 20 per time unit at 1 step (6.7 at 3 steps, 13.3 at 2, 20 at 1, 0 beyond 3); time limit 10 move windows.
  - **Luck rate:** a mover with no skill reaches food 19–34% of the time within 10 windows (§3.20). The real rate for a learning-off Sage is measured in the dev checks below.
- **Settled start:** 2.5 τ_θ once per layout, saved before any life; every life starts as a fresh copy of it.
  - This is not reloading: no life is ever resumed after its death.
  - Lives on one layout are twins, so several layouts are used and everything is judged per layout.
- **The reserve** is the lower zone of the one tank (§3.16 option 1; options 2 and 3 are closed). "Empty" is measured from the drifting set-point: no hunger pokes at or above it (§3.21 item 3).
- **The good/bad signal:** energy-based, in the never-silent form (the change per move window minus its own recent average; §3.19 4(c) option 1). It goes only to the thread changes (18 Nov).
  - **Later candidate, recorded only:** a stability-based signal (no formula yet).
- **Food energy** arrives all at once (§3.22 option 1).
- **Starting G:** 1.45.
- **No background random pokes:** smell and hunger are the only input (§3.19 1(c) option 2).
- **The live window and video:** as proposed in §3.23, with clip windows chosen by the declared rule, a clip log, and nothing deleted.
- **A damage "pain" signal:** parked, not built.
- **Stale text fixed:** A6's target is 0.45, and Stage 2a is closed with verdict FAIL (header, §3.1).

**Dev values used in the 18 Nov dev checks.** These are not decided. Each is the draft's recommended option, used only so the checks can run. Any of them may change before a lock.

| Item | Dev value | From |
|---|---|---|
| Input halves | split by the mirror plane x = 0 | §3.19 1(a) option 1 |
| Body, ear and voice centres | (0, 0.6, 0), (0, −0.6, 0.3), (0, −0.6, −0.3) | §3.19 3(a), 5(a) option 1 |
| Move window | 25 time units (213 bins on the mirrored layout) | §3.19 2(a) option 1 |
| "Clearly more" | \|L − R\| > 3 √(L + R) | §3.19 2(b) option 1 |
| Next food | 10 windows after a meal or a vanish | §3.25 item 2 option 1 |
| Energy units | set-point 1, floor 0, one food = 1 | §3.15 item 1 |
| Hunger | linear from 0 at the set-point to a cap of 20 per time unit at the floor | §3.19 3(b), 3(c) option 1 |
| Move cost | 0.02 (2% of a food) | §3.19 2(c) option 1 |
| Signal's recent average | 30 windows (about 3 meal intervals) | §3.19 4(b) option 1 |
| Firing cost (never-eat check only) | set so that, at the settled firing rate, energy falls from set-point to floor in 0.25 τ_θ | dev only |

### 3.25 Options asked for, 18 Nov (nothing decided here)

**1. Trace fade time** (how long the mark a thread gets from recent firing lasts, so a later good/bad signal can still reach it; at least 3 move windows). Marks fade exponentially with this time constant.
- **What is not decided yet:** the thread-change rule itself (§3.6, §3.8) and what a mark is. A fading mark is a new mechanism and needs a whitelist entry.
1. **5 move windows** (125 time units). *Recommended.*
   - At a meal, the marks of a straight 3-step approach are still at 55% (first step) to 82% (last step) of fresh. Activity from 10 windows before is down to 14%.
   - *Could go wrong:* when the move rule fires rarely, an approach takes more than 3 windows. The early steps of a slow approach then get little credit.
2. **3 move windows** (the minimum asked for).
   - The first step of a straight approach keeps 37% at the meal, and credit is sharper.
   - *Could go wrong:* most of the credit goes to the last step, and slow approaches are barely credited.
3. **10 move windows** (the time limit).
   - Every step of any approach that succeeds keeps at least 37%.
   - *Could go wrong:* credit also spreads to wrong steps and to the waiting before the food appeared, so learning is noisier.
- **It interacts with the signal's recent average** (30 windows as a dev value). The fade time should be clearly shorter than that average, so a meal is judged against the times before it, not against itself.

**2. When the next food appears, and what "rarer" means later.**
1. **A fixed gap after each meal or vanish** (10 windows as a dev value). "Rarer" means a longer gap (for example 20 windows). *Recommended.*
   - A faster eater gets more meals per time, so "improves with experience" (food per time, §3.11 point 4) can show.
   - One number, plus the "rarer" number.
   - *Could go wrong:*
     - The timing is predictable, so Sage could learn when food comes, though not where.
     - The number of meals per measured window depends on Sage. Measured windows must hold whole blocks of 10 sides (6 Nov decision 5), so a window would have to be counted in food episodes, not time.
2. **A random gap from the world stream** (for example exponential with a mean of 10 windows, at least 1). "Rarer" means a larger mean.
   - *Could go wrong:* one more random draw, and the meal count per window varies more, so more lives are needed for the same precision.
3. **Food at fixed clock times** (for example every 20 windows, whatever Sage does). "Rarer" means a longer period.
   - *Could go wrong:* a fast eater waits as long as a slow one. Food per time can then barely improve, which weakens §3.11 point 4.
- **Other meanings of "rarer", not recommended:** a shorter time limit or farther food makes food harder to reach, not rarer, which is not what the 5 Nov decision says.

### 3.26 Gradient of control (REPORTED ONLY; a proposal, nothing built)

**What it is:** C = I(action ; outcome | context), the information Sage's action in one move window carries about an outcome after it, beyond what the context already tells. It never changes Sage or a verdict.

**State plainly: C > 0 shows that Sage's actions affect things. It does not show that Sage knows it.**

**The three outcomes:**
- **(a) Smell after a move.**
  - Action A in window t: left, still or right.
  - Outcome O: the change in smell on the food's side from window t to t + 1 (up, same or down).
  - Context X: food present, its side and its distance at t.
  - The world makes smell depend on position, so (a) should be clearly above 0 whenever Sage moves at all. It checks that the measure sees a real effect.
- **(b) Food side (the honesty check).**
  - Outcome: the side of the next food to appear.
  - Sides come from the world's own shuffled blocks, so they cannot depend on Sage's actions. C must be about 0.
  - If it is not, the estimator is biased, and (a) and (c) are not reported.
- **(c) Inner-region activity.**
  - Outcome: firing in the inner regions in window t + 1, in three equal-count bands.
  - Context: inner activity at t (same bands) and whether food is present.
  - *Caution:* the action is itself read from the network, so the same state can both cause the action and persist into t + 1. Conditioning on inner activity at t removes only part of this. (c) is reported as an association given context, not as an effect.

**The estimator:**
- **Counting:** a plug-in estimate on the discrete counts, with the Miller–Madow bias correction.
- **Null:** shuffle A within each context stratum (this keeps how often each action happens in each context), 1,000 times.
- **Report:** C minus the shuffle mean, and the share of shuffles at or above C.
- **Uncertainty and grouping:** a block bootstrap over food episodes; per layout, since lives on one layout are twins.
- **Sample sizes:** the number of windows for each action is always reported. If moves are rare (a strict move rule), C is underpowered, and is reported as such.

**The data it needs** (saved from the start, per 18 Nov): per window, L and R firing, the action, position, food side and distance, smell and hunger poke counts; per bin, firing in every region. All of this is in the dev checks' files now.

**Checks on fake data before any real use:**
1. **No effect:** A and O drawn independently given X. C should be about 0, and at α = 0.05 the shuffle test should flag about 5% of 1,000 fake sets.
2. **A planted effect of known size:** O copies A, with a declared error rate. C should match the exact mutual information within its interval, including when actions are rare.
3. **Confounding only:** A and O both depend on X but not on each other. C should be about 0 once X is conditioned on, showing that the conditioning works.

### 3.27 Re-anchoring watch (REPORTED ONLY)

**What:** the share of firing in the inner regions against the output regions, over the whole life, in blocks of 10 move windows. It is reported two ways: as a share of firings, and per point (the inner regions have more points).

**Around the "food rarer" switch:** the mean share in the 50 windows before against the 50 after, with a block-bootstrap interval per layout.

**Data:** firing per bin per region, saved from the start.

It never changes Sage or a verdict. The 18 Nov dev checks show its baseline (figure in their report).

### 3.28 New gaps from the 18 Nov dev checks (nothing decided here)

These come from `reports/STAGE3_DEVCHECKS_2026-11-18.md`, which is dev only and never counts. Any number set from those results is "decided after seeing data".

1. **The move rule fires more often by chance than the formula says.** With k = 3, the formula assumes independent counts and gives 0.27% of no-food windows. The checks measured 1.0%, 0.5% and 4.5% on the three layouts. L − R varies 1.3–2.1 times more than independent counts would (the Fano factor). Options:
   - (a) keep k = 3 and report the measured chance rate (recommended);
   - (b) k = 4, which gave 0%, 0% and 0.5%;
   - (c) scale the rule by the measured spread, |L − R| > k √(F (L + R)).
2. **The luck rate does not fit a Sage that rarely moves.** The 19–34% luck table assumes a random walk that moves every window. A Sage with learning off moved in only 4.5–10% of windows during settling. It reached 0 of 20 foods in each chance run, and 3–5 of about 50 during settling. The pass test needs a declared luck baseline. Options:
   - (a) a random walk moving at the life's own measured move rate (recommended);
   - (b) learning-off twin lives;
   - (c) the 19–34% table as is.
3. **Energy has no lower bound.** A Sage that never eats goes below the floor and keeps falling, reaching −1.1 to −1.2 by window 200. Hunger is already at its cap of 20 by then. Nothing is decided for what happens at the floor: the life ends, energy is held at the floor, or nothing happens.
4. **The never-silent signal fades during steady starvation.** It is ΔE minus its own 30-window average, so a steady loss soon reads about 0. After warm-up it was negative in only 6–34% of windows. It signals changes, not the level of energy. This needs a decision on whether that is intended.
5. **Small gap: where the signal's average starts.** The average starts at 0, so the first ~60 windows read "bad". Options: start it at the first window's ΔE (recommended), or skip a warm-up.

### 3.29 The decisions of 19 Nov, applied; and where the final stretch starts (options)

**Applied in the dev build** (`sage/stage3.py`, dev only):
- **Move rule:** `move_of(L, R)` has no threshold. L > R steps left, R > L steps right, and an exact tie stays still at no cost. No randomness is added. The §3.28 item 1 options are closed.
- **Death at zero:** energy is checked after every bin and after every move. At zero or below, Sage is dead and the life ends there. It is never revived and no state saved after death is ever resumed (§3.7 item 5).
  - This replaces §3.7 item 4's "a test burst gives no response" options. Death is now an energy event, not a response test.
- **Signal start:** the average starts at minus the resting drain. My reading: the firing cost × the settled firing per window over the last 200 windows (0.5 τ_θ) of settling, firing only, not moves. *To confirm:* "resting" read as "not moving".
- **The good/bad signal** stays change-based, as built.
- **Baselines (for the rule book):**
  - main: each life's learning-off twin (same layout, same settled state, same world seed, learning off);
  - also: a random mover matched to Sage's measured move rate.
- **Point death in the final stretch:** decided in principle, not built. It waits on where the stretch starts (below) and on how fast and which points die (§3.7 item 2, still open).
  - Firing cost is scaled by all / living points (6 Nov), so a death does not change the spend. Lifetimes in the dev lives would not change if it were built.

**Where the final stretch of the reserve starts.** Energy is measured from 0 (death) to the set-point (1 in dev units). Hunger rises linearly over the same range.
1. **The bottom 20% (energy ≤ 0.2 × set-point).** *Recommended.*
   - Hunger is already at 80% of its cap there, so Sage has felt strong hunger for a long time before any damage.
   - At the dev drain, it lasts about 7 windows of moving and firing (about 0.2 / 0.03).
   - *Could go wrong:* the stretch is short, so few points die before death, and damage may hardly show.
2. **The bottom 50%.**
   - Damage starts as soon as Sage is clearly hungry, so it builds up over many windows and is easy to see in the report.
   - *Could go wrong:* a learning Sage that runs low often loses points it needs, so learning and damage get mixed.
3. **The bottom 10%.**
   - Damage only right before death: closest to "death is the last step".
   - *Could go wrong:* almost no time for any damage at all; the damage rung of the ladder may never show.
- **Still open with it:** how fast points die inside the stretch and which ones (§3.7 item 2: one at random every declared interval, recommended), and whether a point already dead stays grey in the watch window (it does, by §3.23).

### 3.30 The learning rule, path valence (dev build, 19 Nov; every number a dev value, nothing decided)

**What is built** (`sage/stage3.py`, `Learner`; the kernel's `thread_gain`). Per thread, at the end of every move window:
- **Activity** x = the strikes sent down the thread in the window. A firing of either host sends one strike down each of the host's connected threads; these are the strikes B2 already counts (§3.8 "what counts as use", option 1).
- **Relative excess** = max(0, x − m), where m is the thread's own recent average (item 2 below). Then m is updated with x. A thread firing at its usual rate gets no excess, so the background hum gives no credit (add-on item 1).
- **Trace** e ← e × exp(−1 / fade time) + excess / x_ref. x_ref is the mean starting average over all threads, one fixed scale for the whole layout, so the size of change (item 3) is a plain number.
- **Credit** = signal × e, with the signal the broadcast good/bad signal of that window (§3.24).
- **Change:** strength ← strength + rate × credit, then held inside the bounds (item 4). The new strength is used from the next bin on.
- **What the strength does:** a thread's strength multiplies every strike sent down it, on top of B2's tiredness (item 5). Waves already on the thread, the junction scattering, the loss and the clock are untouched (`CLAUDE.md` §4.7 stays lossless).
- **Learning off** (the twin): strengths stay at 1, so the physics is the old physics bit for bit (tested). The trace and credit are still computed and recorded: they only read the firing and use no random draw.
- **Tests:**
  - with learning off, a life equals a life without a learner, bit for bit;
  - strength 2 doubles a strike, and strength 2 with B2 at 0.5 gives the unscaled strike;
  - a thread at exactly its own average gets no trace, however big the signal;
  - a trace fades by exp(−1 / fade time) per window;
  - a change equals rate × signal × trace and never leaves the bounds;
  - a resumed learning life equals an unbroken one.

**Options** (recommended first; the dev build uses the first of each):

**0. Which thread property the strength changes** (§3.8 recommended the loss α; I now recommend the strike, for the reasons below; to confirm).
1. **The strike sent down the thread** (a multiplier on A). *Recommended:*
   - it is the quantity B2 already scales, so "weakening" and "tiredness" act on the same thing (item 5);
   - passive waves, scattering, loss and the clock stay exactly as locked.
   - *Could go wrong:* a strong thread's strikes can push the network livelier. A6 pulls thresholds back only over τ_θ, so the firing rate may rise first.
2. **The thread's loss α** (§3.8 option 1): a strong thread loses less, so it carries every wave farther, not only strikes.
   - *Could go wrong:* it changes the attenuation factors during a life, and through them the stored energy and the Stage 2a calibration of B2.
3. **The stiffness s:** it changes speed and junction weights. *Could go wrong:* it moves delays, so the frozen clock and the rounding checks move with it.

**1. Trace fade time** (§3.25 item 1; at least 3 windows).
1. **5 move windows.** *Recommended.* A straight 3-step approach keeps 55–82% of its trace at the meal.
2. **3 windows.** Sharper credit, but the early steps of an approach get little.
3. **10 windows** (the food's time limit). Every step of a successful approach keeps at least 37%, but credit also spreads to wrong steps and to the wait before the food.

**2. How "its own average" is measured** (add-on item 1).
1. **A running average of the thread's own activity over 30 windows** (the signal's own averaging time), started at its value at the end of settling. *Recommended:*
   - a thread is "more active than usual" on the same clock on which energy is "better than usual";
   - it follows slow changes, including those learning itself causes.
   - *Could go wrong:* a thread that becomes busy for good stops earning excess after about 30 windows. That is intended, but it means lasting habits are credited only while they are new.
2. **A fixed average:** the thread's mean activity over the last 0.5 τ_θ of settling, never updated.
   - *Could go wrong:* once learning changes the network, the baseline goes stale. Threads that became busier then earn excess in every window, which is the hum problem again.
3. **A6's own per-point rate estimate** (τ_rate, about 1 window), summed over the thread's two hosts. No new number.
   - *Could go wrong:* this "average" is almost the present, so only bursts shorter than a window count. A slow rise toward the food gives no excess.
- **Also built, to confirm:** only activity above the average counts (rectified), as the add-on says. Activity below the average gives 0, not a negative trace. A signed trace would be the alternative: then a bad signal would strengthen threads that were quieter than usual.

**3. Size of change** (rate: the strength change for a signal of 1 and a trace of 1, i.e. one window at twice the typical thread activity).
- A meal gives a signal of about +1 (one food against the average drain). Reaching a bound from 1 takes one unit of total change.
1. **0.1.** *Recommended:* the principle is that no single meal can carry a thread to a bound. About 10 well-credited meals are needed, about one learning-off life's worth at the 3-unit tank.
2. **0.03:** about 30 meals, longer than a life. *Could go wrong:* safe, but a life may end before anything changes.
3. **0.3:** about 3 meals. *Could go wrong:* one lucky meal dominates; noisy.

**4. Bounds** (no thread grows without limit or vanishes).
1. **Hard bounds [0.5, 2]** (÷2 to ×2), held inside the way A6 holds thresholds inside [floor, ceiling]; the number of threads at each bound is reported every window. *Recommended:* simple, symmetric on a ratio scale, and the weakest thread still carries half a strike.
2. **[0.25, 4]** (÷4 to ×4). *Could go wrong:* a ×4 thread may set off runaway firing before A6 reacts.
3. **Soft bounds in [0.5, 2]:** the change shrinks as a strength nears its bound (strengthening × (2 − s), weakening × (s − 0.5), scaled to 1 at s = 1). Nothing piles up at a bound. *Could go wrong:* one more shape to declare, and late learning is slower.

**5. How weakening relates to B2's tired threads.**
1. **Separate, multiplied:** strike = A × B2 resource × strength. B2 is the short-term tiredness (recovers in 3 rest periods); the strength is the lasting part, changed only by the signal. *Recommended:* the two never interfere, and each can be reported apart.
2. **The strength is where B2 recovers to:** the resource recovers toward the strength instead of toward 1 (§3.8 option 3, "B2 with a slow, lasting part"). *Could go wrong:* it changes the locked B2 rule.
3. **Weakening only through B2:** a bad signal takes away B2 resource (which recovers within rest periods); only strengthening lasts. *Could go wrong:* the asymmetry is an authored choice, and bad outcomes leave no lasting mark.

**Not decided and not built:** a slow drift of every strength back toward 1 (forgetting). Without it, a strength changes only when the signal and a trace meet.

**Whitelist:** this rule needs a whitelist entry with its numbers (§3.12).

**Numbers from dev data:** none so far. Every number above was chosen before the learning dev check ran. Any number later changed after seeing it is "decided after seeing data".

### 3.31 Emergent clusters (REPORTED ONLY; a proposed method, nothing built in)

**Question** (add-on item 2): do groups of points form that fire together consistently around meals or around moves? Nothing in Sage builds or names a cluster. This only looks.

**Proposed method** (from the saved frames: every point's firing in 10-bin steps):
1. **Events:** meals, and moves left and right (each move window's end).
2. **Each point's response:** its firing in a fixed span around each event (for example 2 windows before to 1 after), minus its own mean, divided by its own spread.
3. **Consistent responders:** a point responds to an event type if its mean response is outside what 1,000 surrogates give. In a surrogate the event times are shifted circularly by a random offset, as Stage 1 §5.3 did for event trains. The share of false responders is controlled at 5% (Benjamini–Hochberg).
4. **Groups:** among the responders, correlate their responses across events (point i with point j over the events of one type). Join two points if the correlation is above the 99th percentile of the same correlation in the surrogates. A group is a connected set of joined points.
5. **Report:** the number of groups, their sizes and regions, and whether the same group shows up in the first and second half of a life, or in the twin with learning off.

- **Honesty check:** the same method on the learning-off twin, and on food-side events (which Sage cannot cause), must not find more groups than the surrogates.
- **Could go wrong:** points near the input respond to smell whatever Sage does. Groups found only there are the senses, not learning. So the report splits groups by region.
- **Simpler fallback:** the event-triggered mean firing per region (no grouping), which the saved per-region counts already give.

### 3.32 Parked for Stage 4 (recorded, not built): The author's mini-cluster idea

**Recorded 19 Nov 2026** (add-on item 3). Small clusters whose "fun" is a prediction that came close; curiosity; staying active. Linked to echo match (the Stage 2 own-echo ideas). Parked for Stage 4 (local per-point prediction, `CLAUDE.md` §11). Nothing in Stage 3 builds it; no formula yet.

### 3.33 The decisions of 19 Nov (later), applied; and what they leave open

**Applied:**
- **Tank:** set-point and starting energy 3 food units (`SETPOINT = 3`). Costs unchanged: firing as in the 19 Nov dev lives, move 0.02, food 1. Hunger rises linearly from 0 at 3 to its cap at 0.
  - **Principle:** with no skill, Sage must still always die. The random mover checks this: a median life of about 200 windows and about 10 foods (`STAGE3_RULEBOOK_PROPOSAL.md` §0).
- **Pass bars:** 1.5× lifetime and 1.2× improvement. They sit below the hoped-for effect and were chosen from the luck-fail check; this is stated openly in the rule book.
- **Damage** starts in the bottom 20% of the reserve (energy ≤ 0.6 at tank 3); death at zero.
- **Resting drain:** the measured average drain during settling, moves included: firing cost × firings per window + move cost × moves per window. This closes the §3.29 reading.
- **Lives:** about 40 pairs per layout on 3 layouts, recomputed on the counted learning-off lives before the lock.

**Open, for the author:**
1. **"Refill to 3": is 3 also a cap?** As built, there is no cap above the set-point: a meal always adds 1, so a lucky Sage can bank food (§3.16; `STAGE3_RULEBOOK_PROPOSAL.md` §0 item 3). If "refill to 3" means the tank cannot hold more than 3, a meal above 2 would be partly wasted. The dev check runs with no cap, as the random-mover check did.
   - Options: (a) no cap (as built); (b) cap at 3; (c) cap at 2 × the set-point.
2. **Damage, how fast and which points** (§3.7 item 2). Not built: the dev check has no point death. Firing cost is scaled by all / living points, so energy spend would not change. But dead points would change who fires, so this is a gap in the dev check.
3. **The learning options of §3.30**, items 0–5.

### 3.34 The decisions of 19 Nov (second message), applied; options (recommended first)

**1. Credit tied to the action (built: option 1).** Each move window, per thread:
push = (what its strikes fed the winning output) − (what they fed the losing output), in [−1, 1];
trace ← trace × e^(−1/5) + push × excess / x_ref, excess = activity above the thread's own
30-window running mean (as before). No move threshold: the output side that fired more wins,
however small the margin. A tie (no move) has no winner, so push = 0. The trace can now be
negative: a thread that pushed the losing side is weakened by a meal and strengthened by
hunger. How "fed the winning side" is computed:
1. **Layout reach, halving per hop.** *Recommended, built.* A strike from host a travels toward
   host b (§4.8), so it feeds output X by 0.5^(threads from b to the nearest point of X; 0 inside
   X). Push is this averaged over the window's strikes from both hosts. The 0.5 is the share a
   contact passes to each other line (`CLAUDE.md` §4.7), so it is a principle, not a fit. It
   needs no new state.
   - *Could go wrong:* it counts possible routes, not the routes that were actually active
     downstream that window.
2. **Activity-weighted backtrace.** Each window, an output's firings are shared back over the
   threads that struck those points, in proportion to their strikes, then back again, up to K
   levels. This follows what actually happened.
   - *Could go wrong:* it costs more each window, and K (for example 3) is a new number.
3. **Last hop only.** Only threads with a host inside an output region count (reach 1 there, 0
   elsewhere). The simplest option.
   - *Could go wrong:* credit reaches only the final layer, so threads near the input never
     learn.
- **Reading to confirm:** "on top of the relative-to-own-average rule" is read as push
  multiplying the relative excess: only above-average activity counts, and only by which way
  it pushed. The other reading, excess + push, would keep the non-specific credit that the
  first dev check showed lands equally on both sides. The first build stays available as
  `credit = "activity"`.

**2. Settings (decided, applied):** trace fade 5 windows; change size 0.1; limits 0.5–2; own
average = 30-window running mean; above-average only; learning changes the strike strength
(`thread_gain`, on top of B2). **Tank cap = 3:** a meal above 2 is partly wasted; the waste is
recorded (`food_wasted`).

**3. Damage (built: shape option 1, scale 10%).** Zone = the bottom 20% of the reserve (energy
below 0.6). Depth d = (0.6 − energy) / 0.6, from 0 at the top of the zone to 1 at zero. Each
bin, each living point dies with probability 1 − exp(−h / window_bins), with hazard
h = rate × d^k per window. The dead are drawn at random from their own stream, so damage never
shifts the world's draws. A dead point never fires again; its junctions keep scattering
(§3.7 item 3, option 1, done by pinning its rest counter). Pokes on it are blocked. The firing
cost stays scaled by all / living points (decided 6 Nov). Death is at zero. The shape options:
1. **Linear, k = 1.** *Recommended, built.* The plainest "faster the deeper".
2. **Quadratic, k = 2.** Gentle near the top of the zone, steep near zero.
   - *Could go wrong:* almost all loss comes just before death, so damage would rarely matter
     to a Sage that recovers.
3. **Square root, k = ½.** Front-loaded: loss starts quickly at the top of the zone.
   - *Could go wrong:* brief dips into the zone already cost points.
- **Scale (one number, from a stated principle):** the rate is set so that a Sage falling
  through the whole zone at the resting drain (measured, about 0.03 per window, so about 20
  windows in the zone) loses a declared share of its points by zero. Built: 10% (damage warns;
  most of the network survives a recovery). Options: 10% / 25% / 50%. At 10% and k = 1 the
  rate is about 0.0105 per window at the very bottom.
- **Side effect, reported:** A6 drives a dead point's threshold to its floor (it cannot fire,
  so this changes nothing), which lowers the recorded mean threshold.

**4. The dev check:** dev layouts 101–103, twins on/off, start states reused from the 19 Nov
learning dev check (the top-up holds energy and has learning and damage off, so the new rules
do not touch it). New world seeds (layout × 1000 + 300 + pair). The size is proposed in the
report and asked before running if over 3 h. No number here was chosen after seeing lives
under these rules. The life cap of 400 windows is twice the random mover's median life
(`STAGE3_RULEBOOK_PROPOSAL.md` §0), so a 1.5× effect is not hidden by the cap.

### 3.35 The decisions of 24 Nov, applied

- **Kept (dev values, nothing locked):** credit by layout reach (§3.34 item 1 option 1); push
  multiplies the above-average activity; damage linear in depth, scale 10%.
- **Diagnostics** (no new runs; on the 24 lives of the 19 Nov action-credit check):
  `scripts/stage3_smell_diag_2026_11_24.py`, results in `reports/STAGE3_SMELL_DIAG_2026-11-24.md`.
  The options for a weak smell→output link are listed there, and none is built.

### 3.36 The ceiling probe of 24 Nov, applied

Built and run as `scripts/stage3_ceiling_probe_2026_11_24.py` from the pinned copy `sage-s3dev5`
(be61e9c). Results are in `reports/STAGE3_CEILING_PROBE_2026-11-24.md`. The lean is measured as
half the difference between food-right and food-left windows, so a fixed left/right imbalance
cancels. This was decided after seeing the first readout, where the two sides had unequal
episodes (40 against 20 windows). Nothing is built into Sage, and nothing is locked.

### 3.37 The decisions of 25 Nov, applied

- **The wide-limits probe was run.** Same-side paths were set to 5 and crossed paths to 0, from
  the pinned copy `sage-s3dev6` (`c6efebd`). Results are added to
  `reports/STAGE3_CEILING_PROBE_2026-11-24.md`.
- **Design options for inhibition, growth and combinations** are in
  `reports/STAGE3_DESIGN_OPTIONS_2026-11-25.md`. Nothing is built, and nothing is locked.

### 3.38 The second decisions of 25 Nov, applied

- **Inhibition probes a1 and a2 were run** (pinned `sage-s3dev7`, `739127e`; 12 runs). a2's local
  reach (direct thread neighbours only) is a dev value decided on 25 Nov. Results:
  `reports/STAGE3_INHIBITION_PROBE_2026-11-25.md`. a2 keeps a small lean clearly above zero at 3
  hops (reading written after seeing the data); outputs and moves do not follow the food.
- **The hand-placed-threads probe was not run:** a new geometry needs its own settled start state,
  which puts it at about 3–3.5 h (about 5 h with margin), over the 2 h ask line. Options are in
  the report; it waits for the author.
- **The growth design (ports, signal-driven growth, decay)** is written up as a design only, with
  readings R1–R5 to confirm, draft whitelist wording A7–A9 and options:
  `reports/STAGE3_GROWTH_DESIGN_2026-11-25.md`. Nothing is built or locked.

### 3.39 The third decisions of 25 Nov, applied

- **Readings R1–R5 are confirmed.** No growth is built.
- **Cheap probes 1 and 2 were run.** These are dev runs that never count: pinned `sage-s3dev8` at
  `2f19c1c`, 12 runs, none and a2 at smell 1× and 5×, about 1.3 h. Results are in
  `reports/STAGE3_PORTS_PROBE_2026-11-25.md`.
  - **Ports** (k = 8, nearest the region centres) make the nose lean strongly. The lean is gone
    one hop in, and negative there with a2 at 5×. Muscle points, outputs and moves do not follow
    the food.
  - **Replay:**
    - The recommended A8 numbers sprout nothing.
    - z > 2 at Δ = one bin sprouts above chance at the first step only.
    - No chain reaches a muscle point.
    - The side of each sprout follows the layout, not the food.
  - The report lists six issues with the draft rule for the design session.
- **Paper figures for Sage v1** were made from saved data only, with no new runs, by
  `scripts/paper_figures_v1.py`. They are in `reports/paper_figures_v1/` (PNG + PDF, data,
  captions.md). The captions state each choice rule and what each figure cannot show. The
  Stage 3 figure is labelled "development run, not counted".

### 3.40 The decisions of 26 Nov, applied

- **The quiet-background probe was run, stage 1 of 2** (the author chose "Stage it"). These are
  dev runs that never count: pinned `sage-s3dev9` at `8e6d2e8`, 6 settles and 36 probe runs,
  about 2.6 h. Results are in `reports/STAGE3_QUIET_PROBE_2026-11-26.md`.
- **Accepted on 26 Nov:**
  - Nose and muscle ports at the centroids of their half-regions.
  - The settle rule: 50-window chunks from the dev start in the life world; settled when the
    rate is within ±5% of the target and the mean threshold moved < 0.5%; 100–400 windows; if not
    settled by 400, the probe still runs, labelled "not settled".
- **Results (readings written after seeing the data):**
  - At the locked target, points fire about a quarter of their maximum rate; 27% of points are
    resting at a time.
  - Lower targets make the network bursty, not steadily quiet. 2 of 6 settles (both at 0.15)
    did not settle.
  - The nose lean rises as the background drops, but at every target it is gone or negative
    by 1 hop. Muscle points, outputs and moves do not follow the food.
  - The hypothesis is not supported.
- **Not run: the 1,000-window undriven tails.** They cost about 14 h for 18 tails (with the
  ×1.5 margin), or about 7 h without a2. Waiting for the author's decision.

### 3.41 The second decisions of 26 Nov, applied

- **The convergent-bundle probe was run.** These are dev runs that never count: pinned
  `sage-s3dev10` at `1f1e28e`, 12 settles, 12 reach-record jobs and 48 probe runs, about 6.5 h.
  The quiet-probe tails were skipped, as decided. Results are in
  `reports/STAGE3_BUNDLE_PROBE_2026-11-26.md`.
- **Built for the probe (dev only):** hand-wired bundles B0 and B3 with random-target controls
  (each thread keeps its source). Untouched interiors are kept exactly; waves on unchanged lines
  carry over from the start state; a2 reach is re-measured on each wired layout.
- **Settles:** 11 of 12 settled; 102 B3 did not settle by 400 windows and ran labelled "not
  settled".
- **Results (readings written after seeing the data):**
  - Without calming, no bundle layer, muscle point or output leans toward the food; the first
    bundle layer leans slightly away.
  - With a2, the nose's calming points reach the bundle's first targets. In B0 the food-side
    muscle is held back (lean −0.27 at 1×, −0.48 at 5×), and Sage moves away from the food in
    91–98% of food windows. In B3 the sign alternates by layer and is gone by the muscle.
  - The random-target controls stay at zero everywhere, with moves at chance.
  - The hypothesis (convergence carries the lean) is not supported. A point's activation is the
    largest wave at one contact, not a sum, which may limit convergence (not tested).

### 3.42 The third decisions of 26 Nov, applied (edge map done; probes wait)

- **Activation-rule dev switch built** (`sim.run_steps` act_mode, `Sim.act_mode/act_keep/act_v`;
  default 0 = the built rule, unchanged): 1 sum, 2 unit-gain leaky sum, 3 signed sum, 4 signed
  unit-gain leaky sum. Tests in `tests/test_activation_rule.py`. Not on the whitelist.
- **Paper fig1 legend fix:** both legends moved below their panels, clear of the points.
- **First measurement (layout 101, life world, energy held, 3 windows per factor, dev check):**
  every summed rule flips between a saturated hum (2–3.8× the target) and silence. Sum: ×1.5 →
  2.0×, ×1.75 → silent within 3 windows. Leaky: ×0.7 → 2.2×, ×1 → silent. Signed leaky: ×0.5 →
  2.4×, ×1 → silent. The approved warm start (×2–4) is silent for every rule, so Stage 1 waits.
- **Edge map** (`scripts/stage3_sum_edge_2026_11_27.py`, declared before running): per rule and
  layout, a factor scan (3 windows each), then 200 windows with A6 from the largest alive factor.
- **Edge map result** (27 Nov, dev, `reports/STAGE3_SUM_EDGE_2026-11-27.md`): the plain sum
  holds at the target under A6 on all 3 layouts (last 50 windows 0.99–1.00×, after silent
  stretches of 1–20 windows on 2 layouts; mean threshold about 0.87). The leaky sum swings
  between near-silence and 2–3× and never holds. The signed leaky sum dies after 35–40 windows
  with thresholds on A6's floor (0.25). Stage 1 probes wait on the author's choice of rule.

### 3.43 The plain-sum smell probe (27 Nov; bundles wait for the author's OK)

- Leaky and signed leaky sums are parked. Signed activation will matter later for inhibition.
- **Script** `scripts/stage3_sum_probe_2026_11_27.py`, declared before running:
  - start = each layout's sum edge-run end state, replayed exactly (must match the saved record
    bit for bit);
  - settle check = the quiet probe's rule, at least 50 windows, at most 400;
  - hum check = 50 windows with no world pokes (no-food world, energy held);
  - probes = the quiet probe's clamped world, ports apart, a2 on/off, smell 1×/5×, 76 windows;
  - "reaches further" = in any condition, the furthest hop with pooled lean > 0, z ≥ 3 and
    positive on all 3 layouts is beyond the built rule's (quiet probe at 0.45). Only then do B0/B3
    and their controls follow.

- **Result** (dev, `reports/STAGE3_SUM_PROBE_2026-11-27.md`):
  - Without calming, the same as the built rule: lean gone after 1 hop.
  - With a2, the lean reaches 4 hops (+0.42 → +0.12 at 1×, positive on all 3 layouts), but not
    the muscle. Moves are at chance.
  - But with a2 the summed network is nearly silent: rate about 0.08 against 0.45, and 38–44 of
    76 windows silent.
  - Hum check without input: it died on 101 and 102 and lived on 103.
  - By the declared rule the lean reaches further, so B0/B3 are next. Estimated at 5–8 h with
    margin, so it waits for the author's OK.

### 3.44 The 6 Dec jobs (done; public release waits for the author's GitHub identity)

- **Job 1, balanced-settle probe** (`scripts/stage3_sum_a2_settle_2026_12_06.py`, declared before
  running):
  - plain sum with a2 on, settled from the plain-sum settled states by the quiet probe's rule (at
    least 100 windows, at most 400);
  - hum check of 50 windows with no world pokes, a2 on;
  - a2 probes at smell 1× and 5×.
  - Decision rule:
    - the hum holds on a layout if none of its 50 windows is silent (< 0.1× target);
    - "3+ hops" uses the plain-sum probe's reach rule;
    - "rate within ±25%" = pooled probe rate in [0.75, 1.25] × 0.45.
    - Ask about bundles only if the hum holds on all 3 layouts and one smell condition meets both.
  - B0/B3 on hold.

- **Job 1 result** (dev, `reports/STAGE3_SUM_A2_SETTLE_2026-12-06.md`):
  - A bug in the first run: its settle and hum check used B1's wide reach, not a2. It was fixed
    and the job re-run; the first output is kept, labelled.
  - Settled with a2, the hum holds on all 3 layouts and the probe rate is on target (0.47).
  - But the lean stops at the nose: 1 hop about 0 at 1× and −0.058 at 5×; muscle about 0; moves
    43–44%.
  - Decision rule: no 3-hop reach, so stop and report, no bundles.
  - Reading: the 4-hop reach of 27 Nov came from near-silence.
- **Job 2:** demo video and offline page from real saved runs (`reports/DEMO_2026-12-06.md`,
  `launch/demo/`).
- **Job 3:** public copy built by `launch/public_copy.py`; steps in
  `launch/PUBLIC_RELEASE_STEPS.md`. Its commit waits for the author's GitHub name and no-reply
  email. Nothing published.
- **Paper fig1:** legends on a white background; PNG + PDF re-saved.

### 3.45 The second 6 Dec message, applied (Task C probe waits for the author's OK and daytime)

- **Report:** `reports/STAGE3_WHISPER_DIM_2026-12-06.md` (dev only, never counts; nothing locked).
- **Task A1** (saved data only, `scripts/stage3_whisper_2026_12_06.py`):
  - At a healthy hum, the whisper is 0.19–0.21 of the crowd at smell 1× and 0.37–0.39 at 5×,
    with both the built rule and the plain sum.
  - In the near-silent run of 27 Nov it was 0.82 / 1.21, and the lean reached 4 hops.
  - Not a clean dividing line (reading after seeing the data).
- **Task A2 options:** (1) a brief, even dim; (2) a lower A6 target; (3) random inhibitory points.
  Each has a dev check, a pass rule and luck figures. Nothing is built for 2 or 3.
- **Task B:** design review only. Advice: wait. If adopted: felt-only, potential-based
  (symmetric change in smell from the move alone, potential 0 once the food is gone), as an
  explicit whitelist item, with a matched shaping-off condition.
- **Task C:**
  - Dev switch `dim_raise` in `sage/sim.py`: every point's threshold + D × its own; 0 by default
    and bit-identical at 0. Tests in `tests/test_dim_switch.py`.
  - Probe script `scripts/stage3_dim_probe_2026_12_06.py`, declared and smoke-tested.
  - The grid was moved after the smoke run to dims the hum survives (+10% / +25% for 5 / 10
    bins). The change is labelled.
  - The real run (36 runs, about 2.5–3 h, up to 4 h) waits for the author's OK and daytime. The
    dim is not linked to energy.

### 3.46 The 10 Dec decisions, applied

- **Task B ("warmer feels better") is parked** until the lean reaches the muscles. Options 2
  (lower A6 target) and 3 (random inhibitory points) wait for the dim result.
- **Response slope** (saved data only, `scripts/stage3_slope_2026_12_10.py`,
  `reports/STAGE3_SLOPE_2026-12-10.md`):
  - At a healthy hum, 1-hop points add about 0.01–0.02 firings per extra nose strike at 1×, and
    slightly fewer at 5×.
  - Not limited by the rest period (27% of ceiling). Not A6 catching up within a food episode.
  - Near-silent: about 0.04 at 1×.
  - The 27 Nov "4 hops" was mostly an artefact of the window-averaged lean index at low counts.
    Counted by firings, it is +0.15, +0.07, +0.02, +0.01 at 1–4 hops (1×). A reading after seeing
    the data.
- **Dim probe:** runs as declared. One extra readout (not in the pass rule) was added before the
  run: the lean counted by firings, with the share of low-count windows. Pinned copy
  `sage-s3dev15`. The author starts it in daytime.

### 3.47 The dim probe, run (10 Dec evening)

- **Run:** all 36 runs as declared, from the pinned copy `sage-s3dev16` (commit 96d0708: a
  power-cut-safe save and the end-of-run thresholds saved; nothing else changed), 20:04–22:00 on
  10 Dec. All 12 controls identical to their saved runs.
- **Result: no setting passes** (pass needs 3 hops with the hum holding). Best reach: 2 hops, right
  after the strongest dim (+25%) for 10 bins, at both smells; that setting broke the hum at 5×
  (one window did not recover). Counted by firings, that 2-hop lean is real (+0.16 at 1×, +0.19
  at 5×). No setting reached the muscles or moved the body toward food.
- **Activation readout** (`scripts/stage3_activation_2026_12_10.py`; readouts chosen after the probe,
  labelled; step-by-step replay of the 6 smell-1× controls, each identical to its saved run):
  1-hop input sits far below threshold (median 31% plain sum, 21% built rule); firing comes from
  rare same-step pile-ups. Plain sum: about 70% of firings needed 5+ waves arriving in the same step.
  Built rule: about 76% needed only one wave. The amount arriving over the previous bin hardly
  predicts firing (AUC 0.63–0.66 plain sum, 0.36–0.38 built rule).
- Report: `reports/STAGE3_DIM_PROBE_2026-12-10.md`. Options 2 and 3 and Task B stay waiting for
  the author.

### 3.48 The 12 Dec task, applied (design only; nothing run)

- Report: `reports/STAGE3_SNIFF_DESIGN_2026-12-12.md`; wiring estimate:
  `scripts/stage3_sniff_estimate_2026_12_12.py`. No engine step was taken.
- **Estimate:** the first arrivals of a perfect one-step sniff spread over about 20, 290 and 350 steps
  at 1, 2 and 3 hops; 20%, 14% and 13% of reached points have 2+ same-side suppliers; two strikes
  land in the same step 0–3% of the time. Sniffing alone is unlikely to reach 3 hops.
- **Caution on the recorded finding:** the 10 Dec "waves needed" count cannot tell several strikes from
  one strike plus ripples. Three causes stay open: rest or calming, strikes too small, replacement.
- **Proposed, waiting for the author:** step 0 (a replay of 3 saved controls with firing times, about
  11 minutes), then the small sniff probe or leaky + a2, depending on the cause. The lower target
  lost its saved evidence when counted by firings. Inhibitory points need two rule changes.

### 3.49 Step 0, run (13 Dec)

- 3 replays, all identical to their saved runs (pinned copy `sage-s3dev18`, commit 81acbb5). Report:
  `reports/STAGE3_STEP0_2026-12-13.md`.
- **Cause:** mainly strikes too small alone (70% of poke strikes reach a free 1-hop point and fire nothing
  extra), then rest (20%) and calming (44% of free strikes, about half as effective). Replacement: 4%.
- **Declared pair test passes:** a pair within 8 steps beats two lone strikes by +0.10 (z = 5.6, all 3
  layouts). By the declared reading the sniff probe is next.
- **Seen after the data:** at 1 hop, points that only receive nose strikes gain (+0.04 counted lean)
  and points a calming nose point reaches lose (about −0.12); they cancel. Without a2 the 1-hop
  lean is still only about 0.01.
- **Waiting for the author:** the sniff screen (9 runs, 50 minutes with margin), the full small probe, or
  leaky + a2. Open design question: calming points among the nose points.

## 4. Not in this draft

- No counted code. Since 18 Nov, a dev build exists (`sage/stage3.py`, dev only, never counts) for the dev checks; it uses the dev values of §3.24.
- No numbers decided for any rule beyond those in §1. §3.19, §3.20 and §3.25 give options only.
- No full cost estimate. §3.20 costs only the check runs needed before locking; the cost of the lives waits on the energy numbers.
- No language learning: `CLAUDE.md` §1 rule 3 says any language must be learned by Sage through its own world interaction, and Stage 3 does not attempt it.
