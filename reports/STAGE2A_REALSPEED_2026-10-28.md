# Stage 2a — the alternation at the proposed speed (28 Oct 2026)

**DEV ONLY. Non-reportable; nothing here counts.** Requested by the design session (`STAGE2_SPEC.md` §6, item 3; OQ-79). A6 numbers are the proposed, **unlocked** ones (OQ-78). Script: `scripts/stage2a_realspeed_2026_10_28.py`. Data: `reports/stage2a_realspeed_2026-10-28_summary.json` (copy; full data in `runs/stage2a_realspeed_2026-10-28/`, git-ignored). Run 28 Oct, 20:31–22:28 (117 minutes), with the author's go-ahead to run past the 1-hour pre-approval.

## Plain-words summary

- **The alternation persists at the real speed.** All three starts settle into the same cycle: about a third of the time a network-wide rhythm, the rest near-silence. It is the same mechanism as at 40 × speed.
- **The cycle is fast compared with the rule:** one rhythm-plus-silence cycle takes about 11,000 bins, an eighth of τ_θ (84,000 bins). The 40 × preview had predicted about 21,000; the real cycle is half that.
- **Every point ends close to the target on average:** 83–86% of points within 10% of it, all within 50%; none ever reached the floor or ceiling.
- **Tails, 15 stops:**
  - 12 stops fell in silence and all 12 **died** at once.
  - 2 fell in rhythm and **held**, with every point firing.
  - 1 fell in rhythm and was classed **slow fade** by the Stage 1 rule. But the rhythm ran at full strength for about 1,000 bins and then collapsed. It did not fade gradually.
- **Frozen thresholds show two stable states** at most of the moments tested.
  - At the same frozen thresholds, a network started in rhythm stayed in rhythm, and one started silent stayed silent, for all 5,000 bins (11 of 15 threshold sets).
  - At 3 sets the silent start ignited into rhythm. At 1 set the rhythm start died.
  - This supports the design session's reading: a cliff with two stable sides, which the slow rule swings across.

## Terms

- **A6, self-steadying:** each point raises its threshold when its own running firing rate is above the target, and lowers it when below.
- **τ_θ ("tau-theta"):** how slowly thresholds move: 10,000 time units, which is 83,975 bins at 2,000 points.
- **Settled phase:** the second half of each run (bins 83,975–167,950), after 1 τ_θ of settling.
- **Rhythm:** a 12-bin average of at least 2% of the points (40) firing per bin, as in the 28 Oct report.
- **Tail classes** (Stage 1 rules, unchanged): after the pokes stop,
  - *dies* = network-quiet within 40 bins;
  - *slow fade* = quiet later, but within the 2,000-bin tail;
  - *holds* = never quiet.
  - "Network-quiet" means at most 1% of the points fire in a 10-bin stretch.
- **θ/G:** a threshold divided by the starting strength. Only this ratio matters to the dynamics, so it is the fair way to compare starts.
- **m_direct:** firings caused per firing = 1 − poked firings / all firings.

## 1. Does the alternation persist? Yes

Settled phase, per start G:

| | G = 1.25 | G = 1.6 | G = 2.0 |
|---|---|---|---|
| share of time in rhythm | 30% | 32% | 32% |
| share of firings in rhythm | 97% | 97% | 97% |
| firings per bin: rhythm / silence | 302 / 4.7 | 305 / 4.3 | 305 / 4.3 |
| rhythm episode (median) | 3,137 bins | 3,302 bins | 3,365 bins |
| silent episode (median) | 7,239 bins | 7,596 bins | 7,725 bins |
| cycle, rhythm onset to next (median) | 10,497 bins | 10,912 bins | 11,002 bins |
| **cycle ÷ τ_θ** | **0.125** | **0.130** | **0.131** |
| network rate ÷ target | 0.99 | 1.05 | 1.04 |
| m_direct (prediction 0.975; 0.981 with blocked pokes) | 0.981 | 0.982 | 0.982 |

Compared with the 40 × preview: there, rhythm took 40% of the time and a cycle was 0.25 τ_θ. At the real speed, rhythm takes about 31% of the time and a cycle is about 0.13 τ_θ. So the cycle does not simply scale with τ_θ. One reason it might not: τ_rate, the averaging window, was also scaled by 40 in the preview, and the pokes were not. I have not tested this.

## 2. Firing-rate spread across points (settled phase)

| | G = 1.25 | G = 1.6 | G = 2.0 |
|---|---|---|---|
| per-point rate ÷ target: 5% / median / 95% | 0.89 / 0.99 / 1.11 | 0.97 / 1.04 / 1.15 | 0.98 / 1.03 / 1.15 |
| lowest / highest point | 0.82 / 1.22 | 0.73 / 1.25 | 0.93 / 1.22 |
| spread (coefficient of variation) | 6.8% | 5.4% | 4.7% |
| points within 10% of target | 86% | 83% | 85% |
| input points, median | 1.00 | 1.04 | 1.03 |
| points ever at floor / ceiling | 0 / 0 | 0 / 0 | 0 / 0 |

