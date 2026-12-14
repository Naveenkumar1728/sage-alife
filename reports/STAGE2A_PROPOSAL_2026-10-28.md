# Stage 2a — A6 built, numbers proposed, dev runs (28 Oct 2026)

Branch `stage2`. Nothing here is approved or locked, and nothing here counts: the dev runs are non-reportable.

## 0. In plain words

- **A6 is built and switched off by default.** Switched off, the system is Stage 1 exactly, bit for bit. This was checked two ways: against a recording made on the Stage 1 code, and with a full run through the run queue on both versions, whose files came out byte-identical. A6 costs about 1% in speed.
- **Numbers proposed, none locked:**
  - target: 0.40 / 0.16 / 0.08 firings per time unit at 2,000 / 5,000 / 10,000 points;
  - threshold timescale τ_θ: 10,000 time units;
  - averaging window τ_rate: 25 time units;
  - floor and ceiling: 0.25 × and 4 × the nominal threshold.
- **Two questions open about the target:** one number cannot give m = 0.975 at every size (OQ-74). Measured m comes out at 0.981, not 0.975, because pokes that land on resting points are blocked; the simple formula ignores that.
- **The dev runs** (2,000 points, 3 starting strengths, dev shortcut: A6 40 × faster than proposed while settling):
  - **Does the firing rate reach the target?** Yes, from every start, within about one threshold timescale. Every point ends within about ±10% of the target, input points included. The floor and ceiling never held a threshold.
  - **Do thresholds settle?** Yes, to the same state from every start. Each point's threshold relative to the strike ends within a few percent across the three starts.
  - **Do pacemakers fade?** The lone and small-group pacemakers do: 2–4 left, against 54 and 1,760 in Stage 1 on the same layout. But the network as a whole becomes the pacemaker for part of the time (next point).
  - **Main finding:** the settled state is not a quiet edge. The network **alternates** between network-wide rhythm (about 40% of the time, holding 96% of all firings) and near-silence. Thresholds rise during the rhythm until it stops, and fall during the silence until a poke restarts it. The *average* rate meets the target, but no moment looks like it.
  - **Consequence:** when the pokes stop, the tail **dies** if the network was silent at that moment, and **holds** (saturated, every point firing) if it was in rhythm. **No slow fade was seen.**
- **Cost:** settling takes about 1–2 threshold timescales: about 84,000–290,000 bins depending on size. A full Stage 2a rule book at the proposed speed is roughly **60–120 hours** of machine time.
- **Decisions for the author:** OQ-74 to OQ-79 (§5). Nothing was tuned, and no number was changed after seeing the dev runs.

**Terms used here.**
- **Bin:** the recording unit; 28 or 29 steps, about 0.12 / 0.09 / 0.07 time units at 2,000 / 5,000 / 10,000 points.
- **Time unit:** the simulation's own clock (a wave crosses the whole arena in about 2).
- **m (branching ratio):** firings caused per firing. m_direct = 1 − (poked firings ÷ all firings).
- **Strike strength G:** the size of a firing, A = G × θ.
- **Tail:** the 2,000 bins after the pokes stop.
- **Dies / slow fade / holds:** the Stage 1 tail classes.
  - **Dies:** network-quiet within the passive fade time, 40 bins at 2,000 points.
  - **Holds:** never quiet in the tail.
  - **Slow fade:** quiet, but later than the passive fade time.
  - **Network-quiet:** at most 1% of the points fire in a 10-bin stretch.
- **Pacemaker:** a point firing at least 0.1 times per tail bin.

## 1. What was built (item 1)

