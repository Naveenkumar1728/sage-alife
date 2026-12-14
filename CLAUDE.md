# CLAUDE.md — Project Sage, Stage 1 (v2)

> **Stage 2 (branch `stage2`, from 28 Oct 2026):** the Stage 2 spec is `STAGE2_SPEC.md`; read it after this file. Stage 1 below is complete (official verdict FAIL, `reports/VERDICT.md`) and frozen: its text, `PREREGISTRATION.md` and its results are not changed by Stage 2. `master` stays exactly as Stage 1 ended.

Last updated: 26 October 2026 (§15.7 OQ-73, not-fittable runs; §15.6 round-2 planner gap 22 October; §15.5 OQ-72 and the sign-off 20 October; §15.4 S1–S6 19 October; §15.3 U1–U7; §15.2 T1–T9 18 October; §15.1 P1–P5 16 October; §15 14 October; §14.3 10 October; §14.2 answers 9 October; §14.1 answers 3 October; §14 amendments 2 October; §13 added 22 September; base text 21 September 2026). **v2 replaces v1.** Detailed answers to `OPEN_QUESTIONS.md` are in `ANSWERS_OQ_2026-09-21.md`. Where v2 differs from v1 or from any plan, v2 wins.

## 0. Roles

- **The author** owns all design decisions and the theory.
- **Claude (design session, separate chat)** owns mathematical soundness and consistency, and writes this spec with the author.
- **You (Claude Code)** implement. You do not make design decisions.

If the spec is ambiguous, contradicts itself, or needs a choice it does not make: **stop and ask.** Record it in `OPEN_QUESTIONS.md` and raise it in chat. Never pick a plausible option and continue.

## 1. Standing rules

1. **Nothing is authored by default.** The system may contain only the authored elements listed in §1a. Any rule, bias, preference, target or special case that decides what the system does, and is not on that list, is forbidden. If you believe something needs authoring, stop and ask. The author alone adds items to §1a.
2. **No LLM anywhere in the system.** No API calls, language models or pretrained networks.
3. No natural-language interface is built in. Any language must be learned by Sage through its own world interaction — never supplied by an LLM or a hand-built mapping. Output is numerical.
4. **Do not tune parameters to obtain a result.** Sweeps, bin widths, thresholds and criteria are pre-declared (§6, §7, `PREREGISTRATION.md`). Propose changes; the author approves.
5. **Report failures plainly.** A negative result is valid. Never call a run "working" or "critical" beyond what §7 states.
6. **Reproducibility.** Every run is seeded and writes its full resolved config, seeds, git hash and outputs to its own folder. Pilot and campaign runs **refuse to start** if there is no commit or the working tree is dirty. Development runs may pass `--dev`; they are recorded as non-reportable and can never feed §7.
7. **Maintain `SAGE_ACADEMIC_PARALLELS.md`** (§10).
8. [A private item, left out of the public copy.]
9. When you finish a task, summarise what you did, what you tested, and any deviation from the spec.
10. Record every answered question in `OPEN_QUESTIONS.md` §10 with date, answer and resulting spec change.

### 1a. Approved authored elements (whitelist)

Stage 1 — implement exactly these:

- **A1 Arena and regions.** Solid ball; region centres placed by the designer (§4.2).
- **A2 Initial wiring rule.** Small-world construction (§4.4).
- **A3 Unit physics.** Lossless junction scattering, free-end reflection, loss by length, firing threshold with rest period (§4.7–§4.9). *Amended by §15 D1 (14 Oct 2026):* every point has its own firing threshold θ_i, drawn once, uniform in [0.5, 1.5] × θ, from the geometry RNG stream; the strike strength stays A = G × θ (nominal).
- **A4 Core of three.** In every point, three randomly chosen threads touch each other pairwise (§4.5). Hard rule.
- **A5 Random pokes** into the input region (§4.11).

Approved in principle for later stages — **do not implement in Stage 1:**

- **L1** (Stage 3) One internal variable with a set-point that drifts over time (drive).
- **L2** (Stage 3) A minimal world loop connecting output to input.

Nothing else is approved.

## 2. Context

Sage is a virtual network of coupled units ("neural points") joined by "threads". Behaviour must emerge from structure. Stage 1's only question: **can this substrate sustain activity near criticality — the boundary between activity dying out and saturating — within a narrow, identifiable parameter window?**

Criticality is necessary, not sufficient. Passing Stage 1 shows the substrate supports rich dynamics. It shows nothing about meaning, cognition or consciousness. Do not write otherwise in any output, comment or report.

## 3. Stage 1 scope

In scope: geometry generator, point interiors (chord model), threads as delay-line paths, junction and firing rules, loss, input pokes, recording, snapshot/replay, criticality measurement, pilot and campaign runs, 3D viewer.

Out of scope (hooks only, §4.14): growth, pruning, ε-touch point birth, world loop, drive, prediction.

## 4. Specification

### 4.1 Conventions and terms

- All quantities dimensionless. Sphere radius R = 1. Base wave speed v0 = 1. Every parameter lives in a TOML config; no magic numbers in code.
- **Thread:** one continuous string joining two points (hosts). It passes through each host's interior as a chord and ends in a free end just beyond.
- **Chord:** the straight stretch of a thread inside a point's ball.
- **Contact:** a place inside a point where two chords touch. A junction.
- **Free end:** the end of a thread. A junction with one line; it reflects everything.
- **Tap:** any junction on a thread path (contacts and free ends). A thread is an ordered list of pieces between taps.
- **Piece:** the stretch of thread between two consecutive taps. Each piece is two **lines** (one per direction).

### 4.2 Arena and regions

- Arena: solid ball of radius 1, no wraparound.
- Each point belongs to its nearest region centre. Default centres: `input` (0, 0, +0.7); `output_L` (−0.35, 0, −0.7); `output_R` (+0.35, 0, −0.7); 6 interior centres drawn uniformly inside radius 0.6.
- The interior centres use a **fixed region seed = 20260921**, independent of run seeds. Identical centres in every run at every N0.
- Region populations are unequal by construction (`input` and `output_*` cover the polar caps). This is accepted. Report populations every run.
- Each region has a stiffness s > 0 (default 1.0 everywhere).

### 4.3 Seed points

- N0 points uniform in the ball. Default N0 = 10,000; develop at 2,000.
- Measure mean nearest-neighbour distance `d_nn`. Compare with 0.554 × (V/N0)^(1/3), V = 4π/3. Warn (do not fail) if they differ by more than 10%. Report both.

### 4.4 Threads and topology (small-world)

- Points initiate threads in a **random order** (geometry RNG stream).
- "Connected" is undirected: a thread in either direction counts.
- Each point initiates `k_local = 3` threads to distinct, not-yet-connected points chosen uniformly among its `m_near = 8` nearest neighbours. If fewer than 3 candidates remain, widen to the next nearest neighbours one at a time until 3 are found. Report how many points needed widening.
- Each initiated thread is, with probability `p_long = 0.05`, instead aimed at a point chosen uniformly from all seed points. If that target is itself or already connected, redraw (up to 100 tries; then fall back to the local rule and report it).
- "Long" is a **provenance flag** (how the thread was made). Report the length distribution separately for long and local threads.
- No duplicate threads, no self-loops.
- Minimum threads per point must be ≥ 3. If violated: abort with an error (should never happen given the widening rule).
- A thread's stiffness is the mean of its two endpoint regions' stiffness.
- Report: degree distribution, length distributions, clustering coefficient and mean shortest path on the point graph (shortest path from 1,000 random sources, fixed seed), compared with 5 degree-preserving double-edge-swap randomisations of the same graph (10 × number of threads swaps each).

