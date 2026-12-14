> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 balanced-settle probe: plain sum, settled with a2 (6 Dec 2026)

**Dev only, never counts.** The plain-sum rule, a2 local calming and the ports are dev switches,
not on the whitelist. Nothing is locked. B0/B3 stay on hold. Data:
`reports/stage3_sum_a2_settle_2026-12-06/` (summary.json, figure). Runs:
`sage-s3dev14/runs/stage3_sum_a2_settle_fix`, from a pinned copy at commit ba7ff17; about 1 h.

## In plain words

- **Settled with a2, the hum is healthy on all 3 layouts.** It held through 50 windows with no
  input at all: no silent window, and every window at 0.94–1.08× the target. During the probes
  the rate was on target, 0.47 per point per time unit against 0.45.
- **But the lean does not leave the nose.** At smell 1× it is about 0 from 1 hop on. At 5× it is
  slightly *away* at 1 hop (−0.058, negative on all 3 layouts) and about 0 beyond. The muscle is
  about 0. Moves toward food: 43–44%, at or a little below chance.
- **So the 4-hop reach of 27 Nov came from near-silence, not from summing.** Once A6 settles the
  network with a2 on, the plain sum looks like the built rule: the lean is strong at the nose
  and gone one hop out.
- **Decision (rule declared before the run):** the hum holds on all 3 layouts, and the rate is
  within ±25% of the target. But the lean does not reach 3 hops in either smell condition. So:
  **stop and report; no bundles.**

## A bug, found and fixed during the job

- **What went wrong:** the first run (commit 2043b55) settled the network and ran the hum check
  with B1's **wide** reach. Its probes used a2's **local** reach.
- **The symptom:** the probes started from a state settled under different calming, and ran at
  about 1.4× the target.
- **What was done:** I found it before writing the report, fixed it (ba7ff17), and re-ran the
  whole job in a new folder.
- **The first run's output** is kept, labelled as not an a2 result, in
  `reports/stage3_sum_a2_settle_2026-12-06_BUG_wide_calming/`. Nothing in this report comes from
  it.

## What was run (declared before running)

- **Start:** each layout's plain-sum settled state (27 Nov).
- **Settle, a2 on:** life world, energy held, chunks of 50 windows. Settled when a chunk's rate is
  within ±5% of 0.45 and the mean threshold moved < 0.5%. At least 100 windows, at most 400.
- **Hum check:** 50 windows with no world pokes, a2 on.
- **Probes:** a2 on, smell 1× and 5×. Clamped world, ports apart, 76 windows, each run from the
  a2-settled state.

## Settle

| layout | settled after | chunks (rate / target, threshold change, silent windows) |
|---|---|---|
| 101 | 250 windows | 0.08, −10.7%, 38 → 0.39, −7.2%, 15 → 0.80, −2.5% → 0.91, −0.9% → 0.98, +0.0% |
| 102 | 250 | 0.06, −10.9%, 41 → 0.37, −7.6%, 22 → 0.87, −1.4% → 0.95, −0.4% → 1.01, +0.4% |
| 103 | 200 | 0.02, −11.3%, 45 → 0.39, −7.5%, 22 → 0.88, −1.7%, 3 → 0.99, −0.0% |

- Switching a2 on first silenced the network, as on 27 Nov. A6 then lowered the mean threshold
  from about 0.86 to about 0.70, and the rate came back to the target in 150–250 windows.

## Hum check (50 windows, no input)

| layout | silent windows | lowest window | last window |
|---|---|---|---|
| 101 | 0 | 0.94× | 1.07× |
| 102 | 0 | 0.96× | 1.03× |
| 103 | 0 | 0.96× | 1.08× |

- Without a2 (27 Nov), the hum died on 101 and 102 when input stopped. Settled with a2, it held on
  all 3.

## Probes (pooled over 3 layouts; z in brackets)

| | nose | 1 hop | 2 hops | 3 hops | 4 hops | 5+ hops | muscle | toward / tie | rate | reach |
|---|---|---|---|---|---|---|---|---|---|---|
| a2 ×1, settled (this run) | +0.377 | −0.000 | +0.004 (2.1) | +0.003 (2.0) | +0.001 | +0.001 | −0.005 | .43 / .03 | 0.467 | none |
| a2 ×5, settled (this run) | +0.569 | **−0.058 (−15.5)** | +0.002 | +0.003 (2.2) | +0.001 | −0.001 | −0.002 | .44 / .03 | 0.469 | none |
| a2 ×1, unsettled (27 Nov) | +0.842 | +0.422 | +0.337 | +0.166 | +0.117 | +0.065 | −0.003 | .29 / .36 | 0.088 | 4 hops |
| a2 ×5, unsettled (27 Nov) | +0.937 | +0.197 | +0.210 | +0.151 | +0.140 | −0.004 | −0.025 | .24 / .49 | 0.075 | 4 hops |

- **Per layout, 1 hop at 5×:** −0.081, −0.028, −0.065. No 2- or 3-hop value is positive on all
  3 layouts at z ≥ 3.
- **Firing:** resting share 0.28; no silent window and no empty bin in any probe. Muscle points
  fire about 12 times per window. The rate stays at 0.93–1.08× the target in every window.
- **Moves:** 180 food windows per condition. Chance is 50%, about ±7% at 95%, so 43–44% is at or
  a little below chance.

## Readings (written after seeing the data)

- **The quiet regime was the active ingredient.** In a near-silent network, the smell's own wave
  spreads. In a network humming at its target, it does not. That holds whether a point's
  activation is the largest wave at one contact or the sum over its contacts.
- **The slight lean away at 1 hop at 5×** matches the built rule with a2 at 5× (−0.110, 26 Nov),
  only smaller. Calming points in the nose hold their neighbours back.
- **For the bundle question,** summing alone is not the missing piece at a healthy rate. Whatever
  carries a lean onward would have to work while the hum is at its target.

## Caveats

- Clamped world, energy held, 76 windows per run, 3 dev layouts.
- The settle and probe rules and the reach rule are dev values, declared before running. The
  readings were written after seeing the data.
- a2's reach records come from the quiet probe (they depend on the layout only).
- Parked as before: the leaky and signed leaky sums. Signed activation will matter later for
  inhibition.
- Nothing here shows anything about meaning, cognition or consciousness.
