# Tail-decay analysis — 18 October 2026

Report only. **No new runs; nothing in the substrate, the measures, the rules or the pre-registration was changed.** OQ-69 and OQ-70 stay on hold. Data: the finished runs of Pilot A2 (`runs/pilotA2_2026-10-14`) and of the 16 October fine scan (`runs/finescan_2026-10-16`), seed 0, both sizes (73 runs, counting each G of the linear control). Script: `scripts/tail_decay_analysis_2026_10_18.py`; numbers: `reports/tail_decay_2026-10-18.json`. Exploratory, one seed; nothing here counts toward §7.

"Driven level" = mean events per bin (poked fires included) over the last 1,000 driven bins. Tail bins are counted from the moment the pokes stop. Network-level tail result = §15.1 P2. Pacemaker = a point with at least 100 tail firings (§15.1 P3).

---

## 1. In plain words

- **The concern is right.** Every G inside the current m_direct window sustains itself after the pokes stop, at both sizes. At N0 = 2,000 (G = 1.65–1.975) the tail is still at 78–101% of the driven level 1,000 bins after the pokes stopped; at N0 = 5,000 (G = 1.50–1.80), 74–101%. None of them fades, and none ever reaches a network-quiet stretch. **The m_direct window, as defined now, is the self-sustaining active phase, not a near-critical band.**
- **The edge lies just below the window.** If the pacemaker points are set aside, the edge between "fades" and "holds" for the rest of the network is clear at both sizes:
  - **N0 = 2,000:** below G = 1.6 the rest of the network falls to a few per cent of its driven level within about 100 bins. At **G = 1.6–1.625 it fades slowly** (to about 50% after 100–200 bins, about 12% after 450–500). From **G = 1.65 it holds.**
  - **N0 = 5,000:** it falls quickly up to G = 1.35. At **G = 1.40 it fades slowly** (0.48 → 0.28 → 0.15). It holds partly at 1.45–1.50 (0.40–0.65) and fully from 1.55.

  The slowly fading runs, the ones nearest the edge, have m_direct = **0.92–0.94 at N0 = 2,000 and 0.84 at N0 = 5,000**, so they sit **below** the current window (0.95 ≤ m_direct < 1.00).
- **Consequence:** if the window were required to fade after the pokes stop, on this seed it would be **empty at both sizes** with the present m_direct bounds. Lowering or replacing those bounds would be a design decision. I have changed nothing.
- **The asked-for decay fit, A(t) = F + C × m_tail^t on the first 300 tail bins, is not a usable estimate at most G.**
  - Where the tail holds, there is no decay to fit: C is not distinguishable from zero and R² ≈ 0.
  - Where only pacemakers are left, the spreading part is gone within a bin or two, too fast to resolve above the floor.
  - Where it is identified (N0 = 2,000, G = 1.475–1.725), m_tail = 0.94–0.996 with R² ≤ 0.30.
  - **The fitted m_tail never exceeds 1 at any G.** There is therefore no "crossing of 1" in the fitted numbers. The fades/holds edge in the tail fractions takes its place.
- **m_tail and m_direct measure different things.** Near the edge the spreading activity fades at about 0.96–0.98 per bin, while m_direct there is 0.77–0.94. The per-bin decay is much slower than a branching process with m = m_direct would give (0.82 per bin would halve in about 3.5 bins; observed is about 30). After the pokes stop, activity is carried by reverberating waves as well as by firings, so a per-bin decay rate mixes the waves' own fading with branching. m_tail is not a clean branching ratio either.
- **Pacemakers look like an individual property of a point, not a collective one.** As G rises, the points that were pacemakers mostly stay pacemakers (70–100% at each step at N0 = 2,000) and new ones join. Pacemakers have low θ_i / G (median 0.39–0.47 across runs), but only a small minority of low-threshold points become pacemakers, so local geometry matters too. This is consistent with a point re-exciting itself through its own echo (inferred, not proven).
- **The linear control behaves as a control should:** tail activity is at most 2.3% of the driven level in bins 1–50 and exactly zero from bin 101 at every G.

---

## 2. Tail activity over time, and the network-level result (item 1)

Fractions of the driven level, mean events per bin in tail bins 1–50 / 101–200 / 451–500 / 951–1,000. "Never" = no network-quiet stretch in the tail (self-sustaining at network level). In = inside the current m_direct window.

