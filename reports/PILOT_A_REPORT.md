# Phase A pilot — report

Written 10 October 2026. The pilot ran on 9 October 2026, started by the author. **Exploratory: it never counts toward §7.** Every number here comes from `scripts/pilot_report.py` reading the 46 finished run folders; the machine-readable version is `reports/pilot_A_summary.json`.

Every m̂ interval below is a nominal 95% interval; measured coverage about 93% (E7 re-run).

## What the pilot shows, in plain words

**Excitable mode has no clean transition on this grid.** There is no range of G where m̂ rises through 0.95–1.00 with activity dying below and exploding above. Instead the substrate switches, inside one grid step, from doing nothing to doing everything:

- **G ≤ 1.5: nothing propagates.** Activity is the pokes and nothing else: 0 to 0.2% of events are anything other than a poke. Firing stops the moment the pokes stop.
- **G = 1.75: barely anything propagates.** 6.4% of events are not pokes — about 0.07 extra events per poke. Firing still stops at once in the tail.
- **G = 2.0: everything fires, for ever.** The run sits quiet for about 100 bins, then ignites and stays at 17.8% of points firing per bin. It does not stop when the pokes stop: all 1,000 tail bins are as busy as the driven ones.
- **G ≥ 2.25: the same, sooner and fuller.** Ignition takes under 10 bins. Firing settles at 19.0% to 19.72% of points per bin and never stops in the tail.

So between G = 1.75 and G = 2.0 the share of events the substrate adds by itself goes from 0.06 to 0.999. If a critical point exists it lies inside that one step, and the 100-bin wait before ignition at G = 2.0 is what a sudden jump looks like, not a gradual one. The pilot cannot say more than that; it has no run between 1.75 and 2.0.

**19.72% is a ceiling, not a level.** A point can fire once every n_ref + 1 = 142 steps and a bin is 28 steps, so at most 28/142 = 19.72% of points can fire per bin. Above G ≈ 3 every point fires as often as its rest period allows. The saturated state also oscillates with a period of about 5 bins — the rest period: its bin-to-bin correlation is −0.55 at lag 2 and +0.96 at lag 5 at G = 3.

**m̂ does not track any of this.** It reads about 1 almost everywhere:

- Where nothing propagates (G ≤ 1.5), m̂ = 0.998–0.999 with an interval of about ±0.65. The series is pure poke noise; its correlations are zero within noise (|r_k| ≈ 0.012); the estimator fits a flat line through that noise, which is "m = 1" with an amplitude of 0.0003.
- Where everything is saturated (G ≥ 2.0), m̂ = 0.954–1.000. The series is a constant level with a rest-period oscillation on top, not a branching process, and the exponential fit means nothing there either.
- The only run where m̂ reflects what is happening is G = 1.75: m̂ = 0.42, against a directly counted 0.064.

The synthetic check (E7) never covered these cases: its smallest m was 0.90, and it had no saturated series.

**The linear control looks clearly non-critical by what it does, but not by m̂.** Its activity stays between 0.12% and 0.85% of points per bin, firing stops within 0 to 9 bins of the pokes stopping, and stored energy is below 1% of its driven level after 37 bins at every G. But its m̂ is 0.994–0.996 at G = 0.5–1.5 and exactly 1.0000 at G = 2.25–4.25, with intervals up to ±1.2. Read by the letter of criterion 1, the control has a "window" at G = 0.5 to 1.5.

## Where m̂ crosses 0.95, 1.00 and 1.05 (excitable)

It does not cross them in any usable sense:

- **0.95:** m̂ is already above 0.95 at the lowest G (0.999 at G = 0.5), falls to 0.42 at G = 1.75, and is back at 0.999 at G = 2.0.
- **1.00:** never reached to four decimals except G = 3.0–3.75, which read 1.0000 (0.99997 to 1.00000) in the saturated state.
- **1.05:** never reached at any G.

## The Phase B rule cannot be applied

§6: the grid runs "from 0.25 below the highest G with m̂ < 0.85, to 0.25 above the lowest G with m̂ ≥ 1.05 or firing fraction > 20%".

- The lower end is defined: the only G with m̂ < 0.85 is 1.75, so the grid would start at 1.5.
- **The upper end is not:** no G has m̂ ≥ 1.05, and no G has a firing fraction above 20% — nor can any, because the ceiling is 19.72%.

The same 20% figure is in §7 criterion 3, where it also cannot be met.

## Structure of the pilot geometry (N0 = 2,000, seed 0)

| | |
|---|---|
| Region populations | input 248; output_L 219; output_R 117; interior 74, 310, 188, 230, 303, 311 |
| d_nn | measured 0.07294; expected 0.07088; 2.9% apart (tolerance 10%) |
| Threads | 6,000; 5,682 local (median length 0.130), 318 long (5.3%; median length 1.008) |
| Widening / long fallbacks | 10 points needed widening; 0 fallbacks |
| Degree | mean 6.0; minimum 3; maximum 13 |
| Clustering coefficient | 0.280, against 0.0030 ± 0.0007 for the 5 degree-preserving randomisations |
| Mean shortest path | 6.34, against 4.52 ± 0.003 randomised |
| Contacts per point | 6.02 (target 6.0); 9.9% of chords unconnected |
| Coin flips (§14.1) | 186 of 6,000 core chords (3.1%) |
| Rounding over 16.7% | thread 0.0%; **internal 25.4%**; tail 25.3% (limit 25% for both) |

