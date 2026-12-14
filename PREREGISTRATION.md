# PREREGISTRATION.md — Project Sage, Stage 1

> # APPROVED by the author — 20 October 2026
>
> Signed off on 20 October 2026 (CLAUDE.md §15.5). The text is CLAUDE.md **v2** §5–§7 as amended by §13 (22 Sep), §14 (2 Oct), §14.1 (3 Oct), §14.2 (9 Oct), §14.3 (10 Oct), §15 and §15.1 (14 and 16 Oct), §15.2 (18 Oct) and §15.3 (19 Oct 2026), with the precedence for overlapping outcomes (OQ-72, §15.5) in §4. A later amendment wins over anything earlier.
>
> **In force and frozen** at the git hash below. The Phase C planning guard (IC-18) was released in the same commit. Any change from now on follows §9, and criteria are never edited once Phase C results exist. A plain-English summary is in `PREREGISTRATION_SUMMARY.md`.

Status: **APPROVED by the author, 20 October 2026**
Phase C seeds: **1, 2, 3** (§14 E5)
Run length: **20,000 bins after a 10% transient** (§14.2)
Undriven tail: **2,000 bins** in every Phase C run (§15.3 U3)
Final grid: **23 values** (§2.3; §15.3 U6)
Sizes: **N₀ = 5,000** (C1, C2, C4), **2,000** and **N_max = 10,000** (C3) (§13 D3c; §15.3 U4)
Frozen at git hash: **`e152be657d195cb0dfa9e0edae13ce3f768daa1c`** (the sign-off commit, 20 October 2026)
Approved by: **The author, 20 October 2026** (CLAUDE.md §15.5)

---

## 1. The question

Can the Sage substrate sustain activity near criticality — the boundary between activity dying out and the network sustaining itself — within a narrow, identifiable parameter window? (CLAUDE.md §2; the edge as defined by §15.2 T1.)

Criticality is necessary, not sufficient. A pass shows the substrate supports rich dynamics. It shows nothing about meaning, cognition or consciousness, and no output of this project may say otherwise.

## 2. What is fixed in advance

### 2.1 Substrate (CLAUDE.md v2 §4, as amended)

