# EFFICIENCY_REVIEW.md — Project Sage, Stage 1

Analysis only. **Nothing in this document is implemented.** Written 21 September 2026 against CLAUDE.md v2 §6, from the measured kernel speed in `IMPLEMENTATION_PLAN.md` §7.

Every estimate is classified:

- **(A)** same results bit for bit — pure engineering, needs no approval
- **(B)** changes numbers slightly but not the design
- **(C)** changes the design or the measurement — needs the author's approval

---

## 1. Measurements this rests on

| | N₀ = 2,000 | N₀ = 10,000 |
|---|---|---|
| line-ends per step | 59,556 | 298,064 |
| ms per step (median of 3) | 1.99 | 20.19 |
| ns per line-end | 33.5 | 67.7 |
| ring buffers | 15.9 MB | 95.4 MB |
| Δt_bin | 96 steps | 99 steps |
| hours per Phase C run | 1.24 | 12.89 |

Machine: a 4-core laptop.

**The kernel is memory-latency-bound, not compute-bound.** Each line-end does two scattered accesses into the ring buffer — one read at its arrival junction, one write at its departure junction — and about five arithmetic operations. The per-line-end cost doubles from 33.5 ns to 67.7 ns between the two sizes purely because the buffer grows past the 12 MB L3. Every estimate below follows from that one fact.

## 2 (a). Is the §6 budget achievable?

**Phase A: yes, comfortably. Phase C: no, not as specified.**

| | core-hours | against the 150-hour budget |
|---|---|---|
| Phase A (pilot) | **14** | 9% of budget ✓ |
| Phase C, 10-value grid, N_max = 18,000 | **2,664** | **18× over** |
| Phase C, 25-value grid, N_max = 50,000 | **6,838** | **46× over** |

A *single* Phase C run at N₀ = 10,000 costs 12.9 hours. The budget of 150 core-hours buys **11 runs**. The smallest plausible Phase C needs 207.

Two further consequences of the same measurement:

- **N_max is not 50,000.** §6 sets N_max as the largest N₀ whose single run takes ≤ 24 hours. At measured speed that is **N₀ ≈ 18,600**. A single run at 50,000 would take about 65 hours.
- **Phase A is unaffected and can proceed** as soon as OQ-40, OQ-41 and OQ-42 are answered. It is the cheap part, and it is what tells us where the window is.

So §6's instruction applies: stop and propose reductions. §4 and §5 below are those proposals.

## 3 (b). The speed-ups already adopted or considered

### (1) Running the largest N₀ only near the window — **adopted, §6 C3**

C3 runs N_max on the G values inside the C1 window plus two grid steps either side, at most 9 values, rather than the full grid.

**Saving: large.** At grid 25 and N_max = 50,000, the full grid would be 75 runs at 64.5 h = 4,838 h; the restricted version is 27 runs = 1,785 h. **Saves ~3,050 core-hours, about 45% of Phase C.** At N_max = 18,000 it saves ~1,100 hours.

**Risk.** Criterion 4 asks whether the windows at all N₀ share at least one G value. C3 only *looks* within ±2 grid steps of the C1 window. If the window moves by more than two steps between N₀ = 10,000 and N_max, the result is "no window found at N_max", which reads as a failure of criterion 4 when it may only be a failure of sampling. The pilot will show how far the window moves between 2,000 and 10,000, which is the best available guide — worth checking that drift explicitly before fixing the ±2 rule.

**Class (C)**, already in the spec.

### (2) The pilot before the campaign — **adopted, §6 Phases A and B**

**Saving: enormous in expectation.** The pilot costs 14 core-hours. Without it the grid would have to be guessed; a wrongly placed grid wastes an entire Phase C, 2,700 hours or more, and under §1 rule 4 it cannot simply be re-run with a shifted grid. A 14-hour premium against a 2,700-hour loss.

It also concentrates the grid. A blind grid at step 0.1 over 0.5–6.0 would be 56 values, above the 25-value cap, forcing step 0.2 across a range that is mostly empty. The pilot lets all 25 values sit where the transition is.

**Risk — and this one is concrete.** The pilot runs at **N₀ = 2,000** but C1 runs at **N₀ = 10,000**. If the critical G drifts with system size — which is exactly what criterion 4 is testing for — a grid centred on the 2,000-point transition may not bracket the 10,000-point one. Two cheap mitigations worth considering, neither implemented: report the pilot's window position explicitly as a function of N₀ by adding a handful of N₀ = 10,000 pilot points near the transition (about 5 runs × 3.2 h ≈ 16 h), or widen the Phase B rule's margin beyond 0.25 either side.