| Piece | Where |
|---|---|
| The rule: per point, a running firing rate r_i (exponential, firings per time unit) and a threshold θ_i ← θ_i·(1 + (dt/τ_θ)(r_i − r*)/r*), held in [floor, ceiling] × θ; excitable mode only; used from the next step; runs in the tail too | `sage/sim.py` (kernel, `_homeostasis`) |
| Switch `homeostasis.enabled` (false in the baseline); the five numbers are required only when on; refuses a floor/ceiling that does not enclose [0.5, 1.5] × θ, and linear mode | `sage/config.py`, `configs/baseline.toml` |
| Snapshot format 4 saves and restores each point's current threshold, running rate and floor/ceiling counts, and the A6 settings; refuses a snapshot taken with other settings; still reads Stage 1 (format 3) snapshots with A6 off | `sage/snapshot.py` |
| Dev-only guard: a run with A6 on is refused unless it is a non-reportable dev run | `runner.check_a6_allowed`, `_A6_AWAITING_APPROVAL = True` |

With A6 off the kernel reads exactly the Stage 1 threshold array and skips the new code. The layout thresholds θ_i are never changed; A6's moving thresholds are a separate array that starts as a copy.

**Tests** (`tests/test_homeostasis.py`, 19 tests; full suite **269 passed**):
- **A6 off = Stage 1, bit for bit.** Five short runs (excitable G = 1, 2, 3; linear; the scaled linear control) compared against `tests/data/stage1_reference.npz`, recorded on the Stage 1 code (master `d1b4465`) by `scripts/make_stage1_reference_fixture.py`. Compared: every event, the energy at every bin, blocked pokes, the ring buffers (SHA-256), rest counters and the random-number state. Checked with the baseline config, and with a Stage 1 config that has no `[homeostasis]` section at all.
- **End to end, outside the test suite:** one excitable and one linear run (2,000 points, 2,200 bins) went through the real run queue on both the master code and the stage2 code. `events.i64`, `series.npz` and `measurement.json` came out byte-identical.
- **Determinism:** two A6 runs are identical.
- **Snapshot / replay with A6 on:** run 1,000 steps, snapshot, run 1,000 more; reload and run 1,000. Events, thresholds, rates, bound counts and buffers are bitwise identical. A snapshot with other A6 settings is refused. A Stage 1-format snapshot still resumes bitwise with A6 off.
- **Floor and ceiling:** they hold when every point is far above or far below target, and the counts record it.
- **Locality:** every point's rate and threshold, recomputed from that point's own firing times alone, matches the kernel bit for bit.
- **Other checks:**
  - thresholds start at the Stage 1 values;
  - the layout is untouched;
  - the rule keeps running when the pokes stop;
  - the config and runner refuse what A6 does not allow.

**Speed:** 10.07 ms per bin with A6 off and 10.20 with A6 on (2,000 points, one process): about +1%.

## 2. The numbers, proposed (item 2) — none locked

The clock per size (frozen Stage 1 reference constants):

| | 2,000 | 5,000 | 10,000 |
|---|---|---|---|
| bin, time units | 0.1191 | 0.0878 | 0.0683 |
| 2,000-bin tail, time units | 238 | 176 | 137 |
| fastest possible firing rate (once per rest period), per time unit | 1.66 | 2.28 | 2.89 |
| input-region points (seeds 1, 2, 3) | 251, 223, 242 | 598, 622, 633 | 1,195, 1,230, 1,191 |

### (a) Target

The rule: m ≈ 1 − (total poke rate) / (N × target) = 0.975, so target = (poke rate) / (0.025 × N), with the poke rate 20 per time unit (A5, unchanged).

| | 2,000 | 5,000 | 10,000 |
|---|---|---|---|
| target = 20 / (0.025 × N), firings per point per time unit | **0.40** | **0.16** | **0.08** |
| check: 1 − 20 / (N × target) | 0.975 | 0.975 | 0.975 |
| as firings per bin (whole network) / fraction of points per bin | 95 / 4.8% | 70 / 1.4% | 55 / 0.55% |
| pokes per bin | 2.4 | 1.8 | 1.4 |
| poke rate per input point, per time unit | 0.080–0.090 | 0.032–0.033 | 0.016–0.017 |
| **target ÷ poke rate per input point** | **4.5–5.0** | **4.8–5.1** | **4.8–4.9** |
| fastest rate ÷ target | 4.1 | 14.2 | 36.1 |
| saturation line (Stage 1) as fraction of points per bin | 15.8% | 16.0% | 15.8% |