| Parameter | Value | Spec |
|---|---|---|
| Arena | solid ball, R = 1, no wraparound | §4.1 |
| Base wave speed | v₀ = 1 | §4.1 |
| Region centres | `input` (0, 0, +0.7); `output_L` (−0.35, 0, −0.7); `output_R` (+0.35, 0, −0.7); 6 interior centres drawn inside radius 0.6 with **fixed region seed 20260921**, identical in every run at every N₀ | §4.2 |
| Region stiffness | s = 1.0 everywhere except C4 | §4.2 |
| Topology | k_local = 3, m_near = 8, p_long = 0.05, random initiation order, undirected "connected", widening when candidates run out, long-target redraw limit 100 | §4.4 |
| Minimum threads per point | ≥ 3, abort if violated | §4.4 |
| Point interior | **chord model**: r_p = 0.4 × d_nn; chord offset uniform on a disk of radius 0.8 r_p perpendicular to the thread direction; **core of three** (whitelist A4); extra contacts only where chords pass within δ; spacing floor s_min = 0.1 r_p on extras | §4.5, §1a |
| Contacts at chord ends | **Never.** A contact is where threads touch along their length. Each chord's offset is drawn once, with no redraws. Every chord is trimmed by s_min at each end, and every contact — core or extra — is placed at the closest points between the *trimmed* segments. On a core chord, two core contacts closer than s_min are moved apart symmetrically about their midpoint to exactly s_min, then shifted together if needed to stay inside the trimmed segment; each chord is handled independently. Exactly parallel chords use the midpoint of the overlapping parameter range. **When a core chord's two core contacts sit at exactly the same position, a fair coin from the geometry RNG stream decides which takes the outer place (nearer the chord end); the other goes s_min inward.** How often the coin is used is reported for every geometry | **§14 E1, E2, §14.1** (replaces §13 D5) |
| Extra contacts | gap g between the trimmed segments; a contact if and only if g < δ; tested in increasing order of gap; "existing contact" = any contact already accepted on that chord, core or extra | **§13 D6, §14 E2** |
| Spanning-tail stiffness | a tail that spans the crossing uses the thread's stiffness (mean of its two endpoint regions) | **§14 E6** (was OQ-44) |
| Piece classes | internal = both ends contacts in the same point; thread = both ends contacts in different points; tail = any piece ending at a free end | **§13 D7** |
| δ | calibrated by bisection so mean contacts per point = mean threads per point within 2%, on the reference geometry, frozen per N₀ | §4.5, §4.10 |
| Junction rule | p_J = 2·Σ(w_i·a_i)/Σ(w_i); b_i = p_J − a_i; w_i = 1/√s_i. Contact = 4 lines; free end = 1 line | §4.7 |
| Threshold | **Per point (§15 D1, whitelist A3 amended):** each point's own θ_i, drawn once, uniform in [0.5, 1.5] × θ with θ = 1.0, from the geometry RNG stream as its last draw (after every chord and contact). Part of the layout: identical across G and both modes within a seed, fixed for the whole run, stored in snapshots and exports. `excitable` firing and `linear` events compare u with θ_i | §4.8, **§15 D1** |
| Injected amplitude | A = G × θ with the **nominal** θ = 1.0 at every point, full strength down every connected thread | §4.8, §15 D1 |
| Refractory period | τ_ref = 5 × median thread-piece delay | §4.8 |
| Loss | exp(−α·L) per piece, once on write, applied to injections too; α = 0.5 | §4.9 |
| Step order | the 10 steps of §4.15, in that order | §4.15 |
| Time step | dt is the **largest** value such that at least 98% of thread pieces and at least 75% of internal pieces have relative rounding error at most 16.7%, from the reference geometry (calibration seed 999), frozen per N₀ **in steps**. Kept only if it saves at least 1.2× against the old 3·dt rule; otherwise the old rule stands and the fact is reported | **§13 D4** |
| Rounding warnings | thread class if more than 2% exceed 16.7%; internal and tail classes if more than 25% exceed it | **§13 D4** |
| Bin width | Δt_bin = median **thread-class** delay in steps, frozen per N₀ | §4.12, **§13 D7** |
| Frozen per-N₀ constants | **N₀ = 10,000** (§15.3 U4; reference geometry, calibration seed 999, 19 Oct 2026): δ = 0.28125 r_p, dt = 2.43926e-03, bin = 28 steps, n_ref = 141 steps. Unchanged by §15 D1 (the thresholds do not enter the clock or δ). Re-derived on 3 Oct 2026 on the reference geometry (calibration seed 999) under §14 E1–E2. **N₀ = 2,000:** δ = 0.28125 r_p, dt = 4.25296 × 10⁻³, bin = 28 steps, n_ref = 141 steps. **N₀ = 5,000:** δ = 0.28125 r_p, dt = 3.02602 × 10⁻³, bin = 29 steps, n_ref = 144 steps. The values measured under §13 D5 are superseded | **§14 E4** |
| Precision | float64 throughout | §6 |

### 2.2 What came before (exploratory; none of it counts toward §3)

| Phase | When | What | What it decided |
|---|---|---|---|
| A — pilot | 9 Oct 2026 | N₀ = 2,000, seed 0, G 0.5–6.0 step 0.25, both modes, 5,000 bins + 1,000-bin tail; one threshold for every point | no clean transition (OQ-56); m̂ ≈ 1 on dead and saturated series (OQ-57) → §15 |
| fine scan | 10 Oct 2026 | N₀ = 2,000, G 1.775–1.975 step 0.025 | a graded onset, then a jump |
| A2 — second pilot | 15 Oct 2026 | per-point thresholds (§15 D1); N₀ = 2,000 coarse and fine, N₀ = 5,000 five values | the jump is gone; pacemaker points appear (OQ-68) → §15.1 |
| fine scan | 16 Oct 2026 | N₀ = 2,000 G 1.50–2.00 step 0.025; N₀ = 5,000 G 1.30–1.90 step 0.05 | the m_direct "window" sits in the self-sustaining phase (tail analysis, 18 Oct) → §15.2: the edge defined by the undriven tail |
| layout tests | 18–19 Oct 2026 | own-echo test and passive fade time, seed 0 and reference geometries | pacemakers are mostly groups whose formation depends on how firing starts (OQ-71) → §15.3 U1: all activity counts |

