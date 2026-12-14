# Stage 2a — why a hum collapses late, and the dense-spot idea (4 Nov 2026)

**DEV ONLY. Nothing here counts; no number is locked; no rule or threshold was changed.** Layout seed 0; B2 at its base numbers; A6 at its proposed numbers; G = 2.0. Data: `reports/stage2a_collapse_2026-11-04_summary.json`. Figures: `reports/figures_2026-11-04/`.

## Plain-words summary

- **The hum is a wave cycle.** Without pokes, Sage's background is not a steady hiss. It is a network-wide wave about every 20–25 bins: a wave fires a large share of the points, then almost nothing fires for a few bins, until a handful of points (the "sparks") start the next wave.
- **A collapse is a trough that never comes back.** Before a hum goes out, the waves grow bigger and more in step, so the troughs between them get deeper. In the deepest troughs (10 or fewer firings in 3 bins, out of 2,000 points) about a third of the time no new wave follows, and that is the end.
  - Of 1,227 troughs in the 2,000-point tails, every one with more than 10 firings came back.
  - The 1-in-25 failures at target 0.40 (2,000 and 5,000 points) look exactly like this.
- **Warning signs exist:** in the 300 bins before a collapse, the swing in firings is about 50% larger than in tails that hold, and successive bins are more alike. These are reported only.
- **To raise the hold rate:**
  - The strongest lever found so far is A6's declared target. Each +0.05 multiplied the hum's average lifetime by about 7–9: about 800 bins at 0.30, 5,500 at 0.35 and 49,000 at 0.40. A test of 0.45 and 0.50 costs about 6 worker-hours.
  - Other options: B2's recovery time (a declared setting), or inhibitory points (a new mechanism; needs approval). Spontaneous firing is rejected: it would make the hum immortal.
- **Density:**
  - **Today's layout is already uneven,** exactly as uneven as random scattering. The busiest tenth of points have 3× the neighbours of the sparsest tenth, threads per point run from 3 to 13, and the outer shell of the ball is sparser.
  - **A6 removes almost all of the dense-spot advantage in how often points fire.** The best-connected tenth of points fire only 1% more than the least connected, against 12–14% more with equal thresholds.
  - **But dense points still reach more neighbours with one spark.** Under A6, the link between thread count and reach got stronger (0.45 → 0.79).
  - **The author's rescue idea is not supported so far.** In 35 near-death troughs (24 relit, 11 went out), the last sparks' density, threads and reach did not predict whether a new wave came. One weak hint: when the last sparks sat at the sparse outer edge, the hum went out more often (p = 0.05, one of 9 tests, so not reliable).
  - **Building dense spots on purpose** would be a new authored element and needs the author's approval (§3.4).
- **Evenness (addendum):** the evenness rules are on hold. I give three anti-cheat options (§4), and I flag two built-in evenness choices to the design session: A6's single per-point target, and uniform point scattering.
- **OQ-99** is built and tested. The author starts it: about 10–15 minutes (§5).

## 1. What happens before a collapse

I replayed 22 saved tails exactly from their saved stops: the same offset with pokes on, then 2,000 bins with pokes off and A6 on.
- **Which tails:**
  - target 0.40: all 5 tails of stop 4, including the failure;
  - target 0.35: all 7 that did not hold, plus 3 that held;
  - target 0.30: 6 late collapses;
  - the 5,000-point failure.
- **Recorded now:** every firing (point and bin), and every 10 bins each point's threshold, each thread's B2 resource and the stored energy.
- **Check:** every replay matched its saved tail in class, onset and firing count. The run took 15.8 minutes on 3 workers.

### 1.1 The wave cycle

![waves](figures_2026-11-04/collapse_waves_N2000.png)

- **Top panel (a holding tail):** waves of 100–200 firings per bin and troughs of 25–60.
- **Bottom panel (the target-0.40 failure):** from about bin 1,300 the waves grow to about 230 per bin, the troughs fall to under 10, and after the wave at bin 1,383 nothing restarts.
- **The last wave:** in its 10-bin windows about 1,500 of the 2,000 points fired. Then nearly every point was resting or had tired threads at the same moment, and the few left over did not start another.

