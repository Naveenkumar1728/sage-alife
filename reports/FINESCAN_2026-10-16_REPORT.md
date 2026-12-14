# Fine scan report — 16 October 2026 (CLAUDE.md §15.1 P5)

Exploratory. **Nothing here counts toward §7.** One seed (0). Data: `reports/finescan_2026-10-16_summary.json` (script `scripts/finescan_report_2026_10_16.py`). Runs: `runs/finescan_2026-10-16/`, 34 runs, all clean at commit `0021765`, started by the author, about 75 minutes with 3 workers. Pilot A2's N0 = 2,000 runs are used where D4 needs them; the network-level tail rule (P2) and the pacemaker count (P3) were recomputed for them from their event logs with the same functions. 5,000-bin intervals are indicative only (§15.1 P4).

---

## 1. In plain words

- **The transition is now gradual at both sizes.** m_direct rises smoothly through 0.95: at **G ≈ 1.64 for N0 = 2,000** (local slope 0.81 per unit of G) and at **G ≈ 1.48 for N0 = 5,000** (slope 0.75). The firing fraction climbs steadily, from about 1% of points to about 15%, with no jump.
- **m_direct never reaches 1.00.** While the pokes are on, some events are always pokes, so m_direct stays below 1 (highest values 0.9984 and 0.9997). The top of the window is therefore set by **saturation**: from G = 2.0 at N0 = 2,000 and from G = 1.85 at N0 = 5,000.
- **A window exists at both sizes (criterion 1, this seed):** G = **1.65–1.975** at N0 = 2,000 (14 scan values) and G = **1.50–1.80** at N0 = 5,000 (7 scan values). **They overlap** at G = 1.65–1.80: four values were measured in both scans, and seven at 0.025 spacing if the N0 = 5,000 window fills its measured range (criterion 4 preview). The window moves down by about 0.16 in G from N0 = 2,000 to 5,000, so at a larger N_max it will probably move further down.
- **The window is identifiable but not narrow.** It spans about 0.33 in G at N0 = 2,000 and runs from 12% to 78% of the firing ceiling. Most of it has m_direct above 0.99.
- **Criterion 2's tail test fails just below the window at both sizes.** Near the crossing, the runs do not go network-quiet within 50 bins of the pokes stopping (N0 = 2,000: G = 1.475 to 1.625; N0 = 5,000: G = 1.45). The reason is pacemakers: just below the window there are 13–94 of them at N0 = 2,000 and 73 at N0 = 5,000, more than the 1% allowance (20 and 50 points). So on this seed, criterion 2 as declared in P2 would fail at both sizes. **This is a result, not a reading**; it is OQ-70.
- **The D4 grid rule, as written with the network-level tail test, still gives no usable grid.** The lowest network-self-sustaining G at N0 = 2,000 is 1.5, so the span is G = 1.30–1.75. That ends inside both windows, so the grid would contain no G above the window and criterion 3 could not be tested (OQ-69). I propose options in §6. **My recommendation is Option B:** saturation alone as D4's upper anchor, 22 values from 1.30 to 2.25. It needs your approval as a rule change.
- **m̂ agrees with m_direct inside the window** (within 0.05 everywhere except one saturated run). Below the window they are flagged apart at every G: m̂ mostly reads 0.95–0.999 there, but 0.39 at N0 = 5,000, G = 1.3.

---

## 2. Results per G

Tail: the first network-quiet stretch, in bins after the pokes stop ("never" = self-sustaining at network level, §15.1 P2). Pacemakers: points firing at least 100 times in the tail (P3). Flag: |m_direct − m̂| > 0.05. In = inside [0.95, 1.00) and not saturated.

### 2.1 N0 = 2,000 (ceiling 19.72% of points per bin; 1% of N0 = 20 points)

