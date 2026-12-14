# IMPLEMENTATION_PLAN.md — Project Sage, Stage 1

## §0d. Status, 10 October 2026 — read this first

The pilot ran on 9 October and **stopped the plan**: no clean transition (OQ-56) and an m̂ that does not track the substrate (OQ-57). See `reports/PILOT_A_REPORT.md` and `reports/REPORT_2026-10-10.md`. The estimates in §0c below assumed a Phase C that cannot start as specified; they stand as arithmetic, not as a plan.

- **167 tests pass.**
- Built on 10 October: surrogates and duration fits in `finalise_run`, the C4 stiffness draw, the staged Phase C queue (F2–F4), F1(d) validated. Phase C planning needs `run.final_grid` (Phase B) and, for C2 and C4, answers to OQ-57, OQ-58 and OQ-60.
- Measured on the pilot: 46 runs in 55 minutes; median 31 ms per bin per run at N0 = 2,000 with 3 workers — twice as fast as the 3 October benchmark, which was taken on a hot machine.
- Open: OQ-56, OQ-57 (blocking), OQ-58, OQ-60, OQ-48.

---

## §0c. Status, 9 October 2026

Tracks CLAUDE.md v2 as amended by §13, §14, §14.1 **and §14.2 (9 October 2026)**. The sections below are earlier records; where they differ from this one, this one is current. The measurements of 3 October (§0b: E3 builds, E4 constants, E11 speeds, the E7 table) stand unchanged; nothing was re-measured on 9 October.

### State

- Stage 1 is fully built. **160 tests pass.**
- **One open question: OQ-48** (N_max). OQ-54 and OQ-55 were answered by §14.2, which also closes OQ-46. Nothing is provisional any more.
- **The pilot is ready.** `plan --phase A` is not blocked. The author starts it himself.

### What §14.2 changed

- **The Phase C run length is fixed at 20,000 bins after the transient.** §13 D3a, which chose it from the pilot, is gone. The pilot still reports how the interval narrows, as information.
- **The m̂ interval rule of §14.1 is accepted as it is.** It is used only for §13 D3b early stopping and for reporting. Every `measurement.json` carries the sentence "nominal 95% interval; measured coverage about 93% (E7 re-run)" beside the interval.
- **The tail-class rounding warning is accepted as a warning.** Every `measurement.json` reports the tail-rounding share. If a later result suggests short-tail rounding matters, flag it to the design session.

### Phase C estimate, with the run length fixed

`benchmark.campaign_estimate`, 3 workers, the speeds of 3 October (63.2 ms per bin at N0 = 2,000 and 193.9 at 5,000, each of 3 workers), the §14 run plan (F1–F4), early stopping not credited.

Phase A (46 runs, with the tail): **about 1.8 hours.**

Phase C without the N_max leg, in wall-clock hours. Every run is 20,000 bins after the transient. w is the number of grid values in the union of the C1 windows, which is not known until C1 has run:

| final grid | runs (w = 3) | w = 1 | w = 3 | w = 5 |
|---|---|---|---|---|
| 10 values | 108 | 32.1 | 37.2 | 42.2 |
| 15 values | 138 | 40.5 | 45.6 | 50.7 |
| 25 values | 198 | 57.4 | 62.5 | **67.5** |

By leg, for 25 values and w = 3: C1 excitable 31.9 h; C1 linear 1.3 h; C2 excitable 8.8 h; C2 linear 1.3 h; C3 at 2,000 10.3 h; C4 8.9 h.

**It fits the 150-hour cap in every case**, with at least 80 hours to spare before the N_max leg, which is still not costed (OQ-48). These speeds were measured on a machine running hot and swung by a factor of two to three from minute to minute, so treat the figures as rough.

---

## §0b. Status, 3 October 2026

Tracks CLAUDE.md v2 as amended by §13, §14 **and §14.1 (3 October 2026)**. §0a and §0 below are the 2 October and 22 September records; where they differ from this section, this section is the current one.

### State

Everything in §14 is now implemented: E1–E4 (with the §14.1 coin), E11, F1 (a)–(c), and the OQ-51 estimator settings. **159 tests pass.** The guard on planning the pilot is released. **The pilot is ready for the author to start.**