### 1.2 Troughs, counted

Each trough is the 3-bin stretch with the fewest firings in a cycle. These are all the 2,000-point replays.

| Firings in the trough's 3 bins | Troughs | Came back |
|---|---|---|
| more than 80 | 982 | all |
| 40–80 | 164 | all |
| 20–40 | 39 | all |
| 10–20 | 11 | all |
| 10 or fewer, after a real wave (§3.2) | 35 | 24 (a new wave within 60 bins) |

- **A death needs a trough below about 10 firings** (0.5% of the points).
- **Raising the hold rate means making such troughs rarer,** not making the background busier on average: the average level hardly changes before a collapse.

### 1.3 What changes in the 300 bins before a collapse

| | Tails that hold | 300 bins before a collapse |
|---|---|---|
| swing of firings per bin (100-bin CV) | 0.42 (typical 0.39) | 0.62 (typical 0.62) |
| how alike successive bins are (lag-1 correlation) | 0.87 | 0.93 |

- **What did not change** in the windows before the collapse: the kind of point that fires (threads, neighbours, reach), the thresholds (A6 moves too slowly to matter over a few hundred bins) and B2's average resource.
- **What changed:** the waves themselves, which grew larger and more in step.

### 1.4 Not everything quiet is dead

- **Several hums came back after a network-quiet stretch** (at most 1% of points firing in 10 bins), for example target 0.35, stop 2, +400: quiet at bin 646, then about 108,000 more firings, still going at the end. These are the natural rescues before silence.
- **"Death is final" holds in every replay:** no tail that reached full silence ever fired again.
- **A lone point after a collapse:** in two 0.35 tails, after the collapse a single point kept firing on its own (about 0.1 firings per bin), a lone pacemaker. The Stage 1 tail rule already scores these tails as out.

## 2. Raising the hold rate to about 98% or more

Dev only, seed 0. The locked test is on seeds 1–3, so choosing a setting in dev does not tune it to the test layouts.

Estimated lifetime from the 25 tails per target (2,000 points):

| A6 target | Went out | Mean lifetime (95% range) | Per-tail hold rate |
|---|---|---|---|
| 0.30 | 22 | 810 bins (540–1,300) | 0.09 |
| 0.35 | 7 | 5,500 (2,700–13,600) | 0.69 |
| 0.40 | 1 | 49,000 (8,900–1,950,000) | 0.96 |

OQ-100's "good" rate, 0.98, needs a mean lifetime of about 99,000 bins.

**Cost per candidate** (one candidate per line below): an A6 run to 2 τ_θ (1.9 worker-hours at 2,000 points) and 50 tails (1.2 worker-hours). That is about 3.1 worker-hours, about 1 hour on 3 workers. Then the chosen one at 5,000 points: about 7.2 worker-hours (one night).
- **50 tails is a dev screen, not the test.** Between a true rate of 0.98 (about 1 out) and 0.90 (about 5 out) it usually tells. The locked rule needs 129.

Suggestions, using only declared settings (recommended first):
1. **A6 target 0.45 and 0.50.**
   - *Recommended:* it is the only lever with a measured effect, and a large one. A higher target raises every wave's floor.
   - **Checks needed:**
     - firing stays well below saturation (0.40 is at 23–24% of the ceiling);
     - the burst response (P2) is re-measured;
     - **flag:** a target picked "because it holds" is a dev improvement, as the design session asked. It must be declared before any reportable run and never changed after.
   - **Cost:** about 6.2 worker-hours for both (one evening), plus 7.2 at 5,000 points for the chosen one.
2. **B2's recovery time:** 2 and 5 rest periods instead of 3, at target 0.40.
   - Reason: the collapse is a growing, in-step wave. Rest plus tiredness set the cycle, so recovery time may change how in step the waves get.
   - The direction is not known beforehand.
   - **Cost:** about 6.2 worker-hours.
