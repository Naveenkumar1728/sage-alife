# Stage 2a — raising the hold rate (OQ-102, OQ-106), 5 Nov 2026

**DEV ONLY. Nothing counts; no number locked.** 2,000 points, seed 0, G = 2.0, B2 base. Each setting had 50 tails: 5 snapshots of its A6 run × 10 starting points (0, 100, …, 900 bins after the snapshot). Each tail ran 2,000 bins with pokes off and A6 on. Script: `scripts/stage2a_holdrate_2026_11_05.py` (commit `b183b58`). Data: `reports/stage2a_holdrate_2026-11-05_summary.json` (copy of `runs/stage2a_holdrate_2026-11-05/summary.json`), plus every tail's firings.

## In plain words

- **Both checks passed:** the re-run tails matched 30 Oct (base) and 29 Oct (B1) exactly.
- **4 settings held in all 50 tails:** target 0.45, target 0.50, B1 at its base numbers, and B1 with raise 1.0. The base (target 0.40) went out in 2 of 50 tails, and B1 with calming lasting 2 rest periods also went out in 2 of 50.
- **This screen cannot tell the settings apart.** 0 of 50 against 2 of 50 is well within luck (exact test p = 0.49).
  - With no tail going out, the honest 95% statement is only "at least 93% per tail" (lifetime at least about 27,000 bins).
  - Reaching 98% per tail needs a lifetime of about 99,000 bins. So no setting is shown to reach 98%, and none is shown to miss it.
- **Nothing is saturated.** Every setting fires at 19–30% of the ceiling, against the 80% saturation line. This holds in the settled driven run and in the busiest held tail.
- **The anti-cheat guard passes everywhere.** In every held tail's last 500 bins, at least 98.9% of points fire and no region is silent.
- **B1 lowers activity, and A6 pushes thresholds down to make up for it.** With B1, the network fires at 79–90% of A6's target instead of 97–99%. 12 to 53 points end at the threshold floor (0.25), against 0 without B1. With calming lasting 2 rest periods, the rhythm also loosens: 96% of bins are in rhythm, against 99–100% for the others.
- **A new kind of death at the base:** one of the 25 new base tails went quiet after only 22 bins. That counts as "dies quickly", not a slow fade. The base's other death (30 Oct) came at bin 1,393.

## Per setting

Firings per bin and rate are from the settled driven run. "Floor" is the number of points whose threshold ends at the floor.

| Setting | Tails held | Went out (bin) | Per-tail hold, 95% interval | Firings per bin | Rate ÷ target | Share of ceiling | Floor | Guard: lowest share firing |
|---|---|---|---|---|---|---|---|---|
| Base, target 0.40 | 48 / 50 | 22, 1,393 | 0.86 – 0.995 | 94 | 0.99 | 24% | 0 | 100% (24 new tails) |
| Target 0.45 | 50 / 50 | — | 0.93 – 1 | 105 | 0.98 | 27% | 0 | 99.95% |
| Target 0.50 | 50 / 50 | — | 0.93 – 1 | 115 | 0.97 | 29% | 0 | 100% |
| B1 base numbers | 50 / 50 | — | 0.93 – 1 | 86 | 0.90 | 22% | 12 | 99.2% |
| B1, calming 2 rest periods | 48 / 50 | 474, 1,319 (both slow fades) | 0.86 – 0.995 | 76 | 0.79 | 19% | 53 | 98.9% |
| B1, raise 1.0 | 50 / 50 | — | 0.93 – 1 | 77 | 0.81 | 20% | 44 | 99.0% |

- **Lifetimes:** both settings with 2 deaths estimate about 49,000 bins, with a 95% interval of 13,500 to 400,000. Settings with no death have only a lower bound, 27,000 bins.
- **m_direct (settled):** 0.975 to 0.985 for every setting.
- **Guard for the base:** only the 25 new tails saved their firings, so 24 held tails were checked. The 30 Oct tails saved none.

## Caveats

- **The 50 tails are not 50 independent tries.** The 10 tails from one snapshot start 100 bins apart. A6 moves thresholds slowly (τ_θ = 10,000), so those 10 tails share nearly the same thresholds. In effect each setting samples 5 threshold states. The intervals above treat the tails as independent, so they are, if anything, too narrow.
- **One seed, one layout, 2,000 points.** Nothing here carries over to the locked test (seeds 1–3) without being tested there.

## What it would take to tell them apart