High clustering with a path only 40% longer than random: the small-world wiring is as intended.

**New, small:** on this seed the **internal**-class rounding warning also fires (25.4% against 25%). The clock is frozen on the reference seed, where internal pieces sit at 24.9%; other seeds land a little either side. §14.2 accepted the tail-class warning; the internal class was not discussed.

## Throughput

- The whole pilot took **55 minutes** of wall clock with 3 workers (10:28 to 11:23 UTC). I had estimated 1.8 hours.
- Per run: median 31 ms per bin (range 17 to 39), each of 3 workers. The 3 October benchmark had 63 ms; the machine was evidently cooler.
- Sum of run times: 2.59 hours.

## How the interval narrows with run length (information only)

m̂ ± half-width on the first 1,000 to 5,000 bins after the transient:

| G | 1,000 | 2,000 | 3,000 | 4,000 | 5,000 |
|---|---|---|---|---|---|
| 1.75 | 0.637 ± 0.462 | 0.527 ± 0.593 | 0.483 ± 0.485 | 0.416 ± 0.551 | 0.422 ± 0.270 |
| 2.0 | 0.999 ± 0.309 | 0.999 ± 0.179 | 0.999 ± 0.059 | 1.062 ± 0.134 | 0.999 ± 0.099 |
| 3.0 | 0.995 ± 0.764 | 0.978 ± 0.503 | 0.997 ± 0.029 | 1.014 ± 0.231 | 1.000 ± 0.023 |
| 4.5 | 0.979 ± 0.310 | 0.979 ± 0.950 | 0.998 ± 0.027 | 0.979 ± 0.032 | 0.982 ± 0.020 |

It does not narrow steadily; it jumps about. That is the estimator being applied to series that are not branching processes, not a property of run length.

## A reading of why, for the design session to check

This is my reading of the mechanism, not a finding. At a contact, one arriving wave of amplitude a gives |p_J| = a/2, because every contact joins four lines. A firing sends A = G down each thread, and it arrives attenuated by about 6% over a typical thread piece. So a single arrival fires the next point when G × 0.94 / 2 > 1, i.e. G above about 2.1 — **and that threshold is nearly the same at every point**, because every contact has four lines and thread pieces differ little in length. Below it a point needs two arrivals to coincide, which is rare; above it every firing can fire every neighbour. The step from "almost none" to "almost all" is then as narrow as the spread of thread-piece lengths allows.

## What was not done

Per the instruction, work stopped after this report: no N0 = 5,000 spot check, no F1(d) validation, no Phase B proposal, no N_max options, no Phase C queue builder, no public-repo check. Nothing was run beyond reading the pilot's folders.

## Completeness

46 of 46 runs are `done`, 6,555 bins each (555 transient + 5,000 + 1,000 undriven tail), none stopped early, no errors in any status or log. Every folder holds all eleven expected files. Every folder records commit `adef467` with a clean tree and no provisional settings. In every run the event log holds exactly as many events as the series counts, stored energy is finite throughout, and no poke lands in the tail.

## Excitable mode

"Events beyond pokes" is the share of driven-phase events that were not pokes: a direct count of how much the substrate adds to its input.