**Same state from every start:**
- The settled thresholds agree point by point. The median difference in θ/G is 0.6% between 1.6 and 2.0, and 3.6–4.0% between 1.25 and either; the correlation is 0.99.
- Averaged over each cycle, the network-mean θ/G holds at 0.526–0.531 throughout the settled phase, for every start. Within each cycle it swings about 9%, up in rhythm and down in silence.

## 3. Tails from 5 moments in the settled phase

The pokes were stopped at bins 100,770, 117,565, 134,360, 151,155 and 167,950. These are the fifths of the settled phase; the last is the end of the run. Each stop came from a snapshot, and A6 kept running at the same speed through the 2,000-bin tail.

| stop | G = 1.25 | G = 1.6 | G = 2.0 |
|---|---|---|---|
| 1 | silence → **dies** | silence → **dies** | silence → **dies** |
| 2 | **rhythm → slow fade** (quiet at bin 1,184; 48 pacemakers) | silence → **dies** | silence → **dies** |
| 3 | silence → **dies** | silence → **dies** | silence → **dies** |
| 4 | silence → **dies** | **rhythm → holds** (all 2,000 points pacemakers) | **rhythm → holds** (all 2,000 points pacemakers) |
| 5 | silence → **dies** | silence → **dies** | silence → **dies** |

- **12 of 15 stops fell in silence**, close to the 68–70% silent share, and all 12 died within 1 bin. They had 0–2 pacemakers and at most 1,471 firings in the whole tail.
- **The one slow fade is not gradual.** Mean firings per bin over each quarter of the tail were 301, 267, 54 and 0.3. The rhythm ran at full strength, then stopped, apparently because the thresholds kept rising (as they do during driven rhythm, where episodes last about 3,300 bins). I report it as the Stage 1 rule classes it, slow fade, with that caveat.
- **The two held tails** ran at 283–345 firings per bin for the whole 2,000 bins, slowly decreasing.

## 4. Frozen thresholds: two stable states? Mostly yes

Diagnostic only; this is not a rule. The thresholds at each stop moment were frozen, with A6's gain set to 0. The pokes stayed on, and the network started from two states:
- **silent**: no waves, no rest counters;
- **rhythm**: the wave state of a rhythm-phase snapshot from late in the same run (bin 159,975 for 1.25; 163,975 for 1.6 and 2.0).

Both starts used the same poke sequence and ran for 5,000 bins.

| thresholds from stop | G = 1.25 | G = 1.6 | G = 2.0 |
|---|---|---|---|
| 1 | silent stays silent; rhythm stays rhythm | both stay | both stay |
| 2 | both stay | **silent ignites** at bin 3,008, then rhythm | **silent ignites** at bin 174 |
| 3 | both stay | both stay | both stay |
| 4 | **rhythm dies** at bin 309; silent stays silent | both stay | **silent ignites** at bin 596 |
| 5 | both stay | both stay | both stay |

- **At 11 of 15 threshold sets both states held** for all 5,000 bins: about 3 firings per bin when silent, 290–345 in rhythm. A network with the same thresholds and the same pokes stays in whichever state it starts in. That is two stable states.
- **At 4 sets only one state was stable.** Three were rhythm only (the silent start ignited); one was silence only (the rhythm start died). These are presumably moments near the edges of the two-state range. Every ignited start then stayed in rhythm until the end.
- 5,000 bins is over 100 × the passive fade time, but less than one rhythm or silent episode of the driven cycle. Longer frozen runs could still switch.

## 5. What this means (for the design session; nothing decided here)

- The design session's reading holds at the real speed. With A6 frozen, the substrate has **two stable states over a range of thresholds** (hysteresis), and an edge where only one survives. The slow rule drives the thresholds back and forth across that range. Rhythm raises them until the rhythm can't hold; silence lowers them until a poke ignites it.
- The average rate meets the target and per-point rates are tight. No moment sits at an edge, though, and the tail class depends on whether the pokes stop in rhythm or in silence.
- The draft rule book's P3 (slow fade from every start) and P4 (self-sustaining pockets rare) would fail as written. The network is self-sustaining about 31% of the time.
- **Untested:** other layouts; 5,000 and 10,000 points; longer frozen runs; why the cycle is not 40 × the preview's.

## 6. Cost

117 minutes for everything on this laptop (3 runs at a time; the machine was about 46% busy beforehand):
- settling: 86 minutes;
- 15 tails: 5 minutes;
- 30 frozen starts: 26 minutes.
