# Pilot A2 report — 15 October 2026 (CLAUDE.md §15 D5)

Exploratory. **Nothing here counts toward §7.** Data: `reports/pilot_A2_summary.json` (script `scripts/pilot_a2_report.py`); the hum comparison is in `reports/hum_timescale.json` (`scripts/hum_timescale.py`); the D2 validation is in `reports/d2_mdirect_check.json` and `reports/d2_mdirect_check_1000_information.json`. Runs: `runs/pilotA2_2026-10-14/` (30 runs, all clean at commit `990039e`, started by the author). Wall clock about 65 minutes with 3 workers.

---

## 1. In plain words

- **The big jump is gone.** On 9 October the network went from almost nothing to every point firing as fast as its rest period allows, within one small step of G. With every point now having its own threshold, the network-wide transition is spread out: the share of events that are not pokes (m_direct) climbs from 0.02 at G = 1.0 to 0.32 at G = 1.25, 0.82 at G = 1.5 and 0.986 at G = 1.75. At G = 1.75 the network sits at 28% of its ceiling, sustained but not saturated, which no run on the old substrate ever did. It saturates from G = 2.0. The coarse scan has no run between 1.75 and 2.0, so the last step towards saturation is not resolved yet.
- **But a new effect appears at low G: pacemaker points.** From G = 1.3 (N0 = 2,000) a handful of points with low thresholds (θ_i about 0.53 to 0.85) keep firing on their own after the pokes stop, each at about once per rest period. At N0 = 5,000 and G = 1.25 it is **one single point** (θ_i = 0.70) firing alone every 146 steps for the whole undriven tail. The rest of the network is quiet (0.2% of points firing per bin or less).
- **That breaks the "self-sustaining" test as the rules use it.** "Firing never stops in the undriven tail" is met by one pacemaker point. So the rules that use it — the D5(b) fine-scan placement, the D4 grid rule, criterion 2 ("below the window, firing stops within 50 bins") and criterion 3 ("above the window: saturated or never stops") — all treat G = 1.3–1.5 as "above", although m_direct is only 0.45–0.82 there. The automatic fine scan (b) was therefore placed at G = 1.275–1.475, below the region of interest, and the crossing used for (c) was G = 1.3. **I raised this as OQ-68; I changed no rule.**
- **No final grid can be proposed by the D4 rule as written:** it spans G = 1.25 to 1.55, while m_direct reaches 0.95 only near G = 1.70. An information-only alternative (saturated runs alone as the upper anchor) is in §6; it needs 26 values, one over the limit, and rests on a single coarse slope.
- **Size:** at N0 = 5,000, m_direct at the same G is 0.10 to 0.20 higher than at N0 = 2,000, and pacemakers start lower (already at G = 1.25, the lowest value run). By the OQ-62 rule the crossing moves from 1.3 to at most 1.25.
- **m̂ remains unreliable** and disagrees with m_direct by more than 0.05 almost everywhere except at G = 1.75. It reads 0.999 with a strong "valid" amplitude in pacemaker runs (G = 1.3–1.4) where m_direct is 0.45–0.68, and jumps from 0.99 to 0.21 between neighbouring G values (1.4 → 1.425). The validity check does not catch pacemaker runs. **m̂ does not track the hum's fading time** (§5).
- **The linear control behaves as a control should:** m_direct rises slowly to 0.82 at G = 4, never enters [0.95, 1.00), never sustains itself (firing stops within 8 bins), and m̂ fails the validity check at every G.
- **m_direct's interval misses the N1 rule by one cell** (D2 validation, OQ-67): fine for 20,000-bin runs, too narrow on 5,000-bin runs near m = 1. Nothing relies on it yet.

---

## 2. What ran

| Stage | Runs | Rule | Outcome |
|---|---|---|---|
| (a) | N0 = 2,000, seed 0, excitable, G 0.5–4.0 step 0.25 (15) + one F1 scaled linear run | §15 D5(a) | done |
| (b) | 9 runs, G 1.275–1.475 step 0.025 | between the highest coarse G with m_direct < 0.9 (1.25) and the lowest saturated-or-self-sustaining coarse G (**1.5, self-sustaining by pacemakers**) | done |
| (c) | N0 = 5,000, seed 0, G 1.25–1.35 step 0.025 | centred on the crossing = **1.3** (no fine-scan G in the window → lowest saturated-or-self-sustaining G, OQ-62) | done |

Every run: 5,000 bins after the transient, then the 1,000-bin undriven tail; r_poke = 20. Per-run time: 3.6–4.4 min at N0 = 2,000, 13–16 min at N0 = 5,000.

