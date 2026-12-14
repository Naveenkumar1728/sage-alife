# OPEN_QUESTIONS.md — Project Sage, Stage 1

Raised by Claude Code (implementation) per CLAUDE.md §0. Every item is a place where the spec is ambiguous, silent, or internally inconsistent, and where **I am not permitted to pick a plausible option and carry on.**

Created 21 September 2026, from a full read of CLAUDE.md, before any simulation code was written.

**How to read this file**

- **BLOCKING** — I cannot write the named module until this is answered.
- **MEDIUM** — I can build the module, but the answer changes behaviour or reported numbers.
- **LOW** — reporting, tolerance or convention; answer before results are written up.

Where I list options, that is to make the decision cheap for you, not a vote. Nothing here is decided.
§9 lists implementation choices I intend to make myself, so you can see and veto them.

**Status: OQ-1 to OQ-39 were all answered by the author on 21 September 2026.** The answers are in `ANSWERS_OQ_2026-09-21.md` and are incorporated into CLAUDE.md v2. Every one is recorded in §10 below with its resulting spec change. OQ-8, OQ-9 and OQ-10 are **superseded** by the chord model rather than answered point by point.

The question texts in §1–§8 are kept as written, unedited, so the record of what was unclear survives. **They are history, not live questions** — where a question text disagrees with CLAUDE.md v2, v2 wins.

**OQ-40 to OQ-43 were answered on 22 September 2026** by CLAUDE.md §13 (D5, D6, D7, D1). Recorded in §10.10.

**OQ-44, OQ-45 and OQ-47 were answered on 2 October 2026** by CLAUDE.md §14 (E6, E1–E2, F5–F6). Recorded in §10.12, with every other §14 decision.

**OQ-49 to OQ-53 were answered on 3 October 2026** by CLAUDE.md §14.1. Recorded in §10.13.

**OQ-54 and OQ-55 were answered on 9 October 2026** by CLAUDE.md §14.2. Recorded in §10.14. With OQ-55, the m̂ interval rule is accepted as it is, which also closes OQ-46.

**OQ-59 was answered on 10 October 2026** by CLAUDE.md §14.3. Recorded in §10.15.

**OQ-56, OQ-57, OQ-58 and OQ-60 were answered on 14 October 2026** by CLAUDE.md §15 (D1, D2, D3, D6); OQ-61 to OQ-63 the same day in chat (§15), and OQ-64 and OQ-65 by §15.1 (N1 to N4). Recorded in §10.16.

**OQ-66, OQ-67 and OQ-68 were answered on 16 October 2026** (CLAUDE.md §15.1 P1–P4). Recorded in §10.17.

**OQ-69 and OQ-70 were superseded on 18 October 2026** by CLAUDE.md §15.2 (the window redefined by undriven-tail behaviour). Recorded in §10.18.

**OQ-71 and OQ-48 were answered on 19 October 2026** by CLAUDE.md §15.3 (U1, U4). Recorded in §10.19.

**OQ-72 was answered on 20 October 2026** by CLAUDE.md §15.5: readings (a)–(d) confirmed exactly as the evaluator applies them. Recorded in §10.21. The pre-registration was signed off the same day.

**22 October 2026:** the round-2 planner gap (a split slow-fade set) was settled by the design session, CLAUDE.md §15.6; not a rule change. Recorded in §10.22.

**OQ-73 was answered on 26 October 2026** by CLAUDE.md §15.7: option (A), the frozen rule as written. Recorded in §10.23.

**28 October 2026 — Stage 2 begins** (branch `stage2`; spec in `STAGE2_SPEC.md`). The author's Stage 2 decisions of that day are recorded in §10.24. Stage 2a raised OQ-74 to OQ-79 (§8b).

**28 October 2026 (second message):** OQ-74 to OQ-77 answered as recommended; OQ-78 not approved; OQ-79 read by the design session, with a real-speed test asked for first. Recorded in §10.25.

**28–29 October 2026 (third message):** candidate mechanisms B1 and B2 built as dev-only switches; recorded in §10.26. They raised OQ-80 to OQ-84.

**29 October 2026:** OQ-80 to OQ-84 answered (§10.27). Standing rules changed: overnight runs allowed; every decision raised comes with 2–3 suggestions, each with a one-line reason.

**29 October 2026 (Part 1 read):** `reports/STAGE2A_B1B2_PART1_2026-10-29.md`; raised OQ-85 to OQ-87.

**29 October 2026 (after Part 1):** OQ-85 to OQ-87 answered (§10.28); tonight's work built (`STAGE2_SPEC.md` §9).

**29 October 2026 (after Part 3):** OQ-88 to OQ-90 raised (§8b), then answered (§10.29); the 30 Oct night built (`STAGE2_SPEC.md` §10).

**30 October 2026 (after the night):** OQ-91 to OQ-93 raised (§8b); report `reports/STAGE2A_B2_NIGHT_2026-10-30.md`. OQ-91 and OQ-93 answered the same day (§10.30); OQ-92's work built for the second night (`STAGE2_SPEC.md` §11), run the same evening; OQ-94 to OQ-96 raised (report `reports/STAGE2A_RESPONSE_2026-10-30.md`), then answered (§10.31); the 2 Nov night built (`STAGE2_SPEC.md` §12), with the rule book draft rewritten (`STAGE2A_RULEBOOK_DRAFT.md`).

**4 November 2026 (after the 2 Nov night):** OQ-97 and OQ-98 raised (§8b); report `reports/STAGE2A_NIGHT_2026-11-02.md`.