### 2.1 N0 = 2,000

| G | m_direct | tail 1–50 | 101–200 | 451–500 | 951–1,000 | network-quiet from | pacemakers | in |
|---|---|---|---|---|---|---|---|---|
| 0.5–1.275 | 0.00–0.36 | 0 | 0 | 0 | 0 | bin 0 | 0 | |
| 1.3 | 0.449 | 0.28 | 0.27 | 0.23 | 0.25 | 0 | 6 | |
| 1.325 | 0.491 | 0.24 | 0.24 | 0.21 | 0.28 | 0 | 5 | |
| 1.35 | 0.530 | 0.31 | 0.30 | 0.28 | 0.23 | 0 | 5 | |
| 1.375 | 0.557 | 0.22 | 0.23 | 0.25 | 0.20 | 0 | 6 | |
| 1.4 | 0.676 | 0.23 | 0.28 | 0.24 | 0.32 | 0 | 7 | |
| 1.425 | 0.769 | 0.47 | 0.48 | 0.43 | 0.57 | 0 | 20 | |
| 1.45 | 0.739 | 0.28 | 0.33 | 0.38 | 0.30 | 0 | 14 | |
| 1.475 | 0.770 | 0.48 | 0.29 | 0.26 | 0.28 | 86 | 13 | |
| 1.5 | 0.819 | 0.65 | 0.38 | 0.38 | 0.38 | never | 22 | |
| 1.525 | 0.817 | 0.35 | 0.24 | 0.32 | 0.34 | 55 | 19 | |
| 1.55 | 0.845 | 0.42 | 0.30 | 0.31 | 0.30 | 56 | 20 | |
| 1.575 | 0.865 | 0.54 | 0.31 | 0.26 | 0.30 | 111 | 21 | |
| **1.6** | 0.919 | 0.81 | 0.70 | 0.48 | **0.32** | never | 54 | |
| **1.625** | 0.941 | 0.86 | 0.80 | 0.54 | 0.56 | never | 94 | |
| 1.65 | 0.961 | 0.83 | 0.78 | 0.85 | 0.78 | never | 167 | in |
| 1.675 | 0.972 | 0.87 | 0.99 | 0.90 | 0.84 | never | 244 | in |
| 1.7 | 0.977 | 0.96 | 0.88 | 0.94 | 0.89 | never | 319 | in |
| 1.725 | 0.982 | 1.01 | 0.86 | 0.85 | 0.92 | never | 377 | in |
| 1.75 | 0.986 | 0.96 | 0.94 | 0.90 | 0.92 | never | 486 | in |
| 1.775–1.975 | 0.991–0.998 | 0.98–1.07 | 0.98–1.04 | 0.98–1.09 | 0.95–1.03 | never | 920–1,708 | in |
| 2.0–4.0 (saturated) | 0.998–1.000 | 1.00 | 0.99–1.00 | 0.99–1.00 | 1.00 | never | 1,760–2,000 | |

At G = 1.3–1.575 the tail settles at once on a flat level of 0.2–0.6 of the driven level: the pacemakers alone. At G = 1.6 the activity runs down over the whole tail; at 1.625 it runs down to about half and stays; from 1.65 it stays near the driven level.

### 2.2 N0 = 5,000

| G | m_direct | tail 1–50 | 101–200 | 451–500 | 951–1,000 | network-quiet from | pacemakers | in |
|---|---|---|---|---|---|---|---|---|
| 1.25 | 0.460 | 0.06 | 0.06 | 0.06 | 0.06 | 0 | 1 | |
| 1.275 | 0.543 | 0.15 | 0.16 | 0.15 | 0.15 | 0 | 3 | |
| 1.3 | 0.578 | 0.26 | 0.24 | 0.23 | 0.24 | 0 | 5 | |
| 1.325 | 0.649 | 0.19 | 0.12 | 0.14 | 0.13 | 0 | 3 | |
| 1.35 | 0.725 | 0.29 | 0.24 | 0.21 | 0.23 | 0 | 6 | |
| **1.4** | 0.836 | 0.62 | 0.51 | 0.43 | 0.41 | 6 | 22 | |
| 1.45 | 0.931 | 0.76 | 0.74 | 0.72 | 0.84 | never | 73 | |
| 1.5 | 0.968 | 0.83 | 0.79 | 0.69 | 0.74 | never | 175 | in |
| 1.55 | 0.987 | 1.05 | 1.07 | 0.97 | 0.88 | never | 489 | in |
| 1.6–1.8 | 0.994–0.9995 | 0.98–1.00 | 0.97–1.00 | 0.98–1.02 | 0.99–1.01 | never | 1,070–4,164 | in |
| 1.85–1.9 (saturated) | 0.9996–0.9997 | 1.00 | 1.00 | 1.00 | 1.00 | never | 4,510–4,726 | |