**Class (C)**, already in the spec.

### (3) Looser timing: r_p = 0.4 d_nn and the 3-step dt rule — **adopted, §12**

**Saving from the loosening itself: 62.5% of all steps.** Doubling r_p doubles internal-piece lengths, so the 10th percentile doubles and dt doubles — halving the step count. Changing the dt rule from 4 steps to 3 multiplies dt by 4/3 — another 25% off. Together, steps fall to 0.375 of what r_p = 0.2 with the 4-step rule would have cost. Without the loosening, Δt_bin would be about **264 steps** instead of 96, and Phase C would cost roughly **2.7× more** than the figures above.

**But it did not achieve what §12 was aiming for.** The v1 triangle model was projected at ~70 steps per bin. The chord model measures **96–99**, about 40% worse, despite the loosening. The reason is structural: internal pieces are now gaps between contacts *along a chord*, and the core of three forces contacts between chord pairs regardless of their gap, so the short tail of that distribution is much heavier than the triangle model's inter-contact distances were. The spacing floor removes short *extras*, but core contacts bypass it — the same mechanism as OQ-42.

**Risk, and it has already materialised.** The 3-step rule means the 10th percentile of internal delays is only 3 steps, so the §4.10 rounding-error threshold was relaxed to 16.7% (= 0.5/3) to match. Measured on the reference geometry, **6.3% of tail pieces at N₀ = 2,000 and 6.0% at 10,000 exceed 16.7%, above the 5% limit, so the §4.10 warning fires.** The loosening has taken timing accuracy past the spec's own warning line. Whether that matters is a design judgement, but it should not pass unnoticed.

**Class (C)**, already in the spec.

### (4) Running independent runs in parallel across CPU cores — **measured**

I measured this rather than assuming it: one process at N₀ = 2,000 runs at 2.97 ms/step; **four concurrent processes run at 4.73 ms/step each.**

| | wall clock for 4 runs | CPU time for 4 runs |
|---|---|---|
| sequential | 11.88 units | 11.88 core-units |
| 4 in parallel | 4.73 units | 18.92 core-units |
| | **2.51× faster** | **1.59× worse** |

**This is the most important correction in the review. Parallelism does not help the §6 budget.** The budget is stated in *core-hours*, and running four processes at once *increases* total CPU time by 59% because they contend for memory bandwidth. What parallelism buys is wall clock: 2.5× on 4 physical cores, not 4×, because the kernel is bandwidth-bound rather than compute-bound. Using all 8 logical cores would be worse still per core.

So: 2,664 core-hours of Phase C is about **111 days** of single-process running, or about **44 days** of wall clock with 4 workers — at a cost of 4,230 core-hours rather than 2,664.

**This turns on what §6 means by "core-hours".** If it means CPU time, no form of parallelism helps and the budget must be met by doing less work. If it means wall-clock hours on the one machine, parallelism buys 2.5×. Raised as **OQ-43**.

**Class (A)** — independent runs are bit-identical whether run together or apart. **Saving: 2.5× wall clock, −59% on core-hours.**

### (5) Deferring GPU until speed is measured — **correct call; now measured**

Deferring was right: the decision needed this number, and the number is surprising in a useful way. The kernel is **latency-bound on scattered access to a large buffer**, with very little arithmetic. That is close to the ideal case for a GPU, which hides latency with thousands of resident threads instead of relying on caches, and has roughly an order of magnitude more memory bandwidth.

**Estimated saving: 10–30×** on the step kernel, which would put Phase C at roughly 90–270 core-hours — at or near the budget.

**Four risks, and they are not small:**

1. **This machine has no discrete GPU.** Its integrated graphics share system memory and so offers no bandwidth advantage. A GPU means buying hardware, and §12 records the budget as cost-free.
2. **float64.** §6 mandates float64 throughout. Consumer NVIDIA cards run fp64 at 1/32 to 1/64 of fp32 throughput. Because this kernel is memory-bound rather than FLOP-bound, that penalty may largely not bite — but "may" is doing real work in that sentence, and it would have to be measured on the actual card before committing.
3. **Bitwise reproducibility.** It is achievable here, because each junction sums at most four values in fixed index order and IEEE-754 double operations are well defined on GPU. But it must be *verified*, not assumed, and the §4.13 snapshot test would need to pass across both backends.
4. **A second kernel to maintain.** Two implementations that must agree bit for bit is a permanent cost.