| G | m̂ | CI | firing fraction | events beyond pokes, per event | firing persistence (bins) | energy persistence (bins) |
|---|---|---|---|---|---|---|
| 0.5 | 0.9991 | 0.351 to 1.647 | 0.114% | 0.0000 | 0 | 37 |
| 0.75 | 0.9991 | 0.351 to 1.647 | 0.114% | 0.0000 | 0 | 37 |
| 1 | 0.9991 | 0.351 to 1.647 | 0.114% | 0.0000 | 0 | 37 |
| 1.25 | 0.9988 | 0.327 to 1.670 | 0.114% | 0.0002 | 0 | 37 |
| 1.5 | 0.9979 | 0.232 to 1.763 | 0.114% | 0.0018 | 0 | 37 |
| 1.75 | 0.4229 | 0.077 to 0.768 | 0.121% | 0.0641 | 0 | 36 |
| 2 | 0.9989 | 0.909 to 1.089 | 17.784% | 0.9992 | never stopped (1,000) | never fell (1,000) |
| 2.25 | 0.9997 | 0.668 to 1.332 | 19.001% | 0.9997 | never stopped (1,000) | never fell (1,000) |
| 2.5 | 0.9992 | 0.759 to 1.239 | 19.475% | 0.9999 | never stopped (1,000) | never fell (1,000) |
| 2.75 | 0.9845 | 0.745 to 1.224 | 19.694% | 0.9999 | never stopped (1,000) | never fell (1,000) |
| 3 | 1.0000 | 1.000 to 1.000 | 19.711% | 0.9999 | never stopped (1,000) | never fell (1,000) |
| 3.25 | 1.0000 | 1.000 to 1.000 | 19.717% | 0.9999 | never stopped (1,000) | never fell (1,000) |
| 3.5 | 1.0000 | 1.000 to 1.000 | 19.718% | 1.0000 | never stopped (1,000) | never fell (1,000) |
| 3.75 | 1.0000 | 1.000 to 1.000 | 19.718% | 0.9999 | never stopped (1,000) | never fell (1,000) |
| 4 | 0.9787 | 0.958 to 1.000 | 19.718% | 1.0000 | never stopped (1,000) | never fell (1,000) |
| 4.25 | 0.9990 | 0.977 to 1.021 | 19.718% | 1.0000 | never stopped (1,000) | never fell (1,000) |
| 4.5 | 0.9778 | 0.955 to 1.001 | 19.718% | 0.9999 | never stopped (1,000) | never fell (1,000) |
| 4.75 | 0.9990 | 0.969 to 1.028 | 19.718% | 1.0000 | never stopped (1,000) | never fell (1,000) |
| 5 | 0.9710 | 0.942 to 1.000 | 19.718% | 1.0000 | never stopped (1,000) | never fell (1,000) |
| 5.25 | 0.9539 | 0.903 to 1.004 | 19.718% | 1.0000 | never stopped (1,000) | never fell (1,000) |
| 5.5 | 0.9788 | 0.907 to 1.050 | 19.718% | 1.0000 | never stopped (1,000) | never fell (1,000) |
| 5.75 | 0.9787 | 0.944 to 1.014 | 19.718% | 1.0000 | never stopped (1,000) | never fell (1,000) |
| 6 | 0.9989 | 0.946 to 1.052 | 19.718% | 1.0000 | never stopped (1,000) | never fell (1,000) |

Tail-rounding share: 25.3% in every run (one geometry, seed 0).

## Linear mode (control)

| G | m̂ | CI | firing fraction | events beyond pokes, per event | firing persistence (bins) | energy persistence (bins) |
|---|---|---|---|---|---|---|
| 0.5 | 0.9958 | 0.307 to 1.685 | 0.120% | 0.0000 | 0 | 37 |
| 0.75 | 0.9958 | 0.307 to 1.685 | 0.120% | 0.0000 | 0 | 37 |
| 1 | 0.9958 | 0.307 to 1.685 | 0.120% | 0.0000 | 0 | 37 |
| 1.25 | 0.9953 | 0.281 to 1.709 | 0.120% | 0.0005 | 0 | 37 |
| 1.5 | 0.9940 | 0.396 to 1.592 | 0.120% | 0.0046 | 0 | 37 |
| 1.75 | 0.4807 | -0.136 to 1.097 | 0.125% | 0.0413 | 0 | 37 |
| 2 | 0.1084 | -0.397 to 0.614 | 0.203% | 0.4095 | 1 | 37 |
| 2.25 | 1.0000 | 0.139 to 1.861 | 0.502% | 0.7616 | 1 | 37 |
| 2.5 | 1.0000 | 0.570 to 1.430 | 0.546% | 0.7809 | 1 | 37 |
| 2.75 | 1.0000 | 0.640 to 1.360 | 0.554% | 0.7841 | 1 | 37 |
| 3 | 1.0000 | 0.644 to 1.356 | 0.561% | 0.7867 | 1 | 37 |
| 3.25 | 1.0000 | 0.641 to 1.359 | 0.571% | 0.7904 | 2 | 37 |
| 3.5 | 1.0000 | 0.647 to 1.353 | 0.581% | 0.7941 | 2 | 37 |
| 3.75 | 1.0000 | 0.302 to 1.698 | 0.594% | 0.7986 | 7 | 37 |
| 4 | 1.0000 | 0.096 to 1.904 | 0.613% | 0.8047 | 7 | 37 |
| 4.25 | 1.0000 | 0.016 to 1.984 | 0.641% | 0.8132 | 7 | 37 |
| 4.5 | 0.0099 | -1.199 to 1.218 | 0.676% | 0.8231 | 7 | 37 |
| 4.75 | 0.0284 | -1.113 to 1.170 | 0.712% | 0.8319 | 7 | 37 |
| 5 | 0.0342 | -1.012 to 1.080 | 0.741% | 0.8387 | 7 | 37 |
| 5.25 | 0.0460 | -0.812 to 0.904 | 0.768% | 0.8442 | 8 | 37 |
| 5.5 | 0.0655 | -0.503 to 0.634 | 0.795% | 0.8495 | 9 | 37 |
| 5.75 | 0.0957 | -0.008 to 0.199 | 0.823% | 0.8546 | 9 | 37 |
| 6 | 0.1135 | -0.055 to 0.282 | 0.854% | 0.8598 | 9 | 37 |

No linear-mode poke was blocked (§14 F1a).