Reports: `reports/PILOT_A_REPORT.md`, `REPORT_2026-10-10.md`, `PILOT_A2_REPORT.md`, `FINESCAN_2026-10-16_REPORT.md`, `TAIL_DECAY_2026-10-18_REPORT.md`, `T_ITEMS_2026-10-19_REPORT.md`.

### 2.3 The final G grid (§15 D4 as restated by §15.2 T7; approved as "Grid B" by §15.3 U6)

```
final_grid = [1.00, 1.15, 1.30, 1.35,
              1.375, 1.3875, 1.40, 1.4125, 1.425, 1.4375, 1.45, 1.4625,
              1.475, 1.4875, 1.50, 1.5125, 1.525,
              1.55, 1.60, 1.65, 1.70, 1.80, 1.95]          # 23 values
derived from: the 16 Oct fine scan and Pilot A2 (seed 0), reports/T_ITEMS_2026-10-19_REPORT.md §7
approved by the author on: 19 Oct 2026 (§15.3 U6)
```

**Rule (§15.2 T7):** the grid spans from 0.25 below the highest G whose undriven tail dies to 0.25 above the lowest G whose tail holds or that is saturated; across the die → slow-fade → hold change the step is small enough that at least 2 grid values are expected in the slow-fade band; coarser elsewhere; at most 25 values. **Grid B** puts 0.0125 steps across N₀ = 5,000's change (1.375–1.525), where the band may be narrower than 0.05; coarser steps cover N₀ = 2,000's change (1.5–1.65); the low end 1.00 leaves room for N_max, where the edge is expected lower. The grid is also in `configs/baseline.toml` (`run.final_grid`).

### 2.4 Phase C — campaign

**Seeds (§14 E5).** Geometry seeds **1, 2, 3**, at every N₀ and in every leg; **never replaced** (a seed that fails to build is a bug to fix). Poke seed = geometry seed + 1,000,003; surrogate seed + 2,000,003; C4 stiffness seed + 3,000,017; power-check seed + 4,000,037 (IC-9, IC-13). Within a seed the geometry and the poke schedule are identical across all G and both modes.

**Every run:** 20,000 bins after the 10% transient (22,222 driven bins), then the pokes stop and a **2,000-bin undriven tail** runs (§15.3 U3). Precision float64. Snapshot at least every 30 minutes; bitwise resume (§13 D1).

| Leg | Definition | Modes |
|---|---|---|
| **C1 Primary** | N₀ = 5,000, r_poke = 20, **every grid G** | excitable directly; `linear` by exact scaling at every grid G (§14 F1) |
| **C3 Finite size, N₀ = 2,000** | every grid G, r_poke = 20 | excitable |
| **C2 Slow drive** | N₀ = 5,000, r_poke = 0.5. **Band (§15.3 U4):** the union over seeds of the C1 windows ± 2 grid steps, clipped to the grid; then, on C2's own results, extend 2 grid steps at a time on whichever side is not yet bracketed (lowest band G dies, highest holds or is saturated), until bracketed or the grid ends. **If no seed has a C1 window** (criterion 1 fails; Stage 1 FAILS): the 5 grid G nearest the seed-mean midpoint between each seed's highest G that dies and its lowest G above that which holds or is saturated, leaving out any G at which a seed is saturated, as diagnostics only, no extension (§14 F2, §15.1 N3, P4, §15.3 U5). No early stopping | excitable on the band; `linear` by scaling at every grid G |
| **C3 Finite size, N_max = 10,000** | r_poke = 20. **Band (§15.3 U4):** as C2's — C1 windows ± 2 grid steps, then 2-step extensions on the N_max runs' own results until bracketed or the grid ends. Not run if no seed has a C1 window | excitable |
| **C4 Heterogeneity** | N₀ = 5,000, interior-region stiffness uniform in [0.5, 2.0] once per seed (input and output regions stay 1.0), r_poke = 20. **Band (§14 F3 as restated by §15.1 N2, §15.2 T7):** C1 windows ± 2 grid steps, then 2-step extensions on C4's own results until bracketed or the grid ends. Not run if no seed has a C1 window. **Not a pass/fail criterion** | excitable |

