> **Stage 3: in development, no results claimed.** Nothing here is a counted run.

# Stage 3 — the dim probe (Task C), with the activation readout

10 December 2026. A development run, so it never counts. It changes no rule, verdict or lock.
A pass here would show nothing about meaning, cognition or consciousness.

> **Correction, 12 Dec 2026:** "timing, not count" below was too strong. The "waves needed" count includes
> echoes and small hum ripples, so it cannot tell several strikes from one strike plus ripples. What
> stands: activation starts fresh each step, and input usually sits far below threshold. See
> `STAGE3_SNIFF_DESIGN_2026-12-12.md` §1b. The probe's own result is unaffected.

## In plain words

- **No dim setting passes.** None carries the smell's lean to 3 hops while keeping the hum.
- **Best result: 2 hops**, right after the strongest dim (thresholds +25% for 10 bins), at both smells.
  - Counted by firings, this lean is real, not an artefact of the index: +0.16 at 2 hops at smell 1×.
  - It dies out by 3 hops (+0.03).
  - It appears only while the network is still quiet after the dim, at about a third of its usual firing.
  - At smell 5× that same setting broke the hum once: one window did not recover.
- **Nothing reached the muscles.** The body did not move toward food more than chance in any setting.
- **Why 1-hop points barely react** (the activation readout):
  - Their input usually sits far below threshold: the median is about 31% of threshold with the plain sum and 21% with the built rule.
  - They fire only when, by chance, several waves pile up in the same step.
  - The amount arriving over the previous bin hardly predicts firing.
  - So, in this physics, firing is set by **timing (coincidence), not by count**.
- **What this means for the dim:**
  - A dim raises the bar that these rare pile-ups must clear. During the dim, firing falls to 15–56% of target, and the lean does not travel further.
  - The only gain comes right after the dim: the crowd is still quiet, so the nose's signal stands out for a while (the "whisper vs crowd" idea).
  - It reaches 2 hops, not 3.

## Terms (one line each)

- **Dim:** a development switch that raises every point's firing threshold by a set fraction for the first bins of each window. It is not part of Sage. Probes only.
- **Window:** one food episode of 213 bins. **Bin:** 29 simulation steps.
- **Hum:** the network's ongoing background firing. **Target:** the firing rate A6 steers each point toward (0.45).
- **1 hop, 2 hops…:** points that many thread-steps away from the nose ports (the input points that smell food).
- **Lean (index, declared):** the left/right firing difference, averaged window by window, scored toward the food side. It runs from −1 to +1.
- **Lean (counted, extra):** the same difference computed from total firings over all windows. Low-count windows can't inflate it.
- **Reach:** the furthest hop group whose pooled lean is above 0 with z ≥ 3, on all 3 layouts.
- **Pass (declared):** the reach is 3 hops or further, and the hum holds: no silent window, and every window recovers to 75% of target.
- **Detectable at 3 hops:** the smallest lean at 3 hops the probe could tell from luck (4.65 × its standard error).
- **u:** a point's activation each step, computed from the waves arriving at its contacts. It fires when u is above its threshold and it is not resting.
- **Threshold:** the one the kernel uses that step: the A6-adjusted threshold, times (1 + calming) where calming is on.
- **Arriving wave:** the value on one line reaching a contact this step. That includes fresh strikes, echoes and reflections.
- **Waves needed:** at a firing, the fewest arriving waves (largest first) whose contributions together exceed the threshold.
- **AUC:** how well a number tells firing steps from non-firing steps. 0.5 means no information, 1 means perfect, and below 0.5 means the opposite way round.
- **Plain sum (with a2):** u is the sum over the point's contacts, with local calming. This is the dev rule under test.
- **Built rule:** u is the largest single contact. This is Stage 1's rule.

## What was run

- All 36 runs, exactly as declared in `~/sage-stage3\reports\STAGE3_WHISPER_DIM_2026-12-06.md`: plain sum + a2, dims of +10% and +25%, for 5 and 10 bins, smell 1× and 5×, on the 3 dev layouts 101–103, plus 12 no-dim controls (plain sum and built rule).
- The run started 20:04 on 10 Dec and finished 22:00. It ran as its own process from the pinned copy `~/sage-s3dev16` (commit 96d0708).
- Before the run, I added a power-cut-safe save and recorded the end-of-run thresholds. The grid, pass rule and declared readout are unchanged.
- All 12 controls were identical to their saved runs.
- The extra column (the counted lean, and the share of low-count windows) was added before the run. It is not in the pass rule.