Open: **OQ-55** (the m̂ interval misses its coverage thresholds, narrowly — blocks Phase B's run-length choice and Phase C early stopping, not the pilot), **OQ-54** (tail-class rounding warning on every geometry), **OQ-48** (N_max).

### E3 — builds (`scripts/e3_build_matrix.py`, `reports/e3_builds_N*.json`)

| N0 | seeds | aborts | invariant failures | build time, mean / longest | peak memory |
|---|---|---|---|---|---|
| 2,000 | 999, 0–19 | 0 of 21 | 0 | 1.7 s / 5.8 s | 114 MB |
| 5,000 | 999, 0–19 | 0 of 21 | 0 | 4.7 s / 8.4 s | 152 MB |
| 20,000 | 999, 0–3 | 0 of 5 | 0 | 21.7 s / 35.4 s | 389 MB |
| 40,000 | 999, 0–3 | 0 of 5 | 0 | 42.1 s / 81.8 s | 699 MB |

The longest build at each size is the reference seed, which also calibrates δ and the clock. Under §13 D5, seeds 3 and 12 aborted at 2,000, about half the seeds at 5,000, and every seed at 20,000 and 40,000. In every build the smallest contact-to-chord-end distance, the smallest spacing between two contacts on a chord, and the shortest internal and tail pieces are all exactly s_min (to float tolerance).

Core placement on the reference geometries: about 21% of core contact-ends land on a trim line as placed (19% after spacing); 12.7% (2,000) and 14.2% (5,000) of core chords needed a spacing adjustment; **the coin was used on 3.2% (2,000), 2.9% (5,000), 3.0% (20,000) and 2.9% (40,000) of core chords.**

### E4 — frozen constants, old (§13 D5) against new (§14 E1–E2)

| | N0 = 2,000 old | N0 = 2,000 new | N0 = 5,000 old | N0 = 5,000 new |
|---|---|---|---|---|
| δ | 0.3125 r_p | **0.28125 r_p** | 0.3125 r_p | **0.28125 r_p** |
| dt | 3.61972e-3 | **4.25296e-3** | 2.66441e-3 | **3.02602e-3** |
| bin width (steps) | 34 | **28** | 34 | **29** |
| n_ref (steps) | 169 | **141** | 168 | **144** |
| steps per bin under the old 3·dt rule | 113 | 98 | 112 | 101 |
| D4 saving | 3.32× | 3.50× | 3.29× | 3.48× |
| mean contacts per point (target 6.0) | 5.946 | 6.105 | 5.954 | 6.090 |
| unconnected chords | 11.1% | 9.5% | 10.7% | 9.4% |
| lines | 47,740 | 48,938 | 119,422 | 122,044 |
| ring buffers | 5.7 MB | 4.9 MB | 15.5 MB | 13.6 MB |
| rounding over 16.7%: thread / internal / tail | 0.0 / 24.7 / 1.3% | 0.0 / 24.9 / **27.0%** | 0.0 / 25.0 / 1.2% | 0.0 / 25.0 / **25.6%** |

At 20,000 and 40,000 the reference geometry gives δ = 0.28125 r_p, a 28-step bin and n_ref = 141 at both sizes.

**The tail-class rounding warning now fires** (limit 25%). It is a warning, not a failure, and is reported as OQ-54.

### E11 — speed (`scripts/e11_queue_speed.py`, `reports/e11_N*.json`)

Milliseconds per bin of the queue's per-bin work (steps, energy scan, region count), excitable, G = 2.0. Median over 5-bin blocks, with the range, because **this laptop's speed varies by a factor of two to three from minute to minute under sustained load**.

| N0 | 1 worker: median (min–max) | 3 workers, each: median (min–max) | throughput with 3 workers |
|---|---|---|---|
| 2,000 | 45.8 (31.8–75.5) | 63.2 (45.8–108.5) | ×2.17 |
| 5,000 | 112.3 (85.9–199.7) | 193.9 (135.6–255.6) | ×1.74 |
| 20,000 | 1,266 (1,168–1,516) | 1,332 (1,267–1,421) | ×2.85 |
| 40,000 | 3,136 (2,893–4,251) | 3,782 (3,268–4,773) | ×2.49 |

For OQ-48, as information only: a Phase C run of 20,000 bins (23,222 bins with transient and tail) takes about 8.6 hours at N0 = 20,000 and about 24 hours at N0 = 40,000, with 3 workers running.

A scaled linear run carrying 25 values of G costs the same as a direct linear run (×0.95 and ×1.02 in two measurements).

The bins are shorter than on 22 September (28–29 steps against 34), but these timings are no faster than the 22 September ones (29.2 / 44.9 ms at 2,000; 145 / 181.5 ms at 5,000). I attribute that to the machine running hot after an hour of jobs, not to the substrate; I could not separate the two. The estimate below uses today's slower figures.

### Wall-clock estimate, with the new speeds

`benchmark.campaign_estimate`, 3 workers, 63.2 ms per bin at 2,000 and 193.9 at 5,000, early stopping not credited.

Phase A (46 runs, with the tail): **about 1.8 hours.**

Phase C without the N_max leg, in wall-clock hours; w is the number of grid values in the union of the C1 windows:

| grid | run length | w = 1 | w = 3 | w = 5 |
|---|---|---|---|---|
| 10 values | 5,000 | 9.1 | 10.6 | 12.0 |
| 10 values | 10,000 | 16.8 | 19.4 | 22.1 |
| 10 values | 20,000 | 32.1 | 37.2 | 42.2 |
| 15 values | 5,000 | 11.5 | 13.0 | 14.4 |
| 15 values | 10,000 | 21.2 | 23.9 | 26.5 |
| 15 values | 20,000 | 40.5 | 45.6 | 50.7 |
| 25 values | 5,000 | 16.3 | 17.8 | 19.2 |
| 25 values | 10,000 | 30.0 | 32.7 | 35.3 |
| 25 values | 20,000 | 57.4 | 62.5 | **67.5** |

By leg, for 25 values, 20,000 bins, w = 3: C1 excitable 31.9 h; C1 linear 1.3 h; C2 excitable 8.8 h; C2 linear 1.3 h; C3 at 2,000 10.3 h; C4 8.9 h.

**The new CI rule and the run length.** The interval is about 22% wider than before (2.38 against 1.96 standard errors). In the synthetic check, near the crossing (m of 0.98 to 0.995) the 0.01 half-width target is met in 94–100% of realisations at 20,000 bins, 51–92% at 10,000 and 9–30% at 5,000. So Phase B is likely to pick 20,000 bins, which is also what §14.1 falls back to; the 20,000 rows are the ones to plan on. **All of it fits the 150-hour cap.** The N_max leg is still not costed (OQ-48).

---

## §0a. Status, 2 October 2026

Tracks CLAUDE.md v2 as amended by §13 **and §14 (2 October 2026)**. §0 below is the 22 September record; where the two differ, this section is the current one.

### Done on 2 October (implemented, tested, committed)

| §14 item | What |
|---|---|
| E5 | Phase C seeds 1, 2, 3 written into `PREREGISTRATION.md` |
| E6 | Provisional readings recorded; P1 (OQ-44) no longer provisional; P2 and P6 marked provisional in every run folder; energy note wherever energy is reported |
| E7 | Lag-range check and synthetic bias/coverage study. **Report only** — OPEN_QUESTIONS.md OQ-51 |
| E8 | Every pilot run ends with a 1,000-bin undriven tail |
| E9 | `structure_report.json` in every run folder |
| E10 | Stale text tidied |
| E11 (part) | `benchmark.campaign_estimate` is now the wall-clock model with F1–F4 |
| F5 | New criterion-5 pass test and power check in `measure.py`; criterion rewritten in `PREREGISTRATION.md` |
| F6, F2–F4 | Written into `PREREGISTRATION.md` |
| K1 | `KAGGLE_PLAN.md` |

### Not done, and why

| §14 item | Waits on |
|---|---|
| E1, E2 (new core and extra contacts), E3 (build tests), E4 (reference geometries) | **OQ-49** — E1 does not say which of two exactly coincident core contacts goes where; it happens on about 3% of core chords |
| E11 benchmark at 20,000 and 40,000 | OQ-49 — those sizes do not build under §13 D5, and E1 is what fixes that |
| F1 (linear control by exact scaling), including its test (c) | **OQ-50** — F1(a) does not say whether a poke still sets the event-rest counter |
| **The pilot** | Both. `plan --phase A` refuses until they are implemented |

**147 tests pass** (was 138).

### Wall-clock estimate with the §14 run plan

Same method and the same measured speeds as §0 (44.9 ms per bin at N0 = 2,000 and 181.5 at 5,000, each of 3 workers; these predate E1–E2 and must be re-measured after E4). What changed is the list of runs: `linear` is one scaled run per seed (F1), and C2 and C4 run only on the C1 window plus 2 grid steps either side (F2, F3). Early stopping is not credited.

Phase A, now with the tail: 46 runs, **about 1.3 hours**.

Phase C without the N_max leg, in wall-clock hours. w is the number of grid values in the union of the C1 windows, which is not known until C1 has run:

| grid | run length | w = 1 | w = 3 | w = 5 |
|---|---|---|---|---|
| 10 values | 5,000 | 8.3 | 9.7 | 11.1 |
| 10 values | 10,000 | 15.4 | 17.9 | 20.4 |
| 10 values | 20,000 | 29.6 | 34.4 | 39.2 |
| 15 values | 5,000 | 10.5 | 11.8 | 13.2 |
| 15 values | 10,000 | 19.4 | 21.9 | 24.4 |
| 15 values | 20,000 | 37.2 | 42.0 | 46.8 |
| 25 values | 5,000 | 14.8 | 16.1 | 17.5 |
| 25 values | 10,000 | 27.3 | 29.8 | 32.3 |
| 25 values | 20,000 | 52.4 | 57.2 | **62.0** |

The worst case was 129.3 hours under §13; it is now about 62. By leg, for 25 values, 20,000 bins, w = 3: C1 excitable 30.7 h; C1 linear 1.2 h; C2 excitable 8.2 h; C2 linear 1.2 h; C3 at 2,000 7.3 h; C4 8.6 h.

Two assumptions in those figures have not been measured: the cost of an F1 scaled run (taken as equal to a direct run; it tracks one extra counter per grid G per point) and the new substrate's speed.

**The N_max leg is still not costed** (OQ-48 is open, and nothing above 5,000 points builds until E1 is in).

---

## §0. Status, 22 September 2026

Tracks CLAUDE.md v2 **as amended by §13**. Everything below §0 is the 21 September record.

### Built and tested

All of Stage 1's modules exist: `config`, `provenance`, `runfolder`, `junction`, `geometry`, `interior`, `lines`, `sim`, `snapshot`, `measure`, `runner` (the queue), `dashboard`, `export`, `benchmark`, and `viewer/`. **138 tests pass** under pytest 9.1.1, including every §9 item: snapshot/replay bitwise identity, and a queue-level stop-and-resume test that checks both the recorded series and the event log against an uninterrupted run.

Implemented today: D2 (class A optimisations; tail + free-end collapse), D4 (new clock), D5 (no contact at a chord end), D6 (extra-contact order), D7 (piece classes), D1's queue, and the §13.1 dashboard, `RUNNING.md` and point-type hook. Reference geometries rebuilt (D8).

### Measured speed (this machine: 4 physical cores, so 3 workers under D1)

| | N0 = 2,000 | N0 = 5,000 |
|---|---|---|
| steps per bin, new D4 clock | **34** | **34** |
| steps per bin, old 3·dt rule | 113 | 112 |
| **D4 saving** | **3.32×** | **3.29×** |
| kernel, ms per step | 0.551 (was 1.99) | 4.285 |
| ns per line-end | 11.5 (was 33.5) | 35.9 |
| lines after the D2 collapse | 47,740 (was 59,556: −20%) | 119,422 |
| **real queue, ms per bin, 1 worker** | **29.2** | **145** |
| **real queue, ms per bin, each of 3 workers** | **44.9** | **181** |
| throughput with 3 workers | ×1.95 | ×2.40 |

The D4 saving is well above the 1.2× threshold, so the new clock is in use. The rounding thresholds hold on the reference geometry: thread 0.0% over (limit 2%), internal 24.7–25.0% (limit 25% — by construction D4 sits right at it), tail 1.2–1.3% (limit 25%). **No rounding warning fires.**

"Real queue" includes the per-bin energy scan, recording and checkpoints, and is what the estimate uses. At N0 = 2,000 those add about 10 ms to every bin.

### The estimate (step 6), wall-clock hours on this laptop, 3 workers

Phase A: 46 runs at N0 = 2,000, 5,000 bins after transient, **about 1.1 hours.**

Phase C depends on what Phase B fixes. The columns are the D3a run length; the rows are the grid size. Without the N_max leg, with no run stopped early (upper bound):

| grid | run length 5,000 | 10,000 | 20,000 |
|---|---|---|---|
| 10 values (150 runs) | 14.4 h | 26.7 h | 51.2 h |
| 15 values (228 runs) | 22.0 h | 40.7 h | 78.1 h |
| 25 values (378 runs) | 36.4 h | 67.4 h | **129.3 h** |

D3b early stopping trims 1–11 h off these. The grid Phase B builds is designed to cover mostly the transition, so few values should stop early. Worst case by leg (20,000 bins, 25 values): C1 46.7 h, C2 44.6 h, C3 at 2,000 7.3 h, C4 30.7 h.

**Does it fit 150 hours? Phase A plus C1, C2, C4 and the N0 = 2,000 part of C3: yes, in every case, with at least ~19 hours to spare.**

**The N_max part of C3: no, not as the rules stand, for two separate reasons.**

1. **N_max cannot currently be built.** Under §13 D5 every seed tried at N0 = 20,000 and 40,000 aborts, including calibration seed 999 (OQ-45).
2. **The rules for N_max contradict the budget.** D3c sets N_max by "single run ≤ 24 hours", which makes the 27-run leg about 216 hours on its own. If N_max is instead set to fit what is left of 150 hours, it ranges from about 9,800 (run length 20,000, 25-value grid) to about 228,000 (run length 5,000, 10-value grid) (OQ-48). Those N_max figures are linear extrapolations from 5,000, because nothing larger builds.

### What blocks what

| | blocked by |
|---|---|
| Phase A (the pilot) | nothing. Seed 0 builds at 2,000. **Ready when the author says so.** |
| Freezing the pre-registration | OQ-45 (D5 aborts; seed selection), OQ-47 (criterion 5 lacks statistical power); also OQ-46, OQ-48 |
| C1, C2, C4 | OQ-45 — only about half of seeds build at 5,000 |
| C3 at N_max | OQ-45 and OQ-48 |
| C4 specifically | OQ-44 |

---


Tracks **CLAUDE.md v2**, 21 September 2026. Rewritten for the chord model.

Covers: module build order, the test schedule, **measured** substrate sizing and kernel speed, and the campaign estimate §6 requires before Phase C.

Nothing here is a design decision. Where the plan depends on an unanswered question it names the OQ from `OPEN_QUESTIONS.md` and stops there.

> **The rest of this document is the 21 September 2026 record, superseded by §0 above.** It is kept because its figures are what the 22 September decisions were made from.

> **Headline: the §6 budget is not achievable as specified.** Phase A costs about **14 core-hours** and is comfortably inside the 150-core-hour budget. Phase C, at the measured kernel speed, costs **2,700–6,900 core-hours** depending on the final grid size — 18× to 46× over. §6 says to stop and propose reductions rather than run; the proposals are in §8.

---

## 1. Ground rules

- **Nothing is authored by default** (§1 rule 1). Only the §1a whitelist: A1 arena and regions, A2 initial wiring, A3 unit physics, A4 core of three, A5 random pokes. Enforced at the config layer: an unrecognised key is refused, so an authored parameter has nowhere to live.
- No LLM, no pretrained model, no natural-language output (§1 rules 2, 3).
- Sweeps, bin widths, thresholds and criteria are pre-declared and not edited after results exist (§1 rule 4).
- Every run writes resolved config, seeds, git hash and outputs to its own folder. Pilot and campaign runs refuse to start without a commit and a clean tree; `--dev` runs are marked non-reportable (§1 rule 6).
- Provisional readings of the spec are recorded in each run folder under `provisional`, naming the open question, so no result can quietly depend on one.

## 2. Environment

Installed and verified 21 September 2026, pinned in `requirements.txt`:

| Component | Version |
|---|---|
| Python | 3.12.10 |
| NumPy | 2.4.1 |
| SciPy | 1.18.1 |
| Numba | 0.67.0 (llvmlite 0.49.0) |
| mrestimator | 0.2.0 |
| powerlaw | 2.0.0 |
| pytest | 9.1.1 |
| Machine | a 4-core Windows laptop |

**Numba/NumPy check (§9):** numba 0.67.0 requires `numpy<2.6,>=1.22`, satisfied by 2.4.1. Both `njit` and a parallel `prange` kernel compile and run. `NUMBA_NUM_THREADS = 8`. No version was changed.

## 3. Module build order

| # | Module | Status | Blocked by |
|---|---|---|---|
| **M0** | scaffold: `config.py`, `provenance.py`, `runfolder.py` | **done** | — |
| **M1** | `junction.py` — lossless scattering | **done** | — |
| **M2** | `geometry.py` — points, regions, small-world wiring, topology report | **done** | — |
| **M3** | `interior.py` — chord model, core of three, δ calibration | **done**, provisional on OQ-41, OQ-42 | — |
| **M4** | `lines.py` — thread paths, pieces, delays, ring buffers, junction table | **done**, provisional on OQ-40, OQ-42 | — |
| **M5** | `sim.py` — the per-step kernel, both firing modes, pokes, counter-based PRNG | **done** | — |
| **M6** | `benchmark.py` — measured speed and the campaign estimator | **done** — this session's endpoint | — |
| **M7** | `snapshot.py` — full state save/load, bitwise replay | next | — |
| **M8** | `measure.py` — m̂, avalanches, surrogates, saturation, undriven tail | after M7 | — |
| **M9** | `export.py` + `viewer/` — vendored three.js, dark/amber styling | after M8 | — |
| **M10** | run driver — per-N0 reference geometry, frozen constants, Phase A | after M7 | needs the §8 budget decision before Phase C |

Everything through M6 is built and tested. **This session stops at M6, as instructed.**

The three live questions (OQ-40, OQ-41, OQ-42) do not block M7–M9, but they do move the frozen per-N0 constants, so **the reference geometries must be rebuilt once they are answered**, before any pilot run.

## 4. Test schedule

107 tests pass under pytest 9.1.1. The §9 minimum set, and where each lives:

| §9 requirement | Where | Status |
|---|---|---|
| Junction energy conservation for 1, 3, 4 and 7 lines, equal and unequal weights | `test_junction.py::test_v2_energy_conservation_for_1_3_4_and_7_lines_equal_and_unequal_weights` | **done** |
| 4-line equal weights: transmit 0.5, reflect −0.5 | `test_junction.py::test_v2_contact_is_four_lines_transmit_half_reflect_minus_half` | **done** |
| 1-line: b = a | `test_junction.py::test_v2_free_end_is_one_line_and_reflects_everything` | **done** |
| Every point has the core of three | `test_substrate.py::test_every_point_has_the_core_of_three` | **done** |
| Every point has ≥ 3 connected threads | `test_substrate.py::test_every_point_has_at_least_three_connected_threads` | **done** |
| Every chord lies inside its ball | `test_substrate.py::test_every_chord_lies_inside_its_ball` | **done** |
| Every piece length > 0 | `test_substrate.py::test_piece_lengths_are_non_negative_and_degeneracy_is_reported` | **done, with a measured exception — see OQ-42** |
| δ calibration hits its target within 2% | `test_substrate.py::test_delta_calibration_hits_its_target` | **done** |
| Ring-buffer delays exact | `test_sim.py::test_ring_buffer_delay_is_exact` | **done** |
| Rounding-error report produced | `test_substrate.py::test_rounding_error_report_is_produced_per_class` | **done** |
| Snapshot/replay bitwise identity | M7 | **not yet** |
| `linear`, loss on, no pokes: E[t+1] ≤ E[t] + 1e−12·E[0] | `test_sim.py::test_linear_mode_with_loss_and_no_pokes_never_gains_energy` | **done** |

Beyond the minimum, and worth naming: the closest-point routine is checked against a brute-force grid search; the kernel is checked for bitwise determinism from its seed; lossless junctions are checked to conserve energy through the whole substrate at α = 0; the poke rate is checked against `r_poke`; no point fires twice inside its rest period; and a lint test (`test_no_magic_numbers.py`) refuses any numeric literal in `sage/` that is neither 0, 1, 2 nor a named module constant.

Still to write, with their modules: snapshot/replay bitwise identity (M7); the MR pipeline validated against a synthetic branching process of known m, and the avalanche fitter validated against synthetic power-law and exponential samples (M8, both *before* either package is pointed at Sage data).

## 5. Provisional readings, isolated

Three passages are being read one particular way while the question is open. Each is confined to one place and recorded in every run folder.

| OQ | Reading | Where it lives |
|---|---|---|
| OQ-40 | any piece containing the crossing is a `thread` piece | one branch in `lines.py` |
| OQ-41 | the spacing floor tests each extra against everything accepted so far, in ascending gap order | `point_interior.extra_contact_order` in config, listed in `config.PROVISIONAL_KEYS` |
| OQ-42 | zero-length pieces are kept, with delay 1 and attenuation 1 | `lines.py`, reported as `zero_length_pieces` |

All three move the frozen per-N0 constants, so all three must be closed before `PREREGISTRATION.md` is frozen.

## 6. Measured substrate sizing

Analytic where it is clean, measured where it is not. The measured figures come from the reference geometry (calibration seed 999, baseline stiffness), which is the one §4.10 freezes the constants from.

### 6.1 Derivation

**D1 — mean nearest-neighbour distance.** For N₀ uniform points in the unit ball, d_nn = Γ(4/3)·N₀^(−1/3) = 0.8930·N₀^(−1/3), which is §4.3's 0.554·(V/N₀)^(1/3). Measured 0.071831 at N₀ = 2,000 (expected 0.070881, +1.3%) and 0.042066 at 10,000 (expected 0.041451, +1.5%). Both inside the 10% tolerance; the small positive bias is the finite-ball boundary effect.

**D2 — interior radius.** r_p = 0.4 · d_nn: 0.028732 at 2,000, 0.016826 at 10,000.

**D3 — chord length.** A chord offset by ρ ⊥ u and clipped to the ball has length 2√(r_p² − ρ²), with ρ uniform on a disk of radius b = 0.8 r_p, so p(ρ) ∝ ρ:

> E[length] = (4/b²)·(1/3)·(r_p³ − (r_p² − b²)^{3/2}) = 6.25 × (1/3) × (1 − 0.216) × r_p = **1.6333 r_p**

Measured: 1.632 r_p. The derivation is confirmed to four figures.

**D4 — counts, exactly.** Threads = k_local · N₀ = 3N₀. Chords = 2 × threads = 6N₀. Contacts are calibrated so that mean contacts per point equals mean threads per point (= 2·3 = 6), so contacts ≈ 6N₀. Then:

> pieces P = threads + 2 × contacts = 3N₀ + 12N₀ = **15N₀**
> lines = 2P = **30N₀** · slots = **30N₀** · junctions = 2·threads + contacts = **12N₀**

with the junctions splitting into 6N₀ free ends at 1 line each and 6N₀ contacts at 4 lines each: 6N₀ + 24N₀ = 30N₀ line-ends ✓.

| Measured | N₀ = 2,000 | predicted | N₀ = 10,000 | predicted |
|---|---|---|---|---|
| pieces | 29,778 | 30,000 | 149,032 | 150,000 |
| lines / slots | 59,556 | 60,000 | 298,064 | 300,000 |
| junctions | 23,889 | 24,000 | 119,516 | 120,000 |
| free ends / contacts | 12,000 / 11,889 | 12,000 / 12,000 | 60,000 / 59,516 | 60,000 / 60,000 |

Within 0.7% throughout; the shortfall is the δ calibration landing at 5.94 contacts per point rather than exactly 6.00.

**Against the v1 triangle model**, which needed 39N₀ lines: the chord model is **23% cheaper per point**. But see D5 — that saving is more than cancelled.

**D5 — the frozen timing constants, measured.**

| | N₀ = 2,000 | N₀ = 10,000 |
|---|---|---|
| δ | 0.2500 r_p | 0.2500 r_p |
| mean contacts per point | 5.944 (target 6.000) | 5.952 (target 6.000) |
| unconnected chords | 10.5% | 10.5% |
| dt | 1.30133 × 10⁻³ | 7.27595 × 10⁻⁴ |
| median thread-piece delay | 0.125065 | 0.0720788 |
| **Δt_bin** | **96 steps** | **99 steps** |
| **n_ref** | **481 steps** | **495 steps** |
| zero-length pieces (OQ-42) | 1,492 (5.0%) | 7,188 (4.8%) |

Δt_bin is near enough N₀-independent in *steps*, as expected: dt ∝ r_p ∝ d_nn and the thread-piece length is dominated by the crossing, which also scales with d_nn. The 3-step drift from 96 to 99 comes from long threads, whose length does not shrink with N₀.

**A finding worth flagging.** §12 records the timing as "loosened for speed: r_p = 0.4 d_nn; dt rule 3 steps". Measured, it did not come out that way. The v1 triangle model was predicted to need ~70 steps per bin; the chord model measures **96–99**. The reason is that internal pieces are now gaps between contacts *along a chord*, and the core of three forces contacts regardless of gap, so the short tail of that distribution is heavier than the old inter-contact distances were. The spacing floor removes the short extras, but core contacts bypass it (this is also the mechanism behind OQ-42). Net: about **40% more steps per bin** than the loosening was aiming for.

**D6 — memory.**

| N₀ | buffer samples | per point | buffers | tables | total |
|---|---|---|---|---|---|
| 2,000 | 2,086,428 | 1,043 | 15.9 MB | 6.1 MB | **22.0 MB** |
| 10,000 | 12,499,086 | 1,250 | 95.4 MB | 30.6 MB | **125.9 MB** |

Per-point memory grows slowly with N₀ because long-thread buffers scale as N₀^(1/3): a long thread's length stays ~1 while dt shrinks. Extrapolating, N₀ = 50,000 needs roughly 0.7 GB and N₀ = 200,000 roughly 3 GB. **Memory is not the constraint anywhere in the plausible range.**

## 7. Measured kernel speed

Single-threaded, `NUMBA_NUM_THREADS` irrelevant (the kernel is not yet parallel), timed over 20 bins after a 2-bin warm-up that absorbs JIT compilation.

| N₀ | slots (line-ends) | **ms per step** | **ns per line-end** | steps/s |
|---|---|---|---|---|
| 2,000 | 59,556 | **1.99** | **33.5** | 502 |
| 10,000 | 298,064 | **20.19** | **67.7** | 50 |

Medians of three independent repeats each: 2.434 / 1.960 / 1.994 ms per step at N₀ = 2,000, and 20.188 / 20.052 / 21.534 at 10,000.

**The per-line-end cost doubles between the two sizes.** That is the memory hierarchy, not the algorithm: the ring buffers are 15.9 MB at N₀ = 2,000, straddling this machine's 12 MB L3, and 95.4 MB at 10,000, entirely in DRAM. Each line-end costs two scattered accesses — one read at its arrival junction, one write at its departure junction — so once the buffer leaves cache the kernel is latency-bound. Above N₀ ≈ 10,000 the cost per line-end should plateau near 70–80 ns, and the estimates below assume it stays at 67.7 ns, which is the optimistic end.

Repeats of the same configuration spread by 24% at N₀ = 2,000 and 7% at N₀ = 10,000 on this machine (a laptop that throttles), so the small-N figure is good to about ±25% and the large-N figure to about ±10%. That does not change any conclusion below: the budget is exceeded by more than an order of magnitude.

Build time is negligible against run time but not against the pilot: geometry 0.25 s, interior 2.87 s, pieces 0.78 s at N₀ = 10,000. The δ calibration dominates the interior build and is pure Python; it runs once per N₀ under §4.10, so it never enters the campaign cost.

The per-bin energy scan (§4.12, OQ-17) costs 7.7 ms at N₀ = 2,000 and 17.4 ms at 10,000 — that is **0.9% of a bin** at 10,000 (17.4 ms against 99 × 20.2 = 2,000 ms). Not a concern.

## 8. The campaign estimate, and the budget

Phase C run length (§6): 20,000 bins after a 10% transient plus a 1,000-bin undriven tail = **23,222 bins per run**.

| N₀ | steps per run | **hours per single Phase C run** |
|---|---|---|
| 2,000 | 2.23 M | **1.24** |
| 10,000 | 2.30 M | **12.89** |
| 50,000 | 2.30 M | **64.5** (extrapolated) |

**Phase A (pilot).** N₀ = 2,000, 23 G values, both modes, one seed, 5,000 bins after transient = 5,556 bins: 46 runs × 0.30 h = **14.0 core-hours**. Inside budget.

**Phase C.** Runs scale with the final grid size, which Phase B fixes. Writing the grid size as *g*: C1 = 6*g* runs at 10,000, C2 = 6*g* at 10,000, C3 = 3*g* at 2,000 plus 27 at N_max, C4 = 3*g* at 10,000.

| final grid | N_max | Phase A | Phase C | **total** | vs 150 h budget |
|---|---|---|---|---|---|
| 10 values | 18,000 | 14.0 | 2,664 | **2,678** | **18× over** |
| 15 values | 18,000 | 14.0 | 3,674 | **3,689** | **25× over** |
| 25 values | 18,000 | 14.0 | 5,696 | **5,710** | **38× over** |
| 25 values | 50,000 | 14.0 | 6,838 | **6,852** | **46× over** |

Worst case, broken out (grid 25, N_max 50,000):

| Leg | runs | core-hours |
|---|---|---|
| C1 primary, N₀ = 10,000, both modes, 3 seeds | 150 | 1,983 |
| C2 slow drive, N₀ = 10,000, both modes, 3 seeds | 150 | 1,983 |
| C3 finite size, N₀ = 2,000, excitable, 3 seeds | 75 | 95 |
| C3 finite size, N₀ = 50,000, excitable, 3 seeds, ≤9 values | 27 | 1,785 |
| C4 heterogeneity, N₀ = 10,000, excitable, 3 seeds | 75 | 992 |

**§6 says: "If over 150 core-hours, stop and propose reductions." This plan stops here.** The proposals are the efficiency review, which is a separate deliverable this session; nothing in it is implemented.

### N_max

§6 sets N_max as the largest N₀ whose single run takes ≤ 24 hours, default 50,000. At the measured speed a single Phase C run takes 12.89 h at N₀ = 10,000, so scaling linearly in line-ends the 24-hour ceiling falls at **N₀ ≈ 18,600**, not 50,000. A single run at 50,000 would take about **65 hours**.

So: **N_max ≈ 18,000 on this machine at the current kernel speed**, unless the kernel gets faster or the rule changes. Memory is nowhere near binding — 50,000 would need about 0.7 GB.

## 9. Risks

| Risk | Impact | Response |
|---|---|---|
| **The §6 budget is exceeded by 18–46×** | Phase C cannot be run as specified | Reported here and in the efficiency review; §6 requires the author's decision before anything runs |
| The per-line-end cost may worsen above N₀ = 10,000 | N_max falls further | Benchmark at the chosen N_max before committing to C3 |
| OQ-40, OQ-41, OQ-42 move the frozen constants | Reference geometries and Δt_bin change, and Δt_bin feeds m̂ | All three must be closed before `PREREGISTRATION.md` is frozen; runs record which reading they used |
| The §4.10 tail-class rounding warning fires on the reference geometry (6.3% at 2,000, 6.0% at 10,000, limit 5%) | A real signal about the substrate, not a nuisance | Reported every run; the cause is OQ-42 |
| Benchmark variance on a throttling laptop | Estimates good to ±25% | Stated; it changes no conclusion at this magnitude |
| ~10.5% of chords are unconnected | Those threads pass through without interacting at that host | Expected under §4.5 and reported; flagged here only so the number is not a surprise later |

## 10. Next

M7 snapshot and the bitwise replay test, then M8 measurement with its two validation tests, then M9 export and viewer. The run driver and Phase A wait on the §8 budget decision.