### 2.3 With pacemakers set aside (supplementary)

The same fractions for the events of **non-pacemaker points only**, each relative to their own driven level. Caveat: at high G most points are pacemakers, and the remaining set is small and biased towards points that fire less in the tail, so these ratios run low there.

| N0 = 2,000, G | 1–50 | 101–200 | 451–500 | 951–1,000 | | N0 = 5,000, G | 1–50 | 101–200 | 451–500 | 951–1,000 |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.4 | 0.11 | 0.15 | 0.11 | 0.18 | | 1.3 | 0.05 | 0.03 | 0.03 | 0.03 |
| 1.45 | 0.08 | 0.09 | 0.14 | 0.11 | | 1.325 | 0.10 | 0.03 | 0.02 | 0.02 |
| 1.5 | 0.44 | 0.03 | 0.03 | 0.03 | | 1.35 | 0.13 | 0.07 | 0.05 | 0.07 |
| 1.525 | 0.16 | 0.06 | 0.12 | 0.12 | | **1.4** | **0.48** | **0.28** | **0.15** | **0.16** |
| 1.55 | 0.23 | 0.09 | 0.09 | 0.09 | | 1.45 | 0.60 | 0.51 | 0.41 | 0.61 |
| 1.575 | 0.40 | 0.12 | 0.05 | 0.10 | | 1.5 | 0.64 | 0.58 | 0.40 | 0.54 |
| **1.6** | **0.68** | **0.49** | **0.12** | **0.03** | | 1.55 | 1.02 | 1.04 | 0.77 | 0.63 |
| **1.625** | **0.71** | **0.53** | **0.13** | **0.18** | | 1.6 | 0.89 | 0.92 | 0.98 | 0.95 |
| 1.65 | 0.58 | 0.48 | 0.68 | 0.56 | | 1.65 | 0.90 | 0.88 | 0.95 | 0.95 |
| 1.675 | 0.69 | 0.91 | 0.79 | 0.66 | | | | | | |
| 1.7–1.8 | 0.88–1.11 | 0.72–1.05 | 0.64–1.17 | 0.70–0.98 | | | | | | |

---

## 3. The decay fit A(t) = F + C × m_tail^t (items 2 and 3)

The fit covers tail bins 1–300. m_tail is given with its curve-fit SE and a moving-block bootstrap 95% range (blocks of 25 bins, 200 resamples), F as a fraction of the ceiling, and R². "Not identified" = C within 2 SE of zero (no decay to measure). Full rows for every G are in the JSON.

| N0 = 2,000, G | m_direct | m_tail ± SE [bootstrap 95%] | F / ceiling | R² | identified | behaviour |
|---|---|---|---|---|---|---|
| ≤ 1.275 | ≤ 0.36 | — (no tail activity) | — | — | — | dies at once |
| 1.3–1.45 | 0.45–0.77 | 0.07–0.998, SE up to 3.6 | 0.000–0.011 | ≤ 0.02 | no | spreading part gone at once; pacemaker floor |
| 1.475 | 0.770 | 0.981 ± 0.008 [0.955, 0.998] | 0.007 | 0.09 | yes | decays to the floor |
| 1.5 | 0.819 | 0.976 ± 0.005 [0.966, 0.983] | 0.011 | 0.29 | yes | decays to the floor |
| 1.525 | 0.817 | 0.978 ± 0.013 [0.888, 0.996] | 0.008 | 0.04 | yes | decays to the floor |
| 1.55 | 0.845 | 0.962 ± 0.020 [0.851, 0.991] | 0.010 | 0.05 | yes | decays to the floor |
| 1.575 | 0.865 | 0.974 ± 0.007 [0.949, 0.990] | 0.012 | 0.16 | yes | decays to the floor |
| 1.6 | 0.919 | 0.998 ± 0.003 [0.993, 0.999] (F at its bound 0) | 0.000 | 0.26 | no | **decays slowly over the whole tail** |
| 1.625 | 0.941 | 0.76 ± 0.11 [0.21, 0.98] | 0.073 | 0.05 | yes | decays to about half, then holds |
| 1.65–1.725 | 0.96–0.98 | 0.937–0.994 | 0.09–0.19 | ≤ 0.30 | mostly yes | **holds** (small dips fitted) |
| 1.75–4.0 | 0.986–1.000 | anything from 0 to 0.99, SE up to 9 | 0.27–1.00 | ≈ 0 | no | **holds** |