| G | m_direct [CI] | without pacemakers | firing / ceiling | saturated | network-quiet from | pacemakers (share of driven events) | m̂ | flag | in |
|---|---|---|---|---|---|---|---|---|---|
| 1.500 | 0.819 [0.807, 0.832] | 0.737 | 0.57% / 0.029 | no | **never** | 22 (31%) | 0.996 | yes | |
| 1.525 | 0.817 [0.812, 0.821] | 0.762 | 0.56% / 0.028 | no | 55 | 19 (23%) | 0.952 | yes | |
| 1.550 | 0.845 [0.838, 0.851] | 0.798 | 0.65% / 0.033 | no | 56 | 20 (23%) | 0.983 | yes | |
| 1.575 | 0.865 [0.858, 0.871] | 0.829 | 0.75% / 0.038 | no | 111 | 21 (21%) | 0.986 | yes | |
| 1.600 | 0.919 [0.914, 0.923] | 0.866 | 1.20% / 0.061 | no | never | 54 (38%) | 0.995 | yes | |
| 1.625 | 0.941 [0.938, 0.945] | 0.918 | 1.59% / 0.081 | no | never | 94 (28%) | 0.995 | yes | |
| **1.650** | 0.961 [0.959, 0.964] | 0.923 | 2.35% / 0.119 | no | never | 167 (50%) | 0.998 | no | **in** |
| 1.675 | 0.972 | 0.939 | 3.12% / 0.158 | no | never | 244 (56%) | 0.994 | no | in |
| 1.700 | 0.977 | 0.944 | 3.79% / 0.192 | no | never | 319 (61%) | 0.988 | no | in |
| 1.725 | 0.982 | 0.958 | 4.59% / 0.233 | no | never | 377 (61%) | 0.996 | no | in |
| 1.750 | 0.986 | 0.961 | 5.52% / 0.280 | no | never | 486 (65%) | 0.979 | no | in |
| 1.775 | 0.991 | 0.963 | 7.64% / 0.387 | no | never | 920 (82%) | 0.999 | no | in |
| 1.800 | 0.994 | 0.975 | 9.79% / 0.496 | no | never | 1,071 (82%) | 0.998 | no | in |
| 1.825 | 0.996 | 0.979 | 11.3% / 0.573 | no | never | 1,200 (84%) | 0.995 | no | in |
| 1.850 | 0.996 | 0.981 | 12.3% / 0.623 | no | never | 1,298 (86%) | 0.988* | no | in |
| 1.875 | 0.997 | 0.982 | 13.2% / 0.667 | no | never | 1,425 (89%) | 0.993* | no | in |
| 1.900 | 0.997 | 0.983 | 13.8% / 0.700 | no | never | 1,497 (90%) | 0.997 | no | in |
| 1.925 | 0.998 | 0.984 | 14.4% / 0.731 | no | never | 1,569 (91%) | 0.993* | no | in |
| 1.950 | 0.998 | 0.985 | 15.0% / 0.759 | no | never | 1,652 (93%) | 0.999* | no | in |
| 1.975 | 0.998 | 0.986 | 15.4% / 0.783 | no | never | 1,708 (94%) | 1.004* | no | in |
| 2.000 | 0.998 | 0.986 | 15.8% / 0.803 | **yes** | never | 1,760 (95%) | 1.004* | no | |

\* m̂ fails its validity check. Pilot A2 (same seed) below this scan at network level: G ≤ 1.45 network-quiet from bin 0 (up to 20 pacemakers at 1.425); G = 1.475 network-quiet from bin 86.

### 2.2 N0 = 5,000 (ceiling 20.0%; 1% of N0 = 50 points)

| G | m_direct [CI] | without pacemakers | firing / ceiling | saturated | network-quiet from | pacemakers (share) | m̂ | flag | in |
|---|---|---|---|---|---|---|---|---|---|
| 1.30 | 0.578 [0.564, 0.591] | 0.509 | 0.08% / 0.004 | no | 0 | 5 (14%) | 0.389 | yes | |
| 1.35 | 0.725 [0.699, 0.751] | 0.687 | 0.12% / 0.006 | no | 0 | 6 (12%) | 0.995 | yes | |
| 1.40 | 0.836 [0.825, 0.847] | 0.761 | 0.20% / 0.010 | no | 6 | 22 (32%) | 0.995 | yes | |
| 1.45 | 0.931 [0.926, 0.935] | 0.875 | 0.45% / 0.022 | no | **never** | 73 (45%) | 0.994 | yes | |
| **1.50** | 0.968 [0.964, 0.972] | 0.934 | 0.91% / 0.045 | no | never | 175 (52%) | 0.999 | no | **in** |
| 1.55 | 0.987 | 0.966 | 2.02% / 0.101 | no | never | 489 (63%) | 0.998 | no | in |
| 1.60 | 0.994 | 0.981 | 4.26% / 0.213 | no | never | 1,070 (72%) | 0.996 | no | in |
| 1.65 | 0.997 | 0.987 | 6.48% / 0.324 | no | never | 1,647 (78%) | 0.998 | no | in |
| 1.70 | 0.999 | 0.994 | 11.5% / 0.573 | no | never | 3,217 (88%) | 0.999 | no | in |
| 1.75 | 0.9993 | 0.996 | 13.8% / 0.692 | no | never | 3,724 (90%) | 0.991* | no | in |
| 1.80 | 0.9995 | 0.996 | 15.2% / 0.759 | no | never | 4,164 (93%) | 0.996* | no | in |
| 1.85 | 0.9996 | 0.996 | 16.4% / 0.818 | **yes** | never | 4,510 (96%) | 0.947* | **yes** | |
| 1.90 | 0.9997 | 0.996 | 17.2% / 0.858 | yes | never | 4,726 (98%) | 0.989* | no | |

---

## 3. Crossings and windows

| | N0 = 2,000 | N0 = 5,000 |
|---|---|---|
| m_direct = 0.95 (interpolated) | **G = 1.636** (between 1.625 and 1.65; slope 0.81 per unit G) | **G = 1.476** (between 1.45 and 1.50; slope 0.75) |
| m_direct = 1.00 | **never** (highest 0.9984) | **never** (highest 0.9997) |
| m_direct without pacemakers = 0.95 (diagnostic) | G = 1.711 (slope 0.54) | G = 1.525 (slope 0.63) |
| lowest saturated G | 2.0 | 1.85 |
| window (criterion 1) on the scan | **1.65–1.975**, contiguous, 14 values | **1.50–1.80**, contiguous, 7 values |

