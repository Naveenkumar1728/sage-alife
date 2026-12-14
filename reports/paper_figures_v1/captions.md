# Sage v1 paper figures: captions

Made by `scripts/paper_figures_v1.py` from saved data only; no new runs. `extract` reads the saved
run folders and writes the compact data files in `data/`. `draw` makes every figure from those
files alone (PNG and PDF, white background, one colour set for all figures).

Sources, all read only:
- Stage 1 Phase C: the run folders' SHA-256-checked backup (`<backup>\phaseC`).
- Stage 2a main run: `sage/runs/stage2a_main`.
- Stage 2a P3c follow-up: `sage-followup/runs/stage2a_followup`.
- Stage 3 inhibition probe: `reports/stage3_inhibition_probe_2026-11-25/summary.json`.

Example runs are picked by the rules stated below, set without looking at results. None of these
figures shows anything about meaning, cognition or consciousness.

---

## Figure 1. The substrate: one layout, and the inside of one point

**Panel a.** The 2,000 points of one Stage 1 layout in the unit ball, coloured by region: input
cap, left and right output caps, and 6 interior regions in grey.
- All 313 long threads are shown in orange, and 1 in 6 of the 5,687 local threads in grey.
- Threads are drawn as straight lines between their two host points. The real thread path also
  runs through each host's chord, which is too small to see at this scale.

**Panel b.** Inside one point. The ball of radius r_p = 0.4 × the mean nearest-neighbour distance
(enlarged) holds one chord per thread.
- **Entry** (blue dot): the chord's end facing the other host.
- **Exit** (grey cross): the chord's other end, where the thread stops in a free end.
- **Core contacts** (red): this point's 3 core contacts, joining its three randomly chosen core
  chords pairwise.
- **Extra contacts** (amber): 3 extra contacts where two chords pass closer than δ.

**Choice rule.**
- Layout: Phase C seed 1 at N₀ = 2,000, the first counted seed at the smallest size (run
  `C3_excitable_G1.45_s1`; the layout is the same at every G).
- Point: the point nearest the arena centre (point 124).
- The layout was rebuilt from its seed. It matches the saved run's viewer file point for point
  (to its 4-decimal rounding) and thread for thread.

**What this cannot show.**
- Any dynamics: waves, delays, firing.
- That other points look like this one. They differ in chord count (at least 3 connected
  threads each) and in contact count.
- The Stage 3 layout, which is mirrored left to right and has more regions.

---

## Figure 2. Stage 1: what the network does after the pokes stop, at every G, size and seed

Each cell is one Phase C excitable run (171 runs), classified by its undriven tail (2,000 bins
after the pokes stop) under the frozen pre-registration:
- **Dies quickly:** network-quiet (at most 1% of points firing in a 10-bin stretch) within the
  passive fade time T_fade (40, 53 and 68 bins at N₀ = 2,000, 5,000 and 10,000).
- **Holds:** never network-quiet in the tail.
- **Slow fade:** quiet, but only after T_fade. The window is the slow-fade G values, if they form
  one contiguous range.
- **Saturated:** mean firing above 0.8 × the ceiling.
- **Run sets:**
  - N₀ = 2,000 is leg C3 and 5,000 is leg C1, both on the full 23-value grid.
  - N₀ = 10,000 (C3max) ran only its band of 11 values; hatched cells were not run.
  - A dot marks an early-stopped run (N₀ = 5,000 at G 1.0, 1.15 and 1.95). Stopped runs still had
    their tail.

**Official verdict: FAIL.**
- Windows: every seed at 2,000 points; only seed 2 at 5,000 points (G 1.425–1.45). Seed 3's
  slow-fade values at 5,000 are not contiguous, so it has no window.
- No seed has a window at 10,000.
- The edge moves to lower G as N₀ grows.

**What this cannot show.**
- How close a run was to a class boundary.
- Run-to-run spread beyond 3 seeds.
- The avalanche, control and heterogeneity legs (C2, linear, C4).
- Whether a finer grid would find a window at 10,000. The grid was frozen before any run.

---

## Figure 3. Stage 1: direct branching ratio against G, per size