**Class (C)** — new hardware and a second backend. **Class (A) only if** bitwise identity is demonstrated.

## 4 (c). Further ideas

### 4.1 Kernel-level, bit-identical — class (A)

These change no number anywhere. Percentages are of total step time and are estimates from the structure of the loop, not measurements.

| # | Idea | Est. saving |
|---|---|---|
| **A1** | **Specialise the junction loop by size.** Every junction has either 1 line-end (free end, 6N₀ of them) or 4 (contact, 6N₀). The inner loop currently runs with variable bounds, so it cannot be unrolled. Two fixed-size loops let the compiler unroll completely and keep everything in registers. Sum order is unchanged, so results are identical. | **15–30%** |
| **A2** | **Use int32 for every index array.** `line_start`, `head`, `line_delay`, `slot_arrive`, `slot_depart` are all int64 and all read every step. At N₀ = 10,000 they total ~15 MB — comparable to the 12 MB L3. Halving them to ~7.5 MB may let the hot index arrays stay resident while only the sample buffer goes to DRAM. Integers, so bit-identical. | **10–20%** |
| **A3** | **Keep one `line_pos` array instead of `line_start + head`.** Every line-end currently reads two int arrays and adds them. Maintaining the absolute position directly, with the wrap handled against a precomputed end offset, removes one random read per line-end in both phases. | **10%** |
| **A4** | **Precompute each junction's weight sum.** `Σ w` is rebuilt every step for every junction although the weights never change. Precomputing the sum (and keeping the division, so the arithmetic is unchanged) removes one add per line-end. Summing the same values in the same order gives the same result, so this stays bit-identical; folding the division in as a reciprocal would not, and is therefore excluded. | **5%** |
| **A5** | **Fold the per-point `u` into the junction pass.** Step 3 re-reads `p_j` for every contact of every point — about 60,000 gathers at N₀ = 10,000, on top of 300,000 line-ends. The junction pass already holds `p`; it could update a per-point running maximum directly. Needs care to keep tie-breaking identical, and conflicts with parallelising the junction pass unless per-thread maxima are combined in a fixed order. | **~10%** |
| **A6** | **Drop the `sigma` array.** It is written for every point every step but read only when that point fires. Compute the sign at the point of use. | **~3%** |
| **A7** | **Parallelise the junction pass with `prange`.** The two-phase structure was built for this (IC-2, IC-3) and it is bit-identical. Same caveat as (4) above: it cuts wall clock, not core-hours. | 2–2.5× wall clock, worse core-hours |

Compounding A1–A6 conservatively: **roughly 2× faster, with every recorded number unchanged.** That takes the 10-value-grid Phase C from 2,664 to about 1,330 core-hours — still **9× over budget**. Engineering alone cannot close this gap.

### 4.2 Structural, small numeric change — class (B)

| # | Idea | Est. saving | What changes |
|---|---|---|---|
| **B1** | **Collapse each tail piece and its free end into one reflecting stub.** A tail plus its free end is a pure out-and-back: 2n steps of delay with the attenuation applied twice. Replacing them with a single line of delay 2n removes **6N₀ of the 30N₀ line-ends (20%)** and **half of all junctions**. It also makes A1 unnecessary, because every remaining junction has exactly 4 lines. | **20–25%** | Only floating-point rounding: `a·(a_t·a_t)` differs from `(a·a_t)·a_t` in the last bit. Also interacts with OQ-42, since a zero-length tail becomes a zero-length stub |

### 4.3 Run-level — class (C), needs approval

These are where the budget actually is. Each changes what is measured, so each is the author's call, not mine.