**Criterion 4 preview (this seed only):** the windows share **1.65, 1.70, 1.75, 1.80** (measured in both scans), and **1.65–1.80 at 0.025 spacing** (7 values) if the N0 = 5,000 window covers its whole measured range, which its smooth curve suggests but its 0.05 scan does not show directly. So a shared G exists at these two sizes. The lower edge moved down by 0.16 and the saturation edge by 0.15 between N0 = 2,000 and 5,000. Whether a shared G survives at N_max is not known.

---

## 4. Criterion 2 preview: the tail test, just below the window

Criterion 2 needs, at every G below the window, m_direct < 0.95 **and** a network-quiet stretch beginning within 50 bins of the pokes stopping. I read "within 50 bins" as an onset of at most 50 bins. On this seed:

- **N0 = 2,000:** m_direct < 0.95 holds below the window. The tail test holds up to G = 1.45, then fails at **1.475 (onset 86), 1.5 (never), 1.525 (55), 1.55 (56), 1.575 (111), 1.6 (never), 1.625 (never)**.
- **N0 = 5,000:** the tail test holds at 1.30–1.40 (onsets 0, 0, 6) and fails at **1.45 (never)**.
- **Why:** the number of pacemakers just below the window, 13–94 at N0 = 2,000 and 73 at N0 = 5,000, is above the 1% allowance (20 and 50 points). They fire about once per rest period (about every 5 bins), so every 10-bin stretch holds more distinct points than the allowance. The result is not monotone in G (1.5 never quiet, 1.525 quiet from bin 55), because the pacemaker count hovers around the allowance there.

So under P2 as declared, criterion 2 would fail on seed 0 at both sizes. I have changed nothing. OQ-70 asks whether that is the intended reading.

---

## 5. Pacemakers (P3)

- Their number grows with G at both sizes: at N0 = 2,000 it is 0 below G = 1.3, 6 at 1.3, 22 at 1.5, 94 at 1.625, 167 at 1.65 and 1,760 at 2.0.
- Just below the window they produce 21–38% of driven events at N0 = 2,000 (32–45% at N0 = 5,000, G = 1.40–1.45). Without them, m_direct reaches 0.95 later, at G = 1.71 instead of 1.64 at N0 = 2,000, and 1.52 instead of 1.48 at N0 = 5,000.
- **Inside and above the window the P3 definition stops picking out special points.** Once the network sustains itself, most points fire about once per rest period, so "fires at least 100 times in the tail" covers 50–98% of all points (167 to 4,726). "m_direct without pacemakers" then removes most of the network. Both are reported as P3 asks, but they say little in that range.

---

## 6. Phase B grid (§15 D4 with the §15.1 P2 network-level rule)

**As written:** highest G with m_direct < 0.85 at N0 = 2,000: **1.55**. Lowest saturated-or-network-self-sustaining G: **1.5** (22 pacemakers plus a few other points; 1.6 onwards is self-sustaining throughout). Span: **G = 1.30–1.75.** That span ends inside the window at both sizes (window up to 1.975 at N0 = 2,000 and 1.80 at N0 = 5,000), so no grid G would lie above the window and criterion 3 could not be tested. **D4 as written gives no usable grid (OQ-69).** Options:

| option | grid | values | N0 = 2,000: in window / above | N0 = 5,000: in window / above | comment |
|---|---|---|---|---|---|
| **A** — D4 as written | 1.30, 1.40, 1.50, then 1.525–1.75 step 0.025 | 13 | 5 / **none** | 11 / **none** | follows the rule; criterion 3 untestable at both sizes |
| **B** — saturation alone as D4's upper anchor *(recommended)* | 1.30, 1.35, 1.40; 1.425–1.70 step 0.025; 1.75–2.00 step 0.05; 2.25 | **22** | 8 / 2 (2.0, 2.25) | 11 / 5 (1.85–2.25) | brackets both windows; 0.025 steps cover both crossings (expected window width by slope ≈ 0.06–0.07 in G, so ≥ 2 values); span 1.30 = 0.25 below 1.55, 2.25 = 0.25 above the lowest saturated G (2.0) |
| **B′** — B plus 1.15 and 1.25 | as B, plus 1.15, 1.25 | 24 | as B | as B | margin for C3 at N_max, where the window will probably sit lower and criterion 2 needs the lowest grid G to have m_direct < 0.90 |

Option B departs from D4 as written (its upper anchor ignores the self-sustaining arm), so it needs your approval. None of the options changes the criterion 2 result in §4.

---

## 7. Deviations and things to know

- No rule was changed. The two observations that need a decision are OQ-69 (D4 cannot bracket the window) and OQ-70 (criterion 2 fails just below the window because of pacemakers).
- Pilot A2's runs were not re-measured on disk. P2 and P3 for them were recomputed in the report script only, from their event logs.
- One seed. Nothing here says the substrate is "critical" or "working".