m_direct = 1 − (poked fires / all fires) over the driven bins after the transient, for every
excitable Phase C run.
- **Error bars:** block-jackknife intervals (10 contiguous blocks, t(0.975, 9)).
- **Colour** marks size and **marker** marks seed. Open markers are early-stopped runs.
- Dotted lines: 0.95 and 1.00.
- Panel b zooms in on the edge. Sizes are nudged sideways by ±0.003 so they don't overlap.

**What this cannot show.**
- **m_direct does not define the edge.** Under the final criteria (CLAUDE.md §15.2 T1) the window
  is set by tail behaviour (Figure 2); m_direct is reported as a diagnostic.
- A run can have m_direct near 1 and still hold, or still die.
- The intervals' coverage was checked on synthetic driven branching series, not on Sage.

---

## Figure 4. Stage 2a: one counted run settling, then its last hold check

**Panel a.** Firings per bin (all firings, poked fires included) as a percentage of the 2,000
points, averaged over 1,000-bin blocks, through the whole settling run (3.5 τ_θ, 293,913 bins).
- Thresholds adapt (A6), so the firing rate climbs from almost nothing and levels off.
- The dotted line marks the first hold check (half-way).

**Panel b.** The last hold check (stop 43, at the run's end): the last 2,000 driven bins, then
2,000 bins after the pokes stop. The class is "holds", as were all 387 hold tails of the main run.

**Choice rule.** Layout 1 at the middle start, G 1.45 (the first layout and the start between the
other two), stop 43 (the last). Set before looking.

**What this cannot show.**
- The thresholds themselves, point by point (Figure 5 compares them between runs).
- The other 8 runs.
- Why the run failed. The official 2a verdict is FAIL, on P3c only; this run met every other
  condition.

---

## Figure 5. Stage 2a P3c: how far apart runs from different starts end, point by point

For two runs on the same layout, the mean over points of |log(θ_i / G)| difference, at each hold
stop (the quantity the 2a P3c formula works on).

**Panel a.** The main run: 3 layouts × 3 start pairs. Lines from the same pair overlap closely.

**Panel b.** The P3c follow-up: 3 layouts × 3 start pairs, plus the 3 pairs of same-start twins
at G 1.45 (grey).

**Twin floor.** The dotted line is 0.37%, the gap between same-start twins from the 14 Nov
calibration. The follow-up's twins sit on it.

**Verdicts.** Both runs are FAIL on P3c, and Stage 2a is closed as FAIL. The gap between starts
shrinks over time:
- G 1.45 vs 2.00 reaches about the twin floor;
- the pairs that include G 1.00 are still above it at 5 τ_θ.

**What this cannot show.**
- P3c itself. P3c counts points flagged by a per-point test; this mean gap is a summary.
- Whether the G 1.00 gap would close completely with longer runs, or leave a small lasting memory
  of the start. Neither is shown.
- The main run had no twins. Its floor line comes from the calibration.

---

## Figure 6. Stage 3 (development run, not counted): food-side lean by hop from the input

**What is plotted.** The food-side lean of firing at each hop layer from the input (layers by
thread hops; "output" = the two output regions).
- **Lean:** half the difference between food-right and food-left windows of (right − left) /
  (right + left). This removes any fixed left/right imbalance.
- **Conditions:** smell 1× (panel a) and 5× (panel b), without calming (grey) and with local
  calming a2 (orange).
- **Panel c:** layers from 1 hop on, zoomed (dashed 1×, solid 5×).
- **Error bars:** ±1.96 SE, pooled over layouts 101–103.

**Setup.**
- Clamped world: food fixed at 3, 2 and 1 steps; Sage cannot move; energy held.
- 76 windows per run: 10 without food, then 6 food episodes.
- Locked A6 + B2 physics, G 1.45.
- a2 is a dev switch, not on the whitelist. It is B1 calming limited to direct thread neighbours.

**What this cannot show.**
- **Behaviour.** The outputs' lean is not distinguishable from zero in any condition, and moves
  toward food stay near chance (45–53%).
- Lives: no learning, no hunger, no moving world.
- **Development data only:** short runs and dev values. Nothing here counts.