## Results per setting (plain sum + a2; 3 layouts pooled)

The leans are shown in the phase that gave the furthest reach, as index / counted.

| Dim | Smell | Firing during / right after (× target) | Hum holds | Reach (declared) | 1 hop | 2 hops | 3 hops | Detectable at 3 hops | Moves toward food |
|---|---|---|---|---|---|---|---|---|---|
| +10%, 5 bins | 1× | 0.55 / 0.79 | yes | none | +0.05 / −0.04 | −0.03 / −0.04 | −0.03 / −0.04 | ±0.10 | 0.43 |
| +10%, 5 bins | 5× | 0.56 / 0.79 | yes | none | +0.01 / −0.01 | +0.05 / +0.06 | +0.03 / +0.02 | ±0.10 | 0.47 |
| +10%, 10 bins | 1× | 0.49 / 0.69 | yes | 1 hop (during) | +0.17 / +0.08 | +0.02 / +0.00 | −0.03 / −0.03 | ±0.11 | 0.46 |
| +10%, 10 bins | 5× | 0.49 / 0.67 | yes | none | +0.06 / −0.03 | −0.00 / −0.02 | −0.03 / −0.03 | ±0.11 | 0.44 |
| +25%, 5 bins | 1× | 0.20 / 0.63 | yes | 1 hop (right after) | +0.24 / +0.12 | +0.09 / +0.06 | +0.03 / +0.01 | ±0.16 | 0.45 |
| +25%, 5 bins | 5× | 0.21 / 0.62 | yes | 1 hop (right after) | +0.20 / +0.10 | +0.03 / +0.02 | −0.02 / −0.02 | ±0.16 | 0.48 |
| +25%, 10 bins | 1× | 0.15 / 0.32 | yes | **2 hops** (right after) | +0.54 / +0.36 | +0.24 / +0.16 | +0.06 / +0.03 | ±0.16 | 0.43 |
| +25%, 10 bins | 5× | 0.15 / 0.32 | **no** | **2 hops** (right after) | +0.42 / +0.29 | +0.20 / +0.19 | +0.05 / +0.08 | ±0.17 | 0.48 |

- **During / right after:** bins 0 to the dim's end, then the next 10 bins.
- **Moves toward food:** the share of food windows where the body moved toward the food. Chance is about 0.47–0.48 once ties are allowed for.
- **Controls (no dim):**
  - Plain sum: no reach in any phase, at either smell.
  - Built rule: 1 hop at smell 1× in most phases; none at 5×.
- **No setting passes.** No setting reached the muscles.

### Paper figure 1 — lean by hop with and without the dim

`~/sage-stage3\reports\stage3_dim_probe_2026-12-06\fig1_lean_by_hop_dim.png` (and `.pdf`)

- It shows the declared lean index by hop group, during the dim and right after it, at smell 1× and 5×.
- It compares no dim with +10% and +25% dims for 10 bins.
- The bars are 95% intervals.

## The activation readout (how far below threshold; timing vs count)

**How it was measured:**
- The dim probe records u only once per bin, which can't show timing.
- So I replayed the 6 smell-1× control runs step by step, with no dim: plain sum + a2 and built rule, on layouts 101–103, all 76 windows.
- Advancing one step at a time is the same physics. Each replay's per-window firing counts were identical to its saved run.
- Before each step, the replay read the waves about to arrive at every contact of every 1-hop point (46 points on layout 101).
- These readouts were chosen after the probe finished. They are labelled as such and are analysis only.

