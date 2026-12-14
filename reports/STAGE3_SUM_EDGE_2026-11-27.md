> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 summed-activation edge map (27 Nov 2026)

**Dev only, never counts.** The activation-rule switch is a dev switch, not on the whitelist.
Nothing is locked. Data: `reports/stage3_sum_edge_2026-11-27/` (summary.json, figure). Runs:
`sage-s3dev11/runs/stage3_sum_edge`, from a pinned copy at commit 89b4955; 9 jobs, about 65 min.

## In plain words

- **The plain sum can be held near the target.** On all 3 layouts, A6 brought the plain-sum
  network to the target rate and kept it there: the last 50 windows average 1.00×, 1.00× and
  0.99× the target, with no saturated window. Two layouts went silent for a while first (102 for
  6 windows, 103 for about 20) and came back on their own.
- **The leaky sum cannot be held.** It swings between near-silence and 2–3× the target, with
  sharp jumps either way, on every layout. It never stayed in the ±25% band for 50 windows.
- **The signed leaky sum dies and stays dead.** It ran hot (about 2.4×) for 35–40 windows, then
  went silent on every layout. Its thresholds sat on A6's floor (0.25), so A6 could not lower
  them any further to bring it back.
- **So only the plain sum is worth probing**, unless the leaky or signed rules are changed. Your
  call.

## What was run (declared before running)

- **Start:** each layout's dev start (built rule, settled at the locked target 0.45). No ports,
  no calming, no bundle. Life world, energy held, the settle world seeds. A6 at the locked
  numbers (target 0.45, floor 0.25, ceiling 4.0).
- **Scan:** every threshold × a factor, then 3 windows. A factor is "alive" if its 3rd window is
  at least 0.1× the target.
- **Edge run:** from the largest alive factor, 200 windows with A6 on.
- **Readout:**
  - "held" = some 50-window stretch stays within ±25% of the target;
  - silent = a window below 0.1× the target; saturated = above 2×.

## Scan (rate / target in the 3rd window)

| rule | factor → rate | edge |
|---|---|---|
| sum | ×1: 3.45, ×1.3: 2.7, ×1.5: 2.0, ×1.6: 1.6, ×1.7: 1.1, **×1.8: 0 (101), 0.7 (102, 103)**, ×1.9 and up: 0 | ×1.7 / ×1.8 / ×1.8 |
| leaky | ×0.5: 3.3, ×0.7: 2.2, ×0.75: 0.8–1.25, ×0.8: 0.5, ×0.9: 0.13–0.20, ×1: 0.03–0.08 | ×0.95 / ×0.9 / ×0.95 |
| signed leaky | ×0.3–0.5: 2.4–2.6, **×0.6 and up: 0** | ×0.5 on all |

The three layouts agree closely; values are per layout in `summary.json`.

- The plain sum falls steeply but not as a cliff: between ×1.5 and ×1.8 there are rates of
  0.7–1.6×. So the earlier first look (no middle at all) was too coarse.
- The leaky sum's scan also shows middle rates (×0.75–0.85). It is the long run with A6 that
  fails.
- The signed leaky sum has a true cliff in the scan: about 2.5× at ×0.5, and nothing at ×0.6.

## Edge runs (200 windows, A6 on)

| rule | layout | from | held ±25% for 50 windows? | first held window | silent / saturated share | last-50 rate | threshold start → end |
|---|---|---|---|---|---|---|---|
| sum | 101 | ×1.7 | **yes** | 0 | 0.5% / 0% | 1.00 | 0.85 → 0.87 |
| sum | 102 | ×1.8 | **yes** | 76 | 4% / 0% | 1.00 | 0.90 → 0.87 |
| sum | 103 | ×1.8 | **yes** | 30 | 11% / 0% | 0.99 | 0.89 → 0.87 |
| leaky | 101 | ×0.95 | no | – | 47% / 14% | 0.84 (swinging) | 0.47 → 0.37 |
| leaky | 102 | ×0.9 | no | – | 45% / 19% | 1.32 (swinging) | 0.45 → 0.38 |
| leaky | 103 | ×0.95 | no | – | 64% / 10% | 0.66 (swinging) | 0.47 → 0.36 |
| signed leaky | 101 | ×0.5 | no | – | 83% / 12% | 0.00 | 0.26 → 0.25 (floor) |
| signed leaky | 102 | ×0.5 | no | – | 80% / 15% | 0.00 | 0.26 → 0.25 (floor) |
| signed leaky | 103 | ×0.5 | no | – | 82% / 14% | 0.00 | 0.26 → 0.25 (floor) |

**Is the hum alive?**

- **Sum: yes.** In the last 50 windows no bin is empty on any layout. Before that, there are
  silent stretches: 101 for 1 window (104), 102 for 6 (70–75), 103 for about 20 (10–29). Each
  recovered and then held.
- **Leaky:** it is alive only in bursts. In the last 50 windows, 0.2%, 9% and 31% of bins are
  empty.
- **Signed leaky: no.** About 70–75% of bins are empty in the last 50 windows; the rest carry
  only a trickle.

The three sum runs end at the same mean threshold, about 0.87 (the built-rule start is about
0.50).

## Readings (written after seeing the data)

- **Leaky: a slow-fast swing, not noise.**
  - While it is near-silent, A6 slowly lowers the thresholds (0.47 → about 0.36).
  - Once they are low enough, the network ignites all at once at 2–3×.
  - A6 then raises them again until it collapses.
  - The jumps are much faster than A6, so A6 overshoots every time. A one-bin memory seems to
    make ignition all-or-nothing. This is untested.
- **Signed leaky: stuck at A6's floor.**
  - The ×0.5 start put the thresholds at 0.26, just above the floor of 0.25.
  - Negative waves cancel positive ones, so a point needs a lot of same-sign input to fire.
  - Once the network went quiet, A6 could not lower the thresholds any further.
  - This is a property of the floor value and the start, not proof that the rule can never
    hold.
- **Sum: the edge is steep, and A6 can still hold it.** The silent stretches show the edge is
  close: a dip can tip the network into silence, and A6 then needs a few to 20 windows to bring
  it back.

## Caveats

- Life world, energy held, no ports, no calming, no bundle, 3 dev layouts, 200 windows. Each
  start is the built-rule start state, scaled.
- The 0.1× "alive" mark, the ±25% band, the 50-window stretch and the factor steps are dev
  values, declared before running.
- The sum runs were not checked against a settle rule (±5%, thresholds moving < 0.5%). By eye
  they are flat over the last 50 windows (thresholds 0.865–0.866).
- After the run, the figure legends were moved below the panels (presentation only).
- No probe has been run yet: no bundles, no smell, no a2, no lean measured.
- Nothing here shows anything about meaning, cognition or consciousness.

## Decision for the author

1. Go ahead with Stage 1 probes on the **plain sum only**: settle, 50-window hum check, no-bundle
   probes. Start from each layout's edge-run end state. Yes / no?
2. Drop leaky and signed leaky, or try a change: a lower floor, a slower A6, or a longer τ?
