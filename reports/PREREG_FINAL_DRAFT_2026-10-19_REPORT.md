# §15.3 report — final-draft pre-registration, 19 October 2026

`PREREGISTRATION.md` is complete and marked **"FINAL DRAFT — awaiting the author's sign-off"**; the one-page summary is `PREREGISTRATION_SUMMARY.md`. No simulation runs were made; the only computations were the frozen passive fade times (and constants) on the reference geometries.

## 1. In plain words

- **The criteria are final and use only declared numbers.** All activity counts, nothing is removed after a run, and every run's undriven tail is classified:
  - **dies:** network-quiet by the passive fade time, measured on the reference geometries as **40 bins (N0 = 2,000), 53 (5,000) and 68 (10,000)**;
  - **holds:** never quiet in the 2,000-bin tail;
  - **slow fade:** in between.

  The window is the slow-fade band. The 2,000 and 5,000 values on the reference geometries are exactly the seed-0 values U2 quoted.
- **Everything decided on 19 October is built and tested:**
  - all activity counts, and the own-echo layout test is no longer run in a queue (U1);
  - passive fade times frozen per N0 on the reference geometry (U2);
  - a 2,000-bin tail (U3);
  - N_max = 10,000, with C2, C4 and the N_max leg banded and extended in rounds (U4);
  - Grid B in the config (U6);
  - the Griffiths-phase parallel (U7).

  Reportable Phase C planning is refused until the sign-off is recorded (IC-18). Tests: **221 passing**.
