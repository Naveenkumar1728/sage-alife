# Answers to OPEN_QUESTIONS.md — 21 September 2026

Answered by the author with the design session. Section numbers refer to CLAUDE.md v2, which incorporates every answer below. Record each in `OPEN_QUESTIONS.md` §10.

## Geometry and topology

- **OQ-1** Widen the candidate set to the next nearest neighbours, one at a time, until 3 targets are found. Report how many points needed it. (§4.4)
- **OQ-2** Random initiation order from the geometry stream. "Connected" is undirected and includes inbound threads. (§4.4)
- **OQ-3** (i) Uniform among existing seed points. (ii) Self or already connected → redraw, up to 100 tries, then fall back to the local rule and report. (iii) "Long" is a provenance flag; report lengths per flag. The viewer always draws provenance-long threads. (§4.4)
- **OQ-4** Fail loudly = abort with an error. No reseeding. Should never trigger given OQ-1. (§4.4)
- **OQ-5** Region seed = 20260921, independent of run seeds; same centres everywhere. (§4.2)
- **OQ-6** Unequal populations accepted as intended. Report populations every run. (§4.2)
- **OQ-7** Degree-preserving double-edge swaps of the actual graph, 10 × thread-count swaps, 5 realisations. Shortest path from 1,000 random sources, fixed seed. (§4.4)

## Point interior

- **OQ-8, OQ-9, OQ-10** **Superseded** by the chord model (§4.5). Summary: threads pass through each point as offset chords; a forced core of three threads touch pairwise in every point; extra contacts only where chords pass within δ; δ calibrated so mean contacts ≈ mean threads per point; spacing floor 0.1 r_p on extra contacts; r_p = 0.4 d_nn.

## Firing, input and the step

- **OQ-11** Order as in §4.15. Injection is added after scattering, attenuated on the same write, and u is evaluated before injection.
- **OQ-12** Resting points scatter normally; nothing is reset or absorbed. Resting only blocks firing. (§4.8)
- **OQ-13** Same u. Upward crossing (prev ≤ θ < now) at point level, with the same n_ref applied as an event-rest counter. (§4.8)
- **OQ-14** Poked fires **are included** in A_t (the pre-registered series) and also recorded separately. In `linear`, a poke injects and counts as an event. (§4.8, §5.1)
- **OQ-15** Per-line A confirmed: full strength down every connected thread. (§4.8)

## Timing, loss, recording

- **OQ-16** Option (c): dt, n_ref, Δt_bin and δ are computed once per N0 from a reference geometry (calibration seed 999, baseline stiffness), frozen in **steps**, and reused for every run at that N0 including heterogeneity. (§4.10)
- **OQ-17** Stored energy over every sample in every buffer, computed once per bin. (§4.12)
- **OQ-18** (i) Yes, constant per line, shared by both directions. (ii) Injection is attenuated on the same write. (iii) Unequal weights at a contact under heterogeneity are intended. (§4.9)

## Sweeps and budget

- **OQ-19** Budget: cost-free, own machine. Total ≤ 150 core-hours before Phase C, or stop and propose. N_max set after the step-kernel benchmark: largest N0 with a single run ≤ 24 h within budget; default 50,000. (§6)
- **OQ-20** C1 and C2: both modes. C3 and C4: excitable only. (§6)
- **OQ-21** Each seed sets geometry and poke schedule. Within a seed, geometry is identical across all G and both modes. (§6)
- **OQ-22** (i) Input and output regions stay 1.0. (ii) Drawn once per seed, held across G. (iii) Yes, r_poke = 20. (iv) Per OQ-16. (§6)
- **OQ-23** Pilot first (Phase A, N0 = 2,000, G 0.5–6.0 step 0.25, exploratory, never counts). Final grid proposed from it, approved by the author, frozen before Phase C (Phase B). (§6)

## Pre-registration criteria

- **OQ-24** Window is 0.95 ≤ m̂ < 1.00 (upper bound strict). (§7)
- **OQ-25** Criterion 2 now: every G below the window has m̂ < 0.95, and the lowest grid G has m̂ < 0.90. (§7)
- **OQ-26** Each criterion evaluated per seed on the point estimate; must hold for all 3 seeds; CIs reported only; disagreement → INCONCLUSIVE. (§7)
- **OQ-27** "Dies out" = firing stops (10 consecutive empty bins) within 50 bins of stopping pokes, in the undriven tail that ends every Phase C run. (§5.4, §6, §7)
- **OQ-28** Windows at all N0 must share at least one G value. (§7)
- **OQ-29** (i) log10(x_max / x_min) of the fitted range ≥ 2. (ii) The grid values immediately below and above the window. (iii) Normalised LR: R > 0 and p < 0.05 against both exponential and lognormal. Sizes only; durations reported. (§5.2, §7)

## Measurement and controls

- **OQ-30** Circular shift of each point's event train by an independent random offset. Avalanche statistics recomputed (m̂ reported). 20 surrogates per run; at most 1 of 20 may pass. (§5.3, §7)
- **OQ-31** Report α as a positive number. (§5.2)
- **OQ-32** Every Phase C run ends with a 1,000-bin undriven tail; persistence measures in §5.4. No separate reverberation runs. (§6)

## State, viewer and tests

- **OQ-33** float64. (§6)
- **OQ-34** Option (b), counter-based PRNG with state carried through the kernel. (§4.13)
- **OQ-35** Option (b): vendor a pinned copy of three.js that ships a classic build, plus orbit controls, into `viewer/`. Chrome/Edge. Export runs after measurement. (§8)
- **OQ-36** Stream the event log to disk in chunks, no cap. (§4.12)
- **OQ-37** Assert E[t+1] ≤ E[t] + 1e−12 · E[0]; total energy = stored energy. (§9)
- **OQ-38** 10% relative tolerance; warning, not failure. (§4.3)
- **OQ-39** Pilot and campaign runs refuse without a commit or with a dirty tree. `--dev` runs are allowed, recorded as non-reportable. (§1 rule 6)

## Implementation choices IC-1 to IC-8

All approved as proposed. IC-4 (swappable interior builder) now hosts the chord model.