**Frozen constants, rebuilt on the reference geometry (seed 999) with the D1 thresholds:** N0 = 2,000: dt = 4.25296e-3, bin 28 steps, n_ref 141, δ = 0.28125 r_p; N0 = 5,000: dt = 3.02602e-3, bin 29, n_ref 144, δ = 0.28125 r_p. **Identical to the values frozen on 3 October** (the thresholds do not enter the clock or δ). Ceilings: 19.72% and 20.0% of points per bin.

---

## 3. Results per G

m_direct interval: provisional (§15 N1; OQ-67). m̂ interval: nominal 95% interval; measured coverage about 93% (E7 re-run). "valid" = MR amplitude more than 2 SE above zero. **Flag** = |m_direct − m̂| > 0.05. Tail: firing persistence in bins (1,000 = never stops = self-sustaining) and energy persistence. Ignition = first bin with at least half the ceiling's firing; "–" = never. Stored energy is computed on the collapsed stub representation (§13 D2).

### 3.1 N0 = 2,000, excitable — coarse scan (a)

| G | m_direct [CI] | m̂ [CI] | valid | flag | firing / ceiling | saturated | tail firing | tail energy | ignition | tail: events/bin, points |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.5 | 0.000 | 0.999 [0.35, 1.65] | no | **yes** | 0.114% / 0.006 | no | stops at once | 37 | – | 0, 0 |
| 0.75 | 0.000 | 0.999 [0.35, 1.65] | no | **yes** | 0.114% / 0.006 | no | stops at once | 37 | – | 0, 0 |
| 1.0 | 0.019 [0.015, 0.022] | 0.998 [0.13, 1.87] | no | **yes** | 0.116% / 0.006 | no | stops at once | 37 | – | 0, 0 |
| 1.25 | 0.319 [0.308, 0.330] | 0.180 [0.08, 0.28] | yes | **yes** | 0.163% / 0.008 | no | stops at once | 35 | – | 0, 0 |
| 1.5 | 0.819 [0.807, 0.832] | 0.996 [0.94, 1.06] | yes | **yes** | 0.572% / 0.029 | no | **never** (pacemakers) | 1000 | – | 4.6, 68 |
| **1.75** | **0.986 [0.985, 0.986]** | 0.979 [0.94, 1.02] | yes | no | **5.52% / 0.280** | **no** | never | 1000 | – | 107, 1,608 |
| 2.0 | 0.998 | 1.004 [0.48, 1.53] | no | no | 15.8% / 0.803 | **yes** | never | 1000 | 26 | 320, 2,000 |
| 2.25 | 0.9995 | 1.000 | no | no | 18.3% / 0.926 | yes | never | 1000 | 13 | 367, 2,000 |
| 2.5 | 0.9999 | 1.004 | no | no | 19.4% / 0.985 | yes | never | 1000 | 9 | 392, 1,991 |
| 2.75–4.0 | 0.9999–1.0000 | 0.67–1.00 | no | at 3.75 only | 19.6–19.7% / ≥ 0.995 | yes | never | 1000 | 8 → 6 | 394, 2,000 |

### 3.2 N0 = 2,000, excitable — fine scan (b)

| G | m_direct [CI] | m̂ [CI] | valid | flag | firing / ceiling | tail firing | tail: events/bin, points |
|---|---|---|---|---|---|---|---|
| 1.275 | 0.356 [0.348, 0.365] | 0.216 [0.14, 0.29] | yes | **yes** | 0.173% / 0.009 | stops at once | 0, 0 |
| 1.3 | 0.449 [0.396, 0.502] | 0.999 [0.72, 1.28] | yes | **yes** | 0.199% / 0.010 | **never** | 1.25, 19 |
| 1.325 | 0.491 [0.442, 0.541] | 0.999 [0.58, 1.41] | yes | **yes** | 0.215% / 0.011 | never | 1.28, 19 |
| 1.35 | 0.530 [0.479, 0.582] | 0.999 [0.81, 1.19] | yes | **yes** | 0.232% / 0.012 | never | 1.43, 28 |
| 1.375 | 0.557 [0.515, 0.598] | 0.998 [0.91, 1.08] | yes | **yes** | 0.245% / 0.012 | never | 1.39, 20 |
| 1.4 | 0.676 [0.659, 0.693] | 0.991 [0.90, 1.08] | yes | **yes** | 0.326% / 0.017 | never | 1.83, 39 |
| 1.425 | 0.769 [0.763, 0.775] | 0.208 [0.12, 0.29] | no | **yes** | 0.459% / 0.023 | never | 4.24, 54 |
| 1.45 | 0.739 [0.734, 0.744] | 0.203 [0.00, 0.41] | yes | **yes** | 0.408% / 0.021 | never | 2.65, 51 |
| 1.475 | 0.770 [0.766, 0.774] | 0.168 [−0.03, 0.36] | yes | **yes** | 0.455% / 0.023 | never | 2.69, 77 |