- To show 98% with no tail going out needs about 365,000 tail-bins, about 183 tails per setting.
  - If the true rate were exactly 98%, 183 tails would all hold only about 1 time in 40. So a pass at that size needs a setting well above 98%.
- Cost from this run:
  - one tail takes 50–65 seconds;
  - adding 5 more snapshots to an A6 run takes about 40 minutes per run.
  - So 150 more tails each for two settings, from new snapshots, is about 2–2.5 hours on 3 workers.

## Raised

**OQ-107: what next for the hold rate.** Suggestions are in `OPEN_QUESTIONS.md` §8b. *Answered 5 Nov, evening: option 1, the 200-tail screen (`scripts/stage2a_holdscreen_2026_11_05.py`).*

## The quick death (added 5 Nov, evening; diagnostic only)

The base tail at stop 3, +900 went quiet after 22 bins. Script: `scripts/stage2a_quickdeath_2026_11_05.py` (10 minutes on 3 workers). Data: `runs/stage2a_holdrate_2026-11-05/quickdeath/`.

**In plain words:** the pokes stopped in an unusually fragile stretch of the run. Even with pokes on, its troughs were among the deepest 2% of the whole run. Stopping the pokes anywhere in that stretch usually ended the hum. Whether that took 19 bins or 142 depended only on where in the wave cycle the pokes stopped. So the 22-bin death is the fast end of the same collapse as before (`reports/STAGE2A_COLLAPSE_2026-11-04.md` §1): a deep trough that nothing restarts. It is not a new kind of death.

- **Exact replay:** the class, onset and firing count all matched the saved tail.
- **What happened:**
  - The pokes stopped in a trough (27, 28 and 16 firings in the first 3 bins).
  - One ordinary-sized wave followed, peaking at 217 firings per bin.
  - That wave reached 1,953 of the 2,000 points in 22 bins. About 950 were resting at once, and the threads' mean B2 resource dipped from 0.75 to 0.52.
  - The trough after it fell to 0, and nothing restarted.
- **The same stop with the pokes stopping 40 bins earlier to 40 bins later** (offsets 860–940, step 5):

  | Pokes stopped at offset | Result (bin it went quiet) |
  |---|---|
  | 860, 865, 870, 875, 880 | all held |
  | 885 | went out (93) |
  | 890 | held |
  | 895 | went out (56) |
  | 900 | went out (22): the tail in the run |
  | 905, 910 | held |
  | 915, 920, 925, 930, 935 | all went out (38, 142, 24, 19, 43) |
  | 940 | held |

  Of the 11 stopping moments from 885 to 935, 8 went out.
- **Why that stretch:** the driven bins of these tails are exactly the original run's bins, so the stretch can be placed in the whole run. Measured as the fewest firings in any 3 bins of a wave cycle:
  - its troughs ran 48, 81, 67, 51, 44 and 45 firings (at offsets 826–949);
  - four of those are in the deepest 2% of the run's settled troughs (median 151).
  - The pokes were carrying the rhythm through that stretch. Without them, the next trough reached zero.
- **What it does not show:** neither the resting count nor the B2 resource at the first wave's peak separates the tails that went out from those that held.
  - Peak resting: 925–1,120 in the tails that went out, against 963–1,230 in those that held.
  - Lowest mean resource: 0.48–0.52, against 0.46–0.50.
  - If anything, the tails that went out had slightly smaller first waves, but the ranges overlap. The stretch is fragile in its waves, not in any one number found so far.

**What this means for the hold rate (report-only):**
- **Deaths cluster in time.** One fragile stretch can end several nearby tails, so tails from one snapshot are not independent. The 200-tail screen measures how much this matters (its effective number of independent states).
- **Higher targets make such stretches rarer,** even with pokes on. Over the same settled part of each run (83,975 bins):

  | Target | Troughs | Median trough | Troughs at or below 53 firings (the base's deepest 2.5%) | Spells of 4 troughs with at least 3 that deep |
  |---|---|---|---|---|
  | 0.40 | 3,929 | 151 | 2.6% | 31 |
  | 0.45 | 4,203 | 186 | 0.29% | 2 |
  | 0.50 | 4,493 | 224 | 0 | 0 |

  - This is a single run per target, and tails were not taken from these stretches. So it shows where deaths could come from, not a hold rate.
  - The same direction shows in the tails' own troughs (the screen's measure): at 0.45, the median tail trough was 376 points firing in the quietest 10-bin stretch and none fell below 50. At 0.40, the median was 220 and 3 of 25 fell below 50.