### 4.5 Point interior — chord model

Every point has a small ball of radius `r_p = 0.4 × d_nn`.

**Chords.** For each thread at this point, let u be the unit direction from this point toward the thread's other host. Its chord is the straight line through (point centre + o) along u, where o is a random offset perpendicular to u, uniform over a disk of radius `rho_max × r_p` (`rho_max = 0.8`). The chord is that line clipped to the ball. The chord's **entry** is its end on the +u side (facing the other host); its **exit** is the opposite end. The thread enters at the entry and leaves at the exit, ending in a free end at the exit.

**Contacts.** For each pair of chords, compute the closest points between the two segments (q_i on chord i, q_j on chord j) and their gap g.

- **Core of three (A4):** choose 3 chords uniformly at random. All 3 pairs among them are contacts, whatever their gap.
- **Extra contacts (geometry only):** every other pair is a contact if and only if g < δ. No other rule.
- **Spacing floor:** along any chord, an extra contact closer than `s_min = 0.1 × r_p` to an existing contact on that chord is skipped. Core contacts are never skipped. Report how many extras were skipped.
- A contact is one junction joining four lines: both directions of chord i on either side of q_i, and of chord j on either side of q_j. The small gap between q_i and q_j is ignored.

**Calibrating δ.** Choose δ (as a multiple of r_p) by bisection so that the mean number of contacts per point equals the mean number of threads per point (within 2%). Calibrate once per N0 on the reference geometry (§4.10) and freeze it.

**Connected threads.** A thread whose chord at a point has no contact passes through without interacting and is not part of that point. The core guarantees every point has at least 3 connected threads. Report the fraction of unconnected chords.

### 4.6 Threads as paths; delay lines

- A thread is one continuous polyline: free end at host A's exit → chord A (exit to entry) → straight across to host B's entry → chord B (entry to exit) → free end at host B's exit.
- Contacts lie along this path. The path is cut into pieces between consecutive taps. Piece length = arc length along the path.
- Piece classes for reporting: **thread** (crosses between two points), **internal** (between two contacts inside one ball), **tail** (from the outermost contact to a free end, or a whole chord with no contacts).
- Stiffness: thread pieces use the thread's stiffness; internal and tail pieces use their point's region stiffness.
- Wave speed v = v0 · √s. Delay τ = L / v. Steps n = max(1, round(τ / dt)).
- Each line is a ring buffer of length n. Per step: read the arriving value, write the departing value. Cost per step must be O(number of lines).

### 4.7 Junction rule (lossless scattering)

At every junction, each step:

- a_i = wave arriving on line i; w_i = 1 / √s_i
- p_J = 2 · Σ(w_i · a_i) / Σ(w_i)
- departing wave b_i = p_J − a_i

Consequences to test numerically: energy Σ w_i a_i² in equals Σ w_i b_i² out. A contact has 4 lines; with equal weights it transmits 0.5 to each other line and reflects −0.5. A free end has 1 line: b = a (full reflection).

The reflection term is how a thread's own state changes as a consequence of transmitting. Never simplify it away.

### 4.8 Firing rule — approved default (the author's go-ahead, 21 Sep 2026)

Mode `excitable`:

- Point activation u = max over the point's contacts of |p_J|.
- A point fires if (u > θ, or it is poked this step) and its rest counter is 0.
- On firing: for every connected chord of the point, take the contact on that chord closest to its entry, and add A × σ to the departing wave on the line heading from that contact toward the entry (out of the ball, toward the other host). σ = sign of p_J at the point's contact with the largest |p_J|; σ = +1 if that p_J is 0.
- Set the rest counter to n_ref. During rest the point's junctions scatter normally; nothing is reset or absorbed. Resting only blocks firing.
- Record the event (point id, step, poked yes/no).
- Defaults: θ = 1.0; A = G × θ, G is the primary swept parameter; τ_ref = 5 × median thread-piece delay.

Mode `linear` (control):

- No threshold-driven injection.
- An event is recorded when u crosses θ upward (previous step ≤ θ, this step > θ) and the point's event-rest counter is 0; then the event-rest counter is set to n_ref. The same u definition applies.
- A poke injects A (σ = +1) exactly as a firing would, and is recorded as an event.
- Purpose: a known non-critical control. If `linear` passes §7, the measurement is broken.

A firing sends full strength A down every connected thread (like a spike reaching every branch), not A divided among them.

### 4.9 Loss

Each line attenuates by exp(−α · L), L = its piece length, applied once on write, to everything written (including injected A). Both directions of a piece share the factor. Default α = 0.5.

### 4.10 Time step, timing, and the reference geometry

- For each N0, build one **reference geometry** (calibration seed 999, baseline stiffness). From it compute and freeze, in steps: dt, n_ref, Δt_bin, and δ (§4.5). Reuse these unchanged for every run at that N0, including all seeds and the heterogeneity leg. Report them.
- dt: the 10th percentile of internal-piece delays equals **3 · dt**.
- Report, for every run and each piece class, the distribution of relative rounding error |n·dt − τ| / τ. Warn if more than 5% of any class exceeds 16.7%.

### 4.11 Input: random pokes

- Poisson process, rate `r_poke` (default 20 per time unit), each at a uniformly random point in `input`. Poke schedule comes from the poke RNG stream.
- A poke makes the point fire (§4.8) if it is not resting; a poke on a resting point does nothing and is recorded as a blocked poke.
- Pokes never stop during a standard run, except in the undriven tail (§6).

### 4.12 Recording

- Per bin: firing events network-wide (including poked fires), poked fires separately, events per region, and `output_L` / `output_R` separately.
- Per bin, once at bin end: total stored energy Σ w · a² over every sample in every ring buffer.
- Event log (point id, step, poked flag) streamed to disk in chunks. No cap.
- Δt_bin = median thread-piece delay in steps, frozen per N0 (§4.10).

### 4.13 State, snapshot and replay

- Full state = all ring buffers and heads, rest counters, event-rest counters, PRNG states, step counter.
- The in-kernel PRNG is counter-based, with its state carried in and out of the kernel.
- `save_snapshot(path)` / `load_snapshot(path)`.
- Required test: run 1,000 steps, snapshot, run 1,000 more and record; reload, run 1,000, record. Recordings bitwise identical.

### 4.14 Hooks for later stages (structure only)

- Threads stored as an ordered list of pieces between taps. Stage 2 inserts new taps (new points) along the thread path without cutting it.
- One spare float per line, `predicted`, allocated and unused.
- All arrays support appending.

### 4.15 Order of operations in one step

1. Read the arriving value on every line.
2. At every junction compute p_J and every departing b.
3. For every point compute u.
4. Apply pokes due this step.
5. Decide firing (and, in `linear`, events).
6. Add injections to the relevant departing b.
7. Multiply every departing b by its line's attenuation factor.
8. Write every b into its ring buffer.
9. Set rest counters of points that fired to n_ref; decrement all others that are above 0.
10. Advance heads; increment step.

## 5. Measurement