- **Plain reason:** the target is the firing rate at which pokes account for 1 firing in 40, which is what m = 0.975 means. It sits far below saturation at every size.
- **Input points do not go deaf:** pokes alone give an input point about a fifth of its target, so its threshold still has to come down to meet the target, and it keeps listening to waves. In the dev runs every input point ended at 0.93–1.10 × target.
- **The open point (OQ-74):** the target has to differ by size. One number for all sizes gives m = 0.975 at one size only.
- **Blocked pokes.** A poke that lands on a resting point is blocked. The simple formula ignores this, so it underestimates m slightly. A point at target is resting for a share r* × n_ref × dt of the time: 24% at 2,000 points, 7% at 5,000 and 3% at 10,000. Allowing for this gives m ≈ 0.981 / 0.977 / 0.976. The dev runs measured **0.981** at 2,000 points. This is information only; nothing was changed.

### (b) Speed: τ_θ = 10,000 time units (all sizes)

- **Plain reason:** a point that falls completely silent in the tail lowers its threshold by T_tail / τ_θ. With the 2,000-bin tail that is **2.4% / 1.7% / 1.4%** at 2,000 / 5,000 / 10,000 points, which is "a few percent". A point firing at target does not move at all.
- In bins, τ_θ is 84,000 / 114,000 / 146,000.
- **The asymmetry (OQ-76).** A point firing k times its target rises by (k − 1) × T_tail / τ_θ. A point firing as fast as possible would rise up to 7.5% / 23% / 48% in the tail. In the dev check where the tail held, thresholds rose 5–6% at 2,000 points.

### (c) Averaging window: τ_rate = 25 time units (all sizes)

- **Plain reason:** the window is 400 × shorter than τ_θ, so the threshold never chases its own averaging. It is also shorter than the tail (5.5–9.5 windows fit in it), so the rate estimate forgets the driven phase partway through the tail.
- **The overshoot condition.** A slow loop overshoots if τ_θ is shorter than about 4 × β × τ_rate. Here β is the network's sensitivity: how much the rate changes with the threshold. Stage 1 data put β at 20–35 near the edge, so τ_θ needs to be above about 140 × τ_rate; it is 400 ×.
- **Why the window matters little:** at target the window holds 10 / 4 / 2 firings at 2,000 / 5,000 / 10,000 points. That is a coarse rate estimate. But with this rule form the threshold averages the estimate again over τ_θ, so the threshold's own jitter is set by τ_θ. That jitter is about 1–3%, and τ_rate hardly changes it.
- In bins, the window is 210 / 285 / 366.

### (d) Floor 0.25 × θ, ceiling 4 × θ

- **Plain reason:** both are wide. They enclose the Stage 1 starting range [0.5, 1.5] with a factor of 2 to spare on each side, so that in normal life they never act.
- **In the dev runs they never bound:** 0 points ever touched the floor or the ceiling, in any run or phase, tails included.

### (e) Run length needed to settle, and the cost

- **What the dev runs show** (§3): the network rate reaches the target, and the per-point thresholds reach their common state, within about **1 τ_θ**. After that they wander around it.
- **Proposed settling phase: 2 τ_θ.** Plain reason: twice the observed settling time.
- At the proposed speed that is 168,000 / 228,000 / 293,000 bins. Then 20,000 measured bins and the 2,000-bin tail.

Wall-clock per run, at the Phase C speeds with 3 runs at once (33 / 138 / 325 ms per bin, plus 1%):

| settling phase | 2,000 | 5,000 | 10,000 | 27-run rule book (§4 of the outline), 3 at a time |
|---|---|---|---|---|
| 2 τ_θ, τ_θ = 10,000 (proposed) | 1.8 h | 9.7 h | 28.7 h | **≈ 121 h** |
| 1 τ_θ, τ_θ = 10,000 | 1.0 h | 5.3 h | 15.4 h | ≈ 65 h |
| 2 τ_θ, τ_θ = 5,000 (tail drift 4.8% / 3.5% / 2.7%) | 1.0 h | 5.3 h | 15.4 h | ≈ 65 h |