| Rule | Layout | Firings | Median u / threshold (free steps) | 90th % | 99th % | Fired on 1 wave | 2 | 3 | 4 | 5+ | Largest wave / threshold (median) | AUC, amount over last bin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| plain sum + a2 | 101 | 37,691 | 0.31 | 0.54 | 0.78 | 12% | 8% | 7% | 7% | 66% | 0.58 | 0.64 |
| plain sum + a2 | 102 | 39,950 | 0.31 | 0.54 | 0.80 | 12% | 6% | 7% | 7% | 68% | 0.52 | 0.63 |
| plain sum + a2 | 103 | 44,241 | 0.30 | 0.54 | 0.79 | 10% | 6% | 6% | 7% | 72% | 0.48 | 0.66 |
| built rule | 101 | 38,647 | 0.21 | 0.36 | 0.56 | 77% | 16% | 5% | 2% | 0% | 1.08 | 0.36 |
| built rule | 102 | 37,213 | 0.21 | 0.36 | 0.56 | 75% | 17% | 5% | 2% | 0% | 1.07 | 0.38 |
| built rule | 103 | 44,439 | 0.21 | 0.36 | 0.56 | 75% | 17% | 5% | 2% | 0% | 1.08 | 0.37 |

- **Free steps:** steps when the point was not resting and not poked. They are sampled at 2% with a fixed seed. All firings are kept.

**What it shows:**
1. **Input sits far below threshold.**
   - When free to fire, a 1-hop point's u is typically about a third of its threshold with the plain sum, and a fifth with the built rule.
   - Even the top 1% of steps reach only about 0.8 and 0.56 of threshold.
   - So firing is a rare jump, not a nudge over a nearby line.
2. **Firing depends on timing, not on how many arrive.**
   - Plain sum: about 70% of firings needed 5 or more waves arriving in the same step (median 7). Only about 11% were one wave alone.
   - Built rule: about 76% were one wave alone, usually a fresh strike: the largest wave alone was about 1.08 × threshold.
   - In both rules, the amount that arrived over the previous bin hardly predicts firing: AUC 0.63–0.66 with the plain sum, 0.36–0.38 with the built rule. Below 0.5 means firings follow slightly *less* recent input.
   - In this physics, u has no memory from step to step. What counts is what lands in the same step.
3. **Bin-end check during the dim** (from the probe's own records; approximate, because it uses end-of-run thresholds without calming):
   - The 1-hop u / threshold fell from about 0.45 to 0.30 at the dim's end (+25%, 10 bins).
   - The dim lowers the input, because there is less firing around, while raising the bar.

**What it means for the dim:**
- Raising thresholds cannot make 1-hop points more sensitive. It removes the rare pile-ups.
- The extra lean seen right after a strong dim comes from a quieter crowd, so the nose's waves make up more of what arrives. It does not come from points reacting more.
- That effect is real at 1–2 hops by the counted lean, but it fades by 3 hops.

### Paper figure 2 — activation of 1-hop points

`~/sage-stage3\reports\stage3_activation_2026-12-10\fig2_activation.png` (and `.pdf`)

- **(a)** The distribution of u / threshold at free steps, with medians dotted.
- **(b)** The share of firings by the number of same-step waves needed.

## Readings after the data (labelled)

- "Timing, not count" is a reading of this physics as built: u is recomputed from scratch every step. It is not a new rule.
- "Arriving wave" includes echoes and reflections, so "1 wave" in the built rule does not prove it was a single strike from a neighbour, although its size (about 1.08 × threshold) fits one.
- The 2-hop lean after the strongest dim comes at about 0.32 × target firing, a low hum like 27 Nov's. Unlike 27 Nov, it survives the counted check (+0.16).

## Not done / open for the author

- Task B stays parked. Options 2 (a lower A6 target) and 3 (random inhibitory points) were waiting on this result. Whether to try either is the author's decision.
- I made no change to any rule, lock or verdict.

## Files

- Report: `~/sage-stage3\reports\STAGE3_DIM_PROBE_2026-12-10.md`
- Probe summary: `~/sage-stage3\reports\stage3_dim_probe_2026-12-06\summary.json`
- Activation summary: `~/sage-stage3\reports\stage3_activation_2026-12-10\summary.json`
- Scripts: `scripts/stage3_dim_probe_2026_12_06.py`, `scripts/stage3_activation_2026_12_10.py`
- Run data: `~/sage-s3dev16\runs\stage3_dim_probe` and `~/sage-s3dev17\runs\stage3_activation`