| N0 = 5,000, G | m_direct | m_tail ± SE [bootstrap 95%] | F / ceiling | R² | identified | behaviour |
|---|---|---|---|---|---|---|
| 1.25–1.35 | 0.46–0.73 | 0–0.97, SE up to 1.7 | ≤ 0.0014 | ≤ 0.02 | no | spreading part gone at once; pacemaker floor |
| 1.4 | 0.836 | 0.998 ± 0.003 [0.991, 0.998] (F at 0) | 0.000 | 0.18 | no | **decays slowly** |
| 1.45–1.9 | 0.93–1.000 | 0–0.96, SE up to 1.4 | 0.02–0.87 | ≤ 0.02 | no (one exception, 1.55) | **holds** |

**m_tail against m_direct.** Where m_tail is identified, it is 0.96–0.98 while m_direct is 0.77–0.87. A branching process with m = 0.82 would lose about 18% of its activity per generation and halve in about 3.5 bins. The spreading activity here halves in about 30 bins. The same holds for the non-pacemaker fit (m_tail 0.96–0.98 at N0 = 2,000, G = 1.475–1.625; 0.995 at N0 = 5,000, G = 1.4; JSON). After the pokes stop, the substrate keeps ringing (the hum's amplitude falls by e in about 16 bins on its own), and firings ride on that ringing, so the per-bin decay is not a per-generation branching ratio.

**Where m_tail crosses 1:** nowhere in the fitted values; m_tail never comes out above 1. The fit has no way to say "holds" except C ≈ 0, which leaves m_tail undetermined. The change in behaviour from fading to holding is, from the fractions in §2:
- **N0 = 2,000:** between G = 1.625 and 1.65 (slow fading at 1.6 and 1.625);
- **N0 = 5,000:** between G = 1.40 and 1.45 for the rest of the network (partial hold at 1.45–1.50, full hold from 1.55).

---

## 4. Inside the current m_direct window: fades or sustains? (item 4)

| size | window (m_direct) | G values that fade after the pokes stop | G values that sustain themselves |
|---|---|---|---|
| N0 = 2,000 | 1.65–1.975 (14 values) | **none** | **all 14**; tail at 0.78–1.09 of the driven level in every window checked, network-quiet never reached |
| N0 = 5,000 | 1.50–1.80 (7 values) | **none** | **all 7**; tail at 0.69–1.07, network-quiet never reached |

The two window G values nearest a fade are N0 = 2,000, G = 1.65 (total 0.78–0.85; non-pacemakers 0.48–0.68) and N0 = 5,000, G = 1.50 (total 0.69–0.83; non-pacemakers 0.40–0.64). Both still hold.

**Pacemakers versus spreading activity.** As G rises, the points that were pacemakers mostly stay pacemakers and new ones are added. At N0 = 2,000, 70–100% are kept at each step. At N0 = 5,000 it is 33–100%, with only 3–6 pacemakers at the low G values. Pacemakers have low θ_i / G (median 0.39–0.47 across runs), but only a small minority of points with equally low thresholds become pacemakers. At N0 = 2,000, G = 1.5, 689 points have θ_i ≤ 0.844 (the threshold below which 90% of the pacemakers lie), and only 19 of them are pacemakers. So local geometry matters as well as threshold. This is consistent with a point re-exciting itself through its own reverberating wave, an individual property, rather than a collective one. Inferred, not proven.

---

## 5. My view: separating "near the edge" from "sustains itself", and lone pacemakers from spreading activity (item 5)

For the design session and the author to decide. None of this is built.

**Why the gap exists.** With a constant drive h, a subcritical branching process has mean activity h / (1 − m), so m_direct = 1 − h/A recovers m. But any state with A ≫ h, including a self-sustaining one, reads m_direct ≈ 1. The window's lower edge, m_direct = 0.95, only says that activity is about 20 times the poke rate. The driven phase alone cannot tell "near the edge" from "past it"; the undriven tail is the only place where the two differ. So some fade requirement is needed, not optional.

**Proposal 1: add "fades after the pokes stop" to the window, using rules already declared.**
- Criterion 1 becomes: 0.95 ≤ m_direct < 1.00, not saturated, **and not self-sustaining**.
- Criterion 3 already says "above the window = saturated or self-sustaining", so criteria 1 and 3 become mutually exclusive and the gap closes. No new number is introduced.
- **But with P2's present tail test this fails on pacemakers:** near the edge the pacemakers alone exceed 1% of N0 (OQ-70), so no G would qualify. Proposal 1 only works together with Proposal 2.

**Proposal 2: separate lone pacemakers from spreading activity by mechanism, fixed from the layout before any run.**
- **(a) Recommended: a "self-echo" property of each point, computed from the geometry alone.**
  - Inject the strike at point i alone, with every other point passive, and run the linear junction physics.
  - Record the largest |p_J| at i's own contacts once its rest period has ended. Call it echo_i, per unit strike.
  - Point i can be a lone pacemaker at G if G × θ × echo_i > θ_i. Because the junction physics is linear, one computation per point gives every G.
  - This is a property of the layout, decided before any run, so it is not tuned to the data. Its predictions can be checked against the observed pacemakers (§4) before anyone relies on it.
  - The tail test (P2) and any fade measure would then count only the events of points not flagged this way.
  - Cost: one short linear simulation per point, roughly minutes at N0 = 5,000. It is a computation, not a run, but it is new, so it needs approval.
- **(b) Simpler, data-based:** use the declared P3 set (points with at least 100 tail firings) and apply the tail test to the other points only, as in §2.3. It needs no new code beyond reporting, but it breaks down at high G, where nearly every point qualifies, and the set is chosen from the very tail it is used to judge.

**Proposal 3: base the near-edge criterion on a finite fading of the spreading activity, not on m_direct's value.**
- On this seed the fading edge sits at m_direct = 0.92–0.94 (N0 = 2,000) and 0.84 (N0 = 5,000). That is below 0.95, and it differs between sizes, so a fixed m_direct band does not track the edge.
- An option that introduces no new threshold: define the edge G at each size as **the highest grid G whose spreading activity still reaches network-quiet within the tail**. The "near-critical" band is then that G and its neighbour(s), and "above" is every G that holds.
- m_direct stays reported, as a description of how much of the activity the pokes explain.
- This changes what "the window" means, so it is a design decision. It would also change criterion 4: the edges move with size (here 1.625 → 1.40), and whether two sizes share a G depends on the grid step.

**Proposal 4: do not use m_tail as a criterion.** Per-bin decay after the pokes stop mixes wave reverberation with branching (§3), and it cannot represent "holds". It is useful as a diagnostic of how slowly activity fades, not as a branching ratio.

**Two cautions.**
1. The 1,000-bin tail limits what "fades within the tail" can detect. The slowest fade seen here (N0 = 2,000, G = 1.6) took most of the tail, so a G just below a true edge could look self-sustaining only because the tail is too short.
2. All of this is one seed. The edge location varied by 0.2 in G between sizes, and pacemaker numbers depend on each layout's low-threshold points.

---

## 6. What was done

- New: `scripts/tail_decay_analysis_2026_10_18.py` (reads finished runs only) and its output `reports/tail_decay_2026-10-18.json`; this report.
- The pacemaker split (§2.3, §4) and the θ_i / G comparison were computed from the same event logs with the declared P3 definition. They are supplementary, beyond what was asked, and are labelled as such.
- Unchanged: `sage/`, `configs/`, CLAUDE.md, PREREGISTRATION.md, OPEN_QUESTIONS.md. OQ-69 and OQ-70 remain on hold as instructed.