- With [another project] running alongside, expect about × 2.
- 10,000 points dominates the cost.
- **The conflict (OQ-78):** a slower rule moves less in the tail but costs more to settle. The cost scales with τ_θ.

## 3. Dev runs (item 3) — DEV ONLY, nothing counts

**Set-up**
- 2,000 points, layout seed 0. That is the pilot layout; the Phase C layouts 1–3 were kept unseen.
- Starting strengths G = 1.25, 1.6 and 2.0. On this layout, Stage 1 dies at 1.25 and holds at 1.6 and 2.0.
- A6 with the proposed target, floor and ceiling.

**Dev shortcut.** At the proposed speed, settling would need about 170,000 bins per run, which does not fit in 20 minutes. So each run had three phases:
1. 12,000 driven bins with **both** A6 timescales 40 × shorter than proposed (τ_θ = 250, τ_rate = 0.625; their ratio kept at 400);
2. 1,000 driven bins at the proposed timescales;
3. the 2,000-bin tail at the proposed timescales.

No real run would switch speed. The shortcut exists only to see the settled state cheaply.

**Cost:**
- 7.9 minutes for the three runs in parallel;
- 1.7 minutes for the follow-up check;
- about 3 minutes of smoke tests;
- **about 13 minutes in total.**

Scripts: `scripts/stage2a_dev_2026_10_28.py` and `scripts/stage2a_dev_rhythm_stop_2026_10_28.py`. Data: `reports/stage2a_dev_2026-10-28_summary.json` and `reports/stage2a_dev_2026-10-28_rhythm_stop.json` (copies). The full event logs are in `runs/stage2a_dev_2026-10-28/`, which git ignores.

### 3.1 Does the firing rate approach the target? **Yes.**

| start G | rate ÷ target, last 4,000 settling bins | m_direct | per-point rate ÷ target, min–max | input points, min–max |
|---|---|---|---|---|
| 1.25 | 1.06 | 0.982 | 0.99–1.13 | 0.99–1.10 |
| 1.6 | 1.00 | 0.981 | 0.93–1.06 | 0.93–1.04 |
| 2.0 | 1.02 | 0.981 | 0.96–1.07 | 0.96–1.07 |

- The rate reached the target within the first 1,000–1,500 bins (under 1 τ_θ) from every start.
- Averaged over 500-bin windows it then wanders between 0.82 and 1.17 × target (§3.4 explains why).
- Every point, input points included, ended within 7–13% of the target.

### 3.2 Do thresholds settle? **Yes, to the same state from every start.**

The substrate is linear in the strike A = G × θ, so what matters is each point's threshold relative to the strike, θ_i/G.

| start G | θ_i/G at start (5–95%) | θ_i/G after settling (5–95%), median |
|---|---|---|
| 1.25 | 0.44–1.15 | 0.48–0.63, 0.56 |
| 1.6 | 0.34–0.90 | 0.45–0.58, 0.52 |
| 2.0 | 0.28–0.72 | 0.46–0.60, 0.54 |

- **The spread shrank sharply.** The three starts began 25–47% apart in median.
- **They converge.** After about 1 τ_θ, every pair of starts agrees point by point to a median of 2–5%, with a correlation of about 0.9. They stay at that level (2–7%) to the end. The remaining difference is mostly which part of the cycle each run is in at that moment (§3.4).
- **The bounds never acted:** 0 points at the floor or ceiling.
- **At the proposed speed,** thresholds moved about 1% in the 1,000 driven bins and 2.4% in the tail. That is the "silent point" figure: these tails were silent.

### 3.3 Do pacemakers fade? **The individual ones, yes.**