**4 November 2026 (the design session's review request):** OQ-97 and OQ-98 answered (§10.32); the luck-fail review `reports/STAGE2A_RULEBOOK_REVIEW_2026-11-04.md`; OQ-99 to OQ-101 raised (§8b).

**4 November 2026 (second message, with an addendum):** OQ-99, OQ-100 and OQ-101 answered (§10.33); the evenness parts of the rule book on hold; the collapse and density report `reports/STAGE2A_COLLAPSE_2026-11-04.md`; OQ-102 to OQ-105 raised (§8b).

**5 November 2026:** OQ-102 to OQ-105 answered (§10.34); the hold-rate dev runs built (`scripts/stage2a_holdrate_2026_11_05.py`, the author starts them); OQ-106 raised (§8b).

**5 November 2026 (later):** OQ-106 answered (§10.35).

**5 November 2026 (hold-rate run read):** report `reports/STAGE2A_HOLDRATE_2026-11-05.md`; OQ-107 raised (§8b).

**5 November 2026 (evening):** OQ-107 answered (§10.36); the 200-tail screen built (`scripts/stage2a_holdscreen_2026_11_05.py`, the author starts it); B1 as built dropped; the 22-bin death explained.

**6 November 2026 (200-tail screen read):** report `reports/STAGE2A_HOLDSCREEN_2026-11-06.md`; OQ-108 raised (§8b).

**6 November 2026 (decisions):** OQ-108 answered (§10.37): target 0.45 in the rule book draft (not locked); the combined night script built (`scripts/stage2a_night_2026_11_06.py`, the author starts it).

**6 November 2026 (night run read):** report `reports/STAGE2A_NIGHT_2026-11-06.md`; OQ-109 raised (§8b).

**6 November 2026 (OQ-109 answered):** option 1 (§10.38); the proof run built (`scripts/stage2a_proof98_2026_11_06.py`, the author starts it).

**6 November 2026 (proof run read):** report `reports/STAGE2A_PROOF98_2026-11-06.md`: 98% proven by the declared rule; OQ-110 raised (§8b): the lock's open choices and its cost.

**7 November 2026 (decisions):** OQ-110 partly answered (§10.39): B2 joins the whitelist with A6. The other choices and the plan options: `reports/STAGE2A_PLAN_OPTIONS_2026-11-07.md`. The 10,000-point speed measured.

**7 November 2026 (second message and chat):** OQ-78, OQ-79 and OQ-110 answered (§10.40); settling 2 τ_θ; the start check built (`scripts/stage2a_startcheck_2026_11_07.py`, the author starts it). The lock waits for its result.

**7 November 2026 (start check read):** report `reports/STAGE2A_STARTCHECK_2026-11-07.md`; OQ-111 raised (§8b).

**7 November 2026 (OQ-111 answered):** option 1 (§10.41); OQ-112 raised (§8b): 3 or 3.5 τ_θ at 2,000 points.

**7 November 2026 (OQ-112 answered; the lock):** 3.5 τ_θ (§10.42). `STAGE2A_RULEBOOK.md` LOCKED; A6 and B2 on the whitelist; guards released to the locked numbers.

**Live questions:** Stage 1 (§8a): none. Stage 2a (§8b): none open; the rule book is LOCKED (`STAGE2A_RULEBOOK.md`, 7 Nov 2026).

**Status summary:** 112 raised — 112 answered or superseded, 0 open.

---

## 1. Geometry and topology (§4.2–4.4)

### OQ-1 — Thread initiation when the near-neighbour pool is exhausted — BLOCKING (`geometry.py`)

**Spec:** "Each point initiates `k_local = 3` threads to distinct points chosen uniformly among its `m_near = 8` nearest neighbours, **skipping points it is already connected to**." Also "minimum [degree] must be ≥ 3 — fail loudly if not."

**Problem:** If enough of a point's 8 nearest neighbours already connect to it (because they initiated first), fewer than 3 candidates may remain. The spec does not say what happens. It is also possible in principle for zero candidates to remain.

**Why it matters:** It decides whether the "degree ≥ 3" guarantee is structural or merely usually true, and it changes the degree distribution — which in turn changes junction fan-out, internal-string count, memory and the branching behaviour the whole study measures.

**Options:** (a) initiate fewer threads and let the degree-≥3 check fail the run; (b) widen the candidate set beyond m_near for that point until 3 are found; (c) substitute a long-range target; (d) leave the slot empty and rely on inbound threads to reach degree 3.

**What I need:** which rule, and whether it is applied silently or reported per run.

### OQ-2 — Processing order, and what "already connected" means — BLOCKING (`geometry.py`)

**Spec:** silent on the order in which points initiate their threads, and on whether "points it is already connected to" counts threads *received* from earlier points as well as threads it initiated.

**Why it matters:** These two choices change the degree distribution materially. If inbound threads count, early-indexed points behave differently from late-indexed ones and the degree distribution becomes order-dependent. If they do not, reciprocal pairs A→B and B→A would be duplicate strings, which §4.4 forbids — so some rule must exist.

**Options:** (a) index order, inbound counts; (b) random permutation, inbound counts; (c) all points choose simultaneously from the pre-existing graph, then duplicates are merged.

**What I need:** the order, and an explicit statement that "already connected" is undirected (I read §4.4's "no duplicate strings" as implying it is, but I will not assume it).

### OQ-3 — Long-range target selection and rejection — BLOCKING (`geometry.py`)

**Spec:** "with probability `p_long = 0.05`, instead connected to a uniformly random point anywhere in the ball."

**Problem:** three gaps. (i) "a uniformly random point" — uniformly among the existing N₀ seed points, or a uniformly random *location* in the ball with the thread going to the nearest seed point? (ii) What if the drawn target is the initiating point itself, or is already connected to it? (iii) May a long-range draw land on one of the point's own m_near neighbours — in which case it is a "long" thread by provenance but short by length, and the reported "fraction of long threads" becomes ambiguous.

**Why it matters:** (i) and (ii) are small effects; (iii) affects a reported statistic and the viewer's rule that every long thread is always drawn (§8).

**What I need:** the sampling rule, the rejection rule (redraw / fall back to local / drop the thread), and whether "long thread" is a provenance flag or a length classification. My reading is provenance — please confirm.

### OQ-4 — "Fail loudly" on minimum degree — MEDIUM (`geometry.py`)

**Spec:** "degree distribution (minimum must be ≥ 3 — fail loudly if not)."

**What I need:** does "fail loudly" mean abort the run, or warn and continue with the violation recorded in the run folder? If a geometry seed produces a degree-2 point, is that seed discarded and redrawn (which would bias the ensemble) or is it a hard stop?

### OQ-5 — The fixed seed for interior region centres — MEDIUM (`geometry.py`)

**Spec:** "6 interior regions: centres drawn uniformly inside radius 0.6 with a fixed seed."

**Problem:** no seed value is given, and it is not said whether this seed is independent of the run seed.

**Why it matters:** if the centres move with the run seed, region identity is not comparable across the 3 seeds per configuration or across N₀, and the per-region recordings of §4.12 become incomparable.

**What I need:** the seed value (I will put it in config), and confirmation that the same 6 centres are used in every run at every N₀, independent of the run seed.

### OQ-6 — Region populations are strongly unequal — MEDIUM (`geometry.py`)

**Spec:** nearest-centre assignment with 6 interior centres inside radius 0.6 and 3 named centres at radius ≈ 0.7–0.78.

**Problem:** with nearest-centre assignment and no radial cut-off, `input` at (0, 0, +0.7) claims the entire polar cap above it out to the sphere surface, and `output_L`/`output_R` likewise. These three regions will hold a large and unequal share of all points, and the 6 interior regions will be small. The pokes of §4.11 land uniformly in `input`, so the size of that region sets the effective input area.

**What I need:** confirmation that this is intended, or a rule that bounds region extent. Either way I will report measured region populations in every run.

### OQ-7 — The degree-matched null graph — MEDIUM (`geometry.py`)

**Spec:** "clustering coefficient and mean shortest path (on a sample if large), compared against a random graph with the same degree sequence."

**What I need:** which null — configuration model (may create multi-edges and self-loops) or degree-preserving double-edge-swap randomisation of the actual graph? How many null realisations to average over? And what sample size for the shortest-path estimate, so the number is reproducible?

---

## 2. Point internal structure (§4.5) — pending your confirmation

### OQ-8 — How threads are assigned to contacts — **SUPERSEDED by the chord model (CLAUDE.md v2 §4.5)**

**Spec:** "Each thread attaches to exactly one contact." A point with n incident threads has n contacts, placed uniformly at random in a ball of radius r_p.

**Problem:** the assignment is a bijection between n threads and n contacts, but the spec does not say how it is chosen.

**Why it matters:** it decides the geometric relationship between the direction a signal arrives from and where inside the point it lands, and so it decides the internal path lengths a signal traverses on its way to each outgoing thread. A random bijection makes the interior a scrambler; a direction-matched assignment makes it a crude angular map. These are different substrates.

**Options:** (a) random bijection; (b) each thread attaches to the contact whose offset from the point centre is most aligned with the thread's outgoing direction (greedy or optimal matching); (c) attach in index order.

**What I need:** the rule. This is the single largest unconstrained degree of freedom in the interior model.

### OQ-9 — No minimum separation between contacts — **SUPERSEDED by the chord model (CLAUDE.md v2 §4.5)**

**Spec:** contacts are placed "uniformly at random inside a small ball of radius r_p"; §4.6 sets delay n = max(1, round(τ/dt)); §4.10 sets dt so the 10th percentile of internal delays equals 4·dt, and warns if more than 5% of any line class has relative rounding error above 12.5%.

**Problem:** nothing prevents two contacts from landing arbitrarily close. Two consequences:

- A near-zero-length internal string clamps to a 1-step delay, giving unbounded relative rounding error. On my estimates (`IMPLEMENTATION_PLAN.md` §6) the shortest ~1% of internal strings sit at roughly 1.7 steps and the shortest ~0.1% at under 1 step.
- dt is *defined* by the 10th percentile of exactly this distribution, so the tail that is worst-rounded is also the thing setting the clock. By construction ~10% of internal strings sit at or below 4 steps, which is precisely the region where the 12.5% warning can trigger. The §4.10 warning is therefore expected to sit near its own threshold rather than comfortably below it.

**What I need:** either a minimum-separation rule for contacts (rejection sampling with a floor, e.g. as a fraction of r_p), or an explicit instruction to accept the tail and simply report it. I will not invent a floor.

### OQ-10 — All-pairs interior: confirm the cost and the hub behaviour — **SUPERSEDED by the chord model (CLAUDE.md v2 §4.5)**

**Spec:** "Every pair of contacts is joined by an internal string (so n(n−1)/2 internal strings)."

**Problem:** not ambiguous, but the consequences are large enough that I want them on the record before building. With mean degree 6, the expected interior cost is E[n(n−1)/2] ≈ 16.5 internal strings per point against 3 initiated threads — so roughly **85% of all lines in the simulation are internal**, and internal strings dominate memory and per-step cost. The count grows as n², and degree is heavy-tailed because long-range threads concentrate on some points, so a degree-20 hub carries 190 internal strings.

**What I need:** confirmation that the all-pairs interior is intended as the Stage 1 default, given that it sets the cost of every run. (§4.5 is marked pending your confirmation, so I am asking rather than assuming.) I will keep the interior behind a config switch either way (§9, IC-4).

---

## 3. Firing, input and the step (§4.8, §4.11) — §4.8 pending your confirmation

### OQ-11 — Exact within-step ordering — BLOCKING (`sim.py`)

**Spec:** §4.6 "read the value arriving at the far end, write the value departing the near end"; §4.7 the junction rule; §4.8 "Add +A × sign(...) to the departing wave"; §4.9 "attenuates by exp(−α·L), applied once on write."

**Problem:** the per-step order of operations is not stated. Specifically: (i) is the firing injection added to b_i *after* the junction has computed b_i, so that it affects only the next step at the far end — or does it re-enter the same junction? (ii) Is the attenuation applied to the injected A as well as to the scattered b_i? (iii) Is u evaluated from this step's p_J, before or after injection?

**Why it matters:** these change the effective gain per hop and hence the location of the critical window in G — the one thing Stage 1 measures. They also decide whether the energy-conservation test of §4.7 can be run on the live loop or only on the isolated junction function.

**What I need:** the ordered list of operations in one step. My working assumption, which I will **not** implement until confirmed: (1) read arrivals; (2) compute p_J and b_i per junction; (3) evaluate u and firing; (4) add A to b on thread lines only; (5) attenuate; (6) write; (7) decrement rest counters; (8) advance heads.

### OQ-12 — Does a resting point still scatter? Does firing clamp anything? — BLOCKING (`sim.py`)

**Spec:** "If u > θ and the point is not resting: the point fires ... Start a rest period of `n_ref` steps."

**Problem:** two gaps. (i) During the rest period, does the point's junctions continue to scatter normally (lossless, per §4.7) and merely refuse to fire — or is something suppressed, clamped or absorbed? (ii) On firing, is any state reset (u, the contact values, the internal strings) or is the rest counter the only consequence?

**Why it matters:** if resting points scatter normally, the refractory period limits event *rate* but not wave propagation, and energy accumulates in the substrate during rest. If resting points absorb or clamp, the system has a second loss mechanism that is not in §4.9. These give very different dynamics.

**What I need:** explicit confirmation of both. My reading is "scatters normally, fires not at all, nothing is reset" — but §4.8 is pending your confirmation and I will not assume it.

### OQ-13 — `linear` mode: what counts as an upward crossing — BLOCKING (`sim.py`)

**Spec:** "No firing. Events are recorded passively whenever u crosses θ upward."

**Problem:** (i) u is defined in the `excitable` paragraph as max over contacts of |p_J| — confirm it is the same quantity in `linear` mode. (ii) Is there any refractory or debounce? With no refractory, a wave that rings around a point's interior can produce many crossings per point in quick succession, and the event count — which feeds m̂ — becomes a count of oscillation cycles rather than of distinct excitations. (iii) Does a crossing at *any* contact count, or only the max?

**Why it matters:** `linear` is the control that validates the whole measurement (§4.8: "If the linear control passes §7, the measurement is broken"). If its event definition is not pinned down, the control cannot do its job.

**What I need:** the crossing rule and whether `n_ref` applies to event recording in `linear` mode.

### OQ-14 — Are poke-induced fires counted as events? — BLOCKING (`sim.py`, `measure.py`)

**Spec:** §4.11 "A poke forces that point to fire (as in §4.8)"; §4.8 firing includes "Record the event"; §4.12 records "number of firing events network-wide".

**Problem:** a literal reading counts poke-induced fires in A_t. But the MR estimator separates internally generated activity from external drive, and including ~30,000 externally imposed events per standard run changes m̂.

**Why it matters:** this single choice shifts m̂ and therefore every criterion in §7. It cannot be decided after seeing results.

**What I need:** (i) are poke-induced fires included in A_t? (ii) Are they recorded separately so both series exist? (iii) In `linear` mode a poke injects but there is no firing — is that injection an event? I will record poke events in a separate channel regardless, so either analysis is possible without re-running; I need to know which one is *the* pre-registered A_t.

### OQ-15 — Injection is per thread line, so output energy scales with degree — MEDIUM (`sim.py`)

**Spec:** "Add +A × sign(...) to the departing wave on every one of its thread lines."

**Problem:** not ambiguous, but worth confirming since §4.8 is pending. A firing point injects amplitude A into each of its n thread lines, so injected energy is proportional to n. Degree is heavy-tailed (long-range threads concentrate), so high-degree points are strong broadcasters while, by the junction rule, they are also *harder* to excite (a single arrival produces p_J = 2a/n). The substrate therefore has a built-in degree asymmetry in both directions.

**What I need:** confirmation that per-line A (rather than A/n or A/√n) is intended.

---

## 4. Timing, loss and recording (§4.6, §4.9, §4.10, §4.12)

### OQ-16 — Δt_bin and dt are derived per geometry, which confounds cross-run comparison — BLOCKING (`sim.py`, `measure.py`)

**Spec:** §4.10 "Choose dt so that the 10th percentile of internal-string delays equals 4·dt"; §4.12 "Bin width: Δt_bin = median thread delay, rounded to whole steps. **Fixed before any run.** Report it."

**Problem:** both quantities are functions of the generated geometry. They therefore differ between seeds, between N₀ values, and under the heterogeneity leg (where stiffness changes wave speed and hence delays). "Fixed before any run" is ambiguous between: (a) recomputed per run and then held fixed for that run; (b) computed once from the N₀ = 10,000 baseline and reused unchanged everywhere; (c) computed once per N₀.

**Why it matters:** m̂ depends on bin width. §7 criterion 4 asks whether the window "persists as N₀ increases" — if Δt_bin is recomputed per N₀, that comparison is partly a comparison of bin widths, not of substrates. This is the most consequential measurement ambiguity in the spec.

**Useful fact for the decision:** on my estimates (`IMPLEMENTATION_PLAN.md` §6) Δt_bin works out at **70 steps and τ_ref at 349 steps at every N₀ from 2,000 to 1,000,000**, because dt and thread lengths both scale as N₀^(−1/3) and cancel. So in *step* units the choice barely matters; in *time-unit* units it matters a lot. Which unit the pre-registration means must be stated.

**What I need:** (a), (b) or (c), and whether Δt_bin is fixed in steps or in time units.

### OQ-17 — "Total subthreshold wave energy Σ w a² over all lines" — MEDIUM (`sim.py`)

**Spec:** §4.12, per time bin.

**Problem:** ambiguous between (a) the energy *stored* in the substrate — the sum over every sample sitting in every ring buffer — and (b) the sum over only the samples arriving or departing at this step.

**Why it matters:** they measure different things (stored energy vs instantaneous flux) and cost different amounts. (a) is O(total buffer length) ≈ 9.3M samples at N₀ = 10,000 — affordable once per bin (~34% overhead on top of 70 steps) but not per step, and it contradicts the O(number of lines) requirement of §4.6 if done per step. (b) is cheap. §5.4's reverberation test ("how long ... subthreshold energy persists") reads more naturally as (a).

**What I need:** which definition, and confirm it is computed once per bin, not per step.

### OQ-18 — Loss and weights: three confirmations — MEDIUM (`lines.py`)

**Spec:** §4.9 "Each line attenuates by exp(−α·L), applied once on write"; §4.7 w_i = 1/√s_i; §4.4 "A thread's stiffness is the mean of its two endpoint regions' stiffness."

**What I need:** (i) L is the full string length, so the factor is a constant per line and both directions of a string share it — confirm. (ii) Is the firing injection A attenuated on the same write, or injected post-attenuation? (see OQ-11.) (iii) Under the heterogeneity leg, a contact joins one thread line (stiffness = mean of two regions) and n−1 internal lines (stiffness = own region), so junction weights at a single contact differ. Confirm that is intended — it is the only place where the junction weights do anything, since under the baseline all s = 1 and all weights are equal.

---

## 5. Sweeps and campaign budget (§6)

### OQ-19 — "The largest N that fits the RAM budget" — BLOCKING (sweep runner)

**Spec:** finite-size leg at N₀ ∈ {2,000, 10,000, largest N that fits the RAM budget}.

**Problem:** no RAM budget is stated. More importantly, on my estimates RAM is **not** the binding constraint — runtime is. Estimated per-run figures (derivation in `IMPLEMENTATION_PLAN.md` §6, single-threaded, 15 ns per line-end):

| N₀ | RAM/run | Time/run | Full 9-G × 3-seed × 2-mode leg |
|---|---|---|---|
| 2,000 | 15 MB | 0.5 h | 28 h |
| 10,000 | 87 MB | 2.5 h | 137 h |
| 50,000 | 0.5 GB | 12.6 h | 683 h |
| 100,000 | 1.1 GB | 25 h | 1,365 h |
| 200,000 | 2.5 GB | 51 h | 2,730 h |
| 500,000 | 7.4 GB | 126 h | 6,825 h |

**What I need:** the RAM budget, the wall-clock budget, and therefore N_max. My recommendation is **N_max = 50,000**; see `IMPLEMENTATION_PLAN.md` §7 for the reasoning and the alternatives.

### OQ-20 — Which legs run both modes — BLOCKING (sweep runner)

**Spec:** the primary leg says "both modes". The finite-size, heterogeneity and slow-drive legs do not say.

**Why it matters:** it roughly doubles or halves the campaign. And §7 criterion 6 requires the `linear` control to fail criteria 1–5, where criterion 5 is defined only on slow-drive runs — which implies slow-drive `linear` runs must exist, but §6 does not declare them.

**What I need:** mode coverage for each of the three non-primary legs, stated explicitly so it can go into the pre-registration.

### OQ-21 — What a "seed" controls — BLOCKING (`sim.py`, sweep runner)

**Spec:** "3 seeds per configuration." §1 rule 6 requires every run to record its seed.

**Problem:** the seed could control any of: seed-point positions, the topology draws, contact positions, the heterogeneity stiffness draw, the poke process. The spec does not say whether these are one stream or several.

**Why it matters:** if one master seed drives everything, then every G value in a sweep runs on a *different* geometry, and the G → m̂ curve carries geometry variance on top of the effect being measured. With separate streams, geometry can be held fixed across G while the poke process varies, which is a much sharper sweep. This is a design decision about what the sweep measures.

**What I need:** the stream layout. I will implement independent named streams (geometry, contacts, topology, stiffness, pokes) regardless, since that costs nothing; I need to know how the sweep binds them.

### OQ-22 — Heterogeneity leg details — MEDIUM (sweep runner)

**Spec:** "repeat at N₀ = 10,000 with interior-region stiffness drawn uniformly from [0.5, 2.0]."

**What I need:** (i) do `input`, `output_L` and `output_R` stay at s = 1.0 — I read "interior-region" as yes; (ii) is the stiffness draw redrawn per seed, or drawn once and held across all G values and seeds; (iii) does the heterogeneity leg run at the baseline r_poke = 20; (iv) since stiffness changes wave speed, dt and Δt_bin move — see OQ-16.

### OQ-23 — The declared G grid may not resolve the window — BLOCKING, raise before any run (pre-registration)

**Spec:** §6 G ∈ {0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0}; §7 criterion 1 requires a contiguous range of G with 0.95 ≤ m̂ ≤ 1.00; §1 rule 4 forbids shifting sweep ranges after seeing results.

**Problem — a first-principles estimate of where the transition sits.** At a contact joining n equal-weight lines, an arriving wave a produces p_J = 2a/n. A firing point injects A into each thread line; the neighbour receives A·e^(−α·L) ≈ 0.965·A at one contact of degree n′, giving p_J ≈ 1.93·A/n′. Firing needs p_J > θ = 1, so a *single* arrival propagates only when **A > n′/1.93**. With degree = 3 + in-degree and in-degree ≈ Poisson(3):

| G | A | degrees that can be triggered by one arrival | fraction of points | rough m ≈ 6 × fraction |
|---|---|---|---|---|
| 2.0 | 2.0 | n′ ≤ 3 | 0.05 | 0.30 |
| 2.5 | 2.5 | n′ ≤ 4 | 0.20 | 1.19 |
| 3.0 | 3.0 | n′ ≤ 5 | 0.42 | 2.54 |

So m crosses 1 somewhere around G ≈ 2.3–2.5, and G ≤ 1.5 may produce no propagation at all. Two consequences: (i) five of the nine declared G values may sit in a silent regime; (ii) the grid step near the transition is 0.5, while criterion 1 asks for m̂ inside a band only 0.05 wide — the window can fall between grid points, producing an INCONCLUSIVE result after the full campaign has been spent.

**Caveats — this is an order-of-magnitude argument, not a prediction.** It ignores summation of multiple simultaneous arrivals, recirculation and reflection inside the point interior, and refractory effects, all of which raise m. The true crossing could be well below G = 2.

**Why I am raising it now:** rule 4 means the grid cannot be changed once results exist. If it is to be refined, that has to happen before the first sweep run.

**What I need:** either confirmation that the declared grid stands as-is, or a revised grid — your decision, recorded in the pre-registration before it is frozen. I would also suggest (not decide) that a cheap pilot at N₀ = 2,000 across the existing grid, run and reported *as a pilot*, would locate the transition for ~28 core-hours before the expensive campaign is committed.

---

## 6. Pre-registration criteria (§7)

### OQ-24 — m̂ = 1.00 satisfies both criterion 1 and criterion 3 — MEDIUM (pre-registration)

Criterion 1: "0.95 ≤ m̂ ≤ 1.00" (inside the window). Criterion 3: "Above it, m̂ ≥ 1.00" (above the window). A G value with m̂ exactly 1.00 is claimed by both. Needs one boundary made strict.

### OQ-25 — The gap between 0.90 and 0.95 — MEDIUM (pre-registration)

Criterion 1 needs m̂ ≥ 0.95 inside the window; criterion 2 needs m̂ < 0.90 below it. A G value immediately below the window with m̂ = 0.93 satisfies neither, and on a grid with 0.5 spacing near the transition (OQ-23) that is a plausible outcome. Is such a point a FAIL, or is criterion 2 a statement about the low-G end of the sweep as a whole rather than about the adjacent grid point?

### OQ-26 — How the criteria combine across the 3 seeds, and whether CIs count — BLOCKING (pre-registration, `measure.py`)

§6 requires 3 seeds per configuration; §5.1 requires m̂ "with its confidence interval"; §7 states criteria on m̂ alone. Is each criterion evaluated on the mean m̂ across seeds, on every seed independently (all must pass), or on a pooled estimate? Do the confidence intervals enter the criteria at all — e.g. must the CI lie inside [0.95, 1.00], or only the point estimate? What happens if seeds disagree? This has to be fixed before results exist.

### OQ-27 — "Activity between pokes dies out" — MEDIUM (pre-registration, `measure.py`)

Criterion 2, no quantitative definition. Under the standard drive (r_poke = 20, Δt_bin ≈ 0.075 time units) the expected inter-poke gap is ~0.05 time units, i.e. **less than one bin** — so "between pokes" is not resolvable at the standard bin width at all. Does this criterion refer to the slow-drive runs, to the reverberation test of §5.4, or to something else? And what is the threshold for "dies out"?

### OQ-28 — "The window persists as N₀ increases" — MEDIUM (pre-registration)

Criterion 4, no quantitative definition. Does "persists" mean: the same G values are inside the window at every N₀; the windows at different N₀ overlap in at least one G value; or the window's centre moves by less than some tolerance? With 3 declared N₀ values and a grid step of 0.5 near the transition, these give different verdicts. See also OQ-16 — the comparison is confounded if bin width is recomputed per N₀.

### OQ-29 — Criterion 5 needs three definitions — MEDIUM (pre-registration, `measure.py`)

(i) "spanning at least 2 decades" — decades of avalanche size between x_min and the largest fitted observation? (ii) "outside the window they do not" — which G values count as outside: all non-window grid points, or the immediate neighbours? (iii) The likelihood-ratio test returns a signed statistic and a p-value; state the convention that counts as "favours a power law" (sign of R positive **and** p < 0.05), and whether the test is one- or two-sided. Also: does criterion 5 apply to durations as well as sizes, or only sizes as written?

---

## 7. Measurement and controls (§5)

### OQ-30 — Time-shuffle surrogate: scope and method — MEDIUM (`measure.py`)

**Spec:** §5.3 "shuffle each point's event times independently, recompute."

**What I need:** (i) is each point's set of event times replaced by a uniform random draw over the run, or permuted among the existing global time slots, or circularly shifted by a random offset? These preserve different things. (ii) Is the surrogate recomputed for avalanche statistics only, or for m̂ as well? (iii) How many surrogate realisations, and is the criterion stated on the mean or on every realisation?

### OQ-31 — Avalanche exponent sign convention — LOW (reporting)

§5.2 gives reference values as "size exponent ≈ 1.5, duration ≈ 2.0"; §10 gives the same as "size exponent ≈ −3/2, duration ≈ −2". Same quantity, opposite sign convention. Not a bug, but it will produce a wrong-looking number in a report unless the convention is fixed. `powerlaw` reports α as a positive number with p(x) ∝ x^(−α). Confirm we report positive α.

### OQ-32 — Reverberation test is not in the sweep declaration — MEDIUM (sweep runner, pre-registration)

**Spec:** §5.4 "stop pokes at a set time; measure how long firing and subthreshold energy persist." §6 does not list reverberation runs.

**What I need:** at what time do pokes stop; how long the run continues afterwards; at which G values and which N₀; how many seeds; and what the stop criterion is for "how long firing persists" (first bin with zero events? a run of k empty bins? energy below a fraction of its pre-stop mean?). Also whether these runs contribute to criterion 2's "activity between pokes dies out" (see OQ-27).

---

## 8. State, viewer and test definitions (§4.13, §4.14, §8, §9)

### OQ-33 — float64 or float32 — BLOCKING (`lines.py`)

Not stated. It halves or doubles memory (87 MB vs 44 MB at N₀ = 10,000; 7.4 GB vs 3.7 GB at N₀ = 500,000), changes speed via memory bandwidth, and defines what "bitwise identical" means in the §4.13 replay test. I recommend float64 for the accumulating junction sums and because the energy-conservation test (§4.7) is much cleaner in double precision — but it is your call given the RAM budget question (OQ-19).

### OQ-34 — Where randomness lives during the step loop — MEDIUM (`sim.py`, `snapshot.py`)

§4.13 requires RNG state to be part of the snapshot and the replay to be bitwise identical. Numba's in-kernel RNG state is thread-local and not exposed for saving, so a bitwise-identical snapshot is not achievable if pokes are drawn inside the jitted loop with `np.random`. Two workable routes: (a) pre-generate the entire poke schedule outside the kernel from a NumPy `Generator` and store its state; (b) implement an explicit counter-based PRNG whose state is a small array carried in and out of the kernel. (b) keeps runs open-ended; (a) is simpler but needs the run length known in advance. I lean to (b). This is an implementation route, but it constrains how pokes are specified, so I am flagging rather than choosing.

### OQ-35 — three.js from a CDN on a `file://` page — MEDIUM (`viewer/index.html`)

**Spec:** §8 "a single `viewer/index.html` using three.js (pinned version from a CDN). Loads the JSON via a file picker so it works by double-click without a server."

**Problem:** current three.js releases ship as ES modules only and need an import map; `<script type="module">` on a `file://` origin is restricted in some browsers, so "double-click and it works" is not guaranteed. The reliable options are: (a) pin an older three.js release that still ships a classic UMD build, loadable with a plain `<script src="https://…">`; (b) vendor a copy of three.js into `viewer/` and load it locally, which drops the CDN requirement; (c) accept that a local server is needed. Related, minor: §8 requires the viewer to show m̂, which is produced by `measure.py` after the run, so `export.py` must run after measurement — confirm that ordering.

**What I need:** which of (a)/(b)/(c), and which browser the viewer must work in.

### OQ-36 — Event-log size at saturation — MEDIUM (`sim.py`)

§4.8 records (point id, step) per event and §5.3 needs per-point event times, so the full event list must be kept. Near the window this is modest (order 10⁶ events per run), but in the saturated regime (G = 4) it could approach 10,000 points × 1.56M steps / 349 refractory steps ≈ 4 × 10⁷ events per run, i.e. hundreds of MB. What is the policy — stream to disk, cap with a recorded truncation flag, or store per-bin per-point counts only? A cap would break the §5.3 surrogate for exactly the runs where it matters least, which argues for streaming.

### OQ-37 — The energy-decay test — LOW (`tests/`)

§9 requires a test that "with loss and no input, total energy decays monotonically in `linear` mode". Junctions are lossless and lines attenuate, so total stored energy should be non-increasing rather than strictly decreasing — it is exactly constant if all lines happen to hold zeros. Confirm the assertion is `E[t+1] ≤ E[t] + tol` with a stated floating-point tolerance, and that "total energy" means Σ w·a² over every sample in every buffer (cf. OQ-17).

### OQ-38 — Tolerance on the d_nn sanity check — LOW (`geometry.py`)

§4.3 says the measured d_nn "should be close to" 0.554 × (V/N₀)^(1/3). That formula is the infinite-volume Poisson result; in a finite ball, points near the surface have fewer neighbours, so the measured mean runs slightly high, and the excess grows as N₀ falls. What relative tolerance counts as "close", and is a breach a warning or a failure?

---

### OQ-39 — May a run proceed when there is no git hash to record? — LOW (`runfolder.py`)

**Spec:** §1.6 "Every run is seeded and writes its full config, seed, code version (git hash) and outputs to its own folder."

**Problem:** the repository currently has no commits, so there is no hash. A dirty working tree is the same problem in weaker form: the recorded hash does not describe the code that actually ran.

**Current behaviour:** `sage/runfolder.py` records `git.commit = null`, `git.dirty`, `git.complete = false` and a human-readable note, then proceeds. Nothing is hidden, but a run with no code version is still possible.

**What I need:** should run creation *refuse* when (a) there is no commit, or (b) the working tree is dirty? Refusing on both would satisfy §1.6 strictly and make every sweep run reproducible by construction, at the cost of requiring a commit before every exploratory run. I have implemented "record and proceed" for now because refusing would have been a policy decision.

## 8a. Live questions — raised 21 September 2026 while implementing the chord model

OQ-40 to OQ-43 are **answered** — see §10.10. OQ-44, OQ-45 and OQ-47 are **answered** — see §10.12. OQ-49 to OQ-53 are **answered** — see §10.13. Their texts are kept as written. OQ-54 and OQ-55 are **answered** — see §10.14, which also closes OQ-46. OQ-59 is **answered** — see §10.15. **Open: OQ-48, OQ-56, OQ-57, OQ-58, OQ-60.**

### OQ-40 — Class of a piece that both crosses between points and contains a contact-free chord — MEDIUM (`lines.py`) — **ANSWERED 22 Sep 2026 by CLAUDE.md §13 D7**

**Spec:** §4.6 gives three piece classes: **thread** "crosses between two points", **internal** "between two contacts inside one ball", **tail** "from the outermost contact to a free end, or a whole chord with no contacts".

**Problem:** §4.5 allows a chord with no contacts ("a thread whose chord at a point has no contact passes through without interacting and is not part of that point"). Take thread T with a contact-free chord at host A and at least one contact at host B. The thread path is: free end at A's exit → (all of chord A, no taps) → A's entry → crossing → B's entry → first contact on chord B. That is a **single piece**, because there is no tap anywhere between the free end at A and the first contact at B. It simultaneously "crosses between two points" (thread), runs "from ... a free end" (tail) and contains "a whole chord with no contacts" (tail). The three class definitions overlap and the spec does not say which wins.

The same applies, more strongly, to a thread with no contacts at *either* host: the whole thread is one piece from free end to free end.

**Why it matters:** three things depend on the class, in rising order of importance.

1. **Stiffness (§4.6).** Thread pieces use the thread's stiffness; internal and tail pieces use their point's region stiffness. For a hybrid piece spanning two different regions, neither is obviously right. Numerically this changes nothing at baseline (all s = 1.0) — it only bites in C4, the heterogeneity leg.
2. **Reporting.** §4.10 reports rounding error per piece class.
3. **Δt_bin (§4.12) = median *thread*-piece delay, frozen per N0.** Hybrid pieces are much longer than ordinary thread pieces (a whole chord plus the crossing), so counting them as `thread` lifts the median and therefore the bin width, which feeds directly into m̂.

**Options:** (a) any piece containing the between-hosts crossing is `thread`, whatever else it contains; (b) a piece touching a free end is `tail`, and only crossing pieces with a contact at both ends are `thread`; (c) a fourth class for hybrids, excluded from the Δt_bin median.

**Provisional implementation, clearly marked:** (a). It is the only reading under which every crossing piece is classified the same way, and the class then follows from one property of the piece rather than from a precedence rule. **The measured Δt_bin and the frozen timing constants are provisional until this is answered.** If the answer is (b) or (c), the reference-geometry constants must be recomputed before any pilot run.

### OQ-41 — Order in which extra contacts are tested against the spacing floor — MEDIUM (`interior.py`) — **ANSWERED 22 Sep 2026 by CLAUDE.md §13 D6**

**Spec:** §4.5. "Extra contacts (geometry only): every other pair is a contact if and only if g < δ. No other rule." Then: "Spacing floor: along any chord, an extra contact closer than `s_min = 0.1 × r_p` to an existing contact on that chord is skipped. Core contacts are never skipped."

**Problem:** "an existing contact" is not pinned down, and two readings give different geometries.

- **Reading 1 — floor against core contacts only.** The core contacts are the ones that exist before extras are considered. Extras are never tested against each other. This is order-independent, but two extras may then land arbitrarily close together, which defeats the evident purpose of the floor.
- **Reading 2 — floor against everything accepted so far.** Each extra is tested against the core contacts and against extras already accepted. This enforces a real minimum spacing, but the result depends on the order in which candidate extras are considered, and no order is given.

**Why it matters:** the floor governs the shortest internal pieces, and the shortest internal pieces are exactly what sets the clock — §4.10 fixes dt from the 10th percentile of internal-piece delays. Under Reading 1 that percentile can sit well below `s_min`, which makes dt smaller, every buffer longer and every run slower. So this choice changes both the substrate and the cost of the whole campaign.

**Provisional implementation, clearly marked:** Reading 2, with candidates considered in **ascending gap order** (closest chord pairs first). Ascending gap is the only ordering that depends on the geometry alone — any index order would make the result depend on how points and threads happen to be numbered, which would be an arbitrary authored bias under §1 rule 1. It is in config as `point_interior.extra_contact_order = "gap_ascending"` so it is visible and changeable in one place.

**What I need:** which reading, and if Reading 2, confirmation of the ordering. **Until this is answered, the δ calibration, the contact counts and the frozen timing constants are provisional.**

### OQ-42 — Contacts land exactly on a chord end, giving zero-length pieces — MEDIUM (`interior.py`, `lines.py`) — **ANSWERED 22 Sep 2026 by CLAUDE.md §13 D5**

**Spec:** §4.5 computes a contact at the closest points between two chord *segments*. The core of three forces three pairs per point to be contacts "whatever their gap". §4.6 makes every tap a cut point, and the thread ends in a free end at each chord's exit. §9 requires a test that "every piece length > 0".

**Problem:** when the closest approach of two chords falls outside one of the segments, the clamped closest point sits **exactly on a chord endpoint** — which is exactly where the free end already is. The tail piece between that contact and that free end then has length zero. Two contacts can also clamp to the same endpoint of one chord, giving a zero-length internal piece. This is forced by the core of three, which makes contacts between chord pairs whose closest approach is nowhere near either of them.

**It is not rare.** Measured on the N0 = 2,000 reference geometry (calibration seed 999), after the delta calibration:

| Quantity | Count | Share |
|---|---|---|
| Contact-ends clamped exactly to a chord end | 2,824 of 23,778 | **11.9%** |
| Chords with a contact exactly at the exit (coinciding with the free end) | 1,359 of 10,736 | 12.7% |
| Zero-length **tail** pieces | 1,359 | 12.7% of tails |
| Zero-length **internal** pieces | 133 | 1.0% of internal |
| Zero-length pieces overall | 1,492 of 29,778 | **5.0%** |

The closest-point routine is not at fault: it is checked against a brute-force grid search in `tests/test_substrate.py` and never returns a gap larger than the true minimum.

**Why it matters — three consequences.**

1. A zero-length piece still becomes a line, because `n = max(1, round(tau / dt))` floors at 1 step. So the substrate contains ~1,500 one-step, loss-free stubs that the spec never intended, each adding a two-step reflection path.
2. **The §4.10 rounding warning fires.** For pieces that are near-zero rather than exactly zero, the relative error `|n·dt − tau| / tau` explodes: the measured maximum is 448 for internal pieces and 514 for tails. **6.3% of tail pieces exceed the 16.7% threshold, above the 5% limit, so `build_lines` emits the §4.10 warning on the reference geometry.** That warning is a real signal about the substrate, not a nuisance.
3. If the fraction of zero-length *internal* pieces ever reached 10%, the 10th percentile of internal delays would be 0 and **dt would be 0**. It is at 1.0% now, so there is headroom, but the failure mode is silent-until-fatal and `build_lines` now raises explicitly rather than dividing by zero.

**Options:**

- (a) **Keep them** (what is implemented). Every structural statement in the spec survives — a contact still joins 4 lines, a free end still joins 1, every tap still exists — and only the piece is degenerate. A zero-length piece gets delay 1 and attenuation exp(0) = 1.
- (b) **Merge the coincident taps.** The free end disappears and the contact becomes the path terminus, joining 3 lines rather than 4. The junction rule handles any number of lines, so nothing breaks, but "a contact has 4 lines" (§4.7, §9) stops being true.
- (c) **Push contacts off the ends**, e.g. require every contact to sit at least `s_min` from a chord end, with core contacts clamped inward rather than skipped. This keeps the piece structure clean but moves a contact away from the geometric closest approach, which is an authored rule and so needs §1a.
- (d) **Accept a minimum piece length** in the delay calculation, which is (c) in a different place.

**Provisional implementation, clearly marked:** (a). It is the only option that changes no rule the spec states — it relaxes a *test* assertion (§9's "every piece length > 0") rather than the model. The test `test_piece_lengths_are_non_negative_and_degeneracy_is_reported` pins the exception down: only tail and internal pieces may be degenerate, never a thread piece, and the count must be reported in the run folder.

**What I need:** which option, and, if (a) stands, confirmation that §9's "every piece length > 0" becomes "> 0 for thread pieces, >= 0 elsewhere, with the zero count reported", and that the §4.10 tail-class warning on the reference geometry is expected rather than a stop condition.

### OQ-43 — Does "core-hours" mean CPU time or wall clock? — MEDIUM (budget, §6) — **ANSWERED 22 Sep 2026 by CLAUDE.md §13 D1**

**Spec:** §6. "Before Phase C, report estimated total core-hours from measured speed. If over 150 core-hours, stop and propose reductions."

**Problem:** the two readings give opposite answers about parallelism, which is one of the speed-ups the design session has already adopted.

**Measured** (`EFFICIENCY_REVIEW.md` §3(4)): one process at N0 = 2,000 runs at 2.97 ms per step; four concurrent processes run at 4.73 ms per step **each**. For four runs:

| | wall clock | CPU time |
|---|---|---|
| sequential | 11.88 units | 11.88 core-units |
| 4 in parallel | 4.73 units | 18.92 core-units |
| | **2.51x faster** | **1.59x worse** |

The kernel is memory-bandwidth-bound, so four workers do not get four times the work done, and the CPU time they consume goes *up*.

**So:** if "core-hours" means CPU time, running in parallel makes the budget **worse**, and the only way to meet it is to do less work. If it means wall-clock hours on the one machine, parallelism is worth 2.5x and the budget is 2.5x easier than the headline figure suggests.

**What I need:** which meaning. It changes the verdict on every proposal in the efficiency review, and it is the difference between "Phase C is 18x over budget" and "Phase C is 7x over budget".

### OQ-44 — Stiffness of a tail piece that spans the crossing — MEDIUM (`lines.py`) — **ANSWERED 2 Oct 2026 by CLAUDE.md §14 E6 (P1 accepted as written)**

**Spec:** §4.6 says "thread pieces use the thread's stiffness; internal and tail pieces use their point's region stiffness". §13 D7 redefines the classes: **tail = any piece ending at a free end**.

**Problem:** under D7 a tail can span two points. If a chord at host A has no contacts, the piece from A's free end runs the whole of chord A, across the crossing, and into chord B as far as B's first contact. It ends at a free end, so D7 makes it a **tail** — but "their point's region stiffness" has no single answer, because the piece lies in both points' balls and in the gap between them.

**How often:** about 10% of chords have no contacts (measured 10.5% before D5; D5 will change the figure), so roughly one thread-end in ten produces a tail of this shape.

**Why it matters:** only in **C4**, the heterogeneity leg. At baseline every region has s = 1.0, so every reading gives the same number and the same dt, Δt_bin and m̂. Under C4 the readings differ, and stiffness sets both the wave speed and the junction weight.

**Options:** (a) the thread's stiffness, which §4.4 already defines as the mean of the two endpoint regions — the natural value for something spanning both; (b) the region of the point holding the free end; (c) the region of the point holding the contact at the other end; (d) a length-weighted mean of the regions it actually passes through.

**What I have implemented, flagged as provisional:** (a). It is the only option that uses a quantity the spec already defines for something spanning two points, and it needs no new rule. It is in config as `signal.spanning_tail_stiffness` and listed in `config.PROVISIONAL_KEYS`, so every run folder records it.

**I did not stop at this one, and should say so plainly.** Stopping would have blocked the whole session, and the reading changes no number anywhere in Phase A, Phase B, C1, C2 or C3 — only C4. Please confirm or correct it before C4 runs.

### OQ-45 — The §13 D5 core redraw aborts on ordinary seeds — **BLOCKING** (`interior.py`) — **ANSWERED 2 Oct 2026 by CLAUDE.md §14 E1–E2; implemented 3 Oct 2026**

**Spec:** §13 D5. "For the core of three, redraw the three core chords' offsets (up to 1,000 tries) until, for every core pair, both closest points are at least s_min from their chord's ends. If it fails, abort with an error."

**This is implemented exactly as written, and it fires.** Measured at N0 = 2,000 with the baseline config, five seeds:

| geometry seed | points needing at least one redraw | redraws for the worst point | result |
|---|---|---|---|
| 0 | 1,225 / 2,000 | 533 | builds |
| 1 | 1,244 / 2,000 | 354 | builds |
| 2 | 1,235 / 2,000 | 214 | builds |
| **3** | - | **hit the 1,000 limit** | **ABORTS: 3 points still failing** |
| 999 (the calibration seed) | 1,274 / 2,000 | 565 | builds |

So **one seed in five is unbuildable at the smallest campaign size**, and Phase C uses three seeds at each of three sizes.

**It gets worse with N0** (measured 22 September 2026, while timing the queue): at **N0 = 5,000** --
the size §13 D3c makes the primary one -- seeds 11, 13 and 113 all aborted, and seeds 12, 111 and
213 built. **Three of six.** At N0 = 2,000, seed 12 aborted as well. That fits the mechanism: the
chance that *some* point draws a near-parallel core pair grows with the number of points, and one
such point is enough to abort the whole build. At N_max it may approach certainty.

**A second consequence: seed selection.** §6 does not say *which* 3 seeds Phase C uses. If
unbuildable seeds are simply skipped, the seeds that remain are the ones whose geometry happens to
contain no near-parallel core pair anywhere -- a selection on the substrate, made by the build rule
rather than by chance. Whatever option is chosen above, the seed values for Phase C should be
fixed in the pre-registration **before** anyone finds out which of them build. The Phase A pilot
seed (0) builds at N0 = 2,000.

**Above N0 = 5,000 nothing builds at all.** Measured 22 September 2026 while trying to benchmark
larger substrates for N_max:

| N0 | seeds tried | seeds that built |
|---|---|---|
| 2,000 | 0, 1, 2, 3, 12, 999 and others | most; 3 and 12 aborted |
| 5,000 | 11, 12, 13, 111, 113, 213, 999 | about half; 11, 13, 113 aborted |
| **20,000** | 999, 0, 1, 2, 3, 4 | **none** (1 to 4 failing points each) |
| **40,000** | 999, 0, 1, 2, 3, 4 | **none** (1 to 6 failing points each) |

So under §13 D5 as written, **the calibration seed 999 cannot build a reference geometry at
20,000 or 40,000 points**, N_max cannot be measured, and **C3's N_max leg cannot be run**. The C1,
C2 and C4 legs at N0 = 5,000 can run, but only on the seeds that happen to build, which raises the
selection problem above.

**This makes OQ-45 the most urgent open item.** The options listed above all remove the problem; the
difference between them is only what the core of three means at a point whose chords cannot touch
along their length.

**Why redrawing cannot fix it.** The redraw changes the three chords' *offsets*, never their *directions* -- a chord's direction is fixed by where the other host sits (§4.5). When two core chords are nearly parallel, the closest approach of the two infinite lines sits far outside the ball, so the clamped closest point lands on a chord **end** whatever the offsets are. Such a pair fails every one of the 1,000 tries. It is not bad luck that runs out; it is a pair that can never pass.

The typical point is fine: with six chords and random directions the chance that all three core pairs clear both ends is about 46%, so roughly 62% of points need at least one redraw and nearly all succeed within a handful. The failures are entirely the near-parallel tail.

**Why it matters:** an abort stops the whole run. Under §1 rule 6 a campaign run cannot simply be reseeded, because the seed is what defines the geometry, so losing seed 3 is losing a declared configuration rather than a retry.

**Options** (I have not chosen one):

- (a) **Re-choose the core trio.** If the offsets fail after some number of tries, pick a different three chords and start again. §13 D5 says to redraw offsets, and choosing a different trio is a different action, so this needs your word. The core is still "three chords chosen uniformly at random" among those that *can* touch.
- (b) **Choose the trio among pairs that can touch in the first place**, i.e. exclude near-parallel pairs from core selection. Same effect as (a) but decided up front.
- (c) **Allow a core contact to sit at a chord end** for pairs that cannot do otherwise, reinstating a small number of zero-length tails (the OQ-42 problem, but now rare and reported rather than pervasive).
- (d) **Relax s_min for core pairs only**, accepting contacts closer to an end than extras may be.

**What I need:** which option. **This blocks Phase A**, because it blocks building a geometry at some seeds. Everything else this session was built and measured on seeds that do build (the calibration seed 999 builds at both N0 = 2,000 and N0 = 5,000).

### OQ-46 — The MR estimator only gives a confidence interval if the run is split into trials — MEDIUM (`measure.py`) — **ANSWERED: settings fixed by §14.1 (OQ-51) on 3 Oct 2026 and accepted as they are by §14.2 (OQ-55) on 9 Oct 2026**

**Spec:** §5.1. "Report m̂ with its confidence interval and the fit diagnostics the package provides." §13 D3a fixes the run length from the CI half-width, and §13 D3b stops runs early from the CI, so the interval is now load-bearing rather than decorative.

**Problem:** `mrestimator` bootstraps by **resampling trials**. A Sage run is one continuous series, so the package has nothing to resample and returns no interval at all (`mrestderr` is `None`). Presenting the same series as several consecutive trials does produce an interval — but it also shortens each trial, which biases m̂ low. Measured on a synthetic branching process with m = 0.95 and 20,000 bins:

| presented as | m̂ | interval |
|---|---|---|
| 1 trial (the run as it is) | 0.9572 | **none** |
| 10 trials | 0.9493 | half-width 0.0048 |
| 25 trials | 0.9343 | half-width 0.0057 |

A 25-way split moves m̂ by 0.023, which is half the width of the whole §7 window.

**What I have implemented, flagged as provisional:** the **point estimate** comes from the whole series as a single trial, which is what the run is and what §7 is applied to. The **interval** comes from the same series presented as `measure.mr_bootstrap_trials` trials (10 by default) and is used only for reporting and for the D3a/D3b decisions. So the split never touches the number the criteria judge.

**What I need:** confirmation, or a different route — for example a block bootstrap computed outside the package, or accepting the trial-split estimate as the pre-registered m̂. Also confirmation of the trial count, since it sets how wide the interval is and therefore when D3b stops a run.

**Useful for Phase B:** at m = 0.95 with 20,000 bins the measured half-width is about 0.0099, right at D3a's 0.01 target. On this evidence 20,000 bins is roughly the shortest run that qualifies, and 5,000 or 10,000 may well not — which is exactly what Phase A is meant to settle.

### OQ-47 — §7 criterion 5 needs about 20x more avalanches than C2 will produce — **BLOCKING the pre-registration** (§7.5) — **ANSWERED 2 Oct 2026 by CLAUDE.md §14 F5 and F6**

**Spec:** §7 criterion 5: "sizes favour a power law over both exponential and lognormal (**R > 0 and p < 0.05 for each**)".

**Problem: whether an exact power law clears that bar depends almost entirely on how many avalanches there are.** Measured with the `powerlaw` package on samples drawn from an exact Zipf distribution, eight independent draws each, before any Sage data existed:

| sample | draws satisfying criterion 5 |
|---|---|
| Zipf alpha = 1.5, **20,000** values | **8 of 8** |
| Zipf alpha = 2.0, **20,000** values | 6 of 8 |
| Zipf alpha = 1.5, **5,000** values | **1 of 8** |
| Zipf alpha = 2.0, **5,000** values | 1 of 8 |

The exponential comparison is decisive everywhere (R > +19, p < 0.001 for a power law; R < −26 for a true exponential), so that half of the criterion works. It is the **lognormal** comparison that is sample-hungry: a lognormal mimics a truncated power law closely, so separating them needs a lot of data. At 5,000 avalanches the test is effectively a coin flip on the draw rather than a statement about the distribution.

**And C2 will produce roughly 1,000 avalanches per run, not 20,000.** At N0 = 5,000 the frozen clock gives dt = 2.664e-3 and a 34-step bin, so a bin is 0.0906 time units and a 22,222-bin driven run is about 2,013 time units. At the §6 slow-drive rate r_poke = 0.5 that is about **1,007 pokes**, and under slow drive each poke seeds at most one avalanche. So criterion 5 would be evaluated at roughly a twentieth of the sample size at which it becomes reliable — in the regime where an exact power law passes **1 time in 8**.

Criterion 5 also has to hold **for all 3 seeds** (§7 preamble). If each seed passes with probability about 1/8, all three passing has probability about 1 in 500, *for data that is genuinely a power law*.

**Why this is a test problem, not a substrate problem.** A non-significant likelihood ratio means the data cannot separate the two candidates, not that the power law is rejected (Clauset, Shalizi & Newman 2009; entry 1.3 in `SAGE_ACADEMIC_PARALLELS.md`).

**Options** (I have not chosen one):

- (a) **Change the lognormal half of the criterion** to "the lognormal does not beat the power law decisively", i.e. fail only on (R < 0 and p < 0.05). The exponential half keeps its teeth: a true exponential still fails it outright.
- (b) **Raise the avalanche count.** Either run C2 much longer, or raise r_poke for C2 — but raising it stops the drive being slow, which is what makes avalanches separable at all.
- (c) **Pool avalanches across the 3 seeds** for the distribution fit while keeping the rest of §7 per seed. Three runs give about 3,000, still short of 20,000.
- (d) **Keep the criterion as written** and accept that Stage 1 will very likely report FAIL on criterion 5 for reasons of statistical power.

**What I need:** which option, **before `PREREGISTRATION.md` is frozen**. §1 rule 4 forbids changing a criterion once results exist, so it has to be settled now. It does not block Phase A, which evaluates no criterion, and the figures above come entirely from synthetic data.

`tests/test_snapshot_and_measure.py::test_criterion_5_depends_on_the_number_of_avalanches` pins the measured behaviour down so it cannot be quietly forgotten.

### OQ-48 — N_max: the 24-hour rule and the 150-hour budget cannot both hold — MEDIUM (budget, §13 D1, D3c) — **ANSWERED 19 Oct 2026 by CLAUDE.md §15.3 U4: N_max = 10,000**

**Spec:** §13 D3c: "N_max (largest N0 whose single run is ≤ 24 wall-clock hours)". §13 D1: "Phase C cap: 150 wall-clock hours total", at most 3 runs in parallel. §6 C3 runs N_max on at most 9 G values × 3 seeds = **27 runs**.

**Problem:** taken literally the two rules contradict each other. If N_max is the largest N0 whose single run takes 24 hours, the N_max leg alone is 27 runs × ~24 h / 3 workers ~ **216 wall-clock hours** — over the whole Phase C budget before any other leg has run. Measured queue speed puts that N_max at roughly 100,000 (run length 20,000) to 360,000 (run length 5,000), by linear extrapolation from N0 = 5,000.

**What the budget actually leaves for the leg**, from measured speed (`IMPLEMENTATION_PLAN.md` §0), and the largest N_max that fits it (27 runs, 3 workers, linear extrapolation from 5,000):

| Phase B outcome | Phase C without N_max | left of 150 h | N_max that fits |
|---|---|---|---|
| run length 5,000, 10-value grid | 14.4 h | 135.6 h | ~228,000 |
| run length 10,000, 25-value grid | 67.4 h | 82.6 h | ~75,000 |
| run length 20,000, 10-value grid | 51.2 h | 98.8 h | ~47,000 |
| run length 20,000, 25-value grid | 129.3 h | 20.7 h | **~9,800** |

**Options** (I have not chosen one):

- (a) **N_max = the largest N0 that fits what is left of the 150 hours** once Phase B has fixed the grid and run length. Computable the moment Phase B is approved.
- (b) Keep the 24-hour rule and raise the budget for the N_max leg only.
- (c) Keep the 24-hour rule and cut the leg: fewer seeds or fewer G values at N_max.

**What I need:** which option. It cannot bite until after Phase B, and it is currently moot, because under §13 D5 no geometry above ~5,000 points builds (OQ-45). But it should be settled with the pre-registration, since it fixes one of the sizes criterion 4 compares.

### OQ-49 — E1: which of two coincident core contacts goes where — **ANSWERED 3 Oct 2026 by CLAUDE.md §14.1: a fair coin from the geometry RNG stream**

Raised 2 October 2026. The author was asked in chat the same day and answered: **ask the design session.** Nothing in E1–E4 has been implemented.

**Spec:** §14 E1. "Core spacing: each core chord carries two core contacts. If they are closer than s_min along the chord, move them apart symmetrically about their midpoint to exactly s_min; if either then lies outside the trimmed segment, shift both along the chord until both are inside."

**Problem:** the rule assumes the two contacts are at different places, so that "apart" has a direction. Often they are at **exactly the same place**. Under E1 each core contact is put at the closest point between *trimmed* segments, and when the true closest approach lies beyond the trimmed end, the point is clamped onto the trim line. If both of a chord's core contacts clamp onto the same trim line, they have bit-for-bit the same position. Moving them "apart symmetrically" then puts one on the trim line and the other s_min further in — and E1 does not say which contact gets which place.

**It is not rare.** Measured by placing core contacts exactly as E1 says, before any spacing step (scratch measurement; no repository code was changed):

| N0 | seed | core chords | exactly coincident pairs | closer than s_min but distinct | contact-ends on a trim line | points with at least one tie |
|---|---|---|---|---|---|---|
| 2,000 | 999 | 6,000 | 194 (3.23%) | 565 (9.42%) | 20.97% | 8.15% |
| 2,000 | 3 | 6,000 | 156 (2.60%) | 594 (9.90%) | 20.77% | 6.90% |
| 5,000 | 999 | 15,000 | 433 (2.89%) | 1,701 (11.34%) | 20.69% | 7.58% |
| 5,000 | 11 | 15,000 | 450 (3.00%) | 1,536 (10.24%) | 21.46% | 7.80% |

The "closer than s_min but distinct" pairs are fine: E1 is unambiguous for them, since they keep their order.

**Why it matters:** the choice fixes the order of the two taps along that chord, so it decides which of the two partner threads meets this thread nearer its free end. It changes the substrate at about 8% of points. An arbitrary rule here — by index, say — would be an authored bias of exactly the kind §1 rule 1 forbids, which is why I did not pick one.

**Options** (I have not chosen one):

- (a) **By geometry.** The contact whose closest approach on the *untrimmed, infinite* lines lies further out along the chord takes the outer place. Uses nothing but the geometry. Still needs a word on the measure-zero case where even that is tied (I would raise an error).
- (b) **A fair coin** per tied chord, from the interior RNG stream of the geometry seed. Reproducible from the seed; in the spirit of A4's "three randomly chosen threads".
- (c) **By thread number** (the lower-numbered partner outermost). Deterministic, but depends on how threads happen to be numbered.
- (d) Something else — e.g. leave tied contacts coincident and merge them into one junction, which would change "a contact joins 4 lines" and needs §1a.

**What I need:** which rule. Then E1–E4 and the E11 benchmark can be done in one sitting; none of them takes long.

### OQ-50 — F1(a): does a `linear`-mode poke still set the event-rest counter? — **ANSWERED 3 Oct 2026 by CLAUDE.md §14.1: yes; a poke is an event**

Raised 2 October 2026. The author was asked in chat the same day and answered: **ask the design session.** F1 has not been implemented.

**Spec:** §14 F1(a). "in linear mode pokes are never blocked. Every poke injects A (sigma = +1) and is recorded as a poked event. Threshold events keep their per-point event-rest counter (n_ref)."

**What the code does today** (`sim.run_steps`, `linear` branch): a poke on a point whose counter is 0 injects, is recorded, and **sets the counter to n_ref** — exactly as a threshold event does. A poke on a point whose counter is above 0 is blocked. So today the counter is shared: pokes both read it and write it.

**Problem:** F1(a) removes the *reading* (pokes are never blocked). It does not say whether the *writing* stays. Two readings:

- **Reading 1 — the smallest change.** A poke still sets the counter to n_ref. Threshold events at a poked point are then suppressed for n_ref steps after every poke.
- **Reading 2 — the counter belongs to threshold events only.** A poke neither reads nor writes it. A threshold event can follow a poke at the same point within n_ref steps.

Both give exact scaling in G, because poke times do not depend on G either way. They give **different event trains**, and so different m̂ for the control.

A related detail that needs the same answer: when a poke and an upward crossing fall on the same point in the same step, the code today records **one** event, flagged as poked. Under Reading 2 it could arguably be two.

**What I need:** Reading 1 or Reading 2, and one event or two for a coincident poke and crossing.

### OQ-51 — E7 report: the lag range on the 10-trial split, and the measured bias and coverage — MEDIUM (`measure.py`) — **ANSWERED 3 Oct 2026 by CLAUDE.md §14.1; the re-run it asked for is OQ-55**

Raised 2 October 2026, as §14 E7 instructs: **report only; nothing in the estimator was changed.**

**1. The lag range. The bug E7 describes is present, and the package hides it.**

`measure.branching_ratio` computes one lag range, `1 … min(mr_max_lag_bins = 500, n / 10)`, from the length n of the **whole** series, and passes that same range to both fits: the point estimate (the whole run as one trial) and the interval (the run cut into 10 trials of length n / 10). So for the split, the requested largest lag is min(500, n/10) against a trial length of n/10:

| series after transient | trial length | lags requested | lags the split actually used | lags the unsplit point estimate used |
|---|---|---|---|---|
| 2,000 (a D3b check early in a run) | 200 | 1–200 = **the whole trial** | 1–100 | 1–200 |
| 5,000 | 500 | 1–500 = **the whole trial** | 1–250 | 1–500 |
| 10,000 | 1,000 | 1–500 = half a trial | 1–500 | 1–500 |
| 20,000 | 2,000 | 1–500 = a quarter of a trial | 1–500 | 1–500 |

For every series of 5,000 bins or fewer — the shortest D3a candidate, and **every D3b early-stop check until a run passes 5,000 bins** — the request is for lags up to a full trial. `mrestimator` does not fail; it logs "maxstep=… is invalid / Adjusting maxstep to …" at debug level and silently cuts the range to **half** a trial. Consequences:

- the interval is fitted on a different lag range from the point estimate it is drawn around;
- the largest lag used is half a trial (5,000 and 10,000 bins) — not "well inside one trial"; at that lag each trial contributes only half its length in pairs;
- only at 20,000 bins is the largest lag a quarter of a trial.

Also worth knowing: the split uses the package's `trialseparated` method, which the package's own documentation says is biased when trials are short.

**Proposed fix (not applied):** choose the lag limit from the **trial** length, and use the same limit for both fits: `max lag = min(mr_max_lag_bins, trial_length // K)` with `trial_length = n // mr_bootstrap_trials`. K is a design choice — K = 4 would give 125 lags at 5,000 bins, 250 at 10,000 and 500 at 20,000; K = 5 gives 100 / 200 / 400. Alternatively keep the lags and use fewer, longer trials (5 instead of 10), or replace the trial split with a block bootstrap computed outside the package (already floated in OQ-46). All of these change m̂'s interval and therefore D3a and D3b, so they go to the design session.

**2. The synthetic check.** `scripts/e7_ci_check.py`; full output of this first run in `reports/e7_ci_check_2026-10-02_before_oq51.json`.

- Process: A[t+1] ~ Poisson(m·A[t] + h), started from silence, generated as L + L//9 bins and put through `measure.branching_ratio` exactly as a run is (10% transient discarded, lags as above, 10-trial split, 100 bootstrap samples, interval = m̂ ± 1.96 × the package's bootstrap standard error).
- **h = 2.4614 events per bin.** That is the pilot's poke rate per bin: r_poke × dt × steps per bin = 20 × 3.61972e-3 × 34 at N0 = 2,000 on the current (pre-E4) clock. Mean activity is then h / (1 − m): about 25, 49, 123, 247 and 500 events per bin for the five m values, against 2,000 points. If E4 changes the bin width, h changes in proportion.
- **100 realisations in every cell** (15 cells, 1,500 fits), 715 s of wall clock on 3 workers.

| true m | length (bins) | mean m̂ | bias | sd of m̂ | **CI coverage** (nominal 0.95) | median CI half-width | share with half-width ≤ 0.01 |
|---|---|---|---|---|---|---|---|
| 0.900 | 5,000 | 0.8953 | −0.0047 | 0.0181 | **0.82** | 0.0261 | 0% |
| 0.900 | 10,000 | 0.8961 | −0.0039 | 0.0118 | **0.85** | 0.0189 | 4% |
| 0.900 | 20,000 | 0.8978 | −0.0022 | 0.0078 | **0.89** | 0.0133 | 14% |
| 0.950 | 5,000 | 0.9474 | −0.0026 | 0.0109 | **0.87** | 0.0186 | 5% |
| 0.950 | 10,000 | 0.9500 | +0.0000 | 0.0084 | **0.85** | 0.0134 | 14% |
| 0.950 | 20,000 | 0.9493 | −0.0007 | 0.0053 | **0.93** | 0.0098 | 51% |
| 0.980 | 5,000 | 0.9768 | −0.0032 | 0.0072 | **0.81** | 0.0126 | 24% |
| 0.980 | 10,000 | 0.9790 | −0.0010 | 0.0050 | **0.88** | 0.0083 | 71% |
| 0.980 | 20,000 | 0.9797 | −0.0003 | 0.0037 | **0.86** | 0.0056 | 98% |
| 0.990 | 5,000 | 0.9872 | −0.0028 | 0.0047 | **0.86** | 0.0105 | 46% |
| 0.990 | 10,000 | 0.9885 | −0.0015 | 0.0031 | **0.90** | 0.0060 | 92% |
| 0.990 | 20,000 | 0.9891 | −0.0009 | 0.0026 | **0.84** | 0.0042 | 100% |
| 0.995 | 5,000 | 0.9929 | −0.0021 | 0.0032 | **0.95** | 0.0098 | 55% |
| 0.995 | 10,000 | 0.9938 | −0.0012 | 0.0024 | **0.90** | 0.0050 | 98% |
| 0.995 | 20,000 | 0.9943 | −0.0007 | 0.0014 | **0.96** | 0.0031 | 100% |

What the numbers say, plainly:

- **Bias is small and negative**: m̂ runs low by 0.000 to 0.005, largest for short runs. Against a §7 window 0.05 wide that is minor, but it is in the direction of calling a critical run subcritical.
- **The interval is too narrow.** Coverage is 0.81 to 0.96 and below the nominal 0.95 in 13 of the 15 cells; averaged over cells it is about 0.88. So a "95%" interval misses the true m roughly one time in eight rather than one in twenty. (With 100 realisations a single cell's coverage is itself uncertain by about ±0.03, so the cell-to-cell scatter is noise; the shortfall overall is not.)
- **For D3b (early stopping)** this means a run is stopped as "entirely outside [0.85, 1.05]" somewhat more readily than a true 95% interval would allow.
- **For D3a (run length)** the half-width ≤ 0.01 target near the crossing is met almost always at 20,000 bins, usually at 10,000, and about half the time or less at 5,000. With an honestly wider interval those shares would drop.

**What I need:** whether P2 and P6 stand as they are, or which change to make.

### OQ-52 — Criterion 4 still names N0 = 10,000 for C1 — LOW (wording; `PREREGISTRATION.md` §3) — **ANSWERED 3 Oct 2026 by CLAUDE.md §14.1: "5,000 from C1"**

Raised 2 October 2026 while rewriting criteria 5 and 6.

CLAUDE.md §7 criterion 4 reads: "At every N0 in C3 (and 10,000 from C1) a window exists". §13 D3c moved C1 to N0 = 5,000 ("C3 uses N0 = 2,000, 5,000 (from C1), and N_max"). §13 wins, so the meaning is not in doubt, but the criterion's own words are now wrong and I have not edited a criterion on my own. `PREREGISTRATION.md` §3 carries the original wording with a note.

**What I need:** confirmation that criterion 4 should read "(and 5,000 from C1)".

### OQ-53 — Kaggle's Acceptable Use Policy and this kind of simulation — MEDIUM (§14 K1) — **ANSWERED 3 Oct 2026 by CLAUDE.md §14.1: Kaggle is dropped**

Raised 2 October 2026. Details in `KAGGLE_PLAN.md`.

Kaggle's Acceptable Use Policy (effective 22 June 2025) forbids abusing the resources offered, "including using such resources to engage in: … activity unrelated to ML data science". Its Terms of Use allow the Services only for "your own internal, personal, non-commercial use". Sage Stage 1 is a numerical simulation of a network and a statistical analysis of its output. Whether that counts as "ML data science" is Kaggle's call, not mine; I could not find a definition. The Terms also let Kaggle suspend an account at its sole discretion.

**What I need:** the author's decision on whether to proceed, ask Kaggle support first, or drop Kaggle. Nothing has been built and no account action was taken.

### OQ-54 — The tail-class rounding warning now fires on every geometry — MEDIUM (`lines.py`; report) — **ANSWERED 9 Oct 2026 by CLAUDE.md §14.2: accepted; it stays a warning**

Raised 3 October 2026, from the §14 E3 builds. **Nothing was changed; this is a report.**

**Spec:** §13 D4. "Rounding warnings: thread class if > 2% exceed 16.7%; internal and tail classes if > 25% exceed it."

**What happens:** under §14 E1–E2 the share of **tail** pieces whose relative rounding error exceeds 16.7% is just above the 25% limit on every geometry built:

| N0 | tail pieces over 16.7% (reference seed 999) | range over the other seeds built | under §13 D5 |
|---|---|---|---|
| 2,000 | 27.0% | every one of 20 seeds above 25% | 1.3% |
| 5,000 | 25.6% | every one of 20 seeds above 25% | 1.2% |
| 20,000 | 26.5% | 26.2%–26.5% | did not build |
| 40,000 | 26.3% | 26.1%–26.4% | did not build |

So `build_lines` emits the §13 D4 warning for every run, and every `structure_report.json` will carry it. Thread pieces are at 0.0% over and internal pieces at 24.9–25.0% (the D4 rule puts them at its 25% quota by construction), both inside their limits.

**Why:** E1 and E2 place contacts on the trim line whenever the true closest approach lies beyond it — about 21% of core contact-ends, and extras too. A contact on a trim line has a tail exactly s_min long. s_min = 0.1 r_p is about 0.68 of one step at the new dt, so that tail rounds to 1 step: a 48% error. Under §13 D5 no contact sat that close to an end, so tails were longer and rounded well. D4 chooses dt from the thread and internal classes only; the tail class has a warning threshold but no say in dt.

**What it means physically:** on those tails the out-and-back echo takes 2 steps instead of about 1.35. Tails carry no injected signal of their own; they return a reflection to their contact.

**Options** (I have not chosen one): (a) accept it and note it — the spec says warn, not fail; (b) raise the tail-class warning limit; (c) give the tail class a quota in the D4 dt rule, which makes dt smaller and every run slower; (d) change s_min or the trim.

**What I need:** whether the warning is accepted as it stands. It does not block the pilot: the spec makes it a warning, and it is recorded in every run folder.

### OQ-55 — The E7 re-run under §14.1 misses both coverage thresholds — **ANSWERED 9 Oct 2026 by CLAUDE.md §14.2: the CI rule is accepted as is; the run length is fixed at 20,000 bins**

Raised 3 October 2026, as §14.1 (OQ-51) instructs: "If mean coverage is below 0.93, or any cell is below 0.90, stop and report before anything relies on the CI. Do not adjust further on your own." **Both conditions are met, narrowly. Nothing further was adjusted.**

**Settings, exactly as §14.1 fixes them:** lag limit min(500, trial length // 2) for both fits (249 lags at 5,000 bins, 500 at 10,000 and 20,000); half-width = t(0.975, 9) × √(10/9) × bootstrap stderr = 2.3846 × stderr; 10 trials; 100 bootstrap samples; 10% transient.

**Synthetic process:** A[t+1] ~ Poisson(m·A[t] + h), h = 2.3817 events per bin — the pilot's poke rate per bin on the **new** clock (20 × 4.25296e-3 × 28 at N0 = 2,000). **100 realisations in every cell.** Full output: `reports/e7_ci_check.json`.

| true m | length (bins) | mean m̂ | bias | sd of m̂ | **CI coverage** | median half-width | share with half-width ≤ 0.01 |
|---|---|---|---|---|---|---|---|
| 0.900 | 5,000 | 0.8960 | −0.0040 | 0.0171 | 0.90 | 0.0319 | 0% |
| 0.900 | 10,000 | 0.8973 | −0.0027 | 0.0109 | 0.90 | 0.0227 | 0% |
| 0.900 | 20,000 | 0.8990 | −0.0010 | 0.0076 | 0.95 | 0.0168 | 1% |
| 0.950 | 5,000 | 0.9478 | −0.0022 | 0.0108 | 0.93 | 0.0227 | 0% |
| 0.950 | 10,000 | 0.9506 | +0.0006 | 0.0079 | 0.96 | 0.0164 | 4% |
| 0.950 | 20,000 | 0.9490 | −0.0010 | 0.0051 | 0.96 | 0.0119 | 27% |
| 0.980 | 5,000 | 0.9766 | −0.0034 | 0.0070 | 0.91 | 0.0150 | 9% |
| 0.980 | 10,000 | 0.9791 | −0.0009 | 0.0062 | **0.87** | 0.0099 | 51% |
| 0.980 | 20,000 | 0.9793 | −0.0007 | 0.0037 | 0.93 | 0.0073 | 94% |
| 0.990 | 5,000 | 0.9869 | −0.0031 | 0.0045 | **0.89** | 0.0127 | 30% |
| 0.990 | 10,000 | 0.9885 | −0.0015 | 0.0030 | 0.94 | 0.0076 | 83% |
| 0.990 | 20,000 | 0.9891 | −0.0009 | 0.0023 | 0.91 | 0.0050 | 99% |
| 0.995 | 5,000 | 0.9934 | −0.0016 | 0.0025 | 0.99 | 0.0128 | 27% |
| 0.995 | 10,000 | 0.9939 | −0.0011 | 0.0023 | 0.93 | 0.0067 | 92% |
| 0.995 | 20,000 | 0.9943 | −0.0007 | 0.0015 | 0.95 | 0.0039 | 100% |

- **Mean coverage: 0.928** (threshold 0.93). Before §14.1 it was 0.878.
- **Cells below 0.90: two** — m = 0.98 at 10,000 bins (0.87) and m = 0.99 at 5,000 bins (0.89). Two more sit at exactly 0.90.
- With 100 realisations a single cell's coverage is uncertain by about ±0.03, and the mean over 15 cells by about ±0.007. So the mean is indistinguishable from 0.93, and the low cells are consistent with a true coverage of about 0.93 everywhere. The rule as written is still not met, and I am reporting it as not met.
- Bias is unchanged in character: m̂ runs low by 0.001 to 0.004.
- The first 65 realisations per cell (the run was cut short by its time cap while other work shared the machine) gave mean 0.928 and three cells below 0.90; the remaining 35 were added without changing any setting.

**What follows from the rule:** nothing may rely on the interval until the design session decides. That is Phase B's run-length choice (D3a) and Phase C's early stopping (D3b). **The pilot does not rely on it**: no pilot run stops early, no criterion uses the interval, and the pilot only records it. The three `measure.mr_*` settings stay in `config.PROVISIONAL_KEYS`, now under OQ-55, so every run folder records them.

**For D3a, as information:** with these wider intervals the 0.01 half-width target near the crossing (m of 0.98 to 0.995) is met in 94–100% of realisations at 20,000 bins, 51–92% at 10,000, and 9–30% at 5,000.

**What I need:** whether the interval is accepted as it is (the shortfall is within noise), or what to change.

### OQ-56 — The pilot shows no clean transition in excitable mode — **ANSWERED 14 Oct 2026 by CLAUDE.md §15 D1: per-point thresholds**

Raised 10 October 2026 from the Phase A pilot. Full tables: `reports/PILOT_A_REPORT.md`. Nothing was changed and nothing further was run.

**What was asked for:** a range of G where m̂ rises through 0.95–1.00, with activity dying below it and exploding above it.

**What the pilot shows** (N0 = 2,000, seed 0, G from 0.5 to 6.0 in steps of 0.25):

| G | share of events that are not pokes | firing fraction per bin | after the pokes stop |
|---|---|---|---|
| 0.5–1.5 | 0.000–0.002 | 0.114% (the pokes) | stops at once |
| 1.75 | 0.064 | 0.121% | stops at once |
| 2.0 | 0.999 | 17.8% (ignites after about 100 quiet bins) | never stops in 1,000 bins |
| 2.25–6.0 | 0.9997–1.000 | 19.0% rising to 19.72% | never stops in 1,000 bins |

The substrate goes from adding almost nothing to its input to firing every point as often as the rest period allows, inside one grid step. There is no run in which activity is sustained but not saturated. If a critical point exists it lies between G = 1.75 and 2.0; the pilot has no run there, and the 100-bin wait before ignition at G = 2.0 looks like a sudden jump rather than a gradual onset.

**Consequence:** the §6 Phase B rule cannot be applied (see also OQ-58), so no final grid can be proposed, and I stopped after the pilot report as instructed. Inhibition was named as the pre-agreed first fallback; that is the design session's decision.

**Things that could be done cheaply if the design session wants more before deciding** (none done): a fine exploratory scan of G between 1.75 and 2.0 at N0 = 2,000 (ten runs of the pilot's length are about 12 minutes); the same at a few seeds, to see whether the jump moves; a run started from the saturated state and stepped down in G, to see whether it is two-way.

**What I need:** how to proceed.

**Added 10 October 2026 — the fine scan was run** (design session's instruction; `reports/REPORT_2026-10-10.md` §1). N0 = 2,000, seed 0, excitable, 5,000 bins plus the tail:

| G | share of events not pokes | firing fraction | after the pokes stop | ignition |
|---|---|---|---|---|
| 1.775 | 0.094 | 0.126% | stops within 3 bins | never |
| 1.8 | 0.146 | 0.133% | stops at once | never |
| 1.825 | 0.234 | 0.146% | stops at once | never |
| 1.85 | 0.364 | 0.176% | stops at once | never |
| 1.875 | 0.633 | 0.287% | stops at once | never |
| 1.9 | 0.876 | 0.770% | about 3 events per bin for all 1,000 bins | never |
| 1.925 | 0.998 | 16.7% | never stops | bin 634 |
| 1.95 | 0.999 | 17.3% | never stops | bin 301 |
| 1.975 | 0.999 | 17.5% | never stops | bin 119 |

So the onset is graded over about 0.125 in G and then jumps: no run holds sustained activity between about 4% and 85% of the ceiling. At G = 1.9 a small loop of points keeps firing without input (235 distinct points in the tail, the busiest every 152 steps against a rest period of 142). From 1.925 the low state lasts a while and then ignites, sooner the higher G is.

### OQ-57 — m̂ reads about 1 where nothing propagates and where everything is saturated — **ANSWERED 14 Oct 2026 by CLAUDE.md §15 D2: m_direct is the primary measure; m̂ reported with a validity check**

Raised 10 October 2026 from the Phase A pilot. **The estimator was not changed.**

**Observed, excitable mode:**

- G = 0.5–1.5, where the series is poke noise and nothing else: m̂ = 0.998–0.999, interval about ±0.65. The correlation coefficients are zero within noise (mean |r_k| = 0.012 over 249 lags); the exponential fit returns a flat line through that noise — amplitude 0.0003, time constant over 1,000 bins — and a flat line is "m = 1".
- G = 2.0–6.0, saturated: m̂ = 0.954–1.000. The series is a constant level with an oscillation at the rest period (r_2 = −0.55, r_5 = +0.96 at G = 3). It is not a branching process and the fit is meaningless there too.
- G = 1.75, the one run with a little propagation: m̂ = 0.42, against a directly counted share of non-poke events of 0.064.

**Observed, linear mode:** m̂ = 0.994–0.996 at G = 0.5–1.5; 0.48 and 0.11 at G = 1.75 and 2.0; exactly 1.0000 at G = 2.25–4.25; 0.01–0.11 at G = 4.5–6.0. Intervals from ±0.10 to ±1.21. Meanwhile the control's activity is 0.12–0.85% of points per bin and stops within 0 to 9 bins of the pokes stopping.

**Why it matters:**

- §7 judges on the m̂ point estimate alone. Criterion 2 needs m̂ < 0.90 at the lowest grid G; a silent substrate reads 0.999.
- Criterion 6: by its letter the `linear` control has a contiguous range with 0.95 ≤ m̂ < 1.00 (G = 0.5 to 1.5). §4.8 says "If `linear` passes §7, the measurement is broken."
- The E7 synthetic check did not cover this: its smallest m was 0.90 and it had no saturated series.

**What the fit itself offers** (not used today): its amplitude, its r², and the size of the coefficients against their noise. Any of them would separate "no correlation to fit" from "m near 1". Which, and with what threshold, is a design decision.

**What I need:** how m̂ is to be treated when there is nothing to fit, and when the series is saturated.

**Added 10 October 2026 — candidates tested, and a proposal** (`reports/REPORT_2026-10-10.md` §3). On the pilot, the fine scan and synthetic branching series (m = 0.90, 0.95, 0.99 and a clipped 1.02, fast and slow drive, 5,000 and 20,000 bins, 12 realisations each):

- "amplitude more than 2 standard errors above zero" rejects every dead run and every saturated run and accepts 92–100% of true series; it does not reject a clipped supercritical series;
- "mean firing fraction at most 0.8 of the ceiling" rejects every saturated run and the clipped supercritical series, and accepts true series (at 0.5 of the ceiling it wrongly rejects a true m = 0.99 under the fast drive);
- the package's fits-agree test passes 4 of 5 dead linear runs and rejects most true m = 0.99 series: not usable;
- the not-poked share rejects dead runs but accepts saturated ones.

**Proposed:** a G counts toward a window only if the fitted amplitude is more than 2 standard errors above zero **and** the mean firing fraction is at most 0.8 of the ceiling. Not implemented.

**A further finding, which the proposal does not settle:** in the graded range m̂ and the directly counted share of non-poke events disagree widely — 0.985 against 0.36 at G = 1.85, 0.976 against 0.63 at 1.875, 0.981 against 0.88 at 1.9. On synthetic branching series the two agree to about 0.01. Which of them is the branching ratio Stage 1 means is a question for the design session.

### OQ-58 — The firing fraction cannot exceed 19.72%, below the 20% used in two rules — **ANSWERED 14 Oct 2026 by CLAUDE.md §15 D3: saturated = above 0.8 × the ceiling**

Raised 10 October 2026 from the Phase A pilot.

**Spec:** §6 Phase B: the grid ends "0.25 above the lowest G with m̂ ≥ 1.05 or firing fraction > 20%". §7 criterion 3: "every G above the window has m̂ ≥ 1.00 or mean firing fraction > 20%".

**Problem:** a point can fire once every n_ref + 1 steps. At N0 = 2,000 that is 142 steps against a 28-step bin, so at most 28/142 = **19.72%** of points can fire per bin; at N0 = 5,000 it is 29/145 = 20.0% exactly, which "> 20%" also excludes. The pilot's saturated runs sit on that ceiling (19.718%) and their m̂ is at or just under 1.000, so neither arm of either rule is met by a fully saturated substrate.

The cause is §4.8's τ_ref = 5 × the median thread-piece delay with a bin of one median thread-piece delay: the ceiling is one fifth by construction.

**What I need:** the intended test for "saturated" — a lower threshold, a fraction of the ceiling, or something else.

### OQ-59 — The internal-class rounding warning fires on the pilot's seed — LOW (`lines.py`; report) — **ANSWERED 10 Oct 2026 by CLAUDE.md §14.3: accepted as a warning, handled like OQ-54**

Raised 10 October 2026 from the Phase A pilot.

On the pilot geometry (N0 = 2,000, seed 0), 25.4% of **internal** pieces exceed 16.7% relative rounding error, against the §13 D4 limit of 25%. The clock is frozen on the reference seed (999), where the D4 rule puts internal pieces at 24.9% by construction; other seeds land a little either side of the limit. §14.2 accepted the tail-class warning as a warning; the internal class was not discussed.

**What I need:** confirmation that this, too, stays a warning.

### OQ-60 — §14 F3: whose m̂ decides whether the C4 band is extended? — **ANSWERED 14 Oct 2026 by CLAUDE.md §15 D6: C4's own m_direct (restated by §15.1 N2)**

Raised 10 October 2026 while building the Phase C queue.

**Spec:** §14 F3. "Start from the union of C1 windows ±2 grid steps. For every seed, the band's lowest G must have m-hat < 0.95, and its highest G must have m-hat >= 1.00 or firing fraction > 20%. If a side fails, extend that side by 2 grid steps and repeat, until both hold or the grid ends."

**Problem:** the text does not say whether the m̂ and firing fraction being checked are those of the **C4 runs** on that band, or those of **C1** at the same G. "Extend and repeat" suggests the C4 runs themselves — the heterogeneous substrate may have its transition somewhere else, and the band should bracket it — but with C1's numbers the rule is also computable, in one pass.

**What is built:** `runner.c4_extension` is a pure function of whichever results it is given, and `plan --phase C4` passes it the C4 runs' own results. Planning C2 or C4 for reportable runs is refused while this and OQ-57 and OQ-58 are open (`runner._PHASE_C_BANDS_BLOCKED_BY`), because all three bear on where those legs run. Nothing can reach C4 before C1 has finished in any case.

**What I need:** which results F3 means. (Its "firing fraction > 20%" is OQ-58.)

### OQ-61 — §15 D5(c): which seed at N0 = 5,000? — **ANSWERED 14 Oct 2026 in chat (CLAUDE.md §15): seed 0**

Raised 14 October 2026. D5(c) says "N0 = 5,000 (its reference geometry with D1 thresholds)" and names no seed; (a) uses seed 0. The reference geometry (seed 999) could be read as the run geometry. **Answer:** seed 0; seed 999 only freezes the constants, as always.

### OQ-62 — §15 D5(c): which G is "the N0 = 2,000 crossing"? — **ANSWERED 14 Oct 2026 in chat (CLAUDE.md §15)**

Raised 14 October 2026. **Answer:** the first G on the fine scan with 0.95 <= m_direct < 1.00 and not saturated; else the lowest saturated-or-self-sustaining G.

### OQ-63 — §15 D5(b): what if the interval needs more than 12 runs at step 0.025? — **ANSWERED 14 Oct 2026 in chat (CLAUDE.md §15)**

Raised 14 October 2026. **Answer:** use the smallest multiple of 0.025 that fits in 12 runs.

### OQ-64 — §15 D2: the method for m_direct's interval — **ANSWERED 14 Oct 2026 by CLAUDE.md §15.1 N1: block jackknife, accepted provisionally**

Raised 14 October 2026 (proposed in the session report). Proposal: the delete-one-block jackknife over 10 contiguous blocks, half-width t(0.975, 9) × the jackknife SE, which mirrors the accepted 10-trial m̂ rule. **Answer:** accepted provisionally; the D2 validation decides (see OQ-67).

### OQ-65 — §14 F2, F3 and §13 D3b cannot be applied with m_direct — **ANSWERED 14 Oct 2026 by CLAUDE.md §15.1 N2, N3, N4**

Raised 14 October 2026. m_direct = 1 − pokes/events never reaches 1.00 while pokes are on, and the firing fraction never exceeds 20% (OQ-58), so F3's upper side ("m-hat >= 1.00 or firing fraction > 20%"), F2's fallback ("seed-mean C1 m-hat closest to 1") and D3b's upper stopping arm ("interval entirely above 1.05") no longer meant anything once m_direct became primary. **Answer:** N2 (F3: lowest G m_direct < 0.95; highest G saturated or self-sustaining), N3 (F2 fallback: the 5 grid G whose seed-mean m_direct is closest to 1, excluding saturated runs), N4 (early stopping on m_direct's interval below 0.85, or saturation over the last 2,000 bins).

### OQ-66 — §15.1 N3: "excluding saturated runs" when the seeds disagree at one G — **ANSWERED 16 Oct 2026 by CLAUDE.md §15.1 P4: drop a G if any seed is saturated**

Raised 14 October 2026 while building N3.

**Spec:** "the 5 grid G values whose seed-mean m_direct is closest to 1, excluding saturated runs."

**Problem:** when some seeds are saturated at a G and others are not, two readings differ: (i) leave out every G at which any seed is saturated; (ii) average only the unsaturated seeds at that G (leaving a G out only if all its seeds are saturated).

**What is built:** `runner._f2_fallback` computes both. When they choose the same five values it uses them; when they differ it refuses, naming this question. It only matters if no seed has a C1 window (Stage 1 already FAILS then; the C2 runs are diagnostics).

**What I need:** which reading N3 means.

### OQ-67 — §15 D2 validation: m_direct's interval misses the §15.1 N1 rule by one cell — **ANSWERED 16 Oct 2026 by CLAUDE.md §15.1 P4: accepted for 20,000-bin runs; 5,000-bin intervals indicative only**

Raised 14 October 2026. Data: `reports/d2_mdirect_check.json` (the validation, 100 realisations per cell, as D2 asks) and `reports/d2_mdirect_check_1000_information.json` (1,000 per cell, same settings, information only). Script: `scripts/d2_mdirect_check.py`. h = 2.38 pokes per bin (r_poke 20 × the N0 = 2,000 bin time); lengths are bins after the 10% transient.

| m | bins | bias (100) | coverage (100) | coverage (1,000) | half-width |
|---|---|---|---|---|---|
| 0.90 | 5,000 | −0.00004 | 0.96 | 0.953 | 0.0060 |
| 0.90 | 20,000 | −0.00009 | 0.97 | 0.957 | 0.0031 |
| 0.95 | 5,000 | −0.00030 | 0.95 | 0.944 | 0.0043 |
| 0.95 | 20,000 | −0.00009 | 0.98 | 0.946 | 0.0022 |
| 0.98 | 5,000 | −0.00006 | 0.98 | 0.949 | 0.0027 |
| 0.98 | 20,000 | −0.00008 | **0.89** | 0.941 | 0.0014 |
| 0.99 | 5,000 | −0.00034 | 0.91 | 0.924 | 0.0018 |
| 0.99 | 20,000 | +0.00002 | 0.97 | 0.947 | 0.0010 |
| 0.995 | 5,000 | −0.00003 | 0.91 | **0.869** | 0.0011 |
| 0.995 | 20,000 | −0.00006 | 0.92 | 0.934 | 0.0007 |

- **At 100 realisations (the D2 check): mean coverage 0.944 (≥ 0.93), but one cell at 0.89 (< 0.90). The N1 rule is not met, and I am reporting it as not met.**
- Bias is negligible everywhere: at most 0.0004, against half-widths of 0.0007 to 0.006.
- With 100 realisations a cell's coverage is uncertain by about ±0.02, so I ran 1,000 per cell **as information, without changing any setting**. Mean 0.936; every 20,000-bin cell is at 0.934 or above; the 0.89 cell becomes 0.941. The real shortfall is on short series near m = 1: 0.924 at m = 0.99 and 0.869 at m = 0.995, both at 5,000 bins. There the correlation time (about 1/(1 − m) = 100–200 bins) is not short against a 450-bin block, so neighbouring blocks are not independent and the jackknife underestimates the spread (its SE is 74% of the true spread at m = 0.995).
- A slow-drive table (h = 0.06 per bin) is in both files for information; it has the same pattern, with one cell at 0.81 (m = 0.995, 5,000 bins, 100 realisations).

**What relies on the interval:** nothing yet. The criteria use point estimates. The Phase A2 pilot only reports the interval. §15.1 N4 early stopping (Phase C, C1 and C4) uses it, and only at its lower arm (stop if entirely below 0.85), where coverage is 0.94–0.96.

**What I need:** whether the interval is accepted as it is (for 20,000-bin runs it meets the rule at 1,000 realisations), or what to change. I have changed nothing.

### OQ-68 — Pacemaker points make "self-sustaining" true far below the transition — **ANSWERED 16 Oct 2026 by CLAUDE.md §15.1 P1–P3: pacemakers accepted and reported; network-level tail rule**

Raised 16 October 2026 from Pilot A2 (`reports/PILOT_A2_REPORT.md` §4.1, §6; data `reports/pilot_A2_summary.json`). Nothing was changed.

**Observed** (seed 0): from G = 1.3 at N0 = 2,000, and at G = 1.25 (the lowest value run) at N0 = 5,000, a few points with low thresholds keep firing after the pokes stop, each about once per rest period, while the rest of the network is quiet. At N0 = 5,000, G = 1.25 it is **one point** (θ_i = 0.70, rank 19% from the bottom) firing every 146 steps for all 1,000 tail bins; total firing 0.064% of points per bin. At N0 = 2,000: 19 points at G = 1.3 (mean θ_i 0.66), 68 at G = 1.5 (mean 0.74). Likely mechanism (inferred, not proven): the point's own reverberating wave is still above its low θ_i when its rest period ends.

**Why it matters:** every rule that uses "firing never stops in the undriven tail" now fires on a single point:

- **D5(b)** placed the fine scan at G = 1.275–1.475 (between m_direct < 0.9 at 1.25 and "self-sustaining" at 1.5), below where m_direct reaches 0.95 (about G = 1.70); **D5(c)** was centred on G = 1.3. Both followed the rule exactly.
- **D4:** the span is 0.25 below the highest G with m_direct < 0.85 (1.5) to 0.25 above the lowest saturated-or-self-sustaining G (1.3): **G = 1.25–1.55, which cannot contain a window.**
- **Criterion 2** ("at every G below the window, firing stops within 50 bins") fails at G = 1.3–1.5 on this seed, where m_direct is 0.45–0.82. **Criterion 3** counts those runs as "above" the window.
- G = 1.75 is inside [0.95, 1.00) and not saturated (criterion 1), and is also "self-sustaining" (criterion 3's second arm).

**Options, for the design session (none chosen):** (i) keep the rules: on this seed criterion 2 would fail; (ii) count a run as self-sustaining only if its tail activity is network-level — e.g. above some share of points or of the ceiling, which would itself be a new threshold to declare; (iii) use saturation alone as the upper anchor in D4 and D5 (the information-only grid in the report: 26 values, one over 25, on a weak slope estimate); (iv) look at the physics (the pacemakers come from A3 as amended by D1). Before any grid, a fine scan of G = 1.5–2.0 would measure the slope where m_direct crosses 0.95 (about 25 min at N0 = 2,000).

**What I need:** how "self-sustaining" is to be read (or changed) in criteria 2 and 3, D4 and D5, and whether to run the G = 1.5–2.0 fine scan.

### OQ-69 — D4 with the network-level tail rule cannot bracket the window — **SUPERSEDED 18 Oct 2026 by CLAUDE.md §15.2 T1, T7, T9 (window redefined by undriven-tail behaviour)**

Raised 16 October 2026 from the fine scan (`reports/FINESCAN_2026-10-16_REPORT.md` §3, §6; data `reports/finescan_2026-10-16_summary.json`). Nothing was changed.

**Rule:** the grid spans from 0.25 below the highest G with m_direct < 0.85 to 0.25 above the lowest saturated-or-self-sustaining G, self-sustaining at network level (P2).

**Observed (seed 0, N0 = 2,000):** highest G with m_direct < 0.85 = 1.55; lowest network-self-sustaining G = **1.5** (22 pacemakers and a few other points keep more than 20 distinct points firing in every 10-bin stretch); every G from 1.6 up is self-sustaining. Span = **1.30–1.75**. The window (criterion 1) is **1.65–1.975** at N0 = 2,000 and **1.50–1.80** at N0 = 5,000, so the span ends inside it at both sizes: a grid on it has no G above the window, and criterion 3 would be vacuous.

**Options (for the design session; none chosen):** A — D4 as written (13 values; criterion 3 untestable); **B — saturation alone as D4's upper anchor** (22 values: 1.30, 1.35, 1.40; 1.425–1.70 step 0.025; 1.75–2.00 step 0.05; 2.25; brackets both windows, 8 and 11 values inside them); B′ — B plus 1.15 and 1.25 (24 values) for margin at N_max. I recommend B (or B′).

**What I need:** which option, or another rule.

### OQ-70 — Criterion 2's tail test fails just below the window because of pacemakers — **SUPERSEDED 18 Oct 2026 by CLAUDE.md §15.2 T1–T3 (tail tests count only non-pacemaker activity)**

Raised 16 October 2026 from the fine scan (report §4).

**Rule:** criterion 2: at every G below the window, a network-quiet stretch (at most 1% of N0 distinct points in 10 bins) begins within 50 bins of the pokes stopping.

**Observed (seed 0):** at N0 = 2,000 the tail test holds up to G = 1.45 and fails at 1.475, 1.5, 1.525, 1.55, 1.575, 1.6 and 1.625 (onsets 86, never, 55, 56, 111, never, never); at N0 = 5,000 it fails at 1.45 (never). Just below the window there are 13–94 pacemakers at N0 = 2,000 and 73 at N0 = 5,000 — more than the allowance of 20 and 50 points — each firing about every 5 bins. So on this seed criterion 2 would fail at both sizes, whatever grid is chosen. (I read "within 50 bins" as an onset of at most 50 bins; no onset observed lies at exactly 50, so the reading changes nothing here.)

**What I need:** confirmation that this is the intended effect of P2 (a criterion that pacemakers just below the window can fail), or a different tail test. Nothing is changed meanwhile.

### OQ-71 — Pacemakers near the edge are mostly small self-sustaining groups, not lone points — **ANSWERED 19 Oct 2026 by CLAUDE.md §15.3 U1: all activity counts; nothing removed**

Raised 19 October 2026 while validating the own-echo test (§15.2 T2). Data: `reports/layout_validation_N2000_2026-10-18.json` (and the N0 = 5,000 file when it finishes); report `reports/T_ITEMS_2026-10-19_REPORT.md`.

**Observed (seed 0, N0 = 2,000):** the layout's own-echo test predicts 1–4 lone pacemakers at G = 1.3–1.65, against 6–167 observed (§15.1 P3); hits 1–3, false alarms 0–2. It is accurate for lone points (a test confirms it matches the real dynamics point by point), but lone points are a small minority. Made the only excitable points, with everything else passive, the observed pacemakers keep one another firing: 5 of 6 at G = 1.3, 20 of 22 at 1.5, 20 of 21 at 1.575. They are neighbours on the thread graph. So they are small groups, typically 20–60 points including the points they trigger.

**Added the same day — N0 = 5,000 and a forced-start test** (`reports/layout_validation_N5000_2026-10-18.json`, `reports/forced_start_2026-10-19.jsonl`; report §3):
- At N0 = 5,000 the test predicts 1–13 lone pacemakers per G near the edge, with 1–10 false alarms; observed 1–175.
- Struck once, the observed pacemakers there mostly do **not** sustain, even as a group (0 of 22 at G = 1.4). With a forced rhythmic start they do (16 of 22).
- At N0 = 2,000 it is the other way round at G = 1.3: 5 of 6 sustain after a single strike, 0 of 6 after a forced start.
- At N0 = 5,000, G = 1.25 the one observed pacemaker sustains in the run but in neither test, while the test's false alarm sustains when forced yet never forms in the run.

Whether a pacemaker (or group) forms depends on how its firing starts, so a layout test made before the run cannot reproduce the observed set.

**Why it matters:** the draft tail test removes only lone pacemakers. The groups stay in and can keep more than 1% of N0 distinct points active (20 at N0 = 2,000), so a G whose spreading activity has faded can read "holds" or "slow fade". On the N0 = 2,000 data the draft gives: dies up to 1.475 and at 1.525; slow fade at 1.5, 1.55 and 1.575; holds from 1.6. The window is therefore not contiguous. With the observed pacemakers removed instead (not a layout test): dies to 1.55, slow fade 1.575–1.625, holds from 1.65. At N0 = 5,000 the draft gives dies up to 1.40 and holds from 1.45, with no slow-fade value on the 0.05 scan. With the observed pacemakers removed it gives dies to 1.45, slow fade at 1.5, holds from 1.55.

**Options (for the design session; none chosen):** (i) keep T2 as written and accept that groups count as network activity; (ii′) remove the pacemakers observed in each run's own tail by the declared P3 rule (decided from the run, not before it; gives the clean bands above); (ii) extend the layout test from single points to groups — for example, every point whose threshold-to-G ratio is low enough to take part, made excitable together with the rest passive, and the members that keep firing removed. That needs a declared criterion for "low enough", or an iteration that removes only points that cannot fire without the rest; (iii) separate local from spreading activity in the tail by spatial extent — a connected cluster of firing points no bigger than an island bound. With the bound at P2's 1% of N0 this does not separate them at N0 = 2,000, because the groups are connected clusters of about 20–60 points; any other bound is a new number.

**What I need:** how groups of pacemakers are to be treated.

### OQ-72 — The decision table does not settle overlapping outcomes — **ANSWERED 20 Oct 2026 by CLAUDE.md §15.5: (a)–(d) confirmed exactly as the evaluator applies them** (`PREREGISTRATION.md` §4; `sage/criteria.py`)

Raised 19 October 2026 while building the criteria evaluator (§15.4 S3). Report: `reports/SIGNOFF_PREP_2026-10-19_REPORT.md` §3.

The decision table's rows can apply at the same time, and it does not say which wins. Readings built into the evaluator (`criteria.VERDICT_PRECEDENCE`):
- **(a)** One criterion fails for every seed while another has seeds that disagree, is UNDERPOWERED or cannot be evaluated → **FAIL**.
- **(b)** The control passes 1, 2, 3 and 5 for every seed while an excitable criterion fails → **INVALID**.
- **(c)** The control passes 1, 2, 3 and 5 for one or two seeds only → **INCONCLUSIVE** (seeds disagree on criterion 6); INVALID only if all three.
- **(d)** At N_max, where only a band of the grid is run, the window is criterion 1's definition applied to the band, which must be contiguous and bracketed; otherwise criterion 4 cannot be evaluated.

**What I need:** confirm (a)–(d), or what to change. The sign-off (S4) waits for this.

### OQ-73 — A run whose avalanche fit is impossible: "cannot be evaluated" (§4) or "pass test does not hold"? — **ANSWERED 26 Oct 2026 by CLAUDE.md §15.7: option (A)** (`measure.fit_avalanche_sizes`; `criteria.criterion_5`)

Raised 26 October 2026, after round 2 of Phase C. The 3 C2 linear scaled runs (`2026-10-22T154921Z_C2_linear_scaled_s1`, `_s2`, `2026-10-22T154922Z_C2_linear_scaled_s3`) stepped all 24,222 bins, then crashed in finalisation at G = 1.00 (the first scaled G) with `ValueError: No data points in defined range of the distribution.`

**Cause, from the saved data.** Not too few avalanches (877–915 each) but too small ones: in seeds 1 and 3 at G = 1.00 every control avalanche has size 1, 2 or 3 (874 of 915 and 829 of 877 have size 1). With only 3 distinct sizes, `powerlaw` 2.0.0 cannot choose x_min: its search returns NaN, the fit is left with no data, and reading alpha raises. Seed 1 and 3 crash on the run's own size fit (the duration fit would crash the same way); seed 2 crashes on one of its 20 surrogates at G = 1.00. Every other G of the three runs fits.

**The conflict.** The instruction of 26 Oct 2026: record "not fittable (too few avalanches)" and *treat the criterion-5 pass test as not holding for that run*, with no rule change; stop if the frozen text does not cover the case clearly. `PREREGISTRATION.md` §4 (frozen) covers it differently: "A criterion cannot be evaluated (runs incomplete, **fit impossible**, range too short to test) → **INCONCLUSIVE**". The evaluator as signed off applies that: a run criterion 5 needs without a fit → criterion 5 "cannot be evaluated". (For surrogates and power-check samples the code already counts a sample without a fit as not passing.)

**Not only the control.** 6 excitable C2 runs already have fewer than 50 avalanches and are recorded "not fitted": seed 2 at 1.4625 and 1.475; seed 3 at 1.4375, 1.45, 1.4625, 1.475. Seed 2's 1.4625 is the neighbour above its C1 window, so criterion 5 for seed 2 depends on this reading.

**Options (none chosen):**
- **(A) As the frozen §4 and the evaluator stand.** The crash becomes the existing "not fitted" record with its reason ("not fittable: only 3 distinct sizes"); a run criterion 5 needs without a fit makes criterion 5 cannot be evaluated; a surrogate or power-check sample without a fit counts as not passing, as now. No rule or evaluator change.
- **(B) The instruction as written.** A run without a fit counts as "pass test does not hold", in the evaluator too. This changes how §4 is applied after Phase C results exist (§9).

**Effect on this campaign: none on the verdict.** Read-only preview under both readings (not the official evaluation; the 3 runs are missing): **FAIL**, because criterion 4 fails for every seed — at N_max = 10,000 no seed has a slow-fade value (seed 1 dies at 1.30, holds from 1.35; seeds 2 and 3 die to 1.35, hold from 1.375). Seed 2's criterion 5 is "cannot be evaluated" under both: (A) fit not possible at 1.4625, (B) power check not computed at 1.4625. Criterion 6 holds for every seed under both (the control has no C1 window, so C2 linear is never consulted).

**After the answer:** fix in `measure.fit_avalanche_sizes` (one place: the run's sizes, durations, surrogates and power-check samples all go through it); tests; re-finalise the 3 runs from their saved data (`finalise_run` reads only saved series, events and the seed, so the result is what a fresh finalisation gives; about 10–15 min per run); then C2 planning adds its next bracket round: the highest band G (1.475) does not hold for seeds 1 (dies) and 2 (slow fade), so 1.4875 and 1.50 × 3 seeds = 6 runs, about 51 min each (about 2 h with 3 at once).

**What I need:** (A) or (B), or another treatment.

---

## 8b. Stage 2a — live questions (raised 28 October 2026)

Raised while building A6 (self-steadying, `STAGE2_SPEC.md` §2) and proposing its numbers. Details and arithmetic: `reports/STAGE2A_PROPOSAL_2026-10-28.md`. A6 is built and tested but may be switched on in dev runs only, so nothing reportable depends on these answers yet.

### OQ-74 — One target for all sizes, or one per size? — ANSWERED 28 Oct 2026: (a), §10.25

The instruction: one shared target for all points, chosen so that m ≈ 1 − (total poke rate) / (N × target) = 0.975, with the arithmetic at 2,000, 5,000 and 10,000 points. With the poke rate fixed by A5 (20 per time unit at every size), that equation gives a **different target at each size**: target = 40 × 20 / N = **0.40, 0.16 and 0.08** firings per time unit at N = 2,000, 5,000 and 10,000. A single number for every size cannot give 0.975 at all three.

- **(a) One target per size** (shared by every point of a run): 0.40 / 0.16 / 0.08. Prediction m = 0.975 at every size. Each input point's poke rate is then about 1/5 of the target at every size (target ≈ 4.5–5.1 × the poke rate per input point), so input points do not go deaf. **Recommended.**
- **(b) One target for all sizes**, e.g. 0.16 (the 5,000 value): predicted m = 0.9375, 0.975, 0.9875. At 2,000 the target is only about 1.9 × an input point's poke rate.
- **(c) One target, with the poke rate scaled with N**: changes A5's number, which the 28 Oct decisions keep unchanged. Not available without a decision.

**What I need:** (a), (b) or another reading.

### OQ-75 — Does Stage 2a need a linear-mode control with A6? — ANSWERED 28 Oct 2026: no, §10.25

A6 is built for `excitable` mode only; the config and the kernel refuse it in `linear` mode. In linear mode an "event" is an upward crossing, and A6 acting on events would break the exact G-scaling the Stage 1 control relies on (§14 F1), so one scaled run could no longer stand in for every G. The 28 Oct decisions name the comparison as "Stage 1 = A6 off". **What I need:** confirm that Stage 2a has no linear-mode A6 control (the comparison is A6 off), or say what the control should be.

### OQ-76 — The form of "rises a little / falls a little" — ANSWERED 28 Oct 2026: (a), §10.25

Built, for dev runs: **proportional and relative**, θ_i ← θ_i · (1 + (dt/τ_θ)(r_i − r*)/r*). Reasons: (1) in steady state the time-average of (r_i − r*) is zero, so each point's **mean** rate equals the target exactly (unless the floor or ceiling holds it), which is what the m ≈ 0.975 prediction assumes; (2) relative steps make the rule look the same at every starting G: since the substrate is linear in the strike A = G·θ, only θ_i/G matters, and a relative rule moves θ_i/G identically from every start.

Its cost: it is not symmetric. A silent point falls at most at the rate 1/τ_θ, but a point firing k times the target rises at (k − 1)/τ_θ; the fastest possible firing is 4.1 / 14.2 / 36.1 × the target at 2,000 / 5,000 / 10,000 points.

Alternatives:
- **(b) fixed-size steps by sign**, θ_i ← θ_i · (1 ± dt/τ_θ): symmetric and bounded, but it settles where a point's rate is above target half the time (the median), not where the mean equals the target, so the m prediction is no longer exact.
- **(c) proportional but additive** in units of nominal θ: not the same at every starting G.

**What I need:** confirm (a), or choose (b), (c) or another form.

### OQ-77 — Mechanics of the update — ANSWERED 28 Oct 2026: 1–4 confirmed, §10.25

Built as follows; each is a choice the decisions do not state:
1. The update runs once per step, right after the firing decision, and the new threshold is used from the next step.
2. The running average is exponential (the newest firing counts most, old ones fade with timescale τ_rate), measured in firings per time unit.
3. It starts at 0: a point begins with no firing history. Because τ_rate is far shorter than τ_θ, this start moves no threshold by more than about τ_rate/τ_θ (0.25% at the proposed numbers).
4. A blocked poke (the point was resting) is not a firing and does not count.

**What I need:** confirm 1–4, or say what to change.

### OQ-78 — The speed, the averaging window, the floor and ceiling, and the cost of settling — MEDIUM (the A6 numbers) — OPEN: not approved 28 Oct 2026; numbers stay unlocked — ANSWERED 7 Nov 2026 (§10.40): numbers approved (target 0.45); settling 2 τ_θ

Proposed, not locked (reasons in the report, §2): τ_θ = 10,000 time units at every size; τ_rate = 25 time units; floor 0.25 × θ and ceiling 4 × θ.

The conflict to decide: a slow rule moves little in the tail, but takes long to settle. At τ_θ = 10,000 a silent point's threshold falls 2.4% / 1.7% / 1.4% in the 2,000-bin tail at 2,000 / 5,000 / 10,000 points (the requirement is "a few percent"). The dev runs (report §3, at 40 × the proposed speed) show the network rate and the per-point thresholds settle in about **1 τ_θ**; the proposed settling phase is 2 τ_θ: 168,000 / 228,000 / 293,000 bins, about 1.8 h / 9.7 h / 28.7 h per run at the Phase C speeds, about 121 h for the 27-run rule book (report §2(e) gives cheaper options at about 65 h).

**What I need:** approve or change the four numbers and the settling phase, and decide how settling is to be paid for (longer runs, a faster τ_θ with more drift in the tail, or another option in the report).

### OQ-79 — The settled state alternates; no slow fade was seen — MEDIUM (the rule book) — OPEN: design session reading 28 Oct 2026 (§10.25); real-speed test first — CLOSED 7 Nov 2026 (§10.40): superseded by B2

Dev runs only (2,000 points, layout seed 0, settling at 40 × the proposed speed; report §3.4). From all three starts, A6 brings the rate to the target and the thresholds to the same state, but that state **alternates**: about 40% of the time network-wide rhythm (period about 6 bins, about 230 firings per bin, 96% of all firings), the rest near-silence (about 6.5 per bin). During rhythm every threshold rises until it stops; during silence they fall until a poke restarts it. The tail then **dies** (pokes stopped in silence: all three main runs) or **holds**, saturated (pokes stopped in rhythm: the follow-up check, both runs). No slow fade appeared. This matches Stage 1's cliff: the substrate has no stable level between dying and self-sustaining, and A6 moves it back and forth across the cliff.

Nothing was changed in response. Untested: the proposed speed itself (the cycle would be about 40 × longer if it scales with τ_θ), other layouts, 5,000 and 10,000 points.

**28 Oct 2026, real-speed test** (dev only; `reports/STAGE2A_REALSPEED_2026-10-28.md`): the alternation persists at τ_θ = 10,000 with no speed-up. From all three starts: rhythm about 31% of the time (97% of firings), cycle about 11,000 bins = 0.13 τ_θ (not 40 × the preview's 0.25 τ_θ); per-point rates 0.89–1.15 × target (5–95%), floor and ceiling never reached; cycle-averaged mean θ/G 0.53 for every start. Tails from 5 stops per start: 12 of 15 fell in silence and died at once; 2 fell in rhythm and held (every point a pacemaker); 1 fell in rhythm and is classed slow fade by the Stage 1 rule, though it was full-strength rhythm for about 1,000 bins and then a collapse. Frozen-threshold diagnostic: at 11 of 15 threshold sets the network stays in whichever state it starts in (two stable states); at 3 only rhythm survives, at 1 only silence. Nothing was changed in response.

**What I need:** whether to (a) lock the rule book as drafted and run it (P3 and P4 would probably fail; a FAIL is a valid result), (b) first decide how the rule book treats alternation (e.g. how many stop times per run), or (c) send the finding to the design session before anything is locked. I recommend (c). Any change to A6 itself (its target or form) after seeing these runs would need to be stated openly as such, since choosing numbers after seeing results is what §1 rule 4 forbids.

---

### OQ-80 — B1: does a calming point's own strike still excite? — ANSWERED 29 Oct 2026: no strike, §10.27

The message says what a calming firing adds (reached points made harder to fire) but not whether its strike stops exciting. **Built (literal reading): the strike is unchanged and still excites**; the calming is added on top. With raise 0.5, a reached point's threshold rises by half at the moment the strike reaches it, so most of the strike's excitation at those points is cancelled. The alternative, calming points sending no excitation at all (closer to inhibitory neurons, which do not excite), is a one-line change. **What I need:** keep the literal reading, or switch.

### OQ-81 — B1: what "reaches" means, and with B2 on — ANSWERED 29 Oct 2026: as built, §10.27

Built (`STAGE2_SPEC.md` §7.1): measured from the calming point's lone strike through the passive substrate, first crossing of `reach_amplitude` × θ. One all-or-none raise per reached point per firing, raises add. **With B2 also on,** the reach is still computed at full strike strength, not scaled down by the tired resource (that would need a reach per thread). **What I need:** confirm, or say otherwise.

### OQ-82 — B2: one resource per thread, shared by both hosts — ANSWERED 29 Oct 2026: as built, §10.27

"Each thread carries a resource": built literally, one r per thread, used up by firings of either host. Poked firings count. The alternative, one resource per thread end (each host tires only its own end, closer to a synapse), is a small change. **What I need:** confirm or switch.

### OQ-83 — The bistability test as built — ANSWERED 29 Oct 2026: as built, §10.27

The test needs choices the message leaves open (`STAGE2_SPEC.md` §7.4): how the rhythm start is made (Stage 1 rhythm waves at G = 3.0, scaled to G); the driven length (2,000 bins); the end-state rule (the 28 Oct rhythm definition over the last 500 bins); the coarse grid (G 1–10) and the refinement (3 values per interval where an outcome changes). All are declared before any sweep. **What I need:** confirm, or change before the sweeps run.

### OQ-84 — The compute plan is over 1 hour — ANSWERED 29 Oct 2026: Part 1 approved, §10.27

Measured on this laptop:
- the reach cache for B1 (once per layout): about 20 minutes;
- one G of the bistability test (both starts, with tails): about 1–2 minutes.

| Part | What | Estimate |
|---|---|---|
| 1 | reach cache; sweeps of none (plain Stage 1, for comparison), B1, B2, B1+B2 at the proposed numbers | about 1.5–2.5 h |
| 2 | the 12 half/double variants (B1: 4 numbers × 2, B2: 2 × 2), each on 5 coarse G around its proposed setting's transition plus refinement | about 2–3 h |
| 3 | one A6-on real-speed run (2 τ_θ) with the best candidate, plus 5 tails | about 45 min |

Total about 4–6 hours. **What I need:** approval, and when (daytime blocks; the script resumes a sweep from its saved results).

### OQ-85 — Part 1's baseline has no two stable states: how to test that B1/B2 remove them — ANSWERED 29 Oct 2026: option 1, §10.28

Part 1 (`reports/STAGE2A_B1B2_PART1_2026-10-29.md`): with the Stage 1 thresholds, plain Stage 1 ended in the same state from both starts at every G. So did B1, B2 and B1 + B2. The two stable states of 28 Oct appeared only with thresholds A6 had shaped. Part 1 therefore cannot show removal. Suggestions:
1. **Both 2 and 3 below** (about 1.25 h, overnight is fine). *Recommended:* 2 isolates the mechanism on exactly the thresholds that were bistable; 3 tests what matters in the end, whether A6 settles.
2. **Frozen test on the 28 Oct A6-shaped thresholds:** the 15 saved threshold sets (3 G × 5 stops), with B1 + B2 on, from silence and from rhythm, 5,000 bins each, as in the 28 Oct report §4 (about 30 min). Reason: a direct before/after on the same thresholds.
3. **Part 3 as planned, plus the frozen test at its own 5 stops:** one A6-on real-speed run with the candidate (OQ-86), then frozen two-start runs at its settled thresholds (about 45–60 min). Reason: it shows whether A6 still swings and whether its own thresholds are bistable.

Each needs a small dev-only script addition (loading thresholds from a 28 Oct snapshot into a run with mechanisms on; a frozen two-start step in `a6`), with tests.

### OQ-86 — Which candidate for Part 3 — ANSWERED 29 Oct 2026: option 3, §10.28

Suggestions:
1. **B1 + B2.** *Recommended:* the gentlest ramp (1.4× activity per 10% G), the two starts agree across the whole slow-fade band, and activity never nears the ceiling.
2. **B2 alone.** Reason: one mechanism instead of two (less authored), and a ramp almost as gentle (1.5×).
3. **B1 + B2 and B2 alone, both** (about +45 min). Reason: shows whether B1 adds anything once A6 is on.

### OQ-87 — Shape of Part 2 (the ×0.5 / ×2 variants) — ANSWERED 29 Oct 2026: option 1, wait for Part 3, §10.28

As planned, Part 2 varies B1's 4 numbers alone and B2's 2 numbers alone (12 sweeps, about 4 h overnight). Suggestions:
1. **Wait for Part 3; then vary the chosen candidate's own numbers, one at a time, with the other mechanism on** (for B1 + B2: the same 12 variants, about 4 h). *Recommended:* if A6 still swings with the candidate, number sensitivity no longer matters, which saves 4 h; if it settles, this tests the setting that would be used.
2. **Run Part 2 as planned now, overnight.** Reason: B1 and B2 each get a clean sensitivity map, whatever Part 3 shows.
3. **Only B2's 4 variants now** (about 1.3 h). Reason: B2 does most of the work, and it is the cheapest useful map.

G values for any of these: the Part 1 coarse grid plus automatic refinement, as in Part 1. Reason: the edge moves by setting (1.5 to 2.6 in Part 1), so a fixed fine grid could miss it.

### OQ-88 — Which candidate goes forward to Part 2 — ANSWERED 29 Oct 2026: option 1 (B2 alone), §10.29

Part 3 (`reports/STAGE2A_B1B2_PART3_2026-10-29.md`): with B1 + B2 and with B2 alone, A6 no longer swings; both settle at one steady level, and no threshold set tested held two states. B2 alone settled faster (about 25,000 bins against 55,000), reached the target rate (0.99 against 0.90), had no points at the floor (12 with B1 + B2), and more points within 10% of target (83% against 64%). Suggestions:
1. **B2 alone: its 4 variants (×0.5 and ×2 of its 2 numbers), Part 1 style sweeps plus one A6-on run at each variant.** About 1.3 h of sweeps plus about 4 h of A6 runs, overnight. *Recommended:* it did the job with one mechanism and 2 numbers instead of 6 (less authored), and no worse on any measure.
2. **B1 + B2: its 12 variants, as OQ-87 option 1 planned** (about 4 h of sweeps; A6-on runs on top). Reason: B1 + B2 is the one already re-tested on the 28 Oct thresholds.
3. **Both, B2 first.** Reason: shows whether B1 adds robustness that B2 lacks, at about twice the cost.

Also, whichever is chosen: **re-test the 28 Oct thresholds with B2 alone** (30 frozen runs, about 25 min). Reason: the before/after on the bistable thresholds exists only for B1 + B2.

### OQ-89 — The settled state keeps itself going without pokes — ANSWERED 29 Oct 2026: options 1 and 3 with B2 alone, plus the group question, §10.29

All 10 Part 3 tails hold. After the pokes stop, activity stays at 80–94 firings per bin for 2,000 bins. By the Stage 1 tail rule that is above the edge; by m_direct (0.978–0.981) it is inside the 0.95–1.00 band. Pokes are about 2% of firings, so A6 can reach its target only with a network that nearly sustains itself. Suggestions:
1. **Measure how far above the edge it sits: frozen tails at each run's settled thresholds scaled by ×1.05, ×1.1, ×1.2, ×1.4**, until the tail stops holding (about 20 runs of 2,000 bins, about 15 min). *Recommended:* it turns "holds" into a distance; a small distance would mean A6 sits just above the edge.
2. **Take it to the design session as is**, together with OQ-79. Reason: whether "holds at target rate" is acceptable is a rule-book decision, not a measurement.
3. **Re-run Part 3 with a lower A6 target** (for example 0.2), to see whether a lower target settles at slow fade rather than holds (about 1 h). Reason: it tests whether the target itself forces self-sustained activity. This changes an unlocked A6 number, so it needs approval.

### OQ-90 — B1 + B2 had not fully settled by 2 τ_θ — ANSWERED 29 Oct 2026: option 1, leave it, §10.29

With B1 + B2 at the end of Part 3, the thresholds were still falling slightly (0.3% per 10,000 bins, slowing), the network rate was 0.90 of target, and 12 points sat at the floor, several barely firing. Suggestions:
1. **Leave it; decide after OQ-88.** *Recommended:* if B2 alone goes forward, this does not matter.
2. **Resume the run for 1 more τ_θ** (84,000 bins, about 30 min). Reason: shows where it ends up.
3. **Check whether calming holds the floored points down:** count the calming raises each one gets (analysis only, a few minutes). Reason: explains the floor without new runs.

### OQ-91 — Which B2 numbers go forward — ANSWERED 30 Oct 2026: option 1, keep the base numbers, §10.30

30 Oct night (`reports/STAGE2A_B2_NIGHT_2026-10-30.md` §5):
- **None of the four half / double settings brought back two stable states**, in the A6 runs, the frozen tests or the sweeps.
- **Weaker tiring** (use 0.25, or recovery 1.5): settles faster (within 10,000 bins), steadier, every tail holds.
- **Stronger tiring** (use 1.0, or recovery 6): settles slowly (65,000–90,000 bins), the rate is below target (0.95, 0.88), and some tails fade.

Suggestions:
1. **Keep the base numbers (use 0.5, recovery 3).** *Recommended:* the result that matters (no swing, no two states) holds at half and double of both. The base settles within 25,000 bins at the target rate. Moving them gains nothing that matters.
2. **Take recovery 1.5.** Reason: fastest and steadiest settling, rate 1.00, 79% of points within 10% of target.
3. **Decide after OQ-92.** Reason: if the target changes, the best tiring numbers may change with it.

### OQ-92 — The A6 target decides which side of the edge the network settles on — HIGH (the rule book; joins OQ-79) — WORK DONE 30 Oct second night (`reports/STAGE2A_RESPONSE_2026-10-30.md`); carried on as OQ-94 to OQ-96

30 Oct night §2–§3:
- **Target 0.4:** the settled state holds without pokes, but raising every threshold by 5–10% makes it collapse within 300–1,700 bins, and by 20% it dies within 10 bins (4 of 5 stops).
- **Target 0.2:** it settles exactly on target (48 firings per bin, m_direct 0.956), and no tail holds: 3 slow fades (quiet after 159–405 bins) and 2 die.
- **Throughout:** still no two stable states.
- **The slow fades are delayed collapses,** not gradual declines.

Suggestions:
1. **Take both results to the design session with OQ-79.** *Recommended:* which side of the edge the settled state should sit on, and whether a slow fade that is a delayed collapse counts as "at the edge", are rule-book decisions. The measurements now give both cases.
2. **Find the target where the tails change from fade to hold:** targets 0.25, 0.3, 0.35, one A6 run each with tails (about 2 h each; 3 at once, about 2 h in all). Reason: it turns "between 0.2 and 0.4" into a number.
3. **Repeat the ladder with 5 tails per cell from slightly different moments** (about 30 min). Reason: one tail per cell gave erratic collapse times (×1.1 sometimes outlasted ×1.05), so the 5–10% distance is rough.

### OQ-93 — Is the hum the same group repeating? — ANSWERED 30 Oct 2026: option 1, accepted, §10.30

As asked, the share of tail firing from points that fired in the last 100 driven bins is 100% everywhere. Every point fires in any 100-bin window, so it cannot tell. From the same saved counts (no new runs, 30 Oct night §4):
- the 25% of points busiest just before the stop carry only 25–26% of the tail;
- within a tail, which points are a little busier stays moderately stable (r about 0.5, early vs late 500 bins).

So the hum is the whole network, almost evenly, with a mild lasting ordering. Suggestions:
1. **Accept this answer; no more work.** *Recommended:* the answer is clear and needs no new runs.
2. **Use longer windows** (1,000 driven bins before each stop against the whole tail), by replaying from the saved stops (about 40 min). Reason: a firmer per-point measure of who stays busier.
3. **Check whether the slightly busier points share a place, a region or a high thread count** (analysis only, a few minutes). Reason: it would show whether the mild ordering comes from the wiring.

### OQ-94 — Which layer of the response defines the edge; and what "gone" means for a difference — ANSWERED 30 Oct 2026: option 1 (the averaged amount, 200 bursts); "gone" fixed, §10.31

30 Oct second night (`reports/STAGE2A_RESPONSE_2026-10-30.md` §3):
- **Which points fire (the pattern):** in all 55 twin pairs where the burst fired, the difference reached every point (half of them within 16–113 bins) and stayed at the level of two unrelated moments. It was never gone, at any target and any burst size, even a single poke. The network is chaotic.
- **How much fires (the amount):** a burst's extra firings are back near zero within about 3–5 bins at every target. Whether a small part lingers after that is not measured: once the twins drift apart, 5 bursts per cell leave noise of about ±30 firings per bin.
- **A flaw in the rule as built.** "Gone" took the first quiet stretch, as the Stage 1 tail rule does. A small burst's difference starts below the limit, so it was labelled "dies at bin 0". For a difference, the reading that works is "gone for good": quiet from some bin to the end. This should be fixed whatever is chosen below.

Suggestions:
1. **Define the response by the amount (the average extra activity), and measure it with many bursts:** 200 bursts of 25 pokes at targets 0.35 and 0.40, 300 bins each (about 1 h). *Recommended:* the pattern is "runaway" for every setting tried, so it cannot locate an edge; the amount can fade fast, slowly or not at all. 200 bursts bring the noise down to about ±1–2 per bin over 100-bin windows.
2. **Take both layers to the design session as they stand.** Reason: which layer the rule book means by "the response" is a design choice, and chaos is now a measured fact it has to take into account.
3. **Use a middle layer: the regional pattern** (each region's activity over 10-bin windows). Gone when the burst's change stays within the background's own variation (analysis of saved data, a few minutes). Reason: it asks whether the burst changes what the network does where, without asking about single points.

### OQ-95 — Which target gives a background that never goes out on its own — ANSWERED 30 Oct 2026: option 1, target 0.40, §10.31

30 Oct second night §2. Tails that hold without pokes (of 25 per target): 0 at 0.25, 3 at 0.30, 18 at 0.35, 24 at 0.40. At every target the background is low (14–24% of the ceiling) and evenly spread (no silent points, regions within 6%). Suggestions:
1. **Target 0.40 at 2,000 points.** *Recommended:* the only target tried that nearly never goes out (24 of 25), and it is the proposed number already.
2. **Try 0.45 and 0.50** (two runs side by side, about 2 h, with the same tails). Reason: the 30 Oct ladder put 0.40 only 5–10% above the edge, and 1 tail in 25 still faded.
3. **Accept 0.35 if going out now and then is acceptable** (18 of 25 hold). Reason: a lower background, closer to the edge.

### OQ-96 — The target across sizes — ANSWERED 30 Oct 2026: option 1, the same per-point target; check at 5,000 points, §10.31

At 2,000 points, A6 holds every point near its own target and the pokes make about 2% of all firing. So the pokes no longer set the level, and the reason behind OQ-74's 1/N0 scaling (keeping the pokes' share fixed) does not carry over. Suggestions:
1. **The same per-point target at every size, then check it at 5,000 points:** one A6 run plus tails (several hours at 5,000, overnight). *Recommended:* the background is a per-point property here, so the per-point target is what should carry over; the check shows whether it does.
2. **Keep OQ-74's scaling (target ∝ 1/N0: 0.16 at 5,000, 0.08 at 10,000).** Reason: keeps the predicted m fixed. But 0.25 already went out at 2,000, so scaled-down targets risk a background that goes out.
3. **Measure the lowest target whose tails hold, separately at each size.** Reason: no assumption is needed. Cost: several overnight runs per size.

### OQ-97 — The measured response to a poke does not linger — ANSWERED 4 Nov 2026: options 1 + 3 (lingering reported, not required; per-region activity report-only — see OQ-99), §10.32

2 Nov night (`reports/STAGE2A_NIGHT_2026-11-02.md` §2):
- each poke that fires gives itself plus about 1.3 more firings within 3 bins;
- then the network fires about as much less over bins 4–19, so the net is zero by bin 20 (1 and 5 pokes);
- nothing later repeats between the two halves of the bursts; anything lingering must be smaller than about 4–5 firings per bin to have gone unseen.

The direction asks that a poke's extra activity "spread, linger, and slowly fade". It spreads in which points fire (chaos), but in amount it is over within about 20 bins. Suggestions:
1. **Take it to the design session as it stands.** *Recommended:* whether a fast peak-and-dip meets "linger and slowly fade", or whether the rule book only needs "returns, no runaway", is a design call. Under every T_return suggested in the draft, this response returns.
2. **Test larger bursts** (25 and 100 pokes, 200 each, 300 bins; about 1 h). Reason: a larger burst may excite a slower part that small ones cannot show above the noise.
3. **Look for lingering in a coarser pattern** (each region's activity, from the saved runs; analysis only, minutes). Reason: the amount can be back while where the activity sits has changed.

### OQ-98 — Which band, and how to guard against chance windows — ANSWERED 4 Nov 2026: option 1, §10.32 (its level: OQ-101)

2 Nov night §2.2–§2.3. The return time depends on both the band and the rule:

| | 1 poke | 5 pokes |
|---|---|---|
| literal background band | bin 0 | bin 190 |
| burst-to-burst 95% interval | bin 60 | bin 200 |
| counting only excursions both halves show | never out | bin 10 |

- **The literal band** (the spread of an average of 200 differences between unrelated moments) is about ±5 firings per bin, wider than the whole response.
- **The late excursions are single chance windows.** There are 30 windows, and the ripple ties neighbours together; none of those windows repeats in both halves.

Suggestions:
1. **The burst-to-burst interval, with an excursion counting only if both halves show it on the same side.** *Recommended:* it measures the response against its own noise, needs no tuned number, and gave the sensible answer here (5 pokes back from bin 10, 1 poke never out).
2. **The literal background band, with the same split-half guard.** Reason: it is the literal reading of "the background's natural spread". But it cannot see a 1- or 5-poke response at all.
3. **The burst-to-burst interval, Bonferroni-corrected for 30 windows** (99.83%). Reason: the standard guard, but one more number to declare.

### OQ-99 — Per-region activity after a burst is not in the saved runs — ANSWERED 4 Nov 2026: option 1 (re-run the bursts with regions recorded), §10.33; built, the author starts it

OQ-97 option 3 was approved as "per-region activity from saved runs". I proposed it as such on 4 Nov, and that was my error: the 2 Nov burst runs saved only network-wide counts per bin. The branches are deterministic and can be re-made exactly. Suggestions:
1. **Re-make the 2 Nov bursts with each region's firings recorded,** checked bit for bit against the saved network-wide counts. About 30 worker-minutes (about 10–15 minutes on 3 workers) after a small code change with tests; the author starts it. *Recommended:* this is what option 3 asks for, at little cost.
2. **Report what is saved:** each region's background rate and the burst points' region (all input). Reason: no run, but it says nothing about where a burst's activity goes.
3. **Drop it.** Reason: OQ-97 option 1 already makes lingering report-only.

### OQ-100 — What "holds" means, and how many tails test it — ANSWERED 4 Nov 2026: option 1 (not locked; Sage improved in dev first, OQ-102), §10.33

Review: `reports/STAGE2A_RULEBOOK_REVIEW_2026-11-04.md` §1–§3.
- **The problem:** with 9 conditions (3 layouts × 3 sizes, one start) and "at least 24 of 25", a Sage holding 96% of tails passes all 9 only 6% of the time (most failures would be INCONCLUSIVE).
- **Why a looser pass mark is not enough:** at least 21 of 25 still passes a Sage at 80% in 42% of conditions.
- **Why the strict vision needs a rate:** silence is permanent once reached, so "never goes out" can only mean a long expected lifetime.

Suggestions:
1. **"The unpoked hum outlives A6's slow clock τ_θ on average":** good 0.98 per tail, clearly not 0.90. 129 tails per condition, from about 40 stops; pass if at most 7 go out. *Recommended:* the number comes from Sage's own longest clock, not from results. +73 worker-hours over 25 tails (about 3 nights, one start). The 0.96 seen so far sits between the two rates, so in practice this probably means improving Sage in dev before the lock (the design session's option 2).
2. **The same meaning, tested in steps** (a sequential test, declared in advance, capped at 300 tails). Reason: about half the cost for a Sage that clearly holds; less predictable for one near the line.
3. **"Rarely goes out":** good 0.95, clearly not 0.80. 76 tails, pass if at most 9 go out. Reason: the cheapest honest version (+36 worker-hours, about 1.5 nights); a weaker claim than the vision.

### OQ-101 — Levels and margins for the other draft rules — ANSWERED 4 Nov 2026: all suggestion 1s; P3c's exact rule stated; the evenness fix ON HOLD (addendum), §10.33

Review §4. Suggestions, recommended first in each:
- **P2 guard (OQ-98 option 1):** with 95% intervals there is about a 16% chance that some curve fails by luck.
  1. Halves' intervals at 98% (98.7% for three starts), keeping the overall luck-fail near 5%.
  2. One test on the total after T_return, at 1 − 0.05/18.
  3. Leave it.
- **P1a settles:** a noise-only tolerance would fail the 2,000-point run (0.985 of target, about 9 noise-widths) over a meaningless shortfall.
  1. Within ±5% of the target, and threshold drift below 5% per τ_θ.
  2. ±10%.
  3. Keep the noise rule.
- **P1d CV:** the line sits exactly at chance.
  1. The 99.5% upper value of the CV under random firing.
  2. Keep it and state it.
  3. ≤ 1.1 × the random CV.
- **P3b two stable states:** an all-of-5 rule.
  1. Count it only if the same split shows at 2 or more stops.
  2. A declared rate test.
  3. Keep it.
- **P3c same state from every start:** a per-point tolerance flags about 5% of points by luck.
  1. At most 5% + a declared margin outside, or one network-wide statistic.
  2. The mean |difference| against the noise.
  3. Drop P3c with one start.

### OQ-102 — How to raise the hold rate to about 98% or more — ANSWERED 5 Nov 2026: test targets 0.45 and 0.50, and B1 switched on (OQ-106), §10.34

Report §1–§2.
- **What the collapse is:** the undriven hum is a network-wide wave cycle of about 20–25 bins. It goes out when the waves grow large and in step, so that a trough falls below about 10 firings in 3 bins and no new wave follows. In the 2,000-point replays, troughs with more than 10 firings always came back; 11 of the 35 deeper ones did not.
- **The measured lever:** the mean lifetime grows about 7–9× per +0.05 of A6's target: about 810, 5,500 and 49,000 bins at 0.30, 0.35 and 0.40. A per-tail rate of 0.98 needs about 99,000 bins.

Suggestions, using declared settings only. Each is a dev screen on seed 0: an A6 run plus 50 tails, about 3.1 worker-hours per candidate at 2,000 points.
1. **A6 target 0.45 and 0.50.** *Recommended:* the only lever with a measured, large effect. About 6.2 worker-hours (one evening), then about 7.2 at 5,000 points for the chosen one. The target must be declared before any reportable run; the locked test is on seeds 1–3.
2. **B2 recovery 2 and 5 rest periods** (base 3). Reason: the cycle is set by rest and tiredness. The direction is not known. About 6.2 worker-hours.
3. **B2 use 0.7** (base 0.5). About 3.1 worker-hours.

**Flagged as needing a new mechanism:**
- **Inhibitory points** (the per-point type hook). They would break up in-step waves and do not make the hum immortal. A build with tests, then about 6 worker-hours.
- **Not recommended:**
  - spontaneous firing: it makes the hum immortal, against "death is final";
  - a much faster A6: it acts as life support, and it shortens τ_θ, OQ-100's yardstick.

### OQ-103 — What replaces the evenness rules (on hold): the anti-cheat guard — ANSWERED 5 Nov 2026: option 1 ("half" an authored number), §10.34

Report §4.
- **Data:** in held tails every point fires in the last 500 bins, and the busiest 1% of points make 1.2% of the firings.
- **Already covered:** the network-quiet rule (at most 1% of N0 in 10 bins counts as out) already stops a loop under 1% of N0 from passing as "holds". After two collapses a single point kept firing alone, and those tails were scored as out.

Options:
1. **Unevenness reported; guard = no silent region (driven and in held tails) + a held tail involves at least half of all points in its last 500 bins.** *Recommended.*
   - Protects against: a cut-off region; a hum carried by a loop of 1–50% of the points.
   - Luck-fail on today's data: nil.
2. **As the design session wrote: no silent region + the quiet rule's 1% line.**
   - Protects against: a cut-off region; loops under 1% of N0. No new number.
3. **A concentration limit:** the busiest 1% of points make at most 5% of a held tail's firings.
   - Protects against: domination by a few hyperactive points.

### OQ-104 — the author's dense-spot idea: what next — ANSWERED 5 Nov 2026: option 1 (save every tail's firings), §10.34

Report §3.
- **Unevenness:** the layout is already uneven, exactly as random scattering makes it.
- **A6** removes almost all of the dense-spot advantage in firing rate (the best-connected tenth fire 1% more, against 12–14% with equal thresholds), but not in reach.
- **In 35 near-death troughs** the sparks' density, threads and reach did not predict relighting. One weak hint (p = 0.05, one of 9 tests): the sparse outer edge more often in those that went out.
- **Building density on purpose** needs a whitelist change.

Suggestions:
1. **Build nothing now:** report the density measures with every run, and save each tail's firings so the rescue question is tested on many more troughs. *Recommended.* Cost: about 1 MB per tail.
2. **A dev test of a clustered layout** (random cluster centres, not hand-placed), A6 run + 50 tails. Needs the author's approval. About 3.1 worker-hours.
3. **Leave density to Stage 3,** where growth and thread marks may reshape it.

### OQ-105 — Evenness choices already built in (flag to the design session; not decided) — ANSWERED 5 Nov 2026: 1 and 2 kept for 2a, revisited in Stage 3; 3 replaced by the guard (OQ-103), §10.34

By the 4 Nov standing rule, any evenness or uniformity requirement goes through the author. These already exist:
1. **A6's single per-point target** steers every point to the same firing rate. It is an evenness mechanism by design; the author welcomed its flattening. Part of OQ-78.
2. **Uniform point scattering** (Stage 1 §4.3, frozen for Stage 1). For Stage 2a and later, the author may keep or revisit it.
3. **The rule book's question** ("a low, evenly spread background"): "evenly" is on hold with P1d.
4. **Stage 3's mirrored regions:** an evenness choice the author has made (no clash).

What I need: which of 1–3 the author wants kept as they are.

### OQ-106 — Which B1 (calming points) settings to test — ANSWERED 5 Nov 2026: all three, §10.35

From OQ-102's answer: B1 switched on, within its declared numbers (`STAGE2_SPEC.md` §7.3: each base number and its half and double). Every suggestion keeps B2 at its base and A6 at target 0.40, so only B1 differs from the base run.

Suggestions:
1. **The base numbers:** fraction 0.2, reach 0.1 θ, raise 0.5, 1 rest period. *Recommended:* the declared proposal. Its A6 run already exists (29 Oct; all 5 of its tails held), so it costs only 50 tails, about 1.7 worker-hours.
2. **Calming lasting 2 rest periods** (the declared double). Reason: before a collapse the waves are in step because the points come out of rest together; a calming that outlasts the rest staggers when they can fire again. About 3.4 worker-hours.
3. **Raise 1.0** (the declared double). Reason: a stronger brake on the points a wave reaches. About 3.4 worker-hours.

Not suggested now: the half/double of the fraction and of the reach. They change which points are calmed more than when the waves come.

**Flagged:** calming also removes sparks, so it could deepen the troughs as well as break up the waves. The direction is not known; the test shows it.

**As built:** all three are in the run, with suggestion 1 first. To run only suggestion 1:

```
python scripts/stage2a_holdrate_2026_11_05.py run t0.45 t0.50 B1
```

### OQ-107 — What next for the hold rate (raised 5 Nov 2026, after the hold-rate run) — ANSWERED 5 Nov 2026: option 1, §10.36

From `reports/STAGE2A_HOLDRATE_2026-11-05.md`: targets 0.45 and 0.50, B1 at its base numbers and B1 with raise 1.0 held in 50 of 50 tails each. The base (target 0.40) and B1 with calming lasting 2 rest periods held in 48 of 50. Nothing is saturated, and the guard passes everywhere. But 0 of 50 against 2 of 50 is within luck (p = 0.49). With no tail going out, the honest statement is only "at least 93% per tail". So this screen does not show that any setting reaches 98%. B1 also lowers activity below A6's target and pins 12–53 points at the threshold floor.

Suggestions:
1. **A bigger screen of target 0.45 against the base:** 150 more tails each, from 5 new snapshots per run, so the tails sample more threshold states. That gives 200 tails each. *Recommended:* target 0.45 is the smallest change (one existing number, no new mechanism), and this size can show a gain if one is there. It costs about 2–2.5 hours on 3 workers; the author starts it.
2. **Take target 0.45 into the rule book draft now,** and leave the 98% question to the locked test (129 tails per condition). Cheaper, but it chooses without evidence that 0.45 beats 0.40.
3. **Keep the base (0.40) and revisit the 98% aim,** for example by asking whether about 96% per tail is acceptable for the locked test's design.

Not suggested: B1 at any of the three settings. It showed no gain here, lowers activity and pushes points to the floor. It stays built (off) in case the design session wants it later.

What I need: which of 1–3.

### OQ-108 — What to do with target 0.45 (raised 6 Nov 2026, after the 200-tail screen) — ANSWERED 6 Nov 2026: option 1, then options 2 and 3 before the lock, §10.37

From `reports/STAGE2A_HOLDSCREEN_2026-11-06.md`:
- **0.45 held 199 of 200 tails;** the base (0.40) held 178 of 200.
- **0.45 is clearly better:** p = 0.0006 with snapshots as units.
- **Per tail:** 0.45 holds 99.5% (95% interval 97.2–99.99%), and the base 89% (84–93%).
- **Tails are effectively independent:** 200 effective states each.
- **Nothing is saturated, and the guard passes.**
- **98% is not yet shown for 0.45:** its lifetime lower bound is 71,600 bins, against 99,000 needed.
- **The draft hold rule** (129 tails, at most 7 out) would pass 0.45 at its interval's low end 97% of the time, and the base 2% of the time.

Suggestions:
1. **Take target 0.45 into the rule book draft (not locked) as the Stage 2a target.** *Recommended:*
   - It clearly beats 0.40.
   - It is one existing number, with no new mechanism.
   - The locked hold rule would rarely fail it by luck, even at the low end of its interval.
   - The risk: it is tested only at seed 0 and 2,000 points.
2. **First show 98% outright at 2,000 points:** 76 more tails if none go out (about 25–30 minutes on 3 workers, from later starts on the existing snapshots). More are needed if any go out: 158 tails for one more, 234 for two.
   - Stronger dev evidence, but it may not give a clean answer.
3. **First check 0.45 at 5,000 points** (seed 0, dev): one A6 run plus 50 tails, about 5 hours on 3 workers, in daytime blocks.
   - It tests whether the gain carries over to a larger size before anything is locked.
   - It can be combined with 1, by taking 0.45 into the draft now and checking it at 5,000 before the lock.

What I need: which of 1–3.

### OQ-109 — 98% not proven by the declared rule: what before the lock (raised 6 Nov 2026, after the night run) — ANSWERED 6 Nov 2026: option 1, §10.38

From `reports/STAGE2A_NIGHT_2026-11-06.md`:
- **2,000 points:** target 0.45 held 439 of 440 tails; all 240 new ones held.
  - Treating tails as independent, the per-tail range is 98.7–99.99%, which would clear 98%.
  - The declared rule allows for tails from one snapshot being alike. The low points do differ a little between snapshots (ICC 0.032, p = 0.009), so the 440 tails count as about 178. The range becomes 97.5–100%, and the lifetime lower bound is 79,200 bins against 98,997 needed: **not proven**.
- **5,000 points:** 49 of 50 held (98%, range 89–99.9%). The run settled at its target, nothing is saturated, and the guard passes.

Suggestions:
1. **One more run at 2,000 points from new snapshots.** *Recommended.*
   - The target-0.45 run is continued for 10 new snapshots at its own spacing, and each gets 30 tails (300 tails, 740 in all).
   - The verdict uses the same declared rule. If the snapshot effect stays the same size, 98% is proven if at most 2 more tails go out.
   - It also shows whether the snapshot effect is real.
   - About 3–3.5 hours on 3 workers; the author starts it.
2. **Suggestion 1 plus more tails at 5,000 points:** 5 new 5,000-point snapshots with 20 tails each, run alongside.
   - That narrows the 5,000-point range (150 tails in all).
   - About 7 hours (one night).
3. **Go to the lock with the evidence as it is.**
   - The record states plainly that the declared dev verdict was "not proven": the range was 97.5% with the declared rule and 98.7% treating tails as independent.
   - The locked test (129 tails per condition, seeds 1–3) then judges.
   - Cheapest, but the design session asked for proof before the lock.

What I need: which of 1–3.

### OQ-110 — The lock: the choices still open, and the plan does not fit 3–4 nights (raised 6 Nov 2026, after the proof run) — PARTLY ANSWERED 7 Nov 2026 (§10.39): B2 joins the whitelist with A6. The other choices (one line each) and the main-run plan options are in `reports/STAGE2A_PLAN_OPTIONS_2026-11-07.md`; still open; ANSWERED 7 Nov 2026 (§10.40)

From `reports/STAGE2A_PROOF98_2026-11-06.md`:
- **98% is proven** by the declared rule: 738 of 740 tails held, and the lifetime lower end is 116,219 bins against 98,997 needed (at least 98.3% per tail).
- The lock can now be prepared. It still needs the choices below, and the cost does not fit 3–4 nights.

**A. The choices that block the lock** (suggestion 1 recommended for each):
1. **A6's numbers (OQ-78):**
   - (1) Approve τ_θ 10,000, τ_rate 25, floor 0.25, ceiling 4 and target 0.45, and put A6 on the whitelist. *Recommended:* the numbers every dev run has used.
   - (2) Change any of them; the dev evidence then no longer applies to the changed ones.
2. **B2 on the whitelist:**
   - (1) Add B2 at its base numbers (use 0.5, recovery 3 rest periods), and change `STAGE2_SPEC.md` §1 from "exactly ONE new whitelist item, A6" to A6 and B2. *Recommended:* the rule book needs B2.
   - (2) Run the rule book without B2. A6 alone swung between rhythm and silence (OQ-79), so it would probably fail.
3. **OQ-79 (the swing seen with A6 alone):**
   - (1) Close it as superseded by B2: with B2 there was no swing and no two stable states in 25 frozen tests. *Recommended.*
   - (2) Keep it open.
4. **T_return (rule book §6):**
   - (1) τ_rate (210 / 285 / 366 bins), with follow-up L = 1.5 × T_return. *Recommended.*
   - (2) T_fade (40 / 53 / 68 bins).
   - (3) The 2,000-bin tail window.
5. **The swing spread (P3a):**
   - (1) Every settled-half 1,000-bin mean within ±25% of their mean. *Recommended.*
   - (2) CV of the 1,000-bin means at most 10%.
   - (3) The frozen test only.
6. **Starts:**
   - (1) One G (2.0). *Recommended for cost.*
   - (2) Three G (1.00 / 1.45 / 1.95): about 3× the cost.
7. **Settling time:**
   - (1) 1.5 τ_θ. *Recommended:* the 2,000-point B2 run settled in about 0.3 τ_θ, and the 5,000-point run by about 25,000 bins.
   - (2) 2 τ_θ: about 20 worker-hours more.
8. **The A6-off comparison:**
   - (1) Reported side by side, not pass/fail, reusing the Phase C runs where they exist. *Recommended.*
   - (2) Required to fail P1 or P2.
   - (3) Only at 2,000 points.
9. **P4's bound** (the share of points ever held at the floor or ceiling; never declared):
   - (1) Below 1% of the points. *Recommended:* the same 1% as the network-quiet rule, a number already declared. In dev, no point has reached either bound.
   - (2) Below 5%.
   - (3) No point at all.
10. **How the hold rule's 129 tails are taken:**
    - (1) 43 stops in the settled half × 3 starts (0, 100, 200 bins). *Recommended:* few tails per snapshot, so the snapshot effect seen here (ICC 0.037) barely matters.
    - (2) 26 stops × 5 starts.
11. **Bursts and frozen tests:**
    - (1) 100 bursts per size and frozen tests at 2 stops. *Recommended:* this is the draft's trim.
    - (2) 200 bursts and 5 stops: about 40 worker-hours more.

**B. The cost.** At the recommended choices and today's measured speeds, the plan is **about 250 worker-hours: about 83 hours on 3 workers, or 8–9 nights.**
- The draft's 3–4 night trim was made before the hold rule (129 tails per condition) and at target 0.40's speed.
- 10,000 points is two thirds of the total; the 10,000-point speed is scaled, not measured.

Suggestions:
1. **Keep every rule and take 8–9 nights, run size by size: 2,000, then 5,000, then 10,000.** *Recommended.*
   - A declared skip rule: if the verdict is already FAIL after 5,000 points (a condition fails on every layout at a size), 10,000 is skipped, since it cannot change a FAIL. As in Stage 1 (§15.4 S1(3)).
   - Daytime blocks also count, so it may take fewer calendar nights.
   - First, a 10,000-point speed measurement (under 20 minutes) firms up the estimate.
2. **Drop 10,000 points from Stage 2a:** sizes 2,000 and 5,000 only, about 88 worker-hours, about 3 nights.
   - The size question then rests on two sizes.
   - 10,000 moves to a later run.
3. **10,000 points on one layout only:** about 140 worker-hours, about 5 nights.
   - The rule "holds on every layout at every size" would then not be tested at 10,000.
   - That changes what a PASS means, so it must be stated.

**What I need:** A1–A11 (or "all recommended"), and B: 1, 2 or 3. Then I write the lock commit. The main run is not started; the author pauses for [another project] after the lock.

### OQ-111 — The low starts settle too late for the planned run length (raised 7 Nov 2026, after the start check) — ANSWERED 7 Nov 2026 (§10.41): option 1; run length 3 or 3.5 τ_θ → OQ-112

From `reports/STAGE2A_STARTCHECK_2026-11-07.md` (dev, seed 0, 2,000 points):
- **What held up:** every tail held (25/25 at G 1.00 and 25/25 at G 1.45); nothing is saturated; the guard passes.
- **What did not settle in time:** neither low start settles within 2 τ_θ.
  - G 1.00: settled-half rate 0.85 of target, drift 17% per τ_θ.
  - G 1.45: 0.94 and 6.8%.
  - G 2.00 settles: 0.975 and 2.9%.
- **Why:** the low starts begin late. G 1.00 barely fires for about half a τ_θ.
- **The same place:** all three head to the same thresholds (θ/G 0.348 / 0.347 / 0.346) at the same speed. The P3c preview (138, 1,606 and 192 flagged, against 126) follows the delay.
- **P4 at G 1.00:** 81 points (4%) touched the floor during the quiet start.
- **The planned main run would very probably FAIL** on P1a, P3c and P4 because of the late starts.
- **Fitted on this layout:** the settling rule passes by about 3 τ_θ (G 1.00) and 2.25 τ_θ (G 1.45). At 5,000 points, G 2.0 settles comfortably in 2 τ_θ.

Any change below is made after seeing these dev runs. It must be stated openly as such in the locked rule book, as was done for the target.

Suggestions:
1. **At 2,000 points, run every start for 3 τ_θ, and count P4 over the settled half only.** 5,000 points stays at 2 τ_θ. *Recommended.*
   - It keeps the far-apart starts the author wanted, so "same state from every start" stays a real test.
   - P4's stated purpose is that the bounds must not decide the *settled* result. Floor touches during the quiet start-up of a deliberately far start do not decide it.
   - Cost: about +5 hours on 3 workers, with the margin.
   - Risks:
     - 3 τ_θ is fitted on one layout, and other layouts may be slower. A late layout would then fail P1a by delay.
     - The P4 change narrows a rule after seeing data.
2. **Move the low start up: starts G 1.45 / 1.75 / 2.00 at 2,000 points, each for 2.5 τ_θ.** P4 is unchanged.
   - Cost: about +3 hours.
   - The starts are closer together, so P3c tests less.
   - G 1.75 is untested.
3. **Keep the plan as decided** (2 τ_θ, G 1.00 / 1.45 / 2.00).
   - The likely result is FAIL on P1a, P3c and P4, a valid result but one about start-up speed, while the hum holds.
   - No extra cost.

What I need: 1, 2 or 3.

### OQ-112 — Run length at 2,000 points: 3 τ_θ or 3.5 τ_θ (raised 7 Nov 2026, after OQ-111) — ANSWERED 7 Nov 2026 (§10.42): 3.5 τ_θ; the rule book is locked

OQ-111 option 1 is decided (`STAGE2_SPEC.md` §22). The author asked for the cost of 3.5 τ_θ as a margin against slower layouts. The lock needs one number. Either one is stated in the rule book as decided after the start check.

- **Cost model:** the same as for the plan. At 2,000 points the planning speed is 50 ms per bin under a 3-worker load, and 1 τ_θ is 83,975 bins (about 1.17 hours per run). There are 9 settling runs at 2,000 points (3 layouts × 3 starts), 3 rounds on 3 workers. Hold tails, bursts and frozen tests are unchanged. 5,000 points stays at 2 τ_θ. ×1.5 margin included.
- **Added cost over the decided 2 τ_θ:**

  | Run length at 2,000 points | Worker-hours | On 3 workers | Whole main run on 3 workers |
  |---|---|---|---|
  | 2 τ_θ (as decided) | — | — | 57–78 h (about 6–8 nights) |
  | **3 τ_θ** (option 1) | +16 | **+5.3 h** | 62–83 h (about 6–8 nights) |
  | **3.5 τ_θ** | +24 | **+7.9 h** (2.6 h more than 3 τ_θ) | 65–86 h (about 7–9 nights) |
  | 4 τ_θ | +32 | +10.5 h | 68–89 h (about 7–9 nights) |

- **Measured:** the start check's two 2 τ_θ runs took 1.34 and 1.36 hours (about 29 ms per bin), faster than the 50 ms planning speed. The quiet start at G 1.00 may run faster than settled firing, so the planning speed is kept.
- **What the margin buys (rough):** P1a is judged over the second half of the run. Extending the run by 0.5 τ_θ moves the start of that half by only 0.25 τ_θ. So 3.5 τ_θ covers a layout that lights up about 0.25 τ_θ later than seed 0 does at G 1.00 (about 0.95 instead of 0.7 τ_θ, roughly a third slower); 4 τ_θ covers about 0.5 τ_θ later. This is a reading of one layout's fitted curve, not a measurement.

Suggestions:
1. **3.5 τ_θ.** *Recommended.* P1a must hold on every layout and every start, and 3 τ_θ is just enough for seed 0, with no room for a slower layout. 3.5 τ_θ costs 2.6 more hours on 3 workers, and may add a night.
2. **3 τ_θ.** The cheapest. A layout that lights up later than seed 0 at G 1.00 would then likely fail P1a by delay alone.
3. **4 τ_θ.** More room (about 0.5 τ_θ later), at +10.5 hours on 3 workers in all.

What I need: 1, 2 or 3.

## 9. Implementation choices I propose to make myself

These are engineering, not design. I will proceed on them unless you say otherwise — listed so they are visible rather than silent.

| # | Choice | Rationale |
|---|---|---|
| IC-1 | **TOML** for configs, loaded with the stdlib `tomllib` | §4.1 permits TOML or YAML; TOML needs no third-party dependency |
| IC-2 | **Two-phase step kernel**: read all arrivals into a flat array, then compute junctions and write departures | Makes the step order explicit and race-free, so it can be parallelised over junctions with `numba.prange` without changing results bitwise. Also needed for correctness when a line's delay is 1 step and its read and write slots coincide |
| IC-3 | Each junction sums its own lines in **fixed index order** | Keeps floating-point summation deterministic under parallelism, so the §4.13 bitwise test still holds |
| IC-4 | The point interior is built by a **swappable builder** that emits a generic (junction → line-ends) table; the step kernel never knows which interior model produced it | §4.5 is pending confirmation (OQ-8, OQ-10); a different interior must not require touching the kernel |
| IC-5 | Firing rule behind a **`[firing] mode`** config switch with `excitable` and `linear` as the first two implementations, and the rule itself isolated in one function | §4.8 is pending confirmation |
| IC-6 | Run folder per run: resolved config, seeds, git hash, geometry report, timing report, recorded series, event log | §1 rule 6 |
| IC-7 | Named independent RNG streams (geometry, contacts, topology, stiffness, pokes) | Costs nothing, keeps OQ-21 open rather than foreclosing it |
| IC-8 | `runs/` is git-ignored; a small provenance JSON per run is what gets committed if anything | Keeps the repo from filling with output |
| IC-9 (10 Oct 2026) | **Seed for the §5.3 surrogates** = geometry seed + 2,000,003; **seed for the §6 C4 stiffness draw** = geometry seed + 3,000,017. Both are recorded in each run's `seeds.json` | The same device as the poke seed (geometry seed + 1,000,003, accepted as P8): each random element gets a stream of its own, fixed by the run's seed. The stiffness stream being separate is what keeps a C4 geometry identical to the C1 geometry of the same seed |
| IC-10 (10 Oct 2026) | **Surrogates shuffle the driven bins only**, the transient included, and each surrogate then goes through the run's own measurement (m̂ drops the first 10%; avalanches use all driven bins, as the run's own do) | A surrogate should differ from its run in timing and in nothing else, so it is measured exactly as the run is |
| IC-11 (10 Oct 2026) | **The final grid is read from a config key, `run.final_grid`,** which no file sets until Phase B. Phase C planning refuses without it | The grid is frozen in `PREREGISTRATION.md` §2.4 as text; the queue needs it as numbers, in one place, under the same "no key, no run" discipline as `firing.G` |
| IC-12 (10 Oct 2026) | **`plan` only ever adds runs.** A run already in the queue keeps its folder; planning a phase twice does nothing the second time | Phase C is planned in stages (C1, C3, then C2 and C4 once C1 is done), so the queue has to grow. It also means planning can no longer start a finished phase over by mistake |
| IC-13 (14 Oct 2026) | **Seed for the §14 F5 power check's synthetic samples** = geometry seed + 4,000,037, recorded in `seeds.json` of every slow-drive run | The same device as IC-9: a stream of its own per run, so the check is reproducible and touches no other stream |
| IC-14 (14 Oct 2026) | **The §15 D1 thresholds are the geometry stream's last draw**, made at the end of `interior.build_interior`, after every chord and contact; one uniform per point, in point order | D1 says "from the geometry RNG stream" without a position. Drawing last leaves every element that existed before D1 (points, threads, chords, contacts) exactly as it was, so the new substrate differs from the old one in the thresholds and nothing else. A test checks this |
| IC-15 (14 Oct 2026) | **The power check runs on every slow-drive run** (every C2 run, and every G of a C2 scaled linear run), not only on the window runs and their neighbours | Which runs are "window" and "neighbour" is known only after C1 and C2 finish; checking all slow-drive runs is a superset and changes no criterion. It costs time at finalisation only |
| IC-16 (19 Oct 2026) | **The passive fade time is the median over 64 points drawn with a fixed seed (20261018)**, rounded up to whole bins, per layout | A sample keeps the cost to seconds; on seed 0 at N0 = 2,000 the 64 values lie within 38–41 bins, so the sample size hardly matters. The seed is fixed so the number is reproducible |
| IC-17 (19 Oct 2026) | **The layout tests are computed once per (N0, seed, stiffness), cached beside the queue, and computed by the supervisor before any worker starts** (with up to 3 processes) | Each costs minutes (N0 = 2,000) to hours (N_max); computing them in every worker would repeat the work and race on the cache |
| IC-18 (19 Oct 2026) | **Reportable Phase C planning is refused until the pre-registration sign-off is recorded** (`runner._PHASE_C_AWAITING_SIGNOFF`; the sign-off commit sets it to False and marks `PREREGISTRATION.md` APPROVED). **Released 20 Oct 2026** by the sign-off commit (CLAUDE.md §15.5) | The final grid now sits in the config, which alone would let C1 be planned; Phase C must wait for the author's sign-off. The same device as the pilot guard of §14.1 |

---

## 10. Answered questions

Every question OQ-1 to OQ-39 was answered by the author on **21 September 2026**, in `ANSWERS_OQ_2026-09-21.md`, and folded into CLAUDE.md v2. Recorded here per CLAUDE.md v2 §1 rule 10.

"Spec change" names where the answer now lives in v2, and, where relevant, what changed in this repository.

### 10.1 Geometry and topology

| OQ | Answer | Resulting spec change |
|---|---|---|
| OQ-1 | Widen the candidate set to the next nearest neighbours, one at a time, until 3 targets are found. Report how many points needed widening | v2 §4.4. `geometry.py` widens; the count is in the geometry report |
| OQ-2 | Random initiation order from the geometry stream. "Connected" is undirected and includes inbound threads | v2 §4.4 |
| OQ-3 | (i) Uniform among existing seed points. (ii) Self or already connected → redraw up to 100 tries, then fall back to the local rule and report. (iii) "Long" is a provenance flag; report lengths per flag; the viewer always draws provenance-long threads | v2 §4.4, §8. New config key `topology.long_redraw_max = 100` |
| OQ-4 | Fail loudly = abort with an error. No reseeding. Should never trigger given OQ-1 | v2 §4.4 |
| OQ-5 | Region seed = 20260921, independent of run seeds; identical centres everywhere | v2 §4.2. `regions.centre_seed` unlocked and set to 20260921 |
| OQ-6 | Unequal populations accepted as intended. Report populations every run | v2 §4.2 |
| OQ-7 | Degree-preserving double-edge swaps of the actual graph, 10 × thread-count swaps, 5 realisations. Shortest path from 1,000 random sources, fixed seed | v2 §4.4. New `[report]` config section |

### 10.2 Point interior — superseded

| OQ | Answer | Resulting spec change |
|---|---|---|
| OQ-8 | **Superseded.** The thread→contact bijection no longer exists: threads pass through the point as chords and contacts are where chords touch | v2 §4.5 chord model |
| OQ-9 | **Superseded.** Replaced by the spacing floor `s_min = 0.1 × r_p` on extra contacts, and by `r_p = 0.4 × d_nn` | v2 §4.5. See OQ-41, which is the part of this that is still unclear |
| OQ-10 | **Superseded.** The all-pairs interior is gone. δ is calibrated so that mean contacts per point ≈ mean threads per point, which caps interior cost at roughly one contact per thread instead of growing as n² | v2 §4.5 |

### 10.3 Firing, input and the step

| OQ | Answer | Resulting spec change |
|---|---|---|
| OQ-11 | The step order is now written out explicitly. Injection is added after scattering, attenuated on the same write; u is evaluated before injection | v2 §4.15, a new numbered 10-step section |
| OQ-12 | Resting points scatter normally; nothing is reset or absorbed. Resting only blocks firing | v2 §4.8. Key removed from the pending lock; it is a rule, not a parameter |
| OQ-13 | Same u. Upward crossing (prev ≤ θ < now) at point level, with the same n_ref as an event-rest counter | v2 §4.8. Pending lock removed |
| OQ-14 | Poked fires **are** included in A_t and also recorded separately. In `linear`, a poke injects and counts as an event | v2 §4.8, §5.1, §4.12. Pending lock removed |
| OQ-15 | Per-line A confirmed: full strength down every connected thread, not divided | v2 §4.8 |

### 10.4 Timing, loss and recording

| OQ | Answer | Resulting spec change |
|---|---|---|
| OQ-16 | Option (c). dt, n_ref, Δt_bin and δ are computed once per N0 from a reference geometry (calibration seed 999, baseline stiffness), frozen **in steps**, and reused for every run at that N0 including heterogeneity | v2 §4.10. New `[calibration]` config section; `recording.bin_width_scope` lock removed |
| OQ-17 | Stored energy over every sample in every buffer, once per bin | v2 §4.12. `recording.energy_definition` lock removed |
| OQ-18 | (i) Constant per line, shared by both directions. (ii) Injection is attenuated on the same write. (iii) Unequal weights at a contact under heterogeneity are intended | v2 §4.9, §4.15 step 7. `signal.injection_attenuated` lock removed |

### 10.5 Runs and budget

| OQ | Answer | Resulting spec change |
|---|---|---|
| OQ-19 | Cost-free, own machine. Total ≤ 150 core-hours before Phase C, or stop and propose. N_max set after the step-kernel benchmark: largest N0 with a single run ≤ 24 h within budget; default 50,000 | v2 §6 |
| OQ-20 | C1 and C2 both modes; C3 and C4 excitable only | v2 §6 |
| OQ-21 | Each seed sets geometry and poke schedule. Within a seed the geometry is identical across all G and both modes | v2 §6 |
| OQ-22 | (i) Input and output regions stay 1.0. (ii) Drawn once per seed, held across G. (iii) r_poke = 20. (iv) Timing per OQ-16 | v2 §6 C4 |
| OQ-23 | Pilot first (Phase A), final grid proposed from it and frozen by the author before Phase C (Phase B). The concern about grid resolution is resolved by measuring rather than guessing | v2 §6 Phases A and B — the single largest change to the run plan |

### 10.6 Pre-registration criteria

| OQ | Answer | Resulting spec change |
|---|---|---|
| OQ-24 | Window is 0.95 ≤ m̂ < 1.00; the upper bound is strict, so the overlap with criterion 3 is gone | v2 §7.1 |
| OQ-25 | Criterion 2 is now: every G below the window has m̂ < 0.95, and the lowest grid G has m̂ < 0.90. The 0.90–0.95 gap is closed | v2 §7.2 |
| OQ-26 | Each criterion evaluated per seed on the point estimate; must hold for all 3 seeds; CIs reported only; disagreement → INCONCLUSIVE | v2 §7 preamble |
| OQ-27 | "Dies out" = firing stops (10 consecutive empty bins) within 50 bins of stopping pokes, in the undriven tail | v2 §5.4, §6, §7.2 |
| OQ-28 | Windows at all N0 must share at least one G value | v2 §7.4 |
| OQ-29 | (i) log10(x_max / x_min) of the fitted range ≥ 2. (ii) The grid values immediately below and above the window. (iii) Normalised LR with R > 0 and p < 0.05 against both alternatives. Sizes only; durations reported | v2 §5.2, §7.5 |

### 10.7 Measurement and controls

| OQ | Answer | Resulting spec change |
|---|---|---|
| OQ-30 | Circular shift of each point's event train by an independent random offset; 20 surrogates per run; at most 1 of 20 may pass | v2 §5.3, §7.5. New `measure.surrogates = 20` |
| OQ-31 | Report α as a positive number | v2 §5.2. The sign-convention clash between v1 §5.2 and v1 §10 is resolved; the note in `SAGE_ACADEMIC_PARALLELS.md` §1.1 stands |
| OQ-32 | Every Phase C run ends with a 1,000-bin undriven tail; no separate reverberation runs | v2 §6, §5.4. New `run.undriven_tail_bins = 1000` |

### 10.8 State, viewer and tests

| OQ | Answer | Resulting spec change |
|---|---|---|
| OQ-33 | float64 | v2 §6 "Precision: float64 throughout". `signal.dtype` unlocked and set |
| OQ-34 | Option (b): counter-based PRNG with its state carried in and out of the kernel | v2 §4.13 |
| OQ-35 | Option (b): vendor a pinned three.js with a classic build, plus orbit controls, into `viewer/`. Chrome/Edge. Export runs after measurement | v2 §8 |
| OQ-36 | Stream the event log to disk in chunks, no cap | v2 §4.12. `run.event_log_policy` lock removed |
| OQ-37 | Assert E[t+1] ≤ E[t] + 1e−12 · E[0]; total energy = stored energy | v2 §9 |
| OQ-38 | 10% relative tolerance; warning, not failure | v2 §4.3 |
| OQ-39 | Pilot and campaign runs refuse without a commit or with a dirty tree. `--dev` runs allowed and recorded as non-reportable | v2 §1 rule 6. `runfolder.py` changed from "record and proceed" to refusing, with an explicit `--dev` escape |

### 10.9 Implementation choices

IC-1 to IC-8 in §9 were all approved as proposed. IC-4, the swappable interior builder, now hosts the chord model — which is exactly the case it was built for: the interior changed completely and `junction.py` needed no change at all.

### 10.10 Answered 22 September 2026 — CLAUDE.md §13

| OQ | Answer | Resulting spec change |
|---|---|---|
| OQ-40 | **D7.** Piece classes: internal = both ends are contacts in the same point; thread = both ends are contacts in different points; tail = any piece ending at a free end. Δt_bin = median thread-class delay | §13 D7. Replaces my provisional "anything containing the crossing is a thread piece". A piece from a free end across the crossing is now a **tail**, not a thread, which lowers the thread-class median and so changes Δt_bin. Raised OQ-44 as a consequence |
| OQ-41 | **D6.** Extras tested in increasing order of gap; "existing contact" = any contact already accepted on that chord, core or extra | §13 D6. Confirms the provisional reading exactly; `point_interior.extra_contact_order` stops being provisional |
| OQ-42 | **D5.** Contacts are where threads touch along their length, never at a chord end. The core trio's offsets are redrawn (up to 1,000 tries) until every core pair's closest points are at least s_min from their chord's ends; abort if it fails. Report the core-gap distribution | §13 D5. Replaces my provisional "keep zero-length pieces". Zero-length pieces are now impossible by construction, so the §4.10 tail-class rounding warning should stop firing for that reason |
| OQ-43 | **D1.** Budget is **wall-clock hours on this laptop**, not CPU hours. Phase C cap 150 wall-clock hours. Max parallel runs = min(3, physical cores − 1) = **3** on this machine (4 physical cores) | §13 D1. Parallelism now counts as a saving: the measured 2.51× wall-clock speed-up from 4 concurrent workers applies to the budget |

Also decided the same day, without a question having been raised:

| Decision | Effect |
|---|---|
| **D2** | All class (A) optimisations approved; class (B) tail + free-end stub collapse approved, must stay lossless, and its numerical difference from the uncollapsed version must be reported on a test geometry |
| **D3** | Run length fixed in Phase B from pilot data; early stopping in C1 and C4 only; C1/C2/C4 at N0 = 5,000; `linear` runs on every second grid value |
| **D4** | New dt rule by rounding-error quantiles rather than a fixed percentile, with per-class warning thresholds. Keep the old rule if the saving is under 1.2× |
| **D8** | My provisional readings of OQ-40/41/42 accepted as a one-off and replaced by D5–D7. All reference geometries rebuilt |

### 10.11 Decided 23 September 2026 — without a question having been raised

| Decision | Answer | Resulting spec change |
|---|---|---|
| CLAUDE.md §1 rule 3 replaced (the author, 23 Sep 2026) | Old: "No natural-language output from the system. Outputs are numerical." New, verbatim: "No natural-language interface is built in. Any language must be learned by Sage through its own world interaction — never supplied by an LLM or a hand-built mapping. Output is numerical." | CLAUDE.md §1 rule 3. **No code change:** Stage 1 builds no language interface and every output is numerical, so it satisfied both wordings. What changes is the direction for later stages: language may be *learned* through world interaction but never supplied, and a hand-built mapping is now explicitly forbidden, alongside an LLM |

### 10.12 Decided 2 October 2026 — CLAUDE.md §14

Decisions from the design session, approved by the author on 2 October 2026. Recorded verbatim in CLAUDE.md §14. "Done" below means implemented, tested and committed on 2 October 2026.

| Item | Answer | Resulting spec change | State |
|---|---|---|---|
| **OQ-45** → **E1** | The §13 D5 redraw is replaced. Offsets drawn once, no redraws, no abort path. Core contacts at the closest points between chords trimmed by s_min at each end; parallel chords use the midpoint of the overlapping range; two core contacts closer than s_min on a chord are moved apart symmetrically to exactly s_min and shifted inside the trimmed segment, each chord independently. Report the core-gap distribution, the share of core contacts on a trim line, and the number of spacing adjustments | CLAUDE.md §14 E1 replaces §13 D5. `PREREGISTRATION.md` §2.1 | **Not implemented — waits on OQ-49** |
| **E2** (replaces P3) | Extra contacts use the same trimmed segments: contact iff g < δ, increasing order of gap, spacing floor as D6. Recalibrate δ | §14 E2 | **Not implemented — waits on OQ-49** |
| **E3** | No-abort builds (seeds 0–19 at 2,000 and 5,000; seeds 0–3 and 999 at 20,000 and 40,000); every contact ≥ s_min from chord ends; contacts on one chord ≥ s_min apart; every internal and tail piece ≥ s_min. Replace the D5 abort test | §14 E3 | **Not done — waits on OQ-49** |
| **E4** | Rebuild the reference geometries at 2,000 and 5,000; re-derive and freeze dt, n_ref, bin width and δ; report old against new | §14 E4 | **Not done — waits on OQ-49** |
| **E5** | Phase C seeds are 1, 2, 3. No seed is ever replaced; a seed that fails to build is a bug. Poke seed = geometry seed + 1,000,003. Pilot seed 0 and calibration seed 999 stay separate | §14 E5. `PREREGISTRATION.md` header and §2.5 | Done |
| **OQ-44** → **E6 (P1)** | Accepted as written: a tail spanning the crossing uses the thread's stiffness | §14 E6. `signal.spanning_tail_stiffness` removed from `config.PROVISIONAL_KEYS` | Done |
| **E6 (P4, P7, P8, P9, P10, P11)** | Accepted as written. P4 note: stored energy is computed on the collapsed stub representation, and that is said wherever energy is reported | §14 E6. `measurement.json` carries `energy_note`; `PREREGISTRATION.md` §2.6 | Done |
| **E6 (P3, P5)** | P3 replaced by E2; P5 replaced by E8 | §14 E6 | P5: done (E8). P3: waits on OQ-49 |
| **OQ-46** → **E6 (P2, P6)** | Accepted **provisionally**, pending E7 | §14 E6. `measure.mr_bootstrap_trials`, `mr_bootstrap_samples` and `mr_max_lag_bins` are all in `config.PROVISIONAL_KEYS`, so every run folder records them | Done; see OQ-51 |
| **E7** | Check the lag range on the 10-trial split; synthetic bias and coverage check; report only | §14 E7. `scripts/e7_ci_check.py`, `reports/e7_ci_check.json` | Done — reported as **OQ-51** |
| **E8** (replaces P5) | Every Phase A run ends with a 1,000-bin undriven tail. Firing and energy persistence reported per G | §14 E8. `runner.build_pilot_queue`; `PREREGISTRATION.md` §2.2 | Done |
| **E9** | The §4.4 structural report is written into every run folder, pilot included | §14 E9. `runner.write_structure_report` → `structure_report.json` | Done |
| **E10** | Tidy stale text | This file's status lines; `PREREGISTRATION.md` §8; OQ-45 marked; CLAUDE.md §1 rule 3 confirmed to carry the 23 Sep wording | Done |
| **E11** | Benchmark 20,000 and 40,000 with 1 and 3 workers; move `benchmark.campaign_estimate` to the wall-clock model with F1–F4 | §14 E11 | Estimator: done. **Benchmark: not done — the builds wait on OQ-49** |
| **F1** (replaces §13 D3d) | `linear` pokes are never blocked. One `linear` run at G = 1 per (seed, N0, r_poke) gives every grid G by exact scaling. Test scaled against direct at 3 G values now; validate against the pilot next session | §14 F1. `PREREGISTRATION.md` §2.5 | **Not implemented — waits on OQ-50** |
| **F2** | C2 excitable only on the union of C1 windows ± 2 grid steps; C2 `linear` from F1; 5 diagnostic G values if no window | §14 F2. `PREREGISTRATION.md` §2.5; `benchmark.campaign_estimate` | Recorded. Queue builder is next session |
| **F3** | C4 only near the window, with the extension rule. Not a pass/fail criterion | §14 F3. `PREREGISTRATION.md` §2.5 | Recorded. Next session |
| **F4** | All of C1 finishes before any C2 or C4 run starts; C3 at 2,000 any time | §14 F4. `PREREGISTRATION.md` §2.5 | Recorded. Next session |
| **OQ-47** → **F5** | Criterion 5 rewritten: pass test = power law over exponential (R > 0, p < 0.05), lognormal not significantly favoured, range ≥ 2 decades; holds inside the window, not at the two neighbours, at most 1 of 20 surrogates; power check with 100 semi-parametric samples, power < 0.80 → UNDERPOWERED → Stage 1 cannot PASS. Every write-up says the test cannot tell a power law from a lognormal | §14 F5. `PREREGISTRATION.md` §2.6, §3, §4. `measure.fit_avalanche_sizes`, `measure.criterion_5_power`, `measure.discrete_power_law_sample`. `SAGE_ACADEMIC_PARALLELS.md` entry 3.8 | Done. Wiring into `finalise_run` is next session, with the surrogates |
| **F6** | Criterion 6 rewritten: `linear` must not satisfy 1, 2, 3 and 5 together; if it satisfies 1–3 and its criterion 5 is underpowered → INCONCLUSIVE | §14 F6. `PREREGISTRATION.md` §3, §4 | Done |
| **K1** | Kaggle, plan only | §14 K1. `KAGGLE_PLAN.md` | Done — one point raised as **OQ-53** |
| **OQ-48** | Not now | — | Open |

Asked in chat on 2 October 2026, and answered by the author the same day:

| Question | Answer |
|---|---|
| OQ-49 (E1 tie) | "Ask design session." Not implemented |
| OQ-50 (F1 poke and the event-rest counter) | "Ask design session." Not implemented |

### 10.13 Decided 3 October 2026 — CLAUDE.md §14.1

Answers approved by the author on 3 October 2026, recorded verbatim in CLAUDE.md §14.1. Everything below was implemented, tested and committed on 3 October 2026 unless it says otherwise.

| OQ | Answer | Resulting spec change | State |
|---|---|---|---|
| **OQ-49** | When a core chord's two core contacts sit at exactly the same position, a fair coin from the geometry RNG stream decides which takes the outer place (nearer the chord end); the other goes s_min inward. Otherwise their order is kept. Report how often the coin was used | §14.1. `interior._space_core_contacts`; `core_coin_flips` in every interior report. With it, **§14 E1, E2, E3 and E4 are done**: the §13 D5 redraw and its abort path are removed; contacts sit on trimmed chords; the D5 tests are replaced | Done. Coin used on 2.9–3.2% of core chords |
| **OQ-50** | A `linear`-mode poke is an event: it always injects A (σ = +1), is always recorded as a poked event, and sets that point's event-rest counter to n_ref (in the scaled run, for every G). Never blocked | §14.1. `sim.run_steps`. With it, **§14 F1 (a), (b) and (c) are done**: the scaled run (`scaled_gains`), its per-G output folders, its snapshot state, and the scaled-against-direct tests | Done. Event trains identical at 3 G values. F1(d) is next session |
| **OQ-51** | Lag limit for both fits: min(500, trial length // 2), trial length = series length / 10. Half-width = t(0.975, 9) × √(10/9) × bootstrap stderr. Re-run E7; stop and report if mean coverage < 0.93 or any cell < 0.90. D3a: if no candidate length meets the 0.01 target, use 20,000 bins | §14.1. `measure.branching_ratio`, `measure.ci_multiplier`; `lag_limit`, `trial_length`, `ci_multiplier` in every `measurement.json`. `PREREGISTRATION.md` §2.3, §2.6 | Done. **Re-run misses both thresholds: OQ-55** |
| **OQ-52** | Criterion 4 reads "(and 5,000 from C1)" | CLAUDE.md §7; `PREREGISTRATION.md` §3 | Done |
| **OQ-53** | Kaggle is dropped (Acceptable Use Policy risk). `KAGGLE_PLAN.md` kept and marked | `KAGGLE_PLAN.md` | Done |
| Guard on `plan --phase A` | Approved; release once OQ-49 and OQ-50 are built in and tested | `runner._PILOT_BLOCKED_BY` is now empty; the note in `RUNNING.md` is removed | Released |
| **E11** (from §14) | Benchmark at 20,000 and 40,000 with 1 and 3 workers | `scripts/e11_queue_speed.py`, `reports/e11_N*.json` | Done. Report only |

Raised the same day: **OQ-54** (tail-class rounding warning) and **OQ-55** (E7 re-run).

### 10.14 Decided 9 October 2026 — CLAUDE.md §14.2

Answers approved by the author on 9 October 2026, recorded verbatim in CLAUDE.md §14.2. Implemented, tested and committed the same day. Paperwork only: no simulation was run.

| OQ | Answer | Resulting spec change | State |
|---|---|---|---|
| **OQ-54** | Accepted. The tail-class rounding warning stays a warning, not a failure. The tail-rounding share is reported in every run's summary so it stays visible. If any later result suggests short-tail rounding matters, it is flagged to the design session | §14.2. Every `measurement.json` now has a `tail_rounding` entry (share of tail pieces over the threshold, the warning limit, whether the warning fires), for direct runs and for each G of a scaled run. `PREREGISTRATION.md` §2.6 | Done |
| **OQ-55** | The Phase C run length is fixed at 20,000 bins after the transient. This replaces §13 D3a: the pilot no longer selects the run length, though it still reports how the interval narrows, as information. The §14.1 CI rule is accepted as it is. Every report states: "nominal 95% interval; measured coverage about 93% (E7 re-run)". The interval is used only for §13 D3b early stopping and for reporting | §14.2 replaces §13 D3a and the D3a addition in §14.1. `PREREGISTRATION.md` header, §2.2, §2.3, §2.4, §2.5, §2.6, §8. `run.bins_after_transient = 20000` is the fixed length; the three D3a config keys are marked retired. `measure.CI_NOTE` puts the sentence in every `measurement.json` beside the interval. The three `measure.mr_*` settings leave `config.PROVISIONAL_KEYS`, which is now empty. `benchmark.campaign_estimate` defaults to the fixed length | Done |
| **OQ-46** | Closed by the above: the interval's trial split, lag limit and half-width are the §14.1 rule, accepted as it is | — | Closed |

### 10.15 Decided 10 October 2026 — CLAUDE.md §14.3

| OQ | Answer | Resulting spec change | State |
|---|---|---|---|
| **OQ-59** | The internal-class rounding warning is accepted as a warning, with the same handling as OQ-54 | §14.3. Every `measurement.json` now has a `rounding` entry giving, for the tail class and the internal class, the share of pieces over the threshold, the warning limit and whether the warning fires. (It replaces the `tail_rounding` entry of 9 October; the pilot's folders keep the older form.) | Done |

The same message gave work instructions, all carried out on 10 October 2026 and reported in `reports/REPORT_2026-10-10.md`:

| Item | Outcome |
|---|---|
| Fine scan, G = 1.775 to 1.975 | Nine runs, all clean. A graded onset, then a jump. Added to OQ-56 |
| Fix analysis (geometry only) | Reported; nothing recommended |
| Measurement-validity proposal | Candidates tested; a two-part check proposed. Added to OQ-57. Not implemented |
| F1(d) | The scaled linear run reproduces the pilot's 23 direct linear runs exactly: 1,270,635 events, identical trains, identical per-bin counts and m̂. **Validated** |
| Surrogates in `finalise_run` | Done: 20 per run, m̂ for each; on slow-drive runs the §14 F5 pass test for each, and the count passing |
| Avalanche duration fits | Done: reported in `measurement.json`, never a criterion |
| Phase C queue builder with F2–F4 | Done and tested. C1 and C3 plan once `run.final_grid` exists. C2 and C4 are refused for reportable runs until OQ-57, OQ-58 and OQ-60 are settled |
| C4 stiffness draw | Done: same points, threads, chords and contacts as the homogeneous run of the same seed |
| Public-repo check | Reported; nothing changed |
| The N0 = 5,000 spot check | Skipped, as instructed |

### 10.16 Decided 14 October 2026 — CLAUDE.md §15 and §15.1

Decisions from the author, recorded verbatim in CLAUDE.md §15 and §15.1. "Done" means implemented, tested and committed on 14 October 2026.

| Item | Answer | Resulting spec change | State |
|---|---|---|---|
| **OQ-56** → **D1** | Every point gets its own firing threshold θ_i, uniform in [0.5, 1.5] × θ, drawn once from the geometry stream; part of the layout; A = G × θ (nominal); linear events use θ_i; never changes during a run | Whitelist A3 amended (CLAUDE.md §1a). `geometry.draw_thresholds`, called last in `interior.build_interior` (IC-14); the kernel compares u with θ_i in both modes and the F1 scaled run uses θ_i / G; snapshot format 3 stores θ_i and refuses a resume whose rebuilt θ_i differ; `viz_data.json` carries θ_i. Config `firing.theta_spread_low/high`. `tests/test_thresholds.py` | Done |
| **OQ-57** → **D2** | m_direct = 1 − poked fires / all events, driven bins after the transient, is the branching ratio; m̂ stays reported with a validity check (amplitude > 2 SE); a G where they differ by more than 0.05 is flagged in every report; the hum hypothesis tested | `measure.direct_branching_ratio`; `measure.branching_ratio(validity_z=...)`; every `measurement.json` has `m_direct`, `branching_ratio.diagnostics.validity`, `m_comparison`. `scripts/d2_mdirect_check.py` (validation, see OQ-67); `scripts/hum_timescale.py`, `reports/hum_timescale.json` | Done |
| **OQ-58** → **D3** | Saturated = mean firing fraction above 0.8 × bin / (n_ref + 1); criteria 1–3 rewritten in m_direct; 4–6 unchanged with the new window | `measure.saturation`; `measurement.json` has `saturation` and `undriven_tail.self_sustaining`; `runner.in_window`, `window_indices`. `PREREGISTRATION.md` §2.6, §3 | Done |
| **D4** | Phase B grid rule replaced | `PREREGISTRATION.md` §2.3. The grid itself waits for the author's approval | Rule recorded; grid proposed in the A2 report |
| **D5** | Phase A2 pilot | `runner.build_pilot_a2a_queue`, `a2_fine_gains`, `a2_crossing`, `build_pilot_a2c_queue`, `plan --phase A2A/A2B/A2C`; `scripts/run_pilot_a2.py`. `tests/test_pilot_a2.py` | Built and tested; the run waits for the author's go-ahead |
| **OQ-60** → **D6** | C4 extends its band on C4's own m_direct | `runner.c4_extension` (with N2) | Done |
| **D6** | IC-9 to IC-12 accepted as proposed | §9 | Done |
| **D6** | Criterion-5 power check wired into `finalise_run` | Every slow-drive run's `measurement.json` has `criterion_5_power` (IC-13, IC-15) | Done |
| **OQ-61** | D5(c) runs at seed 0 | `runner._A2_SEED` | Done |
| **OQ-62** | Crossing = first fine-scan G inside the window, else the lowest saturated-or-self-sustaining G | `runner.a2_crossing` | Done |
| **OQ-63** | More than 12 fine runs → the smallest multiple of 0.025 that fits | `runner.a2_fine_gains` | Done |
| **OQ-64** → **N1** | m_direct interval: block jackknife, 10 contiguous blocks, t(0.975, 9), provisionally; the validation decides | `measure.DIRECT_CI_NOTE` says "provisionally" in every `measurement.json`. **Validation misses the rule by one cell: OQ-67** | Done; see OQ-67 |
| **OQ-65** → **N2** | F3 in D3 terms: lowest G m_direct < 0.95; highest G saturated or self-sustaining | `runner.c4_extension` | Done |
| **OQ-65** → **N3** | F2 fallback: the 5 grid G whose seed-mean m_direct is closest to 1, excluding saturated runs | `runner._f2_fallback`; one reading question raised as **OQ-66** | Done |
| **OQ-65** → **N4** | Early stopping: m_direct interval entirely below 0.85, or firing fraction over the last 2,000 bins above 0.8 × ceiling | `runner._early_stop_check`; config `run.early_stop_saturation_bins`; `run.early_stop_above` retired | Done |
| C2/C4 planning | Unblocks once N2–N3 are built and tested | `runner._PHASE_C_BANDS_BLOCKED_BY` is empty | Done |

### 10.17 Decided 16 October 2026 — CLAUDE.md §15.1, P1 to P5

Decisions from the author after the Pilot A2 report, recorded verbatim at the end of CLAUDE.md §15.1. "Done" means implemented, tested and committed on 16 October 2026.

| Item | Answer | Resulting spec change | State |
|---|---|---|---|
| **OQ-68** → **P1** | Pacemaker points are accepted as emergent physics, not authored; reported, never hidden | No physics change | Done |
| **OQ-68** → **P2** | A 10-bin stretch is network-quiet if at most 1% of N0 distinct points fire within it. Criterion 2: below the window, a network-quiet stretch begins within 50 bins of the pokes stopping. Criterion 3 and D4: self-sustaining = no network-quiet stretch anywhere in the 1,000-bin tail. Raw firing persistence stays reported | `measure.network_quiet`; every `measurement.json` has `undriven_tail.network_quiet`, `network_quiet_onset_bins`, `self_sustaining` (now network-level) and `raw_firing_never_stops`. The D5 stage planner, the N2 extension rule and `run_results` read the network-level flag. N3 uses saturation only, so it needs no change. Config `measure.network_quiet_bins`, `network_quiet_fraction`. `PREREGISTRATION.md` §2.2a, §2.3, §2.5, §2.6, §3 | Done |
| **P3** | Pacemaker = a point firing at least 100 times in the 1,000-bin tail; report count, thresholds, share of driven-phase events, m_direct without their events (diagnostic) | `measure.pacemakers`, `runner._pacemaker_summary`; every `measurement.json` has `pacemakers` (the share is given over all driven bins and over the post-transient bins m_direct uses). Config `measure.pacemaker_min_tail_events` | Done |
| **OQ-66** → **P4** | Drop a G if any seed is saturated | `runner._f2_fallback`; the refusal is removed | Done |
| **OQ-67** → **P4** | m_direct's interval accepted for 20,000-bin runs; 5,000-bin intervals indicative only | `PREREGISTRATION.md` §2.6 | Done |
| **IC-13, IC-14, IC-15** → **P4** | Accepted as proposed | §9 | Done |
| **P5** | Fine scan: N0 = 2,000 G 1.50–2.00 step 0.025; N0 = 5,000 G 1.30–1.90 step 0.05; seed 0; pilot length plus tail | `scripts/run_finescan_2026_10_16.py` (one command; root `runs/finescan_2026-10-16`). Test in `tests/test_pilot_a2.py` | Built; the run waits for the author |

### 10.18 Decided 18 October 2026 — CLAUDE.md §15.2, T1 to T9

Decisions from the author after the tail-decay report (`reports/TAIL_DECAY_2026-10-18_REPORT.md`), recorded verbatim in CLAUDE.md §15.2. The "State" column is filled in as each item is built; see the 18 October report for what was found on the way.

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-69, OQ-70** → **T1** | The edge is defined by undriven-tail behaviour: below it network activity dies, above it the network sustains itself. The window = G values where non-pacemaker activity fades slowly (neither dies quickly nor holds). m_direct, m-hat reported as diagnostics; m_tail diagnostic only | Window, criteria 1–3 redrafted (T3); OQ-69 and OQ-70 superseded |
| **T2** | Lone pacemakers identified from the layout before any run: each point's own-echo test from a short linear simulation with every other point passive, at each G; validated against the observed pacemakers; tail tests count only non-pacemaker activity | `sage/echo.py` |
| **T3** | Draft criteria 1–3 and the window in `PREREGISTRATION.md` (still DRAFT), every number from a stated principle | `PREREGISTRATION.md` §2.6, §3 |
| **T4** | Criterion 4: a window at every N0, and the shift in window centre per doubling of N0 smaller between 5,000 and N_max than between 2,000 and 5,000. Old wording kept in the amendment log | `PREREGISTRATION.md` §3, §10 |
| **T5** | Propose the Phase C tail length, with costs | Report |
| **T6** | Early stopping (C1, C4): saturated (as N4), or m_direct CI entirely below 0.5 | `runner._early_stop_check`; config `run.early_stop_below` |
| **T7** | D4, F2, F3, N2, N3 updated to the new window | `runner`, `PREREGISTRATION.md` §2.3, §2.5 |
| **T8** | OQ-48: 2–3 N_max options with costs | Report |
| **T9** | C1 grid proposal at N0 = 5,000 and an updated Phase C estimate | Report |

### 10.19 Decided 19 October 2026 — CLAUDE.md §15.3, U1 to U7

Decisions from the author after the T-items report (`reports/T_ITEMS_2026-10-19_REPORT.md`), recorded verbatim in CLAUDE.md §15.3. Built, tested and committed on 19 October 2026.

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-71** → **U1** | Option 1: all of Sage's activity counts, pacemaker groups included; nothing removed after a run. The T2 layout test leaves the criteria and Phase C (its code and report kept as a diagnostic). Observed pacemakers reported descriptively with a rate: at least 0.1 firings per tail bin | `runner._measure`: the tail class from all events (`undriven_tail.class`); the own-echo test no longer runs in a queue (`prepare_layouts` kept as a diagnostic, not called); `measure.pacemaker_min_tail_rate = 0.1` replaces `pacemaker_min_tail_events = 100`; `echo.echo_window_end` uses the rate. `PREREGISTRATION.md` §2.6 |
| **U2** | Criteria 1–3 final under U1: network-quiet = at most 1% of N0 in 10 bins; dies = quiet within the passive forgetting time (40 bins at 2,000, 53 at 5,000, measured likewise at 10,000 on its reference geometry); holds = never quiet in the whole tail; slow fade = between | `runner.reference_passive_fade`, `get_passive_fade` (frozen per N0 on the reference geometry, seed 999, beside the queue; computed by the supervisor before workers start). Measured on the reference geometries on 19 October: **40 bins (N0 = 2,000), 53 (5,000)** — the same as on seed 0 — and **68 bins (N0 = 10,000; sample 65–69)**. `PREREGISTRATION.md` §2.6, §3 |
| **U3** | Tail 2,000 bins for every Phase C run | config `run.undriven_tail_bins = 2000` |
| **OQ-48** → **U4** | N_max = 10,000; the N_max leg and the C2 band start from the C1 window ±2 grid steps and extend 2 steps at a time on the unbracketed side, on their own results | config `run.n_max`; `runner.build_c3max_queue`, `plan --phase C3MAX`, `bracket_extension` (C2, C4, C3MAX). `PREREGISTRATION.md` §2.5 |
| **U5** | The F2 fallback reading confirmed | `runner._f2_fallback` (unchanged) |
| **U6** | Final grid = Grid B, 23 values | config `run.final_grid`; `PREREGISTRATION.md` §2.4 |
| **U7** | Griffiths phase added to the parallels, "to verify" | `SAGE_ACADEMIC_PARALLELS.md` 3.13 |
| — | Pre-registration completed as "FINAL DRAFT — awaiting the author's sign-off", with a one-page summary | `PREREGISTRATION.md`, `PREREGISTRATION_SUMMARY.md`; reportable Phase C planning refused until the sign-off (IC-18) |

### 10.20 Decided 19 October 2026 — CLAUDE.md §15.4, S1 to S6

| Item | Answer | Resulting spec change |
|---|---|---|
| **S1** | The five sign-off readings confirmed as built: C2 and the N_max leg widen on their own results; no 9-value cap on the N_max leg; no C1 window → C4 and N_max skipped, C2 runs the 5 fallback values once, no widening; criterion 4 per seed by window-centre shift per doubling; the evaluator built before Phase C | No code change (already built); `PREREGISTRATION.md` §2.4, §3 |
| **S2** | Measure the speed at N0 = 10,000 and update the estimate | `reports/SIGNOFF_PREP_2026-10-19_REPORT.md` |
| **S3** | Build the criteria evaluator, test it on synthetic cases and on the pilot data | `sage/criteria.py`, `tests/test_criteria.py` |
| **S4** | Record the sign-off only if S3 shows no ambiguity | **Not recorded:** S3 raised OQ-72; the sign-off waits for its answer |
| **S5, S6** | Commands for Phase C and for a private GitHub backup | the report |

### 10.21 Decided 20 October 2026 — CLAUDE.md §15.5

The author's decisions, recorded verbatim in CLAUDE.md §15.5.

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-72** | All four cases accepted exactly as the evaluator does them now: (a) a criterion that fails for every seed while another is inconclusive (seeds disagree, UNDERPOWERED, or not evaluable) → **FAIL**; (b) the control satisfying 1, 2, 3 and 5 for every seed while an excitable criterion fails → **INVALID**; (c) the control satisfying 1, 2, 3 and 5 for one or two seeds only → **INCONCLUSIVE**, INVALID only if all three seeds; (d) at N_max the window is criterion 1's definition applied to the band run there, which must be contiguous and bracketed, otherwise criterion 4 cannot be evaluated | No change to the evaluator (`criteria.VERDICT_PRECEDENCE`, `criteria.overall`, `criteria.window_on_band` as built). The precedence written into `PREREGISTRATION.md` §4; tests for (b) and (c) added to `tests/test_criteria.py` ((a) and (d) were already tested) |
| **S4** | The sign-off: `PREREGISTRATION.md` marked "APPROVED by the author" with the date and commit, frozen from now on; planning guard lifted | `PREREGISTRATION.md` banner, status, §8, §10; `runner._PHASE_C_AWAITING_SIGNOFF = False` (IC-18 released) and its tests; `PREREGISTRATION_SUMMARY.md`, `RUNNING.md` |
| **S6** | Private GitHub backup: remote `origin` = <private backup repository>, push `master`; never public | Git remote only; no file change |
| **S5** | The commands to plan C1 and C3 and start the queue, for the author's own PowerShell window; not to run heavy jobs (such as [another project]) at the same time | The report; `RUNNING.md` |

### 10.22 Decided 22 October 2026 — CLAUDE.md §15.6 (design session, the author's delegation)

Not raised as an OQ: round-2 planning stopped on an error, and the design session read it as a planner gap, not a rule question. No rule changed; `PREREGISTRATION.md` stays frozen.

| Item | Answer | Resulting spec change |
|---|---|---|
| **Split slow-fade set** | Under the frozen pre-registration, a seed whose slow-fade values are not one contiguous range has no C1 window (criterion 1 fails for that seed), exactly like a seed with no slow-fade value. The round-2 legs start from the union over seeds of the C1 windows; seeds without a window contribute nothing. Confirmed against `PREREGISTRATION.md` §2.5 ("forming one contiguous range"), §3 criterion 1 ("form one contiguous range of at least one value"), §2.4 ("the union over seeds of the C1 windows") and §7 (the pilot's split set at N0 = 2,000 read as "no window") | `runner.window_indices` returns no window for a split set instead of stopping planning (it is what C2, C4 and C3MAX planning use). The evaluator already failed criterion 1 for that seed with the reason; unchanged. Tests: `test_a_seed_whose_slow_fade_values_are_split_has_no_window`, `test_criterion_1_per_seed_split_none_and_window` |

### 10.23 Decided 26 October 2026 — CLAUDE.md §15.7

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-73** | Option (A): the frozen rule as written. A run that cannot be fitted is recorded as "not fitted" with its reason, and a criterion that needs it "cannot be evaluated" (`PREREGISTRATION.md` §4). The earlier instruction (B), "pass test does not hold", is withdrawn | `measure.fit_avalanche_sizes`: a fit the `powerlaw` package cannot make (no usable x_min) returns `fitted: false` with the reason, as the existing fewer-than-50 case does, instead of crashing. Run sizes, durations, surrogates and power-check samples all go through it; surrogates and power-check samples without a fit count as not passing, as before. Evaluator unchanged. The 3 C2 linear scaled runs re-finalised from their saved data |

### 10.24 Decided 28 October 2026 — Stage 2 begins (`STAGE2_SPEC.md` §1)

The author's decisions, recorded verbatim in `STAGE2_SPEC.md` §1. Not answers to an OQ.

| Item | Decision | Resulting spec change |
|---|---|---|
| **A1–A5** | Unchanged for Stage 2. (For Stage 3 only: inner regions mirrored left/right so the two outputs are equal. Not now.) | None |
| **Two steps** | Stage 2 runs in two steps: 2a self-steadying alone, tested; then 2b living threads + growth | `STAGE2_SPEC.md` §3 |
| **A6 (proposed)** | Self-steadying: each point keeps a slow running average of its own firing rate (every firing counts, poked or not); above its target its threshold rises a little, below it falls a little; one shared target for all points, declared before any Stage 2 run, never tuned; floor and ceiling; slow, and keeps running during the undriven tail (no special test mode); thresholds start at their Stage 1 values. Added to the whitelist only once the author approves its numbers | Built behind `homeostasis.enabled` (default false; `sage/sim.py`, `sage/config.py`, `sage/snapshot.py`); dev runs only until approved (`runner._A6_AWAITING_APPROVAL`). Questions raised: OQ-74 to OQ-79 |
| **Branch** | Work on git branch `stage2`; `master` stays exactly as Stage 1 ended | Branch `stage2` from `d1b4465` |

### 10.25 Decided 28 October 2026 (second message) — `STAGE2_SPEC.md` §6

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-74** | Approved as recommended. "The target is ONE principle (predicted m = 0.975), applied at each size": r* = 40 × r_poke / N0 = 0.40 / 0.16 / 0.08 per time unit at 2,000 / 5,000 / 10,000 points | `STAGE2_SPEC.md` §2.1, §6. The numbers go into a config only once OQ-78 is approved |
| **OQ-75** | Approved: no linear-mode A6 control; the comparison is A6 off (Stage 1) | None (A6 already refuses linear and scaled modes) |
| **OQ-76** | Approved: the proportional, relative rule θ_i ← θ_i · (1 + (dt/τ_θ)(r_i − r*)/r*) | None (as built) |
| **OQ-77** | Approved: mechanics 1–4 as built | None (as built) |
| **OQ-78** | **Not approved yet.** Numbers stay unlocked | `runner._A6_AWAITING_APPROVAL` stays `True`; A6 not on the whitelist |
| **OQ-79** | Design session reading: "the alternation looks like Stage 1's sharp transition showing through. A slow controller on a cliff-like transition swings across it instead of sitting on it." Test at the real speed first: dev runs only, 2,000 points, seed 0, proposed numbers, no speed-up, G = 1.25, 1.6, 2.0, to 2 × τ_θ; tails from 5 evenly spaced snapshots in the settled phase; a frozen-threshold diagnostic for two stable states. Pre-approved up to 1 hour; ask if longer | `scripts/stage2a_realspeed_2026_10_28.py`; run 28 Oct with the author's go-ahead (117 minutes). Results: `reports/STAGE2A_REALSPEED_2026-10-28.md` and OQ-79 (§8b). OQ-79 stays open |
| **Background task** | Identify the long-running task; stop it if it is the leftover re-finalisation watcher | It was (`STAGE2_SPEC.md` §3 item 0); stopped. Nothing depended on it |

### 10.26 Decided 28 October 2026 (third message) — `STAGE2_SPEC.md` §7

| Item | Decision | Resulting spec change |
|---|---|---|
| **Finding** | Accepted: at fixed thresholds the substrate is bistable (silence or network-wide rhythm), so a slow threshold controller swings across the transition instead of sitting on it | None |
| **B1, calming points** | Build as a dev-only switch, off by default; fraction from the geometry stream in the type hook; reached points made harder to fire for a short time; no use of sign; numbers proposed from stated principles | `sage/mechanisms.py`, `sage/sim.py`, `[calming]` (off). Form and proposals: `STAGE2_SPEC.md` §7.1, §7.3. Raised OQ-80, OQ-81 |
| **B2, tired threads** | Build as a dev-only switch, off by default; resource in [0, 1] scales a firing's strike, used up by firing, recovering with a time constant | `sage/sim.py`, `[tiring]` (off). §7.2, §7.3. Raised OQ-82 |
| **Tests** | Bistability sweeps (A6 off), half/double of each number, then one A6-on real-speed run with the best candidate; ask before more than 1 hour of compute | `scripts/stage2a_b1b2_2026_10_29.py`, smoke-tested. Raised OQ-83 (the test's construction) and OQ-84 (the plan is about 4–6 h) |

### 10.27 Decided 29 October 2026 — `STAGE2_SPEC.md` §8

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-80** | Calming points send NO excitatory strike; when one fires, only the calming effect travels (same reach and delays as measured). The as-built version is kept only as a switch, not tested now | Kernel: a calming firing injects nothing (and uses no thread resource); `calming.strike_excites` (required when calming is on; false in every sweep). Tests: no strike from a firing or a poked calming point, the calming still arrives, ordinary points still strike, the switch reproduces the 28 Oct behaviour. `STAGE2_SPEC.md` §7.1 |
| **OQ-81** | Approved as recommended | None (as built) |
| **OQ-82** | Approved as recommended | None (as built) |
| **OQ-83** | Approved as recommended | None (as built, `STAGE2_SPEC.md` §7.4) |
| **OQ-84** | Part 1 approved; the author starts it himself; Parts 2 and 3 after Part 1 is read | `part1` command (saves after every G; resumable) |
| **Standing rules** | Overnight runs are now allowed. Every decision raised includes 2–3 suggestions (at least 1) with a one-line reason each | `STAGE2_SPEC.md` (top) |

### 10.28 Decided 29 October 2026, after the Part 1 report — `STAGE2_SPEC.md` §9

| Item | Answer | Resulting spec change |
|---|---|---|
| **Correction** | Plain Stage 1 thresholds show no bistability; the two stable states appear only at A6-shaped thresholds | Noted (`reports/STAGE2A_B1B2_PART1_2026-10-29.md`) |
| **OQ-85** | Option 1: both the frozen re-test with B1 + B2 on the 15 saved threshold sets, and the frozen test at Part 3's own settled thresholds | `tonight` steps 1, 2 and 4; `snapshot.transplant_state` (dev only); `scripts/stage2a_frozen.py`; tests `tests/test_stage2a_frozen.py`. Control: two 28 Oct starts reproduced exactly |
| **OQ-86** | Option 3: Part 3 run separately with B1 + B2 and with B2 alone, each followed by its frozen test | `tonight` steps 3 and 4 (G = 2.0; resumable, checkpoint every 10,000 bins) |
| **OQ-87** | Option 1: wait for Part 3 | None |

### 10.29 Decided 29 October 2026, after the Part 3 report — `STAGE2_SPEC.md` §10

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-88** | Option 1: B2 alone goes forward. Half and double each of its 2 numbers, each with an A6 real-speed run; plus the 25-minute re-test of the 28 Oct thresholds with B2 alone. B1 stays built (switch off) | 30 Oct night step 2 (`scripts/stage2a_b2_2026_10_30.py`) |
| **OQ-89** | Options 1 and 3, both with B2 alone: (1) settled thresholds × 1.05, 1.1, 1.2, 1.4, tails until one stops holding; (3) Part 3 again with target 0.2 (dev only), with tails and frozen tests. Plus: the share of tail firing from points that also fired in the last 100 driven bins, against new points | 30 Oct night step 1, run first; `stage2a_frozen.drive_resumable(pre_window)`, `composition`; tests `tests/test_stage2a_night2.py` |
| **OQ-90** | Option 1: leave it | None |

### 10.30 Decided 30 October 2026, after the 30 Oct night report — `STAGE2_SPEC.md` §11

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-91** | Option 1: keep the B2 base numbers (use 0.5, recovery 3) | No swing and no two stable states at half and double of both; the base settles within about 25,000 bins at the target rate | None (the base numbers stay; dev only, nothing locked) |
| **OQ-93** | Option 1: accepted | The hum is the whole network firing almost evenly; no new runs needed | None |
| **OQ-92** | Not answered: tonight's work. Targets 0.25, 0.30, 0.35, 0.40: background tails (5 per stop) and spread; the twin-run perturbation test | — | `STAGE2_SPEC.md` §11; `scripts/stage2a_response_2026_10_30.py`, `scripts/stage2a_twins.py`; tests `tests/test_stage2a_twins.py` |
| Design direction (not yet a rule) | Once lit, a low, spread-out background hum that never goes out on its own; the edge moves to the response to a poke | The author's direction, to be written into the rule book later | Recorded in `STAGE2_SPEC.md` §11 only |
| "5 per stop" (chat, 30 Oct) | 5 tails per stop, starting 0, 100, 200, 300 and 400 bins after it | The author's choice | `STAGE2_SPEC.md` §11.1 |
| A6 in the twin test (chat, 30 Oct) | On | The author's choice | `STAGE2_SPEC.md` §11.1 |

### 10.31 Decided 30 October 2026, after the response report — `STAGE2_SPEC.md` §12

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-95** | Option 1: target 0.40 | The only target tried whose background nearly never went out (24 of 25 tails hold); already the proposed number | A6 dev target 0.40 (not locked) |
| **OQ-96** | Option 1: the same per-point target at every size; check it at 5,000 points (seed 0): tails (5 per stop, 5 stops) and spread | With A6, each point holds its own rate and pokes are about 2% of firing, so the per-point target carries over, not the 1/N0 scaling | `STAGE2_SPEC.md` §12.2; the 2 Nov night |
| **OQ-94** | Option 1: 200 bursts (1 and 5 pokes) at target 0.40, 2,000 points; the averaged extra activity and when it returns inside the background's natural spread. Fix "gone" (quiet from some bin to the end). Chaos reported, not pass/fail | The pattern is runaway at every setting (chaos), so it cannot locate an edge; the amount can | `stage2a_twins.difference` fixed (§12.1); `burst_train` and the bands (§12.2); tests `tests/test_stage2a_twins.py` |
| Rule book direction (draft, not locked) | Pass: (1) the background holds without pokes, not saturated, evenly spread; (2) a burst's extra activity returns within a declared time; (3) no swing, no two stable states. Seeds 1–3; 2,000 / 5,000 / 10,000 points; A6 off as the comparison; chaos reported | The author's direction | `STAGE2A_RULEBOOK_DRAFT.md` rewritten (DRAFT) |

### 10.32 Decided 4 November 2026 (design session; the author's approvals) — `STAGE2_SPEC.md` §13

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-97** | Options 1 + 3: lingering in amount reported, not required; per-region activity from saved runs, report-only. Option 2 skipped | The author's choice | Rule book draft: P2 sets only an upper limit; lingering reported. Option 3: not in the saved runs, raised as OQ-99 |
| **OQ-98** | Option 1: the burst-to-burst interval; a window counts only if both halves agree on the same side | The author's choice | Rule book draft §6; its level raised as OQ-101 |
| Hold rule review | Requested: check the luck-fail maths, both options, and the other rules | The design session's concern | `reports/STAGE2A_RULEBOOK_REVIEW_2026-11-04.md`; OQ-100, OQ-101 |
| Stage 2b / Stage 3 | 2b folded into Stage 3; Stage 3 in a separate worktree/branch; a live interaction window is part of Stage 3 (the author designs it; teacher only, never a dictionary; about 2,000 points live); a STAGE3_SPEC draft only, no code | The author's choice | Branch `stage3`, `STAGE3_SPEC_DRAFT.md`; nothing changed on `stage2` beyond this record |

### 10.33 Decided 4 November 2026 (second message, with an addendum; design session; the author's approvals) — `STAGE2_SPEC.md` §14

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-99** | Option 1: re-make the bursts with each region recorded | The author's choice | `burst_train(region_id=…)` + test; `scripts/stage2a_bursts_regions_2026_11_04.py` (the author starts it) |
| **OQ-100** | Option 1: "holds" = the undriven hum outlasts τ_θ on average (0.98 good, 0.90 clearly not); 129 tails per condition, pass if at most 7 go out. Not locked; Sage improved in dev first | The author's choice | Rule book P1b; OQ-102 |
| **OQ-101** | All suggestion 1s: 98% per half (98.7% for three starts); settles within ±5% of target and drift < 5% per τ_θ; evenness against the 99.5% random upper value (**on hold**, addendum); two stable states only if the same split shows at 2+ stops; P3c passes if flagged points ≤ chance (exact rule: report §6) | The author's choice | Rule book P1a, P2, P3b, P3c; P1d on hold |
| Evenness (addendum) | Any evenness or uniformity requirement is authored and goes through the author. The rule book's evenness parts are ON HOLD | The author's choice | Rule book P1d and §7 marked on hold; OQ-103, OQ-105 |
| Death is final | Once a tail is fully silent nothing may revive it; the dense-spot idea is about rescue before silence | The author's choice | Recorded; it held in every replay |
| Stage 3 definitions | Damage ladder, four-phase test, mirroring, the density note | Design session | `STAGE3_SPEC_DRAFT.md` on `stage3` only |

### 10.34 Decided 5 November 2026 (design session; the author's approvals) — `STAGE2_SPEC.md` §15

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-102** | Test A6 targets 0.45 and 0.50 in dev (2,000 points first), and B1 calming points switched on the same evening (2–3 settings within its declared numbers). Lifetimes with honest intervals; "not saturated" checked at each setting | The author's choice (B1 matches his brakes idea) | `scripts/stage2a_holdrate_2026_11_05.py`, `tests/test_stage2a_holdrate.py` (the author starts it); OQ-106 |
| Dev settings | Any setting chosen in dev is declared before any counted run; counted runs use seeds 1–3 | The author's choice | Rule book draft §2 |
| **OQ-103** | Option 1: no region ever silent, and at least half of the points take part in a held hum's last 500 bins. "Half" is an authored number. Unevenness reported, not judged | The author's choice | Rule book draft P1d (not locked) |
| **OQ-104** | Option 1: save every tail's per-point firings (about 1 MB per tail) | The author's choice | The 5 Nov script saves them; rule book draft §3 |
| **OQ-105** | A6's single target for every point and uniform scattering are kept for 2a and revisited in Stage 3. "Evenly spread" is replaced by the guard (OQ-103) | The author's choice | Rule book draft §1, §2 |
| Stage 3 mirroring | Outputs exactly equal (mirrored) on every layout | The author's choice | `STAGE3_SPEC_DRAFT.md` §3.2 on `stage3` |

### 10.35 Decided 5 November 2026, later (the author, in chat) — `STAGE2_SPEC.md` §16

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-106** | Run all three B1 settings | The author's choice | None: the hold-rate script's default `run` already covers all three |
| Stage 3 wiring | Not mirrored; balance which side food appears on instead | The author's choice | `STAGE3_SPEC_DRAFT.md` §3.2–§3.3 on `stage3` (how to balance: suggestions; the side-switch option flagged) |

### 10.36 Decided 5 November 2026, evening (design session; the author's approvals) — `STAGE2_SPEC.md` §17

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-107** | Option 1: 200 tails each of target 0.45 vs 0.40, from new snapshots; honest intervals and the effective number of independent states | Design session, the author approved | `scripts/stage2a_holdscreen_2026_11_05.py`, `tests/test_stage2a_holdscreen.py` (the author starts it); the measures are declared in the script before the run |
| B1 as built | Dropped (no gain, lowers activity). The author's brakes idea (tired points trigger nearby calming points) is a different trigger, untested, kept for later | Design session, the author approved | B1 stays built and off; `STAGE2A_RULEBOOK_DRAFT.md` §2 note; nothing built for the brakes idea |
| The 22-bin death | Explained in the report, diagnostic only | Design session | `reports/STAGE2A_HOLDRATE_2026-11-05.md`; `scripts/stage2a_quickdeath_2026_11_05.py` |
| Stage 3 | Food sides by option 1; recovery by rarer food at a declared time, no side switch; energy from firing and moving, restored by food; no rest mechanism built | Design session, the author approved | `STAGE3_SPEC_DRAFT.md` §3.3, §3.11, §3.14 on `stage3` |

### 10.37 Decided 6 November 2026 (design session; the author's approvals) — `STAGE2_SPEC.md` §18

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-108** | Option 1: target 0.45 into the rule book draft, not locked. Before the lock: option 2 (prove 98% at 2,000 points) and option 3 (0.45 at 5,000 points), in one combined night script, option 2 first, resumable, exact-match check first | Design session, the author approved | `STAGE2A_RULEBOOK_DRAFT.md` §2 (target 0.45); `scripts/stage2a_night_2026_11_06.py`, `tests/test_stage2a_night_1106.py` (the author starts it). My reading of "prove 98%" (a fixed 240 more tails, one verdict at the end) is declared in the script |
| Stage 3 | Decisions 1–5 (energy with a lower limit on set-point drift; a fixed cost per declared action; A6 option (a); firing cost scaled by all points / living points; food blocks of 10 with measured windows holding whole blocks). The energy reserve approved in principle, with options for the author to confirm. The tiredness shadow and growth fed by food and rest recorded for later | Design session, the author approved | `STAGE3_SPEC_DRAFT.md` §1, §3.3, §3.7, §3.9, §3.12, §3.14–§3.18 on `stage3` |

### 10.38 Decided 6 November 2026 (design session; the author's approval) — `STAGE2_SPEC.md` §19

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-109** | Option 1: 10 new snapshots at 2,000 points, target 0.45, 30 tails each; exact-match check first; resumable; the declared rule applied exactly, nothing adjusted afterwards. If 98% is proven, prepare the lock (lock commit and 3–4 night plan), but do not start the main run | Design session, the author approved | `scripts/stage2a_proof98_2026_11_06.py`, `tests/test_stage2a_proof98.py` (the author starts it) |

### 10.39 Decided 7 November 2026 (design session; the author's approval) — `STAGE2_SPEC.md` §20

| Item | Answer | Reason | Resulting spec change |
|---|---|---|---|
| **OQ-110 A2** | B2 joins the whitelist with A6; the spec line "exactly ONE new whitelist item" is updated | Design session, the author approved | `STAGE2_SPEC.md` §1 and §2. My reading: it takes effect with A6 at the lock, at numbers approved then; dev-only until then; no code guard changed |
| **OQ-110, the rest** | Not decided: one-line list for a quick check; do not lock until approved. The main-run plan is not decided; options asked for, with a safety margin on every estimate | Design session | `reports/STAGE2A_PLAN_OPTIONS_2026-11-07.md` |

### 10.40 Decided 7 November 2026 (design session and the author in chat) — `STAGE2_SPEC.md` §21

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-110 choices 1–5, 8–11** | My recommendations, with choice 10 as 43 stops (up to 4 tails each) | The rule book at the lock |
| **OQ-78** | A6's numbers approved: τ_θ 10,000, τ_rate 25, floor 0.25, ceiling 4, target 0.45 | The whitelist at the lock |
| **OQ-79** | Closed as superseded by B2 | — |
| **Choice 6** | 3 starts at 2,000 points (G 1.00 / 1.45 / 2.00), 1 at 5,000 (G 2.00) | The rule book at the lock |
| **Choice 7** | **2 τ_θ** (replacing 1.5 τ_θ after the G 2.0 run failed the settling rule at 1.5 τ_θ) | The rule book at the lock |
| **Plan** | 2,000 + 5,000 points with the batched hold test (looks after 43, 86 and 150; pass early at 0 then ≤ 2 out; pass at ≤ 8 of 150; fail at 9). The 5,000-point leg is skipped after a FAIL at 2,000. 10,000 points is a declared follow-up, reported beside the verdict. No 4th worker; no cloud | The rule book at the lock |
| **Re-derived** | P2 band 98.1%; P3c limit 126 of 2,000 points, with the exact per-point test | The rule book at the lock |
| **Start check** | Option A before the lock, at 2 τ_θ | `scripts/stage2a_startcheck_2026_11_07.py` |

### 10.41 Decided 7 November 2026 (the author) — `STAGE2_SPEC.md` §22

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-111** | Option 1: the three starts stay; P4 counted over the settled half only; 5,000 points stays at 2 τ_θ. The cost of 3.5 τ_θ to be given. Stated openly in the rule book as decided after the start check | `STAGE2A_RULEBOOK_DRAFT.md` history, §3, §4; the run length goes to OQ-112 |

### 10.42 Decided 7 November 2026 (the author) — `STAGE2_SPEC.md` §23

| Item | Answer | Resulting spec change |
|---|---|---|
| **OQ-112** | 3.5 τ_θ at 2,000 points (293,913 bins); "Write the lock commit." | `STAGE2A_RULEBOOK.md` LOCKED; `STAGE2_SPEC.md` §2 and §5; `sage/stage2a_lock.py`; runner guards released to the locked numbers |