3. **B2's use:** 0.7 instead of 0.5 (milder tiring).
   - Reason: the same as suggestion 2, at the other end of the cycle.
   - **Cost:** about 3.1 worker-hours.

**Flagged: these need a new mechanism, and so the author's approval:**
- **Inhibitory points,** using the per-point type hook already built (`CLAUDE.md` §13.1).
  - Inhibition is the usual way networks break up in-step waves, so troughs would be shallower.
  - It does not make the hum immortal: silence would still be permanent.
  - **Cost:** a build with tests (one session), then about 6 worker-hours.
- **Not recommended:**
  - **Spontaneous firing** (each point fires on its own at a tiny random rate). It would relight any silence, so the hum becomes immortal, against "death is final".
  - **A much faster A6.** It would need to act within a trough (a few bins) to rescue it, which makes it a fast life-support controller. It would also shorten τ_θ, which is the yardstick of OQ-100's meaning of "holds", so it would lower the bar it is tested against.

## 3. The author's dense-spot idea (check only; nothing built)

### 3.1 How uneven the layout is already

![density](figures_2026-11-04/density_map_N2000.png)

| | 2,000 points | 5,000 points |
|---|---|---|
| points within 2 d_nn: mean (spread, CV) | 5.8 (0.44) | 5.5 (0.44) |
| same, away from the edge: CV, against random scattering | 0.39 against 0.40 | 0.41 against 0.41 |
| densest tenth ÷ sparsest tenth | 3× | 3× |
| outer shell (within 2 d_nn of the surface): share of points; neighbours | 38%; 5.0 against 6.3 inside | 29%; 4.8 against 5.8 |
| threads per point | 3–13, mean 6, CV 0.27 | 3–13, CV 0.27 |
| link between neighbours and threads (rank correlation) | 0.40 | 0.39 |
| **reach**: points one lone spark fires by itself, layout thresholds | 0–8, mean 2.2 | not computed |
| reach with A6's thresholds (stop 4) | 1–11, mean 4.6 | not computed |

- **The point density is exactly as uneven as random scattering,** plus a sparser outer shell (the ball has no wraparound).
- **Region level:** at 2,000 points output_R is a sparse region (3.9 neighbours against 6.1 for output_L), and it is also small (117 points against 219; see the Stage 3 draft on mirroring).
- **Reach** uses the 29 Oct single-strike records: 796 of the 2,000 points as sources, every other point passive.

### 3.2 Do dying hums that recover pass through dense areas?

I tested **near-death troughs**: at most 10 firings in 3 bins, after a real wave (at least 100 firings in 3 bins). There were 35 at 2,000 points.
- **24 relit:** a wave of at least half the previous one came within 60 bins.
- **11 went out.**

The sparks are the points that fired in the trough's 3 bins.

| | Relit (24) | Went out (11) | Network | p (Mann–Whitney) |
|---|---|---|---|---|
| sparks per trough | 8.3 | 8.0 | | 0.83 |
| sparks' neighbours (mean) | 5.4 | 5.2 | 5.8 | 0.74 |
| sparks' threads (mean) | 5.8 | 5.7 | 6.0 | 0.61 |
| best-connected spark's threads | 8.3 | 7.5 | | 0.12 |
| sparks' reach (mean) | 4.2 | 4.0 | 4.4 | 0.66 |
| best spark's reach | 6.0 | 5.7 | | 0.71 |
| share of sparks in the outer shell | 0.56 | 0.75 | 0.38 | 0.05 |

- **No measure of density or reach separates the two.**
- **Both groups' sparks sit more in the outer shell than the network does:** waves end at the edge. The ones that went out sat there a little more. That is the only hint, at p = 0.05, one of 9 tests, so it is not reliable.
- **At 5,000 points** only 1 near-death trough was seen (it went out), so no comparison is possible.
- **The sample is small.** Today's data neither support nor rule out the idea. The planned tails would give many more troughs if their firings are saved (about 1 MB per tail).

### 3.3 Does A6 flatten dense spots? How much?