**Order (§14 F4).** All C1 runs — every seed, every G, tails included — finish before any C2, C4 or N_max run is planned. C3 at N₀ = 2,000 may run at any time. The run order is in §8.

**Early stopping (§13 D3b as restated by §15.2 T6), C1 and C4 only.** At each checkpoint after the transient plus 2,000 bins, driving stops **only** if the run is saturated (mean firing fraction over the last 2,000 bins above 0.8 × the ceiling) or if the m_direct confidence interval lies entirely below 0.5. A stopped run still runs its full 2,000-bin tail and is classified like any run; it is flagged.

**The `linear` control by exact scaling (§14 F1, §14.1 OQ-50, §15 D1).** A `linear`-mode poke is an event: never blocked, always injects A (σ = +1), always recorded as poked, sets the event-rest counter. One `linear` simulation at G = 1 per (seed, N₀, r_poke) gives every grid G exactly: a threshold event at G is an upward crossing of θ_i / G by the G = 1 activation, with a separate event-rest counter per G per point. Validated against direct runs (F1(c), F1(d)).

**Frozen per-N₀ constants (§4.10)** come from each size's reference geometry (calibration seed 999) and are reused unchanged by every run at that size, the heterogeneity leg included: dt, bin, n_ref, δ (§2.1) and the passive fade time (§2.5).

### 2.5 Measurement — what decides, and what is reported

**The undriven tail decides (§15.2 T1; §15.3 U1, U2).** All of Sage's activity counts — pacemaker groups included; nothing is removed after a run.

- **Network-quiet:** a stretch of 10 consecutive tail bins in which at most **1% of N₀** distinct points fire (20 / 50 / 100 points at N₀ = 2,000 / 5,000 / 10,000). *(§15.1 P2.)*
- **Passive fade time T_fade** — the time the passive substrate needs to forget one firing: one point fires once, every point passive, followed until the stored energy falls below **1%** of its value just after the strike (the §5.4 convention); the median over **64** points drawn with seed 20261018 (IC-16), rounded up to whole bins; measured on the **reference geometry** of each N₀ and frozen. **T_fade = 40 bins (N₀ = 2,000; sample 39–41), 53 bins (5,000; 52–56), 68 bins (10,000; 65–69)**, measured 19 October 2026. *Principle: activity that is quiet by the time the medium has forgotten one firing added no memory of its own.*
- **dies:** the first network-quiet stretch begins at most T_fade bins after the pokes stop. **holds:** no network-quiet stretch anywhere in the 2,000-bin tail. **slow fade:** a network-quiet stretch begins later than T_fade, within the tail. *(§15.3 U2.)*
- **Saturated:** mean firing fraction over the driven bins after the transient above **0.8 × the ceiling** bin_steps / (n_ref + 1) — 0.8 × 19.72% (N₀ = 2,000 and 10,000), 0.8 × 20.0% (5,000). *(§15 D3.)*
- **Window (criterion 1):** the slow-fade grid G that are not saturated, forming one contiguous range. **Centre:** the midpoint of its lowest and highest G. **Narrowness — reported for every seed and size, never a criterion:** the number of window values; the width (highest − lowest window G + one grid step); the bracket (lowest G above the window − highest G below it); both relative to the centre.
- **Limit of the tail test.** A slow fade whose quiet stretch would begin after the tail ends reads "holds", so a finite tail can place the measured edge slightly low; the 2,000-bin tail is 3× the slowest fade seen in the pilots (633 bins).