None is saturated, none ignites, none is in [0.95, 1.00). m_direct is not monotone at 1.425 → 1.45 (0.769 → 0.739).

### 3.3 N0 = 5,000, excitable — stage (c)

| G | m_direct [CI] | m_direct at N0 = 2,000 | m̂ [CI] | valid | flag | firing / ceiling | tail firing | tail: events/bin, points |
|---|---|---|---|---|---|---|---|---|
| 1.25 | 0.460 [0.452, 0.468] | 0.319 | 0.352 [0.27, 0.44] | yes | **yes** | 0.064% / 0.003 | **never** | 0.20, **1** |
| 1.275 | 0.543 [0.513, 0.573] | 0.356 | 0.998 [0.88, 1.11] | yes | **yes** | 0.075% / 0.004 | never | 0.63, 4 |
| 1.3 | 0.578 [0.564, 0.591] | 0.449 | 0.389 [0.29, 0.49] | yes | **yes** | 0.081% / 0.004 | never | 1.02, 9 |
| 1.325 | 0.649 [0.626, 0.673] | 0.491 | 0.987 [0.66, 1.31] | yes | **yes** | 0.096% / 0.005 | never | 0.68, 17 |
| 1.35 | 0.725 [0.699, 0.751] | 0.530 | 0.995 [0.69, 1.30] | yes | **yes** | 0.122% / 0.006 | never | 1.45, 28 |

### 3.4 Linear control (one F1 scaled run, N0 = 2,000)

m_direct climbs 0.000 (G = 0.5), 0.017 (1.0), 0.217 (1.25), 0.415 (1.5), 0.529 (1.75), 0.625 (2.0), 0.727 (2.5), 0.788 (3.0), 0.811 (3.5), 0.825 (4.0). Firing 0.12–0.68% of points (≤ 0.034 of the ceiling). Firing stops within 0–8 bins in every tail; energy falls to 1% in 37 bins at every G. m̂ fails the validity check at every G (and reads exactly 1.000 at G = 1.75–3.75, as on 9 October). **No G has 0.95 ≤ m_direct < 1.00, so the control has no window.** In linear mode m_direct counts threshold crossings per poke, not branching (linear mode injects nothing on an event).

---

## 4. Gradual or still a cliff?

**The network-wide transition is no longer a cliff on the evidence we have, but it is not yet resolved where it matters.**

- On 9–10 October (one threshold for all points) no run held sustained activity between about 4% and 85% of the ceiling, and the jump to the ceiling came after a waiting time.
- Now: 2.9% of the ceiling at G = 1.5, **28%** at 1.75 (sustained, not saturated, m_direct 0.986), 80% at 2.0 (saturated, ignition after 26 bins). m_direct rises over about 0.75 in G (1.0 → 1.75) instead of about 0.125.
- The step from G = 1.75 to 2.0 is a single coarse step, so whether the approach to saturation is smooth or has a smaller jump in it is not known: the D5(b) fine scan was placed below it (because of the pacemakers, §1). **A fine scan of G = 1.5 to 2.0 at N0 = 2,000 would answer this** (19 runs at 0.025 ≈ 25 min with 3 workers). Not run: it is not in D5, and it needs your approval.
- **New at low G:** pacemakers, described next. They are point-level, not network-level, activity.

### 4.1 Pacemaker points (the cause of OQ-68)

| run | points firing in the tail | their θ_i (network mean 1.00) | interval between their firings |
|---|---|---|---|
| N0 = 5,000, G = 1.25 | **1** | 0.70 | 146 steps (n_ref + 1 = 145) |
| N0 = 5,000, G = 1.3 | 9 | mean 0.63 (0.53–0.70 for the busiest) | 146–292 steps |
| N0 = 2,000, G = 1.3 | 19 | mean 0.66 | 152–301 steps |
| N0 = 2,000, G = 1.5 | 68 | mean 0.74 | 142 steps for the busiest |