| # | Idea | Est. saving | Risk |
|---|---|---|---|
| **C1** | **Shorten runs if m̂ converges fast enough.** §6 Phase A already asks for "how m̂'s confidence interval narrows with run length", so the data to decide this will exist before Phase C. If 5,000 bins give a CI tight enough to place m̂ inside or outside [0.95, 1.00), then 20,000 bins is 4× more than the criteria need. | **up to 75% of Phase C** | m̂'s CI narrows roughly as 1/√bins, but the autocorrelation time is longest exactly at m ≈ 1 — convergence is slowest precisely in the window. Must be decided from the pilot data, never assumed. Changes the pre-registered run length |
| **C2** | **Stop runs early in clearly silent or saturated regimes.** A run with no events for 2,000 bins is not going to start; one above 20% firing fraction for 2,000 bins is not going to stop. On a 25-value grid, perhaps half the values sit deep in one regime. Cutting those from 23,222 bins to ~3,000 saves ~87% on each. | **~40% of Phase C** | Early stopping is a stopping *rule*, and a stopping rule is part of the measurement. m̂ from a truncated series has a wider CI; criteria 2 and 3 would need restating in terms of the truncated runs. Changes the pre-registration |
| **C3** | **Run the `linear` control on a coarser grid.** Criterion 6 needs `linear` to *fail*, not to resolve a window precisely. Every second or third grid value would establish that as convincingly, provided "no contiguous window exists" can still be argued at that resolution. | **~25% of Phase C** | Weakens the argument that `linear` has no window anywhere, which is the whole point of the control |
| **C4** | **Lower N₀ for C1, C2 and C4 from 10,000 to 5,000.** Cost is linear in N₀, and these three legs are 86% of Phase C. | **~43% of Phase C** | Moves the primary result onto a smaller substrate. The finite-size series would become 2,000 / 5,000 / N_max, which is a narrower range for criterion 4 |
| **C5** | **Two seeds instead of three for C2 and C4.** | ~10% of Phase C | §7 evaluates every criterion per seed and needs all three to agree; two seeds make "seeds disagree → INCONCLUSIVE" much more likely to trigger |
| **C6** | **Run the undriven tail only below the window.** Criterion 2 is the only criterion that uses it. The tail is 1,000 of 23,222 bins. | ~4% of Phase C | Small, and it removes a useful saturation diagnostic from runs above the window |

### 4.4 Ideas considered and rejected

- **Recording less.** The per-bin energy scan costs 17.4 ms against 2,000 ms of stepping at N₀ = 10,000 — 0.9%. Not worth touching.
- **Faster geometry build.** The δ calibration is pure Python and takes 2.9 s at N₀ = 10,000, but §4.10 runs it once per N₀, not once per run. Irrelevant to the campaign.
- **Sharing the built substrate between C1 and C2.** They differ only in `r_poke`, so the substrate could be built once — but the build is 4 s against 12.9 h of stepping.
- **float32 buffers.** Would halve memory traffic and is probably worth 30–40% on a bandwidth-bound kernel. **Excluded: §6 mandates float64 throughout**, and it is not mine to change.

## 5. A combination that would fit

Not a recommendation — an existence proof that the budget is reachable, so that the choice is visible.

Starting from **2,664 core-hours** (10-value grid, N_max = 18,000):

| Step | Factor | Running total |
|---|---|---|
| Class (A) engineering, A1–A6 | ÷2.0 | 1,332 h |
| B1, collapse tails into stubs | ÷1.25 | 1,066 h |
| C1, 5,000 bins instead of 20,000 — *if the pilot justifies it* | ÷4.0 | 266 h |
| C4, N₀ = 5,000 for C1/C2/C4 | ÷1.75 | **152 h** |

That lands on the budget, but only by taking every one of the class (C) changes, each of which alters what §7 is measuring. **The honest summary is that the budget and the campaign as specified are incompatible, and something has to give: the budget, the run length, the substrate size, or the machine.** Class (A) engineering is worth doing regardless — it is free — but on its own it is not close.

## 6. What I would do first, if asked

In order of return per unit of risk:

1. **Run Phase A** (14 core-hours) once OQ-40/41/42 are answered. It is inside budget, it is required anyway, and it produces the m̂-convergence data that decides whether C1 is even available.
2. **Do the class (A) engineering** (A1–A6). Free, bit-identical, roughly 2×, and it makes every later decision cheaper.
3. **Then decide Phase C's scope** with the pilot data in hand, rather than now.

## 7. New question raised

**OQ-43** — does "core-hours" in §6 mean CPU time or wall-clock hours on the one machine? It decides whether parallelism counts as a saving (2.5× wall clock) or a cost (+59% CPU time), and it changes the budget verdict for every idea above. Recorded in `OPEN_QUESTIONS.md` §8a.