### 5.1 Primary: branching ratio

- A_t = firing events per bin, **including poked fires** (the estimator's model already includes external input).
- Estimate m̂ with the MR estimator (`mrestimator` package). Report m̂, its confidence interval and fit diagnostics.
- Discard the first 10% of bins as transient.

### 5.2 Secondary: avalanches (slow-drive runs only)

- Avalanche: starts at a bin with ≥ 1 event, ends at the first bin with 0 events. Size = total events; duration = bins.
- Fit by maximum likelihood (`powerlaw` package). Compare power law with exponential and lognormal using the normalised log-likelihood ratio. Report exponents α as positive numbers (p(x) ∝ x^(−α)), fitting range, and decades spanned = log10(x_max / x_min) of the fitted range.
- Cortex references (not targets): size α ≈ 1.5, duration α ≈ 2.0.

### 5.3 Controls

- Surrogate: for each point, circularly shift its event train by an independent random offset. 20 surrogates per run. Recompute avalanche statistics (and report m̂).
- `linear` mode.

### 5.4 Saturation and silence

- Mean fraction of points firing per bin.
- Undriven tail (§6): firing persistence = bins from stopping pokes to the first run of 10 consecutive empty bins. Energy persistence = bins until stored energy < 1% of its mean over the last 1,000 driven bins.

## 6. Runs

Precision: float64 throughout.

**Phase A — Pilot (exploratory; never counts toward §7).** N0 = 2,000; G from 0.5 to 6.0 in steps of 0.25; both modes; seed 0; 5,000 bins after transient; r_poke = 20. Also report throughput, and how m̂'s confidence interval narrows with run length.

**Phase B — Freeze the grid.** From the pilot, propose a final grid: step 0.1 covering from 0.25 below the highest G with m̂ < 0.85, to 0.25 above the lowest G with m̂ ≥ 1.05 or firing fraction > 20%. At most 25 values; if more, use step 0.2. The author approves; it is written into `PREREGISTRATION.md` and frozen before any Phase C run.

**Phase C — Campaign.** 3 seeds per configuration. Each seed sets the geometry and the poke schedule; **within a seed the geometry is identical across all G values and both modes.** 20,000 bins after the 10% transient, then pokes stop and an undriven tail of 1,000 bins runs.

- C1 Primary: N0 = 10,000, final grid, both modes.
- C2 Slow drive: N0 = 10,000, r_poke = 0.5, final grid, both modes.
- C3 Finite size: N0 = 2,000 on the full final grid, and N0 = N_max on the G values inside the C1 window (union over seeds) plus 2 grid steps either side (at most 9 values). Excitable only.
- C4 Heterogeneity: N0 = 10,000, interior-region stiffness drawn uniformly from [0.5, 2.0] once per seed (input and output regions stay 1.0), final grid, excitable only, r_poke = 20.

**Budget (the author: cost-free, own machine).** Before Phase C, report estimated total core-hours from measured speed. If over 150 core-hours, stop and propose reductions. N_max is set after the step-kernel benchmark: largest N0 whose single run takes ≤ 24 hours and fits the budget; default 50,000.

## 7. Pre-registration

`PREREGISTRATION.md` stays marked **DRAFT — requires the author's approval before any Phase C run.** Criteria are never edited after Phase C results exist.

Each criterion is evaluated **separately for each of the 3 seeds** using the m̂ point estimate (CIs reported, not used). A criterion holds only if it holds for all 3 seeds. Seeds disagreeing → INCONCLUSIVE.

Stage 1 **passes** only if all hold in `excitable` mode:

1. **Window:** a contiguous range of final-grid G values with 0.95 ≤ m̂ < 1.00 (C1).
2. **Below:** every G below the window has m̂ < 0.95; the lowest grid G has m̂ < 0.90; and at every G below the window, firing stops within 50 bins in the undriven tail.
3. **Above:** every G above the window has m̂ ≥ 1.00 or mean firing fraction > 20%.
4. **Size:** at every N0 in C3 (and 5,000 from C1) a window exists, and all windows share at least one G value.
5. **Avalanches (C2):** at every G inside the window, sizes favour a power law over both exponential and lognormal (R > 0 and p < 0.05 for each), over a fitted range of at least 2 decades; at the grid values immediately below and above the window this does not hold; and at most 1 of 20 surrogates per window run satisfies it.
6. **Control:** `linear` mode does not satisfy criteria 1, 2, 3 and 5 together (using C1 and C2 `linear` runs). If it does, the Stage 1 result is INVALID.

Anything else is FAIL or INCONCLUSIVE and must be reported as such.

## 8. Viewer (3D)

- `export.py` runs after measurement and writes `viz_data.json`: point positions and region ids; thread paths; activity frames (per bin, which points fired) for a chosen window; the run's m̂.
- Caps: 20,000 points, 30,000 threads (always all long threads), 1,000 frames. Subsample the rest and say so in the viewer.
- `viewer/index.html` with a **vendored, pinned copy of three.js** (a version that ships a classic non-module build) and its orbit controls, stored in `viewer/`. Loads the JSON with a file picker. Works offline by double-click in Chrome or Edge.
- Features: rotate, zoom, pan (mouse and touch); colour by region; toggle threads; chords and contacts off by default; play, pause and scrub frames with firing points lighting up; show step, bin and m̂.
- The viewer reads output only and never influences the simulation.

## 9. Technical

- Python 3.11+, NumPy, Numba (per-step kernel), SciPy (KD-tree). Check Numba supports the installed NumPy; report before changing any version.
- Layout: `sage/geometry.py`, `sage/interior.py`, `sage/lines.py`, `sage/junction.py`, `sage/sim.py`, `sage/measure.py`, `sage/snapshot.py`, `sage/export.py`, `sage/runfolder.py`; `configs/`, `runs/` (git-ignored), `viewer/`, `tests/`.
- Tests (pytest), at minimum:
  - junction energy conservation for 1, 3, 4 and 7 lines, equal and unequal weights;
  - 4-line equal weights: transmit 0.5, reflect −0.5; 1-line: b = a;
  - every point has the core of three; every point has ≥ 3 connected threads;
  - every chord lies inside its ball; every piece length > 0;
  - δ calibration hits its target within 2%;
  - ring-buffer delays exact;
  - rounding-error report produced;
  - snapshot/replay bitwise identity;
  - `linear` mode, loss on, no pokes: E[t+1] ≤ E[t] + 1e−12 · E[0].

## 10. `SAGE_ACADEMIC_PARALLELS.md`

Keep the file already created. Whenever the build uses or resembles an established research concept, add an entry: concept, where it appears in Sage, source, and status **verified** (confirmed in the design session) or **to verify**. Never invent citations, page numbers or DOIs.

## 11. Build order and open problems

1. **Stage 1** — static substrate near criticality (this spec).
2. **Stage 2** — growth (sprouting + ε-touch point birth) and structural decay.
3. **Stage 3** — world loop and drive (L1, L2).
4. **Stage 4** — local per-point prediction.

Open for Stage 2: ε for point birth; sprouting threshold; forging bias (distance × similarity, with a rare long-shot floor); pruning rule.
Open for Stage 3: minimal world; drive set-point; how drive relief changes structure; four-phase contingency test.
Open, later: retrieval; the "unpredictable but structured" test.

## 12. Decisions log

- Threads continuous; they end only in free ends at hosts; points sit on them as taps.
- Point interior: chord model. Core of three touching threads in every point (hard rule); extra contacts by geometry only; average contacts per point ≈ average threads per point.
- State lives on threads, plus one rest counter per point.
- Signals travel only along threads. Delay-based resolution.
- Per-region stiffness. Small-world initial topology.
- Timing loosened for speed: r_p = 0.4 d_nn; dt rule 3 steps; contact spacing floor.
- Primary measure: branching ratio (MR estimator), poked fires included. Avalanches secondary.
- Stage 1 input: random pokes. Pilot before campaign; grid frozen after pilot.
- Budget: cost-free, own machine; money only if the project would otherwise be stuck.
- Nothing authored beyond the §1a whitelist.
- Neutral term "path bias" for residual state shaping output.

## 13. Amendments — 22 Sep 2026

Decisions from the author and the design session, recorded verbatim. **Where §13 conflicts with earlier sections, §13 wins.** The §1a whitelist is unchanged: nothing authored beyond it.

**D1 — Budget (OQ-43).** Budget is wall-clock hours on this laptop, not CPU hours. Phase C cap: 150 wall-clock hours total. Max parallel runs = min(3, physical cores − 1). Runs are executed in blocks, not continuously: build a run queue where every run snapshots at least every 30 minutes, can be stopped at any time, and resumes bitwise-identically. Report the physical core count.

**D2 — Engineering.** All class (A) optimisations approved. Class (B) tail + free-end stub collapse approved; it must stay lossless, and report its numerical difference from the uncollapsed version on a test geometry.

**D3 — Measurement savings (class C, approved):**

(a) Run length is fixed in Phase B from pilot data: the shortest length from {5,000, 10,000, 20,000} bins at which the m̂ confidence-interval half-width is ≤ 0.01 at every pilot G within 0.2 of the m̂ = 1 crossing. Frozen with the grid.

(b) Early stopping, C1 and C4 only (never C2): at checkpoints after the transient plus 2,000 bins, stop driving if the m̂ confidence interval lies entirely below 0.85 or entirely above 1.05. Stopped runs still run their 1,000-bin undriven tail. Early-stopped runs are flagged and their m̂ is used as measured.

(c) C1, C2 and C4 run at N0 = 5,000 instead of 10,000. C3 uses N0 = 2,000, 5,000 (from C1), and N_max (largest N0 whose single run is ≤ 24 wall-clock hours).

(d) linear-mode runs in C1 and C2 use every second value of the final grid.

**D4 — Clock.** New dt rule: dt is the largest value such that ≥ 98% of thread pieces and ≥ 75% of internal pieces have relative rounding error ≤ 16.7%. Rounding warnings: thread class if > 2% exceed 16.7%; internal and tail classes if > 25% exceed it. Report steps per bin and the saving versus the current rule. If the saving is < 1.2×, keep the current rule and say so.

**D5 — OQ-42.** Contacts are where threads touch along their length, never at a chord end. For the core of three, redraw the three core chords' offsets (up to 1,000 tries) until, for every core pair, both closest points are at least s_min from their chord's ends. If it fails, abort with an error. Report the core-gap distribution.

**D6 — OQ-41.** Extra contacts are tested in increasing order of gap. "Existing contact" = any contact already accepted on that chord (core or extra).

**D7 — OQ-40.** Piece classes: internal = both ends are contacts in the same point; thread = both ends are contacts in different points; tail = any piece ending at a free end. Δt_bin = median thread-class delay.

**D8 — Provisional readings.** Claude Code's provisional readings of OQ-40/41/42: accepted as a one-off, now replaced by D5–D7. Rebuild all reference geometries.

### 13.1 Operational requirements (same date)

- The run queue runs on its own, without Claude Code. One command starts or resumes it; stopping it at any time (Ctrl+C) loses no finished work; one command shows progress (runs done, runs left, estimated hours remaining). `RUNNING.md` explains all three in plain English for a non-programmer.
- A progress dashboard, presentation only, which must never influence the simulation. The queue regenerates a single `dashboard.html` every few minutes with its data embedded and an auto-refresh, so it works by double-click with no server. It shows runs done / total, the current run and its progress, elapsed time against estimated time remaining, runs finished or stopped early, a small live chart of firing activity for the current run, and a static rendered picture of the current run's network. Same style as the viewer: dark background, warm amber glow, firing flaring brighter. `RUNNING.md` explains how to open it.
- Hook only, no behaviour change: a per-point **type** field (all points excitatory, value unused in Stage 1), stored in snapshots and exports, so inhibitory points can be added later without restructuring. A test must confirm it has no effect on any result.

## 14. Amendments — 2 Oct 2026

Decisions from the design session, approved by the author on 2 Oct 2026, recorded verbatim. **Where §14 conflicts with earlier sections, §14 wins.** The §1a whitelist is unchanged: nothing authored beyond it. `PREREGISTRATION.md` stays DRAFT.

Standing rule: if anything here is ambiguous, contradicts the spec, or needs a choice it does not make — stop, record it in `OPEN_QUESTIONS.md`, and report. No provisional readings.

No overnight runs. Ask him before starting any job you expect to take more than 20 minutes. Do NOT start the pilot; he starts it himself.

**E1 — OQ-45: core of three (replaces the §13 D5 redraw).**

- Draw each chord's offset once. No redraws. Remove the redraw loop and its abort path.
- For each core pair (i, j): trim both chords by s_min at each end (shortest possible chord is 1.2 r_p at rho_max = 0.8, so every trimmed chord is >= 1.0 r_p). Place the core contact at the closest points between the trimmed segments. Gap ignored, as before.
- Exactly parallel chords (closest points not unique): use the midpoint of the overlapping parameter range. Deterministic; document it.
- Core spacing: each core chord carries two core contacts. If they are closer than s_min along the chord, move them apart symmetrically about their midpoint to exactly s_min; if either then lies outside the trimmed segment, shift both along the chord until both are inside. Handle each chord independently (moving a contact point on chord i does not move its partner point on chord j).
- Report: core-gap distribution, the fraction of core contacts sitting on a trim line, and the number of core-spacing adjustments.

**E2 — Extra contacts (replaces P3).** Use the same trimmed segments: closest points and gap g between trimmed segments; contact iff g < delta; tested in increasing order of gap; spacing floor as D6 (s_min from any accepted contact on that chord, core included). Recalibrate delta.

**E3 — Tests.**

- No aborts: build seeds 0–19 at N0 = 2,000 and 5,000, and seeds 0–3 and 999 at N0 = 20,000 and 40,000. Zero aborts required. Report build time and peak memory per size.
- Every contact point is >= s_min from its chord's ends; every pair of contacts on one chord is >= s_min apart; every internal and tail piece is >= s_min long (float tolerance). If any fails, stop and report — do not patch around it.
- Replace the D5 abort test. All existing tests must still pass.

**E4 — Rebuild reference geometries** (calibration seed 999) for N0 = 2,000 and 5,000. Re-derive and freeze dt (D4 rule), n_ref, bin width and delta. Report old vs new values.

**E5 — Phase C seeds**, written into `PREREGISTRATION.md`: seeds 1, 2, 3. No seed is ever replaced; a seed that fails to build is a bug to fix, not a seed to swap. Poke seed = geometry seed + 1,000,003 (P8). Pilot seed 0 and calibration seed 999 stay separate.

**E6 — Provisional readings** (P-numbers as in `HANDOFF.md` §4 of 23 Sep 2026):

- Accepted as written: P1, P4, P7, P8, P9, P10, P11.
- P3 replaced by E2. P5 replaced by E8.
- P4 note: stored energy is computed on the collapsed stub representation; say so wherever energy is reported.
- P2 and P6: accepted provisionally, pending E7.

**E7 — Check the m-hat confidence interval** (it feeds D3a run length and D3b early stopping).

- Confirm the lag range used on the 10-trial split. Every lag must fit well inside one trial. If lags up to min(500, n/10) of the full run are applied to 1/10-length trials, that is a bug: report it with a proposed fix; do not change it yourself.
- Synthetic check: driven branching process A[t+1] ~ Poisson(m*A[t] + h), m in {0.90, 0.95, 0.98, 0.99, 0.995}, lengths 5,000 / 10,000 / 20,000 bins, run through exactly Sage's pipeline (transient discard, lags, split, bootstrap). Choose h so mean activity is in the range you expect for pilot runs; state it. Report bias of m-hat and CI coverage (fraction of CIs containing the true m) per cell. Aim for 100 realisations per cell; cap at ~30 min compute and say how many you managed.
- Report only. Any estimator change goes to the design session.

**E8 — Pilot tail (replaces P5):** every Phase A run ends with a 1,000-bin undriven tail, as in Phase C. Report firing persistence and energy persistence per G. Exploratory; never counts.

**E9 —** Write the §4.4 structural report into every run folder, pilot included.

**E10 — Tidy stale text:** the `OPEN_QUESTIONS.md` live-questions line; `PREREGISTRATION.md` §8 (remove the core-hours paragraph, state the §13 D1 wall-clock budget, update the Phase A line); mark OQ-45 resolved by E1–E2; confirm CLAUDE.md §1 rule 3 carries the 23 Sep wording.

**E11 — Benchmark for OQ-48 (not deciding it):** with the E3 builds at 20,000 and 40,000, measure ms/bin with 1 and with 3 workers. Update `benchmark.campaign_estimate` to the wall-clock model, including F1–F4 below. Report only.

**F1 — Control (linear mode) via exact scaling (replaces §13 D3d).**

(a) Rule change: in linear mode pokes are never blocked. Every poke injects A (sigma = +1) and is recorded as a poked event. Threshold events keep their per-point event-rest counter (n_ref). Excitable mode is unchanged. This applies to the pilot too.

(b) Linear mode is linear in A = G*theta, and within a seed the geometry and pokes are identical across G. So one linear simulation at G = 1 per (seed, N0, r_poke) gives every grid G: a threshold event at G is an upward crossing of theta/G by u from the G = 1 run, with a separate event-rest counter per G per point. Produce per-G outputs in the same format as a direct run (event log, per-bin counts, m-hat, firing fraction, undriven-tail persistence; stored energy = G^2 x the G = 1 value).

(c) Test now on a small dev geometry: scaled vs direct linear runs at 3 G values — event trains must be identical. If not, stop and report.

(d) Next session, it is validated against the pilot's direct linear runs. Linear mode then covers every final-grid G.

**F2 — Slow-drive leg (C2) only near the window.** C2 excitable runs at the union over seeds of the C1 windows, plus 2 grid steps either side (clipped to the grid). C2 linear comes from F1 at every grid G. If no seed has a C1 window (criterion 1 fails, so Stage 1 FAILS), C2 excitable runs at the 5 grid G values whose seed-mean C1 m-hat is closest to 1, as diagnostics only.

**F3 — Heterogeneity leg (C4) only near the window.** Start from the union of C1 windows ±2 grid steps. For every seed, the band's lowest G must have m-hat < 0.95, and its highest G must have m-hat >= 1.00 or firing fraction > 20%. If a side fails, extend that side by 2 grid steps and repeat, until both hold or the grid ends. C4 is not a pass/fail criterion.

**F4 — Order:** all C1 runs (every seed, every G, tails included) finish before any C2 or C4 run starts. C3 at N0 = 2,000 may run any time.

**F5 — Criterion 5 (OQ-47), rewritten in `PREREGISTRATION.md`:**

- Pass test for one run: power law favoured over exponential (R > 0, p < 0.05); lognormal NOT significantly favoured over power law (not: comparison favours lognormal with p < 0.05); fitted range >= 2 decades.
- Criterion 5 holds if the pass test holds at every G inside the window, does not hold at the grid values immediately below and above, and at most 1 of 20 surrogates per window run passes it.
- Power check, for every run used in criterion 5 (window runs AND the two neighbours): 100 semi-parametric synthetic samples (avalanches below x_min resampled from the run's own data; above x_min drawn from an exact discrete power law with the run's fitted alpha; same total count), each put through the full fitting pipeline and the same pass test. Power = fraction passing. Power < 0.80 → that run is UNDERPOWERED.
- If any run needed for criterion 5 is underpowered, criterion 5 is UNDERPOWERED and Stage 1 cannot PASS (at best INCONCLUSIVE).
- Every write-up states plainly that this test cannot tell a power law from a lognormal.
- Add the bootstrap method (Clauset, Shalizi & Newman 2009) to `SAGE_ACADEMIC_PARALLELS.md`, status "to verify".

**F6 — Criterion 6 (control), rewritten:** linear mode must not satisfy criteria 1, 2, 3 and 5 together. If linear satisfies 1–3 and its criterion 5 is underpowered, the control cannot be confirmed to fail → Stage 1 INCONCLUSIVE (not PASS, not INVALID).

**K1 — Kaggle, plan only.** No account actions, no credentials. Check Kaggle's terms of use for this kind of simulation and report. Propose a method: each geometry built once on the laptop and uploaded as a file; a run never switches machines mid-run (if a session ends, that run restarts from scratch); notebooks and data private; the machine recorded in each run folder. Propose a speed test for after the pilot and estimate the Phase C wall-clock saving. Do not build it yet.

**Not now:** OQ-48 (N_max). **Next session, after the pilot:** F1(d) validation, surrogates wired into `finalise_run`, avalanche duration fits, the Phase C queue builder (with F2–F4), the C4 stiffness draw.

### 14.1 — 3 Oct 2026

Answers to OQ-49 to OQ-53, approved by the author on 3 Oct 2026, recorded verbatim. **§14.1 wins where it conflicts with earlier sections.** The §1a whitelist is unchanged. `PREREGISTRATION.md` stays DRAFT.

Standing rule: if anything is ambiguous or needs a choice not made here — stop, record it, report. No provisional readings. no overnight runs; ask him before any job you expect to take more than 20 minutes; do not start the pilot.

**OQ-49 — Coinciding core contacts.** When a core chord's two core contacts sit at exactly the same position, a fair coin from the geometry RNG stream decides which takes the outer place (nearer the chord end); the other goes s_min inward. When they do not coincide, keep their order along the chord as E1 says. Report how often the coin was used.

**OQ-50 — Linear-mode pokes.** A poke is an event: it always injects A (sigma = +1), is always recorded as a poked event, and sets that point's event-rest counter to n_ref (in the F1 scaled run, for every G). Pokes are never blocked.

**OQ-51 — m-hat confidence interval.**

- Lag limit for both the unsplit fit and the 10-trial split: min(500, trial length // 2), trial length = series length / 10. Make it explicit in code and in run folders.
- CI half-width = t(0.975, df = 9) x sqrt(10/9) x bootstrap stderr (about 2.38 x stderr), replacing 1.96 x stderr.
- Re-run the E7 synthetic check with these settings. Report the full table. If mean coverage is below 0.93, or any cell is below 0.90, stop and report before anything relies on the CI. Do not adjust further on your own.
- D3a addition: if no candidate length meets the 0.01 half-width target, use 20,000 bins.

**OQ-52 — Criterion 4 wording:** "(and 10,000 from C1)" becomes "(and 5,000 from C1)", matching §13 D3c. *(Applied in §7 above.)*

**OQ-53 — Kaggle is dropped** (Acceptable Use Policy risk). Keep `KAGGLE_PLAN.md`, marked "Dropped 3 Oct 2026 — AUP risk".

**The safety guard on `plan --phase A`:** approved, keep it. Release it once OQ-49 and OQ-50 are built in and tested.

**Next session, after the pilot:** F1(d) validation, surrogates wired into `finalise_run`, avalanche duration fits, the Phase C queue builder (with F2–F4), the C4 stiffness draw, OQ-48 (N_max).

### 14.2 — 9 Oct 2026

Answers to OQ-54 and OQ-55, approved by the author on 9 Oct 2026, recorded verbatim. **§14.2 wins where it conflicts with earlier sections.** The §1a whitelist is unchanged. `PREREGISTRATION.md` stays DRAFT.

**OQ-54 — Accepted.** The tail-class rounding warning stays a warning, not a failure. Report the tail-rounding share in every run's summary so it stays visible. If any later result suggests short-tail rounding matters, flag it to the design session.

**OQ-55 —** Phase C run length is fixed at 20,000 bins after the transient. This replaces §13 D3a; the pilot no longer selects run length (it still reports how the CI narrows, as information). The CI rule from §14.1 is accepted as is. Every report states: "nominal 95% interval; measured coverage about 93% (E7 re-run)". The CI is used only for D3b early stopping and for reporting. Update `PREREGISTRATION.md` and the Phase C estimate accordingly.

Do NOT start the pilot; the author starts it himself from his own terminal.

### 14.3 — 10 Oct 2026

Design session decision (the author's delegation, 10 Oct 2026), recorded verbatim. Nothing here changes Sage's physics or the pre-registration. The §1a whitelist is unchanged.

**OQ-59 (internal-class rounding warning):** accepted as a warning, same handling as OQ-54. Record it.

The same message asked for exploratory and analytical work that changes no rule: a fine scan of G between 1.775 and 1.975 at N0 = 2,000; a geometry-only analysis of single-arrival firing thresholds; a tested proposal for a validity check on m-hat (OQ-57, OQ-58); F1(d) validation; the remaining Phase C pieces; and a public-repo check. The results are in `reports/REPORT_2026-10-10.md`. The design session decides what follows from them.

## 15. Amendments — 14 Oct 2026

Decisions from the author, 14 Oct 2026, recorded verbatim. **Where §15 conflicts with earlier sections, §15 wins.** The §1a whitelist is as amended by D1 below, nothing else. `PREREGISTRATION.md` stays DRAFT.

Standing rules: whitelist as amended below, nothing else; stop and record at any ambiguity, no provisional readings; ask the author before any job over 20 minutes; no overnight runs. Do not cut corners: every new piece gets tests.

**D1 — OQ-56, physics (whitelist A3 amended).** Every point gets its own firing threshold theta_i, drawn once, uniform in [0.5, 1.5] x theta, from the geometry RNG stream (part of the layout: identical across G and modes within a seed; fixed for the whole run; stored in snapshots and exports). Strike strength stays A = G x theta (nominal) for every point. In linear mode, events use theta_i. Stage 1 stays static: thresholds never change during a run. Tests: the distribution; geometry-stream determinism; snapshot/replay bitwise; F1 exact scaling still holds with theta_i.

**D2 — OQ-57, primary measure.** The branching ratio is m_direct = 1 − (poked fires) / (all events), over the driven bins after the transient (steady state). Implement it with a confidence interval (propose the method, e.g. a block bootstrap) and validate it on synthetic driven branching series (m = 0.90, 0.95, 0.98, 0.99, 0.995; 5,000 and 20,000 bins; ~100 realisations, capped at ~20 minutes): report bias and coverage. The MR estimate m-hat stays reported, with the validity check (MR amplitude more than 2 SE above zero). Any window G where m_direct and m-hat differ by more than 0.05 is flagged prominently in every report. Also test the hypothesis that m-hat tracks the hum's fading time: report m-hat's implied timescale next to the measured energy-persistence time for the pilot and fine-scan runs.

**D3 — Criteria** (PREREGISTRATION.md, still DRAFT), using m_direct:
- Saturated = mean firing fraction above 0.8 x the real ceiling (bin steps / (n_ref + 1)). Closes OQ-58.
- Criterion 1: a contiguous range of grid G with 0.95 <= m_direct < 1.00, not saturated.
- Criterion 2: every G below the window has m_direct < 0.95; the lowest grid G has m_direct < 0.90; at every G below the window, firing stops within 50 bins in the undriven tail.
- Criterion 3: every G above the window is saturated, or its firing never stops in the undriven tail (no run of 10 empty bins in 1,000).
- Criteria 4–6 unchanged, with "window" as defined above.

**D4 — Phase B grid rule (replaces §6 Phase B wording).** The grid spans from 0.25 below the highest G with m_direct < 0.85 to 0.25 above the lowest saturated or self-sustaining G. Near the crossing, the step is small enough that at least 2 grid values are expected inside [0.95, 1.00), using the local slope of m_direct against G from the pilot; coarser elsewhere; at most 25 values. Propose the grid; the author approves it before it is written in.

**D5 — New pilot, Phase A2 (exploratory, never counts).** After D1–D3 are built and tested:
(a) N0 = 2,000, seed 0, excitable, G from 0.5 to 4.0 in steps of 0.25, pilot length plus tail; linear mode via one F1 scaled run.
(b) Then automatically: steps of 0.025 across the interval where m_direct goes from below 0.9 to saturated or self-sustaining (at most 12 runs).
(c) Then N0 = 5,000 (its reference geometry with D1 thresholds), excitable, 5 G values in steps of 0.025 centred on the N0 = 2,000 crossing. Report whether the crossing moves.
Expected about 1 hour; the author approves the run by pasting this prompt. Report per G: m_direct (CI), m-hat (CI, validity), firing fraction vs ceiling, tail behaviour, ignition time. Say plainly whether the transition is now gradual or still a cliff.

**D6 — Small items:** OQ-60, C4 extends its band on C4's own m_direct; IC-9 to IC-12 accepted as proposed; wire the criterion-5 power check into finalise_run.

Then: full tests green, commit, clean tree. Stop and report (plain-words summary first) with the D2 validation, the D5 results and a proposed final grid. Do not start Phase C.

**Answered in chat the same day (the author, 14 Oct 2026):**
- OQ-61 — D5(c) seed: **seed 0** (the reference geometry, seed 999, is used only, as always, to freeze dt, n_ref, bin and delta).
- OQ-62 — D5(c) crossing: **the first G on the fine scan with 0.95 <= m_direct < 1.00 and not saturated, else the lowest saturated-or-self-sustaining G.**
- OQ-63 — D5(b) if more than 12 runs are needed: **use the smallest multiple of 0.025 that fits.**

### 15.1 — 14 Oct 2026 (second message)

Answers to the points raised in the first §15 session, recorded verbatim. **§15.1 wins where it conflicts with earlier sections.** The whitelist is unchanged. `PREREGISTRATION.md` stays DRAFT.

**N1 — m_direct CI:** jackknife over 10 contiguous blocks with t(0.975, 9), accepted provisionally. The D2 synthetic validation decides: if mean coverage < 0.93 or any cell < 0.90, report before anything relies on it.

**N2 — F3 (C4 band), restated in D3 terms:** the band's lowest G must have m_direct < 0.95; its highest G must be saturated or self-sustaining in the undriven tail. Extend as before.

**N3 — F2 fallback (no C1 window):** the 5 grid G values whose seed-mean m_direct is closest to 1, excluding saturated runs.

**N4 — §13 D3b early stopping (C1 and C4 only):** at each checkpoint after transient + 2,000 bins, stop driving if the m_direct CI lies entirely below 0.85, or if the mean firing fraction over the last 2,000 bins exceeds 0.8 x the ceiling. Stopped runs still run their 1,000-bin tail, are flagged, and their m_direct is used as measured.

C2 and C4 planning unblocks once N2–N3 are built and tested.

Then continue items 1–7 in order. Every new piece gets tests. Commit to a clean tree before the D5 run, and ask the author before starting it (about 1 hour; daytime only, no overnight). Report as specified, plain-words summary first.

**16 Oct 2026 — after the Pilot A2 report** (decisions from the author, recorded verbatim; whitelist unchanged; stop at any ambiguity; ask the author before any job over 20 minutes; daytime runs only):

**P1 — OQ-68:** pacemaker points are accepted as emergent physics (not authored). They are reported, never hidden.

**P2 — Network-level tail rule, declared before any grid.** A 10-bin stretch is "network-quiet" if at most 1% of N0 distinct points fire within it.
- Criterion 2: at every G below the window, a network-quiet stretch begins within 50 bins of the pokes stopping.
- Criterion 3 and D4: "self-sustaining" means no network-quiet stretch anywhere in the 1,000-bin tail.
- Raw firing persistence stays reported. Update PREREGISTRATION.md (still DRAFT), D4, D5 and the N2/N3 rules accordingly.

**P3 — Pacemaker reporting, in every run:** a pacemaker is a point that fires at least 100 times in the 1,000-bin tail. Report the pacemaker count, their thresholds, the share of driven-phase events they produce, and m_direct recomputed without their events (diagnostic only, not a criterion).

**P4 — Accepted as suggested:** OQ-66 (drop a G if any seed is saturated), OQ-67 (CI accepted for 20,000-bin runs; 5,000-bin intervals indicative only), IC-13, IC-14, IC-15.

**P5 — Fine scan (exploratory, never counts):**
(a) N0 = 2,000, seed 0: G 1.50–2.00, step 0.025.
(b) N0 = 5,000, seed 0: G 1.30–1.90, step 0.05.
Pilot length plus tail. Report per G: m_direct (CI), m_direct without pacemakers, firing fraction vs ceiling, network-level tail result, pacemaker count, m-hat (flagged).
Then:
- where m_direct crosses 0.95 and 1.00 at each size, with the local slope;
- whether a window exists at each size, and whether the two windows share any G at a 0.025 spacing (a criterion 4 preview);
- a D4 grid proposal using the network-level rule (at most 25 values; if impossible, say so and propose options).
Ask the author before starting. Commit to a clean tree first.

Stop and report, plain-words summary first. Do not start Phase C.

### 15.2 — 18 Oct 2026

Decisions from the author after the tail-decay report, recorded verbatim. **§15.2 wins where it conflicts with earlier sections.** Whitelist and physics unchanged. Stop at any ambiguity; ask the author before any job over 20 minutes; daytime runs only. `PREREGISTRATION.md` stays DRAFT.

**T1 —** The edge is defined by undriven-tail behaviour, the literal meaning of branching ratio 1: below it network activity dies, above it the network sustains itself. The window = G values where non-pacemaker network activity fades slowly after the pokes stop: it neither dies quickly nor holds. m_direct and m-hat stay reported as diagnostics; m_tail is a diagnostic only.

**T2 —** Lone pacemakers are identified from the layout before any run (your suggestion 2): each point's own-echo test from a short linear simulation with every other point passive, at each G. Validate against the pacemakers observed in Pilot A2 and the fine scan (hits, misses, false alarms). Tail tests count only non-pacemaker activity. Pacemaker counts and their share of driven-phase events stay reported.

**T3 —** Draft new criteria 1–3 and the window definition in PREREGISTRATION.md (still DRAFT). Every number is declared from a stated principle, not fitted to pilot data. Include a "dies" test, a "holds" test and the slow-fade band between them; keep "the lowest grid G dies quickly"; state how narrowness of the band is reported. Show how the existing pilot data would classify under the draft, but do not adjust any number to change those classifications. If a principled number looks wrong, say so and propose; don't change it.

**T4 — Criterion 4 (size):** replace "windows share at least one G" with: a window exists at every N0, and the shift in window centre per doubling of N0 is smaller between 5,000 and N_max than between 2,000 and 5,000. Keep the old wording in the amendment log with the reason (the edge moves with size).

**T5 —** Propose the Phase C undriven tail length (now 1,000 bins) so a slow fade is not mistaken for "holds"; give the cost of each option.

**T6 — Early stopping** (replaces N4's m_direct rule, C1 and C4 only): stop driving only if the run is saturated (as N4), or if the m_direct CI lies entirely below 0.5 (far below any observed edge, 0.84–0.94). Stopped runs still run their tail.

**T7 —** Update D4, F2, F3, N2 and N3 to the new window definition.

**T8 — OQ-48 (N_max):** propose 2–3 options with costs, given T4 (N_max must be clearly larger than 5,000).

**T9 —** Then propose the C1 grid at N0 = 5,000 (fine steps across the die → slow-fade → hold change, coarser elsewhere, at most 25 values) and an updated Phase C estimate.

Every new piece gets tests. Commit to a clean tree. Report, plain-words summary first. Do not start Phase C.

### 15.3 — 19 Oct 2026

Decisions from the author after the T-items report, recorded verbatim. **§15.3 wins where it conflicts with earlier sections.** Physics and whitelist unchanged. Stop at any ambiguity; ask before any job over 20 minutes; daytime runs only.

**U1 — OQ-71:** option 1. All of Sage's activity counts, pacemaker groups included; nothing is removed after a run. The T2 layout test is dropped from the criteria and from Phase C (keep its code and report as a diagnostic). Observed pacemakers are reported descriptively only, using a rate: a point firing at least 0.1 times per tail bin.

**U2 —** Finalise criteria 1–3 under U1 with the principled numbers already declared (network-quiet = at most 1% of N0 firing in a 10-bin stretch; "dies quickly" = quiet within the passive forgetting time, 40 bins at N0 = 2,000, 53 at 5,000, measured likewise at 10,000 on its reference geometry; "holds" = never quiet in the whole tail; slow fade = between). No number is adjusted to change any classification.

**U3 —** Tail length 2,000 bins for every Phase C run.

**U4 —** N_max = 10,000. The N_max leg and the C2 band use the F3-style extension: start from the C1 window (union over seeds) ±2 grid steps, then extend 2 grid steps at a time on whichever side is not yet bracketed (dies below, holds above), until bracketed or the grid ends.

**U5 —** Your F2 fallback reading is confirmed (5 grid values nearest the seed-mean midpoint between the last G that dies and the first that holds).

**U6 —** Final grid: your Grid B (23 values).

**U7 —** Add "Griffiths phase (rare-region effects in heterogeneous networks; proposed for brain networks)" to SAGE_ACADEMIC_PARALLELS.md, status "to verify".

Then write the complete pre-registration (seeds 1–3, run length 20,000, tail 2,000, grid, N_max, criteria 1–6, every amendment with its reason) marked "FINAL DRAFT — awaiting the author's sign-off", plus a one-page plain-English summary of exactly what would count as PASS, FAIL and INCONCLUSIVE. Give the updated Phase C estimate and the run order. Tests green, commit, clean tree. Do not start Phase C.

### 15.4 — 19 Oct 2026 (sign-off message)

The author's decisions after the final draft, recorded verbatim. **§15.4 wins where it conflicts with earlier sections.**

**S1 —** The five sign-off points are confirmed as built: (1) C2 and the N_max leg widen on their own results; (2) the "at most 9 values" limit on the N_max leg is dropped; (3) outright FAIL (no seed has a C1 window): C4 and N_max are skipped, C2 runs the 5 fallback values once, no widening; (4) criterion 4 per seed, window-centre shift per doubling of N0; (5) the criteria evaluator is built before Phase C.

**S2 —** Measure the speed at N0 = 10,000 (under 20 minutes) and update the estimate.

**S3 —** Build the criteria evaluator: it turns finished runs into PASS / FAIL / INCONCLUSIVE per criterion and per seed, exactly as PREREGISTRATION.md states, plus a plain-English verdict file. Test it on synthetic cases covering every outcome, and on the existing pilot data (seed 0), where it must reproduce the pre-registration's own classification (no window at either size). It applies the rules; it never changes them.

**S4 —** Then record the author's sign-off: PREREGISTRATION.md marked "APPROVED by the author" with the date and commit, frozen from then on. Commit to a clean tree. If S3 reveals any ambiguity in a rule, stop before S4 and report.

**S5 —** Give the author the exact commands to plan C1 and C3 and start the queue from his own PowerShell window (daytime blocks only; Ctrl+C pauses safely). Do not start it yourself.

**S6 —** Give the author the exact steps for a private GitHub push of the repo (a backup only, kept private; due 25 Oct). Do not make anything public.

Stop at any ambiguity. Report, plain-words summary first.

### 15.5 — 20 Oct 2026 (OQ-72 and the sign-off)

The author's decisions, recorded verbatim. **§15.5 wins where it conflicts with earlier sections.** Physics, whitelist and criteria unchanged. Standing rules: whitelist only, nothing else authored; stop at any ambiguity; ask the author before any job over 20 minutes; daytime runs only.

**1 — OQ-72:** all four cases accepted exactly as the evaluator does them now: (a) FAIL; (b) INVALID; (c) INCONCLUSIVE, INVALID only if all three seeds; (d) as described. Record in CLAUDE.md §15.5 and OPEN_QUESTIONS.md §10.

**2 —** Record the author's sign-off (S4): PREREGISTRATION.md marked "APPROVED by the author", with the date and commit, frozen from now on; planning guard lifted. Full tests green, commit, clean tree.

**3 — GitHub backup:** the author has created a PRIVATE repo, <private backup repository>. Add it as the remote "origin" and push master. If GitHub asks for a browser sign-in, tell the author to complete it. Confirm the push worked. Never make the repo public.

**4 —** Give the author the S5 commands to plan C1 and C3 and start the queue from his own PowerShell window. Don't start it yourself. Remind him not to run heavy jobs (like [another project]'s) at the same time, because that roughly doubles the campaign time.

Then stop and report.

### 15.6 — 22 Oct 2026 (round-2 planning: a planner gap)

Design session reading (the author's delegation), recorded verbatim. **Not a rule change:** `PREREGISTRATION.md` stays frozen as approved; physics, whitelist and criteria unchanged.

Round 1 of Phase C is complete (141/141 runs, 0 failed). Round 2 planning stopped: plan --phase C2, C4 and C3MAX each print "the grid values whose tail fades slowly are not one contiguous range ([1.4125, 1.4375]); criterion 1 requires one contiguous range".

From the C1 measurement files: seed 1 has no slow-fade value (dies up to 1.475, holds from 1.4875); seed 2 has slow fade at 1.425, 1.4375, 1.45 (contiguous); seed 3 has slow fade at 1.4125 and 1.4375, with 1.425 dying between them.

Design session reading (the author's delegation): this is a planner gap, not a rule question. Under the frozen PREREGISTRATION.md, a seed whose slow-fade values are not one contiguous range has no C1 window (criterion 1 fails for that seed), exactly like a seed with no slow-fade value. The round-2 legs start from the union over seeds of the C1 windows, so here they start from seed 2's window; seeds without a window contribute nothing.

1. Confirm this reading against the exact text of PREREGISTRATION.md. If the text supports any other reading, stop and report; change nothing.
2. If confirmed: fix the planners (C2, C4, C3MAX and anything else that computes a window) so a non-contiguous slow-fade set means "no window for that seed" instead of an error. Same in the criteria evaluator if it shares the code: it must report criterion 1 failing for that seed, with the reason. No other change. Add tests: one seed non-contiguous, one seed with no slow fade, one seed with a window.
3. Full tests green; commit to a clean tree (no runs are queued, so nothing is invalidated).
4. Dry run: show what C2, C4 and C3MAX would plan (G values, seeds, sizes, run counts) and the expected wall-clock time, without planning for real. Then give the author the exact commands.
5. Run the criteria evaluator on the finished round-1 runs as an interim, unofficial read, clearly marked "not final". Report per criterion and per seed in plain words.

Do not start any runs. Keep the report short: plain-words summary first, every term explained, decisions as yes/no.

### 15.7 — 26 Oct 2026 (OQ-73: a run that cannot be fitted)

The author's decision, recorded verbatim. **Not a rule change:** `PREREGISTRATION.md` stays frozen as approved; physics, whitelist and criteria unchanged.

OQ-73: option (A). Keep the frozen rule as written: a run that cannot be fitted is recorded as "not fitted" with its reason, and a criterion that needs it "cannot be evaluated". My earlier instruction (B) would have changed how §4 is applied after results exist; it is withdrawn. Record this in CLAUDE.md and OPEN_QUESTIONS.md.

1. Fix it in the one shared fit function (run sizes, durations, surrogates, power-check samples). Add tests. Full tests green, commit, git push.
2. Re-finalise the 3 C2 linear runs from their saved data. Approved now (about 30–45 minutes); no need to ask again.
3. Run plan for C2, C4 and C3MAX. Give the author the exact commands to start the expected 6 extra C2 runs himself, and to repeat planning until all three say 0.
4. After he reports they're done: run the official criteria evaluator on the complete campaign and write the final VERDICT.md. Report plain words first, then per criterion and per seed.

Change no rule.