| start G | Stage 1, same layout, A6 off: tail class (1,000-bin tail), pacemakers | A6: tail class, pacemakers | points firing ≥ 0.1 per bin while driven (A6) |
|---|---|---|---|
| 1.25 | dies, 0 | dies, 4 | 0 |
| 1.6 | holds, 54 | dies, 2 | 0 |
| 2.0 | holds, 1,760 | dies, 2 | 0 |

The Stage 1 pacemaker groups do not survive: a point that fires too often raises its own threshold. **But see §3.4:** for part of the time, the whole network is self-sustaining instead.

### 3.4 The main finding: the settled state alternates

From all three starts, after settling, the network does not sit at one level. It **alternates**:

| start G | time in rhythm | firings in rhythm | rhythm stretch (median) | silent stretch (median) | firings per bin, rhythm / silent |
|---|---|---|---|---|---|
| 1.25 | 40% | 96% | 208 bins | 319 bins | 229 / 6.6 |
| 1.6 | 39% | 96% | 203 bins | 314 bins | 232 / 6.7 |
| 2.0 | 40% | 96% | 205 bins | 316 bins | 230 / 6.3 |

(Rhythm = 12-bin mean activity of at least 2% of the points per bin.)

- **What the rhythm is:** a network-wide oscillation with a period of about 6 bins, close to the 5-bin rest period. It runs at about 230 firings per bin, which is 2.4 × the target rate.
- **How the cycle works:**
  - During rhythm every point fires above its target, so every threshold rises, until the rhythm can no longer sustain itself and stops.
  - During the silence every point fires below target (about 7% of it), so thresholds fall, until a poke ignites the rhythm again.
- **Result:** the average meets the target, but at no moment is the network at the target rate.
- **Cycle length:** about 520 bins at the dev speed, a quarter of the dev τ_θ. If it scales with τ_θ, as the mechanism suggests, it would be about 21,000 bins at the proposed speed. That is an estimate; it was not run.

This matches Stage 1: the substrate has two states, dying and self-sustaining, with a cliff between them and no stable in-between level. A6 does not remove the cliff. It moves the network back and forth across it.

**What the tail does depends on when the pokes stop.**

| pokes stopped during | start G | tail class | pacemakers | tail activity |
|---|---|---|---|---|
| silence (main runs) | 1.25, 1.6, 2.0 | **dies**, quiet within 10 bins | 2–4 | 1,300–2,200 firings in 2,000 bins |
| rhythm (follow-up check) | 1.6, 2.0 | **holds**, never quiet; saturated | 1,998 and 1,997 of 2,000 | 320–350 firings per bin throughout |

**No slow fade was seen.** I changed no number in response to this.

**Limits of the dev runs:**
- one layout, one size;
- settling at 40 × the proposed speed;
- short.

The alternation at the proposed speed, and at 5,000 and 10,000 points, is not measured.

## 4. Rule book outline

`STAGE2A_RULEBOOK_DRAFT.md` (draft, not locked).

## 5. Decisions for the author (yes/no)

Full text in `OPEN_QUESTIONS.md` §8b.

| # | Question | Recommendation |
|---|---|---|
| **OQ-74** | A target per size (0.40 / 0.16 / 0.08), so that m = 0.975 at every size? | **Yes** |
| **OQ-75** | No linear-mode A6 control; the Stage 2a comparison is A6 off? | **Yes** |
| **OQ-76** | Keep the proportional, relative rule (mean rate = target exactly; same at every starting G), accepting the faster upward speed for very active points? | **Yes** |
| **OQ-77** | Keep the mechanics: update after the firing decision, used from the next step; exponential average from 0; blocked pokes do not count? | **Yes** |
| **OQ-78** | Approve τ_θ = 10,000, τ_rate = 25, floor 0.25, ceiling 4, settling phase 2 τ_θ (about 121 h for the 27-run rule book)? | Yes, or choose the cheaper rows of §2(e) |
| **OQ-79** | The settled state alternates and no slow fade was seen: write the rule book as drafted anyway (it would then probably FAIL, which is a valid result), or first send the alternation to the design session? | Your call; I recommend the design session sees it before anything is locked |