Same state and same pokes, 2,000 driven bins, A6's threshold changes switched off; only the thresholds differ, all with the same mean.

| | A6's own thresholds | layout thresholds (rescaled) | all thresholds equal |
|---|---|---|---|
| **2,000 points:** most-threaded tenth ÷ least-threaded tenth, firings | 1.01 | 1.28 | 1.12 |
| link between firings and threads (rank correlation) | 0.07 | 0.15 | 0.45 |
| per-point CV (random firing would give 0.10) | 0.05 | 0.56 | 0.12 |
| silent points | 0 | 2 | 0 |
| region max ÷ min | 1.02 | 1.22 | 1.13 |
| **5,000 points:** most ÷ least threaded, firings | 1.01 | 1.50 | 1.14 |
| per-point CV (random 0.12) | 0.06 | 0.74 | 0.13 |
| silent points | 0 | 52 | 1 |

- **How often points fire:** A6 removes almost all of the advantage dense spots have, as the author hoped (no runaway loop trapped in a dense spot).
  - On structure alone (equal thresholds), the best-connected tenth fire 12–14% more. Under A6, 1%.
  - A6 does it by raising the thresholds of well-connected points: rank correlation of the A6 threshold with threads 0.38 at 2,000 points and 0.43 at 5,000.
  - The layout's random thresholds are a far bigger source of unevenness than density (CV 0.56–0.74), and A6 removes that too.
- **Not removed: how far one spark reaches.** A dense point still fires more neighbours when it fires. Under A6 the link between reach and threads got stronger (0.45 → 0.79), because A6 also lowered the thresholds of hard-to-fire points. So in a dying hum a dense spark would still be a better amplifier. The data in §3.2 just did not show that it decides relighting.

### 3.4 Would uneven density on purpose clash with the rules?

- **The evenness rule** (regions within 1.25×) is on hold (addendum). Even if it returned, A6 evens out firing rates whatever the structure: regions fire within 2–3% even with output_R sparse. So uneven density would likely pass unless points hit A6's floor or ceiling.
- **The whitelist: yes, it would need a change.**
  - §4.3 places the seed points uniformly in the ball, and A1 covers only the arena and the region centres.
  - A deliberate density pattern, or a clustered scattering process, is a new authored element, so only the author can add it.
  - The unevenness the layout has now comes from random scattering and is not authored.