- **Estimate: about 64–80 hours**, within the 150-hour budget. Runs take about 62 h; extension rounds up to about 10 h if every banded leg needs one; finalisation 1–3 h.
- **Already known and stated in the pre-registration (§7):** on seed 0 the pilots show **no window** under these criteria.
  - At N0 = 2,000 the slow-fade values are 1.475 and 1.525–1.575, with 1.5 holding in between, so they're not contiguous.
  - At N0 = 5,000 the tail goes from dying at 1.40 straight to holding at 1.45 on the 0.05 scan.

  Phase C uses seeds 1–3 and a finer grid (0.0125 steps at N0 = 5,000's change). No number was changed for this.
- **Before Phase C starts:** the tool that turns finished runs into PASS / FAIL / INCONCLUSIVE does not exist yet, and it must be built and committed **before** the first Phase C run. A queued reportable run refuses to start if the code has moved since it was planned, so adding the tool mid-campaign would stall the queue. I suggest building it next, before the sign-off commit.

## 2. What was built (§15.3)

| Item | Where | Tests |
|---|---|---|
| U1: tail class from all events (`undriven_tail.class`, `fast_bins`); the own-echo test is not called in a queue (code kept: `sage/echo.py`, `runner.compute_layout`, `prepare_layouts`); pacemaker rate 0.1 per tail bin (`measure.pacemaker_min_tail_rate`) | `runner._measure`, `_pacemaker_summary`; `echo.echo_window_end` | `tests/test_section15_measure.py` (a run's class equals `classify_tail(onset, fast_bins)`; no own-echo file is written; rate-based pacemakers) |
| U2: passive fade time per N0 on the reference geometry, cached beside the queue, computed (3 processes) by the supervisor before workers start | `runner.reference_passive_fade`, `get_passive_fade`, `prepare_frozen`; `scripts/freeze_passive_fade.py` | the run test checks the cached value and its calibration seed |
| U3: tail 2,000 bins | `configs/baseline.toml` | `tests/test_config.py` |
| U4: N_max = 10,000; `plan --phase C3MAX`; C2, C4, C3MAX start from the C1 windows ± 2 steps and add 2-step rounds on their own results until bracketed; no C4 / N_max band without a C1 window; C2's U5 fallback once | `runner.build_c3max_queue`, `bracket_extension`, `plan_phase_c` | `tests/test_runner.py` (initial band, a downward extension round, then nothing more; the no-window cases) |
| U6: the final grid | `run.final_grid` (23 values) | `tests/test_config.py` |
| U7: Griffiths phase | `SAGE_ACADEMIC_PARALLELS.md` 3.13 ("to verify") | — |
| IC-18: reportable Phase C planning refused until the sign-off | `runner._PHASE_C_AWAITING_SIGNOFF` | `tests/test_runner.py` |

Frozen constants measured on 19 October 2026 (calibration seed 999):

| N0 | dt | bin | n_ref | δ / r_p | T_fade (sample of 64) | measured in |
|---|---|---|---|---|---|---|
| 2,000 | 4.25296e-3 | 28 | 141 | 0.28125 | **40** (39–41) | 2 min |
| 5,000 | 3.02602e-3 | 29 | 144 | 0.28125 | **53** (52–56) | 13 min |
| 10,000 | 2.43926e-3 | 28 | 141 | 0.28125 | **68** (65–69) | 13 min (3 processes) |

The passive fade time grows with N0. A larger network spreads one firing's energy over more lines before the loss removes it. It is a property of the medium, measured the same way at each size, so it was not adjusted.

## 3. Phase C estimate (§8 of the pre-registration)

Speeds measured on 15–16 October with 3 workers: 33 ms per bin at N0 = 2,000 and 138 at 5,000. N0 = 10,000 is interpolated at 429 ms per bin between 5,000 and the 3 October benchmark at 20,000, so it is not measured. Each run is 22,222 driven + 2,000 tail = 24,222 bins. A window of 3 grid values is assumed, so each band is 7 values.

| Leg | Runs | Hours |
|---|---|---|
| C1 (N0 = 5,000) | 69 excitable + 3 scaled linear | 22.5 |
| C3 at 2,000 | 69 | 5.1 |
| C3 at N_max = 10,000 | 21 (initial band) | 20.2 |
| C2 (slow drive) | 21 excitable + 3 scaled linear | 7.6 |
| C4 (heterogeneity) | 21 | 6.5 |
| **Runs** | | **61.9** |
| Extension rounds, if needed (per round: C2 1.9, C4 1.9, N_max 5.8) | | 0–9.6 |
| Finalisation (20 m̂ surrogates per run; a power check of about 1 min per slow-drive measurement, about 90 of them) | | about 1–3 |
| Frozen constants and passive fade (3 sizes) | | under 1 |
| **Total** | | **about 64–80 h** (budget 150 h) |

Early stopping is not credited, and by T6 it should rarely trigger. A short benchmark at N0 = 10,000 (under 20 minutes) would replace the interpolated speed if you want it before Phase C.

## 4. Run order (§8 of the pre-registration)

1. Build and commit the criteria evaluator (§1), then the sign-off commit: `PREREGISTRATION.md` marked APPROVED with date and hash, and `_PHASE_C_AWAITING_SIGNOFF = False`.
2. `plan --phase C1`, `plan --phase C3`, `start`. C1 and C3 at N0 = 2,000 run together; C3 may run at any time (F4).
3. When every C1 run is done: `plan --phase C2`, `plan --phase C4`, `plan --phase C3MAX`, `start`.
4. When those are done, plan the three again. Each adds a round only where a side is not yet bracketed; repeat until each adds nothing.
5. Evaluate criteria 1–6 per seed and report.

The commands are in `RUNNING.md`, in plain English.

## 5. Readings to confirm at the sign-off

These are my readings of §15.3 where the text does not spell everything out. Each is built as described, and each is easy to change before the sign-off.

1. **"F3-style extension" for C2 and the N_max leg is judged on that leg's own results**, as F3 is for C4 since §15 D6.
2. **U4 removes the old "at most 9 values" cap** on the N_max leg. Its band now grows by extension rounds until bracketed or the grid ends.
3. **With no C1 window** (criterion 1 fails, Stage 1 FAILS): C4 and the N_max leg are not run; C2 runs the U5 fallback values once, as diagnostics, without extension rounds.
4. **Criterion 4** is evaluated per seed, with each size's window centre (the midpoint of its lowest and highest window G), comparing the magnitudes of the two shifts per doubling.
5. **The criteria evaluator** (§1) is built and committed before the first Phase C run.