A pacemaker fires about once per rest period, for ever, with nothing else firing. **Likely mechanism (inferred from these numbers, not proven):** after a point fires, its own wave keeps reverberating through nearby contacts and free ends (the hum lasts about 37 bins ≈ 1,000 steps), so when the point's rest period ends (142–145 steps) the residual wave at one of its contacts is still above a low θ_i, and it fires again. Since A = G × θ is nominal, a point with θ_i = 0.55 is struck back with up to 2.4 × its threshold. More points means more low-threshold points, which is why pacemakers start at lower G at N0 = 5,000.

---

## 5. Does m̂ track the hum's fading time? (§15 D2)

**No.** For each run, m̂'s implied timescale τ_m̂ = −1 / ln m̂ (bins) against the hum's measured fading: energy persistence (bins until stored energy < 1% of its driven mean), and the amplitude e-folding time 2 × persistence / ln 100.

| runs | τ_m̂ | hum: energy to 1% | hum: amplitude e-fold | ratio τ_m̂ / e-fold |
|---|---|---|---|---|
| dead excitable runs, old and new substrate (G ≤ 1.0) | 660–1,150 bins | 37 bins | 16 bins | **40–70** |
| dead linear runs (all G, both substrates) | 0.2–240 bins (m̂ often exactly 1.000) | 37 bins | 16 bins | 0.01–15 |
| graded range, old fine scan (G 1.775–1.875) | 0.9–66 bins | 34–41 bins | 15–18 bins | 0.05–4 |
| pacemaker runs, new (G 1.3–1.4, N0 = 2,000) | 110–1,015 bins | never fades | – | – |

In the dead runs the hum fades within 16 bins while m̂ implies a timescale 40–70 times longer; across the graded range the hum's fading time hardly changes while τ_m̂ swings by a factor of 70. (A Spearman ρ = 0.92 on the five new excitable runs whose energy faded is not meaningful: three of the five are identical dead runs.) What m̂ does pick up is any slow, persistent component: it reads 0.999 "valid" in the pacemaker runs.

---

## 6. Phase B grid (§15 D4) — **no grid can be proposed by the rule as written**

- Highest G with m_direct < 0.85: **1.5** (0.819). Lowest saturated-or-self-sustaining G: **1.3** (self-sustaining by pacemakers; the lowest saturated G is 2.0).
- The rule's span is therefore **G = 1.25 to 1.55**. The interpolated G where m_direct reaches 0.95 is **about 1.70**, outside the span; the only run in [0.95, 1.00) and not saturated is G = 1.75. A grid on 1.25–1.55 could not contain a window.
- **Information only — if saturated runs alone defined the upper anchor** (the reading that §4.1 suggests, but which is your decision, OQ-68): span 1.25–2.25; the local slope between G = 1.5 and 1.75 is 0.67 per unit G, so the expected window (m_direct 0.95 → 1.00) is about 0.075 wide, starting near G = 1.70; 2 values inside need a step of 0.025 or less. Fine region 1.425–2.0 at 0.025 plus 1.25 and 2.25 = **26 values, one more than the limit of 25.** The slope rests on two coarse runs 0.25 apart, so this estimate is weak.
- **My recommendation:** decide OQ-68 first; then run a fine scan of G = 1.5–2.0 at N0 = 2,000 (and ideally the same at N0 = 5,000) to measure the slope where m_direct actually crosses 0.95, and propose the grid from that.

---

## 7. Measurement checks

- **m_direct against m̂:** flagged (> 0.05 apart) at 35 of the 44 G values reported here (all 15 linear, 20 of 29 excitable); at G = 1.75, the only G inside [0.95, 1.00) and not saturated, they agree (0.986 against 0.979; not flagged).
- **D2 validation of m_direct's interval** (provisional, N1): bias at most 0.0004 everywhere. Coverage at 100 realisations per cell: mean 0.944, one cell 0.89 (m = 0.98, 20,000 bins) — **the N1 rule is not met.** At 1,000 realisations (information only, same settings): mean 0.936, every 20,000-bin cell ≥ 0.934, but 0.924 (m = 0.99) and **0.869** (m = 0.995) at 5,000 bins: the blocks are too short against the correlation time there. Details in OQ-67.
- **Rounding:** the tail and internal warnings are as on 9 October (accepted, OQ-54, OQ-59); per run in each `measurement.json`.

---

## 8. Deviations and things to know

- No rule was changed. The automatic stages followed D5 and OQ-61 to OQ-63 exactly; the consequence that (b) and (c) landed below the region of interest is reported, not corrected.
- `scripts/pilot_a2_report.py` was written while the pilot ran and added afterwards; it reads finished folders only.
- Nothing in this report says the substrate is "critical" or "working". It is an exploratory pilot on one seed.