Suggestions:
1. **Do not build dense spots now. Report the density measures with every run, and keep testing the rescue question on the planned tails** (save each tail's firings, about 1 MB each). *Recommended:* no evidence yet that density decides relighting, and the one hint points at the sparse edge, not at dense spots. **Cost:** none beyond disk.
2. **A dev test of a clustered layout:** points scattered around randomly placed cluster centres, not hand-placed, at 2,000 points. An A6 run plus 50 tails, compared with today's layout. Reason: a direct test of the idea. Needs the author's approval even as a dev test (an authored layout process). **Cost:** about 3.1 worker-hours, plus a small generator with tests.
3. **Leave density to Stage 3,** where growth and thread marks may reshape it (the author's note). This map is its starting point.

## 4. Evenness on hold: the anti-cheat guard (addendum)

What the data show, for the guard:
- **Tails that hold:** all 2,000 points fire in the last 500 bins, and the busiest 1% of points make 1.2% of the firings.
- **After two collapses** a single point kept firing alone. The Stage 1 network-quiet rule (at most 1% of N0 firing in a 10-bin stretch counts as out) already scored those tails as out. So **a loop smaller than 1% of N0 can never pass as "holds" today**; a loop between 1% and about half of the points could.
- **"No silent region":** each region fires thousands of times over 2,000 driven bins, so the luck-fail is negligible.

Options. Each says what it protects against.
1. **Unevenness reported, not judged. The guard has two parts:**
   - no region silent over the driven 2,000 bins or over any held tail;
   - a held tail must involve at least half of all points in its last 500 bins.

   *Recommended.*
   - **Protects against:** a cut-off part of Sage (a silent region, which in Stage 3 could be an output that cannot act); and a hum carried by a small loop of 1%–50% of the points, which the quiet rule cannot see.
   - **Luck-fail on today's data:** nil (every point takes part).
   - **Its one number** ("half") is declared from the principle that a held hum belongs to most of the network.
2. **As the design session wrote:** report unevenness; the guard is no silent region, plus the existing quiet rule's 1% line.
   - **Protects against:** a cut-off region; a loop under 1% of N0.
   - No new number, but loops above 1% pass.
3. **A concentration limit instead of participation:** the busiest 1% of points make at most 5% of a held tail's firings (today 1.2%).
   - **Protects against:** a few hyperactive points dominating even while everyone else fires a little, as a group of pacemakers would.

**Flag to the design session** (standing rule; I decide nothing). These are evenness or uniformity choices already built in:
- **A6's single per-point target:** every point is steered to the same firing rate, so A6 is itself an evenness mechanism. The author welcomed its flattening; it stays part of OQ-78 (A6 on the whitelist).
- **Uniform point scattering** (Stage 1 §4.3, frozen for Stage 1). For later stages it is a choice the author may revisit (§3.4).
- **The rule book's question** says "a low, evenly spread background". The word "evenly" is on hold with P1d.
- **Stage 3's mirrored regions** are an evenness choice, made by the author on 4 Nov, so there is no clash.

## 5. OQ-99 (approved): the bursts re-made with each region recorded

**Built:**
- **`scripts/stage2a_twins.py`:** `burst_train` can now record each region's firings (control per bin; each branch's extra firings per region per bin). A new test shows that recording them changes nothing else bitwise, that the regions sum to the network, and that the control's per-region counts match a hand count.
- **`scripts/stage2a_bursts_regions_2026_11_04.py`:** re-makes the 2 Nov bursts at all 5 stops and checks them against the saved 2 Nov files bit for bit (any difference stops everything). It then writes each region's average extra firings after 1 and 5 pokes, with the OQ-101 split-half guard at 98%. It is report-only.
- **Smoke-run** at tiny lengths: it matched the 2 Nov smoke files exactly.

**For the author to start** (about 30 worker-minutes, 10–15 minutes; Ctrl+C stops safely; the same command resumes):

```
cd ~/sage
python scripts/stage2a_bursts_regions_2026_11_04.py run
```

## 6. OQ-101 (answered): the exact P3c rule

Only if three starts are used:
- **Per point:** for each pair of starts, a point is **flagged** if its θ_i/G differs between the two starts by more than its 95% threshold-noise interval. The noise is the spread of that point's θ_i/G over each start's 5 stops.
- **The rule:** pass if the number of flagged points is no more than chance predicts. That is the count that points flagged at random with probability 0.05 exceed only with probability 0.05 / 27 (3 pairs × 9 conditions).

| Points | Pass if at most | Share | Luck-fail per comparison | Over all 27 | Catches a true flagged share of 7% |
|---|---|---|---|---|---|
| 2,000 | 129 flagged | 6.45% | 0.18% | 4.7% | 82% of the time |
| 5,000 | 296 | 5.92% | 0.16% | 4.3% | 99.9% |
| 10,000 | 564 | 5.64% | 0.18% | 4.8% | 100% |

- **Caveat:** these figures assume the points' noise is independent. Neighbouring points' thresholds are linked, which would make the real luck-fail higher.
- **Suggested check:** before the lock, measure that spread between the first and the second half of one dev run, where the state is the same.

## 7. What was run

- **Tail replays and the flattening runs:** `scripts/stage2a_collapse_2026_11_04.py run`, 28 jobs, 15.8 minutes on 3 workers. Every replayed tail matched its saved class, onset and firing count; in the flattening runs no threshold moved.
- **Analysis:** `scripts/stage2a_collapse_analysis_2026_11_04.py` (minutes, no simulation).
- **Smoke runs** of the 2 Nov script and of the OQ-99 script, at tiny lengths.
- Nothing else ran, and no rule or setting was changed.