**Reported, never used by a criterion:**
- **m_direct = 1 − poked fires / all events** over the driven bins after the transient, with its block-jackknife interval (10 blocks, t(0.975, 9); §15.1 N1; accepted for 20,000-bin runs, §15.1 P4). Used only for early stopping (§2.4).
- **m̂** (MR estimator) with its interval ("nominal 95% interval; measured coverage about 93% (E7 re-run)"), its validity check (fitted amplitude more than 2 standard errors above zero; §15 D2) and the flag when |m_direct − m̂| > 0.05.
- **Observed pacemakers (§15.3 U1), descriptive only:** points firing at least **0.1 times per tail bin** (200 firings in the 2,000-bin tail); their number, thresholds, share of driven-phase events, and m_direct without their events.
- Firing persistence and energy persistence (§5.4); the per-class rounding shares (OQ-54, OQ-59); avalanche durations (§5.2); the layout own-echo test (§15.2 T2), as a diagnostic outside Phase C.
- Stored energy is computed on the collapsed stub representation (§13 D2).

**Avalanches (C2; criterion 5).** An avalanche starts at a bin with ≥ 1 event and ends at the first empty bin; size = events, duration = bins. ML power-law fits (`powerlaw`), compared with exponential and lognormal by the normalised log-likelihood ratio; α reported positive; decades = log₁₀(x_max / x_min) of the fitted range. **Pass test for one run (§14 F5):** power law favoured over exponential (R > 0, p < 0.05); lognormal **not** significantly favoured over power law; fitted range ≥ 2 decades. **This test cannot tell a power law from a lognormal**, and every write-up says so. **Power check:** 100 semi-parametric synthetic samples per run (below x_min resampled from the run, above x_min an exact discrete power law with the fitted α, same count) through the same pipeline; power = share passing; **power < 0.80 → UNDERPOWERED**; computed for every slow-drive run (IC-15). **Surrogates (§5.3):** each point's event train circularly shifted by its own offset, 20 per run (IC-10).

Cortex references (size α ≈ 1.5, duration α ≈ 2.0) are references, not targets.

## 3. Pre-declared outcome

Each criterion is evaluated **separately for each of the 3 seeds**, from the tail classes of §2.5. A criterion holds only if it holds for **all 3 seeds**; **seeds disagreeing → INCONCLUSIVE**. m_direct, m̂ and every interval are reported, never used.

Stage 1 **passes** only if all of the following hold in `excitable` mode:

1. **Window (§15.2 T1, §15.3 U2).** At N₀ = 5,000 (C1), the grid G whose undriven tail **fades slowly** and that are not saturated form **one contiguous range of at least one value**.
2. **Below (§15.3 U2).** At every grid G below the window the tail **dies**, and the **lowest grid G (1.00) dies**.
3. **Above (§15.3 U2).** At every grid G above the window the tail **holds**, or the run is **saturated**.
4. **Size (§15.2 T4).** A window (criterion 1's definition) exists at **N₀ = 2,000** (C3), **5,000** (C1) and **N_max = 10,000** (C3), and the window centre's shift per doubling of N₀ is smaller in magnitude between 5,000 and 10,000 than between 2,000 and 5,000: |c(10,000) − c(5,000)| / 1 < |c(5,000) − c(2,000)| / log₂(2.5).
5. **Avalanches (C2; §14 F5).** The pass test (§2.5) holds at every G inside the window; it does not hold at the grid values immediately below and above the window; and at most 1 of the 20 surrogates per window run passes it. **If any run needed for criterion 5 — a window run or either neighbour — is UNDERPOWERED, criterion 5 is UNDERPOWERED and Stage 1 cannot PASS (at best INCONCLUSIVE).**
6. **Control (§14 F6).** `linear` mode must not satisfy criteria 1, 2, 3 and 5 together (C1 and C2 `linear` results). If it does, the result is **INVALID**. If `linear` satisfies 1–3 and its criterion 5 is UNDERPOWERED, the control cannot be confirmed to fail and Stage 1 is **INCONCLUSIVE**.

**Anything else is FAIL or INCONCLUSIVE and is reported as such.**

## 4. Decision table

| Outcome | Verdict |
|---|---|
| Criteria 1–6 all hold, for all 3 seeds, none UNDERPOWERED | **PASS** |
| Any criterion definitively violated, the same way for all 3 seeds | **FAIL** |
| Seeds disagree on any criterion | **INCONCLUSIVE** |
| A criterion cannot be evaluated (runs incomplete, fit impossible, range too short to test) | **INCONCLUSIVE** |
| A run needed for criterion 5 is UNDERPOWERED | criterion 5 UNDERPOWERED → at best **INCONCLUSIVE** |
| `linear` satisfies 1, 2, 3 and 5 together | **INVALID** — the measurement is broken |
| `linear` satisfies 1–3 and its criterion 5 is UNDERPOWERED | **INCONCLUSIVE** |
| An early-stopped run lands inside the window | **INCONCLUSIVE** for that G; repeated without early stopping (the stopping rule fires only when saturated or m_direct ≪ 0.5, so this should not happen) |

**Where several rows apply at once (OQ-72; answered by the author on 20 October 2026, CLAUDE.md §15.5).** The verdicts rank **INVALID, then FAIL, then INCONCLUSIVE, then PASS**:
- **(a)** A criterion violated the same way for all 3 seeds outranks any criterion whose seeds disagree, that is UNDERPOWERED, or that cannot be evaluated → **FAIL**.
- **(b)** `linear` satisfying 1, 2, 3 and 5 for all 3 seeds outranks a FAIL → **INVALID**.
- **(c)** `linear` satisfying 1, 2, 3 and 5 for one or two seeds only means the seeds disagree on criterion 6 → **INCONCLUSIVE** (or FAIL, if (a) applies). INVALID only if all three seeds.
- **(d)** At N_max, where only a band of the grid is run (§2.4), the window is criterion 1's definition applied to the band's G values. The band must be contiguous on the grid and bracketed (its lowest G dies; its highest holds or is saturated); otherwise criterion 4 cannot be evaluated.

## 5. What a pass does not license

No report, comment, commit message or figure caption may describe the system as working, alive, cognitive, conscious, meaningful, learning or intelligent. The permitted vocabulary is the criteria's: tail classes, window of G, firing fraction, branching-ratio diagnostics, avalanche statistics.

## 6. Reproducibility

Every run writes its own folder: resolved config, seeds, git hash, package versions, the frozen per-N₀ constants and passive fade time, structural report (§4.4, §14 E9), rounding report, all recorded series and the streamed event log. **Reportable runs refuse to start without a commit and a clean tree, and a queued run refuses to start if the code has moved since it was planned** (§1 rule 6). Development runs are marked non-reportable.

## 7. Negative results

A negative result is a valid result (§1 rule 5) and is reported with the same completeness as a pass. **The pilots, on seed 0, do not show a window under these criteria:** at N₀ = 2,000 the slow-fade values are not contiguous (1.475, then 1.525–1.575, with 1.5 holding), and at N₀ = 5,000 the tail goes from dying (1.40) to holding (1.45) with no slow-fade value on the 0.05 scan (`reports/T_ITEMS_2026-10-19_REPORT.md`, `reports/PREREG_FINAL_DRAFT_2026-10-19_REPORT.md`). Phase C uses other seeds and the finer grid; no number was changed on account of this.

## 8. Budget and run order

**Budget (§13 D1):** 150 wall-clock hours on this laptop, at most min(3, physical cores − 1) = 3 runs in parallel. **Estimate (19 Oct 2026; speeds measured 15–16 and 19 Oct, N₀ = 10,000 at about 325 ms per bin with 3 workers): about 58–69 hours on a quiet machine.** Runs about 57 h (C1 22.5, C3 at 2,000 5.1, N_max 15.3, C2 7.6, C4 6.5, assuming a window of 3 grid values); widening rounds up to about +8 h; finalisation about 1–3 h. Early stopping not credited. A second heavy job on the laptop roughly doubles these times. Details: `reports/SIGNOFF_PREP_2026-10-19_REPORT.md`.

**Run order:**
1. Sign-off commit: this document marked APPROVED with date and hash; the Phase C guard released (IC-18). **Done 20 October 2026.**
2. `plan --phase C1`, `plan --phase C3`, `start` — C1 (69 excitable runs + 3 scaled linear) and C3 at N₀ = 2,000 (69 runs). The supervisor first freezes the N₀ = 5,000 and 2,000 constants and passive fade times.
3. When every C1 run is done: `plan --phase C2`, `plan --phase C4`, `plan --phase C3MAX`, `start` (initial bands). The supervisor freezes N₀ = 10,000's constants first.
4. When those are done: plan the same three phases again; each adds its next extension round only where a side is not yet bracketed. Repeat until planning adds nothing.
5. Evaluate criteria 1–6 per seed and write the result.

## 9. Amendment rule

After sign-off this document is frozen. Any change needs a dated entry in §10, the reason, the git hash before and after, and the author's explicit approval. Criteria are never edited once Phase C results exist; if a change is unavoidable afterwards, the affected runs are reported as exploratory and re-run under the amended pre-registration.

## 10. Amendment log

Every amendment, with its reason. The criteria's history in brief: v2 judged the window by m̂ (MR estimator); §15 D2–D3 (14 Oct) replaced m̂ by m_direct after m̂ read about 1 on dead and saturated series; §15.2 T1 (18 Oct) replaced m_direct by the undriven tail after m_direct turned out to read just under 1 in the self-sustaining phase; §15.3 U1–U2 (19 Oct) fixed the tail test to count all activity.

| Date | Change | Reason | Approved |
|---|---|---|---|
| 21 Sep 2026 | Rewritten against CLAUDE.md v2: Phase A/B/C structure, per-seed criteria, strict window upper bound, undriven tail, chord model parameters | v2 replaced v1; the answers of 21 Sep 2026 | Not yet — still DRAFT |
| 22 Sep 2026 | §13 amendments folded in: wall-clock budget and 3-way parallelism (D1); run length fixed in Phase B and early stopping in C1/C4 (D3a, D3b); C1/C2/C4 at N₀ = 5,000 (D3c); `linear` on every second grid value (D3d); new dt rule and warning thresholds (D4); contacts never at chord ends (D5); extra-contact order (D6); piece classes and Δt_bin (D7) | CLAUDE.md §13, 22 Sep 2026 | Not yet — still DRAFT |
| 2 Oct 2026 | §14 amendments folded in: core of three and extra contacts on trimmed chords, no redraws (E1, E2); Phase C seeds 1, 2, 3 (E5); provisional readings accepted or replaced (E6); 1,000-bin undriven tail on every pilot run (E8); `linear` control by exact scaling at every grid G, pokes never blocked in `linear` mode (F1, replaces D3d); C2 and C4 only near the window (F2, F3); all of C1 before any C2 or C4 (F4); criterion 5 rewritten with a power check (F5); criterion 6 rewritten (F6). §8 tidied: core-hours paragraph removed, wall-clock budget stated, Phase A line updated (E10) | CLAUDE.md §14, 2 Oct 2026 | Not yet — still DRAFT |
| 3 Oct 2026 | §14.1 answers folded in: the coin for coinciding core contacts (OQ-49); a `linear`-mode poke is always an event and sets the event-rest counter (OQ-50); one lag limit for both m̂ fits and a t-based interval half-width, and 20,000 bins if no candidate run length meets the 0.01 target (OQ-51); criterion 4 reads "5,000 from C1" (OQ-52). Frozen per-N₀ constants re-derived under §14 E1–E2 (E4) | CLAUDE.md §14.1, 3 Oct 2026 | Not yet — still DRAFT |
| 9 Oct 2026 | §14.2 answers folded in: the Phase C run length is fixed at 20,000 bins after the transient, replacing §13 D3a, and the pilot no longer selects it (OQ-55); the §14.1 interval rule is accepted as it is, is used only for D3b early stopping and reporting, and every report states its measured coverage (OQ-55); the tail-class rounding warning is accepted as a warning and its share is reported in every run's summary (OQ-54) | CLAUDE.md §14.2, 9 Oct 2026 | Not yet — still DRAFT |
| 14 Oct 2026 | §15 and §15.1 folded in: per-point thresholds θ_i ~ U[0.5, 1.5] × θ, strike A = G × θ nominal (D1, whitelist A3 amended); **m_direct** is the primary measure, with a provisional block-jackknife interval, and m̂ is reported with its validity check and a disagreement flag (D2, N1); saturated = above 0.8 × the real ceiling, and criteria 1–3 rewritten in m_direct (D3, closes OQ-58); the Phase B grid rule replaced (D4); Phase A2 pilot declared (D5, OQ-61 to OQ-63); C4 extends on its own m_direct (D6, N2); F2 fallback (N3) and early stopping (N4) restated in m_direct | CLAUDE.md §15, §15.1, 14 Oct 2026 | Not yet — still DRAFT |
| 16 Oct 2026 | §15.1 P1–P5 folded in: pacemaker points accepted as emergent physics and reported in every run (P1, P3); network-quiet stretch (10 bins, at most 1% of N₀ distinct points) defines criterion 2's tail test and "self-sustaining" in criterion 3, D4, D5 and N2 (P2); OQ-66 (drop a G if any seed is saturated) and OQ-67 (interval accepted for 20,000-bin runs) answered (P4); exploratory fine scan declared (P5) | CLAUDE.md §15.1, 16 Oct 2026 | Not yet — still DRAFT |
| 18–19 Oct 2026 | §15.2 T1–T7 folded in (draft): the window is defined by the undriven tail — the slow-fade band between "dies" and "holds", counted without the layout's lone pacemakers (T1, T2); criteria 1–3 redrafted from the tail classes, every number from a stated principle (T3); **criterion 4 rewritten (T4). Old wording: "At every N₀ in C3 (and 5,000 from C1) a window exists, and all windows share at least one G value." Reason: the edge moves with size (the fine scan of 16 October put it about 0.2 lower in G at N₀ = 5,000 than at 2,000), so a shared G tests the grid step more than the substrate; the new test asks that the drift per doubling of N₀ shrinks**; early stopping only on saturation or an m_direct interval entirely below 0.5 (T6); D4, F2, F3, N2, N3 restated in tail classes (T7) | CLAUDE.md §15.2, 18 Oct 2026 | Not yet — still DRAFT |
| 19 Oct 2026 | §15.3 U1–U7 folded in; this document completed as a FINAL DRAFT. **All activity counts** in the tail test; the T2 layout test leaves the criteria and Phase C; observed pacemakers become a descriptive rate, at least 0.1 firings per tail bin (U1). Criteria 1–3 final with the declared numbers; T_fade frozen per N₀ on the reference geometry: 40 / 53 / 68 bins (U2). **Tail 2,000 bins** (U3). **N_max = 10,000**; the N_max leg and the C2 band start from the C1 windows ± 2 steps and extend 2 steps at a time until bracketed (U4). F2 fallback confirmed (U5). **Final grid = Grid B, 23 values** (U6). Planning guard until sign-off (IC-18) | U1: pacemakers near the edge are mostly groups whose formation depends on how firing starts, so no test made before a run can identify them (OQ-71); counting everything keeps the criteria free of after-the-fact removal. U3: the slowest fade seen took 633 of 1,000 tail bins. U4: N_max must be clearly above 5,000 for criterion 4, and 10,000 keeps Phase C within the budget. **Criterion 4's old wording ("At every N₀ in C3 (and 5,000 from C1) a window exists, and all windows share at least one G value") was replaced on 18 Oct (§15.2 T4) because the edge moves with size** | The author, 19 Oct 2026 (decisions); sign-off of the whole document pending |
| 20 Oct 2026 | **Signed off.** OQ-72 answered: the precedence for overlapping outcomes written into §4 — the evaluator's readings (a)–(d), unchanged. Banner and status marked APPROVED with the date; the Phase C planning guard (IC-18) released in the same commit. No criterion, number or rule changed. The frozen hash is the sign-off commit's; a commit cannot record its own hash, so the commit after it writes the hash into the "Frozen at git hash" line and changes nothing else | OQ-72 (raised 19 Oct while building the evaluator): the decision table did not say which row wins when several apply | **The author, 20 Oct 2026** (CLAUDE.md §15.5) |
